"""A melody transcription (notes with pitch and track, as SheetSage2 writes it) scored against the
melody of a rendered song's MIDI.

The audio of <private>/out/reference_render/SONG/capture.wav is rendered from <private>/songs/SONG/reference.mid, so
the MIDI's times are the audio's: no alignment. The reference melody is one MIDI track:
  voice  the voice track with the most notes (the lead vocal; backing vocals and harmonies are left
         out, so a transcription that follows them loses precision), the default
  lead   the track with the most notes among the lead instruments (synth lead, reed, brass), for
         songs whose tune is played
A song without such a track is skipped. The transcription is a melody_full.lab file: one note per
line, "start end midi_pitch track" in seconds (SheetSage2: track 0 vocal melody, 1 instrumental);
--est-track keeps one of its tracks. Scores (mir_eval.transcription, pitch within 50 cents):
  melody_f1          onset within 50 ms and the same pitch, offsets ignored
  melody_precision, melody_recall   of melody_f1
  melody_f1_offset   also the offset within 20% of the note's length (50 ms at least)
  melody_f1_octave   melody_f1 with the octave ignored (a tune sung or found an octave away)
Notes are matched one to one. A live run's notes come late by its delay: score its lab as written to
see that, or the lab of a whole-song run for the model's own accuracy. The whole song is scored.

Usage (main environment):
  uv run scripts/melody_eval.py --labs DIR [SONG ...] [--ref voice|lead] [--est-track N]
      [--mode band] [--record LABEL]
DIR holds DIR/SONG/melody_full.lab or DIR/SONG.lab; without SONG, every rendered song with a lab
there. --record saves the scores in the results store (set reference-render, area notes).
"""

import argparse
import sys
from pathlib import Path

import mir_eval
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import paths, reference, results as store, songs  # noqa: E402

RENDER = paths.OUT / "reference_render"
LEADS = ("synth lead", "reed", "brass")


def lab_notes(path, track=None):
    """[(start, end, pitch)] from a "start end pitch track" file, one track or all."""
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        f = line.split()
        if len(f) >= 3 and (track is None or (len(f) > 3 and int(float(f[3])) == track)):
            out.append((float(f[0]), float(f[1]), int(round(float(f[2])))))
    return out


def melody_track(song, kind):
    """(track index, [(start, end, pitch)]) of the song's reference melody, or (None, [])."""
    notes = reference.read_midi(songs.folder(song) / "reference.mid")[0]
    families = ("voice",) if kind == "voice" else LEADS
    count = {}
    for n in notes:
        if n.family in families:
            count[n.track] = count.get(n.track, 0) + 1
    if not count:
        return None, []
    track = max(count, key=count.get)
    return track, [(n.onset, n.offset, n.pitch) for n in notes if n.track == track]


def scores(ref, est):
    """{metric: value} for two [(start, end, pitch)] lists."""
    def arrays(ns, fold=False):
        ns = [n for n in ns if n[1] > n[0]]        # mir_eval rejects notes without length
        iv = np.array([(a, b) for a, b, _ in ns]).reshape(-1, 2)
        hz = mir_eval.util.midi_to_hz(np.array([60 + p % 12 if fold else p for _, _, p in ns], float))
        return iv, hz
    out = {}
    if not ref or not est:
        return {"melody_f1": 0.0, "melody_precision": 0.0, "melody_recall": 0.0, "melody_f1_offset": 0.0,
                "melody_f1_octave": 0.0}
    (ri, rp), (ei, ep) = arrays(ref), arrays(est)
    p, r, f, _ = mir_eval.transcription.precision_recall_f1_overlap(ri, rp, ei, ep, offset_ratio=None)
    out.update(melody_f1=f, melody_precision=p, melody_recall=r)
    out["melody_f1_offset"] = mir_eval.transcription.precision_recall_f1_overlap(ri, rp, ei, ep)[2]
    (ri, rp), (ei, ep) = arrays(ref, True), arrays(est, True)
    out["melody_f1_octave"] = mir_eval.transcription.precision_recall_f1_overlap(ri, rp, ei, ep, offset_ratio=None)[2]
    return out


def find_lab(labs, song):
    for f in (labs / song / "melody_full.lab", labs / f"{song}.lab"):
        if f.exists():
            return f
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song", nargs="*")
    ap.add_argument("--labs", type=Path, required=True, help="folder of the transcriptions (DIR/SONG/melody_full.lab or DIR/SONG.lab)")
    ap.add_argument("--ref", choices=("voice", "lead"), default="voice", help="the MIDI track taken as the melody")
    ap.add_argument("--est-track", type=int, help="score only this track of the lab (SheetSage2: 0 vocal, 1 instrumental)")
    ap.add_argument("--mode", default="band", help="mode the transcription belongs to, for the results store")
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    names = args.song or sorted(d.name for d in RENDER.iterdir() if d.is_dir() and find_lab(args.labs, d.name))
    total = {}
    for song in names:
        lab = find_lab(args.labs, song)
        if lab is None:
            print(f"{song:<24} no lab in {args.labs}")
            continue
        track, ref = melody_track(song, args.ref)
        if not ref:
            print(f"{song:<24} no {args.ref} track in the MIDI: skipped")
            continue
        est = lab_notes(lab, args.est_track)
        s = scores(ref, est)
        for k, v in s.items():
            total.setdefault(k, []).append(v)
        print(f"{song:<24} F1 {s['melody_f1']:.0%} (precision {s['melody_precision']:.0%}, recall {s['melody_recall']:.0%})"
              f"  with offsets {s['melody_f1_offset']:.0%}  any octave {s['melody_f1_octave']:.0%}"
              f"  ({len(est)} notes found, {len(ref)} in MIDI track {track})")
        if args.record:
            opts = f"ref {args.ref}" + (f", est track {args.est_track}" if args.est_track is not None else "")
            store.record(args.record, [store.row("reference-render", song, args.mode, "notes", m, v, len(ref),
                                                 reference=f"midi {args.ref}", options=opts, tool="melody_eval")
                                       for m, v in s.items()])
    if total:
        print(f"{'mean of ' + str(len(total['melody_f1'])) + ' songs':<24} " + "  ".join(f"{k} {np.mean(v):.0%}" for k, v in total.items()))


if __name__ == "__main__":
    main()
