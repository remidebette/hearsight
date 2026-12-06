"""Record what the PC is playing for a few seconds, with a live level meter, and save it.

Usage:
  uv run scripts/capture_test.py [--seconds 10] [--device NAME] [--play FILE]

--play FILE plays an audio file through the same output device while recording, as a
self-test (you will hear it). Writes out/capture_test.wav (16 kHz mono).
"""

import argparse
import sys
import threading
from pathlib import Path

import numpy as np
import soundcard as sc
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight.capture import LoopbackCapture  # noqa: E402

SR = 16000


def play(path, device, seconds):
    audio, sr = sf.read(path, dtype="float32", frames=int(seconds * sf.info(path).samplerate))
    speaker = sc.default_speaker() if not device else [s for s in sc.all_speakers() if device.lower() in s.name.lower()][0]
    speaker.play(audio, samplerate=sr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=10)
    ap.add_argument("--device")
    ap.add_argument("--play")
    args = ap.parse_args()

    chunks, got = [], 0
    with LoopbackCapture(sample_rate=SR, device=args.device) as cap:
        print(f"Recording {args.seconds:g} s from: {cap.mic.name}")
        if args.play:
            threading.Thread(target=play, args=(args.play, args.device, args.seconds), daemon=True).start()
        meter_every, since = int(0.25 * SR), 0
        while got < args.seconds * SR:
            block = cap.read()
            chunks.append(block)
            got += len(block)
            since += len(block)
            if since >= meter_every:
                recent = np.concatenate(chunks)[-meter_every:]
                rms_db = 20 * np.log10(np.sqrt(np.mean(recent ** 2)) + 1e-9)
                bar = "#" * max(0, int((rms_db + 60) / 2))
                print(f"\r{got / SR:5.1f} s  {rms_db:6.1f} dB  {bar:<30}", end="", flush=True)
                since = 0
    audio = np.concatenate(chunks)[: int(args.seconds * SR)]
    out = ROOT / "out" / "capture_test.wav"
    out.parent.mkdir(exist_ok=True)
    sf.write(out, audio, SR)
    peak = float(np.abs(audio).max())
    print(f"\nSaved {len(audio) / SR:.1f} s to {out} (peak {peak:.3f}, {'signal' if peak > 1e-3 else 'SILENT'})")


if __name__ == "__main__":
    main()
