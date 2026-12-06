"""Run Transkun (Yan & Duan, piano transcription, v2 weights from the pip package) on audio files.

Runs in its own environment (models/transkun; ncls left out, see pyproject.toml):
  uv run --project models/transkun models/transkun/run.py OUT_DIR AUDIO... [--mode whole|window]
      [--hop 0.5] [--lookahead 0.25] [--window 8]

Modes:
  whole  : the package's own segmented transcription over the file
  window : the live simulation: every `hop` seconds, the last `window` seconds received are
           transcribed and the notes whose onset lies in [t - lookahead - hop, t - lookahead)
           are kept (t: the newest audio)
Output per file: OUT_DIR/<stem>.json with notes [onset, offset, pitch, program 0, false], as
models/*/run.py, for scripts/compare_models.py.
"""

import argparse
import json
import time
from pathlib import Path

import librosa
import moduleconf
import numpy as np
import torch
import transkun

PRETRAINED = Path(transkun.__file__).parent / "pretrained"
DEVICE = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"


def synchronize():
    """Wait for the work queued on DEVICE (for timings)."""
    if DEVICE == "cuda":
        torch.cuda.synchronize()
    elif DEVICE == "mps":
        torch.mps.synchronize()


def load(device=DEVICE):
    conf_manager = moduleconf.parseFromFile(str(PRETRAINED / "2.0.conf"))
    model = conf_manager["Model"].module.TransKun(conf=conf_manager["Model"].config).to(device)
    ckpt = torch.load(PRETRAINED / "2.0.pt", map_location=device)
    model.load_state_dict(ckpt.get("best_state_dict", ckpt.get("state_dict")), strict=False)
    return model.eval()


def transcribe(model, audio, device=DEVICE):
    """(n, 2) float32 at model.fs -> [(onset, offset, pitch)]."""
    with torch.no_grad():
        notes = model.transcribe(torch.from_numpy(audio).to(device), discardSecondHalf=False)
    return [(n.start, n.end, n.pitch) for n in notes if n.pitch >= 21]  # pitches below 21 are pedals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("audio", type=Path, nargs="+")
    ap.add_argument("--mode", choices=["whole", "window"], default="whole")
    ap.add_argument("--hop", type=float, default=0.5)
    ap.add_argument("--lookahead", type=float, default=0.25)
    ap.add_argument("--window", type=float, default=8.0)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    model = load()
    fs = model.fs
    times = []
    for path in args.audio:
        y, _ = librosa.load(str(path), sr=fs, mono=False)
        audio = np.atleast_2d(y).T.astype(np.float32)
        if audio.shape[1] == 1:
            audio = np.repeat(audio, 2, 1)
        t0 = time.perf_counter()
        if args.mode == "whole":
            notes = transcribe(model, audio)
        else:
            hop, look, win = round(args.hop * fs), round(args.lookahead * fs), round(args.window * fs)
            padded = np.concatenate([np.zeros((win, 2), np.float32), audio, np.zeros((look + hop, 2), np.float32)])
            notes = []
            for t in range(hop, len(audio) + look + hop, hop):
                w0 = time.perf_counter()
                found = transcribe(model, padded[t:t + win])
                synchronize()
                times.append(time.perf_counter() - w0)
                start = (t - win) / fs
                lo, hi = (t - look - hop) / fs, (t - look) / fs
                notes += [(on + start, off + start, p) for on, off, p in found if lo <= on + start < hi]
        elapsed = time.perf_counter() - t0
        result = {"model": "transkun", "mode": args.mode, "file": str(path), "hop": args.hop,
                  "lookahead": args.lookahead, "window": args.window, "seconds": elapsed,
                  "infer_ms_per_window": float(np.median(times) * 1000) if times else None,
                  "notes": [[float(on), float(off), int(p), 0, False] for on, off, p in notes]}
        (args.out_dir / f"{path.stem}.json").write_text(json.dumps(result))
        print(f"{path.name}: {len(notes)} notes in {elapsed:.1f} s", flush=True)


if __name__ == "__main__":
    main()
