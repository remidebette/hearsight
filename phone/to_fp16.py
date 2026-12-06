"""16-bit copies of the phone models' ONNX files (phone/export.py), for WebGPU on a GPU with
shader-f16: weights and activations in float16, inputs and outputs left in float32. With --check,
compared with the float32 file in ONNX Runtime on the CPU, on a random input (slow: its CPU has few
float16 kernels, over 20 min for Beat This!); otherwise checked where it runs, by the phone bench's
live run against the PC's answers.

Usage (band mode's environment, with ONNX tools added for the run):
  uv run --project models/band --with onnx --with onnxruntime --with onnxconverter-common phone/to_fp16.py [--root PATH] [--check] [MODEL ...]
  (MODEL default: beat_this_final0) writes data/phone/<MODEL>_fp16.onnx
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
from onnxconverter_common import float16


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("models", nargs="*", default=["beat_this_final0"])
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    data = args.root / "data" / "phone"
    for name in args.models:
        src, dst = data / f"{name}.onnx", data / f"{name}_fp16.onnx"
        # Cast nodes stay in float32 (the converter retypes their outputs but not their target type)
        model = float16.convert_float_to_float16(onnx.load(str(src)), keep_io_types=True,
                                                 op_block_list=float16.DEFAULT_OP_BLOCK_LIST + ["Cast"])
        onnx.save(model, str(dst))
        print(f"{dst.name}: {dst.stat().st_size / 1e6:.1f} MB", flush=True)
        if not args.check:
            continue
        a, b = ort.InferenceSession(str(src)), ort.InferenceSession(str(dst))
        inp = a.get_inputs()[0]
        x = (np.random.default_rng(0).standard_normal(inp.shape) * 0.5).astype(np.float32)
        want, got = a.run(None, {inp.name: x}), b.run(None, {inp.name: x})
        err = max(float(np.abs(g - w).max()) for g, w in zip(got, want))
        same = np.mean([np.mean((g > 0) == (w > 0)) for g, w in zip(got, want)])
        print(f"  max |diff| vs float32 {err:.3f}, same sign {100 * same:.2f}%")


if __name__ == "__main__":
    main()
