"""Harmony trees: the cheapest ways to nest a chord sequence, each chord waiting for a later one, the rhythm helping
choose among them.

The tree (Rohrmeier, "The Syntax of Jazz Harmony", Music Theory and Analysis 7(1), 2020, rules (1)-(13), pp. 16-19: every rule there
rewrites a symbol X into a chord that prepares or prolongs X, then X, so the head of a part is its last chord). A tree
over chords i..j-1 is the chord alone, or a cut at k: the part i..k-1, whose last chord k-1 waits for the last chord
j-1 of the part k..j-1, then that part. The cut is explained when `waiting.dep(chord k-1, chord j-1)` names a rule
(waiting.py: an applied dominant, a fifth in the mode, ii before V, a tritone substitute...), and costs
`Costs.rule`; else it is a join no rule explains, at `Costs.unexplained`, so that every sequence gets a tree. A chord
waiting.py cannot read (`None`: a sus or augmented chord) only joins unexplained. Read with a pile left to right, the
same rules close a phrase exactly when such a tree with no unexplained join exists (music-conjectures, `GreedySound`
and `GreedyComplete`, on waiting.py's module docstring).

The rhythm (the metrical strength of a chord, after the test bench of music-conjectures, `scripts/jht_metre.py` and
`notes/problems/harmony-syntax.md`, "Costs that see the rhythm"). A chord that does not start a bar has strength 0;
one that starts a bar 1, and one more for each time 2 divides the number of bars before it, at most 5 (the first
bar 5, the fifth 3, the ninth 4). Where a part of three chords or more is cut, the chord that starts its second half
is compared with the strongest chord the part could be cut at: `gap` steps weaker, the cut costs `RHYTHM[gap]` bits,
-log2 of how often the experts of the Jazz Harmony Treebank (Harasim, Finkensiep, Ericson, O'Donnell and Rohrmeier,
ISMIR 2020) cut there when they could: 1008 times of 2239 at the strongest chord, 495 of 2617 one step weaker, then
10%, 6%, 3% and 2% (the rates printed in that note; nothing else is taken from the treebank). Times `Costs.rhythm`.

The costs of the rules are this program's own choice: every explained cut the same (`rule`), so the harmony says which
trees may be drawn and the rhythm chooses among them; a cut no rule explains pays `unexplained`, more than the rhythm
can give back on a short part. The cheapest trees (`trees`, the `count` cheapest, by CKY with that many per part) are
the cheapest for these numbers: that such a parser returns a cheapest tree, for any costs paid per rule and per cut,
is proved in Lean in music-conjectures (`Grammar/GrammarCut.lean`, `bestCut_optimal`); this Python is tested, not
proved (docs/proofs.html).

On other note clocks: the rules are waiting.py's, on places of the chain of fifths; the rhythm has no notes.

Limits: one key for the whole sequence (modulation only through applied chords); every head is a part's last chord
(a turnaround after the tonic heads the tree); bars counted from the first chord, so a section of an odd number of
bars shifts the strengths after it; chords that start between beats count as off the bar.
"""

from dataclasses import dataclass
from fractions import Fraction
from math import log2

from hearsight import waiting
from hearsight.waiting import Chord, Clock, Key

# Bits for a cut `gap` steps weaker than the strongest place the part could be cut at (the module docstring)
SPLIT_RATES = (Fraction(1008, 2239), Fraction(495, 2617), Fraction(10, 100), Fraction(6, 100), Fraction(3, 100),
               Fraction(2, 100))
RHYTHM = tuple(-log2(r) for r in SPLIT_RATES)
STRONGEST = len(SPLIT_RATES) - 1   # the strength of the first bar, and the most a chord gets


@dataclass(frozen=True)
class Costs:
    """Bits for an explained cut, for a cut no rule explains, and the weight of the rhythm."""
    rule: float = 1.0
    unexplained: float = 6.0
    rhythm: float = 1.0


@dataclass(frozen=True)
class Tree:
    """A part of the sequence, chords lo..hi-1, headed by chord hi-1: a leaf, or a cut at `cut` (the left part
    lo..cut-1 waits for the right part cut..hi-1) by the rule `why` (None: no rule explains it)."""
    lo: int
    hi: int
    cost: float
    cut: int | None = None
    why: str | None = None
    left: "Tree | None" = None
    right: "Tree | None" = None

    def parts(self) -> list["Tree"]:
        """Every part of the tree, the tree first, then its left part's, then its right part's."""
        if self.left is None or self.right is None:
            return [self]
        return [self, *self.left.parts(), *self.right.parts()]

    def text(self, names: list[str]) -> str:
        """The tree as brackets of the chords' names: ((C (Dm G)) C)."""
        if self.left is None or self.right is None:
            return names[self.lo]
        return f"({self.left.text(names)} {self.right.text(names)})"


def strength(onset: Fraction, bar: Fraction) -> int:
    """The metrical strength of a chord starting `onset` beats after the first, in bars of `bar` beats."""
    if onset % bar:
        return 0
    v, m = 1, int(onset // bar)
    while m % 2 == 0 and v < STRONGEST:
        m //= 2
        v += 1
    return v


def strengths(beats: list[Fraction], bar: Fraction) -> list[int]:
    """The strength of each chord of a sequence, from the beats each lasts."""
    out: list[int] = []
    at = Fraction(0)
    for b in beats:
        out.append(strength(at, bar))
        at += b
    return out


def trees(chords: list[Chord | None], strong: list[int], key: Key, clock: Clock, pop: bool = False,
          costs: Costs = Costs(), count: int = 3) -> list[Tree]:
    """The `count` cheapest trees over the chords, cheapest first; ties keep the order the cuts are tried in (the
    left one first)."""
    n = len(chords)
    best: dict[tuple[int, int], list[Tree]] = {(i, i + 1): [Tree(i, i + 1, 0.0)] for i in range(n)}
    for size in range(2, n + 1):
        for lo in range(n - size + 1):
            hi = lo + size
            top = max(strong[lo + 1:hi]) if size > 2 else 0
            found: list[Tree] = []
            head = chords[hi - 1]
            for cut in range(lo + 1, hi):
                y = chords[cut - 1]
                why = waiting.dep(y, head, key, clock, pop) if y is not None and head is not None else None
                pay = costs.rule if why else costs.unexplained
                if size > 2:
                    pay += costs.rhythm * RHYTHM[min(top - strong[cut], STRONGEST)]
                for a in best[(lo, cut)]:
                    for b in best[(cut, hi)]:
                        found.append(Tree(lo, hi, a.cost + b.cost + pay, cut, why, a, b))
            found.sort(key=lambda t: t.cost)
            best[(lo, hi)] = found[:count]
    return best[(0, n)] if n else []


def spans(t: Tree) -> set[tuple[int, int]]:
    """The parts of two chords or more, as (lo, hi)."""
    return {(p.lo, p.hi) for p in t.parts() if p.hi - p.lo >= 2}
