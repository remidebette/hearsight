"""The moves on the triads as triples: J. Hook's uniform triadic transformations.

J. Hook, "Uniform Triadic Transformations", Journal of Music Theory 46/1-2 (2002), pp. 57-126 (read, pp. 57-124).
A move on the 24 triads is uniform when it moves every major triad the same way and every minor triad the same
way (p. 63). It is then three numbers <sign, t+, t-> (p. 64), here `UTT(flip, up, down)`: whether it swaps major
and minor (Hook's sign -), how far up it moves a major triad's root (t+) and a minor triad's root (t-). From C
and C minor:

  P   <-, 0, 0>    C -> Cm,  Cm -> C       W0
  L   <-, 4, 8>    C -> Em,  Cm -> A♭      W4
  R   <-, 9, 3>    C -> Am,  Cm -> E♭      W9
  S   <-, 1, 11>   C -> C♯m, Cm -> B       W1, SLIDE: L P R
  N   <-, 5, 7>    C -> Fm,  Cm -> G       W5: R L P
  H   <-, 8, 4>    C -> A♭m, Cm -> E       W8: P L P
  R′  <-, 7, 5>    C -> Gm,  Cm -> F       W7: L R P
  D   <+, 7, 7>    C -> G,   Cm -> Gm      the fifth up, Hook's D⁻¹
  D⁻¹ <+, 5, 5>    C -> F,   Cm -> Fm      the fifth down, Hook's (and D. Lewin's) D, p. 65

(the names and wechsels W_n: pp. 64-65 and Table 1, pp. 80-81; our D, the fifth up, follows C. Krumhansl, 1998, see
triads.fifth_up). Moves are composed left to right, "u then v" (p. 63), as words of flips are read here (`run`): the
product rule (p. 69, `mul`) reads v's two numbers swapped after a u that swaps the kind. The total transposition
tau = t+ + t- (p. 70) adds up along a product (p. 74). The moves with tau = 0 are Hook's Riemannian ones (p. 74): the
schritts <+, n, -n>, which move a major triad up by n and a minor one down by n (L then R is the schritt S7: a major
triad up a fifth, a minor one down a fifth, p. 120 note 15, so two flips are not a transposition of the triads), and
the wechsels <-, n, -n>; there are 24, made by L and R alone (Theorem 2.5, p. 76). A mirror (the inversion) is not
uniform (p. 65): it is no triple, and the triples that commute with every mirror are the Riemannian ones (our
computation; Hook p. 111 states the two groups centralize each other).

The words of the guide's tours (triads.TOURS) multiply to schritts of order 24 / length (LR <+, 7, 5> of order 12,
PRLR <+, 10, 2> of 6, ...), and so does every word that tours the 24 triads, of any length: our statement, checked on
every tour (scripts/theory_props_test.py) and proved in Lean for the five words and every word of at most six flips.
Not the other way: P P P P P R multiplies to <+, 3, 9>, of order 4, and comes back to C after two flips.

This is a copy of the spec, spec/lean/MusicSpec/UTT.lean, with its names: `UTT` (flip, up, down), `act`, `mul`, `ONE`,
`inv`, `tau`, `power`, `order`, `word`, `MOVES` its `moveTriples`. On every clock size the spec proves the product
rule (the product's action is one action then the other), associativity, the inverse and that tau adds; Hook
(p. 114) notes the triples and the dihedral group of tau = 0 carry over to a clock of n notes but that "it is not
clear" how L and R should be defined there. So the numbers of the moves below, and every fact naming them, are for
12 notes. scripts/spec_test.py compares the moves' triples and actions, their products two by two and the words'
triples and orders (utt.tsv). Nothing on a page uses this yet: there is no copy in theory.js.

A second layer beside triads.py, not a replacement: the flips there say which note moves; a triple says only where
the root goes.
"""

from collections.abc import Callable, Sequence
from typing import NamedTuple

from hearsight.pitch import FIFTH, SHARP_NAMES, Interval, PitchClass, between, up
from hearsight.triads import (
    FLIPS,
    TRIADS,
    Flip,
    H,
    N,
    R_prime,
    S,
    Triad,
    fifth_down,
    fifth_up,
    mirror,
)

C = PitchClass(0)


def plus(a: Interval, b: Interval) -> Interval:
    """Two distances one after the other: a fifth and a fourth make an octave (0)."""
    return between(C, up(up(C, a), b))


def minus(a: Interval) -> Interval:
    """The distance back: 7 (a fifth up) back is 5."""
    return between(up(C, a), C)


class UTT(NamedTuple):
    """Hook's <sign, t+, t->: `flip` when it swaps major and minor (sign -), `up` the move of a major triad's root,
    `down` of a minor triad's. Lean: `UTT`."""
    flip: bool
    up: Interval
    down: Interval


ONE = UTT(False, Interval(0), Interval(0))


def act(u: UTT, t: Triad) -> Triad:
    """What `u` does to a triad (Hook p. 64): the root up by `up` (major) or `down` (minor), the kind swapped when
    `flip`. L on C: E minor. Lean: `UTT.act`."""
    return Triad(up(t.root, u.up if t.major else u.down), t.major != u.flip)


def mul(u: UTT, v: UTT) -> UTT:
    """`u` then `v` (Hook's product rule, p. 69): after a `u` that swaps the kind, `v`'s numbers are read swapped.
    L then R: <+, 7, 5>. Lean: `UTT.mul`."""
    if u.flip:
        return UTT(not v.flip, plus(u.up, v.down), plus(u.down, v.up))
    return UTT(v.flip, plus(u.up, v.up), plus(u.down, v.down))


def inv(u: UTT) -> UTT:
    """The move back (Hook's Theorem 1.13, p. 71): each number taken back, and swapped when the kind is swapped. Lean:
    `UTT.inv`."""
    if u.flip:
        return UTT(True, minus(u.down), minus(u.up))
    return UTT(False, minus(u.up), minus(u.down))


def tau(u: UTT) -> Interval:
    """The total transposition t+ + t- (Hook p. 70): 0 for the Riemannian moves (p. 74), 2 for the fifth up. Lean:
    `UTT.tau`."""
    return plus(u.up, u.down)


def power(u: UTT, k: int) -> UTT:
    """`u` taken `k` times (k >= 0)."""
    out = ONE
    for _ in range(k):
        out = mul(out, u)
    return out


def order(u: UTT) -> int:
    """How many times `u` is taken to come back to doing nothing: L then R 12, P 2 (0 if not within 24).
    Lean: `UTT.order`."""
    t = ONE
    for k in range(1, len(TRIADS) + 1):  # no triple's order is more than the number of triads, 24
        t = mul(t, u)
        if t == ONE:
            return k
    return 0


def of_move(move: Callable[[Triad], Triad]) -> UTT | None:
    """The triple of a move on the triads, read from C and C minor (Hook p. 64), or None when the move is not uniform
    (does something else to another triad: a mirror)."""
    c, cm = move(Triad(C, True)), move(Triad(C, False))
    u = UTT(not c.major, between(C, c.root), between(C, cm.root))
    return u if all(act(u, t) == move(t) for t in TRIADS) else None


def word(w: Sequence[Flip]) -> UTT:
    """A word of flips as one triple, their product left to right: L P R is S, <-, 1, 11>. Lean: `UTT.word`."""
    out = ONE
    for f in w:
        out = mul(out, MOVES[f])
    return out


def is_schritt(u: UTT) -> bool:
    """Keeps the kind and tau = 0: a major triad up by n, a minor one down by n (Hook's S_n, p. 74)."""
    return not u.flip and tau(u) == 0


# Our moves as triples, in this order (Lean: `UTT.moveTriples`), and the move each stands for
# (12-note numbers: L's and R's are those of the 12-note clock, Hook p. 114)
MOVES: dict[str, UTT] = {
    "P": UTT(True, Interval(0), Interval(0)), "L": UTT(True, Interval(4), Interval(8)),
    "R": UTT(True, Interval(9), Interval(3)), "S": UTT(True, Interval(1), Interval(11)),
    "N": UTT(True, Interval(5), Interval(7)), "H": UTT(True, Interval(8), Interval(4)),
    "R′": UTT(True, Interval(7), Interval(5)), "D": UTT(False, FIFTH, FIFTH), "D⁻¹": UTT(False, minus(FIFTH), minus(FIFTH))}
MOVE_FUNCTIONS: dict[str, Callable[[Triad], Triad]] = {"P": FLIPS["P"], "L": FLIPS["L"], "R": FLIPS["R"], "S": S, "N": N,
                                                       "H": H, "R′": R_prime, "D": fifth_up, "D⁻¹": fifth_down}

# All the triples of the 12-note clock (Hook's 288, p. 64), and the Riemannian ones (tau = 0: 24, the words of L and R)
ALL: tuple[UTT, ...] = tuple(UTT(f, Interval(a), Interval(b)) for f in (False, True) for a in range(len(SHARP_NAMES))
                             for b in range(len(SHARP_NAMES)))
RIEMANN: tuple[UTT, ...] = tuple(u for u in ALL if tau(u) == 0)


def commutes_with_mirrors(u: UTT) -> bool:
    """Whether `u` commutes with every mirror of the clock (triads.mirror): exactly when tau = 0 (Lean:
    `UTT.commutes_mirrors_iff`)."""
    return all(act(u, mirror(s, C, t)) == mirror(s, C, act(u, t)) for s in map(PitchClass, range(len(SHARP_NAMES)))
               for t in TRIADS)
