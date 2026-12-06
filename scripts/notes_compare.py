"""Compare band mode's live notes with YourMT3+ on the whole song (its best case), on a capture.

Band mode's notes come from the YourMT3+ worker (models/band/notes_worker.py): a 2.048 s window
decoded every 0.25 s or more (paced by decode time), keeping new onsets. This feeds a capture to
the worker exactly as live (same pacing, measured decode times) and matches its notes against the
whole-song decoding (models/yourmt3/run.py --mode whole, consecutive segments stitched):
  recall     share of whole-song notes the live worker also found (same pitch, onset within 50 ms)
  extra      live notes the whole-song decoding doesn't have
per display family (keys, bass, guitar, voice...), as the page groups them, and in total.

Usage (band environment; run the whole-song decoding first, into <private>/out/ymt3_whole/<song>/):
  cd models/yourmt3 && uv run run.py ../../out/ymt3_whole/SONG <private>/songs/SONG/capture.wav --mode whole
  uv run --project models/band scripts/notes_compare.py SONG [--no-graph] [--hop 0.25] [--duty 0.7]
SONG is a song name (<private>/songs/SONG/, hearsight/songs.py) or an audio file.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "models" / "band"))
from hearsight import paths, songs  # noqa: E402
from notes import SR, StreamingNotes, family  # noqa: E402


def whole_notes(audio):
    """YourMT3+'s whole-song notes for a recording: <private>/out/ymt3_whole/<song>/<file>.json (run.py's
    output when given that folder)."""
    path = paths.OUT / "ymt3_whole" / songs.name(audio) / f"{Path(audio).stem}.json"
    return [(on, p, family(prog, False)) for on, off, p, prog, drum in json.loads(path.read_text())["notes"] if not drum]


class EveryDecode(StreamingNotes):
    """The worker's notes, and the time of every decode (StreamingNotes keeps the last 20)."""
    def __init__(self, **options):
        self.decodes = []
        super().__init__(**options)

    def on_message(self, msg):
        if "decode" in msg:
            self.decodes.append(msg["decode"])
        super().on_message(msg)


def live_notes(audio, args):
    """Notes from the worker fed `audio` (16 kHz) in 20 ms blocks, 3 s of silence after (the last notes come
    out): [(onset, pitch, family)], [decode s]."""
    worker = EveryDecode(hop_s=args.hop, lookahead_s=args.lookahead, duty=getattr(args, "duty", 0.7),
                         extra=["--no-graph"] if args.no_graph else [])
    worker.play(audio)
    return [(n["onset"], n["pitch"], n["family"]) for n in worker.take() if "pitch" in n], worker.decodes


def match(ref, est, tol=0.05):
    """Greedy one-to-one matching on pitch and onset: matched flags for ref and est."""
    used = np.zeros(len(est), bool)
    by_pitch = {}
    for j, (on, p, _) in enumerate(est):
        by_pitch.setdefault(p, []).append(j)
    hit = []
    for on, p, _ in ref:
        best = None
        for j in by_pitch.get(p, []):
            if not used[j] and abs(est[j][0] - on) <= tol and (best is None or abs(est[j][0] - on) < abs(est[best][0] - on)):
                best = j
        if best is not None:
            used[best] = True
        hit.append(best is not None)
    return np.array(hit), used


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song", help="song name (songs/<song>/ in the private folder) or audio file")
    ap.add_argument("--hop", type=float, default=0.25)
    ap.add_argument("--lookahead", type=float, default=0.1)
    ap.add_argument("--duty", type=float, default=0.7, help="the worker's largest share of time spent decoding")
    ap.add_argument("--no-graph", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    args.audio = songs.file(args.song, "capture.wav")
    ref = whole_notes(args.audio)
    audio, _ = librosa.load(str(args.audio), sr=SR, mono=True)
    est, timing = live_notes(audio, args)
    hit, used = match(ref, est)
    fams = Counter(f for _, _, f in ref) + Counter(f for _, _, f in est)
    t = np.array(timing)
    print(f"{songs.name(args.audio)}: live worker ({'original' if args.no_graph else 'graph'} decoder, hop {args.hop} s), "
          f"{len(t)} decodes, median {np.median(t) * 1000:.0f} ms, max {t.max() * 1000:.0f} ms")
    print(f"{'family':<9}{'whole-song':>11}{'live':>7}{'recall':>8}{'extra':>7}")
    for f in sorted(fams, key=lambda f: -fams[f]):
        r = [h for h, n in zip(hit, ref) if n[2] == f]
        e = [u for u, n in zip(used, est) if n[2] == f]
        print(f"{f:<9}{len(r):>11}{len(e):>7}{(np.mean(r) if r else 0):>8.1%}{sum(1 for u in e if not u):>7}")
    print(f"{'all':<9}{len(ref):>11}{len(est):>7}{np.mean(hit):>8.1%}{int((~used).sum()):>7}")


if __name__ == "__main__":
    main()
