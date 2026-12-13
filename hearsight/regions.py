"""One-octave regions of the pads: connected groups of pads that hold every note once, and the swap of one pad.

On a grid of pads (hearsight/pads.py: pad (a, b) is `a` steps up-right and `b` up-left of a starting pad, a layout
gives the two steps) every note comes back again and again. A **one-octave region** (`is_region`) is a set of pads

- with as many pads as the clock has notes, every note on exactly one of them, and
- in one piece: from any of its pads to any other through pads of the region that touch.

Two meanings of touching (`TOUCH`): `"thirds"`, the four pads one step up-right, up-left, down-left and down-right
(a major or a minor third away in both layouts), and `"pads"`, the six pads a hexagonal pad touches (pads.NEIGHBOURS:
the fifth too in the Tonnetz layout, the half step in the Exquis one). The copies of a region moved by the pads
that hold one note cover the whole grid once: a region is one tile of the keyboard, the octave under one hand.

The question (how many are there, how to list them) is D. Feldman's, MathOverflow question 92966 (2012; read),
asked as coming from music theory, for a subgroup of the square grid; there a region is a connected fundamental
domain. A fundamental domain that is a polyomino is a polyomino that tiles the plane by
translation: D. Beauquier and M. Nivat, "On translating one polyomino to tile the plane", Discrete Comput. Geom. 6
(1991), pp. 575-592 (read second hand, in the notes of the proof below).

**The count** (`regions`, up to moving the region; ours, by enumeration here, and proved in Lean in music-conjectures,
below: `count_twelve` and `count_twelve_hex`): on 12 notes with the pads' thirds, 747 with `"thirds"` and 3,487 with
`"pads"`, the same sets of pads in both layouts (`same_in_both`: the
Tonnetz layout's notes are the Exquis layout's times 7, pads.circle_of_fifths, which keeps different notes
different). The 3 by 4 block of the torus (triads.torus_note: 3 major thirds by 4 minor thirds) is one of them
(`BLOCK`). Method: grow connected sets one pad at a time, keeping those whose notes are all different (a connected set
has a pad whose removal leaves it connected, so none is missed), each stored moved to the corner (`at_corner`).

**The swap** (`swaps`, `swap`). One pad of the region is given up and its note taken back on another pad, the rest
kept, the result a region again: the pad that leaves must leave the rest in one piece, the pad that comes must touch
the rest. The idea is R. Bacher's, in his answer to the question above (2012; read), which leaves open whether every
region is then reached from any other. **It is**: proved in Lean with Mathlib in this project's second repository,
music-conjectures (`MusicConjectures.Periodic.mo92966_main`, file MusicConjectures/GridSwaps.lean, for the square
grid of any dimension and any subgroup of finite index: here `"thirds"`, on any clock), not in spec/lean, which has no
Mathlib. The proof reads a region with a spanning tree as a spanning tree of the grid folded by the notes, and a swap
as a leaf of that tree hung elsewhere; that such leaf exchanges link all spanning trees of a graph with no cut vertex
is, for simple graphs, Theorem 1 of A. Kaneko and K. Yoshimoto, "The connectivities of leaf graphs of 2-connected
graphs", J. Combin. Theory Ser. B 76 (1999), pp. 155-169 (read: pp. 155-158, 169; stated there as well known), studied
before by H. Broersma and Li Xueliang, Ars Combin. 43 (1996), pp. 225-231 (read second hand: its Theorem 1). The
six touching pads are proved there too (`allLinked_hex`, MusicConjectures/PadsAndTriads.lean: the same argument,
the folded graph again one with no cut vertex), a region moved counting as the same region; here `groups` computes
it again (the 3,487 are one group, as are the 747).

**On the device** (`SEEN`, `placements`). The Exquis's 61 pads as the player sees them with the tilted Tonnetz
setting (pads.SETTINGS["tonnetz"]: held turned, each pad its own note) hold 4,728 placed regions with `"thirds"` and
25,212 with `"pads"` (461 and 2,569 of the shapes fit); every one is reached from any other by swaps that never
leave the 61 pads (`groups` with `inside`; computed, ours).

**The pavement** (`copy_of`, `period_basis`; ours, elementary). A move that keeps every note is a period. A region
holds every note once, so each pad of the endless grid has exactly one pad of the region with its note, the move
between them is a period, and the copies of the region moved by all periods cover the grid with no gap and no
overlap: `copy_of` says which copy holds a pad. The periods are the sums of two of them (`period_basis`).

**What a region holds** (`triangles`, `triads_inside`, `width`). In the Tonnetz layout three pads touching each other
are a major triad (the triangle pointing up) or a minor one (pointing down): a region holds at most 12 of the 24
triads whole (the block: 6 major, 6 minor), and some hold none. `width` is the longest way across, walking inside.

The spec is spec/lean/MusicSpec/Regions.lean (octaveregions.tsv, compared by scripts/spec_test.py); the browser's copy is
hearsight/webui/theory.js (isRegion, regionSwaps, regions...), compared by scripts/theory_js_test.py.

Limits: sets of pads on an endless grid, counted up to moving them, not up to turning or mirroring the grid. The
steps must reach every note of the clock (4 and 3 do on 12; 8 and 6 on 24 do not: no region then, `regions` is
empty). The counts are enumerations. Nothing here knows the hand: a region 11 pads long is as good as the block.

Standard library only: imported by the guide's tests.
"""

from collections import deque
from collections.abc import Callable, Collection, Iterable
from math import gcd
from typing import Literal

from hearsight import pads, triads
from hearsight.pads import Layout, Pad, Steps
from hearsight.pitch import PitchClass

Touching = Literal["thirds", "pads"]
Region = frozenset[Pad]

CLOCK = 12  # the notes of the octave: every function takes another clock size
# The pads a pad touches: by the two steps of a layout only (thirds on 12 notes), or the six of a hexagonal pad
TOUCH: dict[Touching, tuple[Pad, ...]] = {"thirds": ((1, 0), (0, 1), (-1, 0), (0, -1)), "pads": pads.NEIGHBOURS}
# On 12 notes: the block of 3 major thirds by 4 minor thirds, the tile of the torus (triads.torus_note)
BLOCK: Region = frozenset((a, b) for a in range(3) for b in range(4))
# The device's 61 pads as the player sees them with the tilted Tonnetz setting, pad 0 at (0, 0), the left end
SEEN: Region = frozenset(pads.turn(p) for p in pads.WINDOW)


def note_at(steps: Steps, pad: Pad, clock: int = CLOCK) -> int:
    """The note on `pad`, counted round a clock of `clock` notes from the starting pad's (0): with the Tonnetz
    layout's steps (4, -3), 7 on the pad to the right (1, -1)."""
    return (steps[0] * pad[0] + steps[1] * pad[1]) % clock


def _touching(pad: Pad, touching: Touching) -> list[Pad]:
    return [(pad[0] + da, pad[1] + db) for da, db in TOUCH[touching]]


def connected(cells: Collection[Pad], touching: Touching) -> bool:
    """Whether the pads are in one piece: each reached from the first through pads of the set that touch. No pad at
    all is not one piece."""
    todo, seen = deque(list(cells)[:1]), set(list(cells)[:1])
    while todo:
        for new in _touching(todo.popleft(), touching):
            if new in cells and new not in seen:
                seen.add(new)
                todo.append(new)
    return len(seen) == len(set(cells)) > 0


def is_region(cells: Collection[Pad], steps: Steps, touching: Touching, clock: int = CLOCK) -> bool:
    """Whether the pads are a one-octave region: as many as the clock has notes, every note once, in one piece."""
    return (len(set(cells)) == clock and len({note_at(steps, pad, clock) for pad in cells}) == clock
            and connected(cells, touching))


def at_corner(cells: Iterable[Pad]) -> Region:
    """The pads moved so that the least `a` and the least `b` among them are 0: one name for a shape wherever it is."""
    cells = list(cells)
    low_a, low_b = min(a for a, _ in cells), min(b for _, b in cells)
    return frozenset((a - low_a, b - low_b) for a, b in cells)


def regions(steps: Steps, touching: Touching, clock: int = CLOCK) -> list[Region]:
    """Every one-octave region, up to moving it, each at the corner, in the order of their sorted pads: 747 with the
    pads' steps and "thirds", 3,487 with "pads" (on 12 notes; 44 and 85 on 7 notes with steps 2 and 1). Grown one pad
    at a time from one pad, keeping the sets whose notes are all different."""
    level: set[Region] = {frozenset([(0, 0)])}
    for _ in range(clock - 1):
        grown: set[Region] = set()
        for cells in level:
            used = {note_at(steps, pad, clock) for pad in cells}
            for pad in cells:
                for new in _touching(pad, touching):
                    if new not in cells and note_at(steps, new, clock) not in used:
                        grown.add(at_corner(cells | {new}))
        level = grown
    return sorted(level, key=sorted)


def same_in_both(touching: Touching) -> bool:
    """Whether the Exquis layout and the Tonnetz layout have the same one-octave regions, pad for pad (they do: one
    layout's notes are the other's times 7, and times 7 keeps different notes different on 12 notes)."""
    return regions(pads.STEPS["exquis"], touching) == regions(pads.STEPS["tonnetz"], touching)


def swaps(cells: Collection[Pad], steps: Steps, touching: Touching, clock: int = CLOCK,
          inside: Collection[Pad] | None = None) -> list[tuple[Pad, Pad]]:
    """The swaps of a region, each (the pad that leaves, the pad that comes), sorted: the pad that leaves leaves the
    rest in one piece, the pad that comes holds the same note, is another pad and touches the rest. With `inside`,
    only the pads that come on one of those (the device's). From the block: 14 with "thirds", 16 with "pads"."""
    region, out = frozenset(cells), []
    for leaves in region:
        rest = region - {leaves}
        if rest and not connected(rest, touching):
            continue
        note = note_at(steps, leaves, clock)
        around = {new for pad in rest for new in _touching(pad, touching)} - region
        out += [(leaves, comes) for comes in around
                if note_at(steps, comes, clock) == note and (inside is None or comes in inside)]
    return sorted(out)


def swap(cells: Collection[Pad], leaves: Pad, comes: Pad) -> Region:
    """The region after one swap: `leaves` given up, `comes` taken."""
    return (frozenset(cells) - {leaves}) | {comes}


def groups(found: Collection[Region], name: Callable[[Iterable[Pad]], Region] = at_corner) -> int:
    """Into how many groups the regions fall when two that share all pads but one are joined: 1 says every one of
    them is reached from any other by swaps through regions of `found`. Regions are compared by `name` of their
    pads: moved to the corner (regions up to moving them), or `frozenset` for placed regions, as they lie."""
    listed = list(found)
    parent: list[int] = list(range(len(listed)))

    def root(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x  # ty: ignore[unsound-return]  (root fills parent, which root reads: ty stops at the circle)

    first: dict[Region, int] = {}
    for index, cells in enumerate(listed):
        for pad in cells:
            if len(cells) > 1:
                other = first.setdefault(name(cells - {pad}), index)
                parent[root(index)] = root(other)
    return len({root(x) for x in range(len(listed))})


def placements(shape: Collection[Pad], inside: Collection[Pad]) -> list[Region]:
    """Every way to lay `shape` on the pads `inside`, moved but not turned, sorted."""
    anchor = min(shape)
    moved = (frozenset((a - anchor[0] + pa, b - anchor[1] + pb) for a, b in shape) for pa, pb in inside)
    return sorted((cells for cells in moved if cells <= frozenset(inside)), key=sorted)


def width(cells: Collection[Pad], touching: Touching) -> int:
    """The longest way across a region: the most steps between two of its pads, walking through its pads only. 5 for
    the block (corner to corner, with either touching); 11 for twelve pads in a row."""
    longest = 0
    for start in cells:
        steps, todo = {start: 0}, deque([start])
        while todo:
            pad = todo.popleft()
            for new in _touching(pad, touching):
                if new in cells and new not in steps:
                    steps[new] = steps[pad] + 1
                    todo.append(new)
        longest = max(longest, *steps.values())
    return longest


def triangles(cells: Collection[Pad]) -> list[tuple[Pad, bool]]:
    """The triangles of three pads touching each other that lie whole in the set, sorted: (the left pad, pointing
    up). Up: the pad, the one to its right and the one up-right; down: the pad, the one to its right and the one
    down-right."""
    out = []
    for a, b in cells:
        if (a + 1, b - 1) in cells:
            out += [((a, b), up) for up, third in ((True, (a + 1, b)), (False, (a, b - 1))) if third in cells]
    return sorted(out)


def period_basis(steps: Steps, clock: int = CLOCK) -> tuple[Pad, Pad]:
    """Two periods, (p, q) and (0, r), every period a sum of whole multiples of them, one way only: a period is a
    move that keeps every note (`note_at` 0: with the pads' steps on 12 notes, 3 pads up-right or 4 up-left, so
    (3, 0) and (0, 4)). r is the fewest steps up-left that come back to the note, p the fewest up-right that reach a
    note the steps up-left reach, q the least such number of steps up-left (the lattice's Hermite normal form;
    ours, elementary)."""
    r = clock // gcd(steps[1], clock)
    p = gcd(steps[1], clock) // gcd(steps[0], gcd(steps[1], clock))
    q = next(q for q in range(r) if note_at(steps, (p, q), clock) == 0)
    return (p, q), (0, r)


def copy_of(cells: Collection[Pad], steps: Steps, pad: Pad, clock: int = CLOCK) -> Pad:
    """Which copy of the region holds `pad`: the move from the region's pad with `pad`'s note to `pad`, a period
    (`period_basis`). A region holds every note once, so every pad of the endless grid has one pad of the region with
    its note, and the copies of the region moved by every period cover the grid with no gap and no overlap (the
    pavement: figure 3e). (0, 0) on the region itself. The argument is ours, elementary; the tiling by translation
    is the setting of the question cited at the top. For a set that is not a region, the first of its sorted pads
    with that note; ValueError if none."""
    note = note_at(steps, pad, clock)
    held = next((c for c in sorted(cells) if note_at(steps, c, clock) == note), None)
    if held is None:
        raise ValueError(f"no pad of the set holds note {note}")
    return pad[0] - held[0], pad[1] - held[1]


def triads_inside(cells: Collection[Pad], home: PitchClass) -> list[triads.Triad]:
    """The major and minor triads whose three pads lie whole in the set, in the Tonnetz layout with `home` on pad
    (0, 0), in the order of `triangles`: a triangle pointing up is the major triad on its left pad's note, one
    pointing down the minor triad on it. The block from C: 6 major and 6 minor."""
    layout: Layout = "tonnetz"
    return [triads.Triad(pads.note(layout, home, pad), up) for pad, up in triangles(cells)]
