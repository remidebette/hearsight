"""Chords of any shape: a root and a set of distances above it, on the Tonnetz, in the mirror, and changing by small
steps.

A chord is a root and a **shape** (`Chord`): one of the chord qualities the repository already names (pitch.CHORDS,
EXTENDED, moves.QUALITY_TONES, read through moves.tones), spelled as everywhere else ("maj7", "m7♭5", "m(maj7)").
The guide's page "Seventh chords and other shapes" (docs/shapes.html) shows three groups (`GROUPS`):

  three notes   major, minor, diminished, augmented, sus2, sus4
  four notes    maj7, 7, m7, m7♭5 (half-diminished, ø7), dim7, m(maj7), 6, m6, add9
  extensions    9, maj9, m9, 11, 13: a seventh chord with notes further along the fifths (the 9th two fifths above
                the root, the 13th three, the 11th one below)

**Same notes** (`same_notes`). Two chords of different shapes can hold the same notes: C6 and Am7 (C E G A), Cm6 and
Aø7, Csus2 and Gsus4 (C D G), and a diminished seventh chord or an augmented triad from each of its notes.

**On the Tonnetz** (`footprint`, `triangles`, `lines`, `ringed`). Each note of a chord is put on a pad of the Tonnetz
layout (hearsight/pads.py: up-right a major third, up-left a minor third down, right a fifth), the root on (0, 0),
the others where the drawing is smallest. The rule (ours): the placement with the least spread, the sum of the
distances on the grid between every two of its notes (steps across a side, `grid_steps`); on a tie, the one
reaching furthest right from the root, then highest; then the first found. A chord then covers the grid's
triangles whose three corners are its notes (each a major or minor triad), the sides between two of its notes that
are no side of those, and its notes on no triangle. So: Cmaj7 is C and Em sharing the side E-G; Am7 (= C6) Am and C
sharing C-E; C7 the triangle C plus B♭ a minor third past G (C7 and Cø7 are mirror images); C°7 four notes in a row
of minor thirds; C+ three in a row of major thirds; sus2 and sus4 three in a row of fifths (the root at the end of
sus2's, in the middle of sus4's); Cadd9 the triangle C plus D two fifths along. On the 12-note clock.

**The mirror** (`twin`, `mirror_chord`). A mirror of the clock (pitch.reflect) turns a chord upside down: its
distances above the root become distances below the mirrored root, the shape read backwards. A shape is its own
mirror when its notes turned over are the same shape moved: dim, aug, sus2, sus4 (each its own; sus2 of C is sus4 of
G as notes), maj7, m7, 6 (= m7 as notes), dim7 and 9. Else its `twin` is the shape it becomes: major and minor, 7
and m7♭5, maj9 and m9, and m6 becomes 7 (m6 holds the notes of a m7♭5); none of the shapes here for m(maj7) (it
becomes C E G♯ B, an augmented major seventh), add9 (a minor chord with an added fourth, C E♭ F G), 11 and 13.

**Changing a chord** (`changes`, `ranked`, `neighbours`). Between two chords of four notes, figure 2i's measures:
the notes kept, the half steps in all (triads.steps_apart: the best pairing of the voices) grouped by the voice that
moves most (triads.largest_apart). From a diminished seventh chord, lowering any one note a half step gives a
dominant seventh, raising any one a half-diminished seventh; each dominant seventh, and each half-diminished one,
is one half step from exactly one diminished seventh chord (R. Cohn, Audacious Euphony, 2012, pp. 150-158, draws
these seventh chords round the diminished sevenths; the counts here are ours, proved in the spec).

**Triads inside** (`triads_in`, `added`, `flip_union`). A seventh chord holds two triads (Cmaj7: C and Em; C7: C and
E°; Am7: Am and C); a major or minor triad with one note added gives the sevenths and sixths of `added`; and the two
triads of a flip L or R, taken together, are a seventh chord (L: C and Em make Cmaj7; R: C and Am make Am7, C6),
while those of P are both thirds on one root (C E♭ E G), no shape here.

**Built by hand** (`built`). On the guides' Tonnetz a chord can be built by touching notes, sides and triangles one
after another; its notes are named from a tonic chosen by the builder (the left note of the first thing touched):
the first shape of `BUILT` (the shapes here, then every other quality the tables name: C5, 7sus4, 7♯5...) on that
tonic, else another chord of those notes over the tonic (F7/C), else none (a third alone).

**In a key** (`sevenths`, `key_sevenths`). On each note of a seven-note mode, the chord of the notes 0, 2, 4 and 6
scale steps up: in major Imaj7 ii7 iii7 IVmaj7 V7 vi7 viiø7, in natural minor i7 iiø7 ♭IIImaj7 iv7 v7 ♭VImaj7
♭VII7; their numerals are theory.numeral's, their borrowing modes.borrowing_notes'.

**Guide tones** (`guide_tones`, `guide_steps`). A chord's third and seventh, the two notes a jazz player keeps in
the left hand: from chord to chord of a two-five-one they hold or slide a half step (Dm7 G7 Cmaj7: C B B and F F E).
Where there is no third the suspended note stands in, where there is no seventh the sixth or the diminished seventh.

**Tensions** (`tensions`, `key_tensions`). The notes of the key a chord does not hold, named above its root (9, ♯11,
♭13); an avoid note among them sits a half step above a note of the chord (F over Cmaj7, C over G7).

The spec is spec/lean/MusicSpec/Shapes.lean (shapes.tsv, shapechange.tsv, compared by scripts/spec_test.py): what
holds for every clock (a voice's step and a pairing's half steps unchanged by transposing and by a mirror; a shape
mirrored is its distances turned round) and, on 12 notes by `decide`, the footprints, twins, same notes, triads
inside, the flips' unions, the diminished sevenths' neighbours, the sevenths of the major and minor keys and the
guide tones (guidetones.tsv), the tensions and avoid notes (tensions.tsv; their names are the Python's only). The voices that move (`voices`), the progressions' moves and the guide tones' steps
through them are tested only.

Limits: the shapes' distances and the grid's steps are the 12-note clock's (on 24 notes the same rules apply to
other tables). Chords are sets of notes: no inversion, no voicing, no octave.

Standard library only.
"""

import itertools
from collections.abc import Sequence
from typing import NamedTuple

from hearsight import modes, moves, pads, scales, theory, triads
from hearsight.pitch import (SHARP_NAMES, TRIAD_QUALITY, Interval, Kind, PitchClass, ScaleName, between, interval, reflect,
                             up, upward)

Shape = str  # a chord quality as the repository spells it: "", "m", "maj7", "m7♭5", "m(maj7)", "9"
Pad = pads.Pad  # (a, b): a steps up-right (a major third), b up-left (a minor third down)

# The three groups the guide shows, each in its order
THREE: tuple[Shape, ...] = ("", "m", "dim", "aug", "sus2", "sus4")
FOUR: tuple[Shape, ...] = ("maj7", "7", "m7", "m7♭5", "dim7", theory.MINOR_MAJOR_SEVENTH, "6", "m6", "add9")
EXTENSIONS: tuple[Shape, ...] = ("9", "maj9", "m9", "11", "13")
GROUPS: dict[str, tuple[Shape, ...]] = {"three notes": THREE, "four notes": FOUR, "extensions": EXTENSIONS}
SHAPES: tuple[Shape, ...] = (*THREE, *FOUR, *EXTENSIONS)
# How the guide writes a shape after the root, compact: C°, C+, Cø7, C°7; the others as spelled
SHOWN: dict[Shape, str] = {"dim": "°", "aug": "+", "m7♭5": "ø7", "dim7": "°7"}
# The words for a shape
WORDS: dict[Shape, str] = {
    "": "major", "m": "minor", "dim": "diminished", "aug": "augmented", "sus2": "sus2", "sus4": "sus4",
    "maj7": "major seventh", "7": "dominant seventh", "m7": "minor seventh", "m7♭5": "half-diminished seventh",
    "dim7": "diminished seventh", theory.MINOR_MAJOR_SEVENTH: "minor-major seventh", "6": "sixth", "m6": "minor sixth",
    "add9": "added ninth", "9": "ninth", "maj9": "major ninth", "m9": "minor ninth", "11": "eleventh", "13": "thirteenth"}


class Chord(NamedTuple):
    """A chord: its root and its shape."""
    root: PitchClass
    shape: Shape


def tones(shape: Shape) -> tuple[Interval, ...]:
    """The distances above the root of a shape, as the repository's tables give them (moves.tones)."""
    return moves.tones(shape)


def notes(c: Chord) -> list[PitchClass]:
    """The chord's notes, in its shape's order: C7 is C E G B♭."""
    return [up(c.root, d) for d in tones(c.shape)]


def name(c: Chord, names: Sequence[str] = SHARP_NAMES) -> str:
    """The chord as the guide writes it: "Cmaj7", "C♯ø7", "E♭°7", "Gsus4"."""
    return names[c.root] + SHOWN.get(c.shape, c.shape)


# Every chord of every shape, by shape then root from C (on 12 notes)
ALL: tuple[Chord, ...] = tuple(Chord(PitchClass(r), s) for s in SHAPES for r in range(len(SHARP_NAMES)))


def same_set(xs: Sequence[PitchClass], ys: Sequence[PitchClass]) -> bool:
    """Whether two lists hold the same notes (the order and doubles aside)."""
    return set(xs) == set(ys)


def same_notes(c: Chord) -> list[Chord]:
    """The chords of SHAPES holding exactly the notes of `c`: `c` first, then by SHAPES' order, each shape's roots up
    from c's. C6: C6, Am7; Csus2: Csus2, Gsus4; C°7: C°7, E♭°7, F♯°7, A°7; Cmaj7: Cmaj7 alone."""
    own = notes(c)
    found = [d for d in ALL if d != c and same_set(notes(d), own)]
    return [c, *sorted(found, key=lambda d: (SHAPES.index(d.shape), between(c.root, d.root)))]


def named(xs: Sequence[PitchClass], among: Sequence[Shape] = SHAPES) -> Chord | None:
    """The first chord of `among` (in its order, then by root from C) holding exactly the notes `xs`, or None."""
    return next((Chord(PitchClass(r), s) for s in among for r in range(len(SHARP_NAMES))
                 if same_set(notes(Chord(PitchClass(r), s)), xs)), None)


# ---------- a chord built by hand on the Tonnetz ----------

# The shapes a chord built on the Tonnetz is named with: the guide's (SHAPES) first, then every other quality our
# tables name (moves.NAMED_QUALITIES): the power chord C5, 7sus4, 7♯5, 6/9...
BUILT: tuple[Shape, ...] = (*SHAPES, *(q for q in moves.NAMED_QUALITIES if q not in SHAPES))


class Built(NamedTuple):
    """A chord built by hand: its name's chord, and the tonic under it when that chord is on another root (Am7 over
    C, written Am7/C), else None."""
    chord: Chord
    bass: PitchClass | None


def built(tonic: PitchClass, xs: Sequence[PitchClass]) -> Built | None:
    """The chord the notes `xs` make with `tonic` as its root: the first shape of BUILT on `tonic` holding exactly
    these notes (C E G B♭ on C: C7; C G: C5; C D G: Csus2, on G: Gsus4). When no shape on `tonic` holds them, the first
    chord of BUILT that does, over the tonic (C E♭ F A on C: F7/C); None when no chord does (a third alone, C E).
    The tonic is chosen by whoever builds the chord (the guide: the left note of the first triangle, side or note
    touched on the Tonnetz; our rule)."""
    on = next((Chord(tonic, s) for s in BUILT if same_set(notes(Chord(tonic, s)), xs)), None)
    if on is not None:
        return Built(on, None)
    other = named(xs, BUILT)
    return None if other is None else Built(other, tonic)


# ---------- on the Tonnetz ----------

LAYOUT: pads.Layout = "tonnetz"
# The pads searched for a note's place: enough to hold every note once whatever the root's place
REACH = 3


def grid_steps(p: Pad, q: Pad) -> int:
    """How many steps across a side of the grid from pad p to pad q (a fifth, a major or a minor third each):
    the six neighbours (pads.NEIGHBOURS) 1, the pad two rows up 2."""
    da, db = q[0] - p[0], q[1] - p[1]
    return (abs(da) + abs(db) + abs(da + db)) // 2


def spread(placed: Sequence[Pad]) -> int:
    """The sum of the grid steps between every two pads of a placement: how compact its drawing is."""
    return sum(grid_steps(p, q) for p, q in itertools.combinations(placed, 2))


def footprint(shape: Shape) -> list[Pad]:
    """Where each note of the shape lies on the Tonnetz layout with its root on pad (0, 0), in the shape's order: the
    placement with the least `spread`; on a tie, the one reaching furthest right from the root (the sum of a - b),
    then highest (of a + b), then the first in the order of the pads searched. Cmaj7: C (0, 0), E (1, 0), G (1, -1),
    B (2, -1), the triangles C and Em sharing a side."""
    near = [(a, b) for a in range(-REACH, REACH + 1) for b in range(-REACH - 1, REACH + 2)]
    places = [[p for p in near if pads.note(LAYOUT, PitchClass(0), p) == up(PitchClass(0), d)] for d in tones(shape)[1:]]

    def key(placed: list[Pad]) -> tuple[int, int, int]:
        return spread(placed), -sum(a - b for a, b in placed), -sum(a + b for a, b in placed)

    return min(([(0, 0), *rest] for rest in itertools.product(*places)), key=key)


def drawn(layout: pads.Layout, shape: Shape) -> list[Pad]:
    """The footprint on the pads of `layout`, the root on (0, 0): the Tonnetz layout's own; on the Exquis layout the
    same notes at the same pitches, pad for pad (pads.mirror: the major thirds' steps kept, the minor thirds' turned
    round), so the shape keeps its touching pads. The map of chord shapes of docs/layouts.html draws and plays it: a
    note may sit below the root (C13's A, a minor third down from C), a voicing of the chord, not its close position."""
    return [pads.mirror(p) if layout != LAYOUT else p for p in footprint(shape)]


class Triangle(NamedTuple):
    """A triangle of the grid a chord covers: its root's pad and its triad, the root as a distance above the
    chord's root (Am in C6: the pad (0, 1), Triad(9, False))."""
    at: Pad
    triad: triads.Triad


# A triangle's corners from its root's pad: a major triad points up (the root, a major third up-right, a fifth
# right), a minor one down (the root, a minor third down-right, a fifth right)
CORNERS: dict[bool, tuple[Pad, Pad, Pad]] = {True: ((0, 0), (1, 0), (1, -1)), False: ((0, 0), (0, -1), (1, -1))}


def corners(t: Triangle) -> list[Pad]:
    """The three pads of a triangle, root first."""
    return [(t.at[0] + d[0], t.at[1] + d[1]) for d in CORNERS[t.triad.major]]


def triangles(shape: Shape) -> list[Triangle]:
    """The triangles of the grid whose three corners are notes of the footprint, in its notes' order, the major one
    first on a root: Cmaj7's C and Em, Am7's Am and C, C9's C and Gm."""
    placed = footprint(shape)
    found = [Triangle(p, triads.Triad(pads.note(LAYOUT, PitchClass(0), p), major)) for p in placed for major in (True, False)]
    return [t for t in found if all(q in placed for q in corners(t))]


def lines(shape: Shape) -> list[tuple[Pad, Pad]]:
    """The sides of the grid between two notes of the footprint that are no side of its triangles: C7's G-B♭, C°7's
    three minor thirds, sus4's F-C and C-G."""
    tris = [corners(t) for t in triangles(shape)]
    return [(p, q) for p, q in itertools.combinations(footprint(shape), 2)
            if grid_steps(p, q) == 1 and not any(p in cs and q in cs for cs in tris)]


def ringed(shape: Shape) -> list[Pad]:
    """The notes of the footprint on none of its triangles: C7's B♭, Cadd9's D, every note of C°7."""
    tris = [corners(t) for t in triangles(shape)]
    return [p for p in footprint(shape) if not any(p in cs for cs in tris)]


# ---------- the mirror ----------

def turned(shape: Shape) -> list[Interval]:
    """The shape upside down: its distances below the root, as distances above it (C7's 0 4 7 10 -> 0 8 5 2)."""
    return [between(up(PitchClass(0), d), PitchClass(0)) for d in tones(shape)]


def twin(shape: Shape) -> Shape | None:
    """The shape a mirror turns this one into: itself when its notes turned over are the same shape moved (maj7,
    m7, 6, dim7, aug, dim, sus2, sus4), else the first of SHAPES that is (7 -> m7♭5, m6 -> 7, "" -> "m"); None when
    none is (m(maj7), add9)."""
    upside = [up(PitchClass(0), d) for d in turned(shape)]
    for s in (shape, *SHAPES):
        if any(same_set(upside, notes(Chord(PitchClass(r), s))) for r in range(len(SHARP_NAMES))):
            return s
    return None


def mirror(c: Chord, a: PitchClass, b: PitchClass) -> list[PitchClass]:
    """The chord's notes in the mirror swapping `a` and `b` (pitch.reflect), in its shape's order."""
    return [reflect(a, b, x) for x in notes(c)]


def mirror_chord(c: Chord, a: PitchClass, b: PitchClass) -> Chord | None:
    """The chord the mirror swapping `a` and `b` makes of `c`, of its twin's shape: with C and G (negative harmony in
    C), G7 -> Dø7 (the notes of Fm6), Cmaj7 -> A♭maj7, C6's C E G A -> G E♭ C B♭, E♭6 (= Cm7). None when the twin is
    none."""
    s = twin(c.shape)
    if s is None:
        return None
    image = mirror(c, a, b)
    return next(Chord(PitchClass(r), s) for r in range(len(SHARP_NAMES)) if same_set(notes(Chord(PitchClass(r), s)), image))


# ---------- triads inside, one note added, a flip's two triads ----------

KINDS: tuple[Kind, ...] = ("maj", "min", "dim", "aug")


def triads_in(c: Chord) -> list[tuple[PitchClass, Kind]]:
    """The triads (major, minor, diminished, augmented) whose three notes are all in the chord, by root up from
    c's, then in KINDS' order, an augmented triad once: Cmaj7: C, Em; C7: C, E°; Am7: Am, C; C°7: C°, E♭°, F♯°, A°;
    Cm(maj7): Cm, E♭+; Csus4: none."""
    own = set(notes(c))
    found: dict[frozenset[PitchClass], tuple[PitchClass, Kind]] = {}
    for r in sorted(map(PitchClass, range(len(SHARP_NAMES))), key=lambda r: between(c.root, r)):
        for k in KINDS:
            held = frozenset(up(r, d) for d in tones(TRIAD_QUALITY[k]))
            if held <= own:
                found.setdefault(held, (r, k))   # an augmented triad once, from its first note up from c's root
    return list(found.values())


def added(t: triads.Triad) -> list[tuple[PitchClass, Chord]]:
    """Each note that, added to a major or minor triad, makes a chord of four notes of FOUR, with that chord (the
    first name of `named` among FOUR), by the note up from the root: C with A (Am7, = C6), with B♭ (C7), with B
    (Cmaj7), with D (Cadd9); Cm with A (Aø7, = Cm6), B♭ (Cm7), B (Cm(maj7))."""
    own = triads.notes(t)
    out = []
    for k in range(1, len(SHARP_NAMES)):
        x = up(t.root, Interval(k))
        c = None if x in own else named([*own, x], FOUR)
        if c is not None:
            out.append((x, c))
    return out


def flip_union(t: triads.Triad, f: triads.Flip) -> tuple[list[PitchClass], Chord | None]:
    """The four notes of a triad and its flip together, rising from the triad's root, and the chord of FOUR they
    make (`named`): L makes a major seventh (C and Em: Cmaj7; Cm and A♭: A♭maj7), R a minor seventh (C and Am: Am7, the
    same notes as C6), P none (C and Cm: C E♭ E G, both thirds on one root)."""
    both = upward(set(triads.notes(t)) | set(triads.notes(triads.FLIPS[f](t))), t.root)
    return both, named(both, FOUR)


# ---------- changing a chord of four notes ----------

# The chords of four notes, each set of notes once, by the first shape of FOUR that names it then by root from C:
# 12 each of maj7, 7, m7 (C6 among them), m7♭5 (Cm6 among them), m(maj7), add9 and the 3 dim7 (C°7, C♯°7, D°7): 75
SEVENTHS: tuple[Chord, ...] = tuple(dict.fromkeys(c for s in FOUR for r in range(len(SHARP_NAMES))
                                                  if (c := named(notes(Chord(PitchClass(r), s)), FOUR)) is not None))


def canonical(c: Chord) -> Chord:
    """The chord of SEVENTHS holding the same notes as `c` (C6 -> Am7, Cm6 -> Aø7, E♭°7 -> C°7)."""
    found = named(notes(c), FOUR)
    assert found is not None
    return found


class Change(NamedTuple):
    """Another chord of four notes seen from one: the chord, the notes kept (in the first chord's order), the half
    steps in all, the largest single voice's move and the voices that move."""
    chord: Chord
    kept: list[PitchClass]
    half_steps: int
    largest: int
    moves: list[triads.VoiceMove]


def change(a: Chord, b: Chord) -> Change:
    """The measures of the change from `a` to `b` (chords of any size: the voices pair as triads.pairings does)."""
    xs, ys = notes(a), notes(b)
    return Change(b, [x for x in xs if x in ys], triads.steps_apart(xs, ys), triads.largest_apart(xs, ys),
                  triads.voices(xs, ys))


def changes(c: Chord) -> list[Change]:
    """The 74 other chords of SEVENTHS seen from `c` (a chord of FOUR), in SEVENTHS' order."""
    own = canonical(c)
    return [change(c, d) for d in SEVENTHS if d != own]


# The two measures, as figure 2i's first two: notes kept, half steps (grouped by the voice that moves most)
MEASURES: tuple[triads.Measure, ...] = ("kept", "half_steps")


def distance(x: Change, measure: triads.Measure) -> int:
    """How far a change is under a measure, smaller nearer: 4 minus the notes kept; or the voice that moves most."""
    return len(notes(x.chord)) - len(x.kept) if measure == "kept" else x.largest


def ranked(c: Chord, measure: triads.Measure) -> list[list[Change]]:
    """The 74 others from `c` in groups of equal distance under `measure`, the nearest first; inside a group by the
    measure's own count, then the other's (the half steps counted in all), then in SEVENTHS' order. From C7 by half
    steps, the first group (no voice more than a half step): those one half step away in all (Cm7, Cmaj7, C♯°7...),
    then two, three and four."""
    other = "half_steps" if measure == "kept" else "kept"

    def count(x: Change, m: str) -> int:
        return x.half_steps if m == "half_steps" else distance(x, "kept")

    order = sorted(changes(c), key=lambda x: (distance(x, measure), count(x, measure), count(x, other), SEVENTHS.index(x.chord)))
    return [list(g) for _, g in itertools.groupby(order, key=lambda x: distance(x, measure))]


def neighbours(c: Chord, moving: int) -> list[Chord]:
    """The chords of SEVENTHS reached from `c` with exactly `moving` voices moving a half step each and the others
    kept, in SEVENTHS' order: C7 with one, Cm7, Cmaj7, C♯°7 and others; G7 with two, D♭7 (the tritone substitute)."""
    return [x.chord for x in changes(c) if len(x.kept) == len(notes(c)) - moving and x.largest == 1 and x.half_steps == moving]


# ---------- in a key ----------

def sevenths(mode: ScaleName) -> list[tuple[Interval, Shape]]:
    """The seven chords of four notes of a seven-note mode, one on each note: the notes 0, 2, 4 and 6 scale steps up,
    as a distance above the home note and the shape of FOUR they make. Major: maj7, m7, m7, maj7, 7, m7, m7♭5."""
    at = [up(PitchClass(0), d) for d in scales.steps(mode)]
    out = []
    for k in range(len(at)):
        stack = [(at * 2)[k + j] for j in (0, 2, 4, 6)]  # round the mode: its notes twice over
        found = named(stack, FOUR)
        assert found is not None and found.root == stack[0]
        out.append((Interval(stack[0]), found.shape))
    return out


class KeyChord(NamedTuple):
    """A chord of a key: the chord, its numeral, and how far it is borrowed from (modes.borrowing_notes: 0 in the
    mode)."""
    chord: Chord
    numeral: str
    borrowed: int | None


def key_chord(c: Chord, tonic: PitchClass, mode: ScaleName) -> KeyChord:
    """A chord read in the mode on `tonic`: its numeral (theory.numeral with the mode's notes) and its borrowing."""
    scale = [up(tonic, d) for d in scales.steps(mode)]
    return KeyChord(c, theory.numeral(c.root, c.shape, tonic, scale), modes.borrowing_notes(notes(c), tonic, mode))


def names_in(c: Chord, tonic: PitchClass, mode: ScaleName, names: list[str]) -> list[str]:
    """The key's `names` as the chord writes its notes in the mode on `tonic` (moves.chord_names): C♯°7, E G♯ B D for E7 in C."""
    return moves.chord_names(c.root, c.shape, tonic, [up(tonic, d) for d in scales.steps(mode)], names)


def key_sevenths(tonic: PitchClass, mode: ScaleName) -> list[KeyChord]:
    """The mode's seven sevenths on `tonic` with their numerals: in C major Cmaj7 Imaj7, Dm7 ii7 ... Bø7 viiø7."""
    return [key_chord(Chord(up(tonic, d), s), tonic, mode) for d, s in sevenths(mode)]


# ---------- progressions with shapes ----------

class Progression(NamedTuple):
    """A progression of the guide: its name and its chords, each a distance above the major home note and a shape."""
    name: str
    chords: tuple[tuple[Interval, Shape], ...]


def _p(name: str, *chords: tuple[int, Shape]) -> Progression:
    return Progression(name, tuple((Interval(d), s) for d, s in chords))


# Figure C's presets, in a major key (distances above its home note, on 12 notes): the two-five-one; with the tritone
# substitute of its V7 (♭II7, sharing the tritone); the seven sevenths of the key by falling fifths; a diminished
# seventh passing between I and ii (♯i°7); a suspension resolving (Vsus4 V I)
PROGRESSIONS: tuple[Progression, ...] = (
    _p("ii7 V7 Imaj7", (2, "m7"), (7, "7"), (0, "maj7")),
    _p("ii7 ♭II7 Imaj7", (2, "m7"), (1, "7"), (0, "maj7")),
    _p("Imaj7 IVmaj7 viiø7 iii7 vi7 ii7 V7 Imaj7", (0, "maj7"), (5, "maj7"), (11, "m7♭5"), (4, "m7"), (9, "m7"), (2, "m7"),
       (7, "7"), (0, "maj7")),
    _p("I ♯i°7 ii7", (0, ""), (1, "dim7"), (2, "m7")),
    _p("Vsus4 V I", (7, "sus4"), (7, ""), (0, "")))



def coltrane_cycle(tonic: PitchClass) -> list[Chord]:
    """The ii-V-I of `tonic` with the home reached through two other keys, each a major third below the last: ii7, then
    for ♭VI, III and I in turn the dominant seventh a fifth above it and its maj7 (in C: Dm7 E♭7 A♭maj7 B7 Emaj7 G7
    Cmaj7). The three homes, A♭ E C, are an augmented triad: three equal steps of a major third close the octave
    (`equal_steps_come_round` in spec/lean/MusicSpec/Clock.lean, on every note clock where three steps do). On 12 notes:
    the distances (a major third, a fifth, the ii). The substitution of a ii-V-I by this cycle: D. Terefenko, "Jazz
    Transformations of the ii7-V7-I Progression", Current Research in Jazz 1, 2009, Ex. 10; the cycle of keys a major
    third apart as a hexatonic level above ii-Vs: M. Rohrmeier and F. C. Moss, "A Formal Model of Extended Tonal
    Harmony", Proc. ISMIR 2021, p. 574."""
    out = [Chord(up(tonic, Interval(2)), "m7")]
    for k in (1, 2, 3):
        home = up(tonic, Interval(-4 * k))
        out += [Chord(up(home, Interval(7)), "7"), Chord(home, "maj7")]
    return out


def _from_home(name: str, cs: Sequence[Chord], tonic: PitchClass) -> Progression:
    return Progression(name, tuple((between(tonic, c.root), c.shape) for c in cs))


# The forms of the Jazz tab's figure J4, in a major key (on 12 notes); the twelve-bar forms are the Blues tab's
# (BLUES_FORMS). The turnaround I vi ii V and two of its
# substitutes, the applied VI7 and the tritone substitutes of both dominants (Open Music Theory, version 2, "ii-V-I"
# and "Substitutions", pp. 546-547, 558); a chain of dominants, each the V of the next, back to I (M. J. Steedman, "A
# Generative Grammar for Jazz Chord Sequences", Music Perception 2(1), 1984, Rule 3 applied again and again, pp.
# 63-64); the cycle of keys a major third apart
# (`coltrane_cycle`); rhythm changes, an A section and the bridge of the 32-bar AABA form, after the blues the most
# common changes (M. Levine, The Jazz Theory Book, Sher Music, 1995, ch. 11, p. 237): the A section I vi ii V, I vi ii V,
# I I7 IV iv, I vi ii V (Fig. 11-1, p. 238), and the bridge, four dominants two bars each round the cycle of fifths
# (p. 243; its numerals III7 VI7 II7 V7 ours), back to I; sevenths ours: maj7 on I and IV, m7 on vi, ii and iv
FORMS: tuple[Progression, ...] = (
    _p("Imaj7 vi7 ii7 V7", (0, "maj7"), (9, "m7"), (2, "m7"), (7, "7"), (0, "maj7")),
    _p("Imaj7 VI7 ii7 V7", (0, "maj7"), (9, "7"), (2, "m7"), (7, "7"), (0, "maj7")),
    _p("Imaj7 ♭III7 ii7 ♭II7", (0, "maj7"), (3, "7"), (2, "m7"), (1, "7"), (0, "maj7")),
    _p("III7 VI7 II7 V7 Imaj7", (4, "7"), (9, "7"), (2, "7"), (7, "7"), (0, "maj7")),
    _from_home("Coltrane changes", coltrane_cycle(PitchClass(0)), PitchClass(0)),
    _p("Rhythm changes, A and bridge", (0, "maj7"), (9, "m7"), (2, "m7"), (7, "7"), (0, "maj7"), (9, "m7"), (2, "m7"), (7, "7"),
       (0, "maj7"), (0, "7"), (5, "maj7"), (5, "m7"), (0, "maj7"), (9, "m7"), (2, "m7"), (7, "7"),
       (4, "7"), (9, "7"), (2, "7"), (7, "7"), (0, "maj7")),
)


def progression(p: Progression, tonic: PitchClass) -> list[Chord]:
    """The progression's chords on a home note."""
    return [Chord(up(tonic, d), s) for d, s in p.chords]


def steps(p: Progression, tonic: PitchClass) -> list[Change]:
    """Each move of the progression on `tonic`, as `change` gives it (chords of different sizes too)."""
    cs = progression(p, tonic)
    return [change(a, b) for a, b in itertools.pairwise(cs)]


# ---------- guide tones ----------

# The guide tones of a chord, as jazz players voice it: its third and its seventh, the two notes that say what kind of
# chord it is and that move by the smallest steps from chord to chord (D. Tymoczko, A Geometry of Music, 2011, §10.1,
# p. 353, the voicings of a ii-V-I). Where a
# shape has no third, its suspended note takes the third's place (sus4 the fourth, sus2 the second); where it has no
# seventh, the sixth does (C6: E and A, as jazz charts use a sixth chord in a seventh's place) or the diminished
# seventh (C°7: E♭ and A). Distances on the 12-note clock, the first held of each list.
GUIDE_THIRDS: tuple[Interval, ...] = (Interval(4), Interval(3), Interval(5), Interval(2))
GUIDE_SEVENTHS: tuple[Interval, ...] = (Interval(10), Interval(11), Interval(9))


def guide_tones(c: Chord) -> list[PitchClass]:
    """The chord's guide tones, its third then its seventh, those it has: C7 E B♭; Cmaj7 E B; Cm7 E♭ B♭; Cø7 E♭ B♭;
    C°7 E♭ A; C6 E A; C9 E B♭ (the ninth is colour); Cadd9 and C E (no seventh); Csus4 F; Caug E."""
    held = {between(c.root, x) for x in notes(c)}
    picked = [next((d for d in ds if d in held), None) for ds in (GUIDE_THIRDS, GUIDE_SEVENTHS)]
    return [up(c.root, d) for d in picked if d is not None]


def guide_steps(p: Progression, tonic: PitchClass) -> list[list[triads.VoiceMove]]:
    """Each move of the progression on `tonic`, guide tones only: the voices that move from one chord's guide tones
    to the next's (triads.voices: a tone both hold stays). ii7 V7 Imaj7 in C: Dm7 F C to G7 F B, C→B down a half step,
    F stays; then to Cmaj7 E B, F→E down a half step, B stays: the two lines C B B and F F E."""
    cs = progression(p, tonic)
    return [triads.voices(guide_tones(a), guide_tones(b)) for a, b in itertools.pairwise(cs)]


# ---------- tensions and avoid notes ----------

# A chord's tensions in a key: the notes of the key's scale that the chord does not hold, the colour a player may add
# above it (the 9th, 11th and 13th, sharp or flat as the scale has them). An **avoid note** is one of them a half step
# above a note of the chord: it rubs against the note under it and pulls to resolve onto it (F over Cmaj7, a half step
# above E; C over G7, above B). The rule: D. Tymoczko, A Geometry of Music, 2011, §10.1, p. 354, after M. Levine,
# The Jazz Piano Book, 1989. The scale of a chord here is the key's own (the chord's mode on its root, for a chord
# of the key); a chord with a note outside the key gets none. The names of the distances above the root are for the
# 12-note clock (TENSION_NAMES); the half step that makes an avoid note is a step on any clock.
TENSION_NAMES: dict[int, str] = {1: "♭9", 2: "9", 3: "♯9", 4: "3", 5: "11", 6: "♯11", 7: "5", 8: "♭13", 9: "13", 10: "♭7",
                                 11: "7"}


class Tension(NamedTuple):
    """A note of the scale the chord does not hold: the note, its name above the root (TENSION_NAMES) and whether it
    is an avoid note (a half step above a note of the chord)."""
    note: PitchClass
    name: str
    avoid: bool


def tensions(c: Chord, scale: Sequence[PitchClass]) -> list[Tension] | None:
    """The chord's tensions in the scale `scale`, by their distance above the root; None when the chord holds a note
    outside the scale. In C major: Cmaj7 9, 11 (avoid), 13; Dm7 9, 11, 13; G7 9, 11 (avoid), 13; Em7 ♭9 (avoid),
    11, ♭13 (avoid); Fmaj7 9, ♯11, 13; Am7 9, 11, ♭13 (avoid); Bø7 ♭9 (avoid), 11, ♭13."""
    held = notes(c)
    if not all(x in scale for x in held):
        return None
    out = [Tension(x, TENSION_NAMES[int(between(c.root, x))], any(between(h, x) == Interval(1) for h in held))
           for x in scale if x not in held]
    return sorted(out, key=lambda t: int(between(c.root, t.note)))


def key_tensions(c: Chord, tonic: PitchClass, mode: ScaleName) -> list[Tension] | None:
    """The chord's tensions in the mode on `tonic` (tensions over the mode's notes)."""
    return tensions(c, [up(tonic, d) for d in scales.steps(mode)])


# ---------- upper structures ----------

# An **upper structure**: a major or minor triad played above a dominant seventh chord, the left hand on its root (or
# its guide tones), so that the triad's notes the chord does not hold are its tensions. The nine of the shorthand
# notation, each named by the triad's root above the dominant's (capitals major, small letters minor) with the triad's
# distance above the root and its shape: over C7, USII is D (9, ♯11, 13), US♭III E♭ (♯9), US♭V G♭ (♭9, ♯11), US♭VI A♭
# (♯9, ♭13), USVI A (♭9, 13), USi Cm (♯9), US♭ii D♭m (♭9, ♭13), US♭iii E♭m (♯9, ♯11), US♯iv F♯m (♭9, ♯11, 13).
# Source: M. Levine, The Jazz Piano Book, Sher Music, 1989, ch. 14 "Upper Structures", pp. 109-124: a triad over the
# dominant's tritone, named by its distance from the root, p. 109; the basic four II, ♭VI, VI, ♯iv, Fig. 14-2, p. 109
# (II, ♭VI and VI the most played, p. 110); five more, ♭III, ♭V, i, ♭ii, ♭iii, Fig. 14-12, pp. 117-118 (♭V, ♭ii and ♭iii
# want the root, p. 117); the chart Fig. 14-14, p. 119. The tensions are computed, not copied; they agree with his.
# Distances on the 12-note clock.
UPPER_STRUCTURES: tuple[tuple[str, Interval, Shape], ...] = (
    ("II", Interval(2), ""), ("♭III", Interval(3), ""), ("♭V", Interval(6), ""), ("♭VI", Interval(8), ""),
    ("VI", Interval(9), ""), ("i", Interval(0), "m"), ("♭ii", Interval(1), "m"), ("♭iii", Interval(3), "m"),
    ("♯iv", Interval(6), "m"))


class Upper(NamedTuple):
    """An upper structure over a dominant seventh: its label (UPPER_STRUCTURES), the triad, and the triad's notes the
    chord does not hold, by their distance above the chord's root (its tensions), with their names (TENSION_NAMES)."""
    label: str
    triad: Chord
    tensions: list[PitchClass]
    names: list[str]


def upper_structures(root: PitchClass) -> list[Upper]:
    """The nine upper structures over the dominant seventh on `root`, in UPPER_STRUCTURES' order. On C7: USII D, its
    tensions D F♯ A (9 ♯11 13); US♭III E♭, only E♭ (♯9), its G and B♭ being the chord's fifth and seventh."""
    dom = notes(Chord(root, "7"))
    out = []
    for label, d, shape in UPPER_STRUCTURES:
        triad = Chord(up(root, d), shape)
        extra = sorted((x for x in notes(triad) if x not in dom), key=lambda x: int(between(root, x)))
        out.append(Upper(label, triad, extra, [TENSION_NAMES[int(between(root, x))] for x in extra]))
    return out


# ---------- Gollin's sevenths in three dimensions ----------

# E. Gollin's three-dimensional Tonnetz ("Some Aspects of Three-Dimensional Tonnetze", Journal of Music Theory 42/2,
# 1998, pp. 196-198): a lattice of points, each a note, three axes of a major third, a fifth and a minor seventh (4, 7
# and 10 half steps), so that the point (i, j, k) from `origin` is the note 4i + 7j + 10k half steps above it. Each
# point and its three neighbours up the axes make a tetrahedron "up", a dominant seventh (from C: C E G B♭, C7); in each
# unit cube the four corners away from its first corner q, q + x + y, q + x + z, q + y + z and q + x + y + z, make one
# "down", a half-diminished seventh on the note of q + x + y (from C: B D F A, Bø7). Gollin's moves between them are
# flips across an edge or a corner (pp. 199-200); C7 to Eø7 keeps three notes, C up a whole step to D (S. Cannas, S.
# Antonini, L. Pernazza, MCM 2017, Remark 3, p. 21, which calls it Gollin's flip that keeps three notes). The
# axes are distances on the 12-note clock; in this lattice two tetrahedra share at most an edge
# (two points), never a face, even where their chords share three notes (the figure's block, docs/chains.html).
GOLLIN_AXES: tuple[Interval, Interval, Interval] = (Interval(4), Interval(7), Interval(10))
GOLLIN_SHAPES: tuple[Shape, Shape] = ("7", "m7♭5")   # the tetrahedra up and down
Point = tuple[int, int, int]


def gollin_note(point: Point, origin: PitchClass) -> PitchClass:
    """The note at `point` of Gollin's lattice from `origin` at (0, 0, 0): (1, 0, 0) E, (0, 1, 0) G, (0, 0, 1) B♭ from C,
    (1, 1, 0) B; negative steps go down the axes."""
    note = origin
    for n, d in zip(point, GOLLIN_AXES, strict=True):
        note = up(note, interval(int(d) * n))
    return note


def gollin_chord(corner: Point, down: bool, origin: PitchClass) -> Chord:
    """The chord of a tetrahedron of the unit cube whose first corner is `corner`: up, the dominant seventh on the
    corner's note (C7 at the origin from C); down, the half-diminished seventh on the note of corner + x + y (Bø7)."""
    i, j, k = corner
    if down:
        return Chord(gollin_note((i + 1, j + 1, k), origin), GOLLIN_SHAPES[1])
    return Chord(gollin_note(corner, origin), GOLLIN_SHAPES[0])


class Flip7(NamedTuple):
    """A dominant or half-diminished seventh reached from another of these: the chord, the notes kept (in the first
    chord's order) and the voices that move (triads.voices: each by the shorter way round)."""
    chord: Chord
    kept: list[PitchClass]
    moves: list[triads.VoiceMove]


def seventh_flips(c: Chord) -> list[Flip7] | None:
    """The dominant and half-diminished sevenths sharing three notes with `c`, then those sharing two, each group by
    root counted up from c's, then 7 before ø7; None when `c` is neither a 7 nor a ø7. From C7: Eø7 keeps C's E G B♭,
    C up a whole step to D; then E♭7, F♯7, A7, Cø7, C♯ø7, F♯ø7, Gø7, Aø7, B♭ø7 keep two. From Eø7: C7 alone keeps three
    (D down a whole step to C), nine keep two."""
    if c.shape not in GOLLIN_SHAPES:
        return None
    own = notes(c)
    others = sorted((d for d in ALL if d.shape in GOLLIN_SHAPES and d != c),
                    key=lambda d: (int(between(c.root, d.root)), GOLLIN_SHAPES.index(d.shape)))
    out = []
    for keep in (3, 2):
        for d in others:
            kept = [x for x in own if x in notes(d)]
            if len(kept) == keep:
                out.append(Flip7(d, kept, triads.voices(own, notes(d))))
    return out


# ---------- the blues ----------

class BluesForm(NamedTuple):
    """A twelve-bar form of the Blues tab: its name and its twelve bars, each one or two chords, every chord a distance
    above the home note and a shape."""
    name: str
    bars: tuple[tuple[tuple[Interval, Shape], ...], ...]


def _bars(name: str, *bars: tuple[tuple[int, Shape], ...]) -> BluesForm:
    assert len(bars) == 12 and all(len(b) in (1, 2) for b in bars)
    return BluesForm(name, tuple(tuple((Interval(d), s) for d, s in b) for b in bars))


_I7, _IV7, _V7 = ((0, "7"),), ((5, "7"),), ((7, "7"),)
# The Blues tab's twelve-bar forms (docs/blues.html), each chord a distance above the home note (on 12 notes), the
# chord symbols those of the figures cited, transposed to the home note and spelled as the repository spells chords;
# the forms are generic, the tunes the figures come from left out. M. Levine, The Jazz Theory Book, Sher Music, 1995,
# ch. 10 "The Blues", pp. 219-236:
#   - the basic blues, three dominant sevenths, I7 four bars, IV7 two, I7 two, V7 IV7 I7 I7 (Fig. 10-2, p. 221);
#   - the quick change, as the blues of the 1930s: IV7 in bar 2 and V7 in bar 12 (Fig. 10-3, p. 221);
#   - the minor blues (Fig. 10-5, p. 224): i i i I7 | iv iv i i | ♭VI7 V7 i V7, bars 9-11 ♭VI V I in place of V IV I
#     (p. 225); his i and iv are plain minor chords and his I7 and last V7 altered: drawn here as m7 and plain 7 (ours);
#   - the bebop blues (Fig. 10-4, p. 222): a tritone-sub two-five ♭ii7 ♭V7 to IV in bar 4, two-fives falling by half
#     steps in bars 6-8 (iv7 ♭VII7, iii7 vi7, ♭iii7 ♭VI7), the ii-V-I of bars 9-11 and the turnaround I7 VI7 ii7 V7;
#   - the descending blues, "Bird blues" by its common name (Fig. 10-9, p. 228, in F there): Imaj7 for the usual I7,
#     roots falling through bars 1-9, two-fives throughout; its bar 11 is a plain major chord, as he writes it.
# The jazz blues: Steedman's twelve bars (M. J. Steedman, "A Generative Grammar for Jazz Chord Sequences", Music
# Perception 2(1), 1984) from his skeleton (Rule 0, p. 61) by his rules: IV in bar 2 (Rule 2, p. 61), the ii-V before
# IV in bar 4 and the dominants before ii in bars 8 and 11 (Rule 3, p. 63), the passing ♯iv°7 in bar 6 (Rule 6,
# p. 68), sevenths throughout (the optional rules, p. 69). It differs from the bebop blues in bar 4 (v7 I7, the plain
# two-five to IV, not its tritone sub), bar 6 (the passing ♯iv°7, not iv7 ♭VII7) and bars 7-8 (I7 VI7, not the falling
# two-fives). Open Music Theory, version 2, "Blues Harmony", pp. 569-572: all dominant sevenths that fit no one key
# (p. 569), i and iv minor sevenths with V a dominant in the minor blues (p. 570), two-fives added in the jazz blues
# (p. 571).
BLUES_FORMS: tuple[BluesForm, ...] = (
    _bars("Basic blues", _I7, _I7, _I7, _I7, _IV7, _IV7, _I7, _I7, _V7, _IV7, _I7, _I7),
    _bars("Quick change", _I7, _IV7, _I7, _I7, _IV7, _IV7, _I7, _I7, _V7, _IV7, _I7, _V7),
    _bars("Minor blues", ((0, "m7"),), ((0, "m7"),), ((0, "m7"),), _I7, ((5, "m7"),), ((5, "m7"),), ((0, "m7"),),
          ((0, "m7"),), ((8, "7"),), _V7, ((0, "m7"),), _V7),
    _bars("Jazz blues", _I7, _IV7, _I7, ((7, "m7"), (0, "7")), _IV7, ((6, "dim7"),), _I7, ((9, "7"),), ((2, "m7"),), _V7,
          ((0, "7"), (9, "7")), ((2, "m7"), (7, "7"))),
    _bars("Bebop blues", _I7, _IV7, _I7, ((1, "m7"), (6, "7")), _IV7, ((5, "m7"), (10, "7")), ((4, "m7"), (9, "m7")),
          ((3, "m7"), (8, "7")), ((2, "m7"),), _V7, ((0, "7"), (9, "7")), ((2, "m7"), (7, "7"))),
    _bars("Bird blues", ((0, "maj7"),), ((11, "m7♭5"), (4, "7")), ((9, "m7"), (8, "7")), ((7, "m7"), (0, "7")), _IV7,
          ((5, "m7"), (10, "7")), ((4, "m7"), (9, "7")), ((3, "m7"), (8, "7")), ((2, "m7"),), _V7, ((0, ""), (9, "7")),
          ((2, "m7"), (7, "7"))),
)


def blues_bars(f: BluesForm, tonic: PitchClass) -> list[list[Chord]]:
    """The form's twelve bars on a home note, each its chords: the basic blues on C, C7 C7 C7 C7 F7 F7 C7 C7 G7 F7 C7
    C7, a chord a bar."""
    return [[Chord(up(tonic, d), s) for d, s in bar] for bar in f.bars]


# The scales the Blues tab plays over the changes, from scales.SCALES: the blues scale, 1 ♭3 4 ♯4 5 ♭7 (C E♭ F F♯ G
# B♭: Levine, The Jazz Theory Book, Fig. 10-1, p. 219, and Fig. 10-11, p. 231; played over the I7, IV7 and V7 of the
# basic blues alike, p. 233), and its rotation the major blues scale, 1 2 ♭3 3 5 6 (Open Music Theory, version 2,
# "Blues Melodies and the Blues Scale", pp. 573-575).
BLUES_SCALES: tuple[ScaleName, ...] = ("blues", "major blues")


def blues_scale(tonic: PitchClass, name: ScaleName = "blues") -> list[PitchClass]:
    """The scale on `tonic`, upwards from it: C blues C E♭ F F♯ G B♭."""
    return [up(tonic, d) for d in scales.SCALES[name][0]]


class BlueNote(NamedTuple):
    """A note of a blues scale over a chord: the note, its name above the chord's root ("1" the root, else
    TENSION_NAMES) and its role: "chord" (a note of the chord), "rub" (a half step from a note of the chord, either
    way) or "tension" (neither)."""
    note: PitchClass
    name: str
    role: str


def blue_notes(c: Chord, tonic: PitchClass, name: ScaleName = "blues") -> list[BlueNote]:
    """Each note of the blues scale on `tonic` (blues_scale), in its order, over the chord. Over C7 in C, C G B♭ are the
    chord's; E♭ (♯9, a half step below its E), F (11, above E) and F♯ (♯11, below G) rub: Levine's dissonances
    (The Jazz Theory Book, p. 233); over F7 only G (9) is a plain tension. Which notes rub is our rule, a half step
    either way (Tymoczko's avoid note, A Geometry of Music, §10.1, p. 354, is only the half step above); the half step
    is a step on any clock."""
    held = notes(c)
    out = []
    for x in blues_scale(tonic, name):
        d = int(between(c.root, x))
        role = ("chord" if x in held else
                "rub" if any(between(h, x) == Interval(1) or between(x, h) == Interval(1) for h in held) else "tension")
        out.append(BlueNote(x, TENSION_NAMES.get(d, "1"), role))
    return out
