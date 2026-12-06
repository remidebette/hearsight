"""Run Spotify's Basic Pitch (ONNX) on audio files and write notes as JSON.

Runs in its own environment (models/basicpitch, no TensorFlow):
  cd models/basicpitch
  uv run run.py OUT_DIR AUDIO... [--mode whole|window] [--hop 0.1] [--lookahead 0.1]

Modes:
  whole  : the package's own predict() (2 s windows, 30-frame overlap)
  window : the live-engine simulation, the model's 2 s window every `hop` seconds;
           a `hop`-long slice of frames ending `lookahead` before the newest audio is
           committed, the slices are stitched, then turned into notes with the
           package's note creation (default thresholds)

Basic Pitch does not identify instruments: program is -1 for every note.
Output per file: OUT_DIR/<stem>.json with notes [onset, offset, pitch, program, is_drum].
"""

import argparse
import json
import time
import warnings
from pathlib import Path

import librosa
import numpy as np

warnings.filterwarnings("ignore", category=UserWarning)  # pkg_resources deprecation in resampy
from basic_pitch import ICASSP_2022_MODEL_PATH  # noqa: E402
from basic_pitch.constants import ANNOT_N_FRAMES, AUDIO_N_SAMPLES, AUDIO_SAMPLE_RATE, FFT_HOP  # noqa: E402
from basic_pitch.inference import Model, predict  # noqa: E402
from basic_pitch.note_creation import output_to_notes_polyphonic  # noqa: E402

ONSET_THRESH, FRAME_THRESH = 0.5, 0.3  # predict() defaults
MIN_NOTE_LEN = int(np.round(127.70 / 1000 * (AUDIO_SAMPLE_RATE / FFT_HOP)))
SECONDS_PER_FRAME = FFT_HOP / AUDIO_SAMPLE_RATE


def whole(model, path):
    _, _, events = predict(str(path), model)
    return [[float(s), float(e), int(p), -1, False] for s, e, p, *_ in events]


def window(model, audio, hop_s, look_s, bsz=32):
    hop_f = max(1, round(hop_s / SECONDS_PER_FRAME))
    look_f = round(look_s / SECONDS_PER_FRAME)
    nf = ANNOT_N_FRAMES
    n_frames = len(audio) // FFT_HOP + 1
    # Window starts are multiples of FFT_HOP so window frames land on the global frame grid.
    # Index into ext = real index + AUDIO_N_SAMPLES (silence before the start).
    lead = (AUDIO_N_SAMPLES // FFT_HOP + 1) * FFT_HOP
    ext = np.concatenate([np.zeros(lead), audio, np.zeros(AUDIO_N_SAMPLES + (look_f + 2 * hop_f) * FFT_HOP)]).astype(np.float32)
    starts = list(range(-lead + hop_f * FFT_HOP, len(audio) + (look_f + hop_f) * FFT_HOP, hop_f * FFT_HOP))

    out = {k: np.zeros((n_frames, 88 if k != "contour" else 264), np.float32) for k in ("note", "onset", "contour")}
    lo = nf - look_f - hop_f
    for b in range(0, len(starts), bsz):
        batch_s = starts[b:b + bsz]
        x = np.stack([ext[s + lead:s + lead + AUDIO_N_SAMPLES] for s in batch_s])[..., None]
        pred = model.predict(x)
        for j, s in enumerate(batch_s):
            g0 = s // FFT_HOP + lo  # global frame of the first committed window frame
            a, z = max(g0, 0), min(g0 + hop_f, n_frames)
            if a < z:
                for k in out:
                    out[k][a:z] = pred[k][j, lo + (a - g0):lo + (z - g0)]

    notes = output_to_notes_polyphonic(
        out["note"], out["onset"], onset_thresh=ONSET_THRESH, frame_thresh=FRAME_THRESH,
        min_note_len=MIN_NOTE_LEN, infer_onsets=True, max_freq=None, min_freq=None, melodia_trick=True)
    return [[s * SECONDS_PER_FRAME, e * SECONDS_PER_FRAME, int(p), -1, False] for s, e, p, *_ in notes]


def time_one_window(model, runs=20):
    x = (np.random.randn(1, AUDIO_N_SAMPLES, 1) * 0.05).astype(np.float32)
    model.predict(x)
    ts = []
    for _ in range(runs):
        t0 = time.perf_counter()
        model.predict(x)
        ts.append((time.perf_counter() - t0) * 1000)
    return float(np.median(ts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("audio", type=Path, nargs="+")
    ap.add_argument("--mode", choices=["whole", "window"], default="whole")
    ap.add_argument("--hop", type=float, default=0.1)
    ap.add_argument("--lookahead", type=float, default=0.1)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    model = Model(ICASSP_2022_MODEL_PATH)
    ms = time_one_window(model)
    print(f"one {AUDIO_N_SAMPLES / AUDIO_SAMPLE_RATE:.2f} s window (CPU, ONNX): {ms:.1f} ms", flush=True)

    for path in args.audio:
        t0 = time.perf_counter()
        if args.mode == "whole":
            notes = whole(model, path)
        else:
            audio, _ = librosa.load(str(path), sr=AUDIO_SAMPLE_RATE, mono=True)
            notes = window(model, audio, args.hop, args.lookahead)
        elapsed = time.perf_counter() - t0
        result = {
            "model": "basicpitch", "mode": args.mode, "file": str(path.resolve()),
            "hop": args.hop, "lookahead": args.lookahead, "window": AUDIO_N_SAMPLES / AUDIO_SAMPLE_RATE,
            "infer_ms_per_window": ms, "seconds": elapsed, "notes": notes,
        }
        (args.out_dir / f"{path.stem}.json").write_text(json.dumps(result))
        print(f"{path.name}: {len(notes)} notes in {elapsed:.1f} s", flush=True)


if __name__ == "__main__":
    main()
