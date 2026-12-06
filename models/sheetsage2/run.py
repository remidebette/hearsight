"""Run SheetSage2 (m-a-p, 2026; weights CC BY-NC 4.0, on Hugging Face) on audio files.

Runs in its own environment (models/sheetsage2), on CUDA, else the Apple GPU (MPS), else the CPU. The weights, 229 MB
and the 2.5 GB MERT-v2-FullSong encoder, download on first use. Both repositories were gated, needing their terms
accepted and a login; when last checked neither is. The model loads its own code from the repository (trust_remote_code),
pinned to REVISION here.
  uv run --project models/sheetsage2 models/sheetsage2/run.py OUT_DIR AUDIO... [--preset paper]
Output per file: OUT_DIR/<stem>/ with the model's events.json, *.lab, MIDI and score files, and seconds.json with the time taken.
Whole songs only: the model reads a song in long overlapping windows, so this is study mode, not live.
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

# On a Mac, the GPU shares the RAM: cap what MPS may take at half its default (the allocator reads these at start),
# so a run that needs too much fails with "MPS backend out of memory" instead of filling the swap. Override in the
# environment if needed.
os.environ.setdefault("PYTORCH_MPS_HIGH_WATERMARK_RATIO", "0.5")
os.environ.setdefault("PYTORCH_MPS_LOW_WATERMARK_RATIO", "0.4")

import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from transformers import AutoModel  # noqa: E402

REVISION = "b83c3d79a6d98bcffaf8f9ed112c90aa887887bc"
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
DEVICE = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"

# MERT2's attention runs over its 300 s window: 7,500 tokens at 25 frames/s, 16 heads. On CUDA, PyTorch's
# scaled_dot_product_attention uses a memory-efficient kernel. On MPS it builds the whole score matrix, in float32
# there (SheetSage2 uses bf16 on CUDA only): 3.6 GB a layer before the softmax, and the run took ~15 GB of a 16 GB
# Mac. In blocks of 256 query rows, each row's attention is the same and a block's scores take 117 MB.
QUERY_BLOCK = 256
_sdpa = F.scaled_dot_product_attention


def blocked_sdpa(query, key, value, attn_mask=None, dropout_p=0.0, is_causal=False, scale=None, **kwargs):
    """F.scaled_dot_product_attention in blocks of QUERY_BLOCK query rows, when there are more; causal or dropout
    attention as it is (its blocks would not be independent)."""
    n = query.shape[-2]
    if n <= QUERY_BLOCK or is_causal or dropout_p:
        return _sdpa(query, key, value, attn_mask=attn_mask, dropout_p=dropout_p, is_causal=is_causal, scale=scale,
                     **kwargs)
    blocks = []
    for i in range(0, n, QUERY_BLOCK):
        mask = attn_mask if attn_mask is None or attn_mask.shape[-2] == 1 else attn_mask[..., i:i + QUERY_BLOCK, :]
        blocks.append(_sdpa(query[..., i:i + QUERY_BLOCK, :], key, value, attn_mask=mask, scale=scale, **kwargs))
    return torch.cat(blocks, dim=-2)


if DEVICE == "mps":
    F.scaled_dot_product_attention = blocked_sdpa  # the model's code calls it through torch.nn.functional


def memory_gb():
    """GPU memory: CUDA's peak; on MPS, which keeps no peak, what its driver holds after the song."""
    if DEVICE == "cuda":
        return torch.cuda.max_memory_allocated() / 2**30
    if DEVICE == "mps":
        return torch.mps.driver_allocated_memory() / 2**30
    return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("audio", type=Path, nargs="*")
    ap.add_argument("--preset", default="default", choices=["default", "paper"])
    ap.add_argument("--names", nargs="*", help="output folder per file, instead of the file's stem")
    ap.add_argument("--list", type=Path, help="a file of 'name<TAB>audio path' lines, instead of AUDIO")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    items = list(zip(args.names or [p.stem for p in args.audio], args.audio))
    if args.list:
        items += [(n, Path(p)) for n, p in (line.split("\t") for line in args.list.read_text(encoding="utf-8").splitlines())]
    model = AutoModel.from_pretrained("m-a-p/SheetSage2", revision=REVISION, code_revision=REVISION, trust_remote_code=True).eval().to(DEVICE)
    for name, path in items:
        out = args.out_dir / name
        t0 = time.perf_counter()
        model.transcribe(path, output_dir=out, dtype="bf16", preset=args.preset)
        elapsed = time.perf_counter() - t0
        (out / "seconds.json").write_text(json.dumps({"seconds": elapsed, "peak_gb": memory_gb(), "device": DEVICE}))
        print(f"{name}: {elapsed:.1f} s, GPU memory {memory_gb():.1f} GB ({DEVICE})", flush=True)


if __name__ == "__main__":
    main()
