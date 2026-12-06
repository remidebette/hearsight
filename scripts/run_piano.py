"""Run the ByteDance piano model on audio files and write notes as JSON (same format as models/*/run.py).

Usage:
  uv run scripts/run_piano.py OUT_DIR AUDIO... [--mode whole|window] [--window 2] [--hop 0.1] [--lookahead 0.1]

Output per file: OUT_DIR/<stem>.json with notes [onset, offset, pitch, program, is_drum].
"""

import argparse
import contextlib
import io
import json
import sys
import time
from pathlib import Path

import librosa
import numpy as np
import torch
from piano_transcription_inference import PianoTranscription

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight.piano_engine import (FRAME_SAMPLES, SAMPLE_RATE, batch_device, load_model,  # noqa: E402
                                   package_device, record_graph, sliding_window_outputs, to_notes, window_model)

CHECKPOINT = ROOT / "data" / "note_F1=0.9677_pedal_F1=0.9186.pth"


def window_ms(model, window_s, runs=30):
    """Live-engine cost of one window: replayed as a CUDA graph on CUDA (see scripts/offline_test.py); elsewhere
    through the live engine's own model (piano_engine.window_model: the note half through Core ML on a Mac).
    -> (median ms, what ran)."""
    win = round(window_s * SAMPLE_RATE)
    ts = []
    if torch.cuda.is_available():
        graph, _ = record_graph(model, torch.zeros(1, win, device="cuda"))
        for _ in range(runs):
            torch.cuda.synchronize()
            t0 = time.perf_counter()
            graph.replay()
            torch.cuda.synchronize()
            ts.append((time.perf_counter() - t0) * 1000)
        return float(np.median(ts)), "CUDA graph"
    live = window_model(CHECKPOINT, win)
    audio = (np.random.default_rng(0).standard_normal(win) * 0.1).astype(np.float32)
    for _ in range(runs):
        t0 = time.perf_counter()
        live.run(audio, 0, win // FRAME_SAMPLES)
        ts.append((time.perf_counter() - t0) * 1000)
    return float(np.median(ts)), type(live).__name__


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("audio", type=Path, nargs="+")
    ap.add_argument("--mode", choices=["whole", "window"], default="whole")
    ap.add_argument("--window", type=float, default=2.0)
    ap.add_argument("--hop", type=float, default=0.1)
    ap.add_argument("--lookahead", type=float, default=0.1)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    device = batch_device()  # the windows in batches: CUDA, else the Apple GPU (MPS), else the CPU
    model = load_model(CHECKPOINT, device)
    if args.mode == "whole":
        with contextlib.redirect_stdout(io.StringIO()):
            whole_file = PianoTranscription(device=package_device(), checkpoint_path=str(CHECKPOINT))
    ms, ran = window_ms(model, args.window)
    print(f"one {args.window:g} s window ({ran}): {ms:.1f} ms", flush=True)

    for path in args.audio:
        audio, _ = librosa.load(str(path), sr=SAMPLE_RATE, mono=True)
        t0 = time.perf_counter()
        if args.mode == "whole":
            with contextlib.redirect_stdout(io.StringIO()):
                events = whole_file.transcribe(audio, None)["est_note_events"]
        else:
            out = sliding_window_outputs(model, audio, window_s=args.window, hop_s=args.hop,
                                         lookaheads_s=(args.lookahead,), batch_size=32, device=device)[args.lookahead]
            events = to_notes(out)[0]
        notes = [[float(e["onset_time"]), float(e["offset_time"]), int(e["midi_note"]), 0, False] for e in events]
        elapsed = time.perf_counter() - t0
        result = {
            "model": "piano", "mode": args.mode, "file": str(path.resolve()), "hop": args.hop,
            "lookahead": args.lookahead, "window": args.window, "infer_ms_per_window": ms,
            "seconds": elapsed, "notes": notes,
        }
        (args.out_dir / f"{path.stem}.json").write_text(json.dumps(result))
        print(f"{path.name}: {len(notes)} notes in {elapsed:.1f} s", flush=True)


if __name__ == "__main__":
    main()
