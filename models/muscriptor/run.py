"""Run MuScriptor (Mirelo x Kyutai, 2026; weights CC BY-NC 4.0, gated on Hugging Face) on audio files.

Runs in its own environment (models/muscriptor); the weights download on first use into
~/.cache/muscriptor (small: 412 MB) after accepting their terms on Hugging Face and logging in
(`uvx --from huggingface_hub hf auth login`):
  uv run --project models/muscriptor models/muscriptor/run.py OUT_DIR AUDIO... [--size small]
      [--mode whole|window] [--hop 1.0] [--lookahead 0.5]

Modes:
  whole  : the package's own transcription: consecutive 5 s chunks, each decoded with the notes
           still sounding from the previous one forced in ("prelude forcing")
  window : the live simulation: every `hop` seconds the last 5 s received are transcribed on their
           own, and the notes whose onset lies in [t - lookahead - hop, t - lookahead) are kept
Output per file: OUT_DIR/<stem>.json with notes [onset, offset, pitch, program, is_drum], as
models/*/run.py, for scripts/compare_models.py and scripts/midi_eval.py.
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
from muscriptor import NoteEndEvent, NoteStartEvent, TranscriptionModel

SR = 16000
CHUNK = 5.0


def notes_from(model, events):
    """Note events -> [(onset, offset, pitch, program, is_drum)] (open notes end at their onset)."""
    out, open_ = [], {}
    for ev in events:
        if isinstance(ev, NoteStartEvent):
            open_[ev.index] = ev
        elif isinstance(ev, NoteEndEvent):
            s = ev.start_event
            open_.pop(s.index, None)
            drum = "drum" in s.instrument.lower()
            out.append((s.start_time, ev.end_time, s.pitch, -1 if drum else model._program_for_instrument(s.instrument), drum))
    for s in open_.values():
        drum = "drum" in s.instrument.lower()
        out.append((s.start_time, s.start_time + 0.1, s.pitch, -1 if drum else model._program_for_instrument(s.instrument), drum))
    return sorted(out)


def transcribe(model, audio):
    with contextlib.redirect_stderr(io.StringIO()):  # its per-chunk timing prints
        return notes_from(model, model.transcribe((torch.from_numpy(audio)[None], SR)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("audio", type=Path, nargs="+")
    ap.add_argument("--size", default="small")
    ap.add_argument("--mode", choices=["whole", "window"], default="whole")
    ap.add_argument("--hop", type=float, default=1.0)
    ap.add_argument("--lookahead", type=float, default=0.5)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    model = TranscriptionModel.load_model(args.size)
    for path in args.audio:
        audio, _ = librosa.load(str(path), sr=SR, mono=True)
        audio = audio.astype(np.float32)
        t0, times = time.perf_counter(), []
        if args.mode == "whole":
            notes = transcribe(model, audio)
        else:
            hop, look, win = round(args.hop * SR), round(args.lookahead * SR), round(CHUNK * SR)
            padded = np.concatenate([np.zeros(win, np.float32), audio, np.zeros(look + hop, np.float32)])
            notes = []
            for t in range(hop, len(audio) + look + hop, hop):
                w0 = time.perf_counter()
                found = transcribe(model, padded[t:t + win])
                times.append(time.perf_counter() - w0)
                start = (t - win) / SR
                lo, hi = (t - look - hop) / SR, (t - look) / SR
                notes += [(on + start, off + start, p, prog, d) for on, off, p, prog, d in found if lo <= on + start < hi]
        elapsed = time.perf_counter() - t0
        result = {"model": f"muscriptor-{args.size}", "mode": args.mode, "file": str(path), "hop": args.hop,
                  "lookahead": args.lookahead, "seconds": elapsed,
                  "infer_ms_per_window": float(np.median(times) * 1000) if times else None,
                  "notes": [[float(on), float(off), int(p), int(prog), bool(d)] for on, off, p, prog, d in notes]}
        (args.out_dir / f"{path.stem}.json").write_text(json.dumps(result))
        per = f", {np.median(times) * 1000:.0f} ms per window" if times else ""
        print(f"{path.name}: {len(notes)} notes in {elapsed:.1f} s{per}", flush=True)


if __name__ == "__main__":
    main()
