"""The phone bench's files as a claude.ai artifact takes them: an artifact serves standard web types
only, under 15 MB a binary file, and its page may fetch only its own files (scripts may come from a
few CDNs). So binary files are named with ".wasm" (served as raw bytes), files over 14 MB are split
in parts, and ONNX Runtime Web's WebAssembly binary (from jsDelivr, the version phone/bench.js
imports) is one of the files. data/parts.json tells phone/bench.js how they were packed.

Usage (stdlib only):
  uv run --no-project phone/pack_artifact.py OUT_DIR [--root PATH]
Then publish OUT_DIR/bench.html with the other files of OUT_DIR (at most 64 MB a publish: the
model parts go in two or three publishes to the same artifact).
"""

import argparse
import json
import shutil
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORT_WASM = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/ort-wasm-simd-threaded.jsep.wasm"
PART = 14_000_000
SUFFIX = ".wasm"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--root", type=Path, default=HERE.parent)
    args = ap.parse_args()
    src, out = args.root / "data" / "phone", args.out / "data"
    out.mkdir(parents=True, exist_ok=True)
    for f in ("bench.html", "bench.js", "frontend.js"):
        shutil.copy(HERE / f, args.out / f)
    files = {p.name: p.read_bytes() for p in src.iterdir()
             if p.suffix in (".onnx", ".bin", ".json", ".f32") and not p.name.endswith(".check.f32")}
    with urllib.request.urlopen(ORT_WASM) as r:
        files["ort-wasm"] = r.read()
    split = {}
    for name, data in files.items():
        if name.endswith(".json"):
            (out / name).write_bytes(data)
        elif len(data) > PART:
            split[name] = -(-len(data) // PART)
            for i in range(split[name]):
                (out / f"{name}.part{i}{SUFFIX}").write_bytes(data[i * PART:(i + 1) * PART])
        else:
            (out / f"{name}{SUFFIX}").write_bytes(data)
    (out / "parts.json").write_text(json.dumps({"split": split, "suffix": SUFFIX}))
    total = sum(p.stat().st_size for p in args.out.rglob("*") if p.is_file())
    print(f"{args.out}: {sum(1 for p in args.out.rglob('*') if p.is_file())} files, {total / 1e6:.0f} MB; split: {split}")


if __name__ == "__main__":
    main()
