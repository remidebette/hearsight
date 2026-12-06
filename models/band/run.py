"""Band-mode models on audio files: BTC chords and Beat This! beats, whole file or live windows.

Runs in its own environment (models/band):
  cd models/band
  uv run run.py OUT_DIR AUDIO... [--mode whole|window] [--chords large|majmin]
                [--chord-hop 0.5] [--chord-lookahead 0.5] [--beat-window 10] [--beat-hop 0.25]
                [--beat-lookahead 0.3]

BTC (Park et al., ISMIR 2019): log-CQT at 22,050 Hz (144 bins, 24/octave, hop 2048 = ~93 ms),
bidirectional transformer over 108 frames (~10 s), one chord per frame.
  whole : consecutive 10 s segments (the repo's test.py)
  window: every `chord-hop`, the CQT of the last 10 s only (no future audio), and the frames
          ending `chord-lookahead` before the newest audio are kept

Beat This! (Foscarin et al., ISMIR 2024): log-mel at 50 fps, transformer, peak picking.
  whole : the package's chunked inference (30 s chunks)
  window: every `beat-hop`, the model on the last `beat-window` seconds; the logits ending
          `beat-lookahead` before the newest audio are kept, then peak-picked

Output per file: OUT_DIR/<stem>.json with chords [[start, end, label]], beats, downbeats and
the time one live window takes.
"""

import argparse
import importlib
import json
import sys
import time
import warnings
from pathlib import Path

import librosa
import numpy as np
import torch
import yaml

warnings.filterwarnings("ignore")
for _name, _type in (("float", float), ("int", int), ("bool", bool)):  # BTC (2019) uses aliases NumPy 2 removed
    if not hasattr(np, _name):
        setattr(np, _name, _type)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "btc"))
from btc_model import BTC_model  # noqa: E402
from utils.hparams import HParams  # noqa: E402
from utils.mir_eval_modules import idx2chord, idx2voca_chord  # noqa: E402

from beat_this.inference import Audio2Frames  # noqa: E402
from beat_this.model.postprocessor import Postprocessor  # noqa: E402

# On a Mac (M2 Pro), BTC's 10 s window takes 16.4 ms on its GPU (MPS) and 24.0 ms on its CPU, the same labels
DEVICE = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
BEAT_FPS = 50


def synchronize():
    """Wait for the work queued on DEVICE (for timings)."""
    if DEVICE == "cuda":
        torch.cuda.synchronize()
    elif DEVICE == "mps":
        torch.mps.synchronize()

# librosa rebuilds the CQT's filter bank on every call: 80% of a live window's CQT time. The
# filters depend only on the settings, so they are kept, and each call gets a copy (librosa
# rescales them in place per octave): the same features, 4x faster.
_constantq = importlib.import_module("librosa.core.constantq")
_filter_fft = _constantq.__dict__["__vqt_filter_fft"]
_filters = {}


def _cached_filter_fft(sr, freqs, *args, **kwargs):
    key = (sr, np.asarray(freqs).tobytes(), repr(args), repr(sorted(kwargs.items(), key=lambda kv: kv[0])))
    if key not in _filters:
        _filters[key] = _filter_fft(sr, freqs, *args, **kwargs)
    basis, n_fft, lengths = _filters[key]
    return basis.copy(), n_fft, lengths


_constantq.__dict__["__vqt_filter_fft"] = _cached_filter_fft


class Graph:
    """A model call replayed as a CUDA graph, one per input shape: the live windows always have the
    same shape, and both models are small enough that launching their kernels one by one took most
    of their time (BTC 11.6 -> 2.2 ms, Beat This! 10.5 -> 6.4 ms a window, the same outputs).
    `fn(x)` must return tensors; shapes above `max_numel` (whole songs) run as usual, and so does
    everything if a capture fails."""

    def __init__(self, fn, max_numel=1_000_000):
        self.fn, self.max_numel, self.graphs = fn, max_numel, {}

    def __call__(self, x):
        if DEVICE != "cuda" or x.numel() > self.max_numel:  # CUDA graphs need CUDA
            return self.fn(x)
        key = tuple(x.shape)
        if key not in self.graphs:
            try:
                self.graphs[key] = self._capture(x)
            except RuntimeError as e:
                print(f"CUDA graph not used ({e}); running the model as usual", file=sys.stderr)
                self.max_numel = -1
                return self.fn(x)
        graph, static, out = self.graphs[key]
        static.copy_(x)
        graph.replay()
        return out

    def _capture(self, x):
        static = x.clone()
        side = torch.cuda.Stream()
        side.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(side):
            for _ in range(3):  # warm-up outside the capture, as CUDA graphs need
                self.fn(static)
        torch.cuda.current_stream().wait_stream(side)
        graph = torch.cuda.CUDAGraph()
        with torch.cuda.graph(graph):
            out = self.fn(static)
        return graph, static, out


class Chords:
    def __init__(self, vocab="large", average=None):
        """`average`: a second checkpoint of the same model (large vocabulary), whose probabilities are
        averaged with BTC's (ChordMini, Oct 2026: other training, its own normalisation)."""
        # HParams.load uses yaml.load without a Loader, which current PyYAML rejects
        with open(HERE / "btc" / "run_config.yaml") as f:
            self.config = HParams(**yaml.safe_load(f))
        if vocab == "large":
            self.config.feature["large_voca"] = True
            self.config.model["num_chords"] = 170
            ckpt, self.labels = HERE / "btc" / "test" / "btc_model_large_voca.pt", idx2voca_chord()
        else:
            ckpt, self.labels = HERE / "btc" / "test" / "btc_model.pt", idx2chord
        state = torch.load(ckpt, map_location=DEVICE, weights_only=False)
        self.mean, self.std = state["mean"], state["std"]
        self.model = self._build(state["model"])
        self.second = None
        if average:
            state = torch.load(average, map_location=DEVICE, weights_only=False)
            self.second = self._build(state["model_state_dict"])
            self.mean2, self.std2 = float(state["normalization"]["mean"]), float(state["normalization"]["std"])
        self.sr = self.config.mp3["song_hz"]
        self.hop = self.config.feature["hop_length"]
        self.steps = self.config.model["timestep"]
        self.fps = self.sr / self.hop
        # Set before the first predict (the CUDA graph is captured then): predict also keeps each frame's
        # probabilities over the 170 labels in `last_probs` (live.py --steps saves them)
        self.keep_probs, self.last_probs = False, None
        self.run = Graph(self._run, max_numel=4 * self.steps * 144)  # live windows are 2 blocks

    def _build(self, weights):
        model = BTC_model(config=self.config.model).to(DEVICE).eval()
        model.load_state_dict(weights)
        # BTC keeps its position signal and attention mask as plain CPU tensors, copied to the GPU
        # on every call (and blocking a CUDA graph): they go to the GPU once
        for m in model.modules():
            for name in ("timing_signal", "bias_mask"):
                v = getattr(m, name, None)
                if isinstance(v, torch.Tensor) and v.device.type != DEVICE:
                    setattr(m, name, v.to(DEVICE))
        return model

    def features(self, audio):
        f = self.config.feature
        cqt = librosa.cqt(audio, sr=self.sr, n_bins=f["n_bins"], bins_per_octave=f["bins_per_octave"], hop_length=self.hop)
        return ((np.log(np.abs(cqt) + 1e-6)).T - self.mean) / self.std  # (frames, 144)

    def predict(self, feats):
        """(frames, 144) -> label index per frame, in blocks of `steps` frames."""
        n = len(feats)
        pad = (-n) % self.steps
        x = torch.tensor(np.pad(feats, ((0, pad), (0, 0))), dtype=torch.float32, device=DEVICE)
        x = x.reshape(-1, self.steps, x.shape[1])
        with torch.no_grad():
            pred = self.run(x)
        if self.keep_probs:
            pred, probs = pred
            self.last_probs = probs.reshape(-1, probs.shape[-1]).float().cpu().numpy()[:n]
        return pred.reshape(-1).cpu().numpy()[:n]

    def _run(self, x):
        """Label per frame (and with keep_probs, the probabilities it was chosen from: BTC's softmax, or the
        mean of both models' with an average checkpoint; the label is chosen as without them)."""
        out, _ = self.model.self_attn_layers(x)
        if self.second is None:
            pred, _ = self.model.output_layer(out)
            if not self.keep_probs:
                return pred
            return pred, torch.softmax(self.model.output_layer.output_projection(out), -1)
        other, _ = self.second.self_attn_layers((x * self.std + self.mean - self.mean2) / self.std2)
        both = (torch.softmax(self.model.output_layer.output_projection(out), -1)
                + torch.softmax(self.second.output_layer.output_projection(other), -1))
        return (both.argmax(-1), both / 2) if self.keep_probs else both.argmax(-1)

    def whole(self, audio):
        return self.predict(self.features(audio))

    def window(self, audio, hop_s, look_s):
        """Frame labels on the global frame grid, each from a window that ends at most `look_s` later."""
        win = self.steps * self.hop  # ~10 s
        n_frames = len(audio) // self.hop + 1
        labels = np.full(n_frames, -1)
        hop = max(self.hop, round(hop_s * self.sr / self.hop) * self.hop)
        look_f = round(look_s * self.fps)
        hop_f = hop // self.hop
        ext = np.concatenate([np.zeros(win, np.float32), audio, np.zeros(hop + look_f * self.hop, np.float32)])
        for t in range(hop, len(audio) + (look_f + 1) * self.hop + hop, hop):  # t = newest sample, in audio time
            seg = ext[t:t + win]  # audio [t - win, t)
            pred = self.predict(self.features(seg))
            first = (t - win) // self.hop  # global frame of window frame 0
            nf = len(pred)
            for i in range(nf - look_f - hop_f, nf - look_f):
                g = first + i
                if 0 <= g < n_frames:
                    labels[g] = pred[i]
        return labels

    def segments(self, labels):
        out, start = [], 0
        for i in range(1, len(labels) + 1):
            if i == len(labels) or labels[i] != labels[start]:
                if labels[start] >= 0:
                    out.append([start / self.fps, i / self.fps, self.labels[int(labels[start])]])
                start = i
        return out

    def time_window(self):
        seg = np.random.randn(self.steps * self.hop).astype(np.float32) * 0.05
        self.predict(self.features(seg))
        t0 = time.perf_counter()
        for _ in range(5):
            self.predict(self.features(seg))
        return (time.perf_counter() - t0) / 5 * 1000


class Beats:
    def __init__(self, checkpoint="final0"):
        self.frames = Audio2Frames(checkpoint, device=DEVICE)
        self.post = Postprocessor(type="minimal", fps=BEAT_FPS)
        self.run = Graph(lambda spect: tuple(self.frames.model(spect).values()))

    def live(self, audio22):
        """Beat and downbeat logits (numpy) for one live window of audio, as a CUDA graph."""
        with torch.inference_mode():
            spect = self.frames.signal2spect(audio22, 22050).unsqueeze(0)
            beat, down = self.run(spect)
        return beat[0].float().cpu().numpy(), down[0].float().cpu().numpy()

    def logits(self, audio22):
        beat, down = self.frames(audio22, 22050)
        return beat.cpu(), down.cpu()

    def whole(self, audio22):
        return self.post(*self.logits(audio22))

    def window(self, audio22, win_s, hop_s, look_s):
        spect = self.frames.signal2spect(audio22, 22050)  # (frames, 128); its frames only look ~23 ms ahead
        n = len(spect)
        win, hop, look = round(win_s * BEAT_FPS), round(hop_s * BEAT_FPS), round(look_s * BEAT_FPS)
        beat = torch.full((n,), -1000.0)
        down = torch.full((n,), -1000.0)
        with torch.inference_mode():
            for t in range(hop, n + look + hop, hop):  # t = newest frame
                lo = max(0, t - win)
                chunk = spect[lo:min(t, n)]
                if len(chunk) < 10:
                    continue
                pred = self.frames.model(chunk.unsqueeze(0))
                b, d = pred["beat"][0].float().cpu(), pred["downbeat"][0].float().cpu()
                a, z = max(0, t - look - hop), min(n, t - look)
                if a < z:
                    beat[a:z] = b[a - lo:z - lo]
                    down[a:z] = d[a - lo:z - lo]
        return self.post(beat, down)

    def time_window(self, win_s):
        spect = torch.randn(round(win_s * BEAT_FPS), 128, device=DEVICE)
        with torch.inference_mode():
            self.frames.model(spect.unsqueeze(0))
            synchronize()
            t0 = time.perf_counter()
            for _ in range(10):
                self.frames.model(spect.unsqueeze(0))
            synchronize()
        return (time.perf_counter() - t0) / 10 * 1000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("audio", type=Path, nargs="+")
    ap.add_argument("--mode", choices=["whole", "window"], default="whole")
    ap.add_argument("--chords", choices=["large", "majmin"], default="large")
    ap.add_argument("--chord-hop", type=float, default=0.5)
    ap.add_argument("--chord-lookahead", type=float, default=0.5)
    ap.add_argument("--beat-window", type=float, default=10.0)
    ap.add_argument("--beat-hop", type=float, default=0.25)
    ap.add_argument("--beat-lookahead", type=float, default=0.3)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    chords, beats = Chords(args.chords), Beats()
    chord_ms, beat_ms = chords.time_window(), beats.time_window(args.beat_window)
    print(f"one window: BTC {chord_ms:.0f} ms (CQT + model, 10 s), Beat This {beat_ms:.0f} ms ({args.beat_window:g} s)", flush=True)

    for path in args.audio:
        t0 = time.perf_counter()
        a_btc, _ = librosa.load(str(path), sr=chords.sr, mono=True)
        a_beat = a_btc if chords.sr == 22050 else librosa.resample(a_btc, orig_sr=chords.sr, target_sr=22050)
        if args.mode == "whole":
            labels = chords.whole(a_btc)
            b, d = beats.whole(a_beat)
        else:
            labels = chords.window(a_btc, args.chord_hop, args.chord_lookahead)
            b, d = beats.window(a_beat, args.beat_window, args.beat_hop, args.beat_lookahead)
        result = {
            "mode": args.mode, "chords_vocab": args.chords, "file": str(path.resolve()),
            "chords": chords.segments(labels), "beats": [float(x) for x in b], "downbeats": [float(x) for x in d],
            "chord_ms_per_window": chord_ms, "beat_ms_per_window": beat_ms,
            "lag": {"chords": args.chord_hop + args.chord_lookahead + chord_ms / 1000,
                    "beats": args.beat_hop + args.beat_lookahead + beat_ms / 1000} if args.mode == "window" else None,
        }
        (args.out_dir / f"{path.stem}.json").write_text(json.dumps(result))
        print(f"{path.name}: {len(result['chords'])} chord segments, {len(b)} beats, {len(d)} downbeats "
              f"in {time.perf_counter() - t0:.1f} s", flush=True)


if __name__ == "__main__":
    main()
