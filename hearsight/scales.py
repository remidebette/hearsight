"""Scales: the note set shown with a key, chosen from the notes heard.

The key (hearsight/harmony.py, KeyTracker) gives the tonic and major/minor. The scale says
which notes the song uses around that tonic. Songs in a minor key rarely keep to one textbook
form: they use the 7th of the key signature (G in A minor) in most chords and the raised 7th
(G♯, the leading tone) in the dominant chord (E). So the candidates for a minor key (MINOR_FAMILY)
are the natural minor, the natural minor with its leading tone (and its raised 6th) added, and
harmonic minor (G♯ instead of G) and melodic minor (F♯ and G♯ instead of F and G): what the
chooser compares, the sets saying which of those notes were heard.

What is chosen is not what is shown (`shown`): in a minor key, every candidate of that family is
shown as the natural minor's seven notes (A B C D E F G), and its other notes beside them as added
notes, each with its role (theory.note_role): G♯ the leading tone, F♯ the raised 6th. The seven
lit notes so stay put while the evidence for G or G♯ grows. Harmonic and melodic minor are not
the scale's name; the added notes say which of them they lean towards (`leans`): G♯ alone as in
harmonic minor, F♯ and G♯ as in melodic minor ("with G♯ (leading tone, as in harmonic minor)",
`added_words`). Every other scale is shown as it is, nothing added: the modes, Phrygian dominant,
pentatonic, blues, the symmetric scales (whose eight notes are their own). The spelling stays that
of the scale chosen (D minor's leading tone C♯; C♯ minor's is written C, since B♯ is never written).

Each candidate is rooted on the tonic and scored on the session's note shares, once the
transcription noise (estimated from the 3 least heard notes) is taken off every note:
  share inside − share outside
  − UNUSED for each scale note not heard (below FLOOR), weighed by how much music was heard
    (an unheard note is no evidence early on, but after a minute it is)
  − the scale's cost: how unusual it is, i.e. how much better it must fit than the key's own
    scale. The key's own scale (major or natural minor) costs nothing.

The tonic is the key's, or the home chord's root when the music clearly rests on another chord
(KeyTracker.home): music in E Phrygian dominant (E F G♯ A B C D, flamenco) has the notes of
A harmonic minor and the key profiles call it A minor, but it starts on and stays on E major.
"""

from collections.abc import Collection, Iterable
from functools import cache
from typing import Literal

import numpy as np
import numpy.typing as npt

from hearsight.pitch import (CHORDS, LETTERS, MAJOR_THIRD, NATURAL, Interval, PitchClass, ScaleName, between, interval,
                            is_minor, semitones, up)
from hearsight.theory import NoteRole, chord_degree, degree_in, note_role

MAJOR: ScaleName = "major"
MINOR: ScaleName = "minor"   # natural minor, Aeolian

# The seven diatonic modes, from one formula (spec/lean/MusicSpec/Scale.lean; their chords and loops
# in hearsight/modes.py): spread SIZE notes as evenly as the clock allows, the note k scale steps
# above the home note being ⌊(12·k + b) / 7⌋ half steps above it, b from 0 (Locrian) to 6 (Lydian)
SIZE = 7  # notes in a mode
BRIGHTNESS: tuple[ScaleName, ...] = ("Locrian", "Phrygian", "minor", "Dorian", "Mixolydian", "major", "Lydian")


def step(k: int, brightness: int, clock: int = 12, size: int = SIZE) -> Interval:
    """The distance above the home note of the note `k` scale steps above it, `size` notes spread
    as evenly as a clock of `clock` notes allows: on 12 notes, the mode BRIGHTNESS[brightness]."""
    return Interval((clock * (k % size) + brightness) // size)


@cache
def steps(mode: ScaleName) -> tuple[Interval, ...]:
    """The mode's seven notes, as distances above its home note: (0, 2, 3, 5, 7, 9, 10) for Dorian."""
    return tuple(step(k, BRIGHTNESS.index(mode)) for k in range(SIZE))


MAJOR_SCALE = steps(MAJOR)


def major_on(tonic: PitchClass) -> set[PitchClass]:
    """The notes of the major scale on `tonic`, the notes of that key's signature: C D E F G A B on C."""
    return {up(tonic, i) for i in MAJOR_SCALE}


_MAJOR_ON_C = sorted(major_on(PitchClass(0)))
# The modes in the order of the major-scale note they start on: major, Dorian, Phrygian, Lydian,
# Mixolydian, minor, Locrian
DIATONIC: tuple[ScaleName, ...] = tuple(
    next(m for m in BRIGHTNESS if steps(m) == tuple(sorted(between(n, x) for x in _MAJOR_ON_C))) for n in _MAJOR_ON_C)
_MODE_COST: dict[ScaleName, float] = {"major": 0.0, "Dorian": 0.06, "Phrygian": 0.1, "Lydian": 0.1, "Mixolydian": 0.06,
                                      "minor": 0.0, "Locrian": 0.15}

# The symmetric scales (the Exquis app's scale files, exquis/scales): a chord that divides the octave evenly,
# with copies of it moved up or down. On 12 notes the augmented triad is three major thirds and the diminished
# seventh four minor thirds, so a scale made of their copies is itself again when moved up by that third (one of
# Messiaen's modes of limited transposition). On the Tonnetz layout each copy fills one line of pads: the scale is
# a strip of lines along a third axis. spec/lean/MusicSpec/Symmetric.lean states both and is compared with this
# table by scripts/spec_test.py (symmetric.tsv).
SymmetricName = Literal["augmented", "augmented inverse", "diminished (half-whole)", "diminished (whole-half)",
                        "Messiaen mode 3"]
AUGMENTED_TRIAD, DIMINISHED_SEVENTH = CHORDS["aug"], CHORDS["dim7"]
SAME, HALF_STEP, WHOLE_STEP = Interval(0), Interval(1), Interval(2)
# name: (the chord, the moves of its copies, the chord itself first)
SYMMETRIC: dict[SymmetricName, tuple[tuple[Interval, ...], tuple[Interval, ...]]] = {
    # two augmented triads a half step apart, the second below: C E G♯ and B E♭ G, so C E♭ E G A♭ B
    "augmented": (AUGMENTED_TRIAD, (SAME, interval(-HALF_STEP))),
    # the same two a half step apart, the second above: C E G♯ and D♭ F A, so C D♭ E F A♭ A (the mirror image)
    "augmented inverse": (AUGMENTED_TRIAD, (SAME, HALF_STEP)),
    # two diminished sevenths a half step apart: C E♭ G♭ A and D♭ E G B♭, a half step first
    "diminished (half-whole)": (DIMINISHED_SEVENTH, (SAME, HALF_STEP)),
    # two diminished sevenths a whole step apart: C E♭ G♭ A and D F A♭ B, a whole step first
    "diminished (whole-half)": (DIMINISHED_SEVENTH, (SAME, WHOLE_STEP)),
    # three of the four augmented triads, each a half step below the one before: C E G♯, B E♭ G and B♭ D G♭
    "Messiaen mode 3": (AUGMENTED_TRIAD, (SAME, interval(-HALF_STEP), interval(-WHOLE_STEP))),
}


def stacked(chord: Collection[Interval], moves: Iterable[Interval]) -> tuple[Interval, ...]:
    """The distances of a chord's notes and of its copies moved by each of `moves`, rising, each once: the
    augmented triad (0, 4, 8) with its copy a half step down (11) gives (0, 3, 4, 7, 8, 11)."""
    home = PitchClass(0)
    return tuple(sorted({between(home, up(up(home, move), tone)) for move in moves for tone in chord}))


def symmetric(name: SymmetricName) -> tuple[Interval, ...]:
    """A symmetric scale's notes above its home note (SYMMETRIC): (0, 3, 4, 7, 8, 11) for the augmented scale,
    (0, 2, 3, 4, 6, 7, 8, 10, 11) for Messiaen's mode 3."""
    return stacked(*SYMMETRIC[name])


def symmetric_named(tonic: PitchClass, notes: Collection[PitchClass]) -> SymmetricName | None:
    """The symmetric scale of SYMMETRIC that `notes` make above `tonic` (the tonic counted among them), or None: the
    notes of the P and L cycle from C (C E♭ E G A♭ B, hearsight/triads.py) are the augmented scale on C, E or A♭, those
    of the P and R cycle the half-whole diminished scale on the roots of its chords. Names a cycle's notes on the
    theory guide (hearsight/webui/theory.js, symmetricName)."""
    held = tuple(sorted({between(tonic, p) for p in notes} | {Interval(0)}))
    return next((name for name in SYMMETRIC if symmetric(name) == held), None)


# name: (intervals above the tonic, cost)
SCALES: dict[ScaleName, tuple[tuple[Interval, ...], float]] = {
    # the 7 diatonic modes
    **{mode: (steps(mode), _MODE_COST[mode]) for mode in DIATONIC},
    # minor keys as they are usually played: the leading tone added (and the raised 6th)
    "minor + leading tone": (semitones(0, 2, 3, 5, 7, 8, 10, 11), 0.04),
    "minor + raised 6th and 7th": (semitones(0, 2, 3, 5, 7, 8, 9, 10, 11), 0.1),
    "harmonic minor": (semitones(0, 2, 3, 5, 7, 8, 11), 0.05),
    "melodic minor": (semitones(0, 2, 3, 5, 7, 9, 11), 0.07),
    # modes of harmonic and melodic minor, and other 7-note scales heard in songs
    "Phrygian dominant": (semitones(0, 1, 4, 5, 7, 8, 10), 0.12),   # flamenco, Middle Eastern, metal
    "Lydian dominant": (semitones(0, 2, 4, 6, 7, 9, 10), 0.12),     # jazz, film, The Simpsons theme
    "Mixolydian ♭6": (semitones(0, 2, 4, 5, 7, 8, 10), 0.12),
    "Dorian ♯4": (semitones(0, 2, 3, 6, 7, 9, 10), 0.15),           # Ukrainian Dorian, klezmer
    "harmonic major": (semitones(0, 2, 4, 5, 7, 8, 11), 0.12),
    "double harmonic": (semitones(0, 1, 4, 5, 7, 8, 11), 0.15),     # Byzantine, Arabic maqam Hijaz Kar
    "Hungarian minor": (semitones(0, 2, 3, 6, 7, 8, 11), 0.15),
    "altered": (semitones(0, 1, 3, 4, 6, 8, 10), 0.2),
    "Locrian dominant": (semitones(0, 1, 4, 5, 6, 8, 10), 0.2),     # Locrian with a major 3rd
    # pentatonic and blues: chosen when the notes they leave out are really absent
    "major pentatonic": (semitones(0, 2, 4, 7, 9), 0.03),
    "minor pentatonic": (semitones(0, 3, 5, 7, 10), 0.03),
    "blues": (semitones(0, 3, 5, 6, 7, 10), 0.06),                  # minor pentatonic + ♭5
    "major blues": (semitones(0, 2, 3, 4, 7, 9), 0.08),              # major pentatonic + ♭3
    # symmetric scales
    "whole tone": (semitones(0, 2, 4, 6, 8, 10), 0.2),
    "diminished (half-whole)": (symmetric("diminished (half-whole)"), 0.2),
    "diminished (whole-half)": (symmetric("diminished (whole-half)"), 0.2),
}
FLOOR = 0.005        # a note below this share, once the noise is taken off, counts as not heard
# Sets that add a note to the natural minor are for songs that use both versions: they need both
# notes heard (G and G♯ for the leading tone)
BOTH_HEARD: dict[ScaleName, tuple[Interval, ...]] = {"minor + leading tone": semitones(10, 11),
                                                     "minor + raised 6th and 7th": semitones(8, 9, 10, 11)}
UNUSED = 0.04        # penalty per scale note not heard, after FULL_EVIDENCE_S of music
FULL_EVIDENCE_S = 60.0


def pcs(tonic: PitchClass, name: ScaleName) -> list[PitchClass]:
    return sorted(up(tonic, i) for i in SCALES[name][0])


def named(tonic: PitchClass, notes: Collection[PitchClass]) -> ScaleName | None:
    """The scale of SCALES made of `notes` above `tonic` (the tonic counted among them), or None: A B C D E F♯ G♯ on
    A is "melodic minor"; a set no scale here holds (the chromatic scale, one made up on the Exquis) has no name.
    Names the key read from the keyboard's own scale display (hearsight/webui/theory.js, scaleName)."""
    held = sorted({between(tonic, p) for p in notes} | {Interval(0)})
    return next((name for name, (intervals, _) in SCALES.items() if sorted(intervals) == held), None)


def own_scale(minor: bool) -> ScaleName:
    return MINOR if minor else MAJOR


def altered(tonic: PitchClass, name: ScaleName) -> list[PitchClass]:
    """Notes of the scale outside the plain major or natural minor on the same tonic (by the
    scale's third): G♯ in A minor + leading tone or A harmonic minor, F in E Phrygian dominant."""
    intervals = SCALES[name][0]
    base = SCALES[MINOR if is_minor(intervals) else MAJOR][0]
    return sorted(up(tonic, i) for i in intervals if i not in base)


MINOR_FAMILY: tuple[ScaleName, ...] = ("minor", "minor + leading tone", "minor + raised 6th and 7th", "harmonic minor",
                                      "melodic minor")


def shown(tonic: PitchClass, name: ScaleName, minor: bool) -> tuple[list[PitchClass], list[tuple[PitchClass, NoteRole]]]:
    """(the scale shown, its added notes) for scale `name` chosen on `tonic` in a key that is `minor` or major:
    in a minor key, a scale of MINOR_FAMILY is shown as the natural minor's seven notes, and the scale's other
    notes are added, each with its role over the tonic (theory.note_role, on 12 notes: 11 above the tonic the
    leading tone, 9 the raised 6th), rising from the tonic. A minor + leading tone: A B C D E F G and
    [(G♯, leading tone)]; A melodic minor: the same seven and [(F♯, raised 6th), (G♯, leading tone)]. Any other
    scale, or any scale in a major key, is shown as it is, nothing added. A copy of
    spec/lean/MusicSpec/Keys.lean (`shown`), compared by scripts/spec_test.py (shown.tsv)."""
    notes = pcs(tonic, name)
    if not minor or name not in MINOR_FAMILY:
        return notes, []
    scale = pcs(tonic, MINOR)
    added = sorted((p for p in notes if p not in scale), key=lambda p: between(tonic, p))
    return scale, [(p, note_role(p, tonic, (), tonic, True, scale)[0]) for p in added]


LEANS: tuple[ScaleName, ...] = ("harmonic minor", "melodic minor")   # the forms added notes may lean towards
LEAN_WORDS = {"harmonic minor": "leading tone", "melodic minor": "raised 6th and 7th"}   # what each form raises


def leans(tonic: PitchClass, added: list[tuple[PitchClass, NoteRole]]) -> ScaleName | None:
    """The form of minor the notes added beside a minor key's scale lean towards: harmonic minor when they are
    the ones harmonic minor adds (its leading tone: chosen as minor + leading tone or harmonic minor), melodic
    minor when they are melodic minor's (its raised 6th and leading tone: minor + raised 6th and 7th or melodic
    minor), None otherwise (nothing added, or another scale). Said beside the key, never its scale's name. A copy
    of spec/lean/MusicSpec/Keys.lean (`leans`), compared by scripts/spec_test.py (shown.tsv)."""
    notes = [p for p, _ in added]
    return next((form for form in LEANS if notes and [p for p, _ in shown(tonic, form, True)[1]] == notes), None)


def added_words(added: list[tuple[PitchClass, NoteRole]], form: ScaleName | None) -> str:
    """The words in brackets after the notes added beside a scale: with a form leant towards, what it raises and
    its name ("leading tone, as in harmonic minor", "raised 6th and 7th, as in melodic minor"), else the notes'
    roles. The page's copy is theory.js's addedWords (scripts/theory_js_test.py)."""
    if form is not None:
        return f"{LEAN_WORDS[form]}, as in {form}"
    return ", ".join(role for _, role in added)


OTHER_QUALITY = 0.1  # a minor-key scale for a major key, or major for a minor key, costs this more


def cost(name: ScaleName, minor: bool) -> float:
    if name == "major" and minor or name in MINOR_FAMILY and not minor:
        return SCALES[name][1] + OTHER_QUALITY
    return SCALES[name][1]


def score(share: npt.NDArray[np.float64], tonic: PitchClass, name: ScaleName, heard_s: float,
          minor: bool) -> np.float64:
    """How well scale `name` on `tonic` covers the note shares (array of 12, summing to 1), for
    a key that is `minor` or major."""
    notes = set(pcs(tonic, name))
    inside: np.float64 = sum(share[pc] for pc in notes)
    unused: np.int64 = sum(share[pc] < FLOOR for pc in notes)
    evidence = min(1.0, heard_s / FULL_EVIDENCE_S)
    return inside - (1 - inside) - UNUSED * evidence * unused - cost(name, minor)


def denoise(share: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """Shares with the transcription noise taken off: every pitch class gets some wrong notes
    (overtones, the model's errors), about as many as the 3 least heard ones."""
    noise = np.sort(share)[:3].mean()
    clean: npt.NDArray[np.float64] = np.clip(share - noise, 0, None)
    return clean / max(np.sum(clean), 1e-9)


def choose(share: npt.ArrayLike, tonic: PitchClass, minor: bool, heard_s: float) -> ScaleName:
    """The scale name on `tonic` that best fits the shares (the key's own scale on a tie)."""
    clean = denoise(np.asarray(share, dtype=float))
    names = [n for n in SCALES if all(clean[up(tonic, i)] >= FLOOR for i in BOTH_HEARD.get(n, ()))]
    return max(names, key=lambda name: (score(clean, tonic, name, heard_s, minor), name == own_scale(minor)))


def diatonic_parent(notes: Iterable[PitchClass], prefer: PitchClass) -> PitchClass:
    """Tonic of the major scale sharing the most notes with `notes` (prefer it on a tie)."""
    def overlap(p: PitchClass) -> int:
        return len(set(notes) & major_on(p))
    return max(map(PitchClass, range(12)), key=lambda p: (overlap(p), p == prefer))


# The degree a note outside the key signature is written as, by its interval above the tonic:
# the minor key's raised 7th is a 7th (F♯ in G minor, not G♭), borrowed notes are flat degrees
# (E♭, the ♭6, in G major, not D♯), the raised 4th leads to the 5th (C♯ in G minor). A half
# step above a major tonic is the raised tonic (C♯ in C major, from A7, the V of ii); above a
# minor tonic it is the ♭2 (A♭ in G minor, the Neapolitan)
DEGREE: dict[Interval, int] = {Interval(0): 1, Interval(1): 2, Interval(2): 2, Interval(3): 3, Interval(4): 3,
                               Interval(5): 4, Interval(6): 4, Interval(7): 5, Interval(8): 6, Interval(9): 6,
                               Interval(10): 7, Interval(11): 7}
DEGREE_MAJOR = {**DEGREE, Interval(1): 1}


def spell(notes: Collection[PitchClass], flats: bool, sharp_names: list[str], flat_names: list[str], tonic: PitchClass,
          parent: PitchClass) -> list[str]:
    """Names for the 12 pitch classes. Each note of the scale is written on the letter of its
    degree (theory.degree_in): the degree's number of letters up from the tonic's, counting the
    tonic's own as 1. A scale of seven notes is so written on seven letters, its k-th note up from
    the tonic being degree k (D♭, the 2nd of C double harmonic, not C♯; E♭, the 4th of B altered,
    not D♯). In a scale of another size a note takes its plain degree, and the note half an octave
    up is a flat 5th when the scale holds the perfect fourth: C D E F♯ A♭ B♭ (whole tone), C E♭ F
    G♭ G B♭ (blues), C D E♭ F G♭ A♭ A B (whole-half diminished); two notes may share a letter
    (G♭ and G in C blues, B♭ and B in C minor + leading tone). Every other note is named as
    before: the notes of the key signature (the major scale on `parent`, the 7-note set closest to
    the scale) are flats or sharps as it has them; the others are written as their degree above
    the tonic (DEGREE: F♯, the raised 7th, in G minor; B, the raised 3rd, in G minor; E♭, the ♭6,
    in G major). Where a rule needs C♭, F♭, E♯, B♯ or a double accidental, the next one applies,
    and in the end the simpler name stays (B rather than C♭ in A♭ major). The letter rule
    (`degree_name` on the degree's number) is a copy of spec/lean/MusicSpec/Keys.lean (`letterName`,
    `spellOnStep` for seven notes, `spellOnDegree` for other sizes), compared with it by
    scripts/spec_test.py on every set of notes holding the tonic, on every tonic; the names that
    follow it are Python only."""
    names = list(flat_names if flats else sharp_names)
    base, scale = names[tonic], set(notes)
    signature = major_on(parent)
    degrees = DEGREE_MAJOR if up(tonic, MAJOR_THIRD) in scale else DEGREE
    for pc in map(PitchClass, range(12)):
        on_letter = degree_name(pc, base, degree_in(pc, tonic, scale)[1]) if pc in scale else None
        if on_letter:
            names[pc] = on_letter
        elif pc not in signature:
            names[pc] = degree_name(pc, base, degrees[between(tonic, pc)]) or names[pc]
    return names


def root_names(root: PitchClass, quality: str, tonic: PitchClass, scale: Collection[PitchClass], names: list[str]) -> list[str]:
    """The key's `names` for a chord on `root`: its root on the letter of the chord's degree (theory.chord_degree), in C D♭7
    (♭II7) but C♯° (♯i°); the key's name where the letter would need C♭, F♭, E♯, B♯ or a double sign (`degree_name`)."""
    number = chord_degree(root, quality, tonic, scale)[1]
    return [degree_name(root, names[tonic], number) or name if pc == root else name for pc, name in enumerate(names)]


def degree_name(pc: PitchClass, base_name: str, degree: int) -> str | None:
    """Pitch class `pc` written as the `degree` (1–7) above the note named `base_name`: on the
    letter that many steps up, with ♭ or ♯. None where that needs C♭, F♭, E♯, B♯ or a double
    accidental."""
    letter = LETTERS[(LETTERS.index(base_name[0]) + degree - 1) % 7]
    diff = (pc - NATURAL[letter] + 6) % 12 - 6  # the nearer way to the letter's note, -5 to 6 half steps (12-note octave)
    if abs(diff) > 1:
        return None
    name = letter + {-1: "♭", 0: "", 1: "♯"}[diff]
    return None if name in ("C♭", "F♭", "E♯", "B♯") else name
