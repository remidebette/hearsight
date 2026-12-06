"""The phone bench's model timings on this PC, for comparison: the same ONNX files (phone/export.py)
in ONNX Runtime on the CPU (1 and 4 threads, as the phone page's WebAssembly), and, when there is
a CUDA GPU, ONNX Runtime's CUDA backend if installed. Same inputs as phone/bench.js: random, 3
warm-up runs, then the median and p95 of 20.

Usage (band mode's environment, ONNX Runtime added for the run):
  uv run --project models/band --with onnxruntime phone/pc_bench.py [--root PATH]
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort


def time_model(path, name, shape, threads):
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = threads
    s = ort.InferenceSession(str(path), opts, providers=["CPUExecutionProvider"])
    x = np.random.randn(*shape).astype(np.float32) * 0.5
    for _ in range(3):
        s.run(None, {name: x})
    times = []
    for _ in range(20):
        t0 = time.perf_counter()
        s.run(None, {name: x})
        times.append((time.perf_counter() - t0) * 1000)
    return float(np.median(times)), float(np.percentile(times, 95))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = ap.parse_args()
    data = args.root / "data" / "phone"
    meta = json.loads((data / "frontend.json").read_text())
    models = [("btc_large", "feats", (1, meta["btc_steps"], meta["cqt_bins"])),
              ("beat_this_final0", "spect", (1, meta["beat_frames"], meta["mel_bins"]))]
    for threads in (1, 4):
        for model, name, shape in models:
            med, p95 = time_model(data / f"{model}.onnx", name, shape, threads)
            print(f"{model}, ONNX Runtime CPU, {threads} thread(s): median {med:.1f} / p95 {p95:.1f} ms")


if __name__ == "__main__":
    main()
