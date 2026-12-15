"""Beat and loop tracking from detected note onsets.

The live engine's onsets are accurate to a few ms, which makes them a cleaner rhythm
signal than the raw audio, and cheap to analyse every update.

BeatTracker: an onset impulse train over the last 8 s (weighted by velocity, more for bass
notes) -> autocorrelation with a tempo prior around 120 bpm -> period (the lag that repeats,
supported by its double and its half: syncopated riffs repeat at 3/4 of a beat, but their half
is off the grid). In a stream of single notes (an arpeggio three to a beat, as in a slow piece
with a running accompaniment) every note repeats, so the onsets alone take one note (or two)
for the beat; there the beat is the cycle where the same pitches come back. Then a comb over the train
-> phase. Beats are emitted one at a time, in
order, as the analysed audio time passes them, so each beat has a stable index.

LoopTracker: one feature per beat (pitch classes struck or sounding in it, plus the bass).
The loop length is the lag, in beats, at which the beat sequence best matches itself
(the harmonic cycle). The loop start is the position where the harmony changes most.
"""

import math
from collections.abc import Callable
from typing import Any, cast

import numpy as np
import numpy.typing as npt

from hearsight.pitch import Pitch, PitchClass, pc

FPS = 100  # onset train resolution
CYCLE = True  # in a stream of single notes, the beat is where the same pitches come back (_pitch_cycle)
CYCLE_MIN = 0.03  # how much more the same pitches must recur at the cycle than at the period found
CYCLE_MIN_BPM = 40
STREAM_SINGLE = 0.7  # share of single notes (not struck with others) that makes a stream
CYCLE_TWO = True  # also when the period found is two notes of the stream
CYCLE_TWO_MIN = 0.08  # then a clearer cycle is needed


class BeatTracker:
    def __init__(self, window_s: float = 8.0, min_bpm: float = 50, max_bpm: float = 200,
                 prior_bpm: float = 120) -> None:
        self.window = window_s
        self.lags = np.arange(int(FPS * 60 / max_bpm), int(FPS * 60 / min_bpm) + 1)
        # Log-normal tempo prior: half an octave either side of 120 bpm stays likely
        self.prior: npt.NDArray[np.float64] = np.exp(-0.5 * (np.log2((FPS * 60 / prior_bpm) / self.lags) / 0.6) ** 2)
        self.onsets: list[tuple[float, float, PitchClass]] = []  # (time, weight, pitch class)
        self.period: float | None = None  # seconds per beat
        self.confidence = 0.0
        self.anchor: float | None = None  # a beat time of the current grid
        self.last_beat: float | None = None  # time of the last emitted beat
        self.count = 0  # emitted beats
        self._pending_period: float | None
        self._pending_period, self._pending_n = None, 0
        # seconds per beat set by the user (typed or tapped): the period is not estimated
        self.fixed: float | None = None

    @property
    def bpm(self) -> float | None:
        return 60 / self.period if self.period else None

    def add_onset(self, t: float, pitch: Pitch, velocity: float) -> None:
        w = (max(velocity, 20) / 127) * (1.6 if pitch < 55 else 1.0)
        self.onsets.append((t, w, pc(pitch)))

    def _train(self, now: float) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64], float]:
        """The onset train over the window, and one per pitch class."""
        n = int(self.window * FPS)
        x, pcs = np.zeros(n), np.zeros((12, n))
        start = now - self.window
        self.onsets = [o for o in self.onsets if o[0] > start - 1]
        for t, w, pc in self.onsets:
            i = int((t - start) * FPS)
            if 0 <= i < n:
                x[i] += w
                pcs[pc, i] += w
        kernel = np.exp(-0.5 * (np.arange(-6, 7) / 2.0) ** 2)  # 20 ms gaussian
        smooth: Callable[[npt.NDArray[np.float64]], npt.NDArray[np.float64]] = \
            lambda v: np.convolve(v, kernel, mode="same")
        return smooth(x), np.array([smooth(v) for v in pcs]), start

    def _note_step(self, now: float) -> float | None:
        """The gap between notes (s) when the window is a stream of single notes (an arpeggio, a
        broken chord figure), not chords struck together on each beat: where a pitch cycle can
        be the beat. Notes within 30 ms count as struck together. None otherwise."""
        times = sorted(t for t, _, _ in self.onsets if now - self.window <= t <= now)
        if len(times) < 8:
            return None
        groups = [1]
        for a, b in zip(times, times[1:]):
            if b - a < 0.03:
                groups[-1] += 1
            else:
                groups.append(1)
        if float(np.mean(np.array(groups) == 1)) < STREAM_SINGLE:
            return None
        return self.window / len(groups)

    @staticmethod
    def _pitch_cycle(pcs: npt.NDArray[np.float64], step: float, n: int, margin: float = CYCLE_MIN) -> float | None:
        """A continuous run of evenly spaced notes (an arpeggio, three to a beat) repeats at every
        note, so the onsets alone take the note (or two) for the beat. The beat is rather where the
        same pitches come back: 3 notes on (a triplet figure), if the same pitch classes recur there
        more than 1 or 2 notes on by `margin` (a figure of 4 notes, root-fifth-octave-fifth,
        comes back after 2 as well: it is not regrouped). `step`: frames per note. The lag of 3
        notes, or None."""
        ac_pc = BeatTracker._autocorr(pcs)
        if ac_pc is None:
            return None

        def peak(k: int) -> tuple[float, int] | tuple[None, None]:
            j = int(round(k * step))
            if j / FPS > 60 / CYCLE_MIN_BPM or 2 * j + 2 >= n:
                return None, None
            near = ac_pc[max(j - 2, 1):j + 3]
            return float(np.max(near)), max(j - 2, 1) + int(np.argmax(near))
        (v1, _), (v2, _), (v3, at3) = peak(1), peak(2), peak(3)
        # A peak further on is out of range only if the nearer ones are: with v3, v1 and at3 are set
        if v3 is not None and v3 > max(cast(float, v1), v2 if v2 is not None else -1.0) + margin:
            return float(cast(int, at3))
        return None

    @staticmethod
    def _autocorr(trains: npt.NDArray[np.float64]) -> npt.NDArray[np.float64] | None:
        """Autocorrelation summed over the trains, normalised at lag 0."""
        n = trains.shape[1]
        f = np.fft.rfft(trains - trains.mean(axis=1, keepdims=True), 2 * n, axis=1)
        ac = np.fft.irfft(f * np.conj(f), axis=1)[:, :n].sum(axis=0)
        return ac / ac[0] if ac[0] > 0 else None

    def _estimate(self, now: float) -> None:
        x, pcs, start = self._train(now)
        if x.sum() < 4:
            return
        ac = self._autocorr(x[None])
        if ac is None:
            return
        lags = self.lags[self.lags * 2 < len(ac)]
        # The beat repeats, so do the bar (2 beats on) and the half beat: a syncopated figure
        # (a dotted-eighth riff, 3/4 of the beat) repeats but its half doesn't fall on the grid
        score = (np.clip(ac[lags], 0, None) + 0.5 * np.clip(ac[2 * lags], 0, None)
                 + 0.5 * np.clip(ac[np.round(lags / 2).astype(int)], 0, None)) * self.prior[: len(lags)]
        i = int(np.argmax(score))
        lag = float(lags[i])
        if 0 < i < len(lags) - 1:  # parabolic refinement
            a, b, c = score[i - 1], score[i], score[i + 1]
            if a - 2 * b + c < 0:
                lag += 0.5 * (a - c) / (a - 2 * b + c)
        step = self._note_step(now) if CYCLE else None
        if step:  # the period found is one note of the stream, or two
            notes = lag / (step * FPS)
            if 0.7 <= notes <= 1.4 or (CYCLE_TWO and 1.7 <= notes <= 2.3):
                margin = CYCLE_MIN if round(notes) == 1 else CYCLE_TWO_MIN
                lag = self._pitch_cycle(pcs, lag / round(notes), len(ac), margin) or lag
        period = lag / FPS
        self.confidence = float(ac[int(round(lag))])

        # Tempo continuity: small drift is followed, a jump (e.g. double/half) must persist
        if self.fixed:  # the user's tempo: only the phase is found below
            self.period, self.confidence = self.fixed, max(self.confidence, 0.1)
        elif self.period is None or abs(period / self.period - 1) < 0.06:
            self.period = period if self.period is None else 0.7 * self.period + 0.3 * period
            self._pending_n = 0
        elif self._pending_period and abs(period / self._pending_period - 1) < 0.06:
            self._pending_n += 1
            if self._pending_n >= 5:
                self.period, self._pending_n = period, 0
        else:
            self._pending_period, self._pending_n = period, 1

        # Phase: comb over the train, recent onsets weigh more, continuity with the last beat
        p = self.period * FPS
        phases = np.arange(0, p, 1.0)
        age_w = np.exp(-(len(x) - np.arange(len(x))) / (4 * FPS))
        xs = x * age_w
        scores = np.zeros(len(phases))
        for k in range(int(len(x) / p) + 1):
            idx = (phases + k * p).astype(int)
            ok = idx < len(x)
            scores[ok] += xs[idx[ok]]
        if self.last_beat is not None:
            predicted = ((self.last_beat - start) * FPS) % p
            d = np.minimum(np.abs(phases - predicted), p - np.abs(phases - predicted))
            scores *= 1 + 0.5 * np.exp(-0.5 * (d / 4.0) ** 2)  # ±40 ms
        best = phases[int(np.argmax(scores))]
        self.anchor = start + best / FPS

    def update(self, now: float) -> list[float]:
        """Analyse up to `now` (stream time) and return the newly passed beat times, in order."""
        self._estimate(now)
        if self.period is None or self.anchor is None or self.confidence < 0.1:
            return []
        beats: list[float] = []
        while True:
            after = self.last_beat + 0.5 * self.period if self.last_beat is not None else now - self.period
            k = math.ceil((after - self.anchor) / self.period)
            t = self.anchor + k * self.period
            if t > now:
                break
            beats.append(t)
            self.last_beat = t
            self.count += 1
        return beats


class BarTracker:
    """Bar length (4 or 3 beats) and its first beat, from where chords change and bass notes
    are struck: both happen most on beat 1. Evidence per beat position decays over `memory`
    beats; a new answer must lead by `margin` for `hold` beats before it replaces the shown one.
    On perfect notes (reference MIDIs, the true beats) either cue finds beat 1 in about 3 songs
    of 4; the misses are mostly half a bar off (harmony moving every 2 beats)."""

    def __init__(self, lengths: tuple[int, ...] = (4, 3), memory: float = 48, margin: float = 0.1, hold: int = 8,
                 min_beats: int = 8) -> None:
        self.lengths, self.margin, self.hold, self.min_beats = lengths, margin, hold, min_beats
        self.decay = math.exp(-1 / memory)
        self.evidence: dict[int, npt.NDArray[np.float64]] = {n: np.zeros(n) for n in lengths}
        self.means = np.array([1e-3, 1e-3])  # running means of the two cues, to weigh them alike
        self.beats = 0
        self.bar: tuple[int, int] | None = None  # (length, phase): beat index % length == phase starts a bar
        self._candidate: tuple[int, int] | None
        self._candidate, self._candidate_n = None, 0

    def add_beat(self, index: int, changed: bool, bass_strike: float) -> None:
        """One beat: whether its chord root changed, and the weight of bass notes struck on it."""
        self.beats += 1
        cues = np.array([float(changed), bass_strike])
        self.means = 0.98 * self.means + 0.02 * cues
        value = cues[0] / self.means[0] + 0.5 * cues[1] / self.means[1]
        for n, e in self.evidence.items():
            e *= self.decay
            e[index % n] += value
        if self.beats < self.min_beats:
            return
        # A position's evidence against its length's mean; 4/4 unless 3/4 is clearly better
        def score(bar: tuple[int, int]) -> float:
            e = self.evidence[bar[0]]
            s: float = e[bar[1]] / (e.mean() + 1e-9) - (0.15 if bar[0] == 3 else 0.0)
            return s
        best = max(((n, int(np.argmax(e))) for n, e in self.evidence.items()), key=score)
        if self.bar is None:
            self.bar = best
        elif best != self.bar and score(best) > score(self.bar) * (1 + self.margin):
            if best == self._candidate:
                self._candidate_n += 1
                if self._candidate_n >= self.hold:
                    self.bar, self._candidate_n = best, 0
            else:
                self._candidate, self._candidate_n = best, 1
        else:
            self._candidate_n = 0


class LoopTracker:
    def __init__(self, max_len: int = 16, history: int = 64) -> None:
        self.max_len, self.history = max_len, history
        # one 13-dim vector per beat: 12 pitch classes + bass change marker
        self.features: list[npt.NDArray[np.float64]] = []
        self.bass: list[PitchClass | None] = []
        self.length: int | None = None  # loop length in beats
        self.start = 0  # beat index (mod length) where the loop begins
        self.total_beats = 0  # beats seen; features keep only the last `history`
        self._candidate: int | None
        self._candidate, self._candidate_n = None, 0

    def add_beat(self, profile: npt.ArrayLike, bass: PitchClass | None) -> None:
        self.total_beats += 1
        v = np.asarray(profile, float)
        n = np.linalg.norm(v)
        self.features.append(v / n if n > 0 else v)
        self.bass.append(bass)
        self.features, self.bass = self.features[-self.history:], self.bass[-self.history:]
        self._update()

    def _similarity(self, lag: int) -> np.floating[Any]:
        f = self.features
        sims = [float(f[i] @ f[i - lag]) + (0.3 if self.bass[i] == self.bass[i - lag] else 0.0)
                for i in range(lag, len(f))]
        return np.mean(sims) / 1.3

    def _update(self) -> None:
        n = len(self.features)
        lags = [L for L in range(2, self.max_len + 1) if n >= 2 * L + 2]
        if not lags:
            return
        sims = {L: self._similarity(L) for L in lags}
        top = max(sims.values())
        if top < 0.6:
            return
        # Smallest lag that is (nearly) as good as the best: avoids picking 2x the loop
        best = min(L for L in lags if sims[L] >= top - 0.03)
        old = self.length
        if best == self.length:
            self._candidate_n = 0
        elif best == self._candidate:
            self._candidate_n += 1
            if self._candidate_n >= 3 or self.length is None:
                self.length, self._candidate_n = best, 0
        else:
            self._candidate, self._candidate_n = best, 1
            if self.length is None:
                self.length = best
        # The start is chosen when the length is (re)decided, then kept, so positions stay stable
        if self.length and self.length != old:
            self._update_start()

    def _update_start(self) -> None:
        """Loop start: the position (mod length) where the harmony changes most; the first of the positions
        that tie within 1e-9. On a held chord every position scores 0 but for the dot products' float noise,
        whose last bits differ between machines (x64 and arm64): the noise must not pick the start."""
        L, f = self.length, self.features
        assert L is not None  # called once a length is set
        first = self.total_beats - len(f)  # global beat index of f[0]
        change = np.zeros(L)
        for i in range(1, len(f)):
            change[(first + i) % L] += (1 - float(f[i] @ f[i - 1])) + (0.5 if self.bass[i] != self.bass[i - 1] else 0)
        self.start = int(np.flatnonzero(change >= float(np.max(change)) - 1e-9)[0])

    def position(self, beat_index: int) -> tuple[int, int] | None:
        """(loop number, beat in loop, 0-based) of a global beat index, or None."""
        if not self.length:
            return None
        rel = beat_index - self.start
        return rel // self.length, rel % self.length

    def bar_length(self) -> int | None:
        """A guess of the bar from the loop: 4 or 3 if they divide it, else the loop itself."""
        if not self.length:
            return None
        for b in (4, 3):
            if self.length % b == 0:
                return b
        return self.length
