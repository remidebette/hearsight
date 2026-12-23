"""Band mode, live: chords (BTC), beats and bars (Beat This!), loop and key, from the PC's audio.

Runs in the band-model environment, from the project root:
  uv run --project models/band models/band/live.py [--web] [--notes] [--corrector] [--tempo BPM] [--device NAME] [--seconds N] [--file FILE] [--windows]

From Windows, all of it, models and page, runs under Linux (WSL, set up by models/band/setup_wsl.sh; --wsl DISTRO
picks the distribution); the PC's audio is still captured on Windows and streamed in (hearsight/wsl.py). Same scores
as on Windows, and the notes' decoder step is compiled there (notes ~0.1 s sooner). --windows runs it on Windows,
as it does by itself when WSL isn't set up.

--notes adds notes by instrument (YourMT3+, models/band/notes.py) to the live page, and lets
them add extensions to the chord: BTC names chords only up to 7ths and 6ths, and the 9ths, 11ths
and 13ths come from the notes heard over the chord (Display.extensions_heard): G7 → G13 is shown
as a refinement of the same line, like A5 → Am in keys mode.

--corrector runs SheetSage2 behind it (models/band/corrector.py): its chords rewrite the page's chord
lane ~1.5 s behind the music (Display.correct); the chord on screen stays BTC's.

Every step (~0.09 s, `--hop-frames`) both models see the last ~10 s of audio, and only what has
been heard (no future audio). BTC frames ending ~0.09 s before the newest audio are committed
(`--look-frames`) and re-labelled for ~1 s as more audio comes (`--revise-frames`); Beat This! logits ending 0.3 s before it are committed and peak-picked into
beats and downbeats.
Each beat's chord is read from BTC's probabilities over the beat (Display.vote): its labels grouped by chord, a
move the song's loops make often a little favoured, the song's history where BTC hesitates; a major chord shown
minor where BTC gives the minor one weight (Display.minor_from_probs); bars from Beat This!'s downbeat
probabilities (Meter). --no-probs: from the labels and the yes/no downbeat flags only, as at first.
One line per chord change: bar · beat (from the model's downbeats, kept steady by Meter), tempo,
chord, its degree in the key (ii7, V7, ♭VII), key. A guess at the next chord is a hint at the end of
the line (`▷ next: Cm?`) until the beat confirms it. After a second of silence the chord is "N.C." at once
(Display.silence: there are no beats in silence). The summary gives tempo, the harmonic loop (the repeating chord
sequence, find_loop) and the key.
"""

import argparse
import functools
import io
import json
import math
import os
import sys
import time
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, cast

# The Intel Fortran runtime under SciPy/MKL aborts on Ctrl+C with "forrtl: error (200)" after our
# own handler has saved everything; it must be told before it loads not to install its handler
os.environ.setdefault("FOR_DISABLE_CONSOLE_CTRL_HANDLER", "1")

import librosa
import numpy as np
import numpy.typing as npt
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
from run import BEAT_FPS, Beats, Chords  # noqa: E402

from hearsight.harmony import (EXTENSION_INTERVALS, EXTENSION_RULES, Chord, KeyTracker, chord_kind,  # noqa: E402
                              chord_tones, extend)
from hearsight import loop_shape, scales, theory  # noqa: E402
from hearsight.audio_window import AudioWindow  # noqa: E402
from hearsight.chordname import LABEL_BUILT_ON, LABEL_QUALITY, LABEL_SHOWN, LABEL_TONES, read_label  # noqa: E402
from hearsight.offchord import OffChordNotes  # noqa: E402
from hearsight.pitch import (CHORDS, FIFTH, MAJOR_THIRD, MINOR_THIRD, Interval, Kind, PitchClass, Quality,  # noqa: E402
                            ScaleName, Tonality, between, is_minor, pc, triad, up)
from hearsight.webui.events import beat_event, chord_event, key_event  # noqa: E402
from hearsight.webui.server import LiveServer  # noqa: E402

SR = 22050
# How much a note of each instrument family counts as evidence of an extension: chord instruments
# fully, lead lines (winds, other) half; the bass and the voice not at all (a sung melody's
# passing notes are not the chord's colour)
FAMILY_WEIGHT = {"keys": 1.0, "guitar": 1.0, "synth": 1.0, "strings": 1.0, "winds": 0.5, "other": 0.5}
# Audio whose loudest sample stays below this (-80 dB, keys mode's threshold) for QUIET_S seconds is a pause: "N.C."
# at once. Chords are decided on beats, and the beat tracker gives none in silence, so the last chord stayed on screen.
SILENCE, QUIET_S = 1e-4, 1.0

Parsed = tuple[PitchClass, str]  # a BTC label read: (root, BTC's quality name)
Beat = tuple[float, bool]  # (time, downbeat)
ShownNow = tuple[str, bool, bool]  # (label, provisional, new line) when the display changes
# A chord decision, for --dump: (beat start, label, new line?, stream time shown, provisional, quality shown)
Decision = tuple[float, str, bool, float, bool, str | None]
NoteMessage = dict[str, Any]  # a note model's message: a note, the end of an open note, or a piano on / off


def parse(label: str) -> Parsed | None:
    """BTC label -> (root pitch class, quality) or None for no chord."""
    c = read_label(label)
    return None if c is None else (c.root, c.quality)


def built_on(quality: str) -> Quality:
    """Our chord for a BTC quality, as the key and the kind of its triad take it: its own name, or the chord
    it is built on for the two we have no name for (a minor-major seventh is a minor chord). A word BTC does
    not have counts as major."""
    return LABEL_QUALITY.get(quality, LABEL_BUILT_ON.get(quality, ""))


TOP_LABELS = 8  # the likeliest labels kept with their probability at every write of a BTC frame (vote, --steps)
TopLabels = tuple[npt.NDArray[np.intp], npt.NDArray[np.float32]]  # (label indices, likeliest first; probabilities)


def top_labels(p: npt.NDArray[np.float32]) -> TopLabels:
    """A BTC frame's TOP_LABELS likeliest labels and their probabilities, rounded to float16 as save_probs writes
    them, so that replay.py gives back what was shown (the vote reads 8 of the 170: ~6 frames a beat)."""
    top = np.argsort(-p, kind="stable")[:TOP_LABELS]
    return top, p[top].astype(np.float16).astype(np.float32)


class StreamingBand(AudioWindow):
    def __init__(self, hop_frames: int = 3, chord_look_frames: int = 3, beat_window_s: float = 10.0,
                 beat_look_s: float = 0.3, revise_frames: int = 0, chord_average: Path | None = None) -> None:
        self.chords, self.beats_model = Chords("large", average=chord_average), Beats()
        self.revise_f = revise_frames  # committed frames re-labelled each step while this recent
        super().__init__(self.chords.steps * self.chords.hop, hop_frames * self.chords.hop)  # ~10 s, ~0.28 s at 22,050 Hz
        self.hop_f, self.look_f = hop_frames, chord_look_frames
        self.beat_win, self.beat_look = round(beat_window_s * BEAT_FPS), round(beat_look_s * BEAT_FPS)
        self.steps = 0  # model steps so far
        self.labels: dict[int, int] = {}  # global BTC frame -> label index
        # global BTC frame -> its TOP_LABELS likeliest labels and their probabilities at its latest write (needs
        # chords.keep_probs: band mode's default, Display.vote)
        self.probs: dict[int, TopLabels] = {}
        self.beat_logits: dict[int, float]
        self.down_logits: dict[int, float]
        self.beat_logits, self.down_logits = {}, {}  # global beat frame -> logit
        self.beats: list[float]
        self.downbeats: list[float]
        self.beats, self.downbeats = [], []  # emitted times
        # --steps: what the steps wrote since last taken, in order: BTC frames [(frame, probabilities)]
        # (needs chords.keep_probs) and Beat This! frames [(frame, beat logit, downbeat logit)]
        self.trace: dict[str, list[Any]] | None = None

    def push(self, block: npt.NDArray[np.float32]) -> list[Beat]:
        """Feed 22,050 Hz mono audio. Returns the new beats [(time, is_downbeat)] after each step.
        A block holding several hops (what piled up while the caller was busy) is caught up in one
        step at its last hop, committing all their frames, so falling behind can't add up."""
        out: list[Beat] = []
        for hops in self.slide(block):
            out += self._step(hops)
        return out

    def _step(self, hops: int = 1) -> list[Beat]:
        self.steps += 1
        # Chords: BTC on the last ~10 s, commit the frames just before the lookahead
        pred = self.chords.predict(self.chords.features(self.audio))
        first = (self.received - self.win) // self.chords.hop
        nf = len(pred)
        # A frame committed with little audio after it can still read as the chord before (BTC
        # looks both ways): recent frames are re-labelled as more audio comes (`revise_frames`)
        for i in range(max(0, nf - self.look_f - max(hops * self.hop_f, self.revise_f)), nf - self.look_f):
            if first + i >= 0:
                self.labels[first + i] = int(pred[i])
                if self.chords.keep_probs and self.chords.last_probs is not None:
                    self.probs[first + i] = top_labels(self.chords.last_probs[i])
                if self.trace is not None and self.chords.last_probs is not None:
                    self.trace["frames"].append((first + i, self.chords.last_probs[i]))

        # Beats: Beat This! on the last beat window, commit logits before the lookahead
        b, d = self.beats_model.live(self.audio[-int(self.beat_win / BEAT_FPS * SR):])
        end = round(self.received / SR * BEAT_FPS)  # global beat frame of the newest audio
        start = end - len(b)
        hop_b = round(hops * self.hop / SR * BEAT_FPS) + 1
        for i in range(max(0, len(b) - self.beat_look - hop_b), len(b) - self.beat_look):
            if start + i >= 0:
                self.beat_logits[start + i] = b[i]
                self.down_logits[start + i] = d[i]
                if self.trace is not None:
                    self.trace["beats"].append((start + i, b[i], d[i]))

        # Peak-pick the committed logits (±70 ms maxima above 0.5, as the package does)
        committed = end - self.beat_look
        new: list[Beat] = []
        for g in range(committed - 3 * hop_b, committed - 3):
            v = self.beat_logits.get(g)
            if v is None or v <= 0:
                continue
            if all(v >= self.beat_logits.get(g + k, -1e9) for k in range(-3, 4)):
                t = g / BEAT_FPS
                if not self.beats or t - self.beats[-1] > 0.1:
                    self.beats.append(t)
                    near_down = max(self.down_logits.get(g + k, -1e9) for k in range(-3, 4))
                    if near_down > 0:
                        self.downbeats.append(t)
                    new.append((t, near_down > 0))
        return new

    def reset(self) -> None:
        """New song: silence the audio windows and forget chords and beats (the clock keeps going)."""
        self.audio[:] = 0
        self.labels, self.probs, self.beat_logits, self.down_logits = {}, {}, {}, {}
        self.beats, self.downbeats = [], []

    def trim(self, keep_s: float = 30.0) -> None:
        """Drop committed frames older than `keep_s` (they're never read again), for long sessions."""
        now = self.received / SR
        oldest_chord, oldest_beat = (now - keep_s) * self.chords.fps, (now - keep_s) * BEAT_FPS
        self.labels = {g: v for g, v in self.labels.items() if g >= oldest_chord}
        self.probs = {g: v for g, v in self.probs.items() if g >= oldest_chord}
        self.beat_logits = {g: v for g, v in self.beat_logits.items() if g >= oldest_beat}
        self.down_logits = {g: v for g, v in self.down_logits.items() if g >= oldest_beat}
        self.beats, self.downbeats = self.beats[-64:], self.downbeats[-64:]

    def label_at(self, t: float) -> str:
        g = int(t * self.chords.fps)
        for k in range(g, g - 3, -1):  # nearest committed frame at or before t
            if k in self.labels:
                return cast(str, self.chords.labels[self.labels[k]])
        return "N"

    def root_at(self, t: float) -> PitchClass | None:
        parsed = parse(self.label_at(t))
        return parsed[0] if parsed else None

    def vote(self, t0: float, t1: float) -> str:
        """The chord most frames say over [t0, t1) (one beat: ~4-6 BTC frames), else label_at."""
        frames = [self.labels[g] for g in range(int(t0 * self.chords.fps), int(t1 * self.chords.fps) + 1)
                  if g in self.labels]
        if not frames:
            return self.label_at((t0 + t1) / 2)
        return cast(str, self.chords.labels[Counter(frames).most_common(1)[0][0]])

    def frame_labels(self, t0: float, t1: float) -> list[str]:
        """The labels of the committed frames over [t0, t1), as vote() counts them."""
        return [cast(str, self.chords.labels[self.labels[g]])
                for g in range(int(t0 * self.chords.fps), int(t1 * self.chords.fps) + 1) if g in self.labels]

    def beat_probs(self, t0: float, t1: float) -> npt.NDArray[np.float64] | None:
        """BTC's probability of each label over [t0, t1): the mean over the committed frames vote() counts of their
        likeliest labels' probabilities (0 for the others), or None without frames or kept probabilities."""
        frames = [g for g in range(int(t0 * self.chords.fps), int(t1 * self.chords.fps) + 1) if g in self.labels]
        if not frames or any(g not in self.probs for g in frames):
            return None
        acc = np.zeros(len(self.chords.labels))
        for g in frames:
            index, p = self.probs[g]
            acc[index] += p
        return acc / len(frames)

    def down_prob(self, t: float) -> float:
        """Beat This!'s probability that the beat at `t` starts a bar: the sigmoid of its largest committed downbeat
        logit within ±3 frames (as the downbeat flag looks), 0 without any."""
        g = round(t * BEAT_FPS)
        near = [self.down_logits[g + k] for k in range(-3, 4) if g + k in self.down_logits]
        return 1 / (1 + math.exp(-max(near))) if near else 0.0


def probs_path(steps: Path) -> Path:
    """Where the probabilities of a --steps file go: <song>.steps.json -> <song>.probs.npz."""
    return steps.with_name(steps.name.removesuffix(".json").removesuffix(".steps") + ".probs.npz")


def save_probs(steps: Path, frames: Sequence[tuple[int, int, Any]], beats: Sequence[tuple[int, int, float, float]],
               fps: float, n_labels: int) -> None:
    """Beside a --steps file, the models' scores as the steps wrote them, in order ("block": the step's index in
    the steps file, whose stream time says what had been heard).
    BTC (frame_block, frame, top_label, top_prob): every write of a frame (re-labelled for ~1 s as audio comes),
    its TOP_LABELS likeliest labels (indices into the steps file's labels) and their probabilities, likeliest
    first; last_frame, last_probs: each frame's probabilities over all the labels at its last write (float16).
    Beat This! (beat_block, beat_frame, beat_logit, down_logit): every write of a frame (beat_fps a second; a
    beat at time t is frame round(t * beat_fps)); a logit's probability is its sigmoid."""
    p = np.stack([x for _, _, x in frames]).astype(np.float32) if frames else np.zeros((0, n_labels), np.float32)
    top = np.argsort(-p, axis=1, kind="stable")[:, :TOP_LABELS]
    last = {g: i for i, (_, g, _) in enumerate(frames)}  # frame -> its last write
    order = sorted(last)
    np.savez_compressed(
        probs_path(steps), fps=fps, beat_fps=BEAT_FPS,
        frame_block=np.array([k for k, _, _ in frames], np.int32), frame=np.array([g for _, g, _ in frames], np.int32),
        top_label=top.astype(np.uint8), top_prob=np.take_along_axis(p, top, 1).astype(np.float16),
        last_frame=np.array(order, np.int32), last_probs=p[[last[g] for g in order]].astype(np.float16),
        beat_block=np.array([k for k, _, _, _ in beats], np.int32), beat_frame=np.array([g for _, g, _, _ in beats], np.int32),
        beat_logit=np.array([b for _, _, b, _ in beats], np.float32),
        down_logit=np.array([d for _, _, _, d in beats], np.float32))


class BeatGrid:
    """Beats at one steady tempo. Model habit (Beat This!): it sometimes switches to double or half tempo for a
    while (on real songs, up to a third of its gaps are half beats, or a fifth double), which
    makes bars of 8 or 2 beats. The song's beat period is the gap with the most time so far, within
    ±10%, leaning towards ordinary tempos (counted in gaps, a passage at double speed weighs twice
    its length, and a wrong speed heard first held for minutes). A beat less than 0.7 of it after
    the last one is dropped (its downbeat flag moves to the next beat kept); a gap of 1.5 or more
    gets the missing beats added, evenly spaced. The first 8 beats pass as they are.

    With a tempo set on the page (`fixed`), the beats are spaced by it instead: a tracker beat
    within 35% of a beat of the next one due pulls it a third of the way (the phase), others are
    dropped, and tick() adds the beats the tracker gives none for. Tracker beats landing between
    two grid beats 16 times in a row mean the grid is on the off-beat: it moves onto them."""

    pull = 0.35  # set tempo: a tracker beat this share of a beat from the one due pulls it (0.2 and 0.12: worse)
    usual_bpm, spread = 120.0, 0.5  # the lean: a bell in octaves of tempo; it only decides between speeds the tracker gave
    lost_after = 16  # set tempo: tracker beats in a row between two grid beats before it moves (3 gave way on a tracker that strayed to the off-beat, 32 stays lost)

    def __init__(self) -> None:
        self.gaps: Counter[int] = Counter()  # gap between the tracker's beats, in 2% bins (log scale) -> count
        self.fixed: float | None = None  # seconds per beat set on the page (typed or tapped)
        self.last: float | None
        self.raw_last: float | None
        self.last, self.raw_last, self.carry, self.seen = None, None, False, 0
        self.lags: list[float] = []  # the tracker's recent delays (stream time - beat time)
        self.between = 0  # tracker beats in a row between two grid beats

    def period(self) -> float | None:
        if self.fixed:
            return self.fixed
        if self.seen < 8:
            return None
        def weight(b: int) -> float:  # time spent within ±10% of this gap (played tempos drift and the tracker jitters)
            spent = sum(self.gaps.get(b + d, 0) * 1.02 ** (b + d) for d in range(-5, 6))
            return cast(float, spent * np.exp(-0.5 * (np.log2(60 / 1.02 ** b / self.usual_bpm) / self.spread) ** 2))
        return 1.02 ** max(self.gaps, key=lambda b: (weight(b), self.gaps[b]))

    def push(self, t: float, down: bool, now: float | None = None) -> list[Beat]:
        """One beat from the tracker -> the beats to show [(time, downbeat)]. `now`: the stream time."""
        if self.raw_last is not None and t > self.raw_last:  # the tracker's own gaps, not the kept beats'
            self.gaps[round(np.log(t - self.raw_last) / np.log(1.02))] += 1
        self.raw_last = t
        self.seen += 1
        if now is not None:
            self.lags = self.lags[-15:] + [now - t]
        if self.fixed and self.last is not None:
            return self._on_grid(t, down)
        p = self.period()
        if self.last is None or p is None:
            self.last = t
            return [(t, down)]
        gap = t - self.last
        if gap < 0.7 * p:
            self.carry = self.carry or down
            return []
        out: list[Beat] = []
        missing = round(gap / p) - 1 if gap >= 1.5 * p else 0
        for k in range(1, missing + 1):
            out.append((self.last + k * gap / (missing + 1), False))
        out.append((t, down or self.carry))
        self.last, self.carry = t, False
        return out

    def _on_grid(self, t: float, down: bool) -> list[Beat]:
        assert self.fixed is not None and self.last is not None  # push() calls this only with both set
        p = self.fixed
        out: list[Beat] = []
        while t > self.last + (1 + self.pull) * p:  # beats the tracker missed (live, tick() has added them)
            self.last += p
            out.append((self.last, False))
        due = self.last + p
        if t < self.last + self.pull * p:  # the beat just added: its flag can't be given any more
            self.between = 0
            return out
        if t < due - self.pull * p:  # between two beats (a half beat): its flag goes to the next
            self.carry = self.carry or down
            self.between += 1
            if self.between >= self.lost_after:
                self.last, self.between = t, 0
                out.append((t, self.carry))
                self.carry = False
            return out
        self.between = 0
        self.last = due + (t - due) / 3
        out.append((self.last, down or self.carry))
        self.carry = False
        return out

    def tick(self, now: float) -> list[Beat]:
        """With a set tempo, the beats due by stream time `now` that the tracker gave none for
        (waiting 35% of a beat past each plus the tracker's usual delay)."""
        if not self.fixed or self.last is None:
            return []
        wait = self.pull * self.fixed + (float(np.median(self.lags)) if self.lags else 0.0)
        out: list[Beat] = []
        while now >= self.last + self.fixed + wait:
            self.last += self.fixed
            out.append((self.last, False))
        return out


class Meter:
    """Bar positions from Beat This!'s downbeats, kept steady. Model habit (Beat This!): its flags come
    and go (on some songs it also flags beat 3, or skips bars), so bars are not started at each
    flag. The meter (3 or 4 beats; 4 gets a head start of 0.6) and its phase are the ones that explain the recent
    flags best (a flag on the phase +1, elsewhere −0.5, older beats weighing less: ×0.9 a beat).
    Another phase takes over after leading by `margin` for 4 beats in a row (another meter: 8), or at once
    when two flags a bar apart agree on it and the current bar start was not flagged (some
    passages get flags on both beats 1 and 3). (Beats come from BeatGrid at one tempo, so a single
    flag off the bar start is the model's mistake, often on beat 3, not a lost beat.)

    With `probs` (band mode's default, Display: decay 0.8, margin 0.5), each beat's downbeat probability p
    (StreamingBand.down_prob) scores instead of its flag: a phase gets the log-likelihood of the recent beats' p if
    its bars were right, log(q / 0.25) on a bar start, log((1 - q) / 0.75) elsewhere (q: p kept within 0.02-0.98),
    so a sure "no bar here" counts too and a hesitant flag less than a sure one. The re-sync stays on the flags.

    A bar start fewer than `min_bar` beats after the last one counted is not counted (Display: 2): Model habit (Beat
    This!): a beat the tracker adds, then a re-sync on its flags, makes a bar of one beat, which would put every later
    bar number one ahead; the bar before keeps it (a 5-beat bar). A 2-beat bar, as songs have, still counts."""

    bar_share = 0.25  # a bar start's share of the beats in 4/4: the chance of a flag on a beat taken at random

    def __init__(self, window: int = 32, margin: float = 1.0, hold: int = 4, decay: float = 0.9,
                 four: float = 0.6, probs: bool = False, min_bar: int = 1, first_is_one: bool = False) -> None:
        # Before the flags say where bars start (a beat or two of a song): with first_is_one the first beat is taken
        # as beat 1 of a 4/4 bar, as songs mostly start, so beats count from the start; the flags then set the phase
        self.first_is_one = first_is_one
        self.flags: list[bool] = []
        self.probs: list[float] | None = [] if probs else None  # each beat's downbeat probability (`probs`)
        self.window, self.margin, self.hold, self.decay, self.four = window, margin, hold, decay, four
        self.min_bar = min_bar
        self.last_start: int | None = None  # the index of the last beat counted as a bar start
        self.phase: int | None
        self.length, self.phase = 4, None
        self.challenger: tuple[int, int | None] | None
        self.challenger, self.challenger_beats = None, 0

    def _score(self, length: int, phase: int) -> float:
        n = len(self.flags)
        if self.probs is not None:
            s = 0.0
            for i in range(max(0, n - self.window), n):
                q = min(max(self.probs[i], 0.02), 0.98)
                s += (math.log(q / self.bar_share) if i % length == phase
                      else math.log((1 - q) / (1 - self.bar_share))) * self.decay ** (n - 1 - i)
        else:
            s = sum((1.0 if i % length == phase else -0.5) * self.decay ** (n - 1 - i)
                    for i in range(max(0, n - self.window), n) if self.flags[i])
        # 3/4 must be clear: tuned on simulated flags (float(): `decay ** n` is typed as anything, a power can be complex)
        return float(s + (self.four if length == 4 else 0.0))

    def add(self, downbeat: bool, p: float = 0.0) -> tuple[bool, int]:
        """One beat (`p`: its downbeat probability, with `probs`). Returns (starts a bar?, beat in bar), or (False, 0)
        before the meter is known (without first_is_one)."""
        self.flags.append(bool(downbeat))
        if self.probs is not None:
            self.probs.append(p)
        i = len(self.flags) - 1
        off = (i - self.phase) % self.length if self.phase is not None else 0
        if downbeat and off and i >= self.length and self.flags[i - self.length] and not self.flags[i - off]:
            self.phase, self.challenger = i % self.length, None  # re-sync on this flag
        elif sum(self.flags) >= 2 or (self.probs is not None and sum(self.probs) >= 1.0):
            scores: dict[tuple[int, int | None], float] = {(n, p): self._score(n, p) for n in (3, 4) for p in range(n)}
            best = max(scores, key=scores.__getitem__)
            current = (self.length, self.phase)
            if self.phase is None:
                self.length, self.phase = best
            elif best != current and scores[best] - scores[current] >= self.margin:
                if best == self.challenger:
                    self.challenger_beats += 1
                else:
                    self.challenger, self.challenger_beats = best, 1
                if self.challenger_beats >= self.hold * (2 if best[0] != self.length else 1):  # a new meter: 2× longer
                    self.length, self.phase = best
                    self.challenger = None
            else:
                self.challenger = None
        if self.phase is None and not self.first_is_one:
            return False, 0
        length, phase = (self.length, self.phase) if self.phase is not None else (4, 0)
        beat = (i - phase) % length + 1
        if beat != 1:
            return False, beat
        if self.last_start is not None and i - self.last_start < self.min_bar:
            return False, beat  # a bar of one beat: not a new bar
        self.last_start = i
        return True, beat


def find_loop(roots: Sequence[PitchClass | None], tonic: PitchClass | None = None) -> tuple[int, int] | None:
    """A repeating chord sequence in the chord roots shown per beat (oldest first), found as keys mode
    finds it (hearsight/loop_shape.py segments, repeating): 2-8 chords heard twice in a row with the
    same roots and lengths within a beat or 25%. Returns (length in beats, index in `roots` where the
    last cycle starts: on the tonic chord if it is in the loop), or None."""
    segs = loop_shape.segments(roots)
    p = loop_shape.repeating(segs)
    if p is None:
        return None
    b = segs[-p:]
    first = next((s for s in b if s[0] == tonic), b[0])
    return sum(s[2] for s in b), first[1]


def loop_agreement(roots: Sequence[PitchClass | None], length: int) -> float | None:
    """Share of the last `length` beats whose chord root is the one a loop earlier, or None if
    fewer than half of them can be compared."""
    pairs = [(a, b) for a, b in zip(roots[-2 * length:-length], roots[-length:]) if a is not None and b is not None]
    return float(np.mean([a == b for a, b in pairs])) if len(pairs) >= length / 2 else None


# The motion of a chord change's root: loop_shape's moves, the third and the tritone together as weak moves
MOTION: dict[str, str] = {"fourth or fifth": "fourth or fifth", "step": "step", "third": "weak", "tritone": "weak",
                          "same root": "held"}
CHANGES = ("fourth or fifth", "step", "weak")  # the motions of a change (not held)
# What the next chord change's motion is after a change of each motion, counted in the chord loops of 1,226 public
# chord-label songs (Isophonics, Billboard, MARL; our test songs left out; scripts/chord_prior_build.py): after a
# 4th or 5th, another one two times in three
LOOP_CHANGES: dict[str, dict[str, int]] = {  # last change's motion -> next change's motion -> count
    "fourth or fifth": {"fourth or fifth": 1405, "step": 456, "weak": 221},
    "step": {"fourth or fifth": 485, "step": 597, "weak": 191},
    "weak": {"fourth or fifth": 192, "step": 220, "weak": 200}}


def root_motion(a: PitchClass, b: PitchClass) -> str:
    """The motion of a root move a -> b: "fourth or fifth", "step", "weak" (a third, the tritone) or "held"."""
    return MOTION[loop_shape.MOVES[between(a, b)]]


def loop_pull(last: str | None, power: float = 0.25) -> dict[str, float]:
    """How much likelier than a root taken at random each motion of the next change is after a change of motion
    `last` (None: any), per root it can reach (2 for a 4th or 5th, 4 steps, 5 weak), to the power `power`: the
    weight Display.vote gives a label on another root than the shown chord's (0.25: at 0.5 it cost changes on the
    beat). Smoothed by half a count. At 0.25, after none, a 4th or 5th, a step, a weak move, for a next 4th or 5th,
    step, weak move: 1.303 0.969 0.763 / 1.388 0.881 0.695 / 1.203 1.066 0.758 / 1.146 0.997 0.921."""
    seen: Counter[str] = Counter()
    for m, row in LOOP_CHANGES.items():
        if last in (None, "held", m):
            seen.update(row)
    total = sum(seen[m] for m in CHANGES)
    reach = Counter(MOTION[move] for move in loop_shape.MOVES.values())  # roots each motion reaches
    roots = sum(reach[m] for m in CHANGES)
    return {m: ((seen[m] + 0.5) / (total + 0.5 * len(CHANGES)) / reach[m] * roots) ** power for m in CHANGES}


LOOP_PULL = {last: loop_pull(last) for last in (None, *CHANGES)}


@functools.cache
def label_notes(label: str) -> frozenset[PitchClass]:
    """The notes of a BTC label (C:min7 -> C E♭ G B♭), none for no chord."""
    parsed = parse(label)
    return frozenset(up(parsed[0], i) for i in LABEL_TONES.get(parsed[1], CHORDS[""])) if parsed else frozenset()


class Display:
    def __init__(self, band: StreamingBand, web: LiveServer | None = None, provisional: bool = True,
                 extensions: bool = False, ext_hold: float = 0.3, ext_ratio: float = 0.3, hold_beats: int = 2,
                 half_bar: bool = True, second_beat: bool = False, minor_habit: bool = False,
                 probs: bool = False) -> None:
        self.band = band
        # The beat's chord, minor or major, and the bars from the models' probabilities, not only their labels and
        # flags (vote, minor_in_key, Meter); live.py's options turn it on by default (display_options, set_display)
        self.probs = probs
        # bars counted from the first beat (Meter.first_is_one); live.py's options turn it on by default
        self.first_is_one = False
        self.kinds: tuple[list[str], list[PitchClass | None], list[Kind | None]] | None = None  # label_kinds()
        self.hold_beats = hold_beats  # beats in a row a new chord must win before it shows (decide)
        self.half_bar = half_bar  # a new chord also shows at once on beat 3 of a 4/4 bar
        self.second_beat = second_beat  # ... and on beat 2 of a 4/4 bar
        # ... and on any beat where BTC is this sure of the new chord (sure_new; 0: off, the default)
        self.sure_change = 0.0
        self.minor_habit = minor_habit  # BTC's major chord shown minor where the key and its frames say so (minor_in_key)
        # The guess rules start off here (the first rules); live.py's options turn recent_guess, replace_guess
        # and predict on by default (display_options, set_display)
        self.recent_guess = False  # ▷ guess from the newest committed frames instead of those since the beat
        self.new_root_guess = False  # a ▷ guess only for another root, not the shown root with another 7th or quality
        self.replace_guess = False  # a newer ▷ guess replaces a pending one (else none while one is pending)
        self.predict: int | str = 0  # beats of decided history matched to predict the next chord (0: off, "loop")
        self.predict_agree = 1  # matches of the history that must agree on the next chords (predict)
        self.predict_wins = False  # a predicted chord and BTC's guess disagree: the prediction stays (else BTC's)
        self.hold_guess = False  # a ▷ guess from frames past the middle of the beat being decided waits for the next
        self.loop_decided = False  # the loop reads each beat's decided chord from its first beat (else the chord on screen)
        # a beat BTC calls no chord while a chord is shown: "show" N.C. or "hold" it (through_none); live.py's options
        # hold it by default
        self.no_chord = "show"
        self.web = web  # LiveServer, or None
        self.provisional = provisional
        self.extensions = extensions  # add 9ths, 11ths, 13ths from the notes (add_note)
        self.ext_hold, self.ext_ratio = ext_hold, ext_ratio
        self.reset()

    def reset(self) -> None:
        """New song: forget key, loop, bars and chord history."""
        self.grid = BeatGrid()  # the tracker's beats at one steady tempo
        self.beat_times: list[float] = []  # beats shown
        # bar positions from the model's downbeats, kept steady (decay and margin tuned on its probabilities)
        # and from the first beat, taken as beat 1 until they say where bars start
        self.meter = Meter(decay=0.8, margin=0.5, probs=True, min_bar=2, first_is_one=self.first_is_one) \
            if self.probs else Meter()
        self.root_moves: list[PitchClass] = []  # the last two roots shown that differ, oldest first (pull_weights)
        self.held_none = False  # the last beat was BTC's no chord, the shown chord held through it (through_none)
        # The chord of each beat (BTC labels), for the loop: the one on screen during the beat, or with loop_decided
        # the one decided for it, written back from the beat the chord began once decided (it shows a beat or two late)
        self.shown_beats: list[str | None] = []
        self.shown_starts: list[float] = []  # each of those beats' start
        self.beat_count = 0  # beats shown so far (the index of the next one)
        self.loop_found: tuple[int, int] | None
        self.loop_found, self.loop_missed = None, 0  # (length, beat 1 index); beats since it last held
        self.key = KeyTracker()
        self.shown: str | None = None
        self.candidate: str | None
        self.candidate, self.candidate_beats = None, 0
        self.bar = 0
        self.beat_in_bar = 0
        self.timeline: list[tuple[float, str]] = []  # (beat time, label)
        self.decisions: list[Decision] = []  # (beat start, label, new line?) for --dump
        self.beat_log: list[list[float | int | bool]] = []  # [beat time, bar, beat in bar] shown, for --dump
        # [beat start, beat end, BTC's label for the beat, beat in bar], for --dump
        self.beat_labels: list[list[float | str | int]] = []
        # [time, tonic, scale name, scale pitch classes] at each change of the key shown, for --dump
        self.key_log: list[list[float | str | list[int]]] = []
        self.guess: str | None = None  # provisional chord on screen (▷), confirmed or reverted next beat
        self.line = ""  # the terminal's current chord line: a guess is a hint at its end, not a line
        self.shown_len = 0  # characters on that terminal line now (the line and any hint), to pad over
        self.early = False  # the guess came mid-beat (on_step), before its beat was over
        # The time a guess is about: a predicted beat's start, or with hold_guess the newest frame BTC's guess was read
        # from; a beat that ends before it doesn't settle it (None: the next beat settles it)
        self.guess_beat: float | None = None
        self.predicted_guess = False  # the guess is a chord predicted from the history (predict)
        self.history: list[list[Any]] = []  # [beat start, label decided for it, its root] for each beat (predict)
        self.due: tuple[float, str] | None = None  # a predicted chord to show at this stream time (on_step)
        self.notes: dict[Any, NoteMessage] = {}  # id -> note from the note model (add_note), for the extensions
        self.candidate_start: float | None
        self.new_since: float | None
        self.candidate_start = self.new_since = None  # beat where the candidate / new chord began
        self.shown_since: float | None = None  # when the shown chord began
        self.heard: set[Interval] = set()  # extension intervals heard over the shown chord
        self.ext_name: Quality | None = None  # the shown chord's quality with its extensions ("13"), or None
        self.offchord = OffChordNotes()  # notes off the shown chord, for the page's widget
        self.lane: list[dict[str, Any]] = []  # the corrector's chords (correct()), for --dump
        # [onset, pitch, family, stream time it arrived] of YourMT3+'s notes, for --dump
        self.note_log: list[list[Any]] = []

    def decide(self, label: str, bar_start: bool, t: float | None = None) -> str:
        """The chord shown after this beat (starting at `t`). A new chord replaces the shown one at
        a bar start (and with `half_bar` on beat 3 of a 4/4 bar, with `second_beat` on beat 2), or once it has won
        `hold_beats` (2) beats in a row (one stray beat doesn't make a line). The
        same chord without the shown 7th or 6th (C while Cmaj7 is shown), or with another one,
        keeps the shown name: Model habit (BTC): it hears the extension on some beats and not others."""
        if self.shown is not None and self.same_triad(label, self.shown) and not self.richer(label, self.shown):
            label = self.shown
        if label == self.shown:
            self.candidate, self.candidate_beats = None, 0
            return self.shown
        if label == self.candidate:
            self.candidate_beats += 1
        else:
            self.candidate, self.candidate_beats, self.candidate_start = label, 1, t
        if self.shown is None or bar_start or self.candidate_beats >= self.hold_beats:
            self.new_since = self.candidate_start  # the new chord began on its first beat
            self.candidate, self.candidate_beats = None, 0
            return label
        return self.shown

    def minor_in_key(self, label: str, t0: float, t1: float) -> str:
        """Model habit (BTC): it names some minor chords major (on the placed charts, 4.6 points of the chord score
        were the right root with a major third for a minor one). With `minor_habit`, BTC's major chord for the beat
        [t0, t1) is shown as the minor chord on its root when the scale chosen (shown with its added notes, as
        measured) has that root's minor third and not its major third, and some of BTC's own frames in the beat name that minor chord (the one they name most is
        shown). Not the V of a minor key (E in A minor: major by the leading tone, which a natural minor scale
        shown leaves out). Without the frames' say, the rule turned more right major chords minor than it fixed
        (secondary dominants in a major key: II for V/V, III for V/vi); with it, the major IV of a minor key (a
        Dorian colour) is still turned minor at times. Only the decided chord: the key and the ▷ guesses keep BTC's
        label. With `probs`, its probabilities decide instead (minor_from_probs), and `minor_habit` is not used."""
        if self.probs:
            return self.minor_from_probs(label, t0, t1)
        parsed = parse(label)
        if not self.minor_habit or parsed is None or self.key.key is None or self.key.choice is None:
            return label
        root, quality = parsed
        scale = set(scales.pcs(*self.key.choice))  # the scale chosen: in a minor key, shown with its added notes
        if triad(LABEL_TONES.get(quality, CHORDS[""])) != "maj" or up(root, MAJOR_THIRD) in scale \
                or up(root, MINOR_THIRD) not in scale:
            return label
        tonic = PitchClass(int(self.key.choice[0]))
        if is_minor({between(tonic, p) for p in scale}) and between(tonic, root) == FIFTH:
            return label
        minors = [x for x in self.band.frame_labels(t0, t1) if (p := parse(x)) is not None and p[0] == root
                  and triad(LABEL_TONES.get(p[1], CHORDS[""])) == "min"]
        return Counter(minors).most_common(1)[0][0] if minors else label

    minor_share = 0.15  # minor_from_probs: the minor labels' share of the major ones' probability that turns it
    # minor_from_probs: the scales on the tonic whose major chords stay major in a minor key (♭III, V, ♭VI, ♭VII)
    minor_key_scales: tuple[ScaleName, ...] = (scales.MINOR, "harmonic minor")

    def minor_from_probs(self, label: str, t0: float, t1: float) -> str:
        """Model habit (BTC), as minor_in_key: BTC's major chord decided for the beat [t0, t1) is shown as the
        minor chord on its root when BTC's probability of the minor labels on that root (m, m6, m7, m(maj7)), over
        the beat, is at least `minor_share` of the major ones' (maj, 6, maj7, 7): its likeliest minor label.
        Not, when the scale shown is minor, a chord that is major in the key's own scales (`minor_key_scales`:
        natural and harmonic minor on the tonic): the ♭III, ♭VI and ♭VII of natural minor and the V of harmonic
        minor (C, F, G and E in A minor). On the real songs with written chords whose steps are saved (18 of 22),
        the rule fixed 143 beats and broke 40; 12 of those 40 were a minor key's ♭VII or ♭VI (B♭ in C minor shown
        B♭m), which this keeps major, for no beat fixed lost (chord 80.3 -> 80.4% pooled). Most of the rest come
        from the key shown, not this rule: a minor song shown in its parallel major (A major for A minor), where
        its V is turned minor; but there its tonic and IV turned minor are most of the beats fixed, so neither a
        scale test (the minor third in the scale shown: 80.3 -> 79.8), nor a higher `minor_share` (0.2 to 0.4:
        down to 79.7), nor keeping the IV of a major key (80.0) or asking every frame of the beat (80.1) helps.
        Where minor_habit's frames name no minor chord, it is still among BTC's likeliest labels; the key's
        prior on the numerals is left out too: it lost more right chords than it saved."""
        parsed = parse(label)
        if parsed is None or self.key.key is None or self.key.choice is None:
            return label
        root, quality = parsed
        if triad(LABEL_TONES.get(quality, CHORDS[""])) != "maj":
            return label
        tonic = PitchClass(int(self.key.choice[0]))
        major = {between(tonic, up(root, i)) for i in CHORDS[""]}  # the major chord's notes above the tonic
        if is_minor({between(tonic, p) for p in self.key.scale}) and \
                any(major <= set(scales.SCALES[name][0]) for name in self.minor_key_scales):
            return label
        acc = self.band.beat_probs(t0, t1)
        if acc is None:
            return label
        labels, roots, kinds = self.label_kinds()
        minors = [k for k in range(len(labels)) if roots[k] == root and kinds[k] == "min"]
        majors = [k for k in range(len(labels)) if roots[k] == root and kinds[k] == "maj"]
        p_minor, p_major = acc[minors].sum(), acc[majors].sum()
        if p_minor <= 0 or p_minor / max(p_major, 1e-9) < self.minor_share:
            return label
        return labels[max(minors, key=lambda k: acc[k])]

    # ---------- the beat's chord from BTC's probabilities (probs) ----------
    unsure = 0.5  # vote: a beat whose runner-up label has this share of the winner's probability is unsure

    def label_kinds(self) -> tuple[list[str], list[PitchClass | None], list[Kind | None]]:
        """BTC's labels, the root of each and the kind of its triad (None for no chord, and without a third: sus)."""
        if self.kinds is None:
            labels = [cast(str, self.band.chords.labels[i]) for i in range(len(self.band.chords.labels))]
            parsed = [parse(x) for x in labels]
            self.kinds = (labels, [p[0] if p else None for p in parsed],
                          [triad(LABEL_TONES.get(p[1], CHORDS[""])) if p else None for p in parsed])
        return self.kinds

    def pull_weights(self, roots: Sequence[PitchClass | None]) -> npt.NDArray[np.float64]:
        """Per label: 1 on the shown chord's root (and for no chord), else the loop's pull of the move from it given
        the last change's motion (LOOP_PULL): a 4th or 5th weighs up to 1.39, a third or the tritone down to 0.70.
        Not on a chord whose notes the shown chord holds (E♭ under Cm7: i -> ♭III): BTC's frames at that change
        hesitate between the two, which share every note of the new one, and the pull against a third would keep
        the old chord over the new one's first beats."""
        w = np.ones(len(roots))
        shown = parse(self.shown) if self.shown else None
        if shown is None:
            return w
        pull = LOOP_PULL[root_motion(*self.root_moves) if len(self.root_moves) == 2 else None]
        held = label_notes(cast(str, self.shown))
        labels = self.label_kinds()[0]
        for j, r in enumerate(roots):
            if r is not None and r != shown[0] and not label_notes(labels[j]) <= held:
                w[j] = pull[root_motion(shown[0], r)]
        return w

    def through_none(self, label: str) -> str:
        """The chord to decide for a beat whose vote is `label`. Model habit (BTC): it says no chord (N, X) on beats
        where instruments clearly play. With `no_chord` "hold" the shown chord stays until a new one wins, and only the
        silence rule (silence()) shows N.C.; "show" shows BTC's no chord. The key keeps BTC's label, and the history
        the predictions read takes the held beat as no chord (held_none): with the held chord in it, the unsure beats
        after the gap took the held chord again, and the next chord came a bar late."""
        shown = self.shown
        self.held_none = self.no_chord == "hold" and parse(label) is None and shown is not None and parse(shown) is not None
        return shown if self.held_none and shown is not None else label

    def vote(self, t0: float, t1: float) -> str:
        """BTC's chord for the beat [t0, t1). With `probs`, from the mean of its frames' probabilities (their 8
        likeliest labels each):
        - a label on another root than the shown chord's weighs by the loop's pull of that move (pull_weights);
        - Model habit (BTC): it spreads a chord's probability over its 7ths and 6ths, so that a label of another
          chord can come first while the chord as a whole is likelier: the labels are grouped by root and triad
          (C, C7, Cmaj7, C6), the group with the most wins, and its likeliest label is the beat's;
        - an unsure beat (the runner-up label has `unsure` of the winner's probability or more) takes the chord
          the song's history gives it, with `predict` (predicted(): the chord of the beat being decided), as its
          likeliest label with that root and triad: the loop's own chord where BTC hesitates with a neighbour.
        Without `probs` or probabilities: the label most frames say (StreamingBand.vote)."""
        acc = self.band.beat_probs(t0, t1) if self.probs else None
        if acc is None:
            return self.band.vote(t0, t1)
        labels, roots, kinds = self.label_kinds()
        score = acc * self.pull_weights(roots)
        def group(j: int) -> tuple[object, object]:  # no chord (N, X): each label alone
            return (roots[j], kinds[j]) if roots[j] is not None else (None, j)
        heard = [int(j) for j in np.nonzero(score)[0]]
        sums: dict[tuple[object, object], float] = {}
        for j in heard:
            sums[group(j)] = sums.get(group(j), 0.0) + score[j]
        best = max(sums, key=sums.__getitem__)
        pick = max((j for j in heard if group(j) == best), key=lambda j: score[j])
        if self.predict:
            order = np.argsort(-acc)
            got = self.predicted() if acc[order[1]] >= self.unsure * acc[order[0]] else None
            if got is not None and got[1] in labels:
                w = labels.index(got[1])
                same = [k for k in range(len(labels)) if roots[k] is not None and roots[k] == roots[w]
                        and kinds[k] == kinds[w]]
                if w != pick and same:
                    pick = max(same, key=lambda k: acc[k])
        return labels[pick]

    def sure_new(self, label: str, t0: float, t1: float) -> float:
        """BTC's probability over the beat [t0, t1) of the chord `label` with its 7ths and 6ths (the labels with its
        root and triad, as vote() groups them); 0 for no chord or without probabilities.
        With `sure_change` (--sure-change, off by default) a new chord this sure shows at once on any beat, not only
        after winning 2 beats or at a bar start: short and passing chords on beats 2 and 4, which decide() otherwise
        never shows (a one-beat chord there was wrong 61% of the time). Where decide() held a new root back, BTC's
        new chord at 0.8 or more was the score's 70% of the time against 17% for the chord kept (recordings); how
        much the chords change from the beat before did not sort them (40% each). Replays, Nov 2026, at 0.8:
        root +0.9 / +0.3 (recordings / rendered), chord +0.8 / +0.4, change on beat +0.8 / +0.5, lines per bar
        1.13 -> 1.15 / 1.08 -> 1.11; no evidence yet (rendered lines worse): re-measure on the next baseline."""
        acc = self.band.beat_probs(t0, t1) if self.probs else None
        parsed = parse(label)
        if acc is None or parsed is None:
            return 0.0
        labels, roots, kinds = self.label_kinds()
        kind = kinds[labels.index(label)] if label in labels else None
        return float(sum(acc[j] for j in np.nonzero(acc)[0] if roots[j] == parsed[0] and kinds[j] == kind))

    # ---------- extensions from the notes ----------
    def add_note(self, n: NoteMessage, now: float | None = None) -> None:
        """A note from the note model: {"id", "onset", "offset" (None while open), "pitch",
        "family"}, or the end of an open one {"id", "close"}. `now`: the stream time it arrived."""
        if "close" in n:
            if n["id"] in self.notes:
                self.notes[n["id"]]["offset"] = n["close"]
        elif "family" in n:
            self.notes[n["id"]] = n
            if now is not None:
                self.note_log.append([n["onset"], n["pitch"], n["family"], now])

    def extensions_heard(self, root: PitchClass, quality: Quality, t0: float, now: float) -> set[Interval]:
        """The extension intervals (9th, 11th, ♯11th, 13th) heard over a chord since `t0`. A note
        counts if it is held at least `ext_hold` s within the chord, or its pitch class is struck
        twice; notes weigh by family (FAMILY_WEIGHT: no voice, no bass) and by how long they sound
        (up to 1 s each). An extension needs `ext_ratio` of the weight of the chord's best-heard
        tone. A note counts only while BTC's frames still say this chord's root (without that,
        the next chord's notes, heard before the display changes, turned a Dm7 followed by G7 into
        Dm11 on a real recording), and not if it is still open from before the chord (the note
        model closes some notes late, so it may have ended)."""
        tones = {up(root, i) for i in chord_tones(quality)}
        weight = np.zeros(12)
        held = np.zeros(12, bool)
        strikes: Counter[int] = Counter()
        notes = [n for n in self.notes.values() if FAMILY_WEIGHT.get(n["family"], 0.0)
                 and not (n["onset"] < t0 - 0.1 and n["offset"] is None)]
        step = 1 / self.band.chords.fps
        for n in notes:
            w = FAMILY_WEIGHT[n["family"]]
            on, off = n["onset"], n["offset"]
            # Only while the chord model still hears this chord: the display changes chords
            # ~0.6 s after the music, and the next chord's notes are not this one's colour
            start, end = max(on, t0), min(now, off if off is not None else now)
            overlap = step * sum(self.band.root_at(t) == root for t in np.arange(start, end, step))
            if overlap <= 0:
                continue
            p = pc(n["pitch"])
            weight[p] += w * min(overlap, 1.0)
            held[p] |= overlap >= self.ext_hold
            strikes[p] += on >= t0 - 0.1
        best = max(weight[p] for p in tones)
        if best <= 0:
            return set()
        return {i for i in EXTENSION_INTERVALS if up(root, i) not in tones
                and (held[up(root, i)] or strikes[up(root, i)] >= 2)
                and weight[up(root, i)] >= self.ext_ratio * best}

    def silence(self, since: float, now: float) -> None:
        """The audio has been silent since `since` (a song paused, a gap between songs): "N.C." from then, without
        waiting for a beat. The next chord comes back like any change (at a bar start, beat 3 or after 2 beats)."""
        if self.shown is None or parse(self.shown) is None:
            return
        self.shown, self.candidate, self.candidate_beats, self.guess, self.early = "N", None, 0, None, False
        self.guess_beat, self.due, self.predicted_guess = None, None, False
        self.start_chord(since)
        self.decisions.append((since, "N", True, now, False, None))
        self.print_line(f"{since:7.2f}s  {'':<9} {'':>8} ▶ {'N.C.':<10}", True)
        if self.web:
            self.publish_chord(chord_event("N.C.", None, [], now, since), "N")

    def start_chord(self, since: float) -> None:
        """A new chord is shown (from `since`): its extensions start over. (Starting from the ones
        heard the last time round the loop was tried: wrong as soon as a section plays the same
        chords plain, PLAN.md.)"""
        self.shown_since = since
        self.heard = set()
        self.ext_name = None

    def extended(self, label: str) -> Quality | None:
        """Our quality name for a BTC label with the extensions heard ("13"), or None if none apply."""
        parsed = parse(label)
        if not self.extensions or parsed is None or LABEL_QUALITY.get(parsed[1]) not in EXTENSION_RULES:
            return None
        base = LABEL_QUALITY[parsed[1]]
        name = extend(base, self.heard)
        return name if name != base else None

    def update_extensions(self, now: float, last_beat: float | None) -> None:
        """Each model step: more notes have arrived; a new extension over the shown chord
        rewrites its line (G7 → G13). Extensions are only added within a chord, never removed."""
        if not self.extensions or self.shown is None or self.shown_since is None or self.guess is not None:
            return
        self.notes = {k: n for k, n in self.notes.items() if (n["offset"] or n["onset"]) > now - 30}
        parsed = parse(self.shown)
        if parsed is None or LABEL_QUALITY.get(parsed[1]) not in EXTENSION_RULES:
            return
        self.heard |= self.extensions_heard(parsed[0], LABEL_QUALITY[parsed[1]], self.shown_since, now)
        name = self.extended(self.shown)
        if name == self.ext_name:
            return
        self.ext_name = name
        assert last_beat is not None  # a chord is shown only after a beat (on_beat with prev_t), and main passes it
        self.decisions.append((last_beat, self.shown, False, now, False, self.quality_shown(self.shown)))
        where = f"{self.bar:>3} · {self.beat_in_bar}" if self.bar else ""
        self.print_line(f"{last_beat:7.2f}s  {where:<9} {'':>8} ▶ {self.pretty(self.shown):<10} {self.degree(self.shown):<8} "
                        f"{self.key.tonality() or '…':<12}", False)
        if self.web:
            where = f"bar {self.bar} · beat {self.beat_in_bar}" if self.bar else ""
            self.publish_chord(chord_event(self.pretty(self.shown), parsed[0], self.pcs(self.shown), now, last_beat,
                                           provisional=False, refines=True, where=where), self.shown)

    def quality_shown(self, label: str) -> str | None:
        """The quality as shown: with the extensions heard for the shown chord ("m9"), else BTC's."""
        parsed = parse(label)
        if parsed is None:
            return None
        if label == self.shown and self.ext_name:
            return self.ext_name
        return LABEL_SHOWN.get(parsed[1], parsed[1])

    def pcs(self, label: str) -> list[PitchClass]:
        parsed = parse(label)
        if parsed is None:
            return []
        intervals = chord_tones(self.ext_name) if label == self.shown and self.ext_name else \
            LABEL_TONES.get(parsed[1], CHORDS[""])
        return [up(parsed[0], i) for i in intervals]

    @staticmethod
    def same_triad(a: str, b: str) -> bool:
        """Same root and triad kind (C, Cmaj7, C6...): a change between them rewrites the line."""
        pa, pb = parse(a), parse(b)
        if not pa or not pb or pa[0] != pb[0]:
            return False
        kind: Callable[[str], Kind | None] = lambda q: chord_kind(built_on(q))
        return kind(pa[1]) == kind(pb[1])

    @staticmethod
    def richer(a: str, b: str) -> bool:
        """`a` has more chord tones than `b` (Cmaj7 than C)."""
        pa, pb = parse(a), parse(b)
        tones: Callable[[Parsed | None], int] = lambda p: len(LABEL_TONES.get(p[1], CHORDS[""])) if p else 0
        return tones(pa) > tones(pb)

    def names(self) -> list[str]:
        return self.key.names

    def degree(self, label: str) -> str:
        """The chord's degree in the key (ii7, V7, ♭VII), with the extensions heard, or ""."""
        parsed = parse(label)
        if parsed is None or not self.key.key:
            return ""
        assert self.key.choice is not None  # set with the key (KeyTracker._commit)
        return theory.numeral(parsed[0], self.quality_read(label, parsed[1]), PitchClass(int(self.key.choice[0])), self.key.scale)

    def quality_read(self, label: str, quality: str) -> str:
        """The quality ours, or as shown for one we have no name for (m(maj7): a minor chord to the numeral, i(maj7))."""
        return self.ext_name if label == self.shown and self.ext_name else LABEL_QUALITY.get(quality, LABEL_SHOWN.get(quality, quality))

    def pretty(self, label: str) -> str:
        parsed = parse(label)
        if parsed is None:
            return "N.C."
        names = self.key.names_for(parsed[0], self.quality_read(label, parsed[1]))   # as its degree says: C♯dim (♯i°) in C
        return names[parsed[0]] + cast(str, self.quality_shown(label))  # a str: the label parses

    def on_beat(self, t: float, downbeat: bool, prev_t: float | None, now: float | None = None) -> None:
        # The chord decided now is the one of the beat that just ended ([prev_t, t)), so it is
        # shown with that beat's bar position, before moving the position to the new beat.
        # `now` is the stream time (audio received), later than t by the beat tracker's delay
        where = f"{self.bar:>3} · {self.beat_in_bar}" if self.bar else ""
        bar, beat_in_bar = self.bar, self.beat_in_bar  # position of the beat that just ended
        starts, self.beat_in_bar = self.meter.add(downbeat, self.band.down_prob(t) if self.probs else 0.0)
        if starts or (self.beat_in_bar and not self.bar):
            self.bar += 1
        if self.bar:
            loop_beats = self.loop_found[0] if self.loop_found else 0
            self.beat_log.append([t, self.bar, self.beat_in_bar, bool(downbeat), loop_beats])
        label = self.band.label_at(t) if prev_t is None else self.vote(prev_t, t)
        parsed = parse(label)
        profile = np.zeros(12)
        if parsed:
            root, quality = parsed
            for i in LABEL_TONES.get(quality, CHORDS[""]):
                profile[up(root, i)] = 1.0
            self.key.add_beat(profile, Chord(root, built_on(quality), root), t)
        if self.key.key is not None:
            assert self.key.choice is not None  # set with the key (KeyTracker._commit)
            shown: list[float | str | list[int]] = [int(self.key.choice[0]), self.key.choice[1],
                                                    sorted(int(p) for p in self.key.scale)]
            if not self.key_log or self.key_log[-1][1:] != shown:
                self.key_log.append([t] + shown)
        self.timeline.append((t, label))
        self.timeline = self.timeline[-256:]
        # Tempo once the last 8 beats are steady (spread under 10% of the median gap); above
        # 200 bpm it is almost always eighth notes taken as beats, so it is shown halved
        self.beat_times = self.beat_times[-63:] + [t]
        gaps = np.diff(self.beat_times[-9:])
        steady = len(gaps) >= 8 and np.std(gaps) < 0.1 * np.median(gaps)
        bpm: float | None = 60 / np.median(gaps) if steady else None
        if bpm and bpm > 200:
            bpm /= 2
        if self.grid.fixed:
            bpm = 60 / self.grid.fixed
        shown_now: ShownNow | None = None  # (label, provisional, new line) when the display changes this beat
        reverted = False  # a guess not confirmed: its hint goes, the line stays as it was
        if prev_t is not None:
            old = self.shown
            self.beat_labels.append([prev_t, t, label, beat_in_bar])
            # A chord change shows at once at a bar start, and with half_bar at the middle of a 4/4 bar
            half = self.half_bar and beat_in_bar == 3 and self.meter.length == 4
            # and with second_beat on beat 2: BTC's vote on beat 1 often still says the chord before
            second = self.second_beat and beat_in_bar == 2 and self.meter.length == 4
            # and with sure_change on any beat where BTC is sure of the new chord: short and passing chords
            sure = self.sure_change > 0 and self.sure_new(label, prev_t, t) >= self.sure_change
            decided = self.decide(self.minor_in_key(self.through_none(label), prev_t, t),
                                  bar_start=beat_in_bar == 1 or half or second or sure, t=prev_t)
            # A guess about a later beat than this one (a predicted chord, or with hold_guess BTC frames already in
            # the next beat): this beat's vote doesn't settle it
            later = self.guess_beat is not None and self.guess_beat > (prev_t + t) / 2
            if decided != old:
                self.shown = decided
                if old is not None and self.same_triad(old, decided):
                    self.ext_name = self.extended(decided)  # a 7th added: the same chord, its extensions kept
                else:
                    self.start_chord(self.new_since if self.new_since is not None else prev_t)
                # A 7th/6th added to the same chord rewrites the line; a new chord opens one (a guess
                # of it was only a hint at the end of the previous line)
                rewrite = old is not None and self.same_triad(old, decided)
                shown_now = (decided, False, not rewrite)
                self.guess, self.early, self.guess_beat, self.predicted_guess = None, False, None, False
            elif later:
                pass
            elif self.early and self.candidate == self.guess:
                self.early = False  # the beat of a mid-beat guess agrees: still a guess until the next one
            elif self.guess is not None and self.replace_guess and self.candidate != self.guess and self.guessable(self.candidate):
                shown_now = (cast(str, self.candidate), True, False)  # another new chord: the newer guess
                self.guess, self.early, self.guess_beat, self.predicted_guess = self.candidate, False, None, False
            elif self.guess is not None:  # the guess was not confirmed: back to the shown chord
                shown_now = (decided, False, False)
                self.guess, self.early, self.guess_beat, self.predicted_guess = None, False, None, False
                reverted = True
            elif self.provisional and self.guessable(self.candidate):
                shown_now = (cast(str, self.candidate), True, False)  # a new chord's first beat: a guess, a hint on the line
                self.guess = self.candidate
            if self.predict:
                shown_root = (parse(self.shown) or (None,))[0] if self.shown else None
                # a chord held through no chord (through_none) goes in as heard: no chord
                heard = [prev_t, "N", None] if self.held_none else [prev_t, self.shown, shown_root]
                self.history = self.history[-2047:] + [heard]
                if decided != old and self.new_since is not None:  # the new chord from its first beat
                    for h in reversed(self.history):
                        if h[0] < self.new_since - 1e-6:
                            break
                        h[1:] = [decided, shown_root]
            self.shown_beats = self.shown_beats[-127:] + [self.shown]
            self.shown_starts = self.shown_starts[-127:] + [prev_t]
            if self.loop_decided and decided != old and self.new_since is not None:  # the new chord from its first beat
                for j in range(len(self.shown_starts) - 1, -1, -1):
                    if self.shown_starts[j] < self.new_since - 1e-6:
                        break
                    self.shown_beats[j] = decided
            self.beat_count += 1
            self._update_loop()
            if shown_now:
                name, provisional, new = shown_now
                self.decisions.append((prev_t, name, new, t if now is None else now, provisional,
                                       self.quality_shown(name)))
                tempo = f"{bpm:.0f} bpm" if bpm else ""
                key = self.key.tonality() or "…"
                if provisional:
                    self.print_hint(name)
                elif reverted:
                    self.print_line(self.line, False)
                else:
                    self.print_line(f"{prev_t:7.2f}s  {where:<9} {tempo:>8} ▶ {self.pretty(name):<10} {self.degree(name):<8} {key:<12}", new)
        if self.web and prev_t is not None:
            self._publish(t if now is None else now, prev_t, shown_now, bar, beat_in_bar, bpm)
        if self.predict and self.provisional and prev_t is not None:
            self.predict_next(t, t if now is None else now)
        shown_parsed = parse(self.shown) if self.shown else None
        if self.probs and shown_parsed and (not self.root_moves or self.root_moves[-1] != shown_parsed[0]):
            self.root_moves = self.root_moves[-1:] + [shown_parsed[0]]

    def print_line(self, line: str, new: bool) -> None:
        """A chord line: a new one, or the current one rewritten (padded over a hint it had)."""
        new = new or not self.line
        if new and self.shown_len > len(self.line):  # the previous line loses its hint
            print("\r" + self.line.ljust(self.shown_len), end="")
        print(("\n" if new else "\r") + line.ljust(0 if new else self.shown_len), end="", flush=True)
        self.line, self.shown_len = line, len(line)

    def print_hint(self, label: str) -> None:
        """A guess at the next chord, at the end of the current line: it opens a line only once the
        beat confirms it (guesses flipped on and off, 2 lines a bar where the chord changed ~1)."""
        if self.line:
            text = self.line + f"   ▷ next: {self.pretty(label)}?"
            print("\r" + text.ljust(self.shown_len), end="", flush=True)
            self.shown_len = len(text)

    def on_step(self, last_beat: float | None, now: float, frames: int = 2, share: float = 0.75) -> None:
        """Between beats (each model step): a ▷ guess before the beat in progress is over, once
        `frames` of BTC's committed frames since its start (~0.19 s for 2) mostly (`share`) say a
        new chord. The beat's own vote then keeps it as a guess, confirms it or reverts it, as
        for a guess made at the end of the beat. A new root then shows about twice as soon after
        the change (scripts/chart_eval.py, scripts/outline_test.py, PLAN.md)."""
        if not self.provisional or last_beat is None or self.shown is None:
            return
        if self.due is not None and now >= self.due[0]:  # a predicted change's beat has come
            (beat, predicted), self.due = self.due, None
            self.offer_prediction(predicted, beat, now)
        if self.guess is not None and (self.predict_wins if self.predicted_guess else not self.replace_guess):
            return
        fps = self.band.chords.fps
        if self.recent_guess:  # the newest `frames` committed frames, whatever the beat
            newest = max(self.band.labels, default=None)
            if newest is None:
                return
            got = [self.band.labels[g] for g in range(newest - frames + 1, newest + 1) if g in self.band.labels]
        else:
            got = [self.band.labels[g] for g in range(int(last_beat * fps) + 1, int(now * fps) + 1) if g in self.band.labels]
        if len(got) < frames:
            return
        index, count = Counter(got).most_common(1)[0]
        label: str = self.band.chords.labels[index]
        if count < share * len(got) or parse(label) is None:
            return
        if self.same_triad(label, self.shown) and not self.richer(label, self.shown):
            return  # the shown chord, as decide() would keep it
        if label == self.shown or label == self.guess or not self.guessable(label):
            return
        # BTC's newest frames can already be in the next beat: the tracker gives a beat ~0.3 s after it starts
        newest_frame = max(self.band.labels) / fps if self.recent_guess else now
        self.show_guess(label, last_beat, now, about=newest_frame if self.hold_guess else None)

    def guessable(self, label: str | None) -> bool:
        """A new chord a ▷ guess may show: with `new_root_guess`, only one on another root than the shown chord's
        (on the placed charts half the wrong guesses were the shown root with another 7th or quality)."""
        if label is None or (self.no_chord == "hold" and parse(label) is None):  # no N.C. guess: the beat won't show it
            return False
        if not self.new_root_guess or self.shown is None:
            return True
        a, b = parse(label), parse(self.shown)
        return a is None or b is None or a[0] != b[0]

    def show_guess(self, label: str, beat: float, now: float, predicted: bool = False, about: float | None = None) -> None:
        """A ▷ guess on screen from stream time `now`, for the beat starting at `beat`: BTC's newest frames (from time
        `about` with hold_guess), or a chord predicted from the history (`predicted`). A beat that ends before the
        time it is about doesn't settle it."""
        self.guess, self.early, self.predicted_guess = label, True, predicted
        self.guess_beat = beat if predicted else about
        self.decisions.append((beat, label, False, now, True, self.quality_shown(label)))
        self.print_hint(label)
        if self.web:
            parsed = parse(label)
            assert parsed is not None  # guesses are chords (on_step, offer_prediction)
            pcs = [up(parsed[0], i) for i in LABEL_TONES.get(parsed[1], CHORDS[""])]
            where = f"bar {self.bar} · beat {self.beat_in_bar}" if self.bar else ""
            self.publish_chord(chord_event(self.pretty(label), parsed[0], pcs, now, beat, provisional=True,
                                           refines=False, where=where, predicted=predicted), label)

    # ---------- the next chord predicted from the history ----------
    def predicted(self) -> tuple[str, str, str] | None:
        """The chords that followed the last time the song went as now: the latest earlier stretch of the decided
        history whose roots are those of the last `predict` beats (or of the loop's length, "loop"), with two beats
        after it. Returns the labels there for the beat just decided, the beat in progress and the next, or None.
        Only decided chords: no audio after now."""
        n = (self.loop_found[0] if self.loop_found else 0) if self.predict == "loop" else int(self.predict)
        roots = [h[2] for h in self.history]
        if not n or len(roots) < n + 2:
            return None
        context = roots[-n:]
        if None in context:
            return None
        found: list[int] = []  # where the matches end, latest first
        for m in range(len(roots) - 2, n - 1, -1):
            if roots[m - n:m] == context:
                found.append(m)
                if len(found) == self.predict_agree:
                    break
        # with predict_agree, the latest matches must agree on what came next
        if len(found) < self.predict_agree or len({(roots[m], roots[m + 1]) for m in found}) > 1:
            return None
        m = found[0]
        labels: tuple[str, str, str] = (self.history[m - 1][1], self.history[m][1], self.history[m + 1][1])
        return labels

    def offer_prediction(self, label: str, beat: float, now: float) -> None:
        """A predicted chord for the beat starting at `beat`, shown as a guess if it is another root than the shown
        chord's; a pending guess from BTC's frames stays unless `predict_wins`."""
        a, b = parse(label), parse(self.shown) if self.shown else None
        if a is None or label == self.guess or (b is not None and a[0] == b[0]):
            return
        if self.guess is not None and not self.predicted_guess and not self.predict_wins:
            return
        self.show_guess(label, beat, now, predicted=True)

    def predict_next(self, t: float, now: float) -> None:
        """At the beat starting at `t`: show the chord the history predicts for it now, and schedule the one it
        predicts for the next beat at that beat's expected start (one tempo period on), if either is a change."""
        self.due = None
        got = self.predicted()
        if got is None:
            return
        before, current, following = got
        root: Callable[[str | None], PitchClass | None] = lambda x: (parse(x) or (None,))[0] if x else None
        if root(current) != root(before):
            self.offer_prediction(current, t, now)
        period = self.grid.period() or (float(np.median(np.diff(self.beat_times[-9:]))) if len(self.beat_times) > 1 else None)
        if period and root(following) != root(current):
            self.due = (t + period, following)

    def _publish(self, now: float, prev_t: float, shown_now: ShownNow | None, bar: int, beat_in_bar: int,
                 bpm: float | None) -> None:
        # Events carry the stream time as `now` (the page's clock); the chord's own time is the
        # beat it began on: a new chord confirmed on its second beat (decide()) is placed on its
        # first, so the page's chord lane and replay line up with the notes (it was a beat late)
        web = self.web
        assert web is not None  # on_beat publishes only with a page
        t = now
        if shown_now:
            label, provisional, new = shown_now
            parsed = parse(label)
            root = parsed[0] if parsed else None
            where = f"bar {bar} · beat {beat_in_bar}" if bar else ""
            began = self.shown_since if new and not provisional and self.shown_since is not None else prev_t
            self.publish_chord(chord_event(self.pretty(label), root, self.pcs(label), t, began, provisional=provisional,
                                           refines=not new, where=where), label)
        if bar:
            web.publish(beat_event(t, beat_in_bar, self.meter.length, None, f"bar {bar} · beat {beat_in_bar}",
                                   time=prev_t, number=bar))
        web.publish({"type": "tempo", "now": t, "bpm": bpm, "set": bool(self.grid.fixed)})
        web.publish(key_event(self.key, t))
        web.publish({"type": "loop", "now": t, "text": self.loop_text() or "", "shape": self.loop_shape()})

    # ---------- notes off the chord (the page's widget, hearsight/offchord.py) ----------
    def publish_chord(self, ev: Mapping[str, Any], label: str) -> None:
        """Send a chord event, and give the off-chord widget the chord shown from its beat."""
        assert self.web is not None  # called only with a page (its callers check self.web)
        self.web.publish(ev)
        self.offchord.set_chord(ev["name"], ev["root"], self.quality_shown(label), ev["pcs"], ev["time"], ev["refines"])
        self.publish_harmony(ev["now"])

    def offchord_note(self, n: NoteMessage) -> None:
        """A note for the widget: the piano model's on / off by pitch, or YourMT3+'s by id."""
        if "kind" in n:
            if n["kind"] == "on":
                self.offchord.note_on(n["pitch"], n["pitch"], n["time"])
            else:
                self.offchord.note_off(n["pitch"], n["time"])
        elif "close" in n:
            self.offchord.note_off(n["id"], n["close"])
        else:
            self.offchord.note_on(n["id"], n["pitch"], n["onset"], n["family"], n["offset"])

    def publish_harmony(self, now: float) -> None:
        """The chord's numeral and the notes off it, when they changed."""
        self.offchord.set_key(PitchClass(int(cast(Tonality, self.key.choice)[0])) if self.key.key else None,
                              self.key.scale, self.key.names)  # (the choice is set with the key)
        harmony = self.offchord.event(now)
        if harmony:
            assert self.web is not None  # called only with a page (publish_chord, main)
            self.web.publish(harmony)

    def _roots(self) -> list[PitchClass | None]:
        return [cast(Parsed, parse(label))[0] if label and parse(label) else None for label in self.shown_beats]

    def _update_loop(self) -> None:
        """Find the chord loop (find_loop), then keep it while it holds: at least 70% of the last
        cycle's beats have the root they had a cycle before. A stray chord (90% accuracy is one
        every ~10 beats) doesn't drop it; a new section does, after a whole cycle below 70%."""
        roots = self._roots()
        if self.loop_found:
            length = self.loop_found[0]
            agree = loop_agreement(roots, length)
            self.loop_missed = 0 if agree is not None and agree >= 0.7 else self.loop_missed + 1
            if self.loop_missed > length:
                self.loop_found = None
        if not self.loop_found:
            found = find_loop(roots, self.key.key.tonic if self.key.key else None)
            if found:
                length, start = found
                self.loop_found = (length, self.beat_count - len(roots) + start)  # (beats, beat 1 index)
                self.loop_missed = 0

    def _loop_runs(self) -> list[list[Any]] | None:
        """One cycle of the loop from its beat 1 (the tonic chord): [root, Counter of labels, beats], the
        chord most often shown at each position over the last 4 cycles; or None."""
        if not self.loop_found:
            return None
        length, origin = self.loop_found
        first = self.beat_count - len(self.shown_beats)
        at: list[Counter[str]] = [Counter() for _ in range(length)]
        for j, label in enumerate(self.shown_beats):
            index = first + j
            if label and parse(label) and index >= self.beat_count - 4 * length:
                at[(index - origin) % length][label] += 1
        runs: list[list[Any]] = []  # [root, Counter of labels, beats]
        for c in at:
            label = c.most_common(1)[0][0] if c else None
            root = cast(Parsed, parse(label))[0] if label else None  # only labels that parse were counted
            if runs and root == runs[-1][0]:
                runs[-1][1].update(c)
                runs[-1][2] += 1
            else:
                runs.append([root, Counter(c), 1])
        return runs

    def loop_text(self) -> str | None:
        """The harmonic loop as '8 beats: Dm7 ×2 | G7 ×2 | Cmaj7 ×4', from its beat 1 (the tonic chord)."""
        runs = self._loop_runs()
        if not runs:
            return None
        assert self.loop_found is not None  # _loop_runs gave runs
        return f"{self.loop_found[0]} beats: " + " | ".join(
            f"{self.pretty(c.most_common(1)[0][0]) if c else '?'} ×{n}" for _, c, n in runs)

    def loop_shape(self) -> str:
        """The loop's shape (hearsight/loop_shape.py) as one line, e.g. 'Cascade loop (balanced): Am destination ·
        ... — rests on Am (vi)', the numeral once the key is shown; '' when there is no loop or it doesn't split in
        four slots. The loop is read from the tonic chord, not from where the song's phrase starts: the kind holds,
        the slot numbers may not. A beat where no chord is shown is the chord before it (loop_shape.held)."""
        runs = self._loop_runs()
        if not runs:
            return ""
        names = {root: self.pretty(c.most_common(1)[0][0]) for root, c, _ in runs if c}
        numerals = {root: self.degree(c.most_common(1)[0][0]) for root, c, _ in runs if c}  # "" with no key
        return loop_shape.describe(loop_shape.shape([(root, n) for root, _, n in runs]), names, numerals)

    def correct(self, c: dict[str, Any], now: float) -> None:
        """A correction from SheetSage2 (corrector.py): its chords over [from, to), which replace band mode's on
        the page's chord lane. The chord on screen, the pads and the ▷ guess stay band mode's: SheetSage2 names
        a moment well only once it has heard ~0.35 s after it."""
        from corrector import split
        chords = [[c["from"], c["first"]]] + [x for x in c["chords"] if x[0] > c["from"]]
        out: list[dict[str, Any]] = []
        for i, (t, harte) in enumerate(chords):
            label, bass = split(harte)
            end = chords[i + 1][0] if i + 1 < len(chords) else c["to"]
            self.lane.append({"time": t, "end": end, "label": label, "bass": bass, "harte": harte or "N",
                              "shown": c["ready"]})
            parsed = parse(label)
            name = self.pretty(label)
            if parsed and bass is not None and bass != parsed[0]:
                name += "/" + self.names()[bass]
            out.append({"time": t, "name": name if parsed else "", "root": parsed[0] if parsed else None,
                        "pcs": self.pcs(label), "bass": bass})
        if self.web:
            self.web.publish({"type": "lane", "now": now, "from": c["from"], "to": c["to"], "chords": out})

    def dump(self, path: Path) -> None:
        """What was shown, for scripts/chart_eval.py: the chord decisions [{"time", "label",
        "new_line", "shown", "provisional", "name"}] (BTC labels; time: the beat the chord is decided
        for, shown: the stream time it appeared, name: the quality shown, with the extensions from
        the notes), every beat's bar position [time, bar, beat in bar, model downbeat flag, loop
        length shown in beats], BTC's label for each beat before decide() [start, end, label, beat in
        bar] (to try other rules offline), the key shown from each change [time, tonic, scale, its
        pitch classes], the corrector's chords if it ran [{"time", "end", "label" (BTC-style), "bass" (pitch
        class or null), "harte" (SheetSage2's label), "shown" (stream time it reached the page)}], YourMT3+'s notes
        if --notes [onset, pitch, family, stream time it arrived], and the loop and its shape at the end."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({
            "decisions": [{"time": t, "label": label, "new_line": new, "shown": shown, "provisional": prov,
                           "name": name} for t, label, new, shown, prov, name in self.decisions],
            "beats": self.beat_log, "beat_labels": self.beat_labels, "key_log": self.key_log,
            "lane": self.lane, "notes": self.note_log, "loop": self.loop_text(),
            "loop_shape": self.loop_shape()}))

    def summary(self) -> None:
        print()
        gaps = np.diff(self.beat_times)
        if len(gaps) > 4:
            bpm = 60 / np.median(gaps)
            print(f"Tempo: {bpm / 2 if bpm > 200 else bpm:.0f} bpm")
        loop = self.loop_text()
        if loop:
            print(f"Loop: {loop}")
            if shape := self.loop_shape():
                print(f"Shape: {shape}")
        if self.key.key:
            print(f"Key: {self.key.tonality()}" + (f" (changed {self.key.changes}×)" if self.key.changes else ""))
            print(f"Scale shown: {self.key.scale_text()}")


def display_options(ap: argparse.ArgumentParser) -> None:
    """The options of what the display shows when (Display), shared with models/band/replay.py."""
    ap.add_argument("--beat-guess", action="store_true",
                    help="the mid-beat ▷ guess from BTC's frames since the last beat (the first rule), not its newest")
    ap.add_argument("--no-provisional", action="store_true",
                    help="show a new chord only once confirmed (2 beats, a bar start or beat 3), no ▷ guess")
    ap.add_argument("--hold-beats", type=int, default=2,
                    help="beats in a row a new chord must win before it shows, unless at a bar start (1: every beat's vote)")
    ap.add_argument("--no-half-bar", dest="half_bar", action="store_false",
                    help="a new chord shows at once only at a bar start, not also on beat 3 of a 4/4 bar (steadier, later)")
    ap.add_argument("--early-frames", type=int, default=1,
                    help="BTC frames (~0.09 s each) of a beat in progress that make a mid-beat ▷ guess (0: guess "
                         "only at the end of the beat)")
    ap.add_argument("--keep-guess", dest="replace_guess", action="store_false",
                    help="no new ▷ guess while one is pending, until its beat settles it (the earlier rule); by default "
                         "a newer guess replaces it (PLAN.md)")
    ap.add_argument("--predict", default="16", metavar="BEATS",
                    help="show as a ▷ guess, on its beat, the chord that followed the last two times the decided roots "
                         "of the last BEATS beats came (16, the default; \"loop\": the loop's length; 0: off)")
    ap.add_argument("--predict-agree", type=int, default=2, metavar="N",
                    help="with --predict: only when the N latest matches of the history agree on what came next (2)")
    ap.add_argument("--predict-yields", dest="predict_wins", action="store_false",
                    help="with --predict: BTC's ▷ guess replaces a predicted chord (by default the prediction stays)")
    ap.add_argument("--hold-guess", action="store_true",
                    help="a ▷ guess from BTC frames past the middle of the beat being decided is settled by the next beat: "
                         "calmer, a little less often right (PLAN.md)")
    ap.add_argument("--new-root-guess", action="store_true",
                    help="a ▷ guess only for another root, not the shown chord's root with another 7th or quality")
    ap.add_argument("--second-beat", action="store_true",
                    help="a new chord also shows at once on beat 2 of a 4/4 bar (not after winning 2 beats)")
    ap.add_argument("--sure-change", type=float, default=0.0, metavar="P",
                    help="a new chord also shows at once on any beat where BTC gives it (with its 7ths and 6ths) P or "
                         "more of the beat's probability: short and passing chords (0.8 measured; 0: off, the default)")
    ap.add_argument("--no-probs", dest="probs", action="store_false",
                    help="the models' labels and flags only, not their probabilities (the earlier display): the beat's chord "
                         "is the label most of its frames name, no minor chord from BTC's probabilities, bars from the "
                         "yes/no downbeat flags (PLAN.md)")
    ap.add_argument("--loop-decided", action="store_true",
                    help="the loop found in each beat's decided chord, from the beat it began, not in the chord on screen "
                         "during the beat (a beat or two late): finds loops whose chords the screen shows unevenly late, "
                         "but cycles of a beat more or less read as no shape; less often the right loop (PLAN.md)")
    ap.add_argument("--no-chord", choices=["show", "hold"], default="hold",
                    help="a beat BTC calls no chord while a chord is shown: keep the shown chord (hold, the default) or "
                         "show N.C. (show, the earlier rule); silence shows N.C. either way")
    ap.add_argument("--bars-wait", action="store_true",
                    help="count bars (and show beats) only once the downbeats say where bars start, a beat or two in "
                         "(the earlier rule); by default the first beat is taken as beat 1 until then")
    ap.add_argument("--minor-habit", action="store_true",
                    help="with --no-probs: BTC's major chord shown minor when the scale shown has its minor third and "
                         "not its major third and some of BTC's frames in the beat name the minor chord (not the V of a "
                         "minor key)")


def set_display(band: StreamingBand, web: LiveServer | None, args: argparse.Namespace, extensions: bool = False) -> Display:
    """The Display for the options of display_options()."""
    display = Display(band, web, provisional=not args.no_provisional, extensions=extensions,
                      ext_hold=getattr(args, "ext_hold", 0.3), ext_ratio=getattr(args, "ext_ratio", 0.3),
                      hold_beats=args.hold_beats, half_bar=args.half_bar, second_beat=args.second_beat,
                      minor_habit=args.minor_habit, probs=args.probs)
    display.recent_guess = not args.beat_guess
    display.new_root_guess, display.replace_guess = args.new_root_guess, args.replace_guess
    display.predict = args.predict if args.predict == "loop" else int(args.predict)
    display.predict_wins, display.hold_guess, display.predict_agree = args.predict_wins, args.hold_guess, args.predict_agree
    display.loop_decided = args.loop_decided
    display.no_chord = args.no_chord
    display.first_is_one = not args.bars_wait
    display.sure_change = args.sure_change
    display.reset()  # the meter is made with it
    return display


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--device")
    ap.add_argument("--seconds", type=float, default=0)
    ap.add_argument("--file", help="analyse this audio file as if it were playing (no sound)")
    ap.add_argument("--web", action="store_true", help="serve the live page at http://localhost:PORT")
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--notes", nargs="?", const="yourmt3", choices=["yourmt3", "piano"],
                    help="also show notes on the page: 'yourmt3' (default; any instrument, by family, ~1 s late) "
                         "or 'piano' (the piano model: solo piano, ~0.2 s late)")
    ap.add_argument("--tempo", type=float, help="the song's tempo in bpm, if known: beats are spaced by it (also set on the page)")
    ap.add_argument("--chord-average", type=Path,
                    help="a second BTC checkpoint (data/weights/chordmini/btc_model_best.pth) whose chord probabilities are "
                         "averaged with BTC's: sevenths found more often, no measured gain on root and chord (PLAN.md)")
    ap.add_argument("--hop-frames", type=int, default=1,
                    help="BTC frames (~93 ms each) between model steps: 1 = every ~0.09 s, 3 = every ~0.28 s")
    ap.add_argument("--revise-frames", type=int, default=11,
                    help="re-label the last N chord frames (~0.09 s each) every step as more audio comes: 11 (default) puts chord changes on time; 0: frames fixed when committed (the first rule)")
    ap.add_argument("--look-frames", type=int, default=1,
                    help="BTC frames of audio after a frame before its chord is kept (1 = ~0.09 s, 3 = ~0.28 s)")
    ap.add_argument("--notes-hop", type=float, default=0.25, help="YourMT3+ notes: seconds of audio between decodes")
    ap.add_argument("--notes-lookahead", type=float, default=0.1,
                    help="YourMT3+ notes: seconds of audio after a note's onset before it is sent")
    ap.add_argument("--notes-duty", type=float, default=0.7,
                    help="YourMT3+ notes: largest share of time spent decoding (a decode waits for less)")
    ap.add_argument("--no-notes-compile", dest="notes_compile", action="store_false",
                    help="YourMT3+ notes: decoder step not compiled (it is under Linux: windows ~30%% faster, ~25 s more "
                         "the first start, then cached; Windows has no Triton to compile it)")
    ap.add_argument("--corrector", action="store_true",
                    help="SheetSage2 rewrites the page's chord lane ~1.5 s behind the playhead (models/band/corrector.py)")
    ap.add_argument("--corrector-hop", type=float, default=1.0,
                    help="corrector: seconds of audio between steps (0.5 keeps up beside --notes in WSL: "
                         "corrections ~0.6 s sooner)")
    ap.add_argument("--corrector-look", type=float, default=0.35,
                    help="corrector: seconds heard after a moment before its chord is sent")
    ap.add_argument("--wsl", nargs="?", const="", default="", metavar="DISTRO",
                    help="the WSL distribution band mode runs in from Windows (the default: models/band/setup_wsl.sh), "
                         "the audio still captured on Windows (hearsight/wsl.py); WSL's default if not given")
    ap.add_argument("--windows", action="store_true",
                    help="run band mode on Windows, not in WSL (slower corrector, notes' decoder not compiled)")
    ap.add_argument("--dump", type=Path, help="write the chord decisions shown (JSON), e.g. for scripts/chart_eval.py")
    ap.add_argument("--steps", type=Path,
                    help="write what the models gave at each step (beats, BTC frames; JSON), for models/band/replay.py; "
                         "beside it <song>.probs.npz: BTC's probabilities and Beat This!'s logits (replay.load_probs)")
    display_options(ap)
    ap.add_argument("--no-extensions", action="store_true",
                    help="with --notes: don't add 9ths, 11ths and 13ths to the chord from the notes")
    ap.add_argument("--ext-hold", type=float, default=0.3, help="extensions: a note held this long (s) counts")
    ap.add_argument("--ext-ratio", type=float, default=0.3,
                    help="extensions: weight needed, as a share of the chord's best-heard tone")
    args = ap.parse_args()
    if not args.windows and sys.platform == "win32":
        from hearsight.wsl import NOT_SET_UP, launch, strip_option
        argv = [str(Path(__file__).resolve()), *strip_option(sys.argv[1:], "--wsl", args.wsl)]
        try:
            code = launch("bandwork/venv/bin/python", argv, args.wsl, cwd=Path.cwd())
        except FileNotFoundError:
            code = NOT_SET_UP
            print("WSL not found (wsl.exe): see the README's optional setup", file=sys.stderr)
        if code != NOT_SET_UP:
            sys.exit(code)
        print("Running band mode on Windows instead (--windows)", file=sys.stderr, flush=True)
    if sys.platform != "win32":
        from hearsight.wsl import stop_on_eof
        stop_on_eof()  # started in WSL from Windows: Ctrl+C there stops it here (with the summary and --dump)
    cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="utf-8")
    print("Loading models...", flush=True)
    band = StreamingBand(hop_frames=args.hop_frames, chord_look_frames=args.look_frames, revise_frames=args.revise_frames,
                         chord_average=args.chord_average)
    notes: Any = None  # a StreamingNotes or a PianoNotes (their files are not typed), or None
    if args.notes == "yourmt3":
        from notes import StreamingNotes
        notes = StreamingNotes(hop_s=args.notes_hop, lookahead_s=args.notes_lookahead, duty=args.notes_duty,
                               compile=args.notes_compile and sys.platform != "win32")
    elif args.notes == "piano":
        from piano_notes import PianoNotes
        # live: its model beside band mode's (piano_notes.py); --file and --steps runs stay inline, repeatable
        notes = PianoNotes(threaded=not args.file and not args.steps)
    corrector = None
    if args.corrector:
        from corrector import Corrector
        corrector = Corrector(hop_s=args.corrector_hop, look_s=args.corrector_look)
    web = LiveServer(args.port).start() if args.web else None
    if web:
        print(f"Live page: {web.url}", flush=True)
    display = set_display(band, web, args, extensions=args.notes == "yourmt3" and not args.no_extensions)
    print(f"{'time':>8}  {'bar · beat':<9} {'tempo':>8}   {'chord':<10} {'degree':<8} key", flush=True)
    prev: float | None = None
    last_tick = [-1.0]
    load = [0.0, 0.0]  # band models' compute time since, stream time of the last load report
    fixed: list[float | None]
    fixed = [60 / args.tempo if args.tempo else None]  # seconds per beat set on the page (or --tempo)
    display.grid.fixed = fixed[0]
    quiet: list[float | None] = [None]  # stream time the audio went silent, or None
    # --steps: per block [stream time, loudest sample, the tracker's new beats, BTC frames [frame, label index]
    # set or changed by the step (None: no step)], and the BTC frames as last seen
    step_log: list[list[Any]] = []
    frames_seen: dict[int, int] = {}
    # and beside it, each write of a step in order, with the index of its block in step_log: BTC frames
    # (block, frame, probabilities) and Beat This! frames (block, frame, beat logit, downbeat logit)
    probs_log: list[tuple[int, int, Any]] = []
    logits_log: list[tuple[int, int, float, float]] = []
    band.chords.keep_probs = args.probs or bool(args.steps)
    if args.steps:
        band.trace = {"frames": [], "beats": []}

    def feed(block: npt.NDArray[np.float32], replay: bool = False) -> None:
        nonlocal prev
        if web and web.take_reset():  # Reset button: start over for a new song
            band.reset()
            display.reset()
            display.grid.fixed = fixed[0]
            if notes:
                notes.reset()
                notes.take()  # drop notes of the previous song still in flight
            if corrector:
                corrector.reset()
                corrector.take()
            prev = None
            web.publish_reset(band.received / SR)
            print("\n--- reset ---\n", flush=True)
        request = web.take_tempo() if web else None
        if request:  # the tempo set on the page: the beat grid keeps it (kept across new songs)
            fixed[0] = 60 / request[0] if request[0] else None
            display.grid.fixed = fixed[0]
            print(f"\n--- tempo {'set to ' + format(request[0], '.0f') + ' bpm' if request[0] else 'automatic'} ---", flush=True)
        if band.received % (10 * SR) < len(block):
            band.trim()
        if notes:
            notes.push(block, SR)
        if corrector:
            corrector.push(block, SR)
        t0 = time.perf_counter()
        steps = band.steps
        beats = band.push(block)
        now = band.received / SR
        if args.steps:
            changed = None
            if band.steps != steps:
                changed = [[g, v] for g, v in band.labels.items() if frames_seen.get(g) != v]
                frames_seen.update((g, v) for g, v in changed)
                assert band.trace is not None
                probs_log.extend((len(step_log), g, p) for g, p in band.trace["frames"])
                logits_log.extend((len(step_log), g, float(b), float(d)) for g, b, d in band.trace["beats"])
                band.trace = {"frames": [], "beats": []}
            step_log.append([now, float(np.abs(block).max(initial=0.0)), [[float(t), bool(d)] for t, d in beats], changed])
        for t, down in [b for beat in beats for b in display.grid.push(*beat, now=now)] + display.grid.tick(now):
            display.on_beat(t, down, prev, now=now)
            prev = t
        if band.steps != steps and args.early_frames:
            display.on_step(prev, now, frames=args.early_frames)
        if replay or np.abs(block).max(initial=0.0) >= SILENCE:
            quiet[0] = None
        elif quiet[0] is None:
            quiet[0] = now - len(block) / SR
        elif now - quiet[0] >= QUIET_S:
            display.silence(quiet[0], now)
        load[0] += time.perf_counter() - t0
        if web and now - load[1] >= 2.0:  # load for the page's ?perf overlay, every 2 s of audio
            timing = getattr(notes, "timing", [])[-5:]
            steps_c = getattr(corrector, "timing", [])[-5:]
            web.publish({"type": "stats", "now": now, "band": load[0] / (now - load[1]),
                         "decode": max((d for d, _ in timing), default=None),
                         "notes": sum(d for d, _ in timing) / sum(w for _, w in timing) if timing else None,
                         "corrector": sum(d for d, _ in steps_c) / sum(w for _, w in steps_c) if steps_c else None})
            load[:] = [0.0, now]
        if notes:
            if args.file and not web and hasattr(notes, "sync"):  # faster than real time: the notes as they'd arrive live
                live_notes = cast(Any, notes)
                live_notes.sync(now)
                taken = live_notes.take(now)
            else:
                taken = notes.take()
            for n in taken:
                if "kind" not in n:
                    display.add_note(n, now)  # YourMT3+ notes: extensions
                if not web:
                    continue
                display.offchord_note(n)
                if "kind" in n:  # piano model: on / off events by pitch, like keys mode
                    web.publish({"type": "note", "now": now, **n})
                elif "close" in n:  # YourMT3+: the end of an open note, by id
                    web.publish({"type": "note", "now": now, "kind": "off", "id": n["id"], "time": n["close"]})
                else:
                    web.publish({"type": "note", "now": now, "kind": "on", "id": n["id"], "pitch": n["pitch"],
                                 "velocity": 90, "time": n["onset"], "off": n["offset"], "family": n["family"]})
            if band.steps != steps:
                display.update_extensions(now, prev)
                if web:
                    display.publish_harmony(now)
        if corrector:
            if args.file and not web:  # faster than real time: the corrections as they'd arrive live
                corrector.sync(now)  # (with --web the file plays at real speed: a worker falling behind shows, as live)
            for c in corrector.take(now if args.file and not web else None):
                display.correct(c, now)
        if web and now - last_tick[0] >= 0.1:
            last_tick[0] = now
            web.publish({"type": "tick", "now": now})

    def save_steps() -> None:
        if args.steps:
            args.steps.parent.mkdir(parents=True, exist_ok=True)
            args.steps.write_text(json.dumps({"fps": band.chords.fps, "labels": [band.chords.labels[i] for i in range(len(band.chords.labels))],
                                              "tempo": args.tempo, "steps": step_log}))
            save_probs(args.steps, probs_log, logits_log, band.chords.fps, len(band.chords.labels))

    if args.file:
        if web:
            web.publish({"type": "hello", "now": 0.0, "mode": "band", "notes": args.notes,
                         "source": Path(args.file).name})
        audio, _ = librosa.load(args.file, sr=SR, mono=True, duration=args.seconds or None)
        steps: list[float] = []
        late: list[float] = []
        start = time.perf_counter()
        for i in range(0, len(audio), 1024):
            if web:  # at real speed, so the page can be followed
                time.sleep(max(0.0, i / SR - (time.perf_counter() - start)))
            t0, n = time.perf_counter(), band.steps
            feed(audio[i:i + 1024])
            steps.append(time.perf_counter() - t0)
            if band.steps != n:
                late.append(time.perf_counter() - start - (i + 1024) / SR)
        display.summary()
        busy = sum(steps) / (len(audio) / SR)
        if web and late:  # what the GPU's other users add to the delay of the chord on screen
            ordered = np.sort(late)
            print(f"(compute: {busy:.0%} of real time; a model step done {np.median(ordered) * 1000:.0f} ms after its "
                  f"audio, p90 {ordered[int(len(ordered) * 0.9)] * 1000:.0f}, "
                  f"p99 {ordered[int(len(ordered) * 0.99)] * 1000:.0f})")
        else:
            print(f"(compute: {busy:.0%} of real time)")
        if args.dump:
            display.dump(args.dump)
        save_steps()
        if notes:
            notes.stop()
        if corrector:
            corrector.stop()
        return

    if sys.platform == "linux":  # band mode in WSL: the audio is captured on Windows and streamed in
        from hearsight.wsl import WindowsCapture as Capture
    else:  # Windows, or a Mac (its Core Audio tap)
        from hearsight.capture import LoopbackCapture as Capture
    try:
        with Capture(sample_rate=SR, device=args.device) as cap:
            print(f"Listening to: {cap.mic.name}  (Ctrl+C to stop)\n", flush=True)
            if web:
                web.publish({"type": "hello", "now": 0.0, "mode": "band", "notes": args.notes, "source": cap.mic.name})
            while not args.seconds or band.received < args.seconds * SR:
                block = cap.read_all()  # what piled up while busy is caught up in one step
                replay = bool(web and web.replaying)  # the page's replay, not the music (and not a pause)
                feed(np.zeros_like(block) if replay else block, replay)
    except (KeyboardInterrupt, EOFError):  # EOFError: in WSL, the Windows capture stopped
        pass
    display.summary()
    if args.dump:
        display.dump(args.dump)
    save_steps()
    if notes:
        notes.stop()  # also releases the resampler, avoiding nanobind's "leaked" messages at exit
    if corrector:
        corrector.stop()


if __name__ == "__main__":
    main()
