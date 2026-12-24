"""Piano transcription on sliding windows, the way the real-time engine will run.

The ByteDance model (Kong et al.) is bidirectional, so it is run on a fixed-size window
of the most recent audio, every `hop` seconds. From each window only a slice of
`hop` frames is kept ("committed"), ending `lookahead` seconds before the newest audio:
the model needs a little audio after a note to place it well. The committed slices are
stitched into one frame-level output, then turned into notes by the package's own
post-processor, exactly as for a whole file.

At stream time t, the engine sees audio [t - window, t) and commits frames for
[t - lookahead - hop, t - lookahead). Lag behind the music is about
lookahead + hop + inference time.

The live engine runs the model on one window at a time through window_model(): a CUDA graph on
an NVIDIA GPU; on a Mac, the note half (no pedal) exported to ONNX and run by ONNX Runtime's Core
ML provider; elsewhere PyTorch as it is. Run as it is, the GRUs' small steps make one 2 s window
slow on a Mac (M2 Pro: 308 ms on the CPU, 771 ms on its GPU); through Core ML it takes 54 ms.
"""

import contextlib
import io
import os
import sys
import warnings
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Protocol, cast

import numpy as np
import numpy.typing as npt
import torch
from piano_transcription_inference import config  # ty: ignore[import-not-found]
from piano_transcription_inference.models import Note_pedal  # ty: ignore[import-not-found]
from piano_transcription_inference.utilities import RegressionPostProcessor  # ty: ignore[import-not-found]

SAMPLE_RATE: int = config.sample_rate  # 16 kHz
FPS: int = config.frames_per_second  # 100 frames/s
FRAME_SAMPLES = SAMPLE_RATE // FPS

# The post-processor's events: {"onset_time", "offset_time", "midi_note", "velocity"} for notes,
# {"onset_time", "offset_time"} for the pedal (None when the outputs have no pedal)
Events = list[dict[str, float]]
Outputs = dict[str, npt.NDArray[np.float32]]


def load_model(checkpoint: str | os.PathLike[str], device: str = "cuda") -> torch.nn.Module:
    model = Note_pedal(frames_per_second=FPS, classes_num=config.classes_num)
    with contextlib.redirect_stdout(io.StringIO()):
        state = torch.load(checkpoint, map_location=device)
    model.load_state_dict(state["model"], strict=False)
    return cast(torch.nn.Module, model.to(device).eval())


def record_graph(model: torch.nn.Module, static_in: torch.Tensor) -> tuple[torch.cuda.CUDAGraph, dict[str, torch.Tensor]]:
    """The model's forward pass on `static_in` recorded as a CUDA graph -> (graph, its outputs). The GRUs launch
    two tiny kernels per frame, so the model run eagerly is bound by the CPU's launch overhead; graph.replay()
    runs the recorded pass in one call, on what `static_in` holds then, into the same output tensors. Three
    warm-up runs on a side stream first, as PyTorch asks before recording."""
    with torch.no_grad():
        side = torch.cuda.Stream()  # torch leaves Stream() unannotated
        side.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(side):
            for _ in range(3):
                model(static_in)
        torch.cuda.current_stream().wait_stream(side)
        graph = torch.cuda.CUDAGraph()
        with torch.cuda.graph(graph):
            static_out = cast(dict[str, torch.Tensor], model(static_in))
    return graph, static_out


class WindowModel(Protocol):
    """The piano model on windows of one fixed length (samples at 16 kHz)."""

    dims: dict[str, int]  # output name -> values per frame

    def run(self, audio: npt.NDArray[np.float32], lo: int, n: int) -> Outputs:
        """The outputs of one window, frames lo to lo + n only: {name: (n, dims)}."""
        ...


class CudaGraphModel:
    """The whole model replayed as a CUDA graph (record_graph), on CUDA."""

    def __init__(self, checkpoint: str | os.PathLike[str], win: int) -> None:
        self.model = load_model(checkpoint, "cuda")
        self.static_in = torch.zeros(1, win, device="cuda")
        self.graph, self.static_out = record_graph(self.model, self.static_in)
        self.dims = {k: v.shape[2] for k, v in self.static_out.items()}

    def run(self, audio: npt.NDArray[np.float32], lo: int, n: int) -> Outputs:
        self.static_in.copy_(torch.from_numpy(audio))
        self.graph.replay()
        return {k: v[0, lo:lo + n].float().cpu().numpy() for k, v in self.static_out.items()}  # waits for the GPU


class TorchModel:
    """The whole model run as it is, on any PyTorch device: a fallback, slow on one window at a time."""

    def __init__(self, checkpoint: str | os.PathLike[str], win: int, device: str) -> None:
        self.model, self.device = load_model(checkpoint, device), device
        self.dims = {k: v.shape[1] for k, v in self.run(np.zeros(win, np.float32), 0, 1).items()}

    def run(self, audio: npt.NDArray[np.float32], lo: int, n: int) -> Outputs:
        with torch.no_grad():
            out = self.model(torch.from_numpy(audio)[None, :].to(self.device))
        return {k: v[0, lo:lo + n].float().cpu().numpy() for k, v in out.items()}


class _Outputs(torch.nn.Module):
    """A model's output dict as a tuple in name order, as ONNX export needs."""

    def __init__(self, model: torch.nn.Module) -> None:
        super().__init__()
        self.model = model

    def forward(self, audio: torch.Tensor) -> tuple[torch.Tensor, ...]:
        out: dict[str, torch.Tensor] = self.model(audio)
        return tuple(out[k] for k in sorted(out))


class CoreMLModel:
    """The note half of the model (no pedal: the live engine reads the note outputs only) exported to ONNX for one
    window length and run by ONNX Runtime's Core ML provider (an ML program on all of the Mac's compute units),
    with its CPU provider for what Core ML doesn't take. Outputs within 5e-5 of PyTorch's.

    The export is kept next to the checkpoint (`<checkpoint>.notes-<win>.onnx`) and made again when older than it.
    It uses PyTorch's TorchScript exporter (dynamo=False): it handles the GRUs with no extra package."""

    def __init__(self, checkpoint: str | os.PathLike[str], win: int) -> None:
        import onnxruntime as ort  # ty: ignore[import-not-found]  # macOS only: a dependency there

        ckpt = Path(checkpoint)
        path = ckpt.with_name(f"{ckpt.stem}.notes-{win}.onnx")
        if not path.exists() or path.stat().st_mtime < ckpt.stat().st_mtime:
            note_model = cast(torch.nn.Module, load_model(checkpoint, "cpu").note_model)
            with torch.no_grad():
                names = sorted(note_model(torch.zeros(1, win)))
            tmp = path.with_suffix(".part")
            with warnings.catch_warnings():  # the exporter's deprecation and GRU notices
                warnings.simplefilter("ignore")
                torch.onnx.export(_Outputs(note_model).eval(), (torch.zeros(1, win),), str(tmp), input_names=["audio"],
                                  output_names=names, dynamo=False, opset_version=17)
            tmp.replace(path)
        options = ort.SessionOptions()
        options.log_severity_level = 3  # errors only: Core ML lists the nodes it leaves to the CPU
        self.session = ort.InferenceSession(str(path), options, providers=[
            ("CoreMLExecutionProvider", {"ModelFormat": "MLProgram", "MLComputeUnits": "ALL"}), "CPUExecutionProvider"])
        self.names = [o.name for o in self.session.get_outputs()]
        self.dims = {k: v.shape[1] for k, v in self.run(np.zeros(win, np.float32), 0, 1).items()}

    def run(self, audio: npt.NDArray[np.float32], lo: int, n: int) -> Outputs:
        # onnxruntime types an output as an array, a list, a dict or a sparse tensor: this model's are all arrays
        out = cast(list[npt.NDArray[np.float32]], self.session.run(None, {"audio": audio[None, :]}))
        return {k: np.ascontiguousarray(v[0, lo:lo + n], np.float32) for k, v in zip(self.names, out)}


def batch_device() -> str:
    """Where to run the model on many windows at once (sliding_window_outputs): CUDA, else the Apple GPU (MPS: fast
    in batches, though slow on one window at a time), else the CPU."""
    return "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"


def package_device() -> str:
    """The device for the package's whole-file PianoTranscription, which moves its model for CUDA only."""
    return "cuda" if torch.cuda.is_available() else "cpu"


def window_model(checkpoint: str | os.PathLike[str], win: int, device: str = "auto") -> WindowModel:
    """The model for windows of `win` samples on `device`: "cuda" (a CUDA graph), "coreml" (a Mac), or a PyTorch
    device run as it is ("cpu", "mps"). "auto" takes CUDA when there is one, else Core ML on a Mac, else the CPU."""
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "coreml" if sys.platform == "darwin" else "cpu"
    if device == "cuda":
        return CudaGraphModel(checkpoint, win)
    if device == "coreml":
        return CoreMLModel(checkpoint, win)
    return TorchModel(checkpoint, win, device)


def to_notes(output_dict: Mapping[str, npt.NDArray[np.float32]],
             onset_threshold: float = 0.3) -> tuple[Events, Events | None]:
    """Frame-level outputs -> (note events, pedal events), same thresholds as the package."""
    post = RegressionPostProcessor(
        FPS, classes_num=config.classes_num, onset_threshold=onset_threshold,
        offset_threshold=0.3, frame_threshold=0.1, pedal_offset_threshold=0.2)
    # The post-processor adds keys to the dict it is given, so hand it a copy
    return cast(tuple[Events, Events | None], post.output_dict_to_midi_events(dict(output_dict)))


def sliding_window_outputs(model: torch.nn.Module, audio: npt.NDArray[np.float32],
                           window_s: float = 4.0, hop_s: float = 0.25, lookaheads_s: Sequence[float] = (0.3,),
                           batch_size: int = 16, device: str = "cuda") -> dict[float, Outputs | None]:
    """Simulate the live engine over a whole recording.

    Windows are independent, so they are batched here for speed; the live engine runs
    one window per hop. Several lookaheads come out of the same windows, since they
    only change which slice of each window is committed.

    Returns {lookahead_s: output_dict} with arrays of shape (frames, dims).
    """
    win = round(window_s * SAMPLE_RATE)
    hop = round(hop_s * SAMPLE_RATE)
    win_f, hop_f = win // FRAME_SAMPLES, hop // FRAME_SAMPLES
    look_f = {la: round(la * FPS) for la in lookaheads_s}
    for la, lf in look_f.items():
        if lf + hop_f > win_f:
            raise ValueError(f"lookahead {la} s + hop {hop_s} s does not fit in a {window_s} s window")

    n_frames = len(audio) // FRAME_SAMPLES + 1
    # Stream index = audio index + win: silence before the start, and enough silence
    # after the end to flush the longest lookahead
    max_look = max(look_f.values()) * FRAME_SAMPLES
    ext = np.concatenate([np.zeros(win), audio, np.zeros(win + max_look + hop)]).astype(np.float32)
    stream_times = range(hop, len(audio) + max_look + 2 * hop, hop)

    outputs: dict[float, Outputs | None] = {la: None for la in lookaheads_s}
    times = list(stream_times)
    with torch.no_grad():
        for b in range(0, len(times), batch_size):
            batch_t = times[b:b + batch_size]
            x = torch.from_numpy(np.stack([ext[t:t + win] for t in batch_t])).to(device)
            out = {k: v.cpu().numpy() for k, v in model(x).items()}
            for la, lf in look_f.items():
                filled = outputs[la]
                if filled is None:
                    filled = outputs[la] = {k: np.zeros((n_frames, v.shape[-1]), np.float32) for k, v in out.items()}
                lo = win_f - lf - hop_f
                for j, t in enumerate(batch_t):
                    g0 = t // FRAME_SAMPLES - lf - hop_f  # first committed global frame
                    a, z = max(g0, 0), min(g0 + hop_f, n_frames)
                    if a >= z:
                        continue
                    for k, v in out.items():
                        filled[k][a:z] = v[j, lo + (a - g0):lo + (z - g0)]
    return outputs
