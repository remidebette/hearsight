"""Run YourMT3+ (YPTF.MoE+Multi, PS) on audio files and write notes as JSON.

Runs in its own environment (models/yourmt3, numpy 1.x / transformers 4.45):
  cd models/yourmt3
  uv run run.py OUT_DIR AUDIO... [--mode whole|window] [--hop 0.5] [--lookahead 0.25]

Modes:
  whole  : the demo app's method, consecutive 2.048 s segments stitched with ties
  window : the live-engine simulation, a 2.048 s window (the model's input size)
           every `hop` seconds, keeping only notes whose onset lies in
           [t - lookahead - hop, t - lookahead), where t is the newest audio time

Output per file: OUT_DIR/<stem>.json with notes [onset, offset, pitch, program, is_drum].
"""

import argparse
import contextlib
import io
import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

import librosa
import numpy as np
import torch

HERE = Path(__file__).resolve().parent
SPACE = HERE / "space"
sys.path.insert(0, str(SPACE / "amt" / "src"))
sys.path.insert(0, str(SPACE))

CHECKPOINT = "mc13_256_g4_all_v7_mt3f_sqr_rms_moe_wf4_n8k2_silu_rope_rp_b80_ps2@model.ckpt"
ARGS = [CHECKPOINT, "-p", "2024", "-tk", "mc13_full_plus_256", "-dec", "multi-t5",
        "-nl", "26", "-enc", "perceiver-tf", "-sqr", "1", "-ff", "moe",
        "-wf", "4", "-nmoe", "8", "-kmoe", "2", "-act", "silu", "-epe", "rope",
        "-rp", "1", "-ac", "spec", "-hop", "300", "-atc", "1", "-pr", "16"]


def load():
    """The model on the GPU. Also loaded by band mode (models/band/notes_worker.py, scripts/note_strategies.py),
    which reads this file by its path (band mode has a run.py of its own): the working directory is the caller's
    again on return."""
    cwd = os.getcwd()
    os.chdir(SPACE)  # checkpoint paths in the config are relative to the Space root
    try:
        from model_helper import load_model_checkpoint
        with contextlib.redirect_stdout(io.StringIO()):
            model = load_model_checkpoint(args=ARGS, device="cpu")
        return model.to("cuda").eval()
    finally:
        os.chdir(cwd)


def decode(model, segments, starts, bsz):
    """Token decoding for audio segments -> list of per-segment token arrays per channel."""
    x = torch.from_numpy(np.stack(segments).astype("float32")).unsqueeze(1).to("cuda")
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):
        pred, _ = model.inference_file(bsz=bsz, audio_segments=x)
    return pred


def to_notes(model, pred_token_arr, starts):
    from utils.event2note import merge_zipped_note_events_and_ties_to_notes
    from utils.note2event import mix_notes
    tm = model.task_manager
    per_channel = []
    for ch in range(tm.num_decoding_channels):
        arr_ch = [a[:, ch, :] for a in pred_token_arr]
        zipped, _, _ = tm.detokenize_list_batches(arr_ch, starts, return_events=True)
        notes, _ = merge_zipped_note_events_and_ties_to_notes(zipped)
        per_channel.append(notes)
    return mix_notes(per_channel)


def whole(model, audio, seg, sr, bsz):
    n = int(np.ceil(len(audio) / seg))
    padded = np.pad(audio, (0, n * seg - len(audio)))
    segments = [padded[i * seg:(i + 1) * seg] for i in range(n)]
    starts = [i * seg / sr for i in range(n)]
    return to_notes(model, decode(model, segments, starts, bsz), starts)


def window(model, audio, seg, sr, hop_s, look_s, bsz):
    hop = round(hop_s * sr)
    look = round(look_s * sr)
    ext = np.concatenate([np.zeros(seg), audio, np.zeros(look + 2 * hop)])
    times = list(range(hop, len(audio) + look + 2 * hop, hop))  # newest audio time, in samples
    kept = []
    for b in range(0, len(times), bsz):
        batch_t = times[b:b + bsz]
        segments = [ext[t:t + seg] for t in batch_t]  # real audio [t - seg, t)
        pred = decode(model, segments, None, bsz)[0]  # (B, C, L), one batch
        for j, t in enumerate(batch_t):
            start = (t - seg) / sr  # negative for the first windows, which the decoder rejects:
            notes = to_notes(model, [pred[j:j + 1]], [0.0])  # decode from 0, then shift
            lo, hi = (t - look - hop) / sr, (t - look) / sr
            kept += [replace(n, onset=n.onset + start, offset=n.offset + start)
                     for n in notes if lo <= n.onset + start < hi]
    return kept


def time_one_window(model, seg, runs=10):
    x = [np.random.randn(seg).astype("float32") * 0.05]
    for _ in range(2):
        decode(model, x, None, 1)
    ts = []
    for _ in range(runs):
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        decode(model, x, None, 1)
        torch.cuda.synchronize()
        ts.append((time.perf_counter() - t0) * 1000)
    return float(np.median(ts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("audio", type=Path, nargs="+")
    ap.add_argument("--mode", choices=["whole", "window"], default="whole")
    ap.add_argument("--hop", type=float, default=0.5)
    ap.add_argument("--lookahead", type=float, default=0.25)
    ap.add_argument("--batch", type=int, default=16)
    args = ap.parse_args()
    audio_paths = [p.resolve() for p in args.audio]
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    model = load()
    sr = model.audio_cfg["sample_rate"]
    seg = model.audio_cfg["input_frames"]
    ms = time_one_window(model, seg)
    print(f"one 2.048 s window: {ms:.0f} ms", flush=True)

    for path in audio_paths:
        audio, _ = librosa.load(str(path), sr=sr, mono=True)
        t0 = time.perf_counter()
        if args.mode == "whole":
            notes = whole(model, audio, seg, sr, args.batch)
        else:
            notes = window(model, audio, seg, sr, args.hop, args.lookahead, args.batch)
        elapsed = time.perf_counter() - t0
        result = {
            "model": "yourmt3", "mode": args.mode, "file": str(path),
            "hop": args.hop, "lookahead": args.lookahead, "window": seg / sr,
            "infer_ms_per_window": ms, "seconds": elapsed,
            "notes": [[n.onset, n.offset, n.pitch, n.program, bool(n.is_drum)] for n in notes],
        }
        (out_dir / f"{path.stem}.json").write_text(json.dumps(result))
        print(f"{path.name}: {len(notes)} notes in {elapsed:.1f} s", flush=True)


if __name__ == "__main__":
    main()
