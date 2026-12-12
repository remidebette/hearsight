"""Streaming version of the piano package's note post-processing, vectorised over the 88 pitches.

Same rules as piano_transcription_inference (RegressionPostProcessor.get_binarized_output_from_
regression + piano_vad.note_detection_with_onset_offset_regress), applied frame by frame as
frames are committed, instead of re-decoding a multi-second buffer on every step:
  - onset at frame n: reg_onset[n] > 0.3, rising over the 2 frames before and falling over the 2
    after; its time is refined by the regression shift. Known 2 frames after the peak, and the
    note-on is emitted then.
  - offset candidates: the same with the offset curve, threshold 0.3 and 4 frames each side.
  - a note ends at the first frame where frame_output <= 0.1, or at an earlier offset peak if
    that is closer to the end than to the start (as the package), or 600 frames after its onset;
    a new onset of the same pitch ends the previous note one frame before.
Times are global: frame index / 100.
"""

from collections.abc import Mapping
from typing import Any, cast

import numpy as np
import numpy.typing as npt

ONSET_T, OFFSET_T, FRAME_T = 0.3, 0.3, 0.1
ON_N, OFF_N = 2, 4  # neighbours for peak picking
MAX_LEN = 600
BEGIN_NOTE, VELOCITY_SCALE, FPS = 21, 128, 100
KEYS = ("reg_onset_output", "reg_offset_output", "frame_output", "velocity_output")
Event = tuple[str, np.integer[Any], int, float]  # (kind, midi note: a NumPy integer, velocity, time)


def peaks(x: npt.NDArray[np.float32], n: int, neighbour: int,
          threshold: float) -> tuple[npt.NDArray[np.bool_], npt.NDArray[np.float32]]:
    """Binarized peak and shift at row `neighbour` of x (2*neighbour+1, 88), as the package."""
    c = x[neighbour]
    ok = c > threshold
    for i in range(neighbour):
        ok &= (x[neighbour - i] >= x[neighbour - i - 1]) & (x[neighbour + i] >= x[neighbour + i + 1])
    prev, nxt = x[neighbour - 1], x[neighbour + 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        shift = np.where(prev > nxt, (nxt - prev) / (c - nxt), (nxt - prev) / (c - prev)) / 2
    return ok, np.where(ok, np.nan_to_num(shift), 0.0)


class NoteStream:
    def __init__(self, classes: int = 88) -> None:
        # committed rows, from global frame self.buf_start
        self.buf: dict[str, list[npt.NDArray[np.float32]]] = {k: [] for k in KEYS}
        self.buf_start: int | None = None
        self.next_onset: int | None = None  # next global frame to test for an onset
        self.next_state: int | None = None  # next global frame for the note state machine
        # global frame -> (mask, shift) of detected onsets
        self.onsets: dict[int, tuple[npt.NDArray[np.bool_], npt.NDArray[np.float32]]] = {}
        self.bgn = np.full(classes, -1)
        self.bgn_shift = np.zeros(classes)
        self.bgn_vel = np.zeros(classes)
        self.disappear = np.full(classes, -1)
        self.offset_at = np.full(classes, -1)
        self.offset_shift = np.zeros(classes)
        self.announced = np.full(classes, -1)  # onset frame already emitted as note-on

    def push(self, rows: Mapping[str, npt.NDArray[np.float32]], first_frame: int) -> list[Event]:
        """Add committed frames (dict of (n, 88) arrays starting at global frame `first_frame`).
        Returns events [(kind, midi note, velocity, time)] in time order."""
        n = len(rows["frame_output"])
        if self.buf_start is None:
            self.buf_start = first_frame
            self.next_onset = first_frame + ON_N
            self.next_state = first_frame + OFF_N
        assert self.next_onset is not None and self.next_state is not None  # set with buf_start on the first push
        for k in KEYS:
            self.buf[k].extend(rows[k])
        last = first_frame + n - 1  # newest committed global frame
        events: list[Event] = []

        # Onsets: frame f is decidable once f + ON_N is committed; note-on right away
        while self.next_onset + ON_N <= last:
            f = self.next_onset
            ok, shift = peaks(self._rows("reg_onset_output", f - ON_N, f + ON_N + 1), f, ON_N, ONSET_T)
            if ok.any():
                self.onsets[f] = (ok, shift)
                vel = self._row("velocity_output", f)
                for p in np.flatnonzero(ok):
                    self.announced[p] = f
                    events.append(("on", cast(np.integer[Any], p + BEGIN_NOTE), int(vel[p] * VELOCITY_SCALE),
                                   float((f + shift[p]) / FPS)))
            self.next_onset += 1

        # Note state machine: frame i needs its offset peak test (i + OFF_N committed) and its onset test
        while self.next_state + OFF_N <= last and self.next_state < self.next_onset:
            i = self.next_state
            frame = self._row("frame_output", i)
            off_ok, off_shift = peaks(self._rows("reg_offset_output", i - OFF_N, i + OFF_N + 1), i, OFF_N, OFFSET_T)
            on = self.onsets.pop(i, None)
            if on is not None:
                ok, shift = on
                again = ok & (self.bgn >= 0)  # consecutive onsets: close the previous note
                for p in np.flatnonzero(again):
                    events.append(("off", cast(np.integer[Any], p + BEGIN_NOTE), 0, (i - 1) / FPS))
                vel = self._row("velocity_output", i)
                self.bgn = np.where(ok, i, self.bgn)
                self.bgn_shift = np.where(ok, shift, self.bgn_shift)
                self.bgn_vel = np.where(ok, vel, self.bgn_vel)
                self.disappear = np.where(ok, -1, self.disappear)
                self.offset_at = np.where(ok, -1, self.offset_at)
            active = (self.bgn >= 0) & (i > self.bgn)
            newly_gone = active & (frame <= FRAME_T) & (self.disappear < 0)
            self.disappear = np.where(newly_gone, i, self.disappear)
            newly_off = active & off_ok & (self.offset_at < 0)
            self.offset_at = np.where(newly_off, i, self.offset_at)
            self.offset_shift = np.where(newly_off, off_shift, self.offset_shift)
            done = active & (self.disappear >= 0)
            for p in np.flatnonzero(done):
                b, d, o = self.bgn[p], self.disappear[p], self.offset_at[p]
                if o >= 0 and o - b > d - o:
                    fin, sh = o, self.offset_shift[p]
                else:
                    fin, sh = d, 0.0  # the package reads the offset shift at `fin`, which is 0 off a peak
                events.append(("off", cast(np.integer[Any], p + BEGIN_NOTE), 0, float((fin + sh) / FPS)))
            too_long = active & ~done & (i - self.bgn >= MAX_LEN)
            for p in np.flatnonzero(too_long):
                events.append(("off", cast(np.integer[Any], p + BEGIN_NOTE), 0, i / FPS))
            closed = done | too_long
            self.bgn = np.where(closed, -1, self.bgn)
            self.disappear = np.where(closed, -1, self.disappear)
            self.offset_at = np.where(closed, -1, self.offset_at)
            self.next_state += 1

        self._trim()
        return sorted(events, key=lambda e: (e[3], e[0] == "on"))

    def _row(self, key: str, f: int) -> npt.NDArray[np.float32]:
        assert self.buf_start is not None  # only called from push, after the first push set it
        return np.asarray(self.buf[key][f - self.buf_start])

    def _rows(self, key: str, a: int, b: int) -> npt.NDArray[np.float32]:
        assert self.buf_start is not None  # only called from push, after the first push set it
        return np.asarray(self.buf[key][a - self.buf_start:b - self.buf_start])

    def _trim(self) -> None:
        # only called from push, after the first push set all three
        assert self.buf_start is not None and self.next_state is not None and self.next_onset is not None
        keep_from = min(self.next_state, self.next_onset) - OFF_N - 2
        drop = keep_from - self.buf_start
        if drop > 0:
            for k in KEYS:
                del self.buf[k][:drop]
            self.buf_start += drop
