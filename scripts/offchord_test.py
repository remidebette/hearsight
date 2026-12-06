"""Is the live page's "off the chord" widget noisy? Keys mode on a recording, as live.

Usage:
  uv run scripts/offchord_test.py my_song [other_song | FILE ...] [--seconds N] [--fresh]

Runs keys mode (the piano model and hearsight/analysis.py, as scripts/live_piano.py does: 20 ms
blocks, no future audio, provisional chords) on each recording and records what the widget is fed
block by block: notes, chords, key. The widget (hearsight/offchord.py) is then
replayed with several settings (`strikes`: times a pitch class must be struck within the chord;
`hold`: or one note held that long; `settle`: a note counts only once it has been heard that
long, so the next chord's notes have less time to be counted before the display changes), and for
each one reports:
  off/chord      notes off the chord listed per chord shown (mean; share of chords with none,
                 with 3 or more)
  outside        share of the listed notes outside the key's scale, and the share of those with
                 a reason (leading tone, blue note, approach) rather than plain "chromatic"
  late           share of listed notes that only got there from notes struck after the next
                 chord began (heard before the display changed): noise the live delay makes
  events/min     "harmony" events sent to the page

What the widget is fed is kept in <private>/out/offchord_test/ (--fresh records it again).
"""

import argparse
import pickle
import sys
from collections import Counter
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import paths, songs  # noqa: E402
from hearsight.analysis import Analyzer, feed_live  # noqa: E402
from hearsight.live_piano import LivePianoTranscriber  # noqa: E402
from hearsight.offchord import OffChordNotes  # noqa: E402
from hearsight.piano_engine import SAMPLE_RATE  # noqa: E402

CHECKPOINT = ROOT / "data" / "note_F1=0.9677_pedal_F1=0.9186.pth"
# (strikes, hold s or None, settle s); the default is (2, None, 0.3)
SETTINGS = [(1, None, 0.0), (2, None, 0.0), (2, 0.5, 0.0), (2, None, 0.3), (2, None, 0.6), (2, 0.5, 0.3), (2, 0.5, 0.6)]


def record(path, seconds):
    """[(now, [(kind, pitch, time)], [(name, root, quality, pcs, time, refines)], (tonic, scale, names))]
    per 20 ms block, and the length in seconds."""
    engine = LivePianoTranscriber(CHECKPOINT)
    a = Analyzer(provisional=True)
    audio, _ = librosa.load(path, sr=SAMPLE_RATE, mono=True, duration=seconds or None)
    audio = np.concatenate([audio, np.zeros(SAMPLE_RATE, np.float32)])
    blocks = []
    for events, now, changes in feed_live(engine, a, audio):
        blocks.append((now, [(e.kind, e.pitch, e.time) for e in events],
                       [(a.chord_name(c.chord), c.chord.root if c.chord else None, c.chord.quality if c.chord else None,
                         sorted(c.chord.pitch_classes) if c.chord else [], c.time, c.refines) for c in changes],
                       (int(a.key.choice[0]) if a.key.key else None, list(a.key.scale), list(a.key.names))))
    return blocks, len(audio) / SAMPLE_RATE


def replay(blocks, strikes, hold, settle):
    off = OffChordNotes(hold_s=hold, strikes=strikes, settle_s=settle)
    segments = {}  # since -> {"pcs", "shown": {pc: role}, "outside": set, "explained": set}
    order, events, notes = [], 0, []
    for now, evs, changes, key in blocks:
        for kind, pitch, t in evs:
            if kind == "on":
                off.note_on(pitch, pitch, t)
                notes.append([pitch, t, None])
            else:
                off.note_off(pitch, t)
                for n in reversed(notes):
                    if n[0] == pitch and n[2] is None:
                        n[2] = t
                        break
        off.set_key(*key)
        for name, root, quality, pcs, t, refines in changes:
            off.set_chord(name, root, quality, pcs, t, refines)
        ev = off.event(now)
        if ev:
            events += 1
        c = off.chord
        if c is None or off.key is None:
            continue
        seg = segments.get(c["since"])
        if seg is None:
            seg = segments[c["since"]] = {"pcs": c["pcs"], "shown": {}, "scale": off.key[2]}
            order.append(c["since"])
        seg["pcs"] = c["pcs"]
        if ev:
            for n in ev["notes"]:
                seg["shown"][n["pc"]] = n["role"]
    # Late: listed only thanks to notes struck once the next chord had begun
    late = total = 0
    for i, since in enumerate(order):
        end = order[i + 1] if i + 1 < len(order) else float("inf")
        seg = segments[since]
        for pc in seg["shown"]:
            total += 1
            own = [n for n in notes if n[0] % 12 == pc and since - off.early_s <= n[1] < end]
            ok = len(own) >= strikes or hold is not None and any(
                (n[2] if n[2] is not None else n[1]) - n[1] >= hold for n in own)
            late += not ok
    shown = [seg["shown"] for seg in segments.values()]
    entries = [(pc, role, pc not in seg["scale"]) for seg in segments.values() for pc, role in seg["shown"].items()]
    outside = [e for e in entries if e[2]]
    return {"chords": len(shown), "per_chord": np.mean([len(s) for s in shown]) if shown else 0.0,
            "none": np.mean([not s for s in shown]) if shown else 0.0,
            "many": np.mean([len(s) >= 3 for s in shown]) if shown else 0.0,
            "outside": len(outside) / max(len(entries), 1),
            "explained": np.mean([e[1] != "chromatic" for e in outside]) if outside else float("nan"),
            "late": late / max(total, 1), "events": events,
            "roles": Counter(e[1] for e in entries)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="+")
    ap.add_argument("--seconds", type=float, default=0)
    ap.add_argument("--fresh", action="store_true", help="run the model again even if the recording is cached")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    for song in args.songs:
        path = songs.file(song, "capture.wav")
        cache = paths.OUT / "offchord_test" / f"{songs.name(path)}_{args.seconds:g}.pkl"
        if cache.exists() and not args.fresh:
            blocks, length = pickle.loads(cache.read_bytes())
        else:
            blocks, length = record(path, args.seconds)
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_bytes(pickle.dumps((blocks, length)))
        print(f"\n{songs.name(path)} ({length:.0f} s)")
        print(f"{'strikes':>7} {'hold':>5} {'settle':>6} {'chords':>6} {'off/chord':>9} {'none':>5} {'≥3':>5} {'outside':>7} "
              f"{'explained':>9} {'late':>5} {'ev/min':>6}  roles")
        for strikes, hold, settle in SETTINGS:
            r = replay(blocks, strikes, hold, settle)
            roles = ", ".join(f"{k} {v}" for k, v in r["roles"].most_common())
            print(f"{strikes:>7} {'-' if hold is None else hold:>5} {settle:>6} {r['chords']:>6} {r['per_chord']:>9.2f} {r['none']:>5.0%} "
                  f"{r['many']:>5.0%} {r['outside']:>7.0%} {r['explained']:>9.0%} {r['late']:>5.0%} "
                  f"{60 * r['events'] / length:>6.1f}  {roles}")


if __name__ == "__main__":
    main()
