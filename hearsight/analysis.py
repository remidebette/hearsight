"""Live musical analysis from note events: beats, loop, chords, key.

    analyzer = Analyzer()
    for events in engine_output:                    # NoteEvents from hearsight/live_piano.py
        for change in analyzer.update(events, engine.committed_time):
            print(change.time, analyzer.chord_name(change.chord))

feed_live(engine, analyzer, audio) does this for a recording, in the live tools' 20 ms blocks.

Beats come from BeatTracker (hearsight/rhythm.py). Without a steady beat (rubato, the first
seconds), a decision is made every 0.5 s instead. Each beat: one chord decision
(BeatChordTracker), one feature for the loop detector (LoopTracker), and the bar's first beat
from chord changes and struck bass notes (BarTracker): the loop's beat 1 is put on a bar start,
and with no loop the beat in the bar is still counted (a "loop" of one bar). The chord shown for a
beat is decided when the beat is over, so it appears about one beat late. A change that only
completes the previous chord within a beat (A5 then Am, as in arpeggios) is marked `refines`,
so a display can update that chord in place instead of adding a line.

With provisional=True, a chord is also shown before its beat is over: as soon as the notes
struck since the beat started clearly point to a new chord (a stricter margin than the beat
decision), a `provisional` change is emitted; the beat's decision then rewrites it (`refines`),
confirming or correcting it. This saves up to a beat of display delay.
"""

from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import Any, Optional, Protocol, cast

import numpy as np
import numpy.typing as npt

from hearsight import loop_shape, theory
from hearsight.harmony import BeatChordTracker, Chord, KeyTracker, NoteEvent, NoteStore, best_chord, chord_score
from hearsight.pitch import PitchClass
from hearsight.rhythm import BarTracker, BeatTracker, LoopTracker

FALLBACK_STEP = 0.5  # seconds between decisions without a beat
PROVISIONAL_MARGIN = 0.15  # score lead over the shown chord needed for a provisional chord
PROVISIONAL_AFTER = 0.06  # seconds of the beat heard before guessing
GUESS_INSIDE = 0.7  # no guess while this share of the beat's notes so far is in the shown chord


@dataclass
class Change:
    time: float  # start of the beat where the chord changed (stream seconds)
    beat: int  # global beat index
    position: Optional[tuple[int, int]]  # (loop number, beat in loop), 0-based, if a loop is known
    chord: Optional[Chord]
    bpm: Optional[float]
    loop_length: Optional[int]
    refines: bool = False  # completes the previous chord within a beat (A5 -> Am): same line
    provisional: bool = False  # a guess from the beat so far; the beat's decision rewrites it


def same_harmony(old: Chord | None, new: Chord | None) -> bool:
    """Same chord, only the bass (inversion) differs."""
    return (old is not None and new is not None and old.quality != " (bass)"
            and (old.root, old.quality) == (new.root, new.quality))


def is_refinement(old: Chord | None, new: Chord | None) -> bool:
    """The new chord completes the old one rather than replacing it."""
    if old is None or new is None:
        return False
    if old.quality in (" (bass)", "5"):
        return new.root == old.root or new.bass == old.bass
    return new.root == old.root and old.pitch_classes < new.pitch_classes


class Analyzer:
    # (period in chords, length, origin, bar, last held beat) of the chord loop; set by _chord_loop
    _loop_cache: tuple[int, int, int, int, int] | None

    def __init__(self, provisional: bool = False) -> None:
        self.provisional = provisional
        self.store = NoteStore()
        self.beats = BeatTracker()
        self.loop = LoopTracker()
        self.bars = BarTracker()
        self.chords = BeatChordTracker()
        self.key = KeyTracker()
        self.prev: float | None = None  # start of the beat being collected
        self.timeline: list[tuple[int, float, Chord | None]] = []  # (beat index, start time, chord), one per beat
        self.last_change: Change | None = None
        self.guess: Chord | None = None  # provisional chord shown for the current beat
        self.bpm_history: list[float] = []  # tempo at each beat while the beat was steady

    @property
    def steady(self) -> bool:
        """A beat grid is being followed (and has run for a few beats, so its tempo is meaningful)."""
        return (self.beats.last_beat is not None and self.prev is not None and self.beats.count >= 4
                and self.prev - self.beats.last_beat < 2.0)

    def update(self, events: Sequence[NoteEvent], now: float) -> list[Change]:
        self.store.add(events, now)
        for e in events:
            if e.kind == "on":
                self.beats.add_onset(e.time, e.pitch, e.velocity)
        boundaries = self.beats.update(now)
        if not boundaries and (self.beats.last_beat is None or now - self.beats.last_beat > 2.0):
            if self.prev is None or now - self.prev >= FALLBACK_STEP:
                boundaries = [now]  # no steady beat: fixed steps

        changes: list[Change] = []
        for b in boundaries:
            if self.prev is None:
                if self.store.notes:
                    self.prev = b
                continue
            if b - self.prev < 0.15:  # grid re-anchored right after a fallback step
                continue
            profile, bass, any_struck, upper_struck = self.store.span(self.prev, b)
            self.loop.add_beat(profile, bass)
            index = self.loop.total_beats - 1
            info = self.loop_info()  # chord loop, else beat-pattern loop
            if info:
                length, origin, bar = info
                pos = (index - origin) % length
                at_start = pos == 0 or (bar is not None and pos % bar == 0)
            else:
                at_start = False
            before = self.chords.chord
            changed = self.chords.on_beat(profile, bass, any_struck, upper_struck, at_start)
            after = self.chords.chord
            root_moved = (after is not None and after.quality != " (bass)"
                          and (before is None or before.root != after.root))
            self.bars.add_beat(index, root_moved, self.store.struck_low(self.prev))
            if self.guess is not None:
                # The beat's decision rewrites the provisional line: confirmed, or corrected
                changes.append(self._change(index, self.chords.chord, refines=True))
                self.guess = None
            elif changed:
                last = self.last_change
                change = self._change(index, self.chords.chord)
                # Rewrite the line instead of adding one: a chord completed within a beat (A5 ->
                # Am), or only a new bass under the same chord (C -> C/E)
                change.refines = last is not None and (
                    (index - last.beat <= 1 and is_refinement(last.chord, change.chord))
                    or same_harmony(last.chord, change.chord))
                changes.append(change)
            self.timeline.append((index, self.prev, self.chords.chord))
            self.key.add_beat(profile, self.chords.chord, self.prev)
            if self.steady and self.beats.bpm:
                self.bpm_history.append(self.beats.bpm)
            self.prev = b

        if self.provisional and self.prev is not None and self.guess is None and now - self.prev >= PROVISIONAL_AFTER:
            guess = self._guess(now)
            if guess is not None:
                self.guess = guess
                changes.append(self._change(self.loop.total_beats, guess, provisional=True))
        return changes

    def _change(self, index: int, chord: Chord | None, refines: bool = False, provisional: bool = False) -> Change:
        assert self.prev is not None  # a change is made once a beat has started
        change = Change(self.prev, index, self.display_position(index), chord,
                        self.beats.bpm if self.steady else None, self.loop_length, refines, provisional)
        self.last_change = change
        return change

    def _guess(self, now: float) -> Chord | None:
        """A provisional chord from the beat heard so far, if it clearly differs from the shown one."""
        assert self.prev is not None  # called once a beat has started
        profile, bass, _, upper_struck = self.store.span(self.prev, now)
        energy = profile.sum()
        if not upper_struck or energy < self.chords.min_energy:
            return None
        p = profile / energy
        score, best = best_chord(p, bass)
        current = self.chords.chord
        if current is None or current.quality == " (bass)":
            return best
        if best.pitch_classes <= current.pitch_classes:
            return None  # part of the shown chord
        if p[list(current.pitch_classes)].sum() >= GUESS_INSIDE:
            return None  # the notes so far are the shown chord's (a bass under it, an arpeggio)
        if score - chord_score(p, current.root, current.quality, bass) > PROVISIONAL_MARGIN:
            return best
        return None

    def chord_name(self, chord: Chord | None) -> str:
        return chord.name(names=self.key.names_for(chord.root, chord.quality)) if chord else "N.C."

    def tempo(self) -> float | None:
        """Median tempo over the beats where the beat was steady (not the last estimate, which
        can be off once the music stops), or None."""
        return float(np.median(self.bpm_history)) if self.bpm_history else None

    # ---------- loop: chord level first, beat patterns as a fallback ----------

    def _segments(self) -> list[loop_shape.Segment]:
        """Confirmed chords as [(root, start beat index, length in beats)], the ongoing one left
        out. Bass-only beats and no-chord beats join the previous segment."""
        roots = [chord.root if chord is not None and chord.quality != " (bass)" else None for _, _, chord in self.timeline]
        return loop_shape.segments(roots, self.timeline[0][0] if self.timeline else 0)  # one beat an entry, in order

    def _chord_loop(self) -> tuple[int, int, int] | None:
        """(length in beats, beat index of beat 1, bar length) of the repeating chord sequence,
        or None. A sequence of 2-8 chords must have been heard twice in a row (roots equal,
        lengths within a beat or 25%).

        Once found, a loop is kept (same beat 1, positions keep counting) until no loop has
        matched for a whole cycle, so a varied pass or a fill doesn't make the display jump."""
        segs = self._segments()
        cached: tuple[int, int, int, int, int] | None = getattr(self, "_loop_cache", None)
        beat = self.loop.total_beats - 1
        # the loop already shown is looked for first, then the shortest
        p = loop_shape.repeating(segs, ([cached[0]] if cached else []) + list(range(2, 9)))
        if p is not None:
            b = segs[-p:]
            length = sum(s[2] for s in b)
            if cached and p == cached[0] and abs(length - cached[1]) <= 1:
                self._loop_cache = (*cached[:4], beat)  # same loop: keep its beat 1
                return cached[1:4]
            if cached and beat - cached[4] < cached[1]:
                return cached[1:4]  # another pattern, but the current loop held a cycle ago
            tonic = self.key.key.tonic if self.key.key else None
            # beat 1: a chord on a bar's first beat, the tonic chord if it is one
            origin = self._bar_start([s[1] for s in b], [s[1] for s in b if s[0] == tonic])
            lengths = [s[2] for s in b]
            bar = next((n for n in (4, 3, 2) if all(x % n == 0 for x in lengths)), None) or \
                (4 if length % 4 == 0 else length)
            if self.bars.bar and length % self.bars.bar[0] == 0:
                bar = self.bars.bar[0]
            self._loop_cache = (p, length, origin, bar, beat)  # (period, length, origin, bar, last held)
            return length, origin, bar
        if cached and beat - cached[4] < cached[1]:
            return cached[1:4]  # not matched lately, but within a cycle: keep it
        self._loop_cache = None
        return None

    def _bar_start(self, starts: list[int], preferred: list[int]) -> int:
        """Beat 1 of a loop among the chord starts `starts` (beat indices): one on a bar's first
        beat (BarTracker), a preferred one (the tonic chord) first; with none on a bar start,
        the bar start just before the first preferred one."""
        first = (preferred or starts)[0]
        if not self.bars.bar:
            return first
        n, phase = self.bars.bar
        on_bar = [s for s in starts if (s - phase) % n == 0]
        return next((s for s in on_bar if s in preferred), on_bar[0] if on_bar else first - (first - phase) % n)

    def loop_info(self) -> tuple[int, int, int | None] | None:
        """(length, origin beat index, bar length) from the chord loop, else from the beat-pattern
        loop tracker, else the bar alone (a loop of one bar: the beat in the bar is still
        counted), else None."""
        found = self._chord_loop()
        if found:
            return found
        if self.loop.length and self.loop.length >= 4:  # shorter beat patterns are mostly held chords
            bar = self.loop.bar_length()
            if self.bars.bar and self.loop.length % self.bars.bar[0] == 0:
                bar = self.bars.bar[0]
            return self.loop.length, self.loop_origin(), bar
        if self.bars.bar:
            n, phase = self.bars.bar
            return n, phase, n
        return None

    @property
    def loop_length(self) -> int | None:
        info = self.loop_info()
        return info[0] if info else None

    def bar_length(self) -> int | None:
        info = self.loop_info()
        return info[2] if info else None

    def _loop_positions(self, cycles: int = 4) -> tuple[list[str], list[PitchClass | None]] | None:
        """Most common chord name and root at each position (from the loop tracker's start)."""
        L = self.loop.length
        if not L or len(self.timeline) < 2 * L:
            return None
        at: dict[int, Counter[str]] = {p: Counter() for p in range(L)}
        roots: dict[int, Counter[PitchClass]] = {p: Counter() for p in range(L)}
        for index, _, chord in self.timeline[-cycles * L:]:
            p = (index - self.loop.start) % L
            at[p][self.chord_name(chord)] += 1
            if chord:
                roots[p][chord.root] += 1
        names = [at[p].most_common(1)[0][0] if at[p] else "?" for p in range(L)]
        root_seq = [roots[p].most_common(1)[0][0] if roots[p] else None for p in range(L)]
        return names, root_seq

    def loop_origin(self) -> int:
        """Beat (mod loop length) shown as beat 1: a chord change on a bar's first beat, where the
        key's tonic chord starts if it does (else the loop tracker's start). Shared by the live
        display and the summary."""
        positions = self._loop_positions()
        if positions is None:
            return self.loop.start
        _, root_seq = positions
        tonic = self.key.key.tonic if self.key.key else None
        L = self.loop.length
        assert L is not None  # positions are only found with a loop length
        changes = [(self.loop.start + p) % L for p in range(L) if root_seq[p] != root_seq[p - 1]]
        tonic_starts = [(self.loop.start + p) % L for p in range(L) if root_seq[p] == tonic and root_seq[p - 1] != tonic]
        return self._bar_start(changes or [self.loop.start], tonic_starts) % L

    def display_position(self, index: int) -> tuple[int, int] | None:
        """(loop number, beat in loop), 0-based, counted from the loop's beat 1, or None."""
        info = self.loop_info()
        if not info:
            return None
        length, origin, _ = info
        rel = index - origin
        return rel // length, rel % length

    def _loop_chords(self) -> list[tuple[PitchClass, str, Chord | None, int]] | None:
        """The chord loop's last cycle from its tonic chord: [(root, the name shown most over the chord's
        beats, a chord of that name, beats)] ("?" and None when only a bass was heard); None without a
        chord loop."""
        if not self._chord_loop():
            return None
        assert self._loop_cache is not None  # a loop found is cached
        p = self._loop_cache[0]
        last = self._segments()[-p:]
        tonic = self.key.key.tonic if self.key.key else None
        k = next((i for i, s in enumerate(last) if s[0] == tonic), 0)
        chord_at: dict[int, Chord | None] = {}
        for index, _, chord in self.timeline:
            chord_at[index] = chord
        out: list[tuple[PitchClass, str, Chord | None, int]] = []
        for root, start, length in last[k:] + last[:k]:
            heard = [cast(Chord, chord_at[i]) for i in range(start, start + length)
                     if chord_at.get(i) is not None and cast(Chord, chord_at[i]).quality != " (bass)"]
            counts = Counter(self.chord_name(chord) for chord in heard)
            name = counts.most_common(1)[0][0] if counts else "?"
            out.append((root, name, next((c for c in heard if self.chord_name(c) == name), None), length))
        return out

    def loop_summary(self) -> list[tuple[str, int]] | None:
        """[(chord name, beats)] for one loop: the chord loop's last cycle from beat 1, else the
        most common chord at each position of the beat-pattern loop."""
        chords = self._loop_chords()
        if chords is not None:
            return [(name, length) for _, name, _, length in chords]
        positions = self._loop_positions()
        if positions is None:
            return None
        names, _ = positions
        assert self.loop.length is not None  # positions are only found with a loop length
        shift = (self.loop_origin() - self.loop.start) % self.loop.length
        seq = names[shift:] + names[:shift]
        runs: list[list[Any]] = []  # [name, beats]: lists, as the count grows in place
        for name in seq:
            if runs and runs[-1][0] == name:
                runs[-1][1] += 1
            else:
                runs.append([name, 1])
        return [(n, c) for n, c in runs]

    def loop_shape(self) -> str:
        """The chord loop's shape (hearsight/loop_shape.py) as one line, as band mode shows it: 'Cascade loop
        (balanced): C connector · ... — rests on Am (vi)', read from the cycle loop_summary gives (from the
        tonic chord), the numerals in the key shown once there is one. '' without a chord loop (the
        beat-pattern loop has no chords of its own to read) or when it doesn't split in four slots."""
        chords = self._loop_chords()
        if not chords:
            return ""
        tonic = PitchClass(int(self.key.choice[0])) if self.key.key and self.key.choice is not None else None
        names = {root: name for root, name, _, _ in chords}
        numerals = {root: theory.numeral(root, chord.quality, tonic, self.key.scale) if chord and tonic is not None else ""
                    for root, _, chord, _ in chords}
        return loop_shape.describe(loop_shape.shape([(root, n) for root, _, _, n in chords]), names, numerals)


class NoteEngine(Protocol):
    """What feed_live() reads from a live note model (hearsight/live_piano.py LivePianoTranscriber)."""

    def push(self, block: npt.NDArray[np.float32]) -> Sequence[NoteEvent]: ...
    @property
    def committed_time(self) -> float: ...  # stream time up to which its notes are decided


BLOCK = 320  # samples the live tools hand over at a time: 20 ms at 16 kHz


def feed_live(engine: NoteEngine, analyzer: Analyzer,
              audio: npt.NDArray[np.float32]) -> Iterator[tuple[Sequence[NoteEvent], float, list[Change]]]:
    """A recording fed as live: `audio` (at the engine's rate) handed to the engine in 20 ms blocks, and each
    block's note events to the analyzer at the stream time the engine has committed. Yields, per block, (the
    note events, that time, the analyzer's changes)."""
    for i in range(0, len(audio), BLOCK):
        events = engine.push(audio[i:i + BLOCK])
        now = engine.committed_time
        yield events, now, analyzer.update(events, now)
