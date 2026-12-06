"""Source separation quality, whole file vs live, on BabySlakh (20 songs with their stems).

The reference stems are BabySlakh's own tracks summed per group: bass (GM programs 32-39), drums,
and other (everything else; BabySlakh has no vocals). Each separator (models/sep/run.py) runs
on the mix; SDR = 10 log10(|reference|^2 / |reference - estimate|^2) over the whole song (16 kHz,
mono), median over songs. Live mode separates the last `window` seconds every `hop` seconds and
keeps the slice ending `lookahead` before the newest audio, as band mode would.

Usage (separation environment):
  uv run --project models/sep scripts/sep_test.py [--models htdemucs htdemucs_6s scnet_large]
      [--modes whole live] [--hop 0.5] [--lookahead 0.5] [--tracks N]
"""

import argparse
import sys
import time
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "models" / "sep"))
import run as sep  # noqa: E402

TRACKS = ROOT / "data" / "babyslakh" / "babyslakh_16k"
GROUPS = ("bass", "drums", "other")


def references(track):
    meta = yaml.safe_load((track / "metadata.yaml").read_text())
    mix, sr = sf.read(track / "mix.wav", dtype="float32")
    refs = {g: np.zeros(len(mix), np.float32) for g in GROUPS}
    for sid, info in meta["stems"].items():
        wav = track / "stems" / f"{sid}.wav"
        if not wav.exists():
            continue
        x, _ = sf.read(wav, dtype="float32")
        g = "drums" if info["is_drum"] else "bass" if 32 <= info["program_num"] <= 39 else "other"
        refs[g][:len(x)] += x[:len(mix)] if x.ndim == 1 else x[:len(mix)].mean(1)
    return (mix if mix.ndim == 1 else mix.mean(1)), sr, refs


def sdr(ref, est):
    n = min(len(ref), len(est))
    ref, est = ref[:n], est[:n]
    return 10 * np.log10((ref ** 2).sum() / max(((ref - est) ** 2).sum(), 1e-9) + 1e-12)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["htdemucs", "htdemucs_6s", "scnet_large"])
    ap.add_argument("--modes", nargs="+", default=["whole", "live"])
    ap.add_argument("--hop", type=float, default=0.5)
    ap.add_argument("--lookahead", type=float, default=0.5)
    ap.add_argument("--tracks", type=int, default=20)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    tracks = sorted(TRACKS.glob("Track*"))[:args.tracks]
    data = [references(t) for t in tracks]
    print(f"{'model':<13}{'mode':<7}" + "".join(f"{g + ' SDR':>11}" for g in GROUPS) + f"{'ms/window':>11}{'x real time':>13}")
    for name in args.models:
        model = sep.load_model(name)
        window = 11.0 if name == "scnet_large" else 7.8
        for mode in args.modes:
            scores, windows, busy, dur = {g: [] for g in GROUPS}, [], 0.0, 0.0
            for mix, sr, refs in data:
                x = librosa.resample(mix, orig_sr=sr, target_sr=model.samplerate)
                x = np.stack([x, x]).astype(np.float32)
                t0 = time.perf_counter()
                if mode == "whole":
                    stems = sep.separate(model, x)
                else:
                    stems, times = sep.live(model, x, model.samplerate, args.hop, args.lookahead, window)
                    windows += times
                busy += time.perf_counter() - t0
                dur += len(mix) / sr
                for g in GROUPS:
                    if np.abs(refs[g]).max() < 1e-4:
                        continue  # no such instrument in this song
                    est = stems["other"] if g == "other" else stems[g]
                    if g == "other":  # the 6-stem model splits "other" into piano, guitar, other
                        est = sum(stems[s] for s in ("other", "piano", "guitar") if s in stems)
                    est = librosa.resample(est.mean(0), orig_sr=model.samplerate, target_sr=sr)
                    scores[g].append(sdr(refs[g], est))
            ms = f"{np.median(windows) * 1000:.0f}" if windows else "–"
            print(f"{name:<13}{mode:<7}" + "".join(f"{np.median(scores[g]):>11.2f}" for g in GROUPS)
                  + f"{ms:>11}{dur / busy:>13.1f}", flush=True)


if __name__ == "__main__":
    main()
