"""The words the theory code is written in: notes, distances, chord qualities, scale names.

Three kinds of number look alike in the code and mean different things:

  PitchClass  a note without its octave, 0-11 with C = 0: a chord's root, a key's tonic, a bass
  Interval    a distance up from a note in semitones, 0-11: 4 is a major third, 7 a fifth
  Pitch       a note with its octave, as a MIDI number: 60 is middle C

A note plus a distance is a note (`up`), and the way up from one note to another is a distance
(`between`); adding two notes means nothing. A chord quality is a set of distances above a root
(CHORDS and EXTENDED below), a scale a set of distances above a tonic (hearsight/scales.py SCALES):
they become notes only once a root or a tonic is given. What kind of chord a quality is (`triad`:
major, minor, diminished, augmented, or none without a third) is read from those distances, here,
once: theory.kind and harmony.chord_kind are two readings of it.

These types are for a type checker and for the reader. At run time each value is the plain int or
str it always was, so files, web events and scores do not change, and nothing checks that a
PitchClass stays within 0-11: `pc` is the way to make one from any number.

Standard library only: imported by the live pages too.
"""

from collections.abc import Collection, Iterable
from typing import Literal, NewType

PitchClass = NewType("PitchClass", int)
Interval = NewType("Interval", int)
Pitch = NewType("Pitch", int)

SHARP_NAMES = ["C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"]
FLAT_NAMES = ["C", "D♭", "D", "E♭", "E", "F", "G♭", "G", "A♭", "A", "B♭", "B"]
LETTERS = "CDEFGAB"
NATURAL = {"C": PitchClass(0), "D": PitchClass(2), "E": PitchClass(4), "F": PitchClass(5), "G": PitchClass(7),
           "A": PitchClass(9), "B": PitchClass(11)}

# What a chord is by its third and fifth: the kind decides the case of its Roman numeral (ii, V)
# and which keys it fits
Kind = Literal["maj", "min", "dim", "aug"]
# The chord qualities the code names (the keys of CHORDS and EXTENDED), written
# after the root: "" is a major triad, "m7♭5" a half-diminished seventh, " (bass)" a bass note alone
Quality = Literal["", "m", "dim", "aug", "sus2", "sus4", "5", "7", "maj7", "m7", "m7♭5", "6", "m6", "dim7", "add9",
                  " (bass)", "6/9", "madd9", "9", "13", "maj9", "maj13", "maj7♯11", "maj9♯11", "m9", "m11"]
# The scales that can be shown with a key (the keys of scales.SCALES)
ScaleName = Literal["major", "Dorian", "Phrygian", "Lydian", "Mixolydian", "minor", "Locrian", "minor + leading tone",
                    "minor + raised 6th and 7th", "harmonic minor", "melodic minor", "Phrygian dominant",
                    "Lydian dominant", "Mixolydian ♭6", "Dorian ♯4", "harmonic major", "double harmonic",
                    "Hungarian minor", "altered", "Locrian dominant", "major pentatonic", "minor pentatonic", "blues",
                    "major blues", "whole tone", "diminished (half-whole)", "diminished (whole-half)"]
# The scale shown: its tonic (the key's, or the home chord's root) and its name
Tonality = tuple[PitchClass, ScaleName]


def pc(number: int) -> PitchClass:
    """The pitch class of any note number or sum: 61 -> 1 (C♯), -1 -> 11 (B)."""
    return PitchClass(number % 12)


_MARKS = {"#": 1, "♯": 1, "b": -1, "♭": -1}


def note(name: str) -> PitchClass:
    """The note a name spells: "C" -> 0, "F#" or "F♯" -> 6, "Bb" or "B♭" -> 10, "Cbb" -> 10. A letter A to G in
    either case, then any number of sharps or flats; anything else raises ValueError. (The letters'
    places, NATURAL, are a fact of the 12-note octave.)"""
    letter, marks = name[:1].upper(), name[1:]
    if letter not in NATURAL or any(m not in _MARKS for m in marks):
        raise ValueError(f"not a note name: {name!r}")
    return pc(NATURAL[letter] + sum(_MARKS[m] for m in marks))


def interval(semitones: int) -> Interval:
    """Any distance brought within the octave, upward: 14 -> 2 (a 9th is a 2nd), -3 -> 9."""
    return Interval(semitones % 12)


def semitones(*above: int) -> tuple[Interval, ...]:
    """The distances that make a chord quality or a scale, above its root or tonic: semitones(0, 4, 7)
    is a major triad."""
    return tuple(Interval(s) for s in above)


def up(note: PitchClass, by: Interval) -> PitchClass:
    """The note `by` above `note`: a fifth (7) above A (9) is E (4)."""
    return PitchClass((note + by) % 12)


def between(low: PitchClass, high: PitchClass) -> Interval:
    """The distance up from `low` to `high`: C to G is 7 (a fifth), G to C is 5 (a fourth)."""
    return Interval((high - low) % 12)


def reflect(a: PitchClass, b: PitchClass, x: PitchClass) -> PitchClass:
    """The mirror of the clock that swaps `a` and `b`: the note as far above `a` as `x` is below `b`. With C and G,
    E goes to E♭, D to F, A to B♭, B to A♭; a note on the axis stays (with a = b, `a` itself and the note half an
    octave away). Two pairs make the same mirror when the image of one note is the same (the same "sum"), so the
    clock has as many mirrors as notes (triads.MIRRORS). A mirror undoes itself, turns every distance round
    (`between` of two images is the distance back) and, after another mirror, is a transposition. The one swapping a
    note and the note k above it is the mirror through that note alone, then up k: with the home note and its fifth
    ("negative harmony", after P. Wilkinson's introduction to E. Levy, A Theory of Harmony, 2023, pp. viii, x-xi), it
    is Levy's own mirror about the tonic (his polarity, pp. 15-17) followed by a fifth up (our computation,
    `Clock.reflect_root_fifth`). Lean: `Clock.reflect`, on a clock of any size (spec/lean/MusicSpec/Mirror.lean)."""
    return up(a, between(x, b))


def upward(notes: Iterable[PitchClass], root: PitchClass) -> list[PitchClass]:
    """The notes in the order met going up from `root`: G B D for D, G, B from G."""
    return sorted(notes, key=lambda p: between(root, p))


# Chord qualities: quality suffix -> intervals above the root (in semitones of the 12-note octave, as
# are the thirds and fifths below)
CHORDS: dict[Quality, tuple[Interval, ...]] = {
    "": semitones(0, 4, 7), "m": semitones(0, 3, 7), "dim": semitones(0, 3, 6), "aug": semitones(0, 4, 8),
    "sus2": semitones(0, 2, 7), "sus4": semitones(0, 5, 7), "5": semitones(0, 7),
    "7": semitones(0, 4, 7, 10), "maj7": semitones(0, 4, 7, 11), "m7": semitones(0, 3, 7, 10),
    "m7♭5": semitones(0, 3, 6, 10),
    "6": semitones(0, 4, 7, 9), "m6": semitones(0, 3, 7, 9), "dim7": semitones(0, 3, 6, 9),
    "add9": semitones(0, 2, 4, 7),
    " (bass)": semitones(0),  # only a bass note heard so far; never matched, set explicitly (harmony.py)
}
# Extended chords: a basic chord (up to its 7th or 6th) plus the colour tones heard over it. Band
# mode's chord model names chords only up to 7ths and 6ths; the notes add 9ths, 11ths and 13ths
# (models/band/live.py). Intervals above the root.
EXTENDED: dict[Quality, tuple[Interval, ...]] = {
    "add9": semitones(0, 2, 4, 7), "6/9": semitones(0, 2, 4, 7, 9), "madd9": semitones(0, 2, 3, 7),
    "9": semitones(0, 2, 4, 7, 10), "13": semitones(0, 4, 7, 9, 10), "maj9": semitones(0, 2, 4, 7, 11),
    "maj13": semitones(0, 4, 7, 9, 11), "maj7♯11": semitones(0, 4, 6, 7, 11), "maj9♯11": semitones(0, 2, 4, 6, 7, 11),
    "m9": semitones(0, 2, 3, 7, 10), "m11": semitones(0, 3, 5, 7, 10),
}
MINOR_THIRD, MAJOR_THIRD = Interval(3), Interval(4)
FLAT_FIFTH, FIFTH, SHARP_FIFTH = Interval(6), Interval(7), Interval(8)  # the flat fifth is the tritone, half the octave
# The quality of the triad of each kind: its third and fifth are CHORDS[TRIAD_QUALITY[kind]][1:]
TRIAD_QUALITY: dict[Kind, Quality] = {"maj": "", "min": "m", "dim": "dim", "aug": "aug"}


def chord_tones(quality: Quality) -> tuple[Interval, ...]:
    """Intervals above the root of a basic or extended chord quality."""
    return CHORDS.get(quality) or EXTENDED[quality]


def chord_notes(root: PitchClass, quality: Quality) -> list[PitchClass]:
    """The notes of a chord quality on `root`, in the order of its intervals: [0, 4, 7] for C major,
    [9, 0, 4] for A minor."""
    return [up(root, i) for i in chord_tones(quality)]


def tones_of(text: str) -> tuple[Interval, ...] | None:
    """chord_tones of a quality given as any text: None for a text that is no quality ("xyz")."""
    return next((tones for quality, tones in [*CHORDS.items(), *EXTENDED.items()] if quality == text), None)


def triad(tones: Collection[Interval]) -> Kind | None:
    """What a chord's third and fifth make, from its intervals above the root: "maj" with a major 3rd,
    "min" with a minor 3rd, "dim" with a minor 3rd and a ♭5 but no 5th (dim, dim7, m7♭5), "aug" with
    a major 3rd and a ♯5 but no 5th; None without a 3rd (sus2, sus4, a power chord, a bass alone).
    Other notes do not count: a ♯11 over the 5th (maj7♯11) leaves the chord major. A copy of `triad` in
    spec/lean/MusicSpec/Triads.lean, compared with it on all 4,096 sets of intervals by scripts/spec_test.py."""
    if MAJOR_THIRD in tones:
        return "aug" if SHARP_FIFTH in tones and FIFTH not in tones else "maj"
    if MINOR_THIRD in tones:
        return "dim" if FLAT_FIFTH in tones and FIFTH not in tones else "min"
    return None


def is_minor(intervals: Collection[Interval]) -> bool:
    """Whether a scale, from its intervals above the tonic, is minor: a minor 3rd and no major 3rd
    (natural, harmonic and melodic minor, Dorian, Phrygian, Locrian, the minor pentatonic, blues).
    The major blues scale, which has both, is major."""
    return MINOR_THIRD in intervals and MAJOR_THIRD not in intervals
