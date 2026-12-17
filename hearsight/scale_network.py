"""The scale network: four families of seven-note scales, and the moves between them.

The families are the diatonic scale (the major scale and its modes), the melodic minor (its rising form, which
Tymoczko calls the acoustic scale), the harmonic minor and the harmonic major. Each has twelve copies, one on each
note, all different (none of the four is its own copy a few half steps up), so they hold 48 sets of seven notes; on
each set, any of its seven notes can be home, which gives 4 x 12 x 7 = 336 places, each a mode of one family on one
home note (C Dorian, C Lydian dominant). A place is (family, tonic, degree): the family's first mode on `tonic` gives
the notes, and its note `degree` steps up is home (C diatonic with degree 1 is D Dorian).

The moves from a place:
- `degree_move`: the same notes, home one note of the scale up or down (C major to D Dorian).
- `one_note`: one note of the scale moved a half step, up or down, when the seven notes it gives are a scale of the
  four families (C major's F to F sharp: G major's notes; its G to G sharp: A harmonic minor's). Home stays where it
  is, or moves with its note when the note moved is home. These are the links of the network that Tymoczko draws
  between the four families (Sources); every set has between three and six of them (diatonic six, melodic minor
  four, the two harmonic scales three), the network is in one piece, and two of the moves from a diatonic set reach
  the diatonic sets a fifth up and down.
- `transpose`: the whole place moved, the same mode on another home note: a fifth up or down (the next key round
  the circle of fifths), or a half step. Only the diatonic sets keep six of their notes moving by a fifth.
- `brighter`: the modes of a family on one home note, from dark to bright by `brightness`, the sum of the mode's
  seven distances above home (Locrian 1+3+5+6+8+10 = 33, Lydian 0+2+4+6+7+9+11 = 39): on the diatonic modes that is
  the order of the line of fifths (scales.BRIGHTNESS); on the other families it is our measure (neither Tymoczko nor
  Levine orders modes from dark to bright).

The names of the modes (MODE_NAMES): the diatonic ones as the rest of the code names them; four of melodic minor's as
Levine names them, the other three (and the harmonic ones) by the diatonic mode they alter (Dorian ♯4: Dorian with its fourth raised). The chord on home
(`home_chord`) stacks the scale's notes in thirds: home, the third note up, the fifth, the seventh.

Every table here is for 12 notes to the octave (the families' steps, the half step moves, the fifth). The browser's
copy is hearsight/webui/theory.js (scaleNetwork), compared with this module by scripts/theory_js_test.py; the page is
docs/scales.html. Not in the spec yet (docs/proofs.html, "Proved, tested, or neither").

Sources
- D. Tymoczko, A Geometry of Music, Oxford University Press, 2011: the four scales and his names for them (diatonic,
  acoustic, harmonic minor, harmonic major), fig. 4.4.4, p. 127; the single-semitone links between them, §4.6, fig.
  4.6.1, p. 133; the circle of fifths as single-semitone moves between diatonic scales, fig. 3.11.8, p. 111; a
  change of key as two stages, the notes moving and then the home note, §4.5, pp. 130-132; the notes apart from the
  home note, §5.6, pp. 170-172.
- M. Levine, The Jazz Theory Book, Sher Music, 1995: scale and chord as two forms of one thing, p. 33; the modes of
  melodic minor, fig. 3-63, p. 56 (Lydian augmented, Lydian dominant, Locrian ♮2, altered).
- T. Jaccard, "Theory Controller: A Silent IMS", MCT master's thesis project, University of Oslo, 2021: the idea of
  moving between these 336 modes by such moves (https://mct-master.github.io/masters-thesis/2021/06/03/theory-controller.html).
"""

from dataclasses import dataclass

from hearsight.pitch import Interval, PitchClass, between, interval, semitones, up
from hearsight.scales import SCALES, steps

SIZE = 7  # notes in each scale of the four families
# The four families, each its first mode as distances above its home note
FAMILIES: dict[str, tuple[Interval, ...]] = {
    "diatonic": steps("major"),
    "melodic minor": SCALES["melodic minor"][0],
    "harmonic minor": SCALES["harmonic minor"][0],
    "harmonic major": SCALES["harmonic major"][0],
}
# The seven modes of each family, the mode on its note `degree` steps above the first mode's home
MODE_NAMES: dict[str, tuple[str, ...]] = {
    "diatonic": ("major", "Dorian", "Phrygian", "Lydian", "Mixolydian", "minor", "Locrian"),
    "melodic minor": ("melodic minor", "Dorian ♭2", "Lydian augmented", "Lydian dominant", "Mixolydian ♭6",
                      "Locrian ♮2", "altered"),
    "harmonic minor": ("harmonic minor", "Locrian ♮6", "major ♯5", "Dorian ♯4", "Phrygian dominant", "Lydian ♯2",
                       "altered ♭♭7"),
    "harmonic major": ("harmonic major", "Dorian ♭5", "Phrygian ♭4", "Lydian ♭3", "Mixolydian ♭2",
                       "Lydian augmented ♯2", "Locrian ♭♭7"),
}
# The chord on home, four notes stacked in thirds, named by its distances above home (those the 28 modes give)
SEVENTHS: dict[tuple[Interval, ...], str] = {
    semitones(0, 4, 7, 11): "maj7", semitones(0, 4, 7, 10): "7", semitones(0, 3, 7, 10): "m7",
    semitones(0, 3, 6, 10): "m7♭5", semitones(0, 3, 6, 9): "dim7", semitones(0, 3, 7, 11): "m(maj7)",
    semitones(0, 4, 8, 11): "maj7♯5", semitones(0, 4, 6, 10): "7♭5", semitones(0, 4, 8, 10): "7♯5",
    semitones(0, 3, 6, 11): "m(maj7)♭5", semitones(0, 4, 6, 11): "maj7♭5", semitones(0, 3, 8, 11): "m(maj7)♯5",
}
FIFTH, HALF_STEP = Interval(7), Interval(1)


@dataclass(frozen=True, order=True)
class Place:
    """A mode of one family on one home note: the family's first mode on `tonic` holds the notes, and its note
    `degree` steps up (0 to 6) is home."""
    family: str
    tonic: PitchClass
    degree: int


def notes(p: Place) -> frozenset[PitchClass]:
    """The seven notes of the place's scale."""
    return frozenset(up(p.tonic, d) for d in FAMILIES[p.family])


def home(p: Place) -> PitchClass:
    """The place's home note: C for C Dorian."""
    return up(p.tonic, FAMILIES[p.family][p.degree])


def mode_steps(family: str, degree: int) -> tuple[Interval, ...]:
    """The mode's seven notes as distances above its home note, rising: (0, 2, 3, 5, 7, 9, 10) for Dorian."""
    on_c = [up(PitchClass(0), d) for d in FAMILIES[family]]   # the first mode's notes on C
    return tuple(between(on_c[degree], on_c[(degree + k) % SIZE]) for k in range(SIZE))


def mode_name(p: Place) -> str:
    return MODE_NAMES[p.family][p.degree]


def brightness(family: str, degree: int) -> int:
    """The sum of the mode's seven distances above home, in half steps: higher is brighter."""
    return sum(mode_steps(family, degree))


def brighter(family: str) -> tuple[int, ...]:
    """The family's degrees from its darkest mode to its brightest (`brightness`; a tie, none on 12 notes, by
    degree): Locrian, Phrygian, minor, Dorian, Mixolydian, major, Lydian for the diatonic modes."""
    return tuple(sorted(range(SIZE), key=lambda d: (brightness(family, d), d)))


PLACES: tuple[Place, ...] = tuple(Place(f, PitchClass(t), d) for f in FAMILIES for t in range(12) for d in range(SIZE))
# A set of seven notes: the family and the tonic that make it (one each: the 48 sets are all different)
_SETS: dict[frozenset[PitchClass], tuple[str, PitchClass]] = {notes(Place(f, PitchClass(t), 0)): (f, PitchClass(t))
                                                               for f in FAMILIES for t in range(12)}


def place_of(held: frozenset[PitchClass], at: PitchClass) -> Place | None:
    """The place whose notes are `held` and whose home is `at`, or None when the notes are no scale of the four
    families or `at` is not among them."""
    found = _SETS.get(held)
    if found is None or at not in held:
        return None
    family, tonic = found
    return Place(family, tonic, FAMILIES[family].index(between(tonic, at)))


def degree_move(p: Place, by: int) -> Place:
    """The same notes, home `by` notes of the scale up (down when negative): C major, 1: D Dorian."""
    return Place(p.family, p.tonic, (p.degree + by) % SIZE)


def transpose(p: Place, by: Interval) -> Place:
    """The same mode `by` half steps up: C Dorian, a fifth: G Dorian."""
    return Place(p.family, up(p.tonic, by), p.degree)


def one_note(p: Place) -> list[tuple[PitchClass, PitchClass, Place]]:
    """The places one note away: (the note moved, where it goes, the place reached), a note of the scale moved a half
    step up or down to a note outside it, when the seven notes it gives are a scale of the four families; home stays,
    or goes with its note. In the order of the notes from home up, up before down."""
    held, at = notes(p), home(p)
    found = []
    for k in range(SIZE):
        x = up(at, mode_steps(p.family, p.degree)[k])
        for d in (HALF_STEP, interval(-HALF_STEP)):
            y = up(x, d)
            if y in held:
                continue
            reached = place_of(held - {x} | {y}, y if x == at else at)
            if reached is not None:
                found.append((x, y, reached))
    return found


def home_chord(p: Place) -> tuple[tuple[Interval, ...], str | None]:
    """The chord on home, the scale's notes stacked in thirds (home, the 3rd, 5th and 7th notes up), as distances
    above home, and its quality (SEVENTHS), or None for a stack not named there."""
    s = mode_steps(p.family, p.degree)
    tones = (s[0], s[2], s[4], s[6])
    return tones, SEVENTHS.get(tones)


def notes_changed(a: Place, b: Place) -> int:
    """How many notes of `a`'s scale are not in `b`'s: 1 for a link of the network."""
    return len(notes(a) - notes(b))
