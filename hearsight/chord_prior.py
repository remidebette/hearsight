"""How often each chord comes in a key, and what follows what: a prior learned from public chord labels.

A chord is counted by its place in the key, a numeral: the distance of its root above the key's tonic and
its kind, read from its third and fifth (pitch.triad): major, minor, or other (diminished, augmented, sus,
a power chord, a root alone). Sevenths and extensions don't count: a G7 in C major is V, like G. Major and
minor keys are counted apart (a key is minor by its third: Dorian and Phrygian songs count as minor, Mixolydian
and Lydian ones as major). For each:

  share       the share of the music's time each numeral takes (for "which chord is this beat")
  frequency   how often each numeral comes, one count each time the chord changes to it
  next        what the next chord is, given the one or two before, at chord changes (the chord before is
              never the next one: a chord held or repeated is one chord)

Counted from songs whose chords and keys are given as labels (scripts/chord_prior_build.py reads the label
sets and writes the table to data/), so the prior answers what that music does, not what music must do.
Smoothing: the shares and frequencies add `alpha` to every numeral seen in any key (add-alpha); the next
chord is interpolated from what followed the last two chords, the last one, and the frequencies (Witten-Bell:
a context seen with many different followers trusts its own counts less), then the chord before is taken out
and the rest scaled back to 1.

Beside it, key-free, `LoopMotionPrior` counts what the loops of those songs do in 12tone's model
(hearsight/loop_shape.py): each loop's kind and anchors, and the motion of the root from slot to slot (by a 4th
or 5th, by a step, weak, held) given the motion before, in each slot or in any. It names a kind of move, not
a chord: combined with the key's prior, it weighs the chords that prior names by the move each makes.
`motion` and `roots_making` read loop_shape.MOVES, so they follow its clock.

Limits: the label sets are 1960s-1990s pop and rock (US chart singles, one band's albums, some Japanese studio
pop), labelled by ear from recordings: other genres (jazz, film music, modal rock, rap built on one chord)
move differently. Keys come from the sets' own key labels where they exist, or are estimated from the
chords, which can take a song in a mode for its relative key. The numerals are counted by distance only:
the 12-note octave isn't assumed here, the label sets name 12-note chords. Without bass or inversion,
without timing (how long a chord lasts is kept as a mean, `mean_length`), without the bar.
"""

import json
import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from hearsight.chordname import DEGREE_STEPS
from hearsight.loop_shape import MOVES, Shape, label
from hearsight.pitch import Interval, PitchClass, between, interval, note, triad

# What the prior tells chords apart by: the kind of the triad, with every chord without a major or minor
# triad (dim, aug, sus, power chord, a root alone) as "other"
ChordKind = Literal["maj", "min", "other"]
KINDS: tuple[ChordKind, ...] = ("maj", "min", "other")
# A chord's place in a key: (its root's distance above the tonic, its kind)
Numeral = tuple[Interval, ChordKind]

# Harte's shorthand qualities (the chord labels of Isophonics, Billboard, MARL, mir_eval) as degrees of the
# root's major scale; "5" and "1" (a power chord, a root alone) are Billboard's
HARTE_SHORTHAND: dict[str, tuple[str, ...]] = {
    "maj": ("1", "3", "5"), "min": ("1", "b3", "5"), "dim": ("1", "b3", "b5"), "aug": ("1", "3", "#5"),
    "maj7": ("1", "3", "5", "7"), "min7": ("1", "b3", "5", "b7"), "7": ("1", "3", "5", "b7"),
    "dim7": ("1", "b3", "b5", "bb7"), "hdim7": ("1", "b3", "b5", "b7"), "minmaj7": ("1", "b3", "5", "7"),
    "maj6": ("1", "3", "5", "6"), "min6": ("1", "b3", "5", "6"), "9": ("1", "3", "5", "b7", "9"),
    "maj9": ("1", "3", "5", "7", "9"), "min9": ("1", "b3", "5", "b7", "9"), "11": ("1", "3", "5", "b7", "9", "11"),
    "maj11": ("1", "3", "5", "7", "9", "11"), "min11": ("1", "b3", "5", "b7", "9", "11"),
    "13": ("1", "3", "5", "b7", "9", "11", "13"), "maj13": ("1", "3", "5", "7", "9", "11", "13"),
    "min13": ("1", "b3", "5", "b7", "9", "11", "13"), "sus2": ("1", "2", "5"), "sus4": ("1", "4", "5"),
    "5": ("1", "5"), "1": ("1",), "6": ("1", "3", "5", "6")}  # "6": a few files' maj6
_HARTE = re.compile(r"([^:/(]+)(?::([^(/]*)(?:\(([^)]*)\))?)?(?:/.*)?")


def harte_degree(degree: str) -> Interval | None:
    """A Harte degree ('b3', '#5', 'bb7', '9') as a distance above the root, or None if it is not one."""
    steps = degree.lstrip("b#")
    if steps not in DEGREE_STEPS:
        return None
    return interval(DEGREE_STEPS[steps] + degree.count("#") - degree.count("b"))


def read_harte(label: str) -> tuple[PitchClass, frozenset[Interval]] | None:
    """A Harte chord label ('C:min7', 'Bb:maj(*3)', 'E:(1,b3,5)/b3', 'F#', 'A:sus4(b7)') -> (root, its notes as
    distances above the root), or None for no chord ('N', 'X') and for what it can't read (an unknown shorthand
    or degree). A label with only a root is a major chord; '*' before a degree leaves it out; the bass is not a
    note of the chord here."""
    m = _HARTE.fullmatch(label.strip())
    if m is None or m.group(1) in ("N", "X"):
        return None
    try:
        root = note(m.group(1))
    except ValueError:
        return None
    short, listed = m.group(2), m.group(3)
    if short is None:
        short = "maj"
    elif short == "":
        short = "" if listed is not None else "maj"
    if short and short not in HARTE_SHORTHAND:
        return None
    tones = {harte_degree(d) for d in HARTE_SHORTHAND.get(short, ())}
    for d in (listed or "").split(","):
        d = d.strip()
        if not d:
            continue
        tone = harte_degree(d.lstrip("*"))
        if tone is None:
            return None
        if d.startswith("*"):
            tones.discard(tone)
        else:
            tones.add(tone)
    return root, frozenset(t for t in tones if t is not None)


def kind_of(tones: Iterable[Interval]) -> ChordKind:
    """The prior's kind of a chord from its notes above the root: maj or min by its triad, else other."""
    k = triad(set(tones))
    return k if k == "maj" or k == "min" else "other"


def numeral(root: PitchClass, kind: ChordKind, tonic: PitchClass) -> Numeral:
    """A chord's place in the key of `tonic`: G major in C is (7, 'maj'), A minor in C is (9, 'min')."""
    return between(tonic, root), kind


def name(n: Numeral) -> str:
    """'7:maj': how a numeral is written in the table's file."""
    return f"{n[0]}:{n[1]}"


def unname(text: str) -> Numeral:
    """A numeral from its name in the table's file ('7:maj')."""
    d, _, k = text.partition(":")
    kind = next((x for x in KINDS if x == k), None)
    if kind is None:
        raise ValueError(f"not a numeral: {text!r}")
    return Interval(int(d)), kind


@dataclass
class Counts:
    """What one kind of key (major or minor) was heard doing."""
    seconds: dict[Numeral, float] = field(default_factory=dict)  # time on each numeral
    arrivals: Counter[Numeral] = field(default_factory=Counter)  # chord changes to it (and first chords)
    after1: dict[Numeral, Counter[Numeral]] = field(default_factory=dict)  # chord -> the next one
    after2: dict[tuple[Numeral, Numeral], Counter[Numeral]] = field(default_factory=dict)  # two chords -> the next


Chord = tuple[float, float, Numeral | None]  # (start, end, numeral or None for no chord) in one key


class ChordPrior:
    """The counts of major and minor keys, and the smoothed probabilities read from them (see the module)."""

    def __init__(self, alpha: float = 0.5) -> None:
        self.alpha = alpha
        self.keys: dict[bool, Counts] = {False: Counts(), True: Counts()}  # minor? -> counts
        self.songs: dict[bool, int] = {False: 0, True: 0}  # stretches of music added per kind of key
        self.lengths: list[float] = []  # each chord's length (s), for mean_length

    # ---------- counting ----------
    def add(self, chords: Sequence[Chord], minor: bool) -> None:
        """One stretch of a song in one key: its chords in time order. Chords that follow each other with the
        same numeral are one chord; no chord (None) or a gap of more than a second breaks the chain of what
        follows what."""
        c = self.keys[minor]
        self.songs[minor] += 1
        merged: list[tuple[float, float, Numeral | None]] = []
        for s, e, n in chords:
            if merged and merged[-1][2] == n and abs(merged[-1][1] - s) <= 1.0:
                merged[-1] = (merged[-1][0], e, n)
            else:
                merged.append((s, e, n))
        before: list[Numeral] = []
        last_end: float | None = None
        for s, e, n in merged:
            if n is None or (last_end is not None and s - last_end > 1.0):
                before = []
            last_end = e
            if n is None:
                continue
            c.seconds[n] = c.seconds.get(n, 0.0) + e - s
            c.arrivals[n] += 1
            self.lengths.append(e - s)
            if before:
                c.after1.setdefault(before[-1], Counter())[n] += 1
            if len(before) >= 2:
                c.after2.setdefault((before[-2], before[-1]), Counter())[n] += 1
            before = (before + [n])[-2:]

    # ---------- reading ----------
    @property
    def numerals(self) -> list[Numeral]:
        """Every numeral heard, in any key: what the smoothing spreads over."""
        return sorted(set(self.keys[False].arrivals) | set(self.keys[True].arrivals))

    @property
    def mean_length(self) -> float:
        """A chord's mean length in seconds (0 before any)."""
        return sum(self.lengths) / len(self.lengths) if self.lengths else 0.0

    def share(self, minor: bool, n: Numeral) -> float:
        """The share of the music's time on numeral `n` in a major or minor key, smoothed."""
        c = self.keys[minor]
        total = sum(c.seconds.values())
        mean = total / max(1, len(c.seconds))  # alpha counts as that many chords of the mean time
        return (c.seconds.get(n, 0.0) + self.alpha * mean) / (total + self.alpha * mean * len(self.numerals)) if total else 0.0

    def frequency(self, minor: bool, n: Numeral) -> float:
        """How often the chord changes to numeral `n` in a major or minor key, smoothed."""
        c = self.keys[minor]
        total = sum(c.arrivals.values())
        return (c.arrivals[n] + self.alpha) / (total + self.alpha * len(self.numerals)) if total else 0.0

    @staticmethod
    def _interpolate(seen: Counter[Numeral] | None, lower: Mapping[Numeral, float]) -> dict[Numeral, float]:
        """Witten-Bell: the counts after a context, mixed with the lower order by how many different chords
        followed it."""
        if not seen:
            return dict(lower)
        total, kinds = sum(seen.values()), len(seen)
        return {n: (seen[n] + kinds * p) / (total + kinds) for n, p in lower.items()}

    def next(self, minor: bool, before: Sequence[Numeral]) -> dict[Numeral, float]:
        """The chances of each numeral being the next chord after `before` (the chords so far, the last one
        sounding now; one or two are read), in a major or minor key. The last chord itself has none."""
        c = self.keys[minor]
        p: dict[Numeral, float] = {n: self.frequency(minor, n) for n in self.numerals}
        if before:
            p = self._interpolate(c.after1.get(before[-1]), p)
        if len(before) >= 2:
            p = self._interpolate(c.after2.get((before[-2], before[-1])), p)
        if before:
            p.pop(before[-1], None)
        total = sum(p.values())
        return {n: v / total for n, v in p.items()} if total else p

    def likeliest(self, minor: bool, before: Sequence[Numeral], k: int = 3) -> list[tuple[Numeral, float]]:
        """The `k` likeliest next chords after `before`, likeliest first (ties by numeral)."""
        return sorted(self.next(minor, before).items(), key=lambda x: (-x[1], x[0]))[:k]

    # ---------- the table's file ----------
    def to_json(self) -> dict[str, Any]:
        def counts(c: Counts) -> dict[str, Any]:
            return {"seconds": {name(n): round(v, 3) for n, v in sorted(c.seconds.items())},
                    "arrivals": {name(n): v for n, v in sorted(c.arrivals.items())},
                    "after1": {name(a): {name(n): v for n, v in sorted(f.items())} for a, f in sorted(c.after1.items())},
                    "after2": {f"{name(a)} {name(b)}": {name(n): v for n, v in sorted(f.items())}
                               for (a, b), f in sorted(c.after2.items())}}
        return {"alpha": self.alpha, "songs": {"major": self.songs[False], "minor": self.songs[True]},
                "mean_length": round(self.mean_length, 4), "chords": len(self.lengths),
                "major": counts(self.keys[False]), "minor": counts(self.keys[True])}

    @classmethod
    def from_json(cls, data: Mapping[str, Any]) -> "ChordPrior":
        prior = cls(float(data["alpha"]))
        for minor, key in ((False, "major"), (True, "minor")):
            raw = data[key]
            c = prior.keys[minor]
            c.seconds = {unname(n): float(v) for n, v in raw["seconds"].items()}
            c.arrivals = Counter({unname(n): int(v) for n, v in raw["arrivals"].items()})
            c.after1 = {unname(a): Counter({unname(n): int(v) for n, v in f.items()}) for a, f in raw["after1"].items()}
            c.after2 = {(unname(ab.split()[0]), unname(ab.split()[1])): Counter({unname(n): int(v) for n, v in f.items()})
                        for ab, f in raw["after2"].items()}
            prior.songs[minor] = int(data["songs"][key])
        prior.lengths = [float(data["mean_length"])] * int(data["chords"])  # only their mean is kept
        return prior

    def save(self, path: Path, loops: "LoopMotionPrior | None" = None) -> None:
        """The table's file: these counts, and the loops' if given."""
        path.parent.mkdir(parents=True, exist_ok=True)
        data = self.to_json()
        if loops is not None:
            data["loops"] = loops.to_json()
        path.write_text(json.dumps(data), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "ChordPrior":
        return cls.from_json(json.loads(path.read_text(encoding="utf-8")))


# ---------- the motion of loops (12tone's model, hearsight/loop_shape.py), without the key ----------

# How a loop's root moves from one slot to the next: the two strong moves apart, the weak ones (3rds, the
# tritone) together, and no move
Motion = Literal["fourth or fifth", "step", "weak", "held"]
MOTIONS: tuple[Motion, ...] = ("fourth or fifth", "step", "weak", "held")
_MOTION: dict[str, Motion] = {"fourth or fifth": "fourth or fifth", "step": "step", "third": "weak", "tritone": "weak",
                              "same root": "held"}


def motion(a: PitchClass, b: PitchClass) -> Motion:
    """The motion of a root move a -> b, by loop_shape.MOVES."""
    return _MOTION[MOVES[between(a, b)]]


def _motion(text: str) -> Motion:
    m = next((x for x in MOTIONS if x == text), None)
    if m is None:
        raise ValueError(f"not a motion: {text!r}")
    return m


def roots_making(m: Motion) -> int:
    """How many distances up a move of this motion can take (2 for a 4th or 5th, 1 for held)."""
    return sum(_MOTION[move] == m for move in MOVES.values())


class LoopMotionPrior:
    """What 4-slot loops (loop_shape.shape) do, counted from loops found in labelled songs: their kinds and
    anchors, and the motion out of each slot given the motion into it, in each slot and in any.

    Key-free: it says what kind of move comes next (by a 4th or 5th, by a step, a weak one, none), not which
    chord. The slot numbers mean the model's only where the loop was read from the start of its section."""

    def __init__(self, alpha: float = 0.5) -> None:
        self.alpha = alpha
        self.kinds: Counter[str] = Counter()  # loop_shape.label of each loop
        self.anchors: Counter[int] = Counter()  # slot numbers holding a destination
        self.out_of: dict[tuple[int, Motion], Counter[Motion]] = {}  # (slot 1-4, motion into it) -> motion out
        self.changes: dict[Motion, Counter[Motion]] = {}  # the motion of a change -> the next change's

    def add(self, sh: Shape) -> None:
        """One loop's shape. Within a slot of two chords, only the move out of the slot counts."""
        self.kinds[label(sh)] += 1
        self.anchors.update(sh["anchors"])
        s = sh["slots"]
        moves = [motion(s[i][-1], s[(i + 1) % 4][0]) for i in range(4)]  # out of slot i+1
        for i in range(4):
            self.out_of.setdefault((i + 1, moves[i - 1]), Counter())[moves[i]] += 1
        changes = [m for m in moves if m != "held"]
        for i, m in enumerate(changes):
            self.changes.setdefault(changes[i - 1], Counter())[m] += 1

    def _smooth(self, seen: Counter[Motion] | None, among: Sequence[Motion]) -> dict[Motion, float]:
        total = sum((seen or Counter())[m] for m in among)
        return {m: ((seen or Counter())[m] + self.alpha) / (total + self.alpha * len(among)) for m in among}

    def next_change(self, last: Motion | None) -> dict[Motion, float]:
        """The motion of the next chord change given the last change's (None: any), smoothed; never held."""
        among = MOTIONS[:-1]
        if last is None or last == "held":
            seen: Counter[Motion] = Counter()
            for c in self.changes.values():
                seen.update(c)
            return self._smooth(seen, among)
        return self._smooth(self.changes.get(last), among)

    def out_of_slot(self, slot: int, into: Motion) -> dict[Motion, float]:
        """The motion out of slot `slot` (1-4) given the motion into it, smoothed."""
        return self._smooth(self.out_of.get((slot, into)), MOTIONS)

    def to_json(self) -> dict[str, Any]:
        return {"alpha": self.alpha, "kinds": dict(self.kinds.most_common()),
                "anchors": {str(k): v for k, v in sorted(self.anchors.items())},
                "out_of": {f"{s} {m}": dict(c) for (s, m), c in sorted(self.out_of.items())},
                "changes": {m: dict(c) for m, c in sorted(self.changes.items())}}

    @classmethod
    def from_json(cls, data: Mapping[str, Any]) -> "LoopMotionPrior":
        p = cls(float(data["alpha"]))
        p.kinds = Counter(data["kinds"])
        p.anchors = Counter({int(k): v for k, v in data["anchors"].items()})
        p.out_of = {(int(k.split(" ", 1)[0]), _motion(k.split(" ", 1)[1])): Counter(c) for k, c in data["out_of"].items()}
        p.changes = {_motion(m): Counter(c) for m, c in data["changes"].items()}
        return p

    @classmethod
    def load(cls, path: Path) -> "LoopMotionPrior":
        return cls.from_json(json.loads(path.read_text(encoding="utf-8"))["loops"])
