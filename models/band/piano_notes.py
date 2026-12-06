"""Piano notes for band mode (`--notes piano`): the keys-mode piano model on the same audio.

For solo piano, band mode's chords (BTC) read the harmony better than keys mode's note-based
logic (about 7 points more right roots on a real solo-piano capture), while the piano model gives exact notes about
0.2 s after they are played. This puts both together: same interface as notes.StreamingNotes.

    notes = PianoNotes()
    notes.push(block, sr)        # captured audio, any rate
    for n in notes.take():       # dict(kind "on"/"off", pitch, velocity, time)
        ...

threaded=True runs the piano model in a worker thread, when it is not a CUDA graph (on a Mac: Core ML). push() then
only queues the block, and the model runs beside band mode's own: on an M2 Pro, band mode with piano notes took
168-183% of real time inline and 75-81% with the thread, with the same notes (the synthetic clip). The notes then
arrive up to a step later, by an amount that depends on the machine's load, so their place against the beats can
differ from run to run: live results can differ slightly from a --file run of the same audio. live.py keeps it off
for --file and --steps runs, which must repeat exactly (replay.py --check).
"""

import queue
import sys
import threading
from pathlib import Path

import numpy as np
import soxr

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
from hearsight.live_piano import LivePianoTranscriber  # noqa: E402
from hearsight.piano_engine import SAMPLE_RATE, CudaGraphModel  # noqa: E402

CHECKPOINT = ROOT / "data" / "note_F1=0.9677_pedal_F1=0.9186.pth"
_RESET, _STOP = object(), object()  # worker-queue signals, in order with the blocks


class PianoNotes:
    def __init__(self, threaded=False):
        self.engine = LivePianoTranscriber(CHECKPOINT)
        self.resampler = None
        self.events = []
        self._lock = threading.Lock()  # events: added by the worker, taken by the caller
        self._queue = None
        if threaded and not isinstance(self.engine.model, CudaGraphModel):
            self._queue = queue.Queue()
            self._worker = threading.Thread(target=self._work, daemon=True)
            self._worker.start()

    def push(self, block, sr):
        if self._queue is not None:
            self._queue.put((np.array(block, np.float32), sr))
        else:
            self._push(block, sr)

    def _push(self, block, sr):
        if self.resampler is None:
            self.resampler = soxr.ResampleStream(sr, SAMPLE_RATE, 1, dtype="float32")
        out = self.resampler.resample_chunk(np.asarray(block, np.float32))
        if len(out):
            events = [{"kind": e.kind, "pitch": e.pitch, "velocity": e.velocity, "time": e.time}
                      for e in self.engine.push(out)]
            with self._lock:
                self.events += events

    def _work(self):
        while (item := self._queue.get()) is not _STOP:
            if item is _RESET:
                self._reset()
            else:
                self._push(*item)

    def take(self):
        with self._lock:
            out, self.events = self.events, []
        return out

    def reset(self):
        """New song: the model window forgets the previous one (the clock keeps going)."""
        if self._queue is not None:
            self._queue.put(_RESET)  # after the blocks already queued
        else:
            self._reset()

    def _reset(self):
        self.engine.audio[:] = 0
        with self._lock:
            self.events = []

    def stop(self):
        if self._queue is not None:
            self._queue.put(_STOP)
            self._worker.join(timeout=5)
        self.resampler = None  # release it before interpreter shutdown (nanobind reports it otherwise)
