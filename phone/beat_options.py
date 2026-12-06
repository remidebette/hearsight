"""Ways to make Beat This! fit a phone's live budget, scored on the rendered band songs: beat F and
downbeat F (mir_eval, ±70 ms, after the first loop, as scripts/band_test.py scores them).

Band mode runs Beat This! on the last 10 s at every step (6,144 samples, 279 ms); on the Pixel 9
Pro XL one run takes 512 ms (PLAN.md, Phones). The options: run it every 2nd or 3rd step (its beats
then come up to one more step late), on a shorter window (less to compute, less context), or with
16-bit weights (what the phone's GPU can use). Each is band mode's live window (models/band/run.py,
Beats.window: only received audio, frames committed `look` before the newest) on the PC's GPU.

Usage (band mode's environment):
  uv run --project models/band phone/beat_options.py [--root PATH] [--only NAME ...]
"""

import argparse
import importlib
import json
import sys
from pathlib import Path

import librosa
import mir_eval
import numpy as np
import torch

HERE = Path(__file__).resolve().parent
STEP = 6144 / 22050  # band mode's live step, s
LOOK = 0.3  # live.py's beat lookahead, s

# name: (window s, steps between runs, 16-bit weights)
OPTIONS = {
    "now: 10 s, every step": (10.0, 1, False),
    "10 s, every 2nd step": (10.0, 2, False),
    "10 s, every 3rd step": (10.0, 3, False),
    "7.5 s, every step": (7.5, 1, False),
    "5 s, every step": (5.0, 1, False),
    "5 s, every 2nd step": (5.0, 2, False),
    "10 s, every step, 16-bit": (10.0, 1, True),
}


def first_loop_end(chords):  # scripts/band_test.py's
    labels = [c[2] for c in chords]
    for p in range(1, len(labels)):
        if all(labels[i] == labels[i + p] for i in range(len(labels) - p)):
            return chords[p][0]
    return 0.0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=HERE.parent)
    ap.add_argument("--only", nargs="+")
    args = ap.parse_args()
    sys.path.insert(0, str(args.root / "models" / "band"))
    band = importlib.import_module("run")
    beats = band.Beats()
    songs = sorted((args.root / "data" / "band").glob("*.wav"))
    songs = [s for s in songs if not args.only or s.stem in args.only]
    audio = {s.stem: librosa.load(str(s), sr=22050, mono=True)[0] for s in songs}
    truth = {s.stem: json.loads(s.with_suffix(".json").read_text()) for s in songs}
    model32 = beats.frames.model
    print(f"{len(songs)} rendered songs; beat delay = steps x {STEP * 1000:.0f} ms + {LOOK * 1000:.0f} ms lookahead + the run")
    print("| Option | Beat F | Downbeat F | Worst song beat F | Beat delay before the run |")
    print("|---|---|---|---|---|")
    for name, (win, every, half) in OPTIONS.items():
        if half:
            beats.frames.model = model32.half()
            run = beats.frames.model.forward
            beats.frames.model.forward = lambda x, run=run: {k: v.float() for k, v in run(x.half()).items()}
        bf, df = [], []
        for s in songs:
            b, d = beats.window(audio[s.stem], win, every * STEP, LOOK)
            warm = first_loop_end(truth[s.stem]["chords"])
            ref_b = np.array([t for t in truth[s.stem]["beats"] if t >= warm])
            ref_d = np.array([t for t in truth[s.stem]["downbeats"] if t >= warm])
            bf.append(mir_eval.beat.f_measure(ref_b, np.array([t for t in b if t >= warm])))
            df.append(mir_eval.beat.f_measure(ref_d, np.array([t for t in d if t >= warm])))
        if half:
            beats.frames.model = model32.float()
            del beats.frames.model.forward
        print(f"| {name} | {100 * np.mean(bf):.1f}% | {100 * np.mean(df):.1f}% | {100 * min(bf):.1f}% | "
              f"{(every * STEP + LOOK) * 1000:.0f} ms |", flush=True)


if __name__ == "__main__":
    with torch.inference_mode():
        main()
