"""Chords left waiting: which chord waits for which, read left to right with a pile, or round a loop, on any
note clock whose fifth makes a chain.

The rules (Rohrmeier, "The Syntax of Jazz Harmony", Music Theory and Analysis 7(1), 2020, rules (1)-(13),
pp. 16-19). A chord y can wait for, and be settled by, a later chord x (`dep`). The rules are tried in this order,
and each names how far the roots are as a place on the chain of fifths (PLACES: a fifth is 1, a fourth -1, a whole
step 2, a major third 4, a minor third -3, the leading tone's half step 5, ♭II's -5, a minor seventh -2, a major
sixth 3, ♭VI -4, the tritone 6, the chromatic half step 7):

  prolongs        y and x on the same root, of the same family
  V/X             y a fifth above x, major-like, not a major seventh (the applied dominant)
  diatonic fifth  y a fifth above x, both chords in the key's mode
  vii°/X          y a leading-tone half step below x, diminished
  ii before V     y a fifth above x, minor
  tritone sub     y a ♭II half step above x, a dominant seventh, x not a seventh chord
  IV → V, ♭VI → V y on IV or ♭VI of the key, x on V, major-like

With `pop` (Open Music Theory, version 2, "Modal Schemas" and the pop-rock chapters after Spicer 2017,
pp. 605-643), five steps of pop and rock harmony settle too: IV or iv → I, ♭VII → I, ♭VI → ♭VII, II → IV and
♭VII → IV.

Then, always, three jazz moves, tried last, as music-conjectures adds them after its rules (JazzRules.lean, `jazzRel`):

  passing °7        y a diminished seventh a tritone above x, x major-like: ♯iv°7 → I (M. Levine, The Jazz Theory
                    Book, Sher Music 1995, ch. 10, the jazz blues; Rohrmeier 2020 reads diminished chords as passing
                    chords or dominant substitutes)
  half-step V7      y and x dominant sevenths, y a half step above x, either half step: ♭II's -5 (B♭7 → A7) or the
                    chromatic half step's 7 (A7 → A♭7), the falling dominants of the descending blues (Levine, ch. 10,
                    Fig. 10-9, p. 228; D. Tymoczko, A Geometry of Music, Oxford UP 2011, §10.6, pp. 374-377)
  major-third keys  y and x major sevenths, y a major third above x: the keys of Coltrane's changes, C → A♭ → E → C
                    (D. Demsey, "Chromatic third relations in the music of John Coltrane", Annual Review of Jazz
                    Studies 5, 1991). Three such steps come back home only where the fifth's order divides 12: on 19
                    and 31 notes A♭ → E is 8 places, a diminished fourth, and A♭maj7 stays waiting.

The pile (`pile`). Reading left to right, each new chord takes off the top of the pile every waiting chord it
settles, then goes on the pile itself. What a chord leaves waiting is the pile less a tonic chord at its bottom
and a tonic chord on its top (`waiting`); a phrase is closed when only the tonic is left. Taking the longest run
the new chord settles is never worse than taking fewer, so the pile closes on a progression exactly when the grammar
derives it from the tonic (proved for any rule set: music-conjectures, `GreedySound` and `GreedyComplete`).

A loop is not a pile: read round and round, a loop that never settles only adds to it. A loop is read as a ring of
steps (`ring`), each step to the next chord and the step back to the first: it settles (a rule above), holds (the
same chord, prolongs) or moves on (none). Its home (`home`) is the key that scores best (`home_score`, a heuristic of
this program, not a rule of the sources): 3 for each step into the tonic by an applied dominant, a leading-tone chord
or a tritone substitute, 1 for every other settling step, half a point for each chord of the mode and each chord on
the tonic, minus 1 for each chord outside the mode, 1 when the last chord is not the tonic and can wait for it, minus
1.5 for a mode other than major and minor.

On other note clocks. Every rule compares places on the chain of fifths, never notes: on a clock of `n` notes with a
fifth of `g` steps, the place p is the note p·g (`Clock.note`). A key's mode is a window of seven places (MODES: major
from IV to VII, -1 to 5). On 19 notes (fifth 11 steps) and 31 (fifth 18) the same progressions get the same readings,
endings, homes and rings as on 12 (music-conjectures, ProgressionClock.lean, HarmonyClock.lean, FormClock.lean); the
endings hold on every clock whose fifth needs at least 4 steps to come back (EndingsByOrder.lean). Chords are kept as
places from C (`Chord.place`), so that C♯ and D♭, one note on 12, are two notes on 19 and 31. What depends on there
being 12 notes: CLOCKS[12] and the sketchpad's 12-note chords read as places (`place_of`).

What could come next (`next_chords`): from a pile, the chords of the key (`candidates`: the mode's triads and the
applied dominant seventh of each but the diminished one) that resolve its top (take it off, and maybe more), the same
chord in another colour (prolongs: the pile stays), a chord that opens a new tension with the chord that then settles
both, and the shortest way home (`way_home`: chords each settled by the next, until the pile holds the tonic alone).
These are choices of this program for the sketchpad, read from the rules above.

Why a dominant goes there (`climb`): the reason in the words of the key. In the steps V/X and vii°/X the note a half step
under x's root sounds in y (the third of a dominant, the root of a leading-tone chord) and climbs to it: G to C in C, B to C;
D to G, F♯ to G. That a dominant goes home is the authentic cadence (Open Music Theory, version 2, "Introduction to Harmony,
Cadences, and Phrase Endings", p. 378), and before another chord of the key a tonicization ("Tonicization", p. 447); that the
note a half step below is what climbs is read here from the chords' notes. It says whether that note is outside the key's
seven (F♯; a minor key's raised seventh too) and whether x is on the tonic.

Limits: roots and families only (no inversions, no extensions, no bass); no melody, metre or modulation.
"""

from dataclasses import dataclass
from typing import Literal

Family = Literal["maj", "min", "dim"]
Seventh = Literal["", "7", "maj7", "m7", "ø7", "°7"]
Mode = Literal["lydian", "major", "mixolydian", "dorian", "minor", "phrygian"]

# Places on the chain of fifths (fifths up from the root)
PLACES = {"fifth": 1, "fourth": -1, "whole step": 2, "major third": 4, "minor third": -3, "leading tone": 5,
          "flat two": -5, "minor seventh": -2, "major sixth": 3, "flat six": -4, "tritone": 6, "chromatic half step": 7}
# A family's notes as places from its root: major (root, major third, fifth), minor, diminished (minor third,
# diminished fifth: six fifths down, not the augmented fourth six up, which is another note on 19 and 31)
FAMILY_PLACES: dict[Family, tuple[int, ...]] = {"maj": (0, 4, 1), "min": (0, -3, 1), "dim": (0, -3, -6)}
# The sevenths a family takes: the triad alone first
FAMILY_SEVENTHS: dict[Family, tuple[Seventh, ...]] = {"maj": ("", "7", "maj7"), "min": ("", "m7"), "dim": ("", "ø7", "°7")}
# A seventh's place from the root
SEVENTH_PLACE: dict[Seventh, int | None] = {"": None, "7": -2, "maj7": 5, "m7": -2, "ø7": -2, "°7": -9}
# A mode: the lowest of its seven places on the chain, from its tonic (major: IV V I ... VII is -1 to 5)
MODES: dict[Mode, int] = {"lydian": 0, "major": -1, "mixolydian": -2, "dorian": -3, "minor": -4, "phrygian": -5}
# The tonic chord's family in each mode
TONIC_FAMILY: dict[Mode, Family] = {"lydian": "maj", "major": "maj", "mixolydian": "maj", "dorian": "min",
                                     "minor": "min", "phrygian": "min"}
LETTERS = "FCGDAEB"   # the chain of fifths' letters, F at place -1 from C


@dataclass(frozen=True)
class Clock:
    """A note clock of `n` notes whose fifth is `g` steps."""
    n: int
    g: int

    def note(self, place: int) -> int:
        """The note at `place` on the chain of fifths, as steps above the chain's place 0."""
        return place * self.g % self.n


# The three note clocks the sketchpad plays: 12 notes, 19 and 31 (meantone fifths: 7, 11 and 18 steps)
CLOCKS = {12: Clock(12, 7), 19: Clock(19, 11), 31: Clock(31, 18)}


@dataclass(frozen=True)
class Chord:
    """A chord as a place on the chain of fifths from C (its root), a family and a seventh."""
    place: int
    family: Family
    seventh: Seventh = ""

    @property
    def major_like(self) -> bool:
        return self.family == "maj"

    @property
    def dominant(self) -> bool:
        return self.family == "maj" and self.seventh == "7"

    def places(self) -> list[int]:
        """Its notes as places from C."""
        s = SEVENTH_PLACE[self.seventh]
        return [self.place + p for p in FAMILY_PLACES[self.family]] + ([] if s is None else [self.place + s])


@dataclass(frozen=True)
class Key:
    """A key: its tonic as a place from C, and its mode."""
    tonic: int
    mode: Mode

    def tonic_chord(self) -> Chord:
        return Chord(self.tonic, TONIC_FAMILY[self.mode])


def same_note(a: int, b: int, clock: Clock) -> bool:
    """Two places are the same note on the clock."""
    return clock.note(a) == clock.note(b)


def _mode_notes(key: Key, clock: Clock) -> set[int]:
    low = MODES[key.mode]
    return {clock.note(key.tonic + p) for p in range(low, low + 7)}


def in_mode(c: Chord, key: Key, clock: Clock) -> bool:
    """Every note of the chord's triad is a note of the key's mode."""
    scale = _mode_notes(key, clock)
    return all(clock.note(c.place + p) in scale for p in FAMILY_PLACES[c.family])


def is_tonic(c: Chord, key: Key, clock: Clock) -> bool:
    """The chord's root is the key's tonic."""
    return same_note(c.place, key.tonic, clock)


POP_STEPS = {(-1, 0): "plagal", (-2, 0): "♭VII → I", (-4, -2): "♭VI → ♭VII", (2, -1): "II → IV", (-2, -1): "♭VII → IV"}


def dep(y: Chord, x: Chord, key: Key, clock: Clock, pop: bool = False) -> str | None:
    """The rule by which `y` waits for, and is settled by, the later chord `x`, or None (module docstring)."""
    d = y.place - x.place

    def at(k: int) -> bool:
        return same_note(d, k, clock)
    if at(0) and y.family == x.family:
        return "prolongs"
    if at(PLACES["fifth"]) and y.major_like and y.seventh != "maj7":
        return "V/X"
    if at(PLACES["fifth"]) and in_mode(y, key, clock) and in_mode(x, key, clock):
        return "diatonic fifth"
    if at(PLACES["leading tone"]) and y.family == "dim":
        return "vii°/X"
    if at(PLACES["fifth"]) and y.family == "min":
        return "ii before V"
    if at(PLACES["flat two"]) and y.dominant and x.seventh == "":
        return "tritone sub"
    ry, rx = y.place - key.tonic, x.place - key.tonic
    if same_note(rx, PLACES["fifth"], clock) and x.major_like:
        if same_note(ry, PLACES["fourth"], clock):
            return "IV → V"
        if same_note(ry, PLACES["flat six"], clock):
            return "♭VI → V"
    if pop:
        for (a, b), name in POP_STEPS.items():
            if same_note(ry, a, clock) and same_note(rx, b, clock):
                return name
    if y.seventh == "°7" and at(PLACES["tritone"]) and x.major_like:
        return "passing °7"
    if y.dominant and x.dominant and (at(PLACES["flat two"]) or at(PLACES["chromatic half step"])):
        return "half-step V7"
    if y.seventh == "maj7" and x.seventh == "maj7" and at(PLACES["major third"]):
        return "major-third keys"
    return None


@dataclass(frozen=True)
class Climb:
    """A note climbing a half step to the next chord's root, both as places from C; whether the note is outside the key,
    and whether the root is the tonic."""
    note: int
    root: int
    outside: bool
    home: bool


CLIMBING = ("V/X", "vii°/X")


def climb(y: Chord, x: Chord, key: Key, clock: Clock) -> Climb | None:
    """The leading note of `x` that `y` holds, when `y` is its dominant or its leading-tone chord (the module
    docstring), or None."""
    if dep(y, x, key, clock) not in CLIMBING:
        return None
    note = x.place + PLACES["leading tone"]
    return Climb(note, x.place, clock.note(note) not in _mode_notes(key, clock), is_tonic(x, key, clock))


def pile(chords: list[Chord], key: Key, clock: Clock, pop: bool = False) -> list[list[Chord]]:
    """The pile after each chord, read left to right: each chord takes off the top every chord it settles, then goes
    on top."""
    st: list[Chord] = []
    out = []
    for x in chords:
        while st and dep(st[-1], x, key, clock, pop):
            st.pop()
        st.append(x)
        out.append(list(st))
    return out


def waiting(p: list[Chord], key: Key, clock: Clock) -> int:
    """How many chords of a pile wait: the pile less a tonic chord at its bottom and one on its top."""
    n = len(p)
    if n and is_tonic(p[0], key, clock):
        n -= 1
    if len(p) > 1 and is_tonic(p[-1], key, clock):
        n -= 1
    return n


def ring(loop: list[Chord], key: Key, clock: Clock, pop: bool = False) -> list[str | None]:
    """A loop's steps, each chord to the next and the last back to the first: the rule that settles it ("prolongs":
    it holds), or None (it moves on)."""
    return [dep(c, loop[(i + 1) % len(loop)], key, clock, pop) for i, c in enumerate(loop)]


CADENTIAL = ("V/X", "vii°/X", "tritone sub")


def home_score(loop: list[Chord], key: Key, clock: Clock, pop: bool = False) -> float:
    """How strongly a loop leans towards `key` (module docstring: a heuristic of this program)."""
    s = 0.0
    for i, (c, why) in enumerate(zip(loop, ring(loop, key, clock, pop))):
        nxt = loop[(i + 1) % len(loop)]
        if why:
            s += 3 if why in CADENTIAL and is_tonic(nxt, key, clock) else 1
        s += 0.5 if in_mode(c, key, clock) else -1
        if is_tonic(c, key, clock):
            s += 0.5
    last = loop[-1]
    if not is_tonic(last, key, clock) and dep(last, key.tonic_chord(), key, clock, pop):
        s += 1
    if key.mode not in ("major", "minor"):
        s -= 1.5
    return s


def home(loop: list[Chord], clock: Clock, pop: bool = False, prefer: int | None = None) -> tuple[Key, float]:
    """The key a loop leans towards: the best `home_score` over every tonic on the chain from ♭II to ♯IV of C's
    neighbourhood (-7 to 7 places) and every mode; ties to the tonic `prefer`, then the first found."""
    best: tuple[Key, float] | None = None
    for t in range(-7, 8):
        for m in MODES:
            k = Key(t, m)
            sc = home_score(loop, k, clock, pop)
            if best is None or sc > best[1] + 1e-9 or (abs(sc - best[1]) < 1e-9 and prefer is not None
                                                        and t == prefer and best[0].tonic != prefer):
                best = (k, sc)
    assert best is not None
    return best


def ending(a: Chord, b: Chord, key: Key, clock: Clock) -> str | None:
    """The kind of ending of a phrase whose last two chords are `a` and `b` (Open Music Theory, version 2,
    pp. 386-387, 440-444): authentic, plagal, ♭VII → I, half, Phrygian half, deceptive, or ending on IV or vi."""
    ra, rb = a.place - key.tonic, b.place - key.tonic

    def at(r: int, k: int) -> bool:
        return same_note(r, k, clock)
    if at(rb, 0):
        for k, name in ((1, "authentic"), (5, "authentic (vii°)"), (-1, "plagal"), (-2, "♭VII → I"), (-4, "♭VI → I")):
            if at(ra, k):
                return name
        return None
    if at(rb, 1):
        return "Phrygian half" if at(ra, -4) and a.family == "min" else "half"
    if at(ra, 1) and (at(rb, 3) or at(rb, -4)):
        return "deceptive"
    if at(rb, -1):
        return "ends on IV"
    if at(rb, 3):
        return "ends on vi"
    return None


def name(place: int) -> str:
    """A note's name from its place on the chain of fifths from C: its letter, and a ♯ for each seven places past B
    (a ♭ for each before F). One name per place, so that C♯ (place 7) and D♭ (-5) stay two names."""
    k = place + 1
    sharps = k // 7
    return LETTERS[k % 7] + ("♯" * sharps if sharps > 0 else "♭" * -sharps)


def place_of_name(note: str) -> int:
    """A note's place on the chain of fifths from C, from its name (a letter, then ♯ or ♭ signs): the inverse of
    `name`."""
    return LETTERS.index(note[0]) - 1 + 7 * (note.count("♯") - note.count("♭"))


def degree(above: int) -> str:
    """A note's degree in a major scale's numbers, from its places above the tonic: its letter's number, then as in `name`
    ("7", "♭3", "♯4"), so that it agrees with the note's spelling (C♯ in C is ♯1, D♭ is ♭2)."""
    note = name(above)
    return note[1:] + str("CDEFGAB".index(note[0]) + 1)


# A family and seventh as the chart names their quality (the qualities of hearsight/shapes.py)
QUALITY: dict[tuple[Family, Seventh], str] = {("maj", ""): "", ("maj", "7"): "7", ("maj", "maj7"): "maj7", ("min", ""): "m",
                                               ("min", "m7"): "m7", ("dim", ""): "dim", ("dim", "ø7"): "m7♭5", ("dim", "°7"): "dim7"}
# A triad's notes as half steps above its root, on 12 notes
TWELVE_TRIADS: dict[Family, tuple[int, ...]] = {"maj": (0, 4, 7), "min": (0, 3, 7), "dim": (0, 3, 6)}


def chord_of(root: str, tones: list[int]) -> Chord | None:
    """A chord of 12 notes, from its root's name and its notes as half steps above the root, read on the chain: the
    first family whose triad it holds (major, minor, diminished), and its seventh (10 half steps: 7, m7 or ø7; 11 on a
    major triad: maj7; 9 on a diminished one: °7). None for a chord holding none of the three triads (sus, aug). Depends
    on there being 12 notes."""
    family = next((f for f, ts in TWELVE_TRIADS.items() if all(t in tones for t in ts)), None)
    if family is None:
        return None
    seventh: Seventh = ""
    if family == "maj":
        seventh = "7" if 10 in tones else "maj7" if 11 in tones else ""
    elif family == "min":
        seventh = "m7" if 10 in tones else ""
    else:
        seventh = "ø7" if 10 in tones else "°7" if 9 in tones else ""
    return Chord(place_of_name(root), family, seventh)


def semitones(place: int, clock: Clock) -> float:
    """The note at `place` as half steps of 12 above place 0 (fractional on 19 and 31): its pitch for MIDI numbers, the
    clock's notes spread evenly over the octave."""
    return clock.note(place) * 12 / clock.n


def place_of(semitones_above_c: int) -> int:
    """A note of 12 read as a place on the chain of fifths from C, from ♭II (-5) to ♯IV (6): the spelling a key on C
    gives it. Depends on there being 12 notes."""
    twelve = CLOCKS[12]
    for p in range(-5, 7):
        if twelve.note(p) == twelve.note(0) + semitones_above_c % twelve.n:
            return p
    raise ValueError(semitones_above_c)


def candidates(key: Key, clock: Clock) -> list[Chord]:
    """The chords offered next in a key: the mode's seven triads, by degree from the tonic, then the applied dominant
    seventh of each of them but the diminished one."""
    low = MODES[key.mode]
    window = range(low, low + 7)
    degrees = sorted(window, key=lambda r: r * 4 % 7)   # a fifth is four steps of the scale

    def family(r: int) -> Family:
        if r + 1 not in window:
            return "dim"
        return "maj" if r + 4 in window else "min"

    out = [Chord(key.tonic + r, family(r)) for r in degrees]
    out += [Chord(key.tonic + r + PLACES["fifth"], "maj", "7") for r in degrees if family(r) != "dim"]
    seen: set[tuple[int, str, str]] = set()
    kept = []
    for c in out:
        k = (clock.note(c.place), c.family, c.seventh)
        if k not in seen:
            seen.add(k)
            kept.append(c)
    return kept


def _push(p: list[Chord], x: Chord, key: Key, clock: Clock, pop: bool) -> list[Chord]:
    st = list(p)
    while st and dep(st[-1], x, key, clock, pop):
        st.pop()
    return st + [x]


def _after(p: list[Chord], seq: list[Chord], key: Key, clock: Clock, pop: bool) -> int:
    for x in seq:
        p = _push(p, x, key, clock, pop)
    return waiting(p, key, clock)


def _settles(p: list[Chord], z: Chord, key: Key, clock: Clock, pop: bool) -> int:
    """How many chords from the top of the pile `z` takes off."""
    n = 0
    for y in reversed(p):
        if not dep(y, z, key, clock, pop):
            break
        n += 1
    return n


def at_home(p: list[Chord], key: Key, clock: Clock) -> bool:
    """The pile holds the tonic alone: nothing waits."""
    return len(p) == 1 and is_tonic(p[0], key, clock)


def way_home(p: list[Chord], key: Key, clock: Clock, pop: bool = False, limit: int = 4000) -> list[Chord] | None:
    """The fewest chords of `candidates`, each settled by the next, after which the pile holds the tonic alone: [] when
    it already does, None when none is found within `limit` states."""
    if at_home(p, key, clock):
        return []
    cs, s = candidates(key, clock), list(reversed(p))

    def eat(i: int, y: Chord) -> int:
        while i < len(s) and dep(s[i], y, key, clock, pop):
            i += 1
        return i

    prev: dict[tuple[int, int], tuple[int, int] | None] = {}
    queue: list[tuple[int, int]] = []
    for j, y in enumerate(cs):
        st = (eat(0, y), j)
        if st not in prev:
            prev[st] = None
            queue.append(st)
    while queue:
        i, j = st = queue.pop(0)
        if i == len(s) and is_tonic(cs[j], key, clock):
            path: list[Chord] = []
            at: tuple[int, int] | None = st
            while at is not None:
                path.insert(0, cs[at[1]])
                at = prev[at]
            return path
        for j2, y2 in enumerate(cs):
            if dep(cs[j], y2, key, clock, pop):
                st2 = (eat(i, y2), j2)
                if st2 not in prev:
                    prev[st2] = st
                    queue.append(st2)
        if len(prev) > limit:
            break
    return None


def next_chords(p: list[Chord], key: Key, clock: Clock, pop: bool = False) -> dict[str, list[tuple[list[Chord], str, int]]]:
    """What could come after a pile (bottom first): each group a list of (chords to play, the rule or words, how many
    chords then wait). resolve: up to 5 chords that take the top off, those that take most first; prolong: the top
    chord in its family's other colours; tension: up to 6 chords that will wait, each with the chord that then settles
    it and the top (when nothing waits, the tonic again), those a fifth above the top first; home: `way_home`."""
    top, cs = p[-1], candidates(key, clock)
    home_now = at_home(p, key, clock)

    def same(a: Chord, b: Chord) -> bool:
        return same_note(a.place, b.place, clock) and a.family == b.family
    resolve: list[tuple[list[Chord], str, int]] = []
    if not home_now:
        found = [(z, _settles(p, z, key, clock, pop)) for z in cs]
        found = sorted([(z, n) for z, n in found if n and not same(z, top)], key=lambda zn: -zn[1])[:5]
        resolve = [([z], dep(top, z, key, clock, pop) or "", _after(p, [z], key, clock, pop)) for z, _ in found]
    prolong = [([c], "prolongs", _after(p, [c], key, clock, pop))
               for c in (Chord(top.place, top.family, s) for s in FAMILY_SEVENTHS[top.family]) if c.seventh != top.seventh]
    tension = []
    for z in cs:
        if _settles(p, z, key, clock, pop) or same_note(z.place, top.place, clock):
            continue
        w = next((w for w in cs if dep(z, w, key, clock, pop)
                  and ((is_tonic(w, key, clock) and w.family == top.family) if home_now else dep(top, w, key, clock, pop))), None)
        if w is not None:
            tension.append(([z, w], dep(z, w, key, clock, pop) or "", _after(p, [z, w], key, clock, pop),
                            same_note(w.place, top.place, clock), not same_note(z.place - top.place, PLACES["fifth"], clock)))
    tension.sort(key=lambda t: (t[3], t[4]))
    home_way = way_home(p, key, clock, pop)
    home = [] if not home_way else [(home_way, "way home", _after(p, home_way, key, clock, pop))]
    return {"resolve": resolve, "prolong": prolong, "tension": [(t[0], t[1], t[2]) for t in tension[:6]], "home": home}
