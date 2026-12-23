"""What a chord or a note does in the key: degrees, Roman numerals, and why notes outside the
scale work.

The key and its scale stay put through a song (hearsight/harmony.py KeyTracker); chords and notes
are read against them, so a learner sees the same frame all along:

  degree     a pitch class as a degree of the key's tonic, counted on the major scale:
             1 ♭2 2 ♭3 3 4 ♯4 5 ♭6 6 ♭7 7 (a minor key's own 3rd, 6th and 7th are ♭3 ♭6 ♭7)
  numeral    a chord as a Roman numeral in the key: ii7 for Dm7 in C, V7 for E7 in A minor,
             ♭VII for B♭ in C; upper case major, lower case minor, ° diminished, ø half-diminished
             Given the scale shown, a note of a seven-note scale is named by its step instead: the
             k-th note up from the tonic is degree k, with as many flats or sharps as it lies below
             or above the major scale's k-th note (`degree_in`). So the seven notes are 1 to 7, once
             each: Locrian's G♭ in C is ♭5 and ♭V (its 5th step: no perfect fifth), the altered
             scale's E is ♭4 (its 4th step, C D♭ E♭ F♭ G♭ A♭ B♭) where the plain name is 3. In a
             scale of another size, the note half an octave above the tonic is a flat fifth (♭5, ♭V)
             when the scale also holds the perfect fourth, heard as a lowered fifth between the two
             (G♭ in C blues and in C diminished whole-half), and keeps ♯4 otherwise, heard as a
             raised fourth (F♯ in C whole tone). Every other note keeps the plain name: a note
             outside the scale, any other note of a scale of another size (pentatonic, blues, whole
             tone), or no scale given.
             The rule and the names are a copy of spec/lean/MusicSpec/Keys.lean (`degreeIn`),
             compared with it by scripts/spec_test.py on every set of notes as the scale.
  scale_triads  the triads a scale lists as its chords (what the live page lists with the key):
             those whose notes are in the scale and whose third and fifth are two and four degrees
             up from the root, by `degree_in`, and every copy of these moved by a distance that
             moves the scale onto itself (`scale_moves`). A seven-note scale has no such move but
             the octave, so nothing is added to its list; the whole-tone scale (moved
             by a whole step) lists its six augmented triads and the diminished scales (moved by a
             minor third) their 16 triads, where the degrees alone, with six or eight notes on seven
             numbers, catch only some copies. A copy of spec/lean/MusicSpec/Symmetric.lean
             (`scaleTriads`), compared by scripts/spec_test.py on every set of notes holding its tonic.
  outside    why a chord with notes outside the scale works, in the usual terms: the leading tone
             of a minor key's dominant, a secondary dominant (V7 of the next chord), a chord
             borrowed from the parallel major or minor, the Neapolitan ♭II, a diminished passing
             chord, or a chromatic chord
  note_role  what a note heard over a chord is: chord tone, colour tone (9th, 11th, 13th),
             scale note passing by, or outside the scale: leading tone, blue note, a minor key's
             raised 6th, a major key's ♭6 borrowed from minor, chromatic approach to a chord tone
             (a half step away), or simply chromatic

Standard library only: imported by the live pages too.
"""

from collections.abc import Collection, Container, Iterable, Sequence
from typing import Literal, get_args

from hearsight.pitch import (CHORDS, FLAT_FIFTH, LETTERS, MAJOR_THIRD, NATURAL, TRIAD_QUALITY, Interval, Kind, PitchClass,
                            between, semitones, tones_of, triad, up, upward)

# What a note heard over a chord is (note_role)
NoteRole = Literal["chord tone", "colour", "passing", "leading tone", "blue note", "raised 6th", "borrowed", "approach",
                   "chromatic"]

# DEGREES and NUMERALS are indexed by the Interval up from the tonic
DEGREES: list[str] = ["1", "♭2", "2", "♭3", "3", "4", "♯4", "5", "♭6", "6", "♭7", "7"]
NUMERALS: list[str] = ["I", "♭II", "II", "♭III", "III", "IV", "♯IV", "V", "♭VI", "VI", "♭VII", "VII"]
# The numbers 1 to 7 of a seven-note scale's degrees, as Roman numerals
ROMAN: tuple[str, ...] = ("I", "II", "III", "IV", "V", "VI", "VII")
# The perfect fourth above the tonic (12 notes to the octave): with it, the note half an octave up is a flat fifth
FOURTH = Interval(5)
# The kinds of triad a scale lists, in the order of scale_triads: major, minor, diminished, augmented
TRIAD_KINDS: tuple[Kind, ...] = get_args(Kind)
# A minor chord with a major seventh, as band mode shows it. harmony.py has no such chord, so it is no
# Quality; band mode's chord model names it, and it is a minor chord for the numeral: i(maj7)
MINOR_MAJOR_SEVENTH = "m(maj7)"
MINOR_MAJOR_SEVENTH_TONES = semitones(0, 3, 7, 11)
# Keyed by Quality, but read with any text: a quality not listed is shown as it is
SUFFIX: dict[str, str] = {
    MINOR_MAJOR_SEVENTH: "(maj7)",
    "": "", "m": "", "7": "7", "maj7": "maj7", "m7": "7", "6": "6", "m6": "6", "dim": "°", "dim7": "°7",
    "m7♭5": "ø7", "aug": "+", "sus2": "sus2", "sus4": "sus4", "5": "5", "add9": "add9", "madd9": "add9",
    "9": "9", "13": "13", "maj9": "maj9", "maj13": "maj13", "m9": "9", "m11": "11", "6/9": "6/9",
    "maj7♯11": "maj7♯11", "maj9♯11": "maj9♯11"}
# Chords of the parallel key, by their root's degree: a major key borrows from minor, and back
BORROWED_FROM_MINOR: dict[tuple[Interval, Kind], str] = {
    (Interval(3), "maj"): "♭III", (Interval(8), "maj"): "♭VI", (Interval(10), "maj"): "♭VII",
    (Interval(5), "min"): "iv", (Interval(2), "dim"): "ii°", (Interval(0), "min"): "i"}
BORROWED_FROM_MAJOR: dict[tuple[Interval, Kind], str] = {
    (Interval(5), "maj"): "IV", (Interval(0), "maj"): "I", (Interval(2), "min"): "ii", (Interval(9), "min"): "vi"}


def scale_step(pc: PitchClass, tonic: PitchClass, scale: Collection[PitchClass]) -> int | None:
    """The scale step of `pc` in a scale of seven notes (pitch classes), counted up from the tonic (1 for
    the tonic): 5 for G♭ in C Locrian, 4 for F♯ in C Lydian. None for a note outside the scale or a
    scale of another size, whose notes take their plain degrees (`degree_in`; scales.spell writes them
    on those degrees' letters)."""
    notes = set(scale)
    return upward(notes, tonic).index(pc) + 1 if len(notes) == len(LETTERS) and pc in notes else None


def degree_in(pc: PitchClass, tonic: PitchClass, scale: Collection[PitchClass] = ()) -> tuple[int, int]:
    """The note's degree in the key as (signs, number), flats below 0 and sharps above. A note of a
    seven-note scale (pitch classes) takes the number of its scale step, and as signs its distance from
    the major scale's note of that step (the natural note of that letter above C): (-1, 5) for G♭ in
    C Locrian, (-1, 4) for E in C altered, (1, 4) for F♯ in C Lydian. In a scale of another size, the
    note half an octave above the tonic is (-1, 5), a flat fifth, when the scale holds it and the perfect
    fourth: G♭ in C blues. Every other note, and every note with no scale given, is named by DEGREES:
    (1, 4) for F♯ with no scale or in C whole tone, (-1, 3) for E♭ in C blues."""
    off = between(tonic, pc)
    step = scale_step(pc, tonic, scale)
    if step is None:
        if off == FLAT_FIFTH and pc in scale and up(tonic, FOURTH) in scale:
            return -1, 5  # ♭5: a half step under the fifth, the fourth being there already
        name = DEGREES[off]
        return name.count("♯") - name.count("♭"), int(name.lstrip("♭♯"))
    # both are distances up from the tonic, 0 to 11: their difference is the signed count of half steps
    return off - between(PitchClass(0), NATURAL[LETTERS[step - 1]]), step


def scale_moves(scale: Collection[PitchClass]) -> list[Interval]:
    """The distances that move the scale (pitch classes) onto itself, rising from 0: [0] for most scales,
    [0, 2, 4, 6, 8, 10] for the whole-tone scale, [0, 3, 6, 9] for the diminished ones (Messiaen's modes
    of limited transposition). Such a move takes the first note to a note of the scale, so it is one of
    the distances from that note; a scale with no notes has none."""
    notes = set(scale)
    first = min(notes, default=None)
    if first is None:
        return []
    return sorted(t for t in {between(first, n) for n in notes} if all(up(n, t) in notes for n in notes))


def scale_triads(tonic: PitchClass, scale: Collection[PitchClass]) -> list[tuple[PitchClass, Kind]]:
    """The triads the scale (pitch classes) lists as its chords, as (root, kind), by the root's distance
    above the tonic, then major, minor, diminished, augmented (TRIAD_KINDS). A triad is listed when its
    notes are in the scale and its third and fifth are two and four degrees up from its root (degree
    numbers by `degree_in`, counted round the seven), or when it is such a triad moved by one of the
    scale's `scale_moves`. C blues lists Cm, C°, E♭ and E♭m; C whole tone its six augmented triads, which
    the degrees alone list from A♭ and B♭ only."""
    notes = set(scale)

    def degrees_up(low: PitchClass, high: PitchClass) -> int:
        return (degree_in(high, tonic, notes)[1] - degree_in(low, tonic, notes)[1]) % len(ROMAN)

    on_thirds = set()
    for root in notes:
        for kind in TRIAD_KINDS:
            _, third, fifth = (up(root, i) for i in CHORDS[TRIAD_QUALITY[kind]])
            if third in notes and fifth in notes and degrees_up(root, third) == 2 and degrees_up(root, fifth) == 4:
                on_thirds.add((root, kind))
    listed = {(up(root, t), kind) for root, kind in on_thirds for t in scale_moves(notes)}
    return sorted(listed, key=lambda chord: (between(tonic, chord[0]), TRIAD_KINDS.index(chord[1])))


def _signs(signs: int) -> str:
    """One sign per half step: '♭♭' for -2, '♯' for 1, '' for 0."""
    return "♭" * -signs + "♯" * signs


def degree(pc: PitchClass, tonic: PitchClass, scale: Collection[PitchClass] = ()) -> str:
    """The note's degree in the key, `degree_in` written out: '♭3' for E♭ with tonic C, '♭5' for G♭ in
    C Locrian, '♯4' for F♯ in C Lydian or with no scale given, '♭♭7' for A as the 7th step of a
    seven-note scale."""
    signs, number = degree_in(pc, tonic, scale)
    return _signs(signs) + str(number)


def kind(quality: str) -> Kind:
    """What a chord is for its Roman numeral (lower case for "min" and "dim", see `numeral`) and for
    `outside`: its triad (pitch.triad). A chord without a 3rd (sus2, sus4, 5, a bass alone) and a
    text that is no quality are written as major chords: Isus4, I5. The key's reading of a chord is
    harmony.chord_kind, which gives those, and the augmented triad, no say."""
    tones = MINOR_MAJOR_SEVENTH_TONES if quality == MINOR_MAJOR_SEVENTH else tones_of(quality)
    return (triad(tones) if tones else None) or "maj"


DIMINISHED: tuple[str, ...] = ("dim", "dim7")   # the qualities that lead up a half step: `chord_degree`


def chord_degree(root: PitchClass, quality: str, tonic: PitchClass, scale: Collection[PitchClass] = ()) -> tuple[int, int]:
    """The degree a chord is named by, (signs, number): its root's `degree_in`, but a diminished chord on a note outside
    the scale a flat degree up is the degree below raised: C♯° in C is ♯i°, not ♭ii° (it leads up, a half step under the
    next chord). A half-diminished chord, which goes down a fifth, keeps the flat: ♭iiiø7. One of the scale's own notes keeps
    its degree: ♭iii° in C minor. The chord's name follows (`scales.root_names`)."""
    signs, number = degree_in(root, tonic, scale)
    if signs < 0 and quality in DIMINISHED and root not in scale:
        return 1, number - 1
    return signs, number


def numeral(root: PitchClass, quality: str, tonic: PitchClass, scale: Collection[PitchClass] = ()) -> str:
    """'ii7' for Dm7 in C, 'V7' for E7 with tonic A, '♭VII' for B♭ in C. The root's number and signs
    are its `chord_degree` in the scale shown: '♭V' for G♭ in C Locrian, '♯IV' with no scale, '♯i°' for C♯° in C."""
    signs, number = chord_degree(root, quality, tonic, scale)
    n = _signs(signs) + ROMAN[number - 1]
    if kind(quality) in ("min", "dim"):
        n = n.lower()
    return n + SUFFIX.get(quality, quality)


def outside(root: PitchClass, quality: str, tones: Iterable[PitchClass], tonic: PitchClass, minor: bool,
            scale: Container[PitchClass], names: Sequence[str], next_root: PitchClass | None = None) -> str | None:
    """Why a chord whose notes `tones` (pitch classes) leave the scale works, or None when all
    its notes are in the scale. `names` spells the pitch classes; `next_root` is the root of the
    chord that follows, if known (secondary dominants resolve to it)."""
    out = [pc for pc in upward(tones, root) if pc not in scale]
    if not out:
        return None
    notes = " ".join(names[pc] for pc in out)
    off, k = between(tonic, root), kind(quality)
    leading = up(tonic, Interval(11))
    if minor and off == 7 and k == "maj" and leading in out:
        return f"{notes}: the dominant with the raised 7th, {names[leading]} the leading tone pulling up to {names[tonic]}"
    if k == "maj" and quality in ("", "7", "9", "13") and next_root is not None and between(root, next_root) == 5 \
            and next_root != tonic:
        return (f"{notes}: V7 of {names[next_root]} (a secondary dominant), its 3rd {names[up(root, MAJOR_THIRD)]} "
                f"a half step under {names[next_root]}")
    if k == "maj" and off == 1:
        return f"{notes}: the Neapolitan ♭II, a half step above the tonic, leading to the dominant"
    if k == "dim" and (quality == "dim7" or next_root is not None and between(root, next_root) == 1):
        return f"{notes}: a diminished passing chord, a half step under the next chord"
    borrowed = (BORROWED_FROM_MAJOR if minor else BORROWED_FROM_MINOR).get((off, k))
    if borrowed:
        return f"{notes}: {borrowed} borrowed from {names[tonic]} {'major' if minor else 'minor'}"
    if minor and off == 5 and k == "maj":
        return f"{notes}: the Dorian IV, with the raised 6th"
    # Live, the next chord is not known yet: a major or dominant chord a 5th above a scale note
    # is most often that chord's dominant, and a diminished chord leads a half step up
    target = up(root, Interval(5))
    if k == "maj" and quality in ("", "7", "9", "13") and next_root is None and target in scale and target != tonic:
        return (f"{notes}: probably V of {names[target]} (a secondary dominant), its 3rd {names[up(root, MAJOR_THIRD)]} "
                f"leading up to {names[target]}")
    if k == "dim":
        return f"{notes}: a diminished passing chord, usually leading up a half step to {names[up(root, Interval(1))]}"
    return f"{notes}: a chromatic chord, outside the key"


def note_role(pc: PitchClass, chord_root: PitchClass, chord_tones: Collection[PitchClass], tonic: PitchClass,
              minor: bool, scale: Container[PitchClass]) -> tuple[NoteRole, str]:
    """What a note (pitch class) does over a chord: ('chord tone' | 'colour' | 'passing' |
    'leading tone' | 'blue note' | 'raised 6th' | 'borrowed' | 'approach' | 'chromatic', a short
    explanation)."""
    if pc in chord_tones:
        return "chord tone", ""
    interval = between(chord_root, pc)
    off = between(tonic, pc)
    if minor and off == 11:
        return "leading tone", "the raised 7th, pulling up to the tonic"
    if pc in scale:
        # a ♯11 is a colour over a major 3rd; over a minor chord the same note is its ♭5
        if interval in (2, 5, 9) or interval == 6 and up(chord_root, MAJOR_THIRD) in chord_tones:
            return "colour", {2: "the 9th", 5: "the 11th", 6: "the ♯11th", 9: "the 13th"}[interval]
        return "passing", "a scale note between chord tones"
    if (not minor and off in (3, 6, 10)) or (minor and off == 6):
        return "blue note", f"the {'♭5' if off == 6 else DEGREES[off]}, a blues inflection"
    if minor and off == 9:
        return "raised 6th", "the 6th of Dorian and melodic minor, often on the way up to the leading tone"
    if not minor and off == 8:
        return "borrowed", "the ♭6, borrowed from the minor key"
    if any(between(t, pc) in (1, 11) for t in chord_tones):
        return "approach", "a half step from a chord tone, leaning into it"
    return "chromatic", "outside the scale"
