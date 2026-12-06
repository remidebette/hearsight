"""Real-time piano transcription: push audio in, get note-on / note-off events out.

Same scheme as piano_engine.sliding_window_outputs (measured on MAESTRO and SMD), run
live: every `hop` seconds the last `window` seconds of audio go through the model
(piano_engine.window_model: replayed as a CUDA graph, or its note half through Core ML on a
Mac); the slice of frames ending `lookahead` before the newest audio is committed. Notes come
from the committed frames:
  post="stream" (default): hearsight/note_stream.py, the package's rules applied frame by frame;
                a note-on is emitted 2 frames after its onset peak, each step costs ~1 ms
  post="batch": the package's post-processor re-run on the last `analysis` seconds every step

    engine = LivePianoTranscriber(checkpoint)
    for block in audio_blocks:          # float32 mono at 16 kHz, any block size
        for ev in engine.push(block):   # NoteEvent(kind, pitch, velocity, time)
            ...
Event times are stream time: seconds of audio pushed since the start.
"""

import os
import time
from dataclasses import dataclass
from typing import cast

import numpy as np
import numpy.typing as npt

from hearsight.audio_window import AudioWindow
from hearsight.note_stream import NoteStream
from hearsight.piano_engine import FPS, FRAME_SAMPLES, SAMPLE_RATE, Outputs, to_notes, window_model
from hearsight.pitch import Pitch


@dataclass
class NoteEvent:
    kind: str  # "on" or "off"
    pitch: Pitch  # MIDI note number
    velocity: int
    time: float  # onset (for "on") or offset (for "off"), stream seconds
    emitted_at: float = 0.0  # stream seconds of audio received when the event was emitted


SILENCE = 1e-4  # a window whose loudest sample is below this (-80 dB) is silence: the model is skipped


class LivePianoTranscriber(AudioWindow):
    def __init__(self, checkpoint: str | os.PathLike[str], window_s: float = 2.0, hop_s: float = 0.1,
                 lookahead_s: float = 0.1, analysis_s: float = 4.0, device: str = "auto", post: str = "stream") -> None:
        self.post = post
        super().__init__(round(window_s * SAMPLE_RATE), round(hop_s * SAMPLE_RATE))
        self.win_f, self.hop_f = self.win // FRAME_SAMPLES, self.hop // FRAME_SAMPLES
        self.look_f = round(lookahead_s * FPS)
        self.analysis_f = round(analysis_s * FPS)
        self.model = window_model(checkpoint, self.win, device)
        self.reset()

    def reset(self) -> None:
        """Forget all audio and notes (start a new stream), keeping the model."""
        self.restart()  # the last `window` seconds silent, the clock at 0
        self.frames: Outputs | None = None  # committed frames, last `analysis` seconds: {key: (n, dims)}
        self.frames_start = 0  # global frame index of self.frames[...][0]
        self.last_onset: dict[Pitch, float] = {}  # pitch -> last emitted onset time
        self.active: dict[Pitch, float] = {}  # pitch -> onset time of the sounding note
        self.stream = NoteStream()
        self.timing: list[tuple[float, float]] = []  # per step: (model ms, post-processing ms), for latency measurements

    @property
    def committed_time(self) -> float:
        """Stream time up to which frames are committed (newest audio minus the lookahead)."""
        return self.received / SAMPLE_RATE - self.look_f / FPS

    def push(self, block: npt.ArrayLike) -> list[NoteEvent]:
        """Feed audio; returns the note events decided. A block holding several hops of audio (the
        live loop hands over everything that piled up while it was busy) is caught up in one
        model run at its last hop, committing all their frames: the window covers them, and
        falling behind real time can't add up (one step a hop never caught up once the steps
        got slower than the hop, as with --fast next to other GPU work)."""
        events: list[NoteEvent] = []
        for hops in self.slide(np.asarray(block, np.float32)):
            events += self._step(hops)
        return events

    def _step(self, hops: int = 1) -> list[NoteEvent]:
        t0 = time.perf_counter()
        n = min(hops * self.hop_f, self.win_f - self.look_f)  # frames to commit
        lo = self.win_f - self.look_f - n
        if np.abs(self.audio).max() < SILENCE:  # nothing playing: no notes, and the GPU stays idle
            sl = {k: np.zeros((n, d), np.float32) for k, d in self.model.dims.items()}
        else:
            sl = self.model.run(self.audio, lo, n)
        t1 = time.perf_counter()

        if self.post == "stream":
            end_frame = self.received // FRAME_SAMPLES - self.look_f  # global frame after the last committed one
            now = self.received / SAMPLE_RATE
            # the stream's pitches are NumPy integers, used as ints
            events = [NoteEvent(kind, cast(Pitch, p), v, t, now)
                      for kind, p, v, t in self.stream.push(sl, end_frame - n)]
            self.timing.append(((t1 - t0) * 1000, (time.perf_counter() - t1) * 1000))
            return events

        if self.frames is None:
            self.frames = {k: np.zeros((0, v.shape[1]), np.float32) for k, v in sl.items()}
            # global frame of the first committed slice
            self.frames_start = self.received // FRAME_SAMPLES - self.look_f - n
        for k in self.frames:
            self.frames[k] = np.concatenate([self.frames[k], sl[k]])[-self.analysis_f:]
        n = len(self.frames["frame_output"])
        end_frame = self.received // FRAME_SAMPLES - self.look_f  # global frame after the last committed one
        self.frames_start = end_frame - n
        events = self._emit(end_frame / FPS)
        self.timing.append(((t1 - t0) * 1000, (time.perf_counter() - t1) * 1000))
        return events

    def _emit(self, committed_end: float) -> list[NoteEvent]:
        assert self.frames is not None  # only called from _step, which fills the frames first
        notes, _ = to_notes(self.frames)
        start = self.frames_start / FPS
        now = self.received / SAMPLE_RATE
        events: list[NoteEvent] = []
        for note in sorted(notes, key=lambda e: e["onset_time"]):
            p = Pitch(int(note["midi_note"]))
            on, off = start + float(note["onset_time"]), start + float(note["offset_time"])
            # New onset, if not a re-detection of one already emitted (frames shift by ~1 between passes)
            if on > self.last_onset.get(p, -1.0) + 0.03:
                if p in self.active:  # re-struck before its offset was seen
                    events.append(NoteEvent("off", p, 0, on, now))
                self.last_onset[p] = on
                self.active[p] = on
                events.append(NoteEvent("on", p, int(note["velocity"]), on, now))
            # Finished: its offset is inside the committed frames, not at their edge
            if p in self.active and abs(self.active[p] - on) < 0.03 and off < committed_end - 0.05:
                del self.active[p]
                events.append(NoteEvent("off", p, 0, off, now))
        return events
