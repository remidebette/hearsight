"""Offline piano transcription test (on the GPU with CUDA; on the CPU and Core ML elsewhere).

Usage:
  uv run scripts/offline_test.py [audio_file] [--truth notes.json]

Defaults to the synthetic clip from make_test_clip.py and its answer key.
Writes out/<name>.mid, prints note accuracy (if an answer key is given) and
benchmarks the model on 4 s windows, the size planned for real-time use.
"""

import argparse
import json
import sys
import time
from pathlib import Path

import librosa
import numpy as np
import torch
from piano_transcription_inference import PianoTranscription, sample_rate

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight.piano_engine import FRAME_SAMPLES, package_device, record_graph, window_model  # noqa: E402

CHECKPOINT = ROOT / "data" / "note_F1=0.9677_pedal_F1=0.9186.pth"
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def note_name(pitch):
    return f"{NOTE_NAMES[pitch % 12]}{pitch // 12 - 1}"


def score(est, truth, tol=0.05):
    """Onset-only note F1: same pitch and onset within `tol` seconds (mir_eval convention)."""
    used = set()
    hits, errors = [], []
    for t in truth:
        best = None
        for i, e in enumerate(est):
            if i in used or e["pitch"] != t["pitch"]:
                continue
            d = abs(e["onset"] - t["onset"])
            if d <= tol and (best is None or d < best[1]):
                best = (i, d)
        if best:
            used.add(best[0])
            hits.append(best[1])
        else:
            errors.append(f"missed {note_name(t['pitch'])} at {t['onset']:.2f}s")
    for i, e in enumerate(est):
        if i not in used:
            errors.append(f"extra  {note_name(e['pitch'])} at {e['onset']:.2f}s")
    p = len(hits) / max(len(est), 1)
    r = len(hits) / max(len(truth), 1)
    f1 = 2 * p * r / max(p + r, 1e-9)
    return p, r, f1, (np.mean(hits) * 1000 if hits else float("nan")), errors


def sync():
    if torch.cuda.is_available():
        torch.cuda.synchronize()


def time_ms(fn, runs=50):
    times = []
    for i in range(runs + 5):
        sync()
        t0 = time.perf_counter()
        fn()
        sync()
        if i >= 5:  # skip warm-up
            times.append((time.perf_counter() - t0) * 1000)
    return np.median(times), np.percentile(times, 95)


def benchmark(transcriptor, audio, window_s=4.0):
    """Time one window eagerly and as the live engine runs it: a CUDA graph on CUDA, elsewhere its own model
    (piano_engine.window_model: the note half through Core ML on a Mac). -> (eager, live, what the live one is)

    The GRUs launch two tiny kernels per frame, so eager mode is bound by CPU launch
    overhead. A CUDA graph records the forward pass once and replays it in one call.
    """
    n = int(window_s * sample_rate)
    device = package_device()
    x = torch.tensor(audio[:n][None, :], dtype=torch.float32, device=device)
    model = getattr(transcriptor.model, "module", transcriptor.model).eval()  # unwrap DataParallel (CUDA only)
    with torch.no_grad():
        eager = time_ms(lambda: model(x))
        if device == "cuda":
            static_in = torch.zeros_like(x)
            graph, _ = record_graph(model, static_in)

            def replay():
                static_in.copy_(x)
                graph.replay()

            return eager, time_ms(replay), "CUDA graph"
    live = window_model(CHECKPOINT, n)
    window = np.ascontiguousarray(audio[:n], np.float32)
    return eager, time_ms(lambda: live.run(window, 0, n // FRAME_SAMPLES)), type(live).__name__


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio", nargs="?", default=str(ROOT / "data" / "test_synth.wav"))
    ap.add_argument("--truth", default=None)
    ap.add_argument("--onset-threshold", type=float, default=0.3)
    args = ap.parse_args()

    audio_path = Path(args.audio)
    truth_path = args.truth
    if truth_path is None and audio_path.name == "test_synth.wav":
        truth_path = str(ROOT / "data" / "test_synth_notes.json")

    audio, _ = librosa.load(str(audio_path), sr=sample_rate, mono=True)
    print(f"Audio: {audio_path.name}, {len(audio) / sample_rate:.1f} s")

    transcriptor = PianoTranscription(device=package_device(), checkpoint_path=str(CHECKPOINT))
    transcriptor.onset_threshold = args.onset_threshold

    out_dir = ROOT / "out"
    out_dir.mkdir(exist_ok=True)
    midi_path = out_dir / f"{audio_path.stem}.mid"
    t0 = time.perf_counter()
    result = transcriptor.transcribe(audio, str(midi_path))
    elapsed = time.perf_counter() - t0
    est = [
        {"onset": e["onset_time"], "offset": e["offset_time"], "pitch": int(e["midi_note"]), "velocity": int(e["velocity"])}
        for e in result["est_note_events"]
    ]
    print(f"\nFull-file transcription: {len(est)} notes, {len(result['est_pedal_events'])} pedal events, "
          f"{elapsed:.2f} s ({len(audio) / sample_rate / elapsed:.0f}x real time, includes first-call warm-up)")

    print("\nFirst notes detected:")
    for e in sorted(est, key=lambda e: e["onset"])[:12]:
        print(f"  {e['onset']:6.2f}s  {note_name(e['pitch']):4s}  vel {e['velocity']:3d}  len {e['offset'] - e['onset']:.2f}s")

    if truth_path:
        with open(truth_path) as f:
            truth = json.load(f)
        p, r, f1, mean_err, errors = score(est, truth)
        print(f"\nVs answer key ({len(truth)} notes): precision {p:.1%}, recall {r:.1%}, F1 {f1:.1%}, "
              f"mean onset error {mean_err:.1f} ms")
        for line in errors[:20]:
            print("  " + line)
        if len(errors) > 20:
            print(f"  ... {len(errors) - 20} more")

    (e_med, e_p95), (g_med, g_p95), live = benchmark(transcriptor, audio)
    where = "GPU" if package_device() == "cuda" else "CPU"
    print(f"\nModel on one 4 s window ({where}): eager median {e_med:.1f} ms (p95 {e_p95:.1f}), "
          f"{live} median {g_med:.1f} ms (p95 {g_p95:.1f})")


if __name__ == "__main__":
    main()
