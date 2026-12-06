"""Transcriptor's three phone models as native Core ML packages (.mlpackage), converted from PyTorch by Apple's
coremltools, checked against the Mac's answers and timed on the Mac. The iPhone app (phone/ios/Bench) runs them.

Why: ONNX Runtime's Core ML provider, the first route measured, hands Core ML only the nodes it can translate
(Beat This!: 940 of 1,088), in float32. The CPU runs the rest between Core ML's pieces, and the Neural Engine,
which computes in float16 only, barely helps. A package converted from PyTorch is one graph, in float16 here
(`--precision fp32` for the comparison).

Models, one live window each, with the inputs and the Mac CPU's float32 answers of phone/ios/mac_bench.py
(--write-ref, data/phone/ref/):
  piano  keys mode's piano model, note half (`piano_transcription_inference`'s Note_pedal.note_model, as
         piano_engine.CoreMLModel exports it): 2 s at 16 kHz -> frame, onset, offset and velocity (201 x 88)
  btc    BTC, large vocabulary (band mode's run.Chords): 108 constant-Q frames -> logits (108 x 170)
  beat   Beat This! final0 (run.Beats): 501 log-mel frames (10 s) -> beat and downbeat logits (501)
Checks: the largest difference, and what the app reads from the outputs: piano, the cells over the onset (0.3)
and frame (0.1) thresholds (the same cells over both, as a share of the cells over either); BTC, the same chord
on each frame; Beat This!, beat or not (logit > 0) on each frame.
Timing on the Mac: all compute units, CPU and GPU, CPU and Neural Engine, CPU only. Loading (Core ML compiles the
package then), the first run, 3 warm-ups, 20 runs (median, p95).

Runs in band mode's environment, which holds all three models' code, with the `coreml` group:
  uv run --project models/band --group coreml phone/ios/to_coreml.py [--root PATH] [--only piano btc beat]
      [--precision fp16 mixed fp32]
  uv run --project models/band --group coreml phone/ios/to_coreml.py --pieces [--root PATH]   (beat_pieces)
    --root: the checkout holding models/band/btc and data/ (a worktree has neither)
Writes data/phone/coreml/<model>.mlpackage (float16), <model>-mixed.mlpackage or <model>-fp32.mlpackage,
and out/ios/coreml-mac.json.
"""

import argparse
import importlib
import json
import sys
import time
from pathlib import Path

import coremltools as ct
import numpy as np
import torch

HERE = Path(__file__).resolve().parent
PIANO_CKPT = "note_F1=0.9677_pedal_F1=0.9186.pth"
FILES = {"piano": "piano_notes", "btc": "btc_large", "beat": "beat_this_final0"}
UNITS = [("all", ct.ComputeUnit.ALL), ("gpu", ct.ComputeUnit.CPU_AND_GPU),
         ("ane", ct.ComputeUnit.CPU_AND_NE), ("cpu", ct.ComputeUnit.CPU_ONLY)]


class Outputs(torch.nn.Module):
    """A model's outputs (a dict) as a tuple in a fixed order, as tracing needs."""

    def __init__(self, model, keys):
        super().__init__()
        self.model, self.keys = model, keys

    def forward(self, x):
        out = self.model(x)
        return tuple(out[k] for k in self.keys)


class BTCLogits(torch.nn.Module):  # as the Pixel session's phone/export.py exports BTC
    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, feats):
        out, _ = self.model.self_attn_layers(feats)
        return self.model.output_layer.output_projection(out)


def piano(root):
    from piano_transcription_inference import config
    from piano_transcription_inference.models import Note_pedal

    model = Note_pedal(frames_per_second=config.frames_per_second, classes_num=config.classes_num)
    model.load_state_dict(torch.load(root / "data" / PIANO_CKPT, map_location="cpu")["model"], strict=False)
    note = model.note_model.eval()
    with torch.no_grad():
        names = sorted(note(torch.zeros(1, 32000)))
    return Outputs(note, names).eval()


def band(root):
    sys.path.insert(0, str(root / "models" / "band"))
    run = importlib.import_module("run")  # models/band/run.py: Chords, Beats
    run.DEVICE = "cpu"
    # Beat This! and its rotary embeddings turn autocast off around some steps; in float32 on the CPU that
    # changes nothing, and tracing keeps no autocast regions (as the Pixel session's phone/to_tflite.py)
    import rotary_embedding_torch.rotary_embedding_torch as rot
    for owner, name in ((rot, "apply_rotary_emb"), (rot.RotaryEmbedding, "forward")):
        f = getattr(owner, name)
        setattr(owner, name, getattr(f, "__wrapped__", f))
    return run


def front_end(ml):
    """The ops of a model's own audio front end: all up to its first log (the piano model's STFT, power and
    log-mel). Its power spectrum reaches ~1e6, past float16's 65,504: in float16 the outputs are wrong."""
    names = set()
    for op in ml._mil_program.functions["main"].operations:
        if op.op_type != "const":
            names.add(op.name)
        if op.op_type == "log":
            return names
    return set()


def convert(module, name, man, ref, precision, out):
    m = man[name]
    x = torch.from_numpy(np.fromfile(ref / f"{name}.in.f32", np.float32).reshape(m["shape"]))
    with torch.no_grad():
        # One call first: Beat This!'s rotary embeddings fill a cache on their first call, so a second trace
        # (the tracer's own check) would differ from the first; the trace keeps the cached table as constants
        module(x)
        traced = torch.jit.trace(module, x, check_trace=False)
    t0 = time.perf_counter()

    def to_ml(compute_precision):
        return ct.convert(traced, inputs=[ct.TensorType(name=m["input"], shape=tuple(m["shape"]), dtype=np.float32)],
                          outputs=[ct.TensorType(name=o["name"], dtype=np.float32) for o in m["outputs"]],
                          convert_to="mlprogram", minimum_deployment_target=ct.target.iOS17,
                          compute_precision=compute_precision)

    if precision == "mixed":  # float16, but the audio front end in float32 (its ops named by a float32 conversion)
        front = front_end(to_ml(ct.precision.FLOAT32))
        ml = to_ml(ct.transform.FP16ComputePrecision(op_selector=lambda op: op.name not in front))
        print(f"{name}: {len(front)} front-end ops kept in float32", flush=True)
    else:
        ml = to_ml(ct.precision.FLOAT16 if precision == "fp16" else ct.precision.FLOAT32)
    path = out / f"{FILES[name]}{'' if precision == 'fp16' else '-' + precision}.mlpackage"
    ml.save(str(path))
    size = sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) / 1e6
    print(f"{name}: {path.name}, {size:.1f} MB, converted in {time.perf_counter() - t0:.0f} s", flush=True)
    return path, size


def agreement(name, got, want):
    """What the app reads from the outputs, the same or not (a share, 1 = all the same)."""
    if name == "btc":
        return {"same_chord": float(np.mean(got["logits"].argmax(-1) == want["logits"].argmax(-1)))}
    if name == "beat":
        return {f"same_{k}": float(np.mean((got[k] > 0) == (want[k] > 0))) for k in ("beat", "downbeat")}
    res = {}
    for k, thr in (("reg_onset_output", 0.3), ("frame_output", 0.1)):
        a, b = got[k] > thr, want[k] > thr
        res[f"same_{k.split('_')[-2]}_cells"] = float((a & b).sum() / max(1, (a | b).sum()))
    return res


def bench(path, name, man, ref):
    m = man[name]
    x = np.fromfile(ref / f"{name}.in.f32", np.float32).reshape(m["shape"])
    want = {o["name"]: np.fromfile(ref / f"{name}.{o['name']}.f32", np.float32).reshape(o["shape"])
            for o in m["outputs"]}
    res = {}
    for unit, cu in UNITS:
        t0 = time.perf_counter()
        model = ct.models.MLModel(str(path), compute_units=cu)
        load = time.perf_counter() - t0
        t0 = time.perf_counter()
        got = model.predict({m["input"]: x})
        first = time.perf_counter() - t0
        for _ in range(3):
            model.predict({m["input"]: x})
        times = []
        for _ in range(20):
            t0 = time.perf_counter()
            model.predict({m["input"]: x})
            times.append(time.perf_counter() - t0)
        ms = np.array(times) * 1000
        diff = max(float(np.abs(got[k].reshape(want[k].shape) - want[k]).max()) for k in want)
        agree = agreement(name, {k: got[k].reshape(want[k].shape) for k in want}, want)
        res[unit] = {"load_ms": load * 1000, "first_ms": first * 1000, "median_ms": float(np.median(ms)),
                     "p95_ms": float(np.percentile(ms, 95)), "max_diff": diff, **agree}
        shown = ", ".join(f"{k[5:]} {100 * v:.1f}%" for k, v in agree.items())
        print(f"  {name:5s} {unit:4s} load {load * 1000:6.0f} ms  first {first * 1000:7.1f}  "
              f"median {np.median(ms):6.1f} / p95 {np.percentile(ms, 95):6.1f} ms  diff {diff:.1e}  same: {shown}", flush=True)
    return res


def beat_pieces(run, out):
    """Beat This! cut into pieces, float16, to find the part the iPhone 12's Neural Engine compiler does not take
    in useful time (the whole model loads in 38 ms runs on the M2 Pro's; on the A14 its load never ends). From the
    smallest: the convolution stem; the first front-end block (attention over frequencies, then over time, with
    rotary embeddings); the whole front end; one transformer layer; all 6; the whole model on 256 frames instead of
    501. Random inputs: these are timed, not checked. Each is loaded and timed here on the CPU and Neural Engine."""
    import copy

    model = run.Beats().frames.model.eval()
    x = torch.randn(1, 501, 128)
    with torch.no_grad():
        stem_out, front_out = model.frontend.stem(x), model.frontend(x)
    one = copy.deepcopy(model.transformer_blocks)
    one.layers = torch.nn.ModuleList(list(one.layers)[:1])
    pieces = [("beat_stem", model.frontend.stem, x), ("beat_block1", model.frontend.blocks[0], stem_out),
              ("beat_frontend", model.frontend, x), ("beat_layers1", one, front_out),
              ("beat_layers6", model.transformer_blocks, front_out),
              ("beat_full256", Outputs(model, ["beat", "downbeat"]), torch.randn(1, 256, 128))]
    (out / "pieces").mkdir(parents=True, exist_ok=True)
    for name, module, example in pieces:
        with torch.no_grad():
            module.eval()(example)
            traced = torch.jit.trace(module, example, check_trace=False)
        ml = ct.convert(traced, inputs=[ct.TensorType(name="x", shape=tuple(example.shape), dtype=np.float32)],
                        convert_to="mlprogram", minimum_deployment_target=ct.target.iOS17,
                        compute_precision=ct.precision.FLOAT16)
        path = out / "pieces" / f"{name}.mlpackage"
        ml.save(str(path))
        t0 = time.perf_counter()
        m = ct.models.MLModel(str(path), compute_units=ct.ComputeUnit.CPU_AND_NE)
        load = time.perf_counter() - t0
        feed = {"x": example.numpy()}
        for _ in range(3):
            m.predict(feed)
        times = []
        for _ in range(10):
            t0 = time.perf_counter()
            m.predict(feed)
            times.append(time.perf_counter() - t0)
        print(f"  {name:14s} {tuple(example.shape)} load {load * 1000:6.0f} ms  "
              f"median {1000 * np.median(times):6.2f} ms (Mac, CPU and Neural Engine)", flush=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=HERE.parents[1])
    ap.add_argument("--only", nargs="+", choices=list(FILES), default=list(FILES))
    ap.add_argument("--precision", nargs="+", choices=["fp16", "mixed", "fp32"], default=["fp16"])
    ap.add_argument("--pieces", action="store_true", help="only Beat This! in pieces (data/phone/coreml/pieces/)")
    args = ap.parse_args()
    if args.pieces:
        beat_pieces(band(args.root), args.root / "data" / "phone" / "coreml")
        return
    ref = args.root / "data" / "phone" / "ref"
    out = args.root / "data" / "phone" / "coreml"
    out.mkdir(parents=True, exist_ok=True)
    man = json.loads((ref / "manifest.json").read_text())
    report_path = HERE.parents[1] / "out" / "ios" / "coreml-mac.json"
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    report.update({"coremltools": ct.__version__, "torch": torch.__version__})

    run = band(args.root) if {"btc", "beat"} & set(args.only) else None
    for name in args.only:
        if name == "piano":
            module = piano(args.root)
        elif name == "btc":
            module = BTCLogits(run.Chords("large").model).eval()
        else:
            module = Outputs(run.Beats().frames.model, ["beat", "downbeat"]).eval()
        for precision in args.precision:
            path, size = convert(module, name, man, ref, precision, out)
            report[f"{name}/{precision}"] = {"mb": size, **bench(path, name, man, ref)}
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=1))
    print(f"wrote {report_path}")


if __name__ == "__main__":
    main()
