"""The key as a path through keys: where a song changes key, and which chords are borrowed or likely misheard.
Opt-in: no live tool uses it (scripts/keypath_eval.py and scripts/keypath_test.py do).

**The path.** Each chord heard is read in each of the 24 major and minor keys, and gets a tag there (`tag`):
  in key      one of the key's seven triads (natural minor for a minor key), a seventh or extended chord counting by
              the triad under it (cadential.triad_of)
  borrowed    from another mode on the same home note (modes.borrowing: in C major B♭ from Mixolydian, Fm and A♭
              from minor), a minor key's major V or vii° (from harmonic minor), or a secondary dominant: a major
              triad a fifth above one of the key's major or minor triads other than the tonic (D or D7 before G in C)
  suspect     none of those, but one flip away from one of the key's triads (P, L or R: hearsight/triads.py), or the
              key's triad on the same root with the other third: the chord a recognition error most likely made
  outside     none of those
Each tag has a cost (`Costs`), times the weight of the chord (the square root of its beats: a long chord counts more,
not in proportion), and the key's tonic triad has a small reward. Changing key between two chords costs `change`,
plus `move` for each place the key's seven notes move on the line of fifths (modes.key_move: 0 for the relative key,
1 for the dominant, 3 for the parallel). The path is the one of least total cost (the Viterbi algorithm), the way a
hidden Markov model over keys is read: D. Temperley, *Music and Probability*, MIT Press, 2007, ch. 4 (key finding);
C. Raphael and J. Stoddard, "Functional harmonic analysis using probabilistic models", *Computer Music Journal*
28(3), 2004, pp. 45-52. The costs are this program's, set by hand (`Costs`), not fitted from data.

**A change of key must be settled.** After the path is found, a stretch in one key that is not the whole song must
hold a cadential set of that key among its in-key triads: the triads that no other key of the same scale holds all
of (cadential.is_cadential; D. Flieder, "Mathematical principles of a generalized tonal practice", arXiv:2609.22975,
Definition 5.3, p. 51). In a major key: vii° alone, or one of IV and ii with one of V and iii. A stretch without one
is given to the neighbouring key that costs less over it, until every stretch holds one (`settle`). This keeps a run
of borrowed chords from being read as a change of key.

**Pivots.** The chords just before a change that are in key in both keys (at most `PIVOTS`) are tagged `pivot`
(Flieder §5.3, pp. 50-54: pivot chords, the chords two keys share).

**Repetition** (`Costs.repeats`, off by default). A chord a song means comes back with its section; a recognition
error seldom does. With it, a chord tagged borrowed or secondary that is one flip from a triad of the key and never
comes back between the same two chords (`repeated`) is tagged suspect instead. Study mode only.

**Live.** `follow` gives each chord the key read once `lag` beats after its start have been heard: the path of least
cost over the chords heard by then, read back to that chord. No chord after that point is used. The home among the
same seven notes is kept once shown, unless `rethink` lets the stretch heard so far overturn it (`votes`).

**Harmonic minor keys** (`Costs.harmonic`, off by default). With it the path also reads the 24 keys of harmonic minor
and of its fifth mode, Phrygian dominant (A harmonic minor, E Phrygian dominant: scales.SCALES), whose triads hold the
major V and vii° as their own; natural minor's chords are borrowed there (from minor, or from Phrygian). Such a
stretch is settled when no major or harmonic minor key with other notes holds all its in-key triads (music-conjectures
SettlingKeys.lean, after Flieder's Definition 5.3 on major and harmonic minor keys: E, or G♯° alone, settles A
harmonic minor against C major), and its home is chosen between the two modes by `votes`.

**Limits.** A major key and its relative minor have the same triads: only the tonic triad's reward and the minor key's
V tell them apart. Modes are read as the major or minor key of their third (Dorian as minor, Mixolydian as major),
their own chords then tagged borrowed. Chords with no third (sus, power chords) and augmented ones count only by
whether their notes are in the key's scale. A fact of the 12-note note clock: the seven-note keys and their triads.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from functools import cache
from math import sqrt

import numpy as np
import numpy.typing as npt
from typing import Literal, cast

from hearsight import cadential, chordname, modes, scales, triads, waiting
from hearsight.modes import CLOCK, Chord
from hearsight.pitch import FIFTH, MINOR_THIRD, SHARP_NAMES, Interval, PitchClass, ScaleName, between, tones_of, up

Tag = Literal["in key", "borrowed", "secondary", "pivot", "suspect", "outside", "no triad"]
PIVOTS = 2  # at most this many chords before a change are tagged pivot
_TRIAD_QUALITY = {"maj": "", "min": "m", "dim": "dim", "aug": "aug", "sus": "sus4", "5": "5"}


@dataclass(frozen=True)
class Place:
    """A key: a home note and one of the seven modes of the major scale on it (modes.BRIGHTNESS)."""
    tonic: PitchClass
    mode: ScaleName

    @property
    def minor(self) -> bool:
        """Whether the mode has the minor third over its home note (Dorian, Phrygian, minor, Locrian, harmonic minor)."""
        return MINOR_THIRD_ABOVE in steps(self.mode)

    def name(self) -> str:
        return f"{SHARP_NAMES[self.tonic]} {self.mode}"


MINOR_THIRD_ABOVE = MINOR_THIRD
# harmonic minor and its fifth mode (`Costs.harmonic`); natural minor and Phrygian are their seven notes but one
HARMONIC: tuple[ScaleName, ...] = ("harmonic minor", "Phrygian dominant")
NATURAL: dict[ScaleName, ScaleName] = {"harmonic minor": modes.MINOR, "Phrygian dominant": "Phrygian"}
# the 84 keys of the seven modes first (their indices do not depend on `Costs.harmonic`), then the 24 harmonic ones
KEYS: tuple[Place, ...] = (tuple(Place(PitchClass(t), m) for t in range(CLOCK) for m in modes.BRIGHTNESS)
                           + tuple(Place(PitchClass(t), m) for t in range(CLOCK) for m in HARMONIC))
DIATONIC = len(KEYS) - CLOCK * len(HARMONIC)


@cache
def steps(mode: ScaleName) -> tuple[Interval, ...]:
    """The mode's seven distances above its home note (modes.steps; harmonic minor's from scales.SCALES)."""
    return tuple(scales.SCALES[mode][0]) if mode in HARMONIC else tuple(modes.steps(mode))


@cache
def degree_triads(key: Place) -> tuple[tuple[PitchClass, str], ...]:
    """The key's triads on its seven degrees in order, the tonic first (modes.chords_on, or stacked in thirds on the
    harmonic scales: an augmented one has kind "aug", which no heard triad has: cadential.triad_of)."""
    if key.mode not in HARMONIC:
        return modes.chords_on(key.tonic, key.mode)
    st = steps(key.mode)
    kinds = {(4, 7): "maj", (3, 7): "min", (3, 6): "dim", (4, 8): "aug"}
    out = []
    for i in range(len(st)):
        third, fifth = (between(up(key.tonic, st[i]), up(key.tonic, st[(i + j) % len(st)])) for j in (2, 4))
        out.append((up(key.tonic, st[i]), kinds[(int(third), int(fifth))]))
    return tuple(out)


@cache
def parent(key: Place) -> PitchClass:
    """The major scale's home note whose notes the key's seven notes are, or, for a harmonic key, its natural minor's
    (C for A harmonic minor and E Phrygian dominant): where its notes sit on the line of fifths, near enough."""
    return modes.parent(key.tonic, NATURAL.get(key.mode, key.mode))


@dataclass(frozen=True)
class Heard:
    """A chord as heard: its triad (None for a chord with no third, or an augmented one), its notes, its length, and
    whether it opens a section (when sections are known: study mode), and the metrical strength of its start (0 off
    the bar line, 1 on a bar line, 2 on the first bar of a pair, 3 on the first bar of a 4-bar group; when bars are
    known)."""
    triad: Chord | None
    notes: frozenset[PitchClass]
    beats: float = 1.0
    name: str = ""
    opens: bool = False
    strength: int = 0
    tune: tuple[tuple[PitchClass, float], ...] = ()   # the melody's notes heard over the chord: (note, how long)
    sure: float = 1.0      # how sure the beats and bar lines at its start are (0-1; 1 where beats are annotated)
    unsure: bool = False   # its third is unsure: the same root is heard both major and minor (`unsure_thirds`)


def heard(name: str, beats: float = 1.0) -> Heard | None:
    """A chord name ('Am7', 'Bbmaj7/D', 'C#m7b5', 'Gsus4') as heard; None for no chord or a name not read."""
    c = chordname.read(name)
    if c is None:
        return None
    tones = tones_of(c.plain) or tones_of(_TRIAD_QUALITY.get(c.kind, ""))
    if tones is None:
        return None
    quality = c.plain if tones_of(c.plain) is not None else _TRIAD_QUALITY.get(c.kind, "")
    return Heard(cadential.triad_of(c.root, quality), frozenset(up(c.root, i) for i in tones), beats, name)


def _harte_triad(quality: str) -> str:
    """The triad a Harte quality ('min7', 'hdim7', 'maj(9)', 'sus4(b7)') is built on, as one of our qualities."""
    q = quality.split("(")[0]
    if q.startswith(("hdim", "dim")):
        return "dim"
    if q.startswith("aug"):
        return "aug"
    if q.startswith("sus"):
        return "sus4" if "4" in q else "sus2"
    if q.startswith("min"):
        return "m"
    return "5" if q in ("5", "1") else ""


def heard_label(label: str, beats: float = 1.0) -> Heard | None:
    """A chord in the notation of the chord models and of mir_eval ('C#:min7', 'G:maj/3', 'F'; Harte et al., ISMIR
    2005) as heard; None for no chord ('N', 'X')."""
    c = chordname.read_label(label)
    if c is None:
        return None
    tones = chordname.LABEL_TONES.get(c.quality)
    base = _harte_triad(c.quality)
    if tones is None:
        tones = tones_of(base)
    if tones is None:
        return None
    return Heard(cadential.triad_of(c.root, base), frozenset(up(c.root, i) for i in tones), beats, label)


@dataclass(frozen=True)
class Costs:
    """The cost of each tag per unit of weight, of a change of key, and the rewards and priors of a key."""
    borrowed: float = 1.5
    secondary: float = 1.5
    dominant: float = 0.5        # a minor or Dorian key's major V and vii° (from harmonic minor): expected there
    suspect: float = 3.0
    outside: float = 4.0
    no_triad_out: float = 1.0    # a chord with no third whose notes leave the key's scale
    tonic: float = 0.5           # reward for the key's tonic triad
    first: float = 3.0           # reward, once, when the first chord is the key's tonic triad
    cadence: float = 0.0         # reward when the key's tonic triad follows the major triad a fifth above it (V-I)
    change: float = 14.0
    home_prior: float = 0.3      # how much the mode priors count in `home`
    section: float = 0.0         # vote in `home` for each section that opens on the mode's tonic triad (Heard.opens)
    arrival: float = 0.0         # vote in `home` for each arrival on the tonic triad, on a strong place (Heard.strength
                                 # 2 or more), from the major triad a fifth above, a fourth above (IV or iv) or a step
                                 # below (♭VII)
    arrival_level: int = 2       # the least Heard.strength an arrival needs (1: any bar line, 2: the first of two bars)
    arrival_step: float = 1.0    # 0: an arrival from ♭VII (♭VII-i, ♭VII-I) is not counted
    resolve: float = 0.0         # in `home`, times waiting.home_score of the stretch read as a loop (round it, the last
                                 # chord back to the first: what settles into what in each mode; Locrian left out)
    melody: float = 0.0          # in `home`, times the stretch's total weight and the share of the melody's time
                                 # (Heard.tune) on the mode's home note
    ending: float = 0.0          # in `home`, a vote when the stretch ends on the triad of V, IV or iv of the mode's
                                 # home (the chord that leads back to it)
    ending_open: float = 0.0     # 1: `ending` only counts when the stretch does not open on the tonic triad (so it
                                 # adds nothing to `cycle`'s last-to-first step)
    leading: float = 0.0         # in `home`, a minor home's major V and vii° (`raised_seventh`) count this
                                 # times their weight for it: they settle A minor against C major (D. Flieder,
                                 # arXiv:2609.22975, Def. 5.3 p. 51, on major and harmonic minor keys; music-conjectures
                                 # SettlingKeys.lean: E or G♯° alone settles A minor against C major)
    harmonic: float = 0.0        # 1: the path also reads the keys of harmonic minor and Phrygian dominant (module's
                                 # docstring), at these priors per unit of weight (like `prior`)
    harmonic_prior: float = 0.1
    phrygian_dominant_prior: float = 0.1
    arrival_gate: float = 0.0    # > 0: no `arrival` or `cycle` votes in a stretch whose mean Heard.sure is below this
    third_unsure: float = 0.0    # > 0: a root heard major and minor, each at least this share of its beats, counts as
                                 # its root and fifth only (`unsure_thirds`): the other chords choose the mode
    cycle: float = 0.0           # in `home`, the stretch read as a loop (its last chord followed by its first): for each
                                 # step onto the tonic triad from a chord that leads to it (as in `arrival`, ♭VII by
                                 # `arrival_step`), this times the weight of the place it lands on (`cycle_bar`)
    cycle_norm: float = 0.0      # 1: the steps inside the stretch count on average (divided by their number), the
                                 # step from the last chord back to the first in full
    cycle_bar: float = 0.0       # 0: that weight is Heard.strength (0 to 3); 1: 1 on any bar line, else 0; 2: always 1
    metre: float = 0.0           # in `home`, the tonic triad's beats count (1 + metre x Heard.strength) times
    repeats: float = 0.0         # 1: a borrowed chord that never comes back in the same place is suspect (`tags`)
    rehome: float = 1.0          # 1: choose each stretch's mode by `home` after the path (0: the path's own)
    move: float = 0.5
    # per unit of weight, by mode: how much rarer than major and minor a home in that mode is taken to be
    prior: tuple[tuple[ScaleName, float], ...] = (("major", 0.0), ("minor", 0.0), ("Dorian", 0.1), ("Mixolydian", 0.1),
                                                  ("Lydian", 1.0), ("Phrygian", 0.2), ("Locrian", 0.4))


@cache
def mode_prior(mode: ScaleName, costs: Costs) -> float:
    """The mode's prior per unit of weight (`Costs.prior`, `harmonic_prior`, `phrygian_dominant_prior`)."""
    if mode == "harmonic minor":
        return costs.harmonic_prior
    if mode == "Phrygian dominant":
        return costs.phrygian_dominant_prior
    return dict(costs.prior)[mode]


@cache
def own_triads(key: Place) -> frozenset[Chord]:
    """The key's seven triads."""
    if key.mode in HARMONIC:   # its augmented triad left out: no triad heard is one (cadential.triad_of)
        return frozenset(cast(Chord, c) for c in degree_triads(key) if c[1] != "aug")
    return cadential.key_chords(key.tonic, key.mode)


@cache
def scale(key: Place) -> frozenset[PitchClass]:
    return frozenset(up(key.tonic, d) for d in steps(key.mode))


@cache
def tonic_triad(key: Place) -> Chord:
    return cast(Chord, degree_triads(key)[0])


@cache
def raised_seventh(key: Place) -> frozenset[Chord]:
    """A minor or Dorian key's major V and diminished vii° (harmonic minor's), else none."""
    if key.mode not in (modes.MINOR, "Dorian"):
        return frozenset()
    return frozenset((up(key.tonic, d), kind) for d, kind in modes.RAISED_SEVENTH)


@cache
def borrowed_from(chord: Chord, key: Place) -> str | None:
    """The scale the chord is borrowed from in `key`, or None when it is not borrowed (in key, or neither)."""
    if chord in own_triads(key):
        return None
    if chord in raised_seventh(key):
        return "harmonic minor"
    if key.mode in HARMONIC:
        return NATURAL[key.mode] if chord in own_triads(Place(key.tonic, NATURAL[key.mode])) else None
    b = modes.borrowing(chord, key.tonic, key.mode)
    if b:
        return modes.BRIGHTNESS[modes.BRIGHTNESS.index(key.mode) + b]
    return None


@cache
def secondary_of(chord: Chord, key: Place) -> Chord | None:
    """The key's triad the chord is the dominant of (a major triad a fifth above it), when it is not the tonic."""
    root, kind = chord
    if kind != "maj":
        return None
    for target in own_triads(key):
        if target[1] != "dim" and target != tonic_triad(key) and between(target[0], root) == FIFTH:
            return target
    return None


@cache
def meant(chord: Chord, key: Place) -> Chord | None:
    """The key's triad one flip (P, L, R) from the chord, or on its root with the other third: what it was likely
    meant to be. The tonic first, then the key's order of degrees."""
    if chord[1] == "dim":
        near = [(chord[0], "min")]
    else:
        t = triads.Triad(chord[0], chord[1] == "maj")
        near = [(n.root, "maj" if n.major else "min") for n in (triads.P(t), triads.L(t), triads.R(t))]
    hits = [cast(Chord, c) for c in degree_triads(key) if c in near]
    return hits[0] if hits else None


def tag(h: Heard, key: Place) -> Tag:
    """The chord's tag in `key` (the module's docstring), but pivot, which depends on the path."""
    if h.triad is None:
        return "no triad"
    if h.triad in own_triads(key):
        return "in key"
    if borrowed_from(h.triad, key):
        return "borrowed"
    if secondary_of(h.triad, key):
        return "secondary"
    if meant(h.triad, key):
        return "suspect"
    return "outside"


def cost(h: Heard, key: Place, costs: Costs, prev: Heard | None = None) -> float:
    """The chord's cost in `key`: its tag's, less the tonic's reward (and the cadence's, after the previous chord
    `prev`), plus the mode's prior, times its weight."""
    w = sqrt(max(h.beats, 0.25))
    prior = mode_prior(key.mode, costs)
    if h.unsure and h.triad is not None:
        root = h.triad[0]
        fit = 0.0 if {root, up(root, FIFTH)} <= scale(key) else costs.no_triad_out
        return (fit - (costs.tonic if root == key.tonic else 0.0) + prior) * w
    t = tag(h, key)
    if t == "no triad":
        return ((0.0 if h.notes <= scale(key) else costs.no_triad_out) + prior) * w
    if h.triad in raised_seventh(key):
        base = costs.dominant
    else:
        base = {"in key": 0.0, "borrowed": costs.borrowed, "secondary": costs.secondary, "suspect": costs.suspect,
                "outside": costs.outside}[t]
    reward = 0.0
    if h.triad == tonic_triad(key):
        reward = costs.tonic
        if prev is not None and prev.triad == (up(key.tonic, FIFTH), "maj"):
            reward += costs.cadence
    return (base - reward + prior) * w


@cache
def _move(a: Place, b: Place) -> int:
    """How many places the seven notes move on the line of fifths (modes.key_move, by the major scales)."""
    pa, pb = parent(a), parent(b)
    return abs(modes.key_move(pa, False, pb, False))


def change_cost(a: Place, b: Place, costs: Costs) -> float:
    return 0.0 if a == b else costs.change + costs.move * _move(a, b)


@cache
def _changes(costs: Costs) -> npt.NDArray[np.float64]:
    return np.array([[change_cost(a, b, costs) for b in KEYS] for a in KEYS])


@dataclass
class Forward:
    """The Viterbi forward pass, chord by chord: the best cost of ending each chord in each key, and where it came
    from. Kept so a live reader can read back from any point."""
    costs: Costs = field(default_factory=Costs)
    best: list[npt.NDArray[np.float64]] = field(default_factory=list)
    back: list[npt.NDArray[np.intp]] = field(default_factory=list)
    chords: list[Heard] = field(default_factory=list)

    def add(self, h: Heard) -> None:
        prev = self.chords[-1] if self.chords else None
        here = np.array([cost(h, k, self.costs, prev) if i < DIATONIC or self.costs.harmonic else np.inf
                         for i, k in enumerate(KEYS)])
        if not self.best:
            first = np.array([self.costs.first if rests(h, tonic_triad(k)) else 0.0 for k in KEYS])
            self.best.append(here - first)
            self.back.append(np.arange(len(KEYS)))
        else:
            total = self.best[-1][:, None] + _changes(self.costs)
            back = np.argmin(total, axis=0)
            self.best.append(total[back, np.arange(len(KEYS))] + here)
            self.back.append(back)
        self.chords.append(h)

    def path(self, upto: int | None = None) -> list[int]:
        """The keys (indices in KEYS) of the least-cost path over chords 0..upto (all by default)."""
        n = len(self.best) if upto is None else upto + 1
        if n == 0:
            return []
        k = int(np.argmin(self.best[n - 1]))
        out = [k]
        for i in range(n - 1, 0, -1):
            k = int(self.back[i][k])
            out.append(k)
        return out[::-1]


def segments(path: Sequence[int]) -> list[tuple[int, int]]:
    """The stretches of one key: [(first chord, last chord + 1)]."""
    out: list[tuple[int, int]] = []
    for i, k in enumerate(path):
        if out and path[out[-1][0]] == k:
            out[-1] = (out[-1][0], i + 1)
        else:
            out.append((i, i + 1))
    return out


def is_settled(chords: Sequence[Heard], key: Place) -> bool:
    """Whether the chords hold a cadential set of `key` among their in-key triads (cadential.is_cadential, read on
    the major scale with the key's notes: a minor key's triads are its relative major's; a harmonic key's against
    the major and harmonic minor keys, module's docstring)."""
    if key.mode in HARMONIC:
        # by notes: an augmented triad is the same chord on any of its notes
        heard = {_notes(h.triad) for h in chords if h.triad is not None and h.triad in degree_triads(key)}
        return bool(heard) and not any(heard <= {_notes(t) for t in degree_triads(k)} for k in _SETTLING
                                       if scale(k) != scale(key))
    own = {h.triad for h in chords if h.triad is not None and h.triad in own_triads(key)}
    return cadential.is_cadential(own, modes.parent(key.tonic, key.mode), modes.MAJOR)


_SHAPE = {"maj": (4, 7), "min": (3, 7), "dim": (3, 6), "aug": (4, 8)}


def _notes(chord: tuple[PitchClass, str]) -> frozenset[PitchClass]:
    return frozenset([chord[0]] + [up(chord[0], Interval(d)) for d in _SHAPE[chord[1]]])


# the keys a harmonic key's stretch is settled against: the 12 major and 12 harmonic minor keys (SettlingKeys.lean)
_SETTLING = tuple(Place(PitchClass(t), m) for t in range(CLOCK) for m in (modes.MAJOR, "harmonic minor"))


def settle(chords: Sequence[Heard], path: Sequence[int], costs: Costs) -> list[int]:
    """The path with every stretch that is not settled (`is_settled`) given to a neighbour (module's docstring)."""
    p = list(path)
    while True:
        segs = segments(p)
        if len(segs) < 2:
            return p
        failing = [s for s in segs if not is_settled(chords[s[0]:s[1]], KEYS[p[s[0]]])]
        if not failing:
            return p
        a, b = min(failing, key=lambda s: s[1] - s[0])  # the shortest first
        options = ([p[a - 1]] if a > 0 else []) + ([p[b]] if b < len(p) else [])
        k = min(options, key=lambda k: sum(cost(h, KEYS[k], costs, chords[i - 1] if i else None)
                                           for i, h in zip(range(a, b), chords[a:b], strict=True)))
        p[a:b] = [k] * (b - a)


# keypath's mode names as waiting.py's (waiting has no Locrian)
WAITING_MODE: dict[ScaleName, waiting.Mode] = {"Lydian": "lydian", "major": "major", "Mixolydian": "mixolydian",
                                              "Dorian": "dorian", "minor": "minor", "Phrygian": "phrygian"}


def as_loop(chords: Sequence[Heard]) -> list[waiting.Chord]:
    """The chords with a triad as waiting.py's chords, a chord held over several entries taken once. Note names and
    half steps above the root: depends on there being 12 notes (waiting.chord_of)."""
    out: list[waiting.Chord] = []
    for h in chords:
        if h.triad is None:
            continue
        c = waiting.chord_of(SHARP_NAMES[h.triad[0]], [int(between(h.triad[0], n)) for n in h.notes])
        if c is not None and (not out or out[-1] != c):
            out.append(c)
    return out


def resolve_score(loop: list[waiting.Chord], p: Place) -> float | None:
    """waiting.home_score of a loop in the key `p` (pop steps counted), None for Locrian or an empty loop."""
    m = WAITING_MODE.get(p.mode)
    if m is None or not loop:
        return None
    key = waiting.Key(waiting.place_of_name(SHARP_NAMES[p.tonic]), m)
    return waiting.home_score(loop, key, waiting.CLOCKS[12], pop=True)


def rests(h: Heard, t: Chord) -> bool:
    """Whether the chord is the tonic triad `t`: its triad, or its root when its third is unsure (Heard.unsure)."""
    return h.triad == t or (h.unsure and h.triad is not None and h.triad[0] == t[0])


# Model habit (band mode's chord model): the share used for band mode's heard chords in the whole-song reading
# (keypath_eval --source band, path). Not live (early shares swing) and not for labelled charts (jazz and classical
# really mix I and i). Measured 2026-12-17, PLAN.md.
BAND_THIRD_UNSURE = 0.35
# Model habit (Beat This!, band mode's beats): its beat grid drifts and its bars come and go in places, and the
# arrivals on strong places are then guesses: band mode's chords read with no `arrival` or `cycle` votes in a stretch
# whose beats are unsure (Costs.arrival_gate; Heard.sure from keypath_eval.beat_sureness), whole song and live.
# Measured 2026-12-17, PLAN.md.
BAND_ARRIVAL_GATE = 0.5


def unsure_thirds(chords: Sequence[Heard], share: float, causal: bool = False) -> list[Heard]:
    """The chords with Heard.unsure set on each major or minor triad whose root is heard both major and minor, each
    at least `share` of that root's major and minor beats: over the whole song, or (`causal`, live) over the chords
    heard up to and including each one. A chord recogniser that mishears the third leaves the home's quality to the
    other chords. Model habit (band mode's chord model: a minor home chord heard major half the time)."""
    if share <= 0:
        return list(chords)
    beats: dict[tuple[PitchClass, str], float] = {}
    out: list[Heard] = []

    def mixed(root: PitchClass) -> bool:
        a, b = beats.get((root, "maj"), 0.0), beats.get((root, "min"), 0.0)
        return a + b > 0 and min(a, b) >= share * (a + b)
    if not causal:
        for h in chords:
            if h.triad is not None and h.triad[1] in ("maj", "min"):
                beats[h.triad] = beats.get(h.triad, 0.0) + h.beats
    for h in chords:
        if h.triad is None or h.triad[1] not in ("maj", "min"):
            out.append(h)
            continue
        if causal:
            beats[h.triad] = beats.get(h.triad, 0.0) + h.beats
        out.append(replace(h, unsure=True) if mixed(h.triad[0]) else h)
    return out


def votes(chords: Sequence[Heard], key: Place, costs: Costs, opens: bool = True) -> dict[Place, float]:
    """For each mode with `key`'s seven notes, how much the chords rest on its tonic triad: its beats (square root
    weight, as `cost`), `costs.first` more when the song opens on it (`opens`: the stretch is the song's first),
    `costs.cadence` more for each arrival on it from the major triad a fifth above, `costs.section` more for each
    section that opens on it (Heard.opens), less the mode's prior (times the chords' total weight). With `costs.metre`, a
    chord's weight grows with the metrical strength of its start (Heard.strength)."""
    notes = scale(key)
    total = sum(sqrt(max(h.beats, 0.25)) * (1 + costs.metre * h.strength) for h in chords)
    loop = as_loop(chords) if costs.resolve else []
    sung = [(n, d) for h in chords for n, d in h.tune if d > 0] if costs.melody else []
    family = [p for p in KEYS if scale(p) == notes]
    rs = {p: resolve_score(loop, p) for p in family} if costs.resolve else {}
    floor = min((x for x in rs.values() if x is not None), default=0.0)

    def vote(p: Place) -> float:
        t = tonic_triad(p)
        v = sum(sqrt(max(h.beats, 0.25)) * (1 + costs.metre * h.strength) for h in chords if rests(h, t))
        v += costs.first if opens and chords and rests(chords[0], t) else 0.0
        v += costs.section * sum(1 for h in chords if h.opens and rests(h, t))
        gated = costs.arrival_gate > 0 and bool(chords) and sum(h.sure for h in chords) / len(chords) < costs.arrival_gate
        if (costs.arrival or costs.cycle) and not gated:
            fifth = up(p.tonic, FIFTH)
            down = between(fifth, p.tonic)   # a fifth down (a fourth up)
            fourth = up(p.tonic, down)
            step = up(fourth, down)          # ♭VII: two fifths down
            leads = {(fifth, "maj"), (fourth, "maj"), (fourth, "min")} | ({(step, "maj")} if costs.arrival_step else set())
            v += costs.arrival * sum(1 for a, b in zip(chords, chords[1:])
                                     if rests(b, t) and b.strength >= costs.arrival_level and a.triad in leads)
            # the cyclic reading (music-conjectures LoopHome.lean: the same votes wherever the loop is cut)
            steps = [(1 if costs.cycle_bar >= 2 else min(b.strength, 1) if costs.cycle_bar else b.strength)
                     if rests(b, t) and a.triad in leads else 0
                     for a, b in zip(chords, list(chords[1:]) + list(chords[:1]))]
            inner = sum(steps[:-1]) / max(len(steps) - 1, 1) if costs.cycle_norm else sum(steps[:-1])
            v += costs.cycle * (inner + steps[-1]) if steps else 0.0
        if costs.leading:
            v += costs.leading * sum(sqrt(max(h.beats, 0.25)) for h in chords if h.triad in raised_seventh(p) and p.mode == modes.MINOR)
        v += costs.cadence * sum(1 for a, b in zip(chords, chords[1:]) if rests(b, t) and a.triad == (up(p.tonic, FIFTH), "maj"))
        if costs.melody and sung:
            v += costs.melody * total * sum(d for n, d in sung if n == p.tonic) / sum(d for _, d in sung)
        if costs.ending and chords and not rests(chords[-1], t) and not (costs.ending_open and rests(chords[0], t)):
            fifth = up(p.tonic, FIFTH)
            fourth = up(p.tonic, between(fifth, p.tonic))
            if chords[-1].triad in {(fifth, "maj"), (fourth, "maj"), (fourth, "min")}:
                v += costs.ending
        if costs.resolve:
            r = rs[p]
            v += costs.resolve * total * ((floor if r is None else r) - floor) / len(loop)
        return v - costs.home_prior * mode_prior(p.mode, costs) * total
    return {p: vote(p) for p in family}


def home(chords: Sequence[Heard], key: Place, costs: Costs, opens: bool = True) -> Place:
    """Among the modes with `key`'s seven notes, the one with the most `votes`; `key` itself on a tie."""
    v = votes(chords, key, costs, opens)
    return max(v, key=lambda p: (v[p], p == key))


def rehome(chords: Sequence[Heard], path: Sequence[int], costs: Costs) -> list[int]:
    """The path with each stretch's mode chosen by `home`."""
    p = list(path)
    for a, b in segments(path):
        p[a:b] = [KEYS.index(home(chords[a:b], KEYS[path[a]], costs, a == 0))] * (b - a)
    return p


@dataclass(frozen=True)
class Stretch:
    """A stretch of one key in a reading: chords first..last-1, and the homes with its seven notes the listener may
    choose from, likeliest first (`votes`), each with the chords' tags read from it."""
    first: int
    last: int
    homes: list[tuple[Place, float, list[Tag]]]


def candidates(chords: Sequence[Heard], path: Sequence[int], costs: Costs | None = None, most: int = 3) -> list[Stretch]:
    """For each stretch of the path (`segments`), at most `most` homes among the modes with its seven notes, by
    `votes`, with the tags of the whole reading when that stretch takes that home: the model proposes, the listener
    picks the one that feels at home by ear."""
    costs = costs or Costs()
    chords = unsure_thirds(chords, costs.third_unsure)
    out: list[Stretch] = []
    for a, b in segments(path):
        v = votes(chords[a:b], KEYS[path[a]], costs, a == 0)
        best = sorted(v, key=lambda p: (-v[p], KEYS.index(p)))[:most]
        homes = []
        for p in best:
            q = list(path)
            q[a:b] = [KEYS.index(p)] * (b - a)
            homes.append((p, v[p], tags(chords, q, bool(costs.repeats))[a:b]))
        out.append(Stretch(a, b, homes))
    return out


def repeated(chords: Sequence[Heard], i: int) -> bool:
    """Whether chord i comes back between the same two chords elsewhere in `chords` (its triad, the one before and the
    one after): a chord a song means comes back with its section, a recognition error seldom does."""
    def at(j: int) -> Chord | None:
        return chords[j].triad if 0 <= j < len(chords) else None
    here = (at(i - 1), at(i), at(i + 1))
    return any((at(j - 1), at(j), at(j + 1)) == here for j in range(len(chords)) if j != i)


def tags(chords: Sequence[Heard], path: Sequence[int], repeats: bool = False) -> list[Tag]:
    """Each chord's tag in the key the path gives it, with the pivots before each change. With `repeats`, a chord
    tagged borrowed or secondary that is one flip from a triad of the key (`meant`) and does not come back in the
    same place (`repeated`) is tagged suspect instead."""
    out = [tag(h, KEYS[k]) for h, k in zip(chords, path, strict=True)]
    if repeats:
        for i, (h, k) in enumerate(zip(chords, path, strict=True)):
            if out[i] in ("borrowed", "secondary") and h.triad is not None and meant(h.triad, KEYS[k]) \
                    and not repeated(chords, i):
                out[i] = "suspect"
    for i in range(1, len(path)):
        if path[i] != path[i - 1]:
            old, new = KEYS[path[i - 1]], KEYS[path[i]]
            j = i - 1
            while j >= 0 and i - j <= PIVOTS and path[j] == path[i - 1] and chords[j].triad is not None \
                    and chords[j].triad in own_triads(old) and chords[j].triad in own_triads(new):
                out[j] = "pivot"
                j -= 1
    return out


@dataclass(frozen=True)
class Reading:
    keys: Sequence[Place | None]   # each chord's key (None: none shown yet, live)
    tags: list[Tag]   # each chord's tag in it


def read(chords: Sequence[Heard], costs: Costs | None = None) -> Reading:
    """The whole song at once (study mode): the least-cost path, settled, and the tags."""
    f = Forward(costs or Costs())
    chords = unsure_thirds(chords, f.costs.third_unsure)
    for h in chords:
        f.add(h)
    p = settle(chords, f.path(), f.costs)
    if f.costs.rehome:
        p = rehome(chords, p, f.costs)
    return Reading([KEYS[k] for k in p], tags(chords, p, bool(f.costs.repeats)))


def follow(chords: Sequence[Heard], lag: float, costs: Costs | None = None, hold: float = 0.0,
           rethink: float | None = None) -> Reading:
    """Live: each chord's key and tag as read `lag` beats after its start (module's docstring). With `hold`, the key
    shown changes only once another key has been read for `hold` beats in a row (fewer changes back and forth). It
    changes to a key with the same seven notes (the relative key, a mode) only with `rethink`: when that key's tonic
    triad leads the shown one's by `rethink` `votes` over the stretch heard in these notes; by default never (the
    home read first is kept: live, the relative key flips back and forth as chords come). No key is shown until the
    chords heard hold a cadential set of the key read (`is_settled`)."""
    f = Forward(costs or Costs())
    chords = unsure_thirds(chords, f.costs.third_unsure, causal=True)
    for h in chords:
        f.add(h)
    starts, t = [], 0.0
    for h in chords:
        starts.append(t)
        t += h.beats
    keys: list[Place | None] = []
    out: list[Tag] = []
    j = 0
    shown: Place | None = None
    since: float | None = None
    for i in range(len(chords)):
        while j + 1 < len(chords) and starts[j + 1] < starts[i] + lag:
            j += 1
        p = settle(chords[:j + 1], f.path(j), f.costs)
        if f.costs.rehome:
            p = rehome(chords[:j + 1], p, f.costs)
        now = KEYS[p[i]]
        if shown is None and not is_settled(chords[:j + 1], now):
            keys.append(None)   # nothing shown until the chords heard hold a cadential set of the key read
            out.append(tags(chords[:j + 1], p)[i])
            continue
        if shown is not None and now != shown and scale(now) == scale(shown):
            a = next(s for s in segments(p) if s[0] <= i < s[1])[0]
            v = votes(chords[a:j + 1], now, f.costs, a == 0) if rethink is not None else {}
            if rethink is None or v[now] - v[shown] < rethink:
                now = shown   # the same seven notes: the home found first is kept unless the other leads by rethink
        if shown is None or now == shown:
            shown, since = now, None
        else:
            since = starts[i] if since is None else since
            if starts[i] + chords[i].beats - since >= hold:
                shown, since = now, None
        keys.append(shown)
        out.append(tag(chords[i], shown) if shown != now else tags(chords[:j + 1], p)[i])
    return Reading(keys, out)
