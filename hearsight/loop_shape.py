"""A chord loop against its home chord (Tagg), and its shape: how its chords push forward or arrive (12tone).

Two readings of the same loop, shown in this order.

Home, and the way out and back (Philip Tagg, "Everyday Tonality II", 2014: the positions pp. 414-415,
Fig. 67, and pp. 424-425; the shuttles pp. 371-400). Read against the home chord, which the program takes
from the key it found (and which may be wrong), the loop's chords hold positions:

  home      the chord on the home root
  outgoing  the first chord after a home chord
  incoming  the last chord before a home chord
  medial    the chords between, the middle of the loop. With two chords away from home the second is
            medial and incoming (Fig. 67's note: in three-chord loops they are usually the same chord), so
            I-IV-V-V reads IV outgoing, V medial and incoming.
  A chord met at two places holds the positions of both (I-V-IV-V: V outgoing and incoming, IV medial).
  Each stretch between two home chords is read on its own; no home chord in the loop, no positions.
The positions only say where a chord sits, counted from home, and judge nothing: Tagg brings the words in
for loops in place of "dominant" and "subdominant" (p. 414), and the one choice made is which chord is
home, from the key. What he claims of them is his and is not used here: a chord that holds more positions
weighs more, the medial chord is the loop's other pole, its "counterpoise" (p. 424).

`positions(cycle, home)` gives each entry's positions (a cycle of roots: one entry per chord, a chord held
over entries in a row being one chord; lengths play no part), `shuttle(home, other, minor)` the type of a
two-chord loop with home in it ("plagal", "quintal", ...; on 12 notes), and `positions_line` the line for a
learner: "C home · Am outgoing · F medial · G incoming", "C home ↔ F: a plagal shuttle". Limits: roots
only (Tagg also reads chord qualities: his dorian shuttle, a minor home with a major IV, is plagal here);
the home root comes from the key; his "turnaround chord" (an incoming chord that leads back to the start,
p. 414) is not built; a loop with home twice (I-IV-I-V) gets each stretch's positions, a case the book does
not discuss; reversed, a stretch of two chords moves its medial to the other chord (I-IV-V-V backwards is
I-V-V-IV: V outgoing, IV medial and incoming). Spec: spec/lean/MusicSpec/Positions.lean.

The shape (12tone's chord-loop model) follows, from the roots alone.

A loop is heard as one harmonic object that keeps turning, not as a journey to a cadence. The model
(12tone, "I Listened To 500 Songs To Prove A Point", 2025, and earlier videos) describes it by its
shape, from the chord roots alone:

  slots    the loop's time split in four equal parts; each part is one "chord" of the loop. A chord
           held over two parts is two chords that sound the same (not moving is weak motion); two
           chords in one part are one chord, entered by the first and left by the last (a 3- or
           5-chord loop fits the same four slots)
  motion   from one slot to the next, by the roots: strong when they move by a 4th or 5th (the
           old resolution) or by a step (a half or whole tone, up or down); weak otherwise (3rds,
           the tritone, or no move)
  role     from the motion into a slot and out of it:
             connector    strong in, strong out: pushes on
             island       weak in, weak out: a detour that floats
             signpost     weak in, strong out: starts a run of resolutions
             destination  strong in, weak out: ends it, the loop arrives here
  kind     balanced: some momentum (a connector) and a resting point (a destination), with one
             island at most. Cascade: 3 strong moves (signpost, connector, connector, destination);
             Disc: 2 strong moves in a row (destination, island, signpost, connector);
           extreme: all connectors (pure momentum), or signposts and destinations alternating
             (pure structure);
           subdued: two islands or more (one strong move or none): it floats on purpose.
  anchor   the slots holding a destination: the chords the loop "arrives on" (not its home: that is
           Tagg's question above). In the model's 500-song survey (Billboard year-end
           songs, 1976-2025): slot 1 most often (100), then 3 (64), 4 (48), 2 (32); 71% of the loops
           balanced (2/3 of them Cascades), 22% extreme, 7% subdued.

The model reads 4-slot loops: a loop whose length in beats isn't a multiple of 4 gets no shape, nor one
with two chords in more than one slot or three in one (a longer progression, not a loop; 2 to 5 chords fit).
Loops of two chords are shown as Tagg's shuttles (`shuttle`). Their shape is kept in the data but is our own
extension, with no source: the model speaks of loops of three chords and more, and says nothing of two.
Read by the same rules, their kind comes from the chords' lengths alone: C for two bars then G for two is
"signpost and destination" (extreme), C for three bars then G for one is a Disc.
Rotating a loop moves its anchor but keeps its kind, so the kind holds wherever the loop is read
from; the slot numbers mean the model's only when the loop starts where the song's phrase does.
Read one chord later, a loop arrives one slot earlier: a Cascade or a Disc arrives in each of the four
slots from one of its chords. The key plays no part: a role is not a degree, and the home chord can
take any of the four; where the loop arrives and where its home is are two questions. Putting the four chords in another order is what changes the kind: they make
three loops (`reorderings`), told apart by how the chords pair up (`pairings`).

    shape([(0, 4), (7, 2), (5, 2)])   # C for 4 beats, G for 2, F for 2: slots C C G F
    -> {"kind": "balanced", "name": "Cascade", "roles": ["destination", "signpost", "connector",
        "connector"], "anchors": [1], "closed": False, "slots": [[0], [0], [7], [5]]}

Before a loop has a shape it has to be found. `cycle` finds it in a whole section, known in full.
While the music plays, the two live modes find it the same way from the root shown on each beat:
`segments` makes the chords heard so far, and `repeating` says how many chords the loop has once
the last ones repeat the ones before (2 to 8 chords heard twice in a row, each as long as the first
time within a beat or a quarter of its length). Where the loop then starts, and how long it is
kept, is each mode's own (hearsight/analysis.py, models/band/live.py).

Standard library only: imported by the live pages too.
"""

from collections.abc import Hashable, Iterable, Sequence
from typing import Literal, Protocol, TypedDict, TypeVar

from hearsight.pitch import Interval, PitchClass, between

Role = Literal["connector", "island", "signpost", "destination"]
LoopKind = Literal["balanced", "extreme", "subdued"]


class Shape(TypedDict):
    kind: LoopKind
    name: str
    roles: list[Role]
    slots: list[list[PitchClass]]
    anchors: list[int]  # the slot numbers 1-4 holding a destination
    closed: bool


class RootNames(Protocol):
    """What `describe` reads a root's text from: the 12 spellings (a list) or a dict root -> chord name."""
    def __getitem__(self, root: PitchClass, /) -> str: ...


Move = Literal["same root", "step", "third", "fourth or fifth", "tritone"]
# On 12 notes: a root move's name by the distance up, a move down being the same move as up the rest of the octave
_BY_DISTANCE: tuple[Move, ...] = ("same root", "step", "step", "third", "third", "fourth or fifth", "tritone",
                                  "fourth or fifth", "third", "third", "step", "step")
MOVES: dict[Interval, Move] = {Interval(i): m for i, m in enumerate(_BY_DISTANCE)}
STRONG = {d for d, move in MOVES.items() if move in ("step", "fourth or fifth")}  # 1, 2, 5, 7, 10, 11 half steps up
ROLES: dict[tuple[bool, bool], Role] = {(True, True): "connector", (False, False): "island", (False, True): "signpost",
                                        (True, False): "destination"}
HINT: dict[Role, str] = {"connector": "pushes on", "island": "floats", "signpost": "starts a resolution",
        "destination": "the loop arrives here"}


def strong(a: PitchClass, b: PitchClass) -> bool:
    """Whether the root move a -> b (pitch classes) is strong motion."""
    return between(a, b) in STRONG


def slots(chords: Sequence[tuple[PitchClass, int]], n: int = 4) -> list[list[PitchClass]] | None:
    """The roots heard in each of `n` equal parts of one cycle: [[root, ...]] (in order, repeats
    merged), from [(root, beats)] starting at the loop's first slot; None if the length doesn't split."""
    total = sum(beats for _, beats in chords)
    if not chords or total <= 0 or total % n:
        return None
    size = total // n
    out: list[list[PitchClass]] = [[] for _ in range(n)]
    t = 0
    for root, beats in chords:
        for k in range(t // size, min((t + beats - 1) // size, n - 1) + 1):
            if not out[k] or out[k][-1] != root:
                out[k].append(root)
        t += beats
    return out


def cycle(chords: Sequence[tuple[PitchClass, int]]) -> list[tuple[PitchClass, int]]:
    """The shortest cycle that repeats to make `chords` [(root, beats)] (a section heard as the same
    loop twice or more), chords of the same root in a row merged; the whole of it if none repeats.
    A section that starts within a chord ends within it too: its last chord is then the first part
    of its first one, and the cycle returned starts and ends on that chord, split as the section
    splits it (C:2 G:4 Am:4 F:4 C:2 for that loop played twice; shape() reads it from the C)."""
    merged: list[tuple[PitchClass, int]] = []
    for root, beats in chords:
        if merged and merged[-1][0] == root:
            merged[-1] = (root, merged[-1][1] + beats)
        else:
            merged.append((root, beats))
    n = len(merged)
    for p in range(1, n):
        if n % p == 0 and all(merged[i] == merged[i % p] for i in range(n)):
            return merged[:p]
    if n > 2 and merged[0][0] == merged[-1][0]:
        (root, first), (_, last) = merged[0], merged[-1]
        joined = [(root, last + first), *merged[1:-1]]  # the section as a circle, its two ends one chord
        for p in range(1, n - 1):
            if (n - 1) % p == 0 and all(joined[i] == joined[i % p] for i in range(n - 1)):
                return [(root, first), *joined[1:p], (root, last)]
    return merged


Segment = tuple[PitchClass, int, int]  # a chord heard: (root, index of its first beat, beats)


def segments(roots: Sequence[PitchClass | None], first: int = 0) -> list[Segment]:
    """The chords heard so far, from the root shown on each beat (oldest first, None for no chord;
    `first` is the index of the first beat). A beat with no chord joins the chord before it. The last
    chord is left out: it may not be over."""
    segs: list[list[int]] = []  # [root, index of its first beat, beats]: lists, as the beats grow in place
    for i, root in enumerate(roots, first):
        if segs and (root is None or root == segs[-1][0]):
            segs[-1][2] += 1
        elif root is not None:
            segs.append([root, i, 1])
    return [(PitchClass(root), start, beats) for root, start, beats in segs[:-1]]


def repeating(segs: Sequence[Segment], periods: Iterable[int] = range(2, 9)) -> int | None:
    """How many chords the loop being played has: the first p of `periods` whose last p chords repeat
    the p before them (the same roots, each as long as the first time within a beat or 25%), or None."""
    for p in periods:
        if len(segs) >= 2 * p and all(x[0] == y[0] and abs(x[2] - y[2]) <= max(1, 0.25 * y[2])
                                      for x, y in zip(segs[-2 * p:-p], segs[-p:])):
            return p
    return None


def held(chords: Sequence[tuple[PitchClass | None, int]]) -> list[tuple[PitchClass, int]]:
    """One cycle [(root, beats)] with its stretches of no chord (root None) joined to the chord before
    them, as `segments` joins a beat with no chord: the chord still sounds. The cycle is a circle, so a
    stretch at its start is the end of its last chord, kept first as a chord of its own (the cycle then
    starts within that chord, as `cycle` gives it). Chords of no beats are left out; [] with no root.
    A copy of `heldChords` in spec/lean/MusicSpec/ChordList.lean, compared with it, and `shape` given such
    a cycle with `shapeHeld`, by scripts/spec_test.py."""
    timed = [(r, n) for r, n in chords if n > 0]
    last = next((r for r, _ in reversed(timed) if r is not None), None)
    out: list[tuple[PitchClass, int]] = []
    for r, n in timed:
        if r is None and out:
            out[-1] = (out[-1][0], out[-1][1] + n)
        elif last is not None:
            out.append((last if r is None else r, n))
    return out


def shape(chords: Sequence[tuple[PitchClass | None, int]]) -> Shape | None:
    """The loop's shape (see the module docstring) from one cycle [(root, beats)], or None; a stretch of no
    chord (root None) is the chord before it, still sounding (`held`). Read from its first chord; when that
    puts two chords in more than one slot, from the chord that puts the fewest (a section that starts
    within a chord: one bar into a 2-bar chord)."""
    known = held(chords)
    best = None
    for k in [0, *range(len(known) - 1, 0, -1)]:  # the start, then earlier chords first (the chord it is within)
        s = slots(known[k:] + known[:k])
        if s is None:
            return None
        doubles = (sum(len(x) > 1 for x in s), max(map(len, s)))
        if best is None or doubles < best[0]:
            best = doubles, s
    assert best is not None  # the start's slots are read first, or None returned
    s = best[1]
    if len({r for slot in s for r in slot}) < 2 or best[0][0] > 1 or best[0][1] > 2:
        return None  # one chord, or more chords than a 4-slot loop holds (two in one slot at most)
    moves = [strong(s[i][-1], s[(i + 1) % 4][0]) for i in range(4)]  # out of slot i, into slot i+1
    roles = [ROLES[(moves[i - 1], moves[i])] for i in range(4)]
    k = sum(moves)
    kind: LoopKind
    if k == 4:
        kind, name = "extreme", "all connectors"
    elif k == 2 and moves[0] == moves[2]:
        kind, name = "extreme", "signpost and destination"
    elif k == 3:
        kind, name = "balanced", "Cascade"
    elif k == 2:
        kind, name = "balanced", "Disc"
    else:
        kind, name = "subdued", "islands"
    return {"kind": kind, "name": name, "roles": roles, "slots": s,
            "anchors": [i + 1 for i, r in enumerate(roles) if r == "destination"], "closed": s[0][0] == s[3][-1]}


def pairings(roots: Sequence[PitchClass]) -> list[int]:
    """The strong moves (0, 1 or 2) in each of the three ways of pairing up four roots a b c d: a-b
    with c-d, a-c with b-d, a-d with b-c. A loop makes neighbours of two pairings and leaves the third
    as its opposite chords (slots 1 and 3, slots 2 and 4); the two numbers it uses decide its kind,
    whatever the order inside: 2 and 2 all connectors, 2 and 1 a Cascade, 1 and 1 a Disc, 2 and 0
    signposts and destinations, less than that subdued (spec/lean/MusicSpec/Orders.lean)."""
    a, b, c, d = roots
    return [strong(a, b) + strong(c, d), strong(a, c) + strong(b, d), strong(a, d) + strong(b, c)]


def reorderings(roots: Sequence[PitchClass]) -> list[list[PitchClass]]:
    """The three loops four roots a b c d can make, the first kept first: a b c d, a b d c, a c b d.
    Every other order is one of them read from another chord or backwards, and has its kind. Each
    leaves out one of `pairings`: the second, the third, the first.

        reorderings([0, 5, 7, 9])   # C F G Am: pairings [2, 1, 1]
        -> [[0, 5, 7, 9], [0, 5, 9, 7], [0, 7, 5, 9]]   # a Cascade, a Cascade, a Disc"""
    a, b, c, d = roots
    return [[a, b, c, d], [a, b, d, c], [a, c, b, d]]


def label(sh: Shape | None) -> str:
    """The loop's kind in a few words, to group songs by: 'Cascade loop', 'Disc loop', 'extreme loop (all
    connectors)', 'extreme loop (signpost and destination)', 'subdued loop'; '' with no shape."""
    if not sh:
        return ""
    return {"balanced": f"{sh['name']} loop", "extreme": f"extreme loop ({sh['name']})", "subdued": "subdued loop"}[sh["kind"]]


def describe(sh: Shape | None, names: RootNames, numerals: RootNames | None = None) -> str:
    """One line for a learner: 'Cascade loop (balanced): C destination · F signpost · ... — arrives on C', or
    '... — keeps moving' when no slot holds a destination.
    `names`: the text for each root: the 12 pitch-class spellings, or a dict root -> chord name.
    `numerals`: the same for the chords' Roman numerals in the key, to name the chords the loop arrives on
    in it: '— arrives on Am (vi)'; a chord without one (no key, an empty text) is named alone. They change
    the tail only: the head and the slots stay as they are (scripts/loop_eval.py reads them)."""
    if not sh:
        return ""
    # the label, and what kind a Cascade or Disc is, what a subdued loop is made of (an extreme one's label says it)
    head = label(sh) + {"balanced": " (balanced)", "subdued": " (islands)"}.get(sh["kind"], "")
    parts = " · ".join(f"{'→'.join(names[r] for r in slot)} {role}" for slot, role in zip(sh["slots"], sh["roles"]))

    def resting(slot: list[PitchClass]) -> str:
        text = "→".join(names[r] for r in slot)
        marks = [numerals[r] for r in slot] if numerals is not None else []
        return f"{text} ({'→'.join(marks)})" if marks and all(marks) else text

    rests = [resting(sh["slots"][a - 1]) for a in sh["anchors"]]
    tail = f" — arrives on {' and '.join(dict.fromkeys(rests))}" if rests else " — keeps moving"
    return f"{head}: {parts}{tail}"


# ---------------------------------------------------------------- home, and the way out and back (Tagg)

Position = Literal["home", "outgoing", "medial", "incoming"]
POSITIONS: tuple[Position, ...] = ("home", "outgoing", "medial", "incoming")  # the order a chord's are named in
Shuttle = Literal["phrygian", "supertonic", "mediantal", "plagal", "quintal", "submediantal", "aeolian", "subtonic"]
# On 12 notes: Tagg's type of a two-chord shuttle by the distance from the home root up to the other root
# (pp. 371-400); none for the tritone and 11 half steps up, which he does not name
_SHUTTLE_BY_DISTANCE: tuple[Shuttle | None, ...] = (None, "phrygian", "supertonic", "mediantal", "mediantal", "plagal",
                                                    None, "quintal", "submediantal", "submediantal", "subtonic", None)
SHUTTLES: dict[Interval, Shuttle] = {Interval(i): t for i, t in enumerate(_SHUTTLE_BY_DISTANCE) if t}
AEOLIAN = Interval(8)  # on 12 notes: the submediantal shuttle from a minor home chord (i-♭VI), his aeolian shuttle

Root = TypeVar("Root", bound=Hashable)


def _excursion(k: int, j: int) -> tuple[Position, ...]:
    """The positions of chord j (from 0) of k chords between two home chords: the first outgoing, the last
    incoming, those between medial; of two, the second is medial and incoming (`excursion` in the spec)."""
    on: tuple[tuple[Position, bool], ...] = (("outgoing", j == 0), ("medial", 0 < j and (j + 1 < k or k == 2)),
                                             ("incoming", j + 1 == k))
    return tuple(p for p, at in on if at)


def positions(cycle: Sequence[Root], home: Root) -> list[tuple[Position, ...]]:
    """The positions of each entry of a loop (a cycle of roots, one entry per chord; entries in a row with the
    same root are one chord, held) against the home root, in the cycle's order: ("home",) on the home root,
    else some of outgoing, medial, incoming in that order (see the module docstring). Each stretch between two
    home chords is read on its own, round the cycle; every entry is () when the home root is not in the loop.
    A position says where the chord sits, counted from home, not what it does or weighs: those are Tagg's claims.
    Roots of any kind: only equality is used. A copy of `positions` in spec/lean/MusicSpec/Positions.lean,
    compared with it by scripts/spec_test.py.

        positions([0, 9, 5, 7], 0)   # C Am F G in C
        -> [("home",), ("outgoing",), ("medial",), ("incoming",)]"""
    out: list[tuple[Position, ...]] = [() for _ in cycle]
    if home not in cycle:
        return out
    n, start = len(cycle), list(cycle).index(home)
    away: list[int] = []  # the entries since the last home chord

    def close() -> None:   # the stretch `away` read as one excursion: which chord each entry holds, then how many
        chords = [0]
        for a, b in zip(away, away[1:]):
            chords.append(chords[-1] + (cycle[a] != cycle[b]))
        for i, j in zip(away, chords):
            out[i] = _excursion(chords[-1] + 1, j)

    for t in range(n):
        i = (start + t) % n
        if cycle[i] == home:
            close()
            away = []
            out[i] = ("home",)
        else:
            away.append(i)
    close()
    return out


def shuttle(home: PitchClass, other: PitchClass, minor: bool = False) -> Shuttle | None:
    """Tagg's type of the two-chord shuttle between the home chord and another, by their roots (on 12 notes):
    "plagal" for C home with F, "quintal" for F home with C (the same two chords read from the other); with a
    minor home chord (`minor`), A minor with F is "aeolian". None for the same root, the tritone and 11 half
    steps up. Roots only: his dorian shuttle (a minor home with a major IV) is plagal here."""
    d = between(home, other)
    return "aeolian" if minor and d == AEOLIAN else SHUTTLES.get(d)


def positions_line(cycle: Sequence[PitchClass], home: PitchClass, names: RootNames, minor: bool = False) -> str:
    """One line for a learner, each chord once from the home chord on, with its positions:
    'C home · Am outgoing · F medial · G incoming', 'C home · F outgoing · G medial and incoming'; two chords as
    a shuttle, 'C home ↔ F: a plagal shuttle'; '' when the home root is not in the loop. `names` as `describe`
    takes it; `minor` for a minor home chord (the aeolian shuttle)."""
    if home not in cycle:
        return ""
    pos, n, start = positions(cycle, home), len(cycle), list(cycle).index(home)
    held: dict[PitchClass, set[Position]] = {}
    for t in range(n):
        i = (start + t) % n
        held.setdefault(cycle[i], set()).update(pos[i])
    if len(held) == 2:
        other = next(r for r in held if r != home)
        kind = shuttle(home, other, minor)
        what = f"{'an' if kind[0] in 'aeiou' else 'a'} {kind} shuttle" if kind else "a shuttle with no type name"
        return f"{names[home]} home ↔ {names[other]}: {what}"
    return " · ".join(f"{names[r]} {' and '.join(p for p in POSITIONS if p in ps)}" for r, ps in held.items())
