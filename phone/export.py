"""Band mode's two models for a phone's browser: BTC (chords) and Beat This! (beats) as ONNX, their
audio front ends as tables, and the PC's answers on rendered songs to check the phone against.

Runs in band mode's environment, with ONNX added for this run only:
  uv run --project models/band --with onnx --with onnxruntime phone/export.py [--songs rock-C jazz-iiVI] [--skip-live]
      [--root PATH]   (the checkout holding models/band/btc and data/, if not this one: a worktree)
      [--hop-frames 1]  (only the PC's live answers at that step, as <song>.ref-hop1.json: live.py's
                        command line steps 1 frame, ~0.09 s; the files above use StreamingBand's 3)

Writes data/phone/:
  btc_large.onnx         BTC, large vocabulary: features (1, 108, 144) -> logits (1, 108, 170)
  beat_this_final0.onnx  Beat This! final0: log-mel (1, 501, 128) -> beat, downbeat logits (1, 501)
  frontend.json/.bin     the tables the page's JavaScript needs to make the models' inputs:
                         BTC's constant-Q filters (sparse, in the FFT domain) and normalisation,
                         Beat This!'s mel filters and window, BTC's 170 chord names
  <song>.f32             the song at 22,050 Hz, mono, float32
  <song>.check.f32       one window's inputs from the middle of the song, for phone/frontend_test.mjs:
                         BTC's features by librosa, then by the page's method in numpy (108 x 144
                         each), then Beat This!'s log-mel by torchaudio (501 x 128)
  <song>.ref.json        the PC's live run on it (PyTorch, librosa): each step's committed chord
                         labels and beat logits, as models/band/live.py commits them

The live steps are those of band mode (live.py, StreamingBand): every 3 BTC frames (6,144 samples,
~0.28 s) BTC runs on the last 108 frames (~10 s) and Beat This! on the last 10 s; the chord frames
3 frames before the newest audio are committed, and the beat frames 0.3 s before it.

BTC's input in the browser: librosa computes the constant-Q transform octave by octave, halving the
sample rate each time, and estimates the tuning on every call. The page instead applies librosa's
own filters at the full rate, on one 32,768-point FFT per frame, with the tuning fixed at A440; the
difference in the features is printed here (numpy, same method as the page) and the chords compared
on the phone.
"""

import argparse
import importlib
import json
import sys
import time
from pathlib import Path

import librosa
import numpy as np
import onnxruntime as ort
import torch

ROOT = Path(__file__).resolve().parent.parent
if "--root" in sys.argv:
    ROOT = Path(sys.argv[sys.argv.index("--root") + 1]).resolve()
OUT = ROOT / "data" / "phone"
sys.path.insert(0, str(ROOT / "models" / "band"))
band = importlib.import_module("run")  # models/band/run.py: Chords, Beats
band.DEVICE = "cpu"

SR = 22050
HOP_FRAMES, LOOK_FRAMES = 3, 3  # live.py defaults
BEAT_LOOK = 15  # 0.3 s at 50 fps


class BTCLogits(torch.nn.Module):
    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, feats):
        out, _ = self.model.self_attn_layers(feats)
        return self.model.output_layer.output_projection(out)


class BeatLogits(torch.nn.Module):
    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, spect):
        out = self.model(spect)
        return out["beat"], out["downbeat"]


def export(module, example, path, inputs, outputs):
    torch.onnx.export(module, (example,), str(path), input_names=inputs, output_names=outputs,
                      opset_version=17, dynamo=False)
    sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    with torch.no_grad():
        want = module(example)
    want = want if isinstance(want, tuple) else (want,)
    got = sess.run(None, {inputs[0]: example.numpy()})
    err = max(float(np.abs(g - w.numpy()).max()) for g, w in zip(got, want))
    print(f"{path.name}: {path.stat().st_size / 1e6:.1f} MB, ONNX Runtime vs PyTorch max |diff| {err:.2e}")
    return sess


def cqt_kernel(chords):
    """librosa's constant-Q filters for all 144 bins at the full rate, in the FFT domain (sparse),
    already divided by sqrt(filter length) as librosa's scale=True does. Tuning fixed at 0."""
    f = chords.config.feature
    constantq = importlib.import_module("librosa.core.constantq")
    freqs = librosa.cqt_frequencies(f["n_bins"], fmin=librosa.note_to_hz("C1"), bins_per_octave=f["bins_per_octave"])
    alpha = librosa.filters._relative_bandwidth(freqs=freqs)
    basis, n_fft, _ = constantq.__dict__["__vqt_filter_fft"](SR, freqs, 1, 1, 0.01, window="hann", gamma=0.0,
                                                               dtype=np.complex64, alpha=alpha)
    lengths, _ = librosa.filters.wavelet_lengths(freqs=freqs, sr=SR, window="hann", filter_scale=1, gamma=0, alpha=alpha)
    basis = basis.tocsr().astype(np.complex64)
    basis = basis.multiply(1 / np.sqrt(lengths)[:, None]).tocsr()
    return basis, n_fft


def cqt_full_rate(audio, basis, n_fft, hop):
    """The page's method in numpy: zero-padded centred frames (librosa's pad_mode='constant'),
    rfft, sparse filters. Returns |CQT| (bins, frames)."""
    n = 1 + len(audio) // hop
    pad = np.pad(audio, (n_fft // 2, n_fft // 2))
    frames = np.lib.stride_tricks.sliding_window_view(pad, n_fft)[::hop][:n]
    return np.abs(basis @ np.fft.rfft(frames, axis=1).T)


def live_run(audio, chords, beats, cqt=None, hop_frames=HOP_FRAMES):
    """band mode's live steps on a song. `cqt`: (basis, n_fft) to use the full-rate features instead
    of librosa's. Returns committed chord labels per BTC frame and beat logits per beat frame."""
    win, hop = chords.steps * chords.hop, hop_frames * chords.hop
    beat_win = int(500 / band.BEAT_FPS * SR)  # live.py: the last 500 beat frames of audio
    buf = np.concatenate([np.zeros(win, np.float32), audio])
    labels, beat, down, times = {}, {}, {}, []
    for received in range(hop, len(audio) + 1, hop):
        window = buf[received:received + win]
        t0 = time.perf_counter()
        if cqt is None:
            feats = chords.features(window)
        else:
            feats = (np.log(cqt_full_rate(window, *cqt, chords.hop) + 1e-6).T - chords.mean) / chords.std
        # The window has 109 frames; live.py runs them as 2 blocks of 108, the second (frame 108
        # alone) never committed (it is within the lookahead): the first block is enough
        with torch.no_grad():
            logits = chords.model.output_layer.output_projection(
                chords.model.self_attn_layers(torch.tensor(feats[None, :chords.steps], dtype=torch.float32))[0])[0].numpy()
        pred = logits.argmax(-1)
        first = (received - win) // chords.hop
        nf = len(feats)
        for i in range(nf - LOOK_FRAMES - hop_frames, nf - LOOK_FRAMES):
            if first + i >= 0:
                labels[first + i] = int(pred[i])
        spect = beats.frames.signal2spect(window[-beat_win:], SR)
        with torch.inference_mode():
            out = beats.frames.model(spect.unsqueeze(0))
        b, d = out["beat"][0].numpy(), out["downbeat"][0].numpy()
        end = round(received / SR * band.BEAT_FPS)
        start = end - len(b)
        hop_b = round(hop / SR * band.BEAT_FPS) + 1
        for i in range(len(b) - BEAT_LOOK - hop_b, len(b) - BEAT_LOOK):
            if start + i >= 0:
                beat[start + i], down[start + i] = float(b[i]), float(d[i])
        times.append(time.perf_counter() - t0)
    return labels, beat, down, times


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--songs", nargs="+", default=["rock-C", "jazz-iiVI"])
    ap.add_argument("--root", type=Path)
    ap.add_argument("--skip-live", action="store_true", help="no live runs (the reference answers)")
    ap.add_argument("--hop-frames", type=int, default=HOP_FRAMES, help="another step: its live answers only")
    args = ap.parse_args()
    refs_only = args.hop_frames != HOP_FRAMES
    OUT.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(8)

    chords, beats = band.Chords("large"), band.Beats()
    if refs_only:
        basis, n_fft = cqt_kernel(chords)
        for song in args.songs:
            audio = np.fromfile(OUT / f"{song}.f32", dtype=np.float32)
            ref = {}
            for name, cqt in (("librosa", None), ("full_rate", (basis, n_fft))):
                labels, beat, down, times = live_run(audio, chords, beats, cqt, args.hop_frames)
                ref[name] = {"labels": labels, "beat": beat, "down": down, "step_ms_cpu": 1000 * float(np.median(times))}
                print(f"{song}, step {args.hop_frames} frames, {name} features: {len(times)} steps")
            (OUT / f"{song}.ref-hop{args.hop_frames}.json").write_text(json.dumps(ref))
        return
    btc = BTCLogits(chords.model).eval()
    export(btc, torch.randn(1, chords.steps, 144), OUT / "btc_large.onnx", ["feats"], ["logits"])
    beat_frames = 1 + round(10.0 * SR) // 441
    bt = BeatLogits(beats.frames.model).eval()
    export(bt, torch.randn(1, beat_frames, 128), OUT / "beat_this_final0.onnx", ["spect"], ["beat", "downbeat"])

    # Front-end tables
    basis, n_fft = cqt_kernel(chords)
    mel = beats.frames.spect.spect_class
    fb = mel.mel_scale.fb.numpy().astype(np.float32)  # (513, 128)
    window = mel.spectrogram.window.numpy().astype(np.float32)  # periodic Hann, 1024
    norm = float(np.sqrt(len(window)))  # normalized="frame_length": torch.stft's 1/sqrt(n_fft)
    blobs, meta = [], {}

    def add(name, arr):
        arr = np.ascontiguousarray(arr)
        meta[name] = {"offset": sum(b.nbytes for b in blobs), "length": int(arr.size), "dtype": str(arr.dtype)}
        blobs.append(arr)

    add("cqt_indptr", basis.indptr.astype(np.int32))
    add("cqt_indices", basis.indices.astype(np.int32))
    add("cqt_re", basis.data.real.astype(np.float32))
    add("cqt_im", basis.data.imag.astype(np.float32))
    add("mel_fb", fb)
    add("mel_window", window)
    (OUT / "frontend.bin").write_bytes(b"".join(b.tobytes() for b in blobs))
    meta.update({
        "sr": SR, "cqt_n_fft": n_fft, "cqt_hop": chords.hop, "cqt_bins": 144, "btc_steps": chords.steps,
        "btc_mean": float(chords.mean), "btc_std": float(chords.std), "btc_labels": [chords.labels[i] for i in range(len(chords.labels))],
        "mel_n_fft": 1024, "mel_hop": 441, "mel_bins": 128, "mel_norm": norm, "mel_log_mult": 1000.0,
        "beat_frames": beat_frames, "beat_fps": band.BEAT_FPS,
        "live": {"hop_frames": HOP_FRAMES, "look_frames": LOOK_FRAMES, "beat_look": BEAT_LOOK},
    })
    (OUT / "frontend.json").write_text(json.dumps(meta))
    print(f"constant-Q filters: {basis.nnz} non-zero values, FFT {n_fft}; mel filters {fb.shape}")

    for song in args.songs:
        audio, _ = librosa.load(str(ROOT / "data" / "band" / f"{song}.wav"), sr=SR, mono=True)
        audio = audio.astype(np.float32)
        audio.tofile(OUT / f"{song}.f32")
        # Features: librosa vs the page's method, on one 10 s window from the middle
        mid = audio[len(audio) // 2 - 108 * 2048 // 2:][:108 * 2048]
        a = chords.features(mid)
        b = (np.log(cqt_full_rate(mid, basis, n_fft, chords.hop) + 1e-6).T - chords.mean) / chords.std
        inner = slice(8, -8)  # away from the window's zero-padded edges
        print(f"{song}: features, full rate vs librosa (normalised units, std 1): "
              f"median |diff| {np.median(np.abs(a - b)[inner]):.3f}, p99 {np.percentile(np.abs(a - b)[inner], 99):.3f}")
        mel = beats.frames.signal2spect(mid[-int(500 / band.BEAT_FPS * SR):], SR).numpy()
        np.concatenate([a[:108].ravel(), b[:108].ravel(), mel.ravel()]).astype(np.float32).tofile(OUT / f"{song}.check.f32")
        if args.skip_live:
            continue
        ref = {}
        for name, cqt in (("librosa", None), ("full_rate", (basis, n_fft))):
            labels, beat, down, times = live_run(audio, chords, beats, cqt)
            ref[name] = {"labels": labels, "beat": beat, "down": down, "step_ms_cpu": 1000 * float(np.median(times))}
            print(f"  live run, {name} features: {len(times)} steps, median {ref[name]['step_ms_cpu']:.0f} ms a step (PC CPU, PyTorch)")
        same = np.mean([ref["librosa"]["labels"][k] == ref["full_rate"]["labels"].get(k) for k in ref["librosa"]["labels"]])
        print(f"  chord frames the same with both features: {100 * same:.1f}%")
        (OUT / f"{song}.ref.json").write_text(json.dumps(ref))


if __name__ == "__main__":
    main()
