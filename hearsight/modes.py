"""The seven modes of one scale, their chords, and what a loop is to a home chord.

A copy of spec/lean/MusicSpec/Scale.lean, compared with it by scripts/spec_test.py.

**One formula for the seven modes.** Spread 7 notes as evenly as 12 allow: the note k scale steps
above the home note is ⌊(12·k + b) / 7⌋ half steps above it, for b from 0 to 6 (`step`). The seven
values of b give the seven modes, darkest first: Locrian, Phrygian, minor, Dorian, Mixolydian,
major, Lydian (`BRIGHTNESS`). One more for b raises one note of the scale by a half step. The steps
are whole or half, the thirds major or minor, and the fourths 5 half steps but for one of 6: the
tritone, which each mode holds once (`tritone`). The same formula spreads 7 notes over a clock of
another size; on 24 it gives another scale (steps of 3 and 4 quarter tones), not this one.

**Its chords.** A chord on each scale note, from that note, the one two steps up and the one four
steps up (`chords`): three major, three minor and one diminished in every mode, and the diminished
one is the only chord that holds both notes of the tritone. The chords of a key (`key_chords`, what
the key trackers count): a major key's are the major mode's seven; a minor key's, the minor mode's seven
and the two that its raised 7th, the leading tone, makes: the major V and the diminished vii, chords of
harmonic minor (`RAISED_SEVENTH`): nine. These are a copy of spec/lean/MusicSpec/Keys.lean (`keyChords`,
with harmonic minor stated as the minor scale with its seventh raised), compared by scripts/spec_test.py.
The chords listed with a key shown (`key_triads`, the on-screen Exquis' list): the triads of the scale
shown, and those two when its leading tone is shown beside the scale (scales.shown): a minor key's nine.

**On the line of fifths.** Put a fifth apart, a mode's notes are seven in a row (`fifths`), the
tritone is the two ends of the row, and one step brighter moves the row one place up.

**A chain of a generator** (`chain`, `chain_step`). On a clock of any size, a window of `size` notes in a row up the
chain of a generator: one step along drops its first note and brings one new note, the dropped one moved by `size`
generators, so exactly one note changes when no fewer than `size` + 1 generators come back to the same note. With
the fifth on 12 notes the windows of 7 are the modes, and one step brighter raises one note by a half step (7 fifths);
19, 24 and 31 notes make their own seven modes by the same rule. Two modes on one home note differ in as many notes as
they are steps apart in brightness (`changed`), and each mode has a characteristic note, the one it changes from its
neighbour towards the nearer of major and minor (`characteristic`, `characteristic_chords`: our rule for the common
term). The relative modes are one set of notes from each of its notes (`relatives`), the parallel ones the seven on
one home note. Spec: spec/lean/MusicSpec/ModeChain.lean (chain.tsv, modechain.tsv).

**A loop read as one mode or a mixture** (`mixture`): the modes on a home note that hold every chord, else the mode
holding most and each other chord borrowed so many steps darker or brighter (`borrowing_notes`), or from no mode;
for any loop of any chords (ModeChain.lean, mixture.tsv). The guide's page "Keys and modes" (docs/keys.html) shows
both.

**Root moves in scale steps.** Between two notes of a mode, a root move is strong (hearsight/
loop_shape.py) when the notes are 1 or 3 scale steps apart, up or down, unless they are the two
notes of the tritone; it is weak when they are 2 steps apart (a third). So a loop written in scale
steps keeps its shape in every mode, except where a fourth becomes the tritone.

**In the mirror** (`mirror_mode`). A mirror of the clock (pitch.reflect, triads.MIRRORS) sends a mode's notes to the
notes of another mode, on the mirrored home note, and turns the order of brightness round: Lydian and Locrian swap,
major and Phrygian, Mixolydian and minor, and Dorian stays Dorian, whatever the mirror. So with the mirror that swaps
the home chord's root and fifth (C and G for C major, "negative harmony", the name and axis as in P. Wilkinson's
introduction to E. Levy, A Theory of Harmony, 2023, pp. viii, x-xi), C major becomes G Phrygian, the notes of C
minor: on the same home note major and minor swap, Lydian and Phrygian, Mixolydian and Dorian (Locrian has no
perfect fifth; with the fifth of its own chord, B and F, it keeps its notes). Proved in
spec/lean/MusicSpec/Mirror.lean (`mirror_mode`, `home_mirror_mode`), compared by scripts/spec_test.py
(mirrormodes.tsv).

**A loop read from a home chord** (`reading`). The loop model's roles ignore the key. Once a home
note and a mode are chosen, the same roles say more: which chords the loop rests on, as numerals;
whether those are chords of the mode (a loop may use chords from outside and still rest inside);
what the home chord does in the loop; by which root move the loop comes home; and which modes on
that home note hold all the loop's notes (`fits`). A set of notes of a mode that holds the home
note fits no other mode exactly when it holds both notes of the tritone and a note besides them
(a chord always brings one): that is what pins the mode.

Limits: loops of four chords, one per slot; major, minor and diminished triads. What depends on the
12 notes: the chord kinds' thirds and fifths (`TRIADS`, read from hearsight/pitch.py CHORDS), the
names of the root moves (loop_shape.MOVES, which also says which are strong), the tritone as 6 half
steps and the fifth as 7 (pitch.FLAT_FIFTH, pitch.FIFTH), the default clock of `step`
(hearsight/scales.py, with the scales it makes) and harmonic minor (scales.SCALES), read by RAISED_SEVENTH.
"""

from collections.abc import Collection, Sequence
from fractions import Fraction
from functools import cache
from typing import Literal, TypedDict, get_args

from hearsight import loop_shape, theory
from hearsight.loop_shape import MOVES, Move
from hearsight.pitch import (CHORDS, FIFTH, FLAT_FIFTH, SHARP_NAMES, TRIAD_QUALITY, Interval, Kind, PitchClass, ScaleName, between,
                            chord_notes, reflect, up)
# The formula of the modes lives with the scales, whose diatonic rows it makes; read here as
# modes.step and modes.steps too, the names of the spec
from hearsight.scales import BRIGHTNESS, MAJOR, MINOR, SCALES, SIZE, major_on, step, steps  # noqa: F401

# The kinds of a mode's chords: a pitch.Kind but the augmented triad, which no mode holds
TriadKind = Literal["maj", "min", "dim"]
Chord = tuple[PitchClass, TriadKind]  # a root and its kind

# A triad's third and fifth above its root, by kind (hearsight/pitch.py CHORDS, on 12 notes)
TRIADS: dict[TriadKind, tuple[Interval, Interval]] = {
    kind: (CHORDS[TRIAD_QUALITY[kind]][1], CHORDS[TRIAD_QUALITY[kind]][2]) for kind in get_args(TriadKind)}


class Reading(TypedDict):
    rests: list[Interval]            # the chords the loop rests on, as distances above the home note, in slot order
    rests_in_mode: bool | None       # whether each of them is a chord of the mode; None when the loop rests nowhere
    home: loop_shape.Role | None     # the home chord's role in the loop; None when the loop does not hold it
    way_home: Move | None            # the root move into the home chord; None when the loop does not hold it
    outside: int                     # how many of the loop's chords are not chords of the mode
    fits: list[ScaleName]            # the modes on the home note that hold every note of the loop, darkest first
    pinned: bool                     # the mode is the only one that does


def _triad(at: Sequence[PitchClass], k: int) -> tuple[Interval, TriadKind]:
    """The chord on note k of a seven-note scale on C (`at`): its root's distance above C and its kind,
    from that note, the note two scale steps up and the note four steps up."""
    kinds = {thirds: kind for kind, thirds in TRIADS.items()}
    return Interval(at[k]), kinds[(between(at[k], at[(k + 2) % SIZE]), between(at[k], at[(k + 4) % SIZE]))]


@cache
def chords(mode: ScaleName) -> tuple[tuple[Interval, TriadKind], ...]:
    """The mode's seven chords, one on each of its notes: the root's distance above the home note and the
    kind, from that note, the note two scale steps up and the note four steps up."""
    at = [up(PitchClass(0), d) for d in steps(mode)]  # the mode on C
    return tuple(_triad(at, k) for k in range(SIZE))


# The two chords a minor key takes from harmonic minor, the minor scale with its 7th raised to the leading
# tone (G♯ in A minor): the chords on its 5th and 7th notes, the major V and the diminished vii (E and G♯
# diminished in A minor). Of harmonic minor's chords, these and the augmented one on its 3rd note hold the
# raised 7th (spec/lean/MusicSpec/Keys.lean, `raisedSeventh`)
_HARMONIC_ON_C = [up(PitchClass(0), d) for d in SCALES["harmonic minor"][0]]
RAISED_SEVENTH: tuple[tuple[Interval, TriadKind], ...] = (_triad(_HARMONIC_ON_C, 4), _triad(_HARMONIC_ON_C, 6))


@cache
def key_chords(minor: bool) -> frozenset[tuple[Interval, TriadKind]]:
    """The chords of a major or a minor key, as (the root's distance above the tonic, kind): the seven of
    its mode, and for a minor key the two its raised 7th brings (RAISED_SEVENTH): nine. What the key
    trackers count as chords of the key (harmony.KeyTracker, reference.key_from_chords)."""
    own = frozenset(chords(MINOR if minor else MAJOR))
    return own | frozenset(RAISED_SEVENTH) if minor else own


# The raised 7th itself, the leading tone: harmonic minor's seventh note, the root of RAISED_SEVENTH's vii°
LEADING_TONE = SCALES["harmonic minor"][0][SIZE - 1]


def key_triads(tonic: PitchClass, scale: Collection[PitchClass], added: Collection[PitchClass]) -> list[tuple[PitchClass, Kind]]:
    """The chords listed with a key shown (the on-screen Exquis' list, theory.js keyChords): the triads its scale
    lists (theory.scale_triads), then, when its leading tone is among the notes added beside the scale
    (scales.shown), the two of RAISED_SEVENTH. A minor key with its leading tone so lists key_chords(True)'s
    nine (Am B° C Dm Em F G, then E and G♯°), not the augmented chord (C E G♯) that the eight notes taken as
    one scale would list."""
    listed: list[tuple[PitchClass, Kind]] = list(theory.scale_triads(tonic, scale))
    if up(tonic, LEADING_TONE) in added:
        listed += [(up(tonic, root), kind) for root, kind in RAISED_SEVENTH if (up(tonic, root), kind) not in listed]
    return listed


@cache
def chords_on(home: PitchClass, mode: ScaleName) -> tuple[Chord, ...]:
    """The mode's seven chords on a home note: Dm, Em, F, G, Am, B diminished, C for D Dorian."""
    return tuple((up(home, root), kind) for root, kind in chords(mode))


def parent(home: PitchClass, mode: ScaleName) -> PitchClass:
    """The home note of the major scale with the mode's notes: C for D Dorian."""
    own = [up(home, d) for d in steps(mode)]
    return next(n for n in own if major_on(n) == set(own))


def tritone(mode: ScaleName) -> list[Interval]:
    """The two notes of the mode half an octave apart, as distances above the home note: [3, 9] for Dorian."""
    at = [up(PitchClass(0), d) for d in steps(mode)]  # the mode on C
    return [Interval(n) for n in at if up(n, FLAT_FIFTH) in at]


def fifths(mode: ScaleName) -> tuple[Interval, ...]:
    """The mode's notes a fifth apart, from its flat end up to its sharp end, as distances above the
    home note: (3, 10, 5, 0, 7, 2, 9) for Dorian, which is F C G D A E B on D. The two ends are the
    tritone, and the modes on one home note are the seven such rows that hold it."""
    at = [up(PitchClass(0), d) for d in steps(mode)]  # the mode on C
    note = next(n for n in at if all(up(x, FIFTH) != n for x in at))  # the flat end: no note of the mode a fifth below
    row = []
    for _ in at:
        row.append(Interval(note))
        note = up(note, FIFTH)
    return tuple(row)


def mirror_mode(a: PitchClass, b: PitchClass, home: PitchClass, mode: ScaleName) -> tuple[PitchClass, ScaleName]:
    """Where the mirror swapping `a` and `b` sends a mode on `home`: the mirrored home note and the mode its mirrored
    notes make from there, found by `fits`. With C and G, C major goes to G Phrygian (the notes of C minor), D Dorian
    to F Dorian. The mode is always BRIGHTNESS read backwards (Lean: `Mirror.mirror_mode`). With `a` = `b` = `home`, E.
    Levy's mirror about the tonic (his polarity, A Theory of Harmony, new ed. 2023, pp. 16-17), major goes to Phrygian
    on the same home note, as he prints it; the popular "negative harmony" axis between root and fifth is
    P. Wilkinson's (that edition's introduction, pp. x-xi), and is Levy's followed by a fifth up (our computation)."""
    image = reflect(a, b, home)
    heard = [reflect(a, b, up(home, d)) for d in steps(mode)]
    return image, fits(heard, image)[0]


def mode_from(home: PitchClass, mode: ScaleName, root: PitchClass) -> ScaleName | None:
    """The mode the notes of `mode` on `home` make when read from `root`, one of those notes: Dorian for C major from
    D, Aeolian from A; None when `root` is not one of them. Lean: `MirrorModes.modeFrom`."""
    own = [up(home, d) for d in steps(mode)]
    return fits(own, root)[0] if root in own else None


def same_home_mode(a: PitchClass, b: PitchClass, home: PitchClass, mode: ScaleName) -> ScaleName | None:
    """The mode the mirrored notes of `mode` on `home` make on the same home note (`mode_from`), or None when the home
    note is not among them. For C major: with C and G (negative harmony) C minor, with C and E C major, with C and B C
    Lydian, with C and A Mixolydian, with C and D Dorian, with C and C Phrygian, with C and F Locrian; with C and C♯,
    E♭, F♯, A♭ or B♭, no C mode. A mirror sends a scale to a transposition of it (the scale is symmetric about one of
    its notes, D for C major, and a mirror after a mirror is a transposition), so the mirrors that keep the home note
    in the scale are the 7 that swap it with a note of the scale, x, and the mode on the home note is then the mode on
    x read backwards in brightness: each of the 7 modes once (Lean: `MirrorModes.same_home_modes`). The mode pairing is
    our own computation, not taken from a book."""
    image = reflect(a, b, home)
    return mode_from(image, mirror_mode(a, b, home, mode)[1], home)


def home_chord_mirror(a: PitchClass, b: PitchClass, home: PitchClass, mode: ScaleName) -> tuple[PitchClass, ScaleName]:
    """The mirrored notes of `mode` on `home` read from the twin of the home chord (the image of its fifth is the new
    root, as triads.mirror; a diminished chord's image is diminished): that root and its mode. Whatever the mirror,
    major and minor swap, Mixolydian and Dorian, Lydian and Phrygian, and Locrian stays Locrian (Lean:
    `MirrorModes.home_chord_twin`): so the twin of a loop in C major is a loop in a minor key, on the twin's home
    chord. With the home chord's root and fifth it is `mirror_mode` on the same home note. Our own computation."""
    fifth = notes(chords_on(home, mode)[0])[2]
    root = reflect(a, b, fifth)
    image, to = mirror_mode(a, b, home, mode)
    found = mode_from(image, to, root)
    assert found is not None  # the image of a note of the scale is a note of the mirrored scale
    return root, found


def borrowing(chord: Chord, home: PitchClass, mode: ScaleName) -> int | None:
    """How far outside `mode` on `home` the chord is borrowed from, along the order of brightness on that home note
    (BRIGHTNESS, Locrian to Lydian): 0 for a chord whose notes are all the mode's; else the signed number of steps to
    the nearest mode on `home` holding all its notes, darker negative, brighter positive; None when no mode on `home`
    holds them (B major in C). In C major: Gm (B♭) -1, from C Mixolydian; Fm (A♭) -3, from C minor; D major (F♯) +1,
    from C Lydian. The modes on one home note that hold a set of notes are always a run of the order (a note's flat
    form in the darker ones, its natural form in the brighter ones), so the nearest one is on one side only. A fact of
    the 12-note clock's seven diatonic modes (steps). Lean: `MirrorModes.borrowing`; the mirror negates it on the
    mirrored home note (`mirror_borrowing`). Our own definition, from the modal mixture reading of a loop."""
    return borrowing_notes(notes(chord), home, mode)


def borrowing_notes(heard: Collection[PitchClass], home: PitchClass, mode: ScaleName) -> int | None:
    """`borrowing` for any chord, by its notes (a seventh chord's four: Fm7 in C major -3, Bø7 0, B♭7 -1)."""
    held = fits(heard, home)
    if not held:
        return None
    at, run = BRIGHTNESS.index(mode), [BRIGHTNESS.index(m) for m in held]
    if at in run:
        return 0
    return min(run) - at if min(run) > at else max(run) - at


def slide(loop: Sequence[Chord], home: PitchClass, mode: ScaleName, by: int) -> list[Chord] | None:
    """The loop moved `by` scale steps along the notes of `mode` on `home` (diatonic transposition): each chord, one of
    the mode's (`chords_on`), becomes the mode's chord that many notes up (down when `by` is negative), keeping the
    notes of the scale; I V ii IV slides to ii vi iii V in major. None when a chord is not one of the mode's (a
    borrowed chord has no place on the scale's steps). Read from its first chord (`mode_from`), a loop of the major
    scale's chords slid k steps reads in the mode on its k-th note: every mode of the scale is one slide away (Lean:
    `MirrorModes.slides_reach_every_mode`), and the mirror turns a slide up into a slide down (`mirror_slide`)."""
    own = chords_on(home, mode)
    if any(c not in own for c in loop):
        return None
    return [own[(own.index(c) + by) % SIZE] for c in loop]


# ---------- the chain of a generator, and the modes one note apart (spec/lean/MusicSpec/ModeChain.lean) ----------

def chain(generator: int, size: int, start: int, clock: int = 12) -> list[int]:
    """The window of `size` notes `start`, `start` + 1, ... generators up the chain on a clock of `clock` notes, each a
    number of steps above the chain's first note (0): with the fifth (7) on 12 notes, size 7, start 6 + b, the notes of
    the mode of brightness b as distances above its home note, in fifths from the flat end (`fifths`): start 11, the
    major scale F C G D A E B on C. What holds on every clock (Lean: `ModeChain.window_succ`, `window_shift`,
    `one_note_changes`): one step along the chain drops the first note and brings one new note at the other end, the
    dropped note moved up by `size` generators; so, when no fewer than `size` + 1 generators come back to the same note,
    exactly one note changes. With the fifth: 7 fifths are a half step (49 = 4 octaves + 1), so the step raises one note
    by a half step, and 7 steps move every note up a half step. On 19 notes (fifth 11), 31 (fifth 18) the same rule
    makes their own seven modes, one note raised by 77 mod 19 = 1 or 126 mod 31 = 2 steps."""
    return [generator * (start + j) % clock for j in range(size)]


def chain_step(generator: int, size: int, start: int, clock: int = 12) -> tuple[int, int]:
    """One step along the chain from the window at `start` (`chain`): the note that leaves (its first) and the note that
    comes (the one `size` generators above it). Fifths, size 7, from C major (start 11): F leaves, F♯ comes; C Lydian."""
    return chain(generator, 1, start, clock)[0], chain(generator, 1, start + size, clock)[0]


def brighter(mode: ScaleName, by: int = 1) -> ScaleName | None:
    """The mode `by` steps brighter on the same home note (darker for `by` negative), along BRIGHTNESS; None past
    Lydian or Locrian. Mixolydian for major by -1."""
    at = BRIGHTNESS.index(mode) + by
    return BRIGHTNESS[at] if 0 <= at < SIZE else None


def changed(mode: ScaleName, other: ScaleName) -> list[tuple[Interval, Interval]]:
    """The notes that differ between two modes on one home note, scale step by scale step, as (the distance above the
    home note in `mode`, in `other`): major to Mixolydian [(11, 10)], the 7th lowered to ♭7; Dorian to major
    [(3, 4), (10, 11)]. Two modes differ in as many notes as they are steps apart in brightness, each by a half step
    (Lean: `ModeChain.changed_count`): a chord borrowed n steps darker brings up to n lowered notes. As sets of notes
    too, but for Locrian and Lydian, six steps apart and five notes: both hold the tritone above the home note, as ♭5
    and as ♯4 (`changed_as_sets`)."""
    return [(a, b) for a, b in zip(steps(mode), steps(other), strict=True) if a != b]


# The two modes the others are heard against: a mode's characteristic note is the one it does not share with the
# nearer of them along BRIGHTNESS
REFERENCES: tuple[ScaleName, ...] = (MINOR, MAJOR)


def characteristic(mode: ScaleName) -> Interval | None:
    """The mode's characteristic note, as a distance above the home note: the one note it changes from its neighbour
    towards the nearer of major and minor in brightness (REFERENCES). Lydian ♯4 (6) against major, Mixolydian ♭7 (10)
    against major, Dorian 6 (9) against minor, Phrygian ♭2 (1) against minor, Locrian ♭5 (6) against Phrygian; None
    for major and minor themselves. The term is the common teaching one; this rule for it is ours (Lean:
    `ModeChain.characteristic`), and the nearer reference lacks the note it picks (`characteristic_not_in_reference`)."""
    at = BRIGHTNESS.index(mode)
    if mode in REFERENCES:
        return None
    toward = min((BRIGHTNESS.index(r) for r in REFERENCES), key=lambda r: abs(r - at))
    other = BRIGHTNESS[at + (1 if toward > at else -1)]
    ((own, _),) = changed(mode, other)
    return own


def characteristic_chords(home: PitchClass, mode: ScaleName) -> list[Chord]:
    """The mode's major and minor chords that hold its characteristic note, in the order of its notes: D and Bm for C
    Lydian (II, vii), Gm and B♭ for C Mixolydian (v, ♭VII), Dm and F for C Dorian, D♭ and B♭m for C Phrygian, E♭m and
    G♭ for C Locrian; none for major and minor. Always one major and one minor chord (Lean:
    `ModeChain.characteristic_chords_two`): the diminished chord, the other one holding it, is left out. Ours."""
    note = characteristic(mode)
    if note is None:
        return []
    return [c for c in chords_on(home, mode) if c[1] != "dim" and up(home, note) in notes(c)]


def relatives(home: PitchClass, mode: ScaleName) -> list[tuple[PitchClass, ScaleName]]:
    """The mode's notes read from each of them in turn (`mode_from`), in the order of its scale: the same seven notes,
    seven home notes, seven modes once each (the relative modes; Lean: `ModeChain.relatives_once`). C major: C major,
    D Dorian, E Phrygian, F Lydian, G Mixolydian, A minor, B Locrian. The parallel modes are the other way round: the
    seven modes on one home note, seven sets of notes."""
    out = []
    for d in steps(mode):
        root = up(home, d)
        found = mode_from(home, mode, root)
        assert found is not None  # a note of the mode
        out.append((root, found))
    return out


# ---------- a loop read as one mode or a mixture ----------

class Mixture(TypedDict):
    held: list[list[ScaleName]]   # for each chord, the modes on the home note that hold its notes, darkest first
    counts: list[int]             # for each mode of BRIGHTNESS, how many of the loop's chords it holds
    pure: list[ScaleName]         # the modes that hold every chord (every note of the loop), darkest first
    mode: ScaleName               # the mode the loop is read in (`mixture`)
    borrowed: list[int | None]    # for each chord, borrowing_notes in that mode: 0 its own, steps darker (< 0) or
                                  # brighter, None when no mode on the home note holds it
    source: list[ScaleName | None]  # for each chord, the nearest mode that holds it (the mode itself for its own)


def mixture(loop: Sequence[Sequence[PitchClass]], home: PitchClass, prefer: ScaleName) -> Mixture:
    """A loop read as one mode on `home` or as a mixture of modes. Each chord is given by its notes, its root first
    (shapes.notes, `notes`): triads, sevenths, any shape. The modes that hold every chord are the loop's own (`pure`;
    a mode holds the loop exactly when it holds each chord, Lean: `ModeChain.pure_iff_each`); the loop is read in the
    mode that holds the most of its chords, then the most of those rooted on the home note (the home chord says major
    or minor), then the nearest `prefer` in brightness (the key chosen), then the darker: a pure loop so in one of its
    own modes. Each other chord is borrowed (`borrowing_notes`) from the nearest mode on the home note that holds it,
    darker or brighter by as many steps as notes it changes (`changed`), or from none. In C: I v ii iv (C Gm Dm Fm) in
    Mixolydian, three chords its own, Fm 2 darker (C minor); I iv in major with iv 3 darker; I ♭VII IV pure Mixolydian.
    The same on every home note, the notes moved with it (Lean: `ModeChain.mixture_shift`). Our own reading: the
    ranking is a rule of this program, not a fact of the music, and a loop can be heard in another of the modes
    tied before the last rule."""
    held = [fits(chord, home) for chord in loop]
    counts = [sum(m in h for h in held) for m in BRIGHTNESS]
    on_home = [sum(m in h for h, chord in zip(held, loop, strict=True) if chord and chord[0] == home) for m in BRIGHTNESS]
    near = BRIGHTNESS.index(prefer)
    at = min(range(SIZE), key=lambda m: (-counts[m], -on_home[m], abs(m - near), m))
    mode = BRIGHTNESS[at]
    borrowed = [borrowing_notes(chord, home, mode) for chord in loop]
    source = [None if b is None else BRIGHTNESS[at + b] for b in borrowed]
    return {"held": held, "counts": counts, "pure": fits({n for chord in loop for n in chord}, home), "mode": mode,
            "borrowed": borrowed, "source": source}


# The loops of the guide's page "Keys and modes" (docs/keys.html, figure 2, a loop on the line of fifths), generic
# progressions written as numerals above the home note: (numerals, chords as (distance above the home note, shape of
# shapes.SHAPES)), on 12 notes. Not songs: patterns named in the sources. I V IV ♭VII with the ♭VII of a chorus' end (D.
# Temperley, "Scalar Shift in Popular Music", MTO 17(4) 2011, [4.3]; The Musical Language of Rock, OUP 2018,
# pp. 53-54); I ♭VII IV the open double-plagal progression and I ♭VI ♭VII the Aeolian progression on a major tonic,
# "modally mixed" (N. Biamonte, "Triadic Modal and Pentatonic Patterns in Rock Music", Music Theory Spectrum 32(2)
# 2010, pp. 98, 101); i IV the Dorian tonic and IV (p. 97); I II IV the Lydian-inflected and I ♭III IV the reversed
# axe-fall (p. 106); i ♭II the Phrygian ♭II of heavy metal (pp. 98, 108); flat-side triads with I and IV common, i
# with sharp-side ones rare (Temperley 2018, pp. 50-51); the five pentatonic-triad structures (Biamonte 2010, Example 20
# p. 105, below: PENTATONIC_TRIADS). I iv and I v ii iv are ours (a borrowed iv, a mixture)
MIXTURE_LOOPS: tuple[tuple[str, tuple[tuple[int, str], ...]], ...] = (
    ("I IV V", ((0, ""), (5, ""), (7, ""))),
    ("I V vi IV", ((0, ""), (7, ""), (9, "m"), (5, ""))),
    ("I ♭VII IV", ((0, ""), (10, ""), (5, ""))),
    ("I V IV ♭VII", ((0, ""), (7, ""), (5, ""), (10, ""))),
    ("I iv", ((0, ""), (5, "m"))),
    ("I ♭VI ♭VII", ((0, ""), (8, ""), (10, ""))),
    ("I v ii iv", ((0, ""), (7, "m"), (2, "m"), (5, "m"))),
    ("I II IV", ((0, ""), (2, ""), (5, ""))),
    ("i ♭VI ♭III ♭VII", ((0, "m"), (8, ""), (3, ""), (10, ""))),
    ("i IV", ((0, "m"), (5, ""))),
    ("i ♭II", ((0, "m"), (1, ""))),
    ("I ♭III IV", ((0, ""), (3, ""), (5, ""))),
    ("I ♭III IV V ♭VII", ((0, ""), (3, ""), (5, ""), (7, ""), (10, ""))),
    ("I II III V VI", ((0, ""), (2, ""), (4, ""), (7, ""), (9, ""))),
    ("I II IV V ♭VII", ((0, ""), (2, ""), (5, ""), (7, ""), (10, ""))),
    ("I ♭III IV ♭VI ♭VII", ((0, ""), (3, ""), (5, ""), (8, ""), (10, ""))),
    ("I II IV V VI", ((0, ""), (2, ""), (5, ""), (7, ""), (9, ""))))

# The five pentatonic-triad structures, a major triad on each note of a pentatonic scale, the home note on each of
# its five notes, in N. Biamonte's order (her Pentatonic 1, the minor pentatonic, to 5), with their numerals in
# MIXTURE_LOOPS, in scale order as her Example 20 lists them ("Triadic Modal and Pentatonic Patterns in Rock
# Music", Music Theory Spectrum 32(2) 2010, p. 105; read). Generic patterns, not songs: the roots and their qualities
PENTATONIC_TRIADS: tuple[tuple[str, str], ...] = (
    ("Pentatonic 1 (minor)", "I ♭III IV V ♭VII"),
    ("Pentatonic 2 (major)", "I II III V VI"),
    ("Pentatonic 3", "I II IV V ♭VII"),
    ("Pentatonic 4", "I ♭III IV ♭VI ♭VII"),
    ("Pentatonic 5", "I II IV V VI"))

# The pairs of the page's "compare with": a name, then the numerals of two of MIXTURE_LOOPS, a verse and a chorus, so a
# shift of a whole section (Temperley 2011, [3.1], [3.5]) shows as the centre of gravity moving. Generic, not songs.
# A flat-side verse and a major chorus on the same home note is the usual way, the chorus the sharper (Temperley 2018,
# p. 207); the second pair is the other way round, rarer
SECTION_PAIRS: tuple[tuple[str, str, str], ...] = (
    ("Mixolydian verse, major chorus", "I ♭VII IV", "I IV V"),
    ("rarer: major verse, flat-side chorus", "I IV V", "I ♭VI ♭VII"),
    ("minor verse, major chorus", "i ♭VI ♭III ♭VII", "I V vi IV"))


# ---------- the line of fifths (spec/lean/MusicSpec/LineOfFifths.lean) ----------
#
# After D. Temperley, "Scalar Shift in Popular Music", Music Theory Online 17(4) (2011): a section's notes laid on the
# line of fifths measured from the home note ([3.2]-[3.3]), its span and its mean position, the "center of gravity"
# ([3.5]); further sharp with the home note fixed is heard as happier ([3.4], one study, Ionian to Aeolian; Lydian not
# explained there); major and minor together, the "supermode", are ten adjacent positions, ♭6 to 7 ([2.2]). His line
# keeps spellings apart; ours holds pitch classes, so on a clock it wraps and each note's place is our rule (`line_low`).

# The windows of positions a note may be placed in, home note at 0, on 12 notes with the fifth: the three that hold the
# ten positions of major and minor, ♭VI (-4) to VII (+5), so that ♭II (-5, or ♯I at +7) and ♯IV (+6, or ♭V at -6)
# move; and one more, -3 to +8, where ♭VI is read as ♯V (+8), taken only when it is strictly narrower than the three
# (it is last on every tie): the G♯ of III (E major on C) with B or C♯ and nothing flatter than ♭III, as in the
# pentatonic-triad structure I II III V VI, whose two forms of 1 and 5 (C, C♯; G, G♯) N. Biamonte lists ("Triadic
# Modal and Pentatonic Patterns in Rock Music", Music Theory Spectrum 32(2) 2010, Example 20 p. 105). Our rule. The
# strip's own window is ♭II to ♯IV
LINE_LOWS: tuple[int, ...] = (-6, -5, -4, -3)
LINE_LOW = -5
# The clock of the line by default: the 12 notes that pitch.py names
CLOCK = len(SHARP_NAMES)


def line_position(d: int, low: int, generator: int = FIFTH, clock: int = CLOCK) -> int | None:
    """The position on the line of `generator` of the note `d` steps above the home note, in the window of `clock`
    positions from `low`: the first k there with k generators up (down for k negative) landing on it (`chain`). E on
    C at +4, B♭ at -2, F♯ at +6 from -5 and at -6 from -6. None when the generator does not reach the note (the fifth
    of 24 notes, 14, reaches only the 12 even ones). For every clock (Lean: `LineOfFifths.linePos`, `linePos_spec`)."""
    return next((k for k in range(low, low + clock) if chain(generator, 1, k, clock)[0] == d % clock), None)


def line_low(ds: Collection[int], lows: Sequence[int] = LINE_LOWS, prefer: int = LINE_LOW, generator: int = FIFTH,
             clock: int = CLOCK, inside: tuple[int, int] | None = None) -> int:
    """The window the notes `ds` (steps above the home note) are placed in, among `lows`: the one leaving the fewest
    of their positions outside the positions `inside` (a mode's window, when one is given), then giving the narrowest
    span with the home note, then the nearest `prefer`, then the lower. C Locrian's G♭ goes to -6, C Lydian's F♯ to
    +6; a lone tritone, a tie, to the strip's +6, and to -6 when read in Locrian. Our rule (Lean:
    `LineOfFifths.lineLow`, `readingLow`)."""
    def key(low: int) -> tuple[int, int, int, int]:
        ks = {0} | {k for d in ds if d % clock != 0 and (k := line_position(d, low, generator, clock)) is not None}
        out = 0 if inside is None else sum(not inside[0] <= k <= inside[1] for k in ks)
        return out, max(ks) - min(ks), abs(low - prefer), low
    return min(lows, key=key)


# A fifth is four steps of a seven-note scale (C D E F G): the scale degree of a position on the line
FIFTH_STEPS = 4


def line_degree(k: int) -> str:
    """The scale degree at position k of the line from the home note, as a numeral spelled along the line: from -1 to
    +5 the plain degrees IV I V II VI III VII, then a sharp more every seven positions up (♯IV at +6, ♯I at +7) and
    a flat more every seven down (♭VII at -2, ♭V at -6). A fact of seven-note scales, not of the clock (Lean:
    `lineDegree`)."""
    sharps = (k + 1) // SIZE
    return ("♯" * sharps if sharps > 0 else "♭" * -sharps) + theory.ROMAN[FIFTH_STEPS * k % SIZE]


def line_place(ds: Collection[int], lows: Sequence[int] = LINE_LOWS, prefer: int = LINE_LOW, generator: int = FIFTH,
               clock: int = CLOCK, inside: tuple[int, int] | None = None) -> list[int]:
    """The distinct positions of the home note (0) and the notes `ds` in the window `line_low` picks, low to high:
    C major [-1, 0, 1, 2, 3, 4, 5], F C G D A E B."""
    low = line_low(ds, lows, prefer, generator, clock, inside)
    return sorted({0} | {k for d in ds if d % clock != 0 and (k := line_position(d, low, generator, clock)) is not None})


def line_centre(positions: Collection[int]) -> Fraction:
    """The centre of gravity of positions: their mean (Temperley 2011, [3.5]: the mean position). For the seven modes
    on one home note -3 (Locrian) to +3 (Lydian), one apart (Lean: `mode_centres`); on any clock a window one step
    sharper has a centre one higher (`windowSum_succ`)."""
    return Fraction(sum(positions), len(positions))


def mode_window(mode: ScaleName) -> tuple[int, int]:
    """The mode's seven notes on the line, from the home note: (lowest, highest), Locrian (-6, 0) to Lydian (0, 6),
    major (-1, 5). A fact of the 12 notes and the fifth (Lean: `mode_positions`, ModeChain's `mode_is_window`)."""
    at = BRIGHTNESS.index(mode)
    return at - (SIZE - 1), at


# Major and minor together on the line, the "supermode" (Temperley 2011, [2.2]): ♭VI to VII, (-4, 5), ten positions
# (Lean: `supermode_ten`)
SUPERMODE: tuple[int, int] = (mode_window(MINOR)[0], mode_window(MAJOR)[1])


def line_windows(lo: int, hi: int) -> list[ScaleName]:
    """The modes whose window holds the positions `lo` to `hi`, darkest first: (-1, 4) major and Mixolydian... A set
    with the home note fits a mode exactly when its span is 7 positions or fewer, and then in these (Lean:
    `fits_iff_span`, `fits_windows`: but a lone tritone, which Locrian and Lydian both hold)."""
    return [m for m in BRIGHTNESS if mode_window(m)[0] <= lo and hi <= mode_window(m)[1]]


def line_outside(positions: Collection[int], mode: ScaleName) -> list[tuple[int, int]]:
    """The positions outside the mode's window, low to high, each with how far past its end, negative past the flat
    end: C I iv in major [(-4, -3)], A♭ three past F."""
    lo, hi = mode_window(mode)
    return [(k, k - lo if k < lo else k - hi) for k in sorted(positions) if k < lo or k > hi]


# A run of roots: at least this many chords' roots, every place between the lowest and the highest one a root (our
# threshold: two roots side by side are any fifth)
ROOT_RUN = 3


def root_run(chords: Sequence[Sequence[int | None]]) -> tuple[int, int] | None:
    """The places of the chords' roots (each chord's first position) when they fill a stretch of the line with no gap,
    at least ROOT_RUN of them: (lowest, highest). The five pentatonic-triad structures are five roots in a row on the
    circle of fifths, holding I (N. Biamonte 2010, Example 21 p. 105): on C, I ♭III IV V ♭VII is (-3, 1), ♭III to V.
    None otherwise: I ♭VI ♭VII is -4, -2, 0, a gap at -3 (Lean: `rootRun`)."""
    roots = {c[0] for c in chords if c and c[0] is not None}
    if len(roots) < ROOT_RUN:
        return None
    lo, hi = min(roots), max(roots)
    return (lo, hi) if len(roots) == hi - lo + 1 else None


def two_forms(positions: Collection[int]) -> list[tuple[int, int]]:
    """The pairs of positions SIZE apart among `positions`, low to high: one degree in two forms, the upper a half step
    higher on 12 notes (E♭ at -3 and E at +4 on C, both a III: `line_degree`). In a pentatonic-triad structure these
    are Biamonte's cross-relations (Example 20, p. 105): ♭3/3 and ♭7/7 for I ♭III IV V ♭VII; Temperley's "mixed"
    collection holds two forms of one degree ("Scalar Shift", [5.1]). Seven places apart is the same degree on every
    clock, the seven degrees of a seven-note scale (Lean: `twoForms`, `twoForms_degree`)."""
    ks = set(positions)
    return [(k, k + SIZE) for k in sorted(ks) if k + SIZE in ks]


class LineReading(TypedDict):
    low: int                       # the window used (`line_low`)
    chords: list[list[int | None]]  # each chord's notes as positions, in the chord's order
    span: tuple[int, int]          # the lowest and highest position, with the home note's 0
    centre: Fraction               # the centre of gravity of the distinct positions
    fits: list[ScaleName]          # the modes whose window holds the span, darkest first
    mode: ScaleName                # the mode the loop is read in (`mixture`)
    outside: list[tuple[int, int]]  # the positions outside its window, with how far past its end
    supermode: bool                # the span lies in major and minor together
    roots: tuple[int, int] | None  # the roots' places when they are a run of the line (`root_run`)
    forms: list[tuple[int, int]]   # the degrees in two forms, SIZE places apart (`two_forms`)


def line_reading(loop: Sequence[Sequence[PitchClass]], home: PitchClass, prefer: ScaleName) -> LineReading:
    """A loop on the line of fifths: each chord's notes as positions from the home note, placed to agree with the mode
    `mixture` reads it in (`line_low` with its window), the span and centre of gravity of all its notes with the home
    note, the modes it fits, that mode and the notes outside its window, whether it stays in major and minor together,
    its roots when they are a run of the line (`root_run`) and the degrees it holds in two forms (`two_forms`).
    On C: I ♭VI ♭VII spans -4 to +4, read in Mixolydian with A♭ two and E♭ one past its flat end, inside major and
    minor. The same on every home note (Lean:
    `lineReading_shift`). On 12 notes (the modes)."""
    ds = [int(between(home, x)) for chord in loop for x in chord]
    mode = mixture(loop, home, prefer)["mode"]
    low = line_low(ds, inside=mode_window(mode))
    ks = line_place(ds, inside=mode_window(mode))
    span = (ks[0], ks[-1])
    chords = [[line_position(int(between(home, x)), low) for x in chord] for chord in loop]
    return {"low": low, "chords": chords, "span": span, "centre": line_centre(ks), "fits": line_windows(*span),
            "mode": mode, "outside": line_outside(ks, mode), "supermode": SUPERMODE[0] <= span[0] and span[1] <= SUPERMODE[1],
            "roots": root_run(chords), "forms": two_forms(ks)}


# ---------- how near another key is (docs/keys.html, "How near is another key?") ----------
#
# Three measures side by side, never merged into one: the line of fifths (ours: how far the key's seven notes move on
# it, how many they share), F. Lerdahl's regional distances as printed (Tonal Pitch Space, Oxford University Press
# 2001, Fig. 2.27a, p. 69; read), and C. Krumhansl and E. Kessler's correlations between key profiles as R. Cohn quotes
# them (review of Lerdahl, Music Theory Spectrum 29(1) 2007, Example 2, p. 111, "c.f. Krumhansl (1990, 38)"; second
# hand: the 1982 paper, Psychological Review 89(4), prints no such numbers). Nothing is computed for the last two
# beyond what is printed: a value not printed is None. A key: its tonic and whether it is minor (natural minor, the
# Aeolian mode; Lerdahl's minor is natural minor with a raised 7th in V, p. 61, Krumhansl and Kessler's harmonic, p. 343).

# Lerdahl's Δ from I to each of the 24 regions, as Fig. 2.27a prints them, in its order: (his numeral, distance of the
# tonic above I, minor, Δ). On 12 notes. From a minor key he prints no such table
LERDAHL_REGIONS: tuple[tuple[str, int, bool, int], ...] = (
    ("I", 0, False, 0), ("i", 0, True, 7), ("♭II", 1, False, 23), ("♯i", 1, True, 23), ("II", 2, False, 14),
    ("ii", 2, True, 10), ("♭III", 3, False, 14), ("♭iii", 3, True, 21), ("III", 4, False, 16), ("iii", 4, True, 9),
    ("IV", 5, False, 7), ("iv", 5, True, 14), ("♯IV", 6, False, 30), ("♯iv", 6, True, 21), ("V", 7, False, 7),
    ("v", 7, True, 14), ("♭VI", 8, False, 16), ("♭vi", 8, True, 23), ("VI", 9, False, 14), ("vi", 9, True, 7),
    ("♭VII", 10, False, 14), ("♭vii", 10, True, 21), ("VII", 11, False, 23), ("vii", 11, True, 16))

# The correlations Cohn quotes from C major (Example 2, p. 111), in thousandths: G major .591, F major .591, A minor
# .651, C minor .511, E minor .536, as (distance of the tonic above the major home, minor, r × 1000). On 12 notes
KK_QUOTED: tuple[tuple[int, bool, int], ...] = ((7, False, 591), (5, False, 591), (9, True, 651), (0, True, 511), (4, True, 536))

# Lerdahl's column of the same Example 2 (p. 111): G, F, A minor, C minor 7, E minor 9; the same as his p. 69
COHN_LERDAHL: tuple[tuple[int, bool, int], ...] = ((7, False, 7), (5, False, 7), (9, True, 7), (0, True, 7), (4, True, 9))


def key_scale(tonic: PitchClass, minor: bool) -> list[PitchClass]:
    """The seven notes of the key: the major scale, or natural minor (Lean: `keyScale`)."""
    return [up(tonic, d) for d in steps(MINOR if minor else MAJOR)]


def key_parent(tonic: PitchClass, minor: bool) -> PitchClass:
    """The tonic of the major key with the same notes: itself, or a minor key's third (`parent`; Lean: `keyParent`)."""
    return parent(tonic, MINOR if minor else MAJOR)


def key_move(home: PitchClass, home_minor: bool, tonic: PitchClass, minor: bool) -> int:
    """How many places the key's window of seven moves on the line of fifths from the home key's: the fifths between
    their major keys, -5 (flat side) to +6 (`line_position` in the strip's window: a tritone apart is +6, either way
    on 12 notes). 0 for the relative key, which has the same notes; C major to G major +1, to C minor -3 (Lean:
    `keyMove`). On 12 notes the window wraps round the clock."""
    k = line_position(int(between(key_parent(home, home_minor), key_parent(tonic, minor))), LINE_LOW)
    assert k is not None   # the fifth reaches every note of 12
    return k


def shared_notes(home: PitchClass, home_minor: bool, tonic: PitchClass, minor: bool) -> int:
    """How many notes the two keys' scales share: 7 less the places their windows are apart, but 2 when they are six
    apart (the windows of 7 meet round the other side of the clock of 12: `key_shared`) (Lean: `sharedNotes`)."""
    return len(set(key_scale(home, home_minor)) & set(key_scale(tonic, minor)))


def shared_chords(home: PitchClass, home_minor: bool, tonic: PitchClass, minor: bool) -> list[Chord]:
    """The pivot chords: the triads of the home key that are also triads of the other key, in the home key's order
    (from its tonic up). Seven for the same notes (the relative key), then 4, 2 and none as the window moves 1, 2 and 3
    or more places on the line of fifths: C major and G major share C, Em, G and Am; C major and D major Em and G
    (Lean: `sharedChords`, `pivots_by_move`; on every note clock: music-conjectures' `Pivots`). On 12 notes, as the
    modes are."""
    other = chords_on(tonic, MINOR if minor else MAJOR)
    return [c for c in chords_on(home, MINOR if home_minor else MAJOR) if c in other]


def lerdahl_distance(home: PitchClass, home_minor: bool, tonic: PitchClass, minor: bool) -> int | None:
    """Lerdahl's Δ from a major home key to the key, as he prints it (Fig. 2.27a, p. 69): C major to G major 7, to
    E minor 9, to F♯ major 30. None from a minor home key, for which he prints no table (Lean: `lerdahlDistance`)."""
    if home_minor:
        return None
    d = int(between(home, tonic))
    return next(delta for _, at, m, delta in LERDAHL_REGIONS if at == d and m == minor)


def kk_correlation(home: PitchClass, home_minor: bool, tonic: PitchClass, minor: bool) -> int | None:
    """Krumhansl and Kessler's correlation between the two keys' profiles, in thousandths, where Cohn quotes it (p.
    111): from a major home, its fifth up and down, its relative, parallel and the minor key on its third; from a
    minor home, the same three pairs read the other way (a correlation is the same both ways, and their profiles are
    one major and one minor profile moved to each tonic, Krumhansl and Kessler 1982, pp. 343-344; read): its
    relative major .651, parallel major .511, the major key on its sixth .536. None elsewhere (Lean: `kkCorrelation`)."""
    if not home_minor:
        return next((r for d, m, r in KK_QUOTED if d == int(between(home, tonic)) and m == minor), None)
    if minor:
        return None
    return next((r for d, m, r in KK_QUOTED if d == int(between(tonic, home)) and m), None)


def notes(chord: Chord) -> list[PitchClass]:
    """The chord's three notes, root, third, fifth (as triads.notes)."""
    root, kind = chord
    return chord_notes(root, TRIAD_QUALITY[kind])


def fits(heard: Collection[PitchClass], home: PitchClass) -> list[ScaleName]:
    """The modes on `home` that hold every note of `heard`, darkest first."""
    return [mode for mode in BRIGHTNESS if all(between(home, n) in steps(mode) for n in heard)]


def reading(loop: Sequence[Chord], home: PitchClass, mode: ScaleName) -> Reading | None:
    """What a loop of four chords, one per slot, is to the home chord of `mode` on `home` (see the
    module docstring); None when the root never moves, the loop having no shape."""
    shape = loop_shape.shape([(root, 1) for root, _ in loop])
    if shape is None or len(loop) != 4:
        return None
    own = chords_on(home, mode)
    rests = [loop[slot - 1] for slot in shape["anchors"]]
    at = next((i for i, chord in enumerate(loop) if chord == own[0]), None)
    heard = {n for chord in loop for n in notes(chord)} | {home}
    fitting = fits(heard, home)
    return {"rests": [between(home, root) for root, _ in rests],
            "rests_in_mode": all(chord in own for chord in rests) if rests else None,
            "home": None if at is None else shape["roles"][at],
            "way_home": None if at is None else MOVES[between(loop[at - 1][0], home)],
            "outside": sum(chord not in own for chord in loop),
            "fits": fitting, "pinned": fitting == [mode]}
