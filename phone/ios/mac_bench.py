"""The iPhone bench's reference on the Mac: the same models, inputs and ONNX Runtime settings as the test app
(phone/ios/Bench), timed on this Mac, and the inputs and outputs the app checks its own against.

One live window per model:
  piano      keys mode's piano model, note half (`<checkpoint>.notes-32000.onnx`, piano_engine.CoreMLModel's
             export): 2 s of data/test_synth.wav at 16 kHz, from 1.0 s. Budget: the 0.1 s hop.
  btc        BTC, band mode's chords (`data/phone/btc_large.onnx`, the Pixel session's export, checked there
             against the PC): 108 constant-Q frames of 144 bins.
  beat       Beat This!, band mode's beats (`data/phone/beat_this_final0.onnx`, the same): 501 log-mel frames
             of 128 bands, 10 s. Band mode's budget for both, plus their front ends: one step, 93 ms at
             `live.py --hop-frames 1`, 279 ms at 3 (StreamingBand's default and the phone bench page's).
BTC and Beat This! get normal random inputs from a fixed seed, as the phone bench page does: their timings
do not depend on the values, and the outputs are compared number by number.

Settings, the app's own: the CPU provider on 1, 2 and 4 threads; the Core ML provider (an ML program) on all
compute units, on the CPU and GPU, on the CPU and Neural Engine, and on the CPU alone. For each: the session's
creation, the first run, 3 more warm-ups, then 20 runs timed one by one (median and p95), the largest
difference from the CPU provider's outputs, and how many of the graph's nodes Core ML took. Run one bench at
a time: two at once share the GPU and the Neural Engine.

Usage:
  uv run phone/ios/mac_bench.py                          # writes out/ios/mac.json
  uv run phone/ios/mac_bench.py --data /path/to/data     # a worktree reads the main checkout's data/
  uv run phone/ios/mac_bench.py --write-ref              # also data/phone/ref/ (the app's inputs and answers)
  uv run phone/ios/mac_bench.py --sustain 20             # then the piano on all units for 20 s without pauses
"""

import argparse
import json
import os
import platform
import re
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort

ROOT = Path(__file__).resolve().parents[2]
PIANO = "note_F1=0.9677_pedal_F1=0.9186.notes-32000.onnx"
MODELS = {  # name -> (file under data/, input name, input shape)
    "piano": (PIANO, "audio", (1, 32000)),
    "btc": ("phone/btc_large.onnx", "feats", (1, 108, 144)),
    "beat": ("phone/beat_this_final0.onnx", "spect", (1, 501, 128)),
}
SETTINGS = [("cpu1", None), ("cpu2", None), ("cpu4", None),
            ("coreml-all", "ALL"), ("coreml-gpu", "CPUAndGPU"), ("coreml-ane", "CPUAndNeuralEngine"),
            ("coreml-cpu", "CPUOnly")]
WARMUP, RUNS = 3, 20


def inputs(data: Path) -> dict[str, np.ndarray]:
    """The fixed inputs: 2 s of the rendered test clip for the piano, seeded noise for the band models."""
    import librosa

    audio, _ = librosa.load(str(data / "test_synth.wav"), sr=16000, mono=True)
    rng = np.random.default_rng(0)
    return {"piano": audio[16000:48000][None, :].astype(np.float32),
            "btc": rng.standard_normal(MODELS["btc"][2]).astype(np.float32),
            "beat": rng.standard_normal(MODELS["beat"][2]).astype(np.float32)}


def session(path: Path, setting: str, units: str | None) -> tuple[ort.InferenceSession, str]:
    """A session with the app's options -> (session, Core ML's own count of the nodes it took, or "")."""
    so = ort.SessionOptions()
    so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    if units is None:
        so.intra_op_num_threads = int(setting[3:])
        return ort.InferenceSession(str(path), so, providers=["CPUExecutionProvider"]), ""
    so.log_severity_level = 1  # info: the provider says how many nodes it takes
    providers = [("CoreMLExecutionProvider", {"ModelFormat": "MLProgram", "MLComputeUnits": units}),
                 "CPUExecutionProvider"]
    with tempfile.TemporaryFile("w+") as log:  # ONNX Runtime logs to fd 2, under Python's sys.stderr
        saved = os.dup(2)
        os.dup2(log.fileno(), 2)
        try:
            s = ort.InferenceSession(str(path), so, providers=providers)
        finally:
            os.dup2(saved, 2)
            os.close(saved)
        log.seek(0)
        m = re.findall(r"number of nodes in the graph: (\d+) number of nodes supported by CoreML: (\d+)", log.read())
    return s, f"{m[-1][1]} of {m[-1][0]} nodes" if m else "?"


def bench(path: Path, name: str, x: np.ndarray, ref: list[np.ndarray] | None) -> dict[str, dict]:
    res = {}
    for setting, units in SETTINGS:
        t0 = time.perf_counter()
        s, coverage = session(path, setting, units)
        create = time.perf_counter() - t0
        feed = {MODELS[name][1]: x}
        t0 = time.perf_counter()
        out = s.run(None, feed)
        first = time.perf_counter() - t0
        for _ in range(WARMUP):
            s.run(None, feed)
        times = []
        for _ in range(RUNS):
            t0 = time.perf_counter()
            s.run(None, feed)
            times.append(time.perf_counter() - t0)
        ms = np.array(times) * 1000
        if ref is None:
            ref = out
        diff = max(float(np.abs(a - b).max()) for a, b in zip(out, ref))
        res[setting] = {"create_ms": create * 1000, "first_ms": first * 1000, "median_ms": float(np.median(ms)),
                        "p95_ms": float(np.percentile(ms, 95)), "max_diff": diff, "coreml_nodes": coverage}
        print(f"  {name:5s} {setting:10s} create {create * 1000:7.0f} ms  first {first * 1000:7.1f}  "
              f"median {np.median(ms):7.1f} / p95 {np.percentile(ms, 95):7.1f} ms  diff {diff:.1e}  {coverage}")
    return res


def sustain(path: Path, x: np.ndarray, seconds: float) -> dict[str, float]:
    """The piano on all compute units without pauses for `seconds`: the last half's median and p95."""
    s, _ = session(path, "coreml-all", "ALL")
    feed = {"audio": x}
    times, end = [], time.perf_counter() + seconds
    while time.perf_counter() < end:
        t0 = time.perf_counter()
        s.run(None, feed)
        times.append(time.perf_counter() - t0)
    late = np.array(times[len(times) // 2:]) * 1000
    print(f"  piano coreml-all for {seconds:.0f} s: {len(times)} runs, last half median {np.median(late):.1f} / "
          f"p95 {np.percentile(late, 95):.1f} ms")
    return {"seconds": seconds, "runs": len(times), "median_ms": float(np.median(late)),
            "p95_ms": float(np.percentile(late, 95))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    ap.add_argument("--out", type=Path, default=ROOT / "out" / "ios" / "mac.json")
    ap.add_argument("--write-ref", action="store_true", help="write data/phone/ref/ for the app")
    ap.add_argument("--sustain", type=float, default=0.0, help="seconds of piano runs without pauses")
    ap.add_argument("--only", nargs="*", choices=list(MODELS), default=list(MODELS))
    args = ap.parse_args()

    xs = inputs(args.data)
    report = {"machine": platform.machine(), "mac": platform.mac_ver()[0], "ort": ort.__version__, "models": {}}
    ref_dir = args.data / "phone" / "ref"
    manifest = {}
    for name in args.only:
        path = args.data / MODELS[name][0]
        print(f"{name}: {path.name} ({path.stat().st_size / 1e6:.1f} MB)")
        cpu = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
        ref = cpu.run(None, {MODELS[name][1]: xs[name]})
        report["models"][name] = bench(path, name, xs[name], ref)
        if args.write_ref:
            ref_dir.mkdir(parents=True, exist_ok=True)
            xs[name].tofile(ref_dir / f"{name}.in.f32")
            outs = []
            for o, v in zip(cpu.get_outputs(), ref):
                v.astype(np.float32).tofile(ref_dir / f"{name}.{o.name}.f32")
                outs.append({"name": o.name, "shape": list(v.shape)})
            manifest[name] = {"file": Path(MODELS[name][0]).name, "input": MODELS[name][1],
                              "shape": list(MODELS[name][2]), "outputs": outs}
    if args.write_ref:
        (ref_dir / "manifest.json").write_text(json.dumps(manifest, indent=1))
        print(f"wrote {ref_dir}")
    if args.sustain and "piano" in args.only:
        report["sustain"] = sustain(args.data / PIANO, xs["piano"], args.sustain)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=1))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
