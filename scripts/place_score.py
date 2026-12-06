"""The score placer (working name): a score you own (sheet, tab or MIDI) and a recording of the song in, the score's
notes placed on the recording out, as a cleaned MIDI: every note of the score once, pitches and velocities as
written, each at the time the record plays it, the tempo following the record (timed.mid).

It is one entry for the steps the scripts already do, each a subcommand that calls them, so the scripts keep
working on their own:

  convert  the score -> reference.mid: a PDF through Audiveris (sheet_to_midi.py), a Guitar Pro tab, a MuseScore
           or MusicXML score, a Power Tab file (gp_to_midi.py), or a MIDI copied as it is; the first found in the
           folder's sheets/ (in gp_to_midi.py's order, then PDFs, then MIDI files), or --score FILE. --recording
           FILE writes the folder's capture.wav from any audio file (16 kHz mono)
  align    reference.mid on the recording, chroma against chroma -> aligned.mid, aligned.align.json
           (align_score.py: its options follow, --linear for a record at a steady tempo...)
  time     each stroke on its attack, the tempo beat by beat, hints.json's fixes -> timed.mid, timed.json,
           timed_notes.json (timed_score.py; aligned.mid is the other candidate when there is one)
  pins     hints.json "pins" measured on keys mode's log of the recording, printed (timed_score.py
           --pins-from-log, --bar-pins)
  check    the score's key against the recording's, and the placement against the log per window (timed_score.py
           --key-check, --log-offsets)
  listen   <private>/out/listen/<song>.mp3: the recording left, timed.mid right (timed_score.py --listen and its options)
  scan     the spans to hear first in the listening file (listen_scan.py) -> <private>/out/listen_scan/latest.md, and with
           --record LABEL <private>/results/suspects.jsonl
  verdict  what was heard of a span, appended to <private>/results/verdicts.jsonl (listen_scan.py verdict)
  heard    the placement heard right: trust.json (placement "timed", or --aligned; --exclude FROM TO WHY for a span
           heard off, which the scores leave out); kept entries stay
  status   for each song (or those given), which steps' outputs are there and newer than their inputs, whether it
           was scanned on its current timed.mid, its verdicts, and whether it was heard

A song is a name of the private folder's songs/ (hearsight/paths.py) or any folder holding a score (sheets/ or
reference.mid) and a recording (capture.wav): a folder outside the private one works the same, its parent then
standing for the songs folder in this process and its workers (the environment variable PLACE_SCORE_SONGS, set
here). The outputs are written in the song's folder, out/ keeps the renders and listening files by the folder's
name, and the verdicts and recorded suspects go to the results folder as for any song. Status reads the files'
times: a fresh clone's are all its checkout's.

The files a folder can hold, made by hand: hints.json (how to place: sections in another order, stretches at one
tempo, pins, drums, leads, tracks dropped or kept as written; timed_score.py's docstring), labels.json ("tempo":
the record's, which narrows the stretches tried), capture.json (keys mode's log, live_piano.py --log: for pins,
the offsets check and align_score.py's note check).

Usage (main environment):
  uv run scripts/place_score.py status [my_song ...]
  uv run scripts/place_score.py convert my_song [--score FILE] [--recording FILE] [converter options]
  uv run scripts/place_score.py align my_song [--linear | --refine ...]
  uv run scripts/place_score.py time my_song [other_song ...] [--workers 4]
  uv run scripts/place_score.py pins my_song --from-log 60-75 [--half 0] --why "heard: ..."
  uv run scripts/place_score.py pins my_song --bar "Piano LH" 60-75 --why "..."
  uv run scripts/place_score.py check my_song [--window 5] [--span 60 120]
  uv run scripts/place_score.py listen my_song [--program 38 ...]
  uv run scripts/place_score.py scan my_song [--record scan-20261125]
  uv run scripts/place_score.py verdict my_song "seam bump" 38 42 --verdict confirmed --said "a bump"
  uv run scripts/place_score.py heard my_song [--exclude 0 15 "the intro the score lacks"] [--note "..."]
  uv run scripts/place_score.py time D:\\music\\my_song       (a folder of your own: sheets/ or reference.mid, capture.wav)
A worked example on a made-up song: README, The score placer; scripts/place_score_test.py runs it.
"""

import argparse
import json
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from hearsight import paths, songs  # noqa: E402

SONGS_ENV = "PLACE_SCORE_SONGS"   # the songs folder of folders given from outside the private one
PDF, MIDI = ("*.pdf",), ("*.mid", "*.midi")


def use_songs(root):
    """Take `root` as the songs folder (songs.folder reads it at each call), here and, through the environment, in
    the workers this process starts (they import this file first)."""
    os.environ[SONGS_ENV] = str(root)
    songs.SONGS = paths.SONGS = Path(root)


if os.environ.get(SONGS_ENV):
    use_songs(os.environ[SONGS_ENV])


def resolve(targets):
    """Song names or folders -> the songs' names. Folders outside the private songs come from one parent folder,
    which becomes the songs folder; they are not mixed with the private songs."""
    names, outside, inside = [], set(), False
    for t in targets:
        d = songs.folder(t)     # a name, or a path: any folder given by its full path comes back as it is
        if d is not None and d.resolve().parent == songs.SONGS.resolve():
            inside = True
        elif Path(t).is_dir():
            d = Path(t).resolve()
            outside.add(d.parent)
        else:
            raise SystemExit(f"{t}: no such song in {songs.SONGS}, and no such folder")
        names.append(d.name)
    if outside:
        if len(outside) > 1 or inside:
            raise SystemExit("folders outside the private songs go alone, from one parent folder")
        use_songs(outside.pop())
    return names


# ---------- the steps ----------

def scores(folder):
    """The score files of a folder's sheets/, in the order convert tries them."""
    import gp_to_midi
    sheets = folder / "sheets"
    return [p for ext in gp_to_midi.OWN + gp_to_midi.VIA_MUSESCORE + gp_to_midi.POWER_TAB + PDF + MIDI for p in sorted(sheets.glob(ext))]


def convert(name, score=None, recording=None, rest=()):
    """The score -> reference.mid, and the recording -> capture.wav when given."""
    folder = songs.folder(name)
    if recording:
        import librosa
        import soundfile
        y, sr = librosa.load(recording, sr=16000, mono=True)
        soundfile.write(folder / "capture.wav", y, sr)
        print(f"{Path(recording).name}: {len(y) / sr:.0f} s -> capture.wav (16 kHz mono)")
    given = score is not None
    found = [Path(score)] if given else scores(folder)
    if not found:
        if (folder / "reference.mid").exists():
            print(f"{name}: no score in sheets/, reference.mid kept as given")
            return
        raise SystemExit(f"{name}: no score in {folder / 'sheets'} and no reference.mid (give --score FILE)")
    score, kind = found[0], found[0].suffix.lower()
    if kind in (".mid", ".midi"):
        if score.resolve() != (folder / "reference.mid").resolve():
            shutil.copyfile(score, folder / "reference.mid")
        print(f"{score.name}: copied -> reference.mid")
    elif kind in (".pdf", ".xml"):     # PDFs found in sheets/: all of them, one per part
        import sheet_to_midi
        sheet_to_midi.main([name, *(["--inputs", str(score)] if given else []), *rest])
    else:
        import gp_to_midi
        gp_to_midi.main([name, "--ptb" if kind == ".ptb" else "--gp", str(score), *rest])


def time(names, workers):
    """timed_score.py's placing, song by song in `workers` processes, with the line it prints."""
    import timed_score
    with ProcessPoolExecutor(max(1, min(workers, len(names)))) as pool:
        for song, r in pool.map(timed_score.one, names):
            print(timed_score.summary(song, r), flush=True)


def pins(name, a):
    import timed_score
    if bool(a.from_log) == bool(a.bar) or (a.bar and len(a.bar) < 2):
        raise SystemExit("pins: --from-log FROM-TO ... or --bar TRACK FROM-TO ..., with --why")
    if a.from_log:
        found, delay = timed_score.log_pins(name, timed_score.spans_of(a.from_log), a.why, a.half)
        print(f"log delay {delay * 1000:.0f} ms")
    else:
        found, measured = timed_score.track_pins(name, a.bar[0], timed_score.spans_of(a.bar[1:]), a.why)
        for s, r, t in measured:
            print(f"score {s:8.3f}  placed {t:7.2f}  logged {r:7.2f}  {1000 * (r - t):+5.0f} ms")
    print(json.dumps(found, ensure_ascii=False))


def check(name, window, span):
    import timed_score
    written, shift, fit, tuning = timed_score.key_check(name)
    print(f"{name}: key as written {written:.2f}, best shift {shift:+d} ({fit:.2f}), tuning {tuning:+.2f} semitone")
    if (songs.folder(name) / "capture.json").exists() and (songs.folder(name) / "timed.mid").exists():
        print("timed.mid against the logged notes, per window:")
        print("\n".join(timed_score.log_offsets(name, window, span)))


def heard(name, aligned, excludes, note):
    """trust.json: the placement heard right, the spans heard off added to those kept."""
    import listen_scan
    path = songs.folder(name) / "trust.json"
    trust = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    trust["placement"] = "aligned" if aligned else "timed"
    trust["exclude"] = trust.get("exclude", []) + [[listen_scan.seconds(a), listen_scan.seconds(b), why] for a, b, why in excludes]
    if note:
        trust["note"] = note
    path.write_text(json.dumps(trust, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{name}: heard, {trust['placement']}.mid read by the scores, {len(trust['exclude'])} span(s) left out -> {path}")


# ---------- status ----------

def newest(files):
    times = [f.stat().st_mtime for f in files if f.exists()]
    return max(times) if times else None


def made(outputs, inputs):
    """ok: every output there and none older than an input; old: an input changed since; part; -: none there."""
    there = [f.exists() for f in outputs]
    if not any(there):
        return "-"
    if not all(there):
        return "part"
    last = newest(inputs)
    return "old" if last is not None and last > min(f.stat().st_mtime for f in outputs) else "ok"


def status(names):
    import listen_scan
    rows = []
    for f, key in ((listen_scan.SUSPECTS, "suspects"), (listen_scan.VERDICTS, "verdicts")):
        lines = f.read_text(encoding="utf-8").splitlines() if f.exists() else []
        rows += [(key, json.loads(x)) for x in lines if x.strip()]
    head = f"{'song':<26}{'score':<7}{'convert':<9}{'align':<7}{'time':<7}{'listen':<8}{'scan':<16}{'verdicts':<10}heard"
    print(head)
    for name in names:
        d = songs.folder(name)
        found = scores(d)
        score = found[0].suffix.lstrip(".").lower() if found else ("mid" if (d / "reference.mid").exists() else "-")
        ref, rec = d / "reference.mid", d / "capture.wav"
        convert_state = made([ref], found) if found else ("given" if ref.exists() else "-")
        align_state = made([d / "aligned.mid", d / "aligned.align.json"], [rec, ref])
        timed = [d / "timed.mid", d / "timed.json", d / "timed_notes.json"]
        time_state = made(timed, [rec, ref, d / "hints.json", d / "aligned.align.json", d / "labels.json"])
        listen_state = made([paths.OUT / "listen" / f"{name}.mp3"], [rec, d / "timed.mid", d / "hints.json"])
        version = listen_scan.sha(d / "timed.mid")
        scans = [r for k, r in rows if k == "suspects" and r["song"] == name and r.get("midi") == "timed.mid"]
        now = [r["run"] for r in scans if r["version"].get("timed.mid") == version]
        scan_state = now[-1] if now else ("old" if scans else "-")
        verdicts = sum(1 for k, r in rows if k == "verdicts" and r["song"] == name)
        trust = d / "trust.json"
        if trust.exists():
            placement = json.loads(trust.read_text(encoding="utf-8")).get("placement", "aligned")
            heard_state = f"heard ({placement})" + (", placed since" if (d / "timed.mid").exists()
                                                    and (d / "timed.mid").stat().st_mtime > trust.stat().st_mtime else "")
        else:
            heard_state = "-"
        print(f"{name:<26}{score:<7}{convert_state:<9}{align_state:<7}{time_state:<7}{listen_state:<8}{scan_state[:15]:<16}"
              f"{verdicts:<10}{heard_state}")
    print("ok: made and newer than its inputs; old: an input changed since; part: some outputs missing; -: not made. "
          "scan: the recorded run on the current timed.mid")


# ---------- the command line ----------

def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="step", required=True)
    p = sub.add_parser("status", help="which steps are done, per song")
    p.add_argument("songs", nargs="*")
    p = sub.add_parser("convert", help="the score -> reference.mid (and a recording -> capture.wav)")
    p.add_argument("song")
    p.add_argument("--score", type=Path, help="the score to convert (default: the first in sheets/)")
    p.add_argument("--recording", type=Path, help="an audio file to write as capture.wav (16 kHz mono)")
    p = sub.add_parser("align", help="reference.mid on the recording -> aligned.mid (align_score.py's options follow)")
    p.add_argument("song")
    p = sub.add_parser("time", help="the placed score -> timed.mid, timed.json, timed_notes.json")
    p.add_argument("songs", nargs="+")
    p.add_argument("--workers", type=int, default=4)
    p = sub.add_parser("pins", help="hints.json pins measured on the logged notes, printed")
    p.add_argument("song")
    p.add_argument("--from-log", nargs="+", metavar="FROM-TO", help="recording spans (s), stroke by stroke")
    p.add_argument("--half", type=int, default=2, help="with --from-log: strokes each side in the median (0: each alone)")
    p.add_argument("--bar", nargs="+", metavar=("TRACK", "FROM-TO"), help="one track's strokes in the recording spans (s)")
    p.add_argument("--why", required=True, help="why the pins are there, kept in each")
    p = sub.add_parser("check", help="the score's key, and the placement against the logged notes")
    p.add_argument("song")
    p.add_argument("--window", type=float, default=5.0)
    p.add_argument("--span", type=float, nargs=2, metavar=("FROM", "TO"))
    p = sub.add_parser("listen", help="the listening file (timed_score.py --listen's options follow)")
    p.add_argument("song")
    p = sub.add_parser("scan", help="the spans to hear first")
    p.add_argument("songs", nargs="+")
    p.add_argument("--record", metavar="LABEL", help="append the suspects to the results folder's suspects.jsonl")
    p.add_argument("--workers", type=int, default=4)
    p = sub.add_parser("verdict", help="what was heard of a span (listen_scan.py verdict's arguments follow)")
    p.add_argument("song")
    p = sub.add_parser("heard", help="the placement heard right: trust.json")
    p.add_argument("song")
    p.add_argument("--aligned", action="store_true", help="the scores read aligned.mid, not timed.mid")
    p.add_argument("--exclude", nargs=3, action="append", default=[], metavar=("FROM", "TO", "WHY"),
                   help="a recording span heard off (m:ss or s), left out of the scores")
    p.add_argument("--note", help="what was heard")
    a, rest = ap.parse_known_args(argv)
    if rest and a.step not in ("convert", "align", "listen", "verdict"):
        ap.error(f"unrecognized arguments: {' '.join(rest)}")
    if a.step == "status":
        return status(resolve(a.songs) if a.songs else [d.name for d in songs.need()])
    if a.step == "time":
        return time(resolve(a.songs), a.workers)
    if a.step == "scan":
        import listen_scan
        return listen_scan.run(resolve(a.songs), label=a.record, workers=a.workers)
    name = resolve([a.song])[0]
    if a.step == "convert":
        return convert(name, a.score, a.recording, rest)
    if a.step == "align":
        import align_score
        return align_score.main([name, *rest])
    if a.step == "pins":
        return pins(name, a)
    if a.step == "check":
        return check(name, a.window, a.span)
    if a.step == "listen":
        import timed_score
        return timed_score.main(["--listen", name, *rest])
    if a.step == "verdict":
        import listen_scan
        listen_scan.VERDICTS.parent.mkdir(parents=True, exist_ok=True)    # a new private folder has no results yet
        return listen_scan.verdict([name, *rest])
    if a.step == "heard":
        return heard(name, a.aligned, a.exclude, a.note)


if __name__ == "__main__":
    main()
