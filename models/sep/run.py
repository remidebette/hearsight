"""Separate recordings into stems (vocals, drums, bass, other; + piano, guitar for htdemucs_6s).

Runs in its own environment (models/sep):
  uv run --project models/sep models/sep/run.py OUT_DIR AUDIO... [--model htdemucs|htdemucs_6s|scnet_large]
      [--mode whole|live] [--hop 0.5] [--lookahead 0.5] [--window 7.8] [--seconds N]

Models: HT-Demucs (Meta, MIT; weights on first use, from the Hugging Face hub with demucs 4.1
(adefossez/HTDemucs 160 MB, HTDemucs-6s 105 MB in its cache), else from dl.fbaipublicfiles.com)
and SCNet-large (Tong et al., code from ZFTurbo's Music-Source-Separation-Training, MIT, cloned to
models/sep/msst; checkpoint 161 MB and config in models/sep/weights).

Device: CUDA, else the Apple GPU (MPS), else the CPU. SCNet runs in float16 (autocast) on CUDA only.

Modes:
  whole : the model's own chunked inference over the file (overlapping 7.8 s segments): the
          best it does, for study mode
  live  : the live simulation: every `hop` seconds, the last `window` seconds of audio received
          are separated, and the `hop`-long slice ending `lookahead` before the newest audio is
          kept (no future audio beyond the lookahead); slices are stitched
Writes OUT_DIR/<model>_<mode>/<stem>/<file stem>.wav (44.1 kHz) and prints the time per window.
"""

import argparse
import sys
import time
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
import torch
from demucs.apply import apply_model
from demucs.pretrained import get_model


HERE = Path(__file__).resolve().parent
DEVICE = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"


def synchronize():
    """Wait for the work queued on DEVICE (for timings)."""
    if DEVICE == "cuda":
        torch.cuda.synchronize()
    elif DEVICE == "mps":
        torch.mps.synchronize()


class SCNetLarge:
    """SCNet-large in 11 s chunks, overlapping by 3/4 and cross-faded (ZFTurbo's inference
    settings: num_overlap 4), on the track normalised to zero mean and unit deviation."""

    def __init__(self, device=DEVICE):
        import yaml
        sys.path.insert(0, str(HERE / "msst"))
        from models.scnet.scnet import SCNet
        cfg = yaml.load((HERE / "weights" / "config_musdb18_scnet_large_starrytong.yaml").read_text(), Loader=yaml.FullLoader)
        self.model = SCNet(**cfg["model"]).to(device).eval()
        state = torch.load(HERE / "weights" / "SCNet-large_starrytong_fixed.ckpt", map_location=device)
        self.model.load_state_dict(state.get("state_dict", state) if isinstance(state, dict) else state)
        self.sources, self.samplerate = cfg["model"]["sources"], cfg["audio"]["sample_rate"]
        self.chunk, self.overlap, self.device = cfg["audio"]["chunk_size"], cfg["inference"]["num_overlap"], device

    def __call__(self, mix):  # (1, 2, n) normalised -> (1, S, 2, n)
        n, c = mix.shape[-1], self.chunk
        step = c // self.overlap
        fade = torch.hann_window(c, device=mix.device).clamp_min(1e-3)
        padded = torch.nn.functional.pad(mix, (c - step, c))
        out = torch.zeros((1, len(self.sources), 2, padded.shape[-1]), device=mix.device)
        weight = torch.zeros(padded.shape[-1], device=mix.device)
        # float16 on CUDA only: on MPS it took more memory than float32 and filled the swap (M2 Pro, 16 GB)
        with torch.autocast("cuda", dtype=torch.float16, enabled=self.device == "cuda"):
            for s in range(0, padded.shape[-1] - c + 1, step):
                out[..., s:s + c] += self.model(padded[..., s:s + c]).float() * fade
                weight[s:s + c] += fade
        return (out / weight.clamp_min(1e-6))[..., c - step:c - step + n]


def load_model(name):
    if name == "scnet_large":
        return SCNetLarge()
    return get_model(name).to(DEVICE).eval()


def separate(model, audio, device=DEVICE):
    """(2, n) stereo float32 -> {stem: (2, n)}."""
    mix = torch.from_numpy(audio).to(device)
    ref = mix.mean(0)
    mix = (mix - ref.mean()) / (ref.std() + 1e-8)
    with torch.no_grad():
        if isinstance(model, SCNetLarge):
            out = model(mix[None])[0]
        else:
            out = apply_model(model, mix[None], device=device, split=True, overlap=0.25, progress=False)[0]
    out = out * (ref.std() + 1e-8) + ref.mean()
    return {name: out[i].cpu().numpy() for i, name in enumerate(model.sources)}


def live(model, audio, sr, hop_s, look_s, window_s):
    hop, look, win = round(hop_s * sr), round(look_s * sr), round(window_s * sr)
    n = audio.shape[1]
    padded = np.concatenate([np.zeros((2, win), np.float32), audio, np.zeros((2, look + hop), np.float32)], 1)
    stems = {name: np.zeros((2, n + look + hop), np.float32) for name in model.sources}
    times = []
    for t in range(hop, n + look + hop, hop):  # t: newest audio received, in samples
        seg = padded[:, t:t + win]  # audio [t - win, t)
        t0 = time.perf_counter()
        out = separate(model, seg)
        synchronize()
        times.append(time.perf_counter() - t0)
        a, b = t - look - hop, t - look  # keep [a, b) in file time
        if b <= 0:
            continue
        for name, x in out.items():
            lo = max(a, 0)
            stems[name][:, lo:b] = x[:, win - look - (b - lo):win - look]
    return {k: v[:, :n] for k, v in stems.items()}, times


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("audio", type=Path, nargs="+")
    ap.add_argument("--model", default="htdemucs")
    ap.add_argument("--mode", choices=["whole", "live"], default="whole")
    ap.add_argument("--hop", type=float, default=0.5)
    ap.add_argument("--lookahead", type=float, default=0.5)
    ap.add_argument("--window", type=float, default=7.8)
    ap.add_argument("--seconds", type=float, default=0)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    model = load_model(args.model)
    sr = model.samplerate
    for path in args.audio:
        audio, _ = librosa.load(str(path), sr=sr, mono=False, duration=args.seconds or None)
        audio = np.atleast_2d(audio).astype(np.float32)
        if audio.shape[0] == 1:
            audio = np.repeat(audio, 2, 0)
        t0 = time.perf_counter()
        if args.mode == "whole":
            stems, times = separate(model, audio), []
        else:
            stems, times = live(model, audio, sr, args.hop, args.lookahead, args.window)
        elapsed = time.perf_counter() - t0
        for name, x in stems.items():
            out = args.out_dir / f"{args.model}_{args.mode}" / name
            out.mkdir(parents=True, exist_ok=True)
            sf.write(out / f"{path.stem}.wav", x.T, sr)
        per = f", {np.median(times) * 1000:.0f} ms per window (max {max(times) * 1000:.0f})" if times else ""
        print(f"{path.name}: {audio.shape[1] / sr:.0f} s separated in {elapsed:.1f} s{per}", flush=True)


if __name__ == "__main__":
    main()
