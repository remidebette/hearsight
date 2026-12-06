"""Sheet music you own (PDF or MusicXML, one file per instrument) to one MIDI, one track per part.

PDFs go through Audiveris (optical music recognition, batch mode) to MusicXML first. Each score
is read with music21, its repeats are expanded (repeat barlines and 1st/2nd endings; D.S./coda
jumps only when Audiveris exported them as playable directions), ties are merged and lyrics
dropped. Notes are written at the tempo marked in the score (or --bpm), with the time signatures
on track 0, so bar lines can be found again from the MIDI. The timing is the sheet's, not the
recording's: align it with scripts/align_score.py.

OMR mistakes show up as bars whose length disagrees with the time signature (a missed dot, a
rest read as a note head, a wrong beam), so for every part this prints the bars recognised and
the share that are too short or too long, and the bars Audiveris itself flagged in its log.
Note content is never printed: the files stay in the private folder and are never committed.

Usage (main environment; Audiveris 5.x installed under C:\\Program Files\\Audiveris):
  uv run scripts/sheet_to_midi.py my_song [--bpm 88] [--reuse] [--no-repair]
      reads <private>/songs/<song>/sheets/ (*.pdf, else *.mxl / *.musicxml), writes reference.mid
      and reference.omr.json (the per-part report) in the song's folder
      --reuse      use the MusicXML already exported to sheets/omr/ instead of running OMR again
      --no-repair  keep bars at the length OMR read (default: each bar gets its written length)
  uv run scripts/sheet_to_midi.py --out x.mid --inputs a.pdf b.mxl   (files outside a song folder)
"""

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import mido
from music21 import converter, meter, stream, tempo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hearsight import songs  # noqa: E402
from hearsight.midi_out import midi_track, save_midi  # noqa: E402

AUDIVERIS = Path(r"C:\Program Files\Audiveris\Audiveris.exe")
TPB = 480  # MIDI ticks per quarter note
PROGRAMS = {"piano": 0, "keys": 4, "organ": 16, "guitar": 27, "bass": 33, "string": 48,
            "voice": 53, "vocal": 53, "sax": 65, "trumpet": 56, "synth": 81, "drum": None}


def run_audiveris(pdfs, out_dir, exe):
    """MusicXML (.mxl) per PDF, by Audiveris in batch mode. Its launcher returns at once and the
    work goes on in a detached process, so we wait for the exported files to appear."""
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    subprocess.run([str(exe), "-batch", "-export", "-output", str(out_dir), "--", *map(str, pdfs)])
    while subprocess.run(["tasklist", "/FI", "IMAGENAME eq Audiveris.exe"], capture_output=True,
                         text=True).stdout.count("Audiveris.exe"):
        time.sleep(2)
    print(f"Audiveris: {len(pdfs)} PDF(s) in {time.time() - t0:.0f} s")
    return exported(pdfs, out_dir)


def exported(pdfs, out_dir):
    """The .mxl files Audiveris wrote for these PDFs (one per movement: name.mxl or name.mvtN.mxl)."""
    files = []
    for pdf in pdfs:
        found = sorted(out_dir.glob(f"{glob_escape(pdf.stem)}*.mxl"))
        if not found:
            print(f"  {pdf.name}: no MusicXML exported (see {out_dir})")
        files += found
    return files


def glob_escape(s):
    return re.sub(r"([\[\]*?])", r"[\1]", s)


def audiveris_flags(mxl):
    """Bars Audiveris itself flagged ("no correct rhythm": no reading of the voices fills the
    bar), from its log of this book (logs are named after the PDF)."""
    stem = mxl.name.split(".mvt")[0].removesuffix(".mxl")
    logs = sorted(mxl.parent.glob(f"{glob_escape(stem)}-*.log"))
    if not logs:
        return None
    text = logs[-1].read_text(errors="replace")
    return len(set(re.findall(r"#(\d+)\][^|]*\| (S\d+ MeasureStack#\d+) no correct rhythm", text)))


def file_labels(paths):
    """Instrument per file when there is one file per instrument: the file names without the
    words they all share ('song bass.pdf', 'song piano.pdf' -> 'bass', 'piano')."""
    words = [p.name.split(".mvt")[0].removesuffix(p.suffix).split() for p in paths]
    common = 0
    while all(len(w) > common + 1 and w[common] == words[0][common] for w in words):
        common += 1
    return {p: " ".join(w[common:]) for p, w in zip(paths, words)}


def bar_check(part):
    """(bars, short, long): bars whose voices don't fill the time signature (pickup and last bar
    excused, as both are legitimately short)."""
    measures = list(part.getElementsByClass(stream.Measure))
    ts, short, long_ = None, 0, 0
    for i, m in enumerate(measures):
        ts = m.timeSignature or ts
        if ts is None:
            continue
        want = ts.barDuration.quarterLength
        voices = m.voices or [m]
        got = [max((n.offset + n.duration.quarterLength for n in v.notesAndRests), default=0)
               for v in voices]
        got = [g for g in got if g > 0] or [0]
        if max(got) < want - 1e-3 and i not in (0, len(measures) - 1):
            short += 1
        elif max(got) > want + 1e-3:
            long_ += 1
    return len(measures), short, long_


def score_bpm(score, default):
    marks = list(score.recurse().getElementsByClass(tempo.MetronomeMark))
    for mm in marks:
        if mm.number:
            return float(mm.getQuarterBPM())
    return default


def part_notes(part, repair=True):
    """([(start quarter, length quarter, midi pitch, velocity)], [(start quarter, num, den)]) of an
    expanded, tie-merged part. With `repair`, every bar but a pickup gets its written length: a
    bar OMR read too long is squeezed to fit, one read too short is padded with silence, so a
    misread bar does not shift everything after it (nor the parts against each other)."""
    notes, signatures, at, ts = [], [], 0.0, None
    measures = list(part.stripTies().getElementsByClass(stream.Measure))
    for i, m in enumerate(measures):
        ts = m.timeSignature or ts or meter.TimeSignature("4/4")
        if not signatures or signatures[-1][1:] != (ts.numerator, ts.denominator):
            signatures.append((at, ts.numerator, ts.denominator))
        want = float(ts.barDuration.quarterLength)
        elements = [(float(v.offset if v is not m else 0) + float(n.offset), n)
                    for v in (m.voices or [m]) for n in v.notes]
        got = max((o + float(n.duration.quarterLength) for o, n in elements), default=want)
        got = max(got, float(m.duration.quarterLength))
        squeeze = want / got if repair and got > want else 1.0
        for o, n in elements:
            length = float(n.duration.quarterLength) * squeeze
            if length <= 0:  # grace notes
                continue
            vel = int(n.volume.velocity) if n.volume.velocity else 90
            for p in n.pitches:
                notes.append((at + o * squeeze, length, p.midi, vel))
        pickup = i == 0 and got < want
        at += (got if pickup or not repair else want) if got <= want else got * squeeze
    return notes, signatures or [(0.0, 4, 4)]


def program(label):
    low = label.lower()
    for key, prog in PROGRAMS.items():
        if key in low:
            return prog
    return 0


def write_midi(path, parts, bpm, signatures):
    tracks = [midi_track([(round(start * TPB), mido.MetaMessage("time_signature", numerator=num, denominator=den))
                          for start, num, den in signatures],
                         [mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0)])]
    channel = 0
    for label, notes in parts:
        prog = program(label)
        ch = 9 if prog is None else channel
        if prog is not None:
            channel += 1 + (channel == 8)  # skip the drum channel
        events = []
        for start, length, pitch, vel in notes:
            events.append((round(start * TPB), 1, mido.Message("note_on", note=pitch, velocity=vel, channel=ch)))
            events.append((round((start + length) * TPB), 0, mido.Message("note_off", note=pitch, velocity=0, channel=ch)))
        events.sort(key=lambda e: (e[0], e[1]))
        head = [mido.MetaMessage("track_name", name=label, time=0)]
        if prog is not None:
            head.append(mido.Message("program_change", program=prog, channel=ch, time=0))
        tracks.append(midi_track([(tick, msg) for tick, _, msg in events], head))
    path.parent.mkdir(parents=True, exist_ok=True)
    save_midi(path, tracks, TPB)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("song", nargs="?", help="song name (songs/<song>/ in the private folder) or folder")
    ap.add_argument("--inputs", type=Path, nargs="+", help="PDFs or MusicXML instead of the song's sheets/")
    ap.add_argument("--out", type=Path, help="MIDI to write (default: the song's reference.mid)")
    ap.add_argument("--bpm", type=float, default=None, help="tempo if the score has none (default 120)")
    ap.add_argument("--audiveris", type=Path, default=AUDIVERIS)
    ap.add_argument("--reuse", action="store_true", help="use MusicXML already exported for the PDFs")
    ap.add_argument("--no-repair", action="store_true", help="keep misread bar lengths as recognised")
    args = ap.parse_args(argv)
    if args.song:
        sheets = songs.file(args.song, "sheets")
        args.inputs = args.inputs or (sorted(sheets.glob("*.pdf")) or
                                      sorted(p for p in sheets.glob("*") if p.suffix in (".mxl", ".musicxml", ".xml")))
        args.out = args.out or songs.file(args.song, "reference.mid")
    if not args.inputs or not args.out:
        ap.error("give a song, or --inputs and --out")

    pdfs = [p for p in args.inputs if p.suffix.lower() == ".pdf"]
    scores = [p for p in args.inputs if p.suffix.lower() != ".pdf"]
    if pdfs:
        omr_dir = pdfs[0].parent / "omr"
        found = exported(pdfs, omr_dir) if args.reuse else []
        scores += found or run_audiveris(pdfs, omr_dir, args.audiveris)

    parts, signatures, bpm, report = [], None, args.bpm, []
    labels = file_labels(scores) if len({p.name.split(".mvt")[0] for p in scores}) > 1 else {}
    for path in scores:
        score = converter.parse(path)
        bpm = bpm or score_bpm(score, None)
        flagged = audiveris_flags(path)
        for part in score.parts:
            bars, short, long_ = bar_check(part)
            try:
                expanded = part.expandRepeats()
            except Exception as e:  # unbalanced repeat marks from OMR: keep the written order
                print(f"  {path.name}: repeats not expanded ({e.__class__.__name__})")
                expanded = part
            label = labels.get(path) or (part.partName or "").strip() or path.stem
            if labels and len(score.parts) > 1:
                label += f" {score.parts.index(part) + 1}"
            notes, sigs = part_notes(expanded, repair=not args.no_repair)
            n_bars = len(expanded.getElementsByClass(stream.Measure))
            signatures = signatures or sigs
            parts.append((label, notes))
            report.append({"part": label, "file": path.name, "bars": bars, "bars_expanded": n_bars,
                           "short": short, "long": long_, "notes": len(notes),
                           "audiveris_flagged": flagged})
    bpm = bpm or 120.0
    write_midi(args.out, parts, bpm, signatures or [(0.0, 4, 4)])
    args.out.with_suffix(".omr.json").write_text(json.dumps({"bpm": bpm, "parts": report}, indent=1))

    print(f"{args.out}: {len(parts)} track(s) at {bpm:g} bpm")
    print(f"  {'part':28s} {'bars':>5s} {'expanded':>8s} {'short':>6s} {'long':>5s} {'bad %':>6s} {'notes':>6s} {'flagged':>8s}")
    for r in report:
        bad = 100 * (r["short"] + r["long"]) / max(1, r["bars"])
        print(f"  {r['part'][:28]:28s} {r['bars']:5d} {r['bars_expanded']:8d} {r['short']:6d} {r['long']:5d}"
              f" {bad:5.1f}% {r['notes']:6d} {r['audiveris_flagged'] if r['audiveris_flagged'] is not None else '-':>8}")


if __name__ == "__main__":
    main()
