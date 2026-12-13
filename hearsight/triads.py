"""Major and minor triads, the three flips of neo-Riemannian theory (P, L, R), and the cycles two of them walk.

A triad is its root and whether it is major: C major is (0, True), A minor (9, False); there are 24 (`TRIADS`).
Each flip keeps two notes of the triad and moves the third one by a step, to its mirror image
through the two that stay, and turns major into minor or minor into major:

  P  parallel       keeps root and fifth, moves the third a half step:   C -> Cm (E to E♭)
  L  leading tone   major: keeps third and fifth, the root goes down a half step: C -> Em (C to B);
                    minor: keeps root and third, the fifth goes up a half step:   Cm -> A♭ (G to A♭)
  R  relative       major: keeps root and third, the fifth goes up a whole step:  C -> Am (G to A);
                    minor: keeps third and fifth, the root goes down a whole step: Cm -> E♭ (C to B♭)

Each flip undoes itself, and chaining them reaches every triad (L then R is a fifth up from a major triad). A word of flips is
applied left to right (`run`). Between two triads, `held` gives the notes kept and `leaving` the note that goes.

The cycles. Alternating two flips walks a closed path (`cycle`): the first flip, then the second, and so on until
the start comes back. Two flips one after the other move a triad by a fixed distance (`moved_by`, from a major
triad; from a minor one the same distance the other way): P then L a major third down, P then R a minor third up,
L then R a fifth up. So a cycle has twice as many chords as that distance takes to come round
(best_layout.comes_back: 3 major thirds, 4 minor thirds, 12 fifths), and the 24 triads split into cycles of one
length (`cycles`):

  P and L   6 chords, 4 cycles    C Cm A♭ A♭m E Em            notes 0 3 4 7 8 11, the augmented scale
  P and R   8 chords, 3 cycles    C Cm E♭ E♭m F♯ F♯m A Am     notes 0 1 3 4 6 7 9 10, the half-whole diminished
  L and R   24 chords, 1 cycle    C Em G Bm D F♯m A ...       every note: up the circle of fifths

A cycle's notes are that symmetric scale (scales.SYMMETRIC, scales.symmetric_named) on the root of any of its
chords, and on no other note, and its chords are exactly the major and minor triads whose notes all lie in the
scale. From a minor triad the same two flips walk the same cycle the other way round. In the L and R cycle walked
up the fifths (R first from a minor chord), the six chords from a minor chord on are the six major and minor chords
of one major key: Dm F Am C Em G, those of C major (checked on the 12 keys). `along` names the cycle walked along
a distance (a fifth, a major or a minor third, up or down): on the Tonnetz layout the row of triangles along a line
of pads is that cycle (hearsight/pads.py, `strip`).

This is a copy of the spec, spec/lean/MusicSpec/Triads.lean, with its names and shapes: `Triad` is
`PC × Bool` (root, is major); `P`, `L`, `R`, `notes`, `run`, `held` and `leaving` are the Lean definitions,
`TRIADS` its `triads`, `cycle` and `cycles` its `Op.cycle` and `Op.cycles` (their length `cycleLength`). The
properties above are proved there (the move of two flips for a clock of any size and the lengths in Clock.lean,
the scales and the keys in Symmetric.lean, the rows of pads in Pads.lean); scripts/spec_test.py compares P, L, R,
the notes, the cycles, the split and the notes kept and leaving with the spec on all 24 triads, so the proofs hold
for this code too. `moved_by` is Clock.lean's `movedBy` (proved to be the move of every major triad, the other way
for a minor one: `two_flips_transpose`), not compared by a table; `along` has no Lean definition; both are checked
by scripts/theory_props_test.py against the cycles and the rows of triangles on the pads. The
Lean file's other definitions (transposition T, inversion I) have no copy here; the fewest flips between two triads is
`flips` below (Change.lean's `flipSteps`).

Three more flips, each a chain of three of P, L, R (Open Music Theory, "Neo-Riemannian Triadic Progressions",
pp. 512-522): S, slide (C -> C♯m: keeps the third, L P R), N, Nebenverwandt (C -> Fm: keeps one note, R L P), H, hexpole
(C -> A♭m: keeps none, P L P); each undoes itself (`MORE`, `CHAINS`). One more that keeps one note, R′ (C -> Gm: keeps
the fifth, L R P; R. Morris's name, as quoted by G. Capuzzo), and the 12 triads that share a note with a triad, each
with what it keeps and its short name (`sharing`: its three flips by a side of its triangle on the Tonnetz, and nine
by a corner, N, S, R′ and six words of two flips); these two are tested, not yet in the spec. How far apart two chords are (`half_steps`): the
fewest half steps their notes move in all, the best pairing taken: P and L 1, R, S and N 2, H 3, and never more than 6
(C to D). It is a distance, proved on the 28 chords below.

The augmented triads (`Augmented`: three notes a major third apart, 4 of them, `AUGMENTED`) join the cycles of P and L.
One half step from an augmented triad lie six triads, its Weitzmann region (`region`): lowering one of its notes gives
a major triad, raising one a minor triad (C+: C, E, A♭ and C♯m, Fm, Am). The four regions hold each triad once
(`region_of`). R, S and N stay inside a region, through its augmented triad, one half step in and one out; P and L leave
it. A region's three major triads are those of one P and L cycle, its three minor ones those of the next, so the four
augmented triads join the four cycles into a ring (`ring`: C+, E♭+, D+, D♭+). With a line for every move of one note by
a half step (`neighbours`) the 28 chords (`DANCE`) are the Cube Dance, and a shortest way along it (`path`) is exactly
`half_steps` long. Using all three of P, L, R in turn (`walk`) goes round the six triads that hold one note
(`holding`), the note its first two flips both keep (`kept_by`): the PLR cycle. Two triads whose roots are a third apart are mediants of grade 1, 2 or 3 ("Mediants",
pp. 1142-1146), by the notes they share (`mediant_grade`). The spec of these is spec/lean/MusicSpec/Augmented.lean,
compared by scripts/spec_test.py (more.tsv, halfsteps.tsv, regions.tsv, ring.tsv, dance.tsv, walks.tsv,
mediants.tsv). R′ and the twelve triads that share a note with one (`R_prime`, `sharing`): spec/lean/MusicSpec/Sharing.lean
(rprime.tsv, sharing.tsv).

H, the far side of the cycle (`all_half_steps`, `hexatonic`, `faces`, `joined`, `opposite`): of the 24 triads, three
are reached from a triad with every note moving a half step: a half step up, a half step down, and H, the only one of
the other kind. A triad and its H share no note and together hold the six notes of their P and L cycle. Those six are
the corners of an octahedron (two joined when one of its faces holds both), whose 8 faces are the cycle's six triads
and its two augmented triads; each note's opposite corner is a half step away, and H sends each note to its opposite,
each face to the opposite face. The spec is spec/lean/MusicSpec/Pole.lean (pole.tsv).

The chords a half step away (`largest_step`, `NEAR`, `near`): how far the note that moves most goes, the best pairing
taken, is a distance as half_steps is. From every triad nine triads are reached with each note moving at most a half
step: P and L (one note), S, N, PL and LP (two, through its augmented triad), H and a half step up or down (all three).
With at most two half steps in all instead, seven: P, L, R, S, N, PL, LP. The spec is spec/lean/MusicSpec/Near.lean
(near.tsv).

The mirror (`MIRRORS`, `mirror_of`, `mirror`, `mirror_augmented`, `home_mirror`, `flip_mirror`; the note level is
pitch.reflect): a mirror swaps two notes and turns the clock over, so it turns every chord upside down, major to minor.
There are 12, one for each image of C. It commutes with every flip and every word of flips (the flips are mirrors too,
each the one swapping the two notes it keeps, a mirror that moves with the chord), keeps half_steps and the notes two
chords share, and permutes the augmented triads. The one swapping the home chord's root and fifth is the "negative
harmony" of the key. The spec is spec/lean/MusicSpec/Mirror.lean (mirror.tsv, mirrorflips.tsv).

The name of a change of chord (`move_between`, `NAMED`): the one of the seven moves P, L, R, S, N, H, R′ that leads
from the first triad to the second, else the two written from C, the first on C ("C G" a fifth up, "Cm B♭" from a
minor chord to the major a whole step down). The seven never lead to the same triad, each changes the kind, so the
seven moves name 7 of the 12 triads of the other kind, and the same move undoes itself: S from C and S from C♯m.
Used to count how often each move is used in chord charts (scripts/move_count.py). The spec is
spec/lean/MusicSpec/MoveNames.lean (movenames.tsv).

Changing a chord (`flips`, `voice_leading`, `change_name`, `change_label`, `Change`, `changes`, `MEASURES`, `distance`, `ranked`): the
23 other triads seen from one, each by four measures that disagree beyond the nearest: the notes kept, the half
steps (grouped by the note that moves most, a half step for the nine of `near`, then by the half steps in all), the
fewest flips, and the fewest steps with fifths (`steps_with_fifths`: P, L, R or the same kind a fifth up or down each
one step, C. Krumhansl's count of 1998, `fifth_path` one shortest way). C to F is 2 flips but 3 half steps and 1 step
with fifths, C to Fm 3 flips but 2 half steps. From every triad the groups of each measure have the same sizes, the
flips at most 5, the half steps at most twice the flips, the steps with fifths at most 4, never more than the flips
and never less than half of them. The spec is spec/lean/MusicSpec/Change.lean (change.tsv) and FifthSteps.lean
(fifthsteps.tsv); `voice_leading`, the pairing of the voices that move, and `fifth_path_names` are tested only.

The diminished seventh chords between the P and R cycles (`Diminished`, `DIMINISHED`, `dim_region`, `dim_ring`, `OCTA`,
`octa_neighbours`, `octa_steps`, `octa_path`, `octatonic`, `square_faces`, `edge`, `far`): what the augmented triads
are to the P and L cycles, the three diminished seventh chords (four notes a minor third apart) are to the P and R
cycles. Each triangle of the Tonnetz has one side on a line of minor thirds, so each triad shares two notes with one
diminished seventh chord, its region (8 triads: the major triads whose dominant seventh is a half step under it, the
minor ones whose minor sixth chord is a half step over it; C and Cm for C♯°7 and C°7). A region's major triads are
those of one P and R cycle, its minor triads those of the next, so the three chords join the three cycles into a ring,
C°7, D°7, C♯°7; with a line for P, for R and from a triad to its diminished seventh chord, the 27 chords make the ring
walked by `octa_path`, `octa_steps` lines long. L crosses a line of minor thirds: C and Em share C♯°7. The eight notes of
a P and R cycle (`octatonic`, the half-whole diminished scale) are the corners of a square antiprism (`square_faces`:
its eight triads and its two diminished seventh chords as squares; `edge`), as the six of a P and L cycle are the
corners of an octahedron; the far chord of the cycle (`far`, four flips either way) is the tritone away, a half turn
of the solid. Not taken from a source: the spec is spec/lean/MusicSpec/Octatonic.lean (octatonic.tsv, octa.tsv).

Tours (`met`, `is_tour`, `TOURS`, `tour_moves`, `tour`, `is_triad_tour`, `tours`, `least_turn`, `tour_kinds`,
`repeating_tours`, `major_keys`, `key_stretch`): a walk on any graph of chords that meets every chord once and comes
back, a Hamiltonian cycle, given by its start and its word of moves. With P, L and R on the 24 triads a word that
tours from one triad tours from every triad (P, L, R commute with the transpositions and the inversion), so a tour is
its word: L R, the circle of fifths with the relative minors (R. Cohn, JMT 41/1, 1997, p. 36), and four that repeat
with all three flips, P R L R, P L P L R L, P R P R P R L R and P R P R L R L R, the guide's five (`TOURS`). Counted
here, not taken from a source: 62 tours (Hamiltonian cycles) of the P, L, R graph, 124 words from each triad, 8 up to
where they start and which way round (G. Albini and M. P. Bernardi, MCM 2017, p. 224, give none: they point to
Albini and Antonini 2009, not read). `key_stretch` names the stretches of a tour that lie in one major key. The spec is
spec/lean/MusicSpec/Tours.lean (tours.tsv); the count, the kinds and `key_stretch` are tested only
(scripts/theory_props_test.py).

Limits: major and minor triads only; a seventh, sus or diminished chord has no flips here, and an augmented triad
only its region and its place in the Cube Dance. The distances in the definitions (a third of 3 or 4 semitones, a fifth of 7, L's and R's
root moves of 8, 4, 9 and 3) and the 24 triads are those of the 12-note clock; on another clock the shapes and the
flips are the ones of spec/lean/MusicSpec/Clock.lean (`flipThrough`), not these numbers.

Standard library only.
"""

import itertools
from collections.abc import Callable, Sequence
from typing import Literal, NamedTuple, TypeVar

from hearsight.pitch import (FIFTH, FLAT_NAMES, MAJOR_THIRD, MINOR_THIRD, NATURAL, SHARP_NAMES, TRIAD_QUALITY, Interval, PitchClass,
                            between, chord_notes, interval, reflect, up)
from hearsight.theory import numeral


class Triad(NamedTuple):
    """A major or minor triad: (root, is major). Lean: `Triad := PC × Bool`."""
    root: PitchClass
    major: bool


def P(t: Triad) -> Triad:
    """Parallel: the same root, major <-> minor (C <-> Cm)."""
    return Triad(t.root, not t.major)


def L(t: Triad) -> Triad:
    """Leading-tone exchange: major to the minor a major third up (C -> Em), minor to the major a
    major third down (Cm -> A♭; 8 semitones up)."""
    if t.major:
        return Triad(up(t.root, Interval(4)), False)
    return Triad(up(t.root, Interval(8)), True)


def R(t: Triad) -> Triad:
    """Relative: major to the minor a minor third down (C -> Am; 9 semitones up), minor to the
    major a minor third up (Am -> C)."""
    if t.major:
        return Triad(up(t.root, Interval(9)), False)
    return Triad(up(t.root, Interval(3)), True)


def notes(t: Triad) -> list[PitchClass]:
    """Root, third, fifth: C major is [0, 4, 7], A minor [9, 0, 4] (the chord qualities "" and "m"
    of hearsight/pitch.py, as for the chords of a mode, hearsight/modes.py)."""
    return chord_notes(t.root, "" if t.major else "m")


Flip = Literal["P", "L", "R"]
# The flips by letter (Lean: `Op` and `Op.apply`)
FLIPS: dict[Flip, Callable[[Triad], Triad]] = {"P": P, "L": L, "R": R}
# The three cycles, each by its two flips, the one taken first first: P and L, P and R, L and R
PAIRS: tuple[tuple[Flip, Flip], ...] = (("P", "L"), ("P", "R"), ("L", "R"))
# On 12 notes (their names): the 24 triads, by root from C, the major one first (Lean: `triads`)
TRIADS: tuple[Triad, ...] = tuple(Triad(PitchClass(r), major) for r in range(len(SHARP_NAMES)) for major in (True, False))


def run(word: Sequence[Flip], t: Triad) -> Triad:
    """The triad a word of flips leads to, applied left to right: run(["L", "R"], C) is G, a fifth up."""
    for letter in word:
        t = FLIPS[letter](t)
    return t


def cycle(first: Flip, second: Flip, start: Triad) -> list[Triad]:
    """The triads met alternating two flips, `first` first, from `start` until it comes back (not listed again):
    P and L from C are C, Cm, A♭, A♭m, E, Em; L and R from C go up the circle of fifths, C, Em, G, Bm, D..."""
    met = [start]
    t = FLIPS[first](start)
    while t != start:
        met.append(t)
        t = FLIPS[(first, second)[(len(met) - 1) % 2]](t)
    return met


def cycles(first: Flip, second: Flip) -> list[list[Triad]]:
    """The 24 triads split into the cycles of two flips, each triad once: each cycle from the first triad of TRIADS
    it holds. 4 cycles of P and L, 3 of P and R, 1 of L and R."""
    split: list[list[Triad]] = []
    for t in TRIADS:
        if not any(t in c for c in split):
            split.append(cycle(first, second, t))
    return split


def held(a: Triad, b: Triad) -> list[PitchClass]:
    """The notes of `a` that `b` keeps, in `a`'s order: C and G from C to Cm."""
    return [x for x in notes(a) if x in notes(b)]


def leaving(a: Triad, b: Triad) -> list[PitchClass]:
    """The notes of `a` that `b` drops: E from C to Cm (one note between two triads a flip apart)."""
    return [x for x in notes(a) if x not in notes(b)]


def moved_by(first: Flip, second: Flip) -> Interval:
    """How far two flips, `first` then `second`, move a major triad's root: P then L 8 (a major third down), P then R 3
    (a minor third up), L then R 7 (a fifth up). From a minor triad the same distance the other way: not a
    transposition of the triads but J. Hook's schritt <+, k, -k> ("Uniform Triadic Transformations", JMT 46, 2002,
    p. 74; L then R is S7, p. 120 note 15; Clock.lean's `two_flips_transpose`). On the notes, two flips through fixed
    notes are a transposition (Clock.lean: `flipThrough_flipThrough_shift`)."""
    c = Triad(PitchClass(0), True)
    return between(c.root, run([first, second], c).root)


def along(step: int) -> tuple[Flip, Flip] | None:
    """The cycle of PAIRS whose two flips move a root by `step` semitones, up or down: a fifth (7 or 5) L and R, a
    major third (4 or 8) P and L, a minor third (3 or 9) P and R; None for another step."""
    return next((pair for pair in PAIRS if moved_by(*pair) in (interval(step), interval(-step))), None)


# ---------- three more flips, how far apart two chords are, and the augmented triads between the cycles ----------
#
# Source for the names and the rules (read): Open Music Theory, "Neo-Riemannian Triadic Progressions", pp. 512-522
# (S, N, H; the closeness of two triads as the half steps their notes move; the augmented triads, the Weitzmann
# regions, the Cube Dance, the PLR cycle) and "Mediants", pp. 1142-1146 (the three grades of chords a third apart).


def S(t: Triad) -> Triad:
    """Slide: keeps the third, moves the root and the fifth a half step, and turns major into minor: C -> C♯m (C E G to
    C♯ E G♯), C♯m -> C. Three flips: L, P, R (or R, P, L)."""
    if t.major:
        return Triad(up(t.root, Interval(1)), False)
    return Triad(up(t.root, Interval(11)), True)


def N(t: Triad) -> Triad:
    """Nebenverwandt ("neighbour-related"): keeps one note, moves the other two (the minor third of the minor triad) a
    half step: C -> Fm (C E G to C F A♭), Fm -> C. Three flips: R, L, P (or P, L, R)."""
    if t.major:
        return Triad(up(t.root, Interval(5)), False)
    return Triad(up(t.root, Interval(7)), True)


def H(t: Triad) -> Triad:
    """Hexpole: keeps no note, moves each of the three a half step: C -> A♭m (C down to C♭, E down to E♭, G up to A♭),
    A♭m -> C. Three flips: P, L, P (or L, P, L)."""
    if t.major:
        return Triad(up(t.root, Interval(8)), False)
    return Triad(up(t.root, Interval(4)), True)


More = Literal["S", "N", "H"]
# The three by letter, and the chain of P, L, R each is (both are proved: the chain read backwards is the same flip)
MORE: dict[More, Callable[[Triad], Triad]] = {"S": S, "N": N, "H": H}
CHAINS: dict[More, tuple[Flip, Flip, Flip]] = {"S": ("L", "P", "R"), "N": ("R", "L", "P"), "H": ("P", "L", "P")}


# ---------- the chords that share a note: R′, and the twelve round a triad ----------
#
# Sources (read): D. Kopp, Chromatic Transformations in Nineteenth-Century Music (Cambridge University Press, 2002),
# ch. 7, pp. 165-191: harmony built on chords that share a note, "common-tone tonality" (p. 165), and a move with no
# note in common as two moves through a chord between (pp. 176-179). R′ and the primed names: R. Morris,
# "Voice-Leading Spaces", Music Theory Spectrum 20/2 (1998), p. 186, as quoted by G. Capuzzo, "Neo-Riemannian Theory
# and the Analysis of Pop-Rock Music", Music Theory Spectrum 26/2 (2004), p. 178 and note 11 (Morris's article was not
# read here): L′ is N (C -> Fm), P′ is S (C -> C♯m), R′ (C -> Gm) is L R P or P R L; each keeps one note and moves the
# two others by a half step (L′, P′) or a whole step (R′). The spec of R′ and `sharing` is
# spec/lean/MusicSpec/Sharing.lean, compared by scripts/spec_test.py (rprime.tsv, sharing.tsv).


def R_prime(t: Triad) -> Triad:
    """R′ ("R prime"): keeps the fifth of a major triad (the root of a minor one), moves the two other notes a whole
    step and turns major into minor: C -> Gm (C down to B♭, E down to D, G kept), Gm -> C. Three flips: L, R, P (or P,
    R, L). 4 half steps in all, where S and N move 2."""
    if t.major:
        return Triad(up(t.root, Interval(7)), False)
    return Triad(up(t.root, Interval(5)), True)


# Its chain of P, L, R; P, R, L is the same move and no shorter word is (proved: RPrime_chains, RPrime_only_chains)
R_PRIME_CHAIN: tuple[Flip, Flip, Flip] = ("L", "R", "P")
# The moves that keep one note and change the kind, by the note they keep of a major triad: N its root, S its third,
# R′ its fifth (of a minor triad: N its fifth, S its third, R′ its root)
CORNERS: dict[str, Callable[[Triad], Triad]] = {"N": N, "S": S, "R′": R_prime}
# The six words of two different flips, read left to right as `run` reads them (LR: L then R)
TWO_FLIPS: tuple[tuple[Flip, Flip], ...] = tuple((a, b) for a in FLIPS for b in FLIPS if a != b)


class Sharing(NamedTuple):
    """A triad that shares a note with another (`sharing`): the triad, the notes of the other it keeps, in that one's
    order, and its short name."""
    triad: Triad
    kept: list[PitchClass]
    name: str


def sharing(t: Triad) -> list[Sharing]:
    """The 12 major and minor triads that share a note with `t`, on the Tonnetz the 12 triangles that touch its own:
    first by a side, keeping two notes, its three flips P, L, R; then by each corner in turn (root, third, fifth), the
    three that keep that note alone: the one of the other kind (N, S or R′, `CORNERS`) first, then the two of the same
    kind in TRIADS' order, each named by the word of two flips that reaches it (`TWO_FLIPS`). From C: Cm P, Em L, Am R;
    Fm N, F RL, A♭ PL (keeping C); C♯m S, E LP, A RP (keeping E); Gm R′, E♭ PR, G LR (keeping G). H keeps no note and
    is not among them. That these are all the triads sharing a note, each once, with every name true, is proved
    (Sharing.lean: `sharing_complete`, `sharing_names`); the words of two flips land on chords that keep one note on
    the 12-note clock (TRIADS)."""
    moves = [(f, FLIPS[f](t)) for f in FLIPS] + [(c, CORNERS[c](t)) for c in CORNERS] + \
        [(a + b, run((a, b), t)) for a, b in TWO_FLIPS]
    found = [Sharing(u, held(t, u), name) for name, u in moves]
    own = notes(t)
    # Python's sort keeps the order above among equals: P, L, R
    return sorted(found, key=lambda s: (-len(s.kept), own.index(s.kept[0]) if len(s.kept) == 1 else -1,
                                        s.triad.major == t.major, TRIADS.index(s.triad) if len(s.kept) == 1 else 0))


class Augmented(NamedTuple):
    """An augmented triad: three notes a major third apart, C E G♯. It is the same chord from each of its notes (C+, E+
    and A♭+ are one), so a root and a kind would name it three ways: it is named here once, by its note that comes
    first from C (`low`: C, D♭, D or E♭), and is not a `Triad`, which is major or minor. Lean: `Aug := Fin 4`."""
    low: PitchClass


# On 12 notes: three major thirds make the octave, so there are as many augmented triads as half steps in a major
# third, 4: C+, D♭+, D+, E♭+ (Lean: `augs`)
AUGMENTED: tuple[Augmented, ...] = tuple(Augmented(PitchClass(k)) for k in range(MAJOR_THIRD))
# A chord of the Cube Dance: a major or minor triad, or an augmented triad ("trichord": a chord of three notes)
Trichord = Triad | Augmented
# Its 28 chords: the 24 triads, then the 4 augmented triads (Lean: `dance`)
DANCE: tuple[Trichord, ...] = (*TRIADS, *AUGMENTED)


def chord_of(c: Trichord) -> list[PitchClass]:
    """The notes of a triad (`notes`) or of an augmented triad, from its low note up: C+ is [0, 4, 8]."""
    if isinstance(c, Augmented):
        return chord_notes(c.low, "aug")
    return notes(c)


def augmented(note: PitchClass) -> Augmented:
    """The augmented triad that holds a note: E (4) is in C+."""
    return next(a for a in AUGMENTED if note in chord_of(a))


def step(x: PitchClass, y: PitchClass) -> int:
    """How far one voice goes from `x` to `y`, the shorter way round: C to B 1, C to A 3, C to F♯ half the octave.
    Lean: `shortestDistance`, and `Clock.dist` on a clock of any size (spec/lean/MusicSpec/Shapes.lean)."""
    return min(between(x, y), between(y, x))


def pairings(xs: Sequence[PitchClass], ys: Sequence[PitchClass]) -> list[list[tuple[PitchClass, PitchClass]]]:
    """Every way to lead the voices of a chord `xs` to a chord `ys`, as pairs (from, to) in `xs`' order: with as many
    notes in each, every order of `ys` against `xs`; with fewer in one, some of its notes doubled first (one voice
    splitting in two, or two meeting on one note: C E G to C E G B♭ doubles one of C, E, G), every choice of the
    notes doubled, in itertools' order. Of two chords of three notes, the 6 orders of the second."""
    if len(xs) <= len(ys):
        froms = [[*xs, *more] for more in itertools.combinations_with_replacement(xs, len(ys) - len(xs))]
        return [list(zip(f, o, strict=True)) for f in froms for o in itertools.permutations(ys)]
    tos = [[*ys, *more] for more in itertools.combinations_with_replacement(ys, len(xs) - len(ys))]
    return [list(zip(xs, o, strict=True)) for t in tos for o in itertools.permutations(t)]


def steps_apart(xs: Sequence[PitchClass], ys: Sequence[PitchClass]) -> int:
    """The fewest half steps the voices move in all from the notes `xs` to the notes `ys`, the best of `pairings`:
    `half_steps` for chords of any size (Cmaj7 to Am7 2, G7 to D♭7 2, C to C♯°7 3: C up to C♯ and down to B♭)."""
    return min(sum(step(x, y) for x, y in p) for p in pairings(xs, ys))


def largest_apart(xs: Sequence[PitchClass], ys: Sequence[PitchClass]) -> int:
    """How far the voice that moves most goes from `xs` to `ys`, the pairing taken that makes this least:
    `largest_step` for chords of any size."""
    return min(max(step(x, y) for x, y in p) for p in pairings(xs, ys))


def half_steps(a: Trichord, b: Trichord) -> int:
    """How far apart two chords are: the fewest half steps their notes move in all, each note of `a` paired with one of
    `b` and moved the shorter way round, the best pairing taken. C to Cm 1 (E to E♭), C to Am 2 (G to A), C to A♭m 3
    (each note a half step), C to D 6, the most between two triads. A distance: symmetric, 0 only from a chord to
    itself, and never more than going through a third chord (proved on the 28 chords of the Cube Dance). For chords
    of any size, `steps_apart`."""
    return steps_apart(chord_of(a), chord_of(b))


def region(a: Augmented) -> list[Triad]:
    """Its Weitzmann region: the major and minor triads one half step from an augmented triad, in TRIADS' order. Six:
    lowering one of its notes gives a major triad, raising one a minor triad. C+ (C E G♯): C, C♯m, E, Fm, A♭, Am."""
    return [t for t in TRIADS if half_steps(t, a) == 1]


def region_of(t: Triad) -> Augmented:
    """The augmented triad whose region holds a triad (each is in one): C+ for C (G raised), E♭+ for Cm (C lowered)."""
    return next(a for a in AUGMENTED if t in region(a))


def neighbours(c: Trichord) -> list[Trichord]:
    """The chords of the Cube Dance one half step from `c`, in DANCE's order: from a triad its P, its L and its
    augmented triad (C: Cm, Em, C+); from an augmented triad its region."""
    return [d for d in DANCE if half_steps(c, d) == 1]


def ring() -> list[tuple[Augmented, list[Triad]]]:
    """The Cube Dance as a ring, from C+: each augmented triad with the P and L cycle whose major triads are its
    region's; that cycle's minor triads are in the next augmented triad's region. C+ with C Cm A♭ A♭m E Em, then E♭+
    (Cm, A♭m and Em are its minor triads), D+, D♭+, and back to C+."""
    out: list[tuple[Augmented, list[Triad]]] = []
    a = AUGMENTED[0]
    while not out or a != out[0][0]:
        c = cycle("P", "L", next(t for t in region(a) if t.major))
        out.append((a, c))
        a = region_of(next(t for t in c if not t.major))
    return out


def path(a: Trichord, b: Trichord) -> list[Trichord]:
    """A shortest way from `a` to `b` along the Cube Dance, one half step at a time, both ends included: at each step
    the first neighbour (in DANCE's order) one half step nearer to `b`. It has half_steps(a, b) steps, the fewest
    possible (proved): C to Am is C, C+, Am."""
    out = [a]
    while out[-1] != b:
        here = half_steps(out[-1], b)
        out.append(next(d for d in neighbours(out[-1]) if half_steps(d, b) == here - 1))
    return out


def walk(word: Sequence[Flip], start: Triad) -> list[Triad]:
    """The chords met using the flips of `word` in turn, again and again, from `start` until it comes back (not listed
    again). P, L, R in turn from C walk the six chords that hold C: C, Cm, A♭, Fm, F, Am (the PLR cycle); any order of
    the three walks the six round one note, the note the first two flips both keep."""
    met = [start]
    t = FLIPS[word[0]](start)
    while t != start:
        met.append(t)
        t = FLIPS[word[(len(met) - 1) % len(word)]](t)
    return met


def kept_by(word: Sequence[Flip], start: Triad) -> PitchClass:
    """The note the first two flips of `word` both keep from `start`, the note its walk goes round: C for P, L, R from
    C (P keeps C and G, then L keeps C and E♭), G for P, R, L, E for L, P, R."""
    once = FLIPS[word[0]](start)
    twice = FLIPS[word[1]](once)
    return next(x for x in held(start, once) if x in held(once, twice))


def holding(note: PitchClass) -> list[Triad]:
    """The six major and minor triads that hold a note, in TRIADS' order: C, Cm, F, Fm, A♭, Am for C."""
    return [t for t in TRIADS if note in notes(t)]


def mediant_grade(a: Triad, b: Triad) -> int | None:
    """The grade of two triads whose roots are a third apart (3 or 4 half steps, up or down), else None: 1 with two
    notes in common (C and Em, C and Am: also the mode changes), 2 with one (C and E, E♭, A, A♭: the same mode), 3 with
    none (C and E♭m, A♭m: the mode changes). The book's grades are named by those three facts together; that each
    grade's mode follows from its notes in common is proved."""
    if between(a.root, b.root) not in (Interval(3), Interval(4), Interval(8), Interval(9)):
        return None
    return 3 - len(held(a, b))


# ---------- H, the far side of the cycle: the octahedron of a P and L cycle ----------
#
# The name H, hexpole, and the P and L (hexatonic) cycle: B. Hughes, Open Music Theory, p. 518. The octahedron is not
# taken from a source: it is computed here and proved in spec/lean/MusicSpec/Pole.lean, compared by
# scripts/spec_test.py (pole.tsv).


def all_half_steps(t: Triad) -> list[Triad]:
    """The triads every note of `t` reaches by one half step, each note to a different one, in TRIADS' order. Three
    from every triad: a half step up (every note up), a half step down (every note down) and H(t), the only one of
    the other kind: from a major triad the root and the third go down and the fifth up (C to A♭m: C to B, E to E♭, G
    to A♭), from a minor one the root goes down and the third and the fifth up. They are the triads with no note in
    common and half_steps 3 (proved: `all_half_steps_three`). The half step and the 24 triads are the 12-note
    clock's."""
    own = notes(t)
    return [u for u in TRIADS
            if any(all(min(between(x, y), between(y, x)) == 1 for x, y in zip(own, ys, strict=True))
                   for ys in itertools.permutations(notes(u)))]


def hexatonic(t: Triad) -> list[PitchClass]:
    """The six notes of t's P and L cycle, rising from C: C E♭ E G A♭ B for C and every chord of its cycle (the
    augmented scale of scales.SYMMETRIC). Lean: `Symmetric.cycleNotes .P .L`."""
    return sorted({x for c in cycle("P", "L", t) for x in notes(c)})


def faces(t: Triad) -> list[Trichord]:
    """The faces of the octahedron of t's P and L cycle: the chords of the Cube Dance whose notes all lie in its six
    notes (`hexatonic`), in DANCE's order. Eight: the cycle's six triads and two augmented triads, the two lines of
    major thirds along its strip on the Tonnetz (C+ and E♭+ for C: C E A♭ and E♭ G B). On the 12-note clock, where
    three major thirds make the octave."""
    six = hexatonic(t)
    return [c for c in DANCE if all(x in six for x in chord_of(c))]


def joined(x: PitchClass, y: PitchClass, t: Triad) -> bool:
    """Whether two notes of t's cycle are joined on its octahedron: different, and held together by one of its
    faces. Each note is joined to four of the five others."""
    return x != y and any(x in chord_of(f) and y in chord_of(f) for f in faces(t))


def opposite(x: PitchClass, t: Triad) -> PitchClass:
    """The note of t's cycle opposite `x` (one of its six notes) on its octahedron: the one other note not joined to
    it, which is the one note of the six a half step away (proved: `one_opposite`). For C: C and B, E and E♭, G and
    A♭. H takes each note of a triad to its opposite, so each face to the opposite face, which shares no note with it
    (A♭m for C, and C+ and E♭+ to each other); two faces are as many half steps apart as the notes they do not
    share, so the octahedron's faces are the corners of the Cube Dance's cube, and H's chord is its far corner."""
    return next(y for y in hexatonic(t) if y != x and not joined(x, y, t))


# ---------- the Tonnetz on a torus ----------
#
# The Tonnetz repeats after three major thirds and after four minor thirds, so its plane is a sheet of 3 by 4 places
# with opposite edges glued: a torus (A. Crans, T. Fiore, R. Satyendra, "Musical Actions of Dihedral Groups", section
# 5; B. Hughes, Open Music Theory, "Neo-Riemannian Triadic Progressions", section "The Tonnetz"). The two circles, the
# chords and the cycles on it are ours, proved in spec/lean/MusicSpec/Torus.lean, compared by scripts/spec_test.py
# (torus.tsv). All of it is the 12-note clock's: 12 = 3 x 4, and 3 and 4 have no common factor (the Chinese remainder
# theorem), so each of the 12 places holds one note. On 24 notes the thirds reach the even notes only (two tori).
ROUND_MAJOR_THIRDS, ROUND_MINOR_THIRDS = 3, 4   # the two circles: major thirds to the octave, minor thirds to it
DOWN_MINOR_THIRD = between(PitchClass(MINOR_THIRD), PitchClass(0))


def torus_position(x: PitchClass) -> tuple[int, int]:
    """A note's place on the torus (a, b): round the circle of 3 (a major third up is a + 1) and round the circle of 4
    (a minor third down is b + 1); the note's number mod 3 and mod 4. C is (0, 0), E (1, 0), A (0, 1), G (1, 3). The
    Tonnetz layout's pad (a, b) (pads.py: up-right a major third, up-left a minor third down) lies over the place
    (a mod 3, b mod 4). An augmented triad is the circle of 3 with one b, a diminished seventh the circle of 4 with
    one a. Lean: `Torus.pos`."""
    return int(x) % ROUND_MAJOR_THIRDS, int(x) % ROUND_MINOR_THIRDS


def torus_note(a: int, b: int) -> PitchClass:
    """The note at the place (a, b): a major thirds up and b minor thirds down from C. Lean: `Torus.noteAt`."""
    note = PitchClass(0)
    for _ in range(a % ROUND_MAJOR_THIRDS):
        note = up(note, MAJOR_THIRD)
    for _ in range(b % ROUND_MINOR_THIRDS):
        note = up(note, DOWN_MINOR_THIRD)
    return note


def torus_cell(t: Triad) -> tuple[int, int]:
    """The square of the torus a triad lies in: its root's place (a, b), the square from there to (a + 1, b - 1). It
    holds two triads, the major and the minor one on that root, P of each other, cut by their shared fifth. A P and L
    cycle is the band of squares with one b (between two augmented circles), a P and R cycle the band with one a
    (between two diminished ones). Lean: `Torus.cell`."""
    return torus_position(t.root)


# ---------- the mirror ("negative harmony") ----------
#
# A mirror of the clock swaps two notes a and b and sends every note x to a + (b - x) (pitch.reflect). It turns a chord
# upside down: the shape of a major triad (a major third, then a minor third) read downwards is a minor triad, so a
# mirror sends each major triad to a minor one and back, and keeps how far apart two chords are. The mirrors are J.
# Hook's inversions I_n, x to n - x, their axis at n/2 (Exploring Musical Spaces, 2023, p. 191; for any clock,
# pp. 213-214); the flips are his contextual inversions, each the mirror through the two notes it keeps (pp. 120 and
# 310); the mirrors and the flips commute, each group the other's centralizer (pp. 328-329). N is the mirror about the
# root of a major chord, the fifth of a minor one (R. Cohn, Audacious Euphony, 2012, p. 62). The mirror that swaps the
# home chord's root and fifth (C and G in C, the one P is at the home chord) is what is called "negative harmony":
# C <-> Cm, Dm <-> B♭, Em <-> A♭, F <-> Gm, G <-> Fm, Am <-> E♭. The name and that axis, halfway between the key's root
# and fifth, are from P. Wilkinson's new introduction to E. Levy, A Theory of Harmony (new ed., SUNY, 2023; read),
# p. viii and pp. x-xi; the name is not Levy's (Wilkinson credits it, as far as he understands, to Steve Coleman,
# p. viii). Levy's own mirror, his polarity, is about the tonic itself (x to -x from the home note: the major scale
# to the Phrygian scale on the same tonic, pp. 16-17); his chord pairs round C, G and Fm, F and Gm, D and B♭m, B♭ and
# Dm (pp. 27-28), G7 and D F A♭ C (p. 45), are exchanged by our mirror, and ours is his followed by a fifth up (our
# computation: Mirror.lean's `levy_pairs_C`, `reflect_root_fifth`, `negative_harmony_after_polarity`).
# Proved in spec/lean/MusicSpec/Mirror.lean, the note level for every clock, the chords for 12; compared by
# scripts/spec_test.py (mirror.tsv, mirrorflips.tsv; the modes, hearsight/modes.py, mirrormodes.tsv).

# The clock's mirrors, one for each image of C (two pairs with the same image are the same mirror, Lean:
# `reflect_eq_iff`): through each note from C up to half the octave, and between it and the note a half step up. On
# 12 notes: C (and F♯), C-C♯, C♯ (and G), ..., F (and B), F-F♯: 12 mirrors, 6 through notes and 6 between notes (Lean:
# `Mirror.mirrors`)
MIRRORS: tuple[tuple[PitchClass, PitchClass], ...] = tuple(
    pair for k in range(len(SHARP_NAMES) // 2)
    for pair in ((PitchClass(k), PitchClass(k)), (PitchClass(k), up(PitchClass(k), Interval(1)))))


def mirror_of(a: PitchClass, b: PitchClass) -> tuple[PitchClass, PitchClass]:
    """The pair of MIRRORS that makes the same mirror as the one swapping `a` and `b`: C and G give (E♭, E), the
    mirror between them (D and F, A and B♭ are the same one), C and C give (C, C), as F♯ and F♯ do."""
    c = PitchClass(0)
    return next(m for m in MIRRORS if reflect(*m, c) == reflect(a, b, c))


def mirror(a: PitchClass, b: PitchClass, t: Triad) -> Triad:
    """The triad's mirror image, the mirror swapping `a` and `b`: its notes mirrored, read from the lowest (the image of
    its fifth is the new root), the other kind. With C and G: C -> Cm, Dm -> B♭, G -> Fm. Lean: `Mirror.mirror`."""
    return Triad(reflect(a, b, notes(t)[2]), not t.major)


def mirror_augmented(a: PitchClass, b: PitchClass, c: Augmented) -> Augmented:
    """An augmented triad's mirror image, another augmented triad (its notes are the images of its notes): with C and G,
    C+ -> E♭+. Lean: `Mirror.mirrorAug`."""
    return augmented(reflect(a, b, c.low))


def home_mirror(t: Triad) -> tuple[PitchClass, PitchClass]:
    """The mirror of a home chord: the one swapping its root and fifth (C and G for C or Cm), the "negative harmony" of
    the key. At the home chord it is P (`flip_mirror`)."""
    own = notes(t)
    return own[0], own[2]


def flip_mirror(f: Flip, t: Triad) -> tuple[PitchClass, PitchClass]:
    """The mirror a flip is at a triad: the one swapping the two notes the flip keeps (`held`), in the triad's order.
    P: its root and fifth (C and G for C); L: a major triad's third and fifth (E, G), a minor one's root and third; R:
    a major triad's root and third (C, E), a minor one's third and fifth. FLIPS[f](t) is mirror(*flip_mirror(f, t), t)
    (Lean: `Mirror.flip_is_mirror`): a flip is a mirror that moves with the chord."""
    a, b = held(t, FLIPS[f](t))
    return a, b


# ---------- the name of a change of chord ----------
#
# The seven moves that have a name, in this order (Lean: `namedMoves`): the three flips, the three chains of three of
# Open Music Theory (pp. 512-522) and R′ (R. Morris, as quoted by G. Capuzzo, 2004, p. 178). Each changes the kind and
# undoes itself, and no two lead from a triad to the same one (proved: `named_disjoint`).
NAMED: dict[str, Callable[[Triad], Triad]] = {"P": P, "L": L, "R": R, "S": S, "N": N, "H": H, "R′": R_prime}


def move_between(a: Triad, b: Triad) -> str:
    """The name of the change from `a` to `b`: the letter of the move of NAMED that leads there ("R" from C to Am, and
    from Am to C), else the two triads written from C, the first moved to C: "C G" from C to G or from D to A (a fifth
    up), "Cm B♭" from Cm to B♭ or from Dm to C, "C Dm" from C to Dm, "C C" from a triad to itself. The same in every
    key, and from a triad no two triads get the same name (proved: `moveName_transpose`, `moveName_distinct`). Names
    are spelled with flats (FLAT_NAMES, the 12-note clock's), the tritone as G♭."""
    for name, move in NAMED.items():
        if move(a) == b:
            return name
    return f"C{'' if a.major else 'm'} {FLAT_NAMES[between(a.root, b.root)]}{'' if b.major else 'm'}"


# ---------- the chords a half step away: how far the note that moves most goes ----------
#
# Two ways to say how near two triads are. In all: `half_steps`, the half steps every note moves added up (the
# "taxicab distance", D. Tymoczko, "Geometrical Methods in Recent Music Theory", Music Theory Online 16/1 (2010),
# [5]). Note by note: `largest_step`, how far the note that moves most goes. Triads whose notes each move at most a
# half step are J. Douthett and P. Steinbach's P(m,0) relations ("Parsimonious Graphs", Journal of Music Theory 42/2
# (1998), pp. 241-263, read: the definition p. 243, the notes the two share held and, of the others, m moved by a half
# step and n by a whole step; four triad examples in Fig. 1, p. 244; as S. Reenan and R. Bass also give it, Music
# Theory Online 22/2 (2016), [1.1]). The cycles of P and L and of P and R are their HexaCycles and OctaCycles (P(1,0),
# and P(1,0) with P(0,1), pp. 245-247), the Cube Dance theirs too (pp. 253-254, Fig. 9). Cohn's parsimonious voice
# leading, one voice moving one or two half steps (Tymoczko 2010, [3]), is P, L and R. The spec is
# spec/lean/MusicSpec/Near.lean (near.tsv).


def largest_step(a: Trichord, b: Trichord) -> int:
    """How far the note that moves most goes from `a` to `b`, each note of `a` paired with one of `b` and moved the
    shorter way round, the pairing taken that makes this least: C to Cm 1, C to A♭m 1 (every note a half step), C to Am
    2 (G to A), C to G♭ 3. A distance as half_steps is (proved on the 28 chords of the Cube Dance), never more than
    half_steps and never less than a third of it. For chords of any size, `largest_apart`."""
    return largest_apart(chord_of(a), chord_of(b))


# The moves the chords a few half steps away are named by, in this order (Lean: `nearNames`): P, L, R; S and N; the
# words of two flips PL and LP; H; and a half step up or down (+½, −½), every note moving the same way
NEAR: dict[str, Callable[[Triad], Triad]] = {
    "P": P, "L": L, "R": R, "S": S, "N": N,
    "PL": lambda t: run(("P", "L"), t), "LP": lambda t: run(("L", "P"), t), "H": H,
    "+½": lambda t: Triad(up(t.root, Interval(1)), t.major), "−½": lambda t: Triad(up(t.root, Interval(-1)), t.major)}


class Near(NamedTuple):
    """A triad near another (`near`): the triad, its name (a key of NEAR), how many notes move, the half steps in all."""
    triad: Triad
    name: str
    moving: int
    total: int


def near(t: Triad, each: int, total: int) -> list[Near]:
    """The triads other than `t` reached by one of the moves of NEAR with every note moving at most `each` half steps
    (`largest_step`) and all of them at most `total` (`half_steps`), by half steps in all, then in NEAR's order.

    Each note at most a half step, near(t, 1, 3): nine from every triad, two with one note moving (P, L), four with two
    (S, N, PL, LP: through t's augmented triad, its Weitzmann region but R) and three with three (H, +½, −½: all_half_steps).
    From C: Cm, Em; C♯m, Fm, A♭, E; A♭m, C♯, B. At most two half steps in all, near(t, 6, 2): seven, P, L, R, S, N, PL,
    LP; R moves one note a whole step. Both are all the triads so near, proved (Near.lean: `near_complete`)."""
    found = []
    for k in range(1, total + 1):
        for name, move in NEAR.items():
            u = move(t)
            if u != t and half_steps(t, u) == k and largest_step(t, u) <= each:
                found.append(Near(u, name, 3 - len(held(t, u)), k))
    return found


# ---------- The diminished seventh chords between the P and R cycles: a ring, and the square antiprism ----------
#
# What the augmented triads and the octahedron are to the P and L cycles (above), the diminished seventh chords and the
# square antiprism are to the P and R cycles. Not taken from a source: computed here and proved in
# spec/lean/MusicSpec/Octatonic.lean, compared by scripts/spec_test.py (octatonic.tsv, octa.tsv). The P and R (octatonic)
# cycle: B. Hughes, Open Music Theory, pp. 512-522.


class Diminished(NamedTuple):
    """A diminished seventh chord: four notes a minor third apart, C E♭ F♯ A. Like an augmented triad it is the same
    chord from each of its notes, so it is named once, by its note that comes first from C (`low`: C, C♯ or D).
    Lean: `Dim := Fin 3`."""
    low: PitchClass


# On 12 notes: four minor thirds make the octave, so there are as many as half steps in a minor third, 3: C°7, C♯°7,
# D°7 (Lean: `dims`)
DIMINISHED: tuple[Diminished, ...] = tuple(Diminished(PitchClass(k)) for k in range(MINOR_THIRD))
# A chord of the ring of the P and R cycles: a major or minor triad, or a diminished seventh chord
OctaChord = Triad | Diminished
# Its 27 chords: the 24 triads, then the 3 diminished seventh chords (Lean: `octa`)
OCTA: tuple[OctaChord, ...] = (*TRIADS, *DIMINISHED)


def octa_notes(c: OctaChord) -> list[PitchClass]:
    """The notes of a triad (`notes`) or of a diminished seventh chord, from its low note up: C°7 is [0, 3, 6, 9]."""
    if isinstance(c, Diminished):
        return chord_notes(c.low, "dim7")
    return notes(c)


def diminished(note: PitchClass) -> Diminished:
    """The diminished seventh chord that holds a note: A (9) is in C°7."""
    return next(d for d in DIMINISHED if note in octa_notes(d))


def dim_region(d: Diminished) -> list[Triad]:
    """The triads that share two notes with a diminished seventh chord, in TRIADS' order: those whose minor third lies
    on its line of minor thirds on the Tonnetz. Eight: four major triads, each with its minor seventh a dominant seventh
    chord one half step under it (raise the root: C7 to C♯°7), and four minor ones, each with its major sixth a minor
    sixth chord one half step over it (lower the fifth: Cm6 to C°7). C°7: Cm, D, E♭m, F, F♯m, A♭, Am, B."""
    return [t for t in TRIADS if len([x for x in notes(t) if x in octa_notes(d)]) == 2]


def dim_region_of(t: Triad) -> Diminished:
    """The diminished seventh chord whose region holds a triad (each is in one: a triangle has one side of a minor
    third): C♯°7 for C (its third and fifth), C°7 for Cm (its root and third)."""
    return next(d for d in DIMINISHED if t in dim_region(d))


def dim_ring() -> list[tuple[Diminished, list[Triad]]]:
    """The ring, from C°7: each diminished seventh chord with the P and R cycle whose major triads are its region's;
    that cycle's minor triads are in the next chord's region. C°7 with D Dm F Fm A♭ A♭m B Bm, then D°7 (Dm, Fm, A♭m and
    Bm are its minor triads), C♯°7, and back to C°7: each a half step under the one before, as in the Cube Dance's ring."""
    out: list[tuple[Diminished, list[Triad]]] = []
    d = DIMINISHED[0]
    while not out or d != out[0][0]:
        c = cycle("P", "R", next(t for t in dim_region(d) if t.major))
        out.append((d, c))
        d = dim_region_of(next(t for t in c if not t.major))
    return out


def octa_neighbours(c: OctaChord) -> list[OctaChord]:
    """The chords joined to `c` in the ring, in OCTA's order: from a triad its P, its R and its diminished seventh
    chord (C: Cm, Am, C♯°7), from a diminished seventh chord its region. Each line keeps two notes; L, which keeps two
    as well, is not a line: it crosses the line of minor thirds, through the diminished seventh chord (C, C♯°7, Em)."""
    if isinstance(c, Diminished):
        return [t for t in TRIADS if t in dim_region(c)]
    near = (P(c), R(c), dim_region_of(c))
    return [d for d in OCTA if d in near]


def octa_steps(a: OctaChord, b: OctaChord) -> int:
    """The fewest lines of the ring between two chords (C to Am 1, C to Em 2 through C♯°7, never more than 4)."""
    seen, layer, k = {a}, [a], 0
    while b not in seen:
        layer = [d for c in layer for d in octa_neighbours(c) if d not in seen]
        seen.update(layer)
        k += 1
    return k


def octa_path(a: OctaChord, b: OctaChord) -> list[OctaChord]:
    """A shortest way from `a` to `b` along the ring, both ends included: at each step the first neighbour (in OCTA's
    order) one line nearer to `b`. It has octa_steps(a, b) steps (proved): C to Em is C, C♯°7, Em."""
    out = [a]
    while out[-1] != b:
        here = octa_steps(out[-1], b)
        out.append(next(d for d in octa_neighbours(out[-1]) if octa_steps(d, b) == here - 1))
    return out


def octatonic(t: Triad) -> list[PitchClass]:
    """The eight notes of t's P and R cycle, rising from C: C C♯ E♭ E F♯ G A B♭ for C and every chord of its cycle (the
    half-whole diminished scale of scales.SYMMETRIC): two diminished seventh chords. Lean: `Symmetric.cycleNotes .P .R`."""
    return sorted({x for c in cycle("P", "R", t) for x in notes(c)})


def square_faces(t: Triad) -> list[OctaChord]:
    """The faces of the square antiprism of t's P and R cycle: the chords of OCTA whose notes all lie in its eight notes
    (`octatonic`), in OCTA's order. Ten: the cycle's eight triads and two diminished seventh chords, the two lines of
    minor thirds along its strip on the Tonnetz (C♯°7 and C°7 for C). On the 12-note clock, where four minor thirds make
    the octave."""
    eight = octatonic(t)
    return [c for c in OCTA if all(x in eight for x in octa_notes(c))]


def edge(x: PitchClass, y: PitchClass, t: Triad) -> bool:
    """Whether two notes of t's cycle are joined by an edge of its square antiprism: both on a triangle (a triad of the
    cycle), or a minor third apart on a square (a diminished seventh chord: its sides, not its diagonals). Each note
    has four: the two a minor third away on its square and two on the other square."""
    on_triangle = any(x in octa_notes(f) and y in octa_notes(f) for f in square_faces(t) if not isinstance(f, Diminished))
    on_square = diminished(x) == diminished(y) and min(between(x, y), between(y, x)) == MINOR_THIRD
    return x != y and (on_triangle or on_square)


def far(t: Triad) -> Triad:
    """The far chord of t's P and R cycle, four flips away either way round: the same kind a tritone away (C to F♯,
    each note moving to the one across its square, the half turn of the antiprism round the line through the middles of
    its two squares). 6 half steps, the farthest a triad can be; no chord of the cycle has every note a half step away
    (as H has in the P and L cycle). The tritone is the 12-note clock's (half of 12)."""
    return Triad(up(t.root, Interval(len(SHARP_NAMES) // 2)), t.major)


# ---------- Changing a chord: the 23 others, by four measures ----------
#
# Four ways to say how near another major or minor triad is, which disagree beyond the nearest. Notes kept
# (`held`): the more two chords share, the nearer; harmony built on chords that share a note is D. Kopp's
# "common-tone tonality" (Chromatic Transformations in Nineteenth-Century Music, 2002, ch. 7, pp. 165-191). Half
# steps (`half_steps`): R. Cohn's "voice-leading work", the semitones the three voices move in all (Audacious
# Euphony, 2012, p. 6), grouped by the largest single move (`largest_step`: the nine where no note moves more than a
# half step first, `near`'s, Douthett and Steinbach's P(m,0) as above, then a whole step, then more), each group by
# the half steps in all. Flips (`flips`): the fewest of P, L, R, a step across a side of the Tonnetz (the letters: Cohn, pp. 29, 62, 64). They part ways: C to F is 2 flips
# but 3 half steps, C to F minor 3 flips but 2 (D. Tymoczko, A Geometry of Music, 2011, p. 412); the algebra of the
# moves does not by itself say how far the notes go (J. Hook, Exploring Musical Spaces, 2023, p. 310). The spec is
# spec/lean/MusicSpec/Change.lean (change.tsv): `flips` and `change_name` are its `flipSteps` and `changeName`, and
# what the ranking shows from every chord is proved there for the 12-note clock. The fourth, steps with fifths
# (`steps_with_fifths`, above): the fewest of P, L, R or a fifth up or down, C. Krumhansl's Model 3 (1998, p. 269),
# which fit her data, in a key, better than P, L, R alone (Table 3, p. 272); without a key A. Milne and S. Holland,
# Journal of Mathematics and Music 10/1 (2016), found notes kept fit listeners better (.88 against .83 for this count,
# their "transformational distance"; Table 1, accepted version p. 19, read). FifthSteps.lean.


def flips(a: Triad, b: Triad) -> int:
    """The fewest flips P, L, R from `a` to `b`, breadth first over the triads: C to Cm 1, C to F 2 (R then L), C to
    Fm 3 (N), C to B♭m 5, the most (Triads.lean: `Bbm_needs_5`). Lean: `flipSteps`."""
    seen, layer, k = {a}, [a], 0
    while b not in seen:
        layer = [u for u in dict.fromkeys(FLIPS[f](s) for s in layer for f in FLIPS) if u not in seen]
        seen.update(layer)
        k += 1
    return k


# ---------- Steps with fifths: P, L, R and the move by a fifth, each one step ----------
#
# C. L. Krumhansl, "Perceived Triad Distance: Evidence Supporting the Psychological Reality of Neo-Riemannian
# Transformations", Journal of Music Theory 42/2 (1998), pp. 265-281 (read). Her D "shifts a major or minor triad up or
# down a fifth (e.g., C E G to G B D or F A C, and C E♭ G to G B♭ D or F A♭ C); in this sense it is ambiguous" (p. 266):
# the same kind a fifth up or down, both directions one move. The distance is "the smallest number of
# transformations needed to move from one triad to the other" (p. 269), and her Model 3 counts D, P, R and L. Tables 1
# and 2 (pp. 270-271) give its shortest paths from C major to the other 23; `steps_with_fifths` from C agrees with
# their totals on all 23 (F and G 1, F♯ 4, B♭m 3: D D P). Table 3 (p. 272): of her three move sets, Model 3 fit the
# listeners' data best (multiple regression, one weight per kind of move); counted unweighted, every move one, the
# key-distance data correlate .95 with it against .73 with P, R, L alone (note 6, p. 280). Her data are measured from
# C major only; the distance from every triad is ours (it is the same in every key, proved). The fifth is pitch.FIFTH,
# the 12-note clock's (7 of 12): D is L then R from a major triad, R then L from a minor one (moved_by), so on every
# clock a fifth move is two flips (Clock.lean: `flipThrough_flipThrough_shift`).


def fifth_up(t: Triad) -> Triad:
    """The same kind a fifth up: C to G, Cm to Gm (Krumhansl's D one way). D here follows Krumhansl (1998, p. 266);
    in J. Hook's uniform triadic transformations, after D. Lewin, D is the fifth down, C to F, <+, 5, 5> (JMT 46,
    2002, p. 65): this move is his D⁻¹."""
    return Triad(up(t.root, FIFTH), t.major)


def fifth_down(t: Triad) -> Triad:
    """The same kind a fifth down: C to F, Cm to Fm (Krumhansl's D the other way, written D⁻¹ here)."""
    return Triad(up(t.root, Interval(-FIFTH)), t.major)


# The five moves of one step, in this order (Lean: `FifthSteps.moves`): the three flips, then a fifth up and down
FIFTH_MOVES: dict[str, Callable[[Triad], Triad]] = {"P": P, "L": L, "R": R, "D": fifth_up, "D⁻¹": fifth_down}


def steps_with_fifths(a: Triad, b: Triad) -> int:
    """The fewest steps from `a` to `b`, a step being P, L, R or the same kind a fifth up or down (FIFTH_MOVES,
    Krumhansl's Model 3, p. 269), breadth first: C to F 1 (2 flips), C to Fm 2 (D⁻¹ then P), C to D 2 (4 flips), C to
    B♭m 3 (5 flips), C to F♯ 4, the most. Never more than `flips`, never less than half of it. Lean:
    `FifthSteps.fifthSteps`."""
    seen, layer, k = {a}, [a], 0
    while b not in seen:
        layer = [u for u in dict.fromkeys(m(s) for s in layer for m in FIFTH_MOVES.values()) if u not in seen]
        seen.update(layer)
        k += 1
    return k


def fifth_path(a: Triad, b: Triad) -> list[tuple[str, Triad]]:
    """One shortest way from `a` to `b` under steps_with_fifths: at each chord the first move of FIFTH_MOVES that
    leads one step nearer, with the chord it reaches. C to B♭m: P Cm, D⁻¹ Fm, D⁻¹ B♭m; C to G♭: P Cm, L A♭, D⁻¹ D♭, D⁻¹
    G♭ (P, L, IV, IV; Krumhansl's Table 1, p. 270, gives P R P R). Lean: `FifthSteps.fifthPath`."""
    way: list[tuple[str, Triad]] = []
    while a != b:
        name, a = next((n, m(a)) for n, m in FIFTH_MOVES.items() if steps_with_fifths(m(a), b) < steps_with_fifths(a, b))
        way.append((name, a))
    return way


def fifth_path_names(a: Triad, b: Triad) -> list[str]:
    """The names the guide shows for fifth_path's moves: P, L and R as they are; a fifth move by its numeral counted
    from the chord it leaves (the user's naming rule: numerals, not letters): V or IV from a major chord, v or iv
    from a minor one. C to B♭m: P, iv, iv. Tested against theory.js, not in the spec: a name to show."""
    names: list[str] = []
    at = a
    for name, u in fifth_path(a, b):
        names.append(name if name in FLIPS else numeral(u.root, TRIAD_QUALITY["maj" if u.major else "min"], at.root))
        at = u
    return names


class VoiceMove(NamedTuple):
    """One voice from a chord to the next: the note it leaves, the note it goes to, how many half steps (the shorter
    way round) and whether up (a tritone counts as up)."""
    start: PitchClass
    to: PitchClass
    steps: int
    up: bool


def voice_leading(a: Triad, b: Triad) -> list[VoiceMove]:
    """The voices that move from `a` to `b`: each note of `a` that `b` drops (`leaving`, in `a`'s order) paired with a
    note `b` brings, one each, the pairing that moves least in all, the first in itertools' order on a tie (C to F: C
    stays, E to F, G to A). The notes kept stay. Its steps add up to half_steps(a, b) for every pair of triads
    (checked by scripts/theory_props_test.py: keeping the shared notes never costs). Tested, not in the spec. For
    chords of any size, `voices`."""
    return voices(notes(a), notes(b))


def voices(xs: Sequence[PitchClass], ys: Sequence[PitchClass]) -> list[VoiceMove]:
    """The voices that move from the notes `xs` to the notes `ys`, the notes both hold staying: each note `ys` drops,
    in `xs`' order, paired with a note `ys` brings, the pairing that moves least in all, the first in itertools'
    order on a tie. With fewer notes in `xs`, the notes brought beyond those dropped come from notes of `xs` doubled
    (any of them, kept ones too: C to C7 is C down to B♭); with fewer in `ys`, the notes dropped beyond those brought
    go to notes of `ys` doubled. Its steps add up to steps_apart(xs, ys) on every pair of the guide's chords
    (scripts/theory_props_test.py). Tested, not in the spec."""
    goes, comes = [x for x in xs if x not in ys], [y for y in ys if y not in xs]
    if len(xs) <= len(ys):
        ways = [list(zip([*goes, *more], o, strict=True)) for more in itertools.combinations_with_replacement(xs, len(ys) - len(xs))
                for o in itertools.permutations(comes)]
    else:
        ways = [list(zip(goes, o, strict=True)) for more in itertools.combinations_with_replacement(ys, len(xs) - len(ys))
                for o in itertools.permutations([*comes, *more])]
    best = min(ways, key=lambda w: sum(step(x, y) for x, y in w))
    half = len(SHARP_NAMES) // 2
    return [VoiceMove(x, y, step(x, y), between(x, y) <= half) for x, y in best]


def change_name(a: Triad, b: Triad) -> str:
    """The short name of the move from `a` to `b`, where it has one: a move of NAMED (P, L, R, S, N, H, R′), else +½ or −½
    for the same kind a half step up or down (NEAR's names), else "". From every triad 9 of the 23 others have one
    (Change.lean: `changeName_nine`). Lean: `changeName`."""
    for name, move in NAMED.items():
        if move(a) == b:
            return name
    for name in ("+½", "−½"):
        if NEAR[name](a) == b:
            return name
    return ""


# The four mediants of the same kind, two flips each (from C: A♭, E, E♭, A), named in the guide by their numeral
MEDIANTS: tuple[tuple[Flip, Flip], ...] = (("P", "L"), ("L", "P"), ("P", "R"), ("R", "P"))


def change_label(a: Triad, b: Triad) -> str:
    """The name the guide shows for the move from `a` to `b`: change_name's where it has one; else, for the same kind
    a major or minor third away (MEDIANTS, the chromatic mediants), its numeral counted from `a`'s root (theory.numeral
    with `a`'s root as the home note: from C, A♭ ♭VI, E III, E♭ ♭III, A VI; from Cm, A♭m ♭vi, Em iii, E♭m ♭iii, Am
    vi); else "". The flip words PL, LP, PR, RP name them only where the Tonnetz and its cycles are built (the user's
    choice: a numeral says more than two letters). From every triad 13 of the 23 others have one. Tested against
    theory.js (scripts/theory_js_test.py), not in the spec: a name to show, not a fact of the maths."""
    name = change_name(a, b)
    if name or not any(run(w, a) == b for w in MEDIANTS):
        return name
    return numeral(b.root, TRIAD_QUALITY["maj" if b.major else "min"], a.root)


class Change(NamedTuple):
    """Another triad, as `changes` gives it: the triad, the notes kept (in the first chord's order), the half steps in
    all, the largest single voice's move, the fewest flips, the fewest steps with fifths, the short name ("" for
    none), the voices that move, and the name of the change as scripts/move_count.py counts it (`move_between`, the
    same in every key)."""
    triad: Triad
    kept: list[PitchClass]
    half_steps: int
    largest: int
    flips: int
    with_fifths: int
    name: str
    moves: list[VoiceMove]
    counted: str


def changes(t: Triad) -> list[Change]:
    """The 23 other major and minor triads seen from `t`, in TRIADS' order, each with its four measures."""
    return [Change(u, held(t, u), half_steps(t, u), largest_step(t, u), flips(t, u), steps_with_fifths(t, u), change_name(t, u),
                   voice_leading(t, u), move_between(t, u)) for u in TRIADS if u != t]


Measure = Literal["kept", "half_steps", "flips", "with_fifths"]
# The four measures, the maths of each first: notes kept, half steps in all, fewest flips, fewest steps with fifths
MEASURES: tuple[Measure, ...] = ("kept", "half_steps", "flips", "with_fifths")


def distance(c: Change, measure: Measure) -> int:
    """How far a change is under a measure, smaller nearer: 3 minus the notes kept (1, 2 or 3); for the half steps, how
    far the note that moves most goes (`largest_step`: 1, no note more than a half step, figure 2f's nine; 2, no note
    more than a whole step; 3), the half steps in all ordering each group (`ranked`); the flips; the steps with
    fifths."""
    if measure == "kept":
        return len(notes(c.triad)) - len(c.kept)
    return c.largest if measure == "half_steps" else c.flips if measure == "flips" else c.with_fifths


def ranked(t: Triad, measure: Measure) -> list[list[Change]]:
    """The 23 others from `t` in groups of equal distance under `measure`, the nearest group first; inside a group by
    the counts, the measure's own first, then the other three of notes kept, half steps and flips in MEASURES' order
    (the half steps counted in all there), then in TRIADS' order. The steps with fifths order only their own groups:
    the flips already count three of their five moves, and the orders of the other three stay as the figure had them.
    From C by notes kept: Cm, Em, Am; then the nine keeping one note; then the 11 keeping none. By half steps, the note
    that moves most: the nine where none moves more than a half step, Cm, Em (1 in all), E, A♭, C♯m, Fm (2), A♭m, C♯, B
    (3: H and a half step up and down, keeping no note); then the 12 where none moves more than a whole step, Am (R)
    first; then B♭m and F♯. By flips: Cm, Em, Am; then the six two flips away, E, A♭, E♭, F, G, A. By steps with
    fifths: Cm, Em, Am, F, G; then ten, E, A♭ first; then seven; then F♯. From every triad the groups have the same
    sizes (Change.lean: `change_counts`, `change_largest_counts`; FifthSteps.lean: `fifthSteps_counts`): kept 3, 9,
    11; half steps 9, 12, 2; flips 3, 6, 8, 5, 1; steps with fifths 5, 10, 7, 1."""
    others = [m for m in MEASURES if m not in (measure, "with_fifths")]

    def count(c: Change, m: Measure) -> int:
        return c.half_steps if m == "half_steps" else distance(c, m)

    order = sorted(changes(t), key=lambda c: (distance(c, measure), *(count(c, m) for m in (measure, *others)), TRIADS.index(c.triad)))
    return [list(g) for _, g in itertools.groupby(order, key=lambda c: distance(c, measure))]


# ---------- tours: every triad once, one flip at a time, and home again ----------
#
# A tour of a graph of chords (the chords its points, the moves its edges) is a walk that meets every chord exactly
# once and comes back where it started: a Hamiltonian cycle, given by its start and its word of moves. Sources (read):
# G. Albini and M. P. Bernardi, "Hamiltonian Graphs as Harmonic Tools", MCM 2017, LNAI 10527, p. 221 (a Hamiltonian
# cycle of a chord graph as a complete sequence through its chords, which they quote from Albini and Antonini 2009,
# not read: triadic, every note used six times, locally diatonic or not by the pattern of moves) and p. 224 (the
# triads under P, L, R: 24 chords, 36 edges, three at each chord, a Cayley graph of the dihedral group of order 24 and
# so Hamiltonian; the L and R cycle is one of its Hamiltonian cycles; they give no count, pointing to Albini and
# Antonini 2009, which computes them all and numbers the L and R one 41). R. Cohn, "Neo-Riemannian Operations,
# Parsimonious Trichords, and Their Tonnetz Representations", Journal of Music Theory 41/1 (1997), p. 36: the L and R
# cycle, all 24 triads in one cycle, "too long to sustain compositional interest" in the usual way. The count below
# (`tours`, `tour_kinds`) is computed here, not taken from a source.


Chord_ = TypeVar("Chord_")  # a chord of any graph of chords, for `met` and `is_tour`
Move_ = TypeVar("Move_")  # a move of that graph


def met(step: Callable[[Move_, Chord_], Chord_], moves: Sequence[Move_], start: Chord_) -> list[Chord_]:
    """The chords a walk meets on any graph of chords: `start`, then the chord each move leads to, the last move's
    chord not listed. Lean: `Tour.met`."""
    out: list[Chord_] = []
    t = start
    for m in moves:
        out.append(t)
        t = step(m, t)
    return out


def is_tour(step: Callable[[Move_, Chord_], Chord_], chords: Sequence[Chord_], moves: Sequence[Move_], start: Chord_) -> bool:
    """The walk is a tour of `chords`: it meets each of them exactly once, as many chords as there are, and its last
    move leads back to `start`. Lean: `Tour.isTour`."""
    seen, t = met(step, moves, start), start
    for m in moves:
        t = step(m, t)
    return len(set(seen)) == len(seen) == len(chords) and all(c in seen for c in chords) and t == start


def _flip(f: Flip, t: Triad) -> Triad:
    return FLIPS[f](t)


# The five words of the guide's figure "Play all 24 chords once", each taken in turn until 24 flips are made (Lean:
# `tourWords`): L and R (the circle of fifths with the relative minors between, Cohn 1997 p. 36), then the four whose
# word repeats, with all three flips, every 4, 6 or 8 flips (`repeating_tours`: there are no others that repeat sooner
# than every 24)
TOURS: dict[str, tuple[Flip, ...]] = {
    "LR": ("L", "R"),
    "PRLR": ("P", "R", "L", "R"),
    "PLPLRL": ("P", "L", "P", "L", "R", "L"),
    "PRPRPRLR": ("P", "R", "P", "R", "P", "R", "L", "R"),
    "PRPRLRLR": ("P", "R", "P", "R", "L", "R", "L", "R"),
}


def tour_moves(word: Sequence[Flip]) -> list[Flip]:
    """A word of flips taken in turn until it has made as many moves as there are triads: P R L R six times. A word
    whose length does not divide 24 makes fewer, and tours from nowhere. Lean: `tourMoves`."""
    return list(word) * (len(TRIADS) // len(word))


def tour(word: Sequence[Flip], start: Triad) -> list[Triad]:
    """The triads the word's tour meets from `start`: P R L R from C, C Cm E♭ Gm B♭ B♭m D♭ Fm A♭... Lean: `tourMet`."""
    return met(_flip, tour_moves(word), start)


def is_triad_tour(word: Sequence[Flip], start: Triad) -> bool:
    """The word visits the 24 triads once from `start` and comes back to it. Lean: `triadTour` (each of TOURS from every
    triad: `tourWords_tour_everywhere`; a word that tours from C tours from every triad: `tour_everywhere`)."""
    return is_tour(_flip, TRIADS, tour_moves(word), start)


def tours(start: Triad) -> list[str]:
    """Every tour of the 24 triads from `start` by P, L and R, as its word of 24 flips, in alphabetical order: each
    Hamiltonian cycle of the graph through `start`, once each way round. 124 from every triad: 62 cycles. Computed
    by a search of every walk, not in the spec (theory_props_test.py checks it with `is_triad_tour`)."""
    found: list[str] = []

    def go(t: Triad, seen: set[Triad], word: str) -> None:
        if len(seen) == len(TRIADS):
            found.extend(word + f for f in FLIPS if FLIPS[f](t) == start)
            return
        for f, move in FLIPS.items():
            u = move(t)
            if u not in seen:
                seen.add(u)
                go(u, seen, word + f)
                seen.remove(u)

    go(start, {start}, "")
    return sorted(found)


def least_turn(word: str) -> str:
    """The word's first turn in alphabetical order, read either way round: one name for a cycle wherever it starts."""
    both = (word, word[::-1])
    return min(w[i:] + w[:i] for w in both for i in range(len(w)))


def tour_kinds() -> list[str]:
    """The tours up to where they start and which way round they go, each by its word's least turn (`least_turn`), in
    alphabetical order: 8. Since P, L and R commute with every transposition and with the inversion, two tours with the
    same word are one moved by those (Lean: `tour_everywhere`), so these are also the 62 cycles up to the 24
    transpositions and inversions."""
    return sorted({least_turn(w) for w in tours(TRIADS[0])})


def repeating_tours() -> list[str]:
    """The tours whose word repeats sooner than every 24 flips, each by its word's least turn read one way (one whose
    letters are a shorter word said again counted as that one), shortest first: LR, LRPR, LPLPLR, LRLRPRPR, LRPRPRPR,
    the five words of TOURS turned. No flip twice in a row (it would undo itself)."""
    found = set()
    for n in range(1, len(TRIADS) // 2 + 1):
        if len(TRIADS) % n:
            continue
        for w in itertools.product(FLIPS, repeat=n):
            word = "".join(w)
            if any(word[i] == word[(i + 1) % n] for i in range(n)) or any(n % k == 0 and word == word[:k] * (n // k) for k in range(1, n)):
                continue
            if is_triad_tour(w, TRIADS[0]):
                found.add(min(word[i:] + word[:i] for i in range(n)))
    return sorted(found, key=lambda w: (len(w), w))


def major_keys(chords: Sequence[Triad]) -> list[PitchClass]:
    """The major keys whose scale holds every note of `chords`, by tonic from C: Dm F Am C in C and F major [0, 5].
    The major scale on a tonic is the natural notes (pitch.NATURAL, C major's) moved up to it: on 12 notes."""
    keys = []
    for k in range(len(SHARP_NAMES)):
        tonic = PitchClass(k)
        scale = {up(x, between(PitchClass(0), tonic)) for x in NATURAL.values()}
        if all(x in scale for t in chords for x in notes(t)):
            keys.append(tonic)
    return keys


def key_stretch(chords: Sequence[Triad], end: int) -> tuple[int, PitchClass] | None:
    """The longest stretch of `chords` ending at index `end` whose chords all lie in one major key, at least three:
    its first index and the key. Of the keys that hold it, the one whose home chord comes latest in the stretch (Dm F
    Am C: C major, ii IV vi I), else the first by tonic from C. None when the three chords ending at `end` share no
    key. What the guide's tour figure names with numerals: the stretches of a tour that sound like one key."""
    first = end
    while first > 0 and major_keys(chords[first - 1:end + 1]):
        first -= 1
    keys = major_keys(chords[first:end + 1])
    if end - first < 2 or not keys:
        return None
    homes = [k for k in keys if Triad(k, True) in chords[first:end + 1]]
    home = max(homes, key=lambda k: max(i for i in range(first, end + 1) if chords[i] == Triad(k, True))) if homes else keys[0]
    return first, home
