"""Cadential sets: when the chords heard settle the key. Opt-in: no live tool uses it (scripts/cadential_eval.py does).

**The notion.** The chords of a key here are the seven triads of its scale, one on each scale note (modes.chords).
A set of a key's chords is *cadential* when no key of the same kind (the same scale on another tonic) holds them all
(`is_cadential`): once they have been heard, only one key of that kind is left. It is *minimal* when no chord can be
left out (`minimal_sets`). In a major key there are five minimal sets: the diminished triad on the 7th degree alone,
or one of IV and ii with one of V and iii (B° alone, or F or Dm with G or Em, in C major). Natural minor has five too,
the same chords read from the relative minor (ii° alone, or iv or VI with v or VII).
The notion is G. Mazzola's for the triads of a major key on 12 notes (*The Topos of Music*, Birkhäuser, 2002), stated
for the orbit cover of any chord type by D. Flieder, "Mathematical principles of a generalized tonal practice",
arXiv:2609.22975, Definition 5.3 (p. 51). The five sets of a major key are proved in music-conjectures,
MusicConjectures/CadentialSets.lean (`IsCadential`, `minimalCadential`, `minimalCadential_tertian_twelve`), on the key
chords of MusicConjectures/ChordVocabulary.lean (`keyChords`). Not in this repository's spec (spec/lean/): in Python
only, checked against those counts by scripts/cadential_test.py.

**Following a song** (`CadentialTracker`). As chords are recognised, keep the keys whose seven triads hold every
triad heard so far; the key is settled when the triads heard form a cadential set of one of them. A chord counts by
its triad (pitch.triad: a seventh by the triad under it, Cmaj7 as C, Bm7♭5 as B°); a chord with no third (sus, a
power chord) or an augmented one counts for nothing.

**The tolerant reading.** The strict rule fails for good on the first chord outside every key (a borrowed chord, a
minor key's major V, a recognition error): no key holds the chords heard any more. The tracker weighs each triad by
how long it was heard (beats, or seconds), and reads:
  candidates   the keys whose triads hold all but `tolerance` of the weight of the triads heard (0: the strict rule;
               None: the keys with the least weight outside them, a majority reading with no threshold)
  counted      a candidate's own triads heard for at least `min_weight` (a one-beat stray does not settle a key)
  settled      the one candidate whose counted triads are cadential for it; with several, the one with the least
               weight outside it, and none on a tie
It reads the chords heard since the start, so it follows no modulation.

**What it cannot do.** A major key and its relative minor have the same seven triads: the rule cannot tell them apart,
nor a mode from another mode of the same notes (D Dorian from C major). A minor key's V and vii° (with the leading
tone) are outside its natural minor's triads and count against it, as any chord outside the scale does.
"""

from collections.abc import Collection, Iterable
from dataclasses import dataclass, field
from functools import cache
from itertools import combinations

from hearsight import modes
from hearsight.modes import CLOCK, Chord
from hearsight.pitch import Interval, PitchClass, ScaleName, Quality, tones_of, triad, up


@cache
def key_chords(tonic: PitchClass, mode: ScaleName) -> frozenset[Chord]:
    """The seven triads of `mode` on `tonic` (C Dm Em F G Am B° for C major): MusicConjectures' `keyChords` of the
    triads in thirds, on 12 notes."""
    return frozenset(modes.chords_on(tonic, mode))


def holding(heard: Collection[Chord], mode: ScaleName) -> list[PitchClass]:
    """The tonics whose key of `mode` holds every triad heard (all twelve when none is heard)."""
    return [t for t in map(PitchClass, range(CLOCK)) if set(heard) <= key_chords(t, mode)]


def is_cadential(heard: Collection[Chord], tonic: PitchClass, mode: ScaleName) -> bool:
    """Whether the triads heard are a cadential set of the key of `mode` on `tonic`: all of them are its chords,
    and every key of `mode` that holds them has the same chords (MusicConjectures' `IsCadential`)."""
    own = key_chords(tonic, mode)
    return set(heard) <= own and all(key_chords(t, mode) == own for t in holding(heard, mode))


def minimal_sets(mode: ScaleName) -> list[frozenset[int]]:
    """The minimal cadential sets of a key of `mode`, as the scale degrees of their roots (0 the tonic, 6 the 7th
    note): cadential, and none of their chords can be left out (MusicConjectures' `minimalCadential`). For major,
    {6}, {1, 2}, {1, 4}, {2, 3}, {3, 4}: smallest first, then in order."""
    on = modes.chords_on(PitchClass(0), mode)
    found = [frozenset(s) for n in range(1, len(on) + 1) for s in combinations(range(len(on)), n)
             if is_cadential([on[i] for i in s], PitchClass(0), mode)]
    return [s for s in found if not any(is_cadential([on[i] for i in s - {j}], PitchClass(0), mode) for j in s)]


def triad_of(root: PitchClass, quality: Quality | str) -> Chord | None:
    """The triad a chord counts as: its root and the kind its third and fifth make (pitch.triad), so a 7th, 6th or
    extended chord as the triad under it, a diminished 7th or half-diminished chord as diminished. None for a chord
    with no third (sus2, sus4, a power chord), an augmented one, and a quality not known."""
    tones = tones_of(quality)
    kind = triad(tones) if tones is not None else None
    return (root, kind) if kind is not None and kind != "aug" else None


@dataclass
class Reading:
    """What the tracker reads after a chord."""
    candidates: list[PitchClass]  # tonics whose key holds all but `tolerance` of the weight heard
    settled: PitchClass | None    # the key settled, or None


@dataclass
class CadentialTracker:
    """The key of `mode` that the triads heard settle, chord by chord (see the module's docstring).

    tolerance   the share of the weight heard that may fall outside a candidate key (0: the strict rule; None: the
                keys with the least weight outside are the candidates)
    min_weight  the weight a triad needs to count towards a cadential set (0: once heard)
    """
    mode: ScaleName = modes.MAJOR
    tolerance: float | None = 0.0
    min_weight: float = 0.0
    weights: dict[Chord, float] = field(default_factory=dict)
    ignored: float = 0.0  # weight of the chords that count as no triad

    def add(self, chord: Chord | None, weight: float = 1.0) -> Reading:
        """One chord heard (None: a chord that is no triad, or no chord), held for `weight`; what is read now."""
        if chord is None:
            self.ignored += weight
        else:
            self.weights[chord] = self.weights.get(chord, 0.0) + weight
        return self.read()

    def outside(self, tonic: PitchClass) -> float:
        """The weight of the triads heard that the key on `tonic` does not hold."""
        own = key_chords(tonic, self.mode)
        return sum(w for c, w in self.weights.items() if c not in own)

    def read(self) -> Reading:
        total = sum(self.weights.values())
        if not total:
            return Reading([], None)
        tonics = list(map(PitchClass, range(CLOCK)))
        allowed = min(map(self.outside, tonics)) if self.tolerance is None else self.tolerance * total
        candidates = [t for t in tonics if self.outside(t) <= allowed + 1e-9]
        cadential = [t for t in candidates
                     if is_cadential([c for c, w in self.weights.items()
                                      if c in key_chords(t, self.mode) and w >= self.min_weight], t, self.mode)]
        cadential.sort(key=self.outside)
        if len(cadential) > 1 and self.outside(cadential[0]) == self.outside(cadential[1]):
            return Reading(candidates, None)
        return Reading(candidates, cadential[0] if cadential else None)

    def weight_of(self, chord: Chord) -> float:
        return self.weights.get(chord, 0.0)


def follow(chords: Iterable[tuple[float, Chord | None, float]], mode: ScaleName = modes.MAJOR, tolerance: float | None = 0.0,
           min_weight: float = 0.0) -> tuple[float | None, PitchClass | None, PitchClass | None, CadentialTracker]:
    """Run a tracker over (time, triad or None, weight) in order: (time it first settles or None, the key it
    settles first, the key settled after the last chord, the tracker)."""
    tracker = CadentialTracker(mode, tolerance, min_weight)
    first_t: float | None = None
    first: PitchClass | None = None
    last: PitchClass | None = None
    for t, chord, weight in chords:
        last = tracker.add(chord, weight).settled
        if last is not None and first_t is None:
            first_t, first = t, last
    return first_t, first, last, tracker


# The relative minor's tonic, a major sixth above the major key's: the same seven triads (modes.chords)
RELATIVE_MINOR = Interval(9)


def major_or_minor(tracker: CadentialTracker, tonic: PitchClass) -> bool:
    """Not part of the rule, which cannot tell them apart: whether to read the major key on `tonic` (of a tracker
    of major) as its relative minor, the one whose tonic triad was heard longer (major on a tie). True: minor."""
    minor = up(tonic, RELATIVE_MINOR)
    return tracker.weight_of((minor, "min")) > tracker.weight_of((tonic, "maj"))
