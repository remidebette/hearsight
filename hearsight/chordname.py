"""Chord names as people write them ('Am7', 'F#7sus4', 'B♭maj7/D', 'C6/9', 'G7?') and as chord models
label them ('A:min7', 'G:maj/3') read into their parts.

Two notations, one reader each (`read`, `read_label`); a note name alone is hearsight/pitch.py's
`note`. The model's labels are at the end of this text.

`read` serves every place that takes a written chord name: the charts, sheets and sections of a
song's chords.json (hearsight/reference.py, scripts/chart_eval.py, scripts/section_eval.py). A name is

  a root           a letter A to G, with # or b (♯ and ♭ are read too)
  a quality        what follows, as written: 'm7', 'sus4', 'maj7#11', '7sus4(9)', '6/9'
  a bass           after a slash: 'Dm7/C' (the slash of '6/9' belongs to the quality)
  a question mark  'G7?': a guess. The triad is meant, its sevenths and extensions are not scored

`read` returns None for what is not a chord name: 'N.C.', 'X', a lower-case root, a slash followed
by something that is not a note.

The quality is read in two ways, because two families of scores were built on them and must not
move. They agree on plain triads and sevenths and differ on the rest:

  kind, seventh             the generous reading (RefChord, the reference and its placing): any
                            spelling is brought to maj, min, dim, aug, sus or 5 and to its seventh
                            ('min', '-', 'M7', '7sus4', 'm(maj7)', '°' are understood; a quality
                            it does not know counts as major)
  scored_kind, extensions   the exact reading (chart and section scores): the quality must be one
                            that hearsight/harmony.py names (CHORDS, EXTENDED) or 'mmaj7', and
                            then gives maj, min, dim or aug and its colour tones; anything else is
                            'other', a chord whose root alone is scored. A sus2 or sus4 counts as
                            major here, as it does for the key

So 'Dsus4' is (sus, no seventh) to the first and a major chord to the second, 'D7sus4' is
(sus, 7) and 'other', 'Dmin7' is (min, 7) and 'other'. Bringing the two together changes scores:
each step is to be measured on the scorecard, one at a time.

`read_label` serves the labels of the chord models (BTC, SheetSage2) and of mir_eval, the notation
the rendered test songs are written in: 'C#:min7', 'G:maj/3', 'A:sus4(b7)', or a root alone for a
major chord; 'N' and 'X' are no chord. The quality is the model's word ('min7', 'hdim7'), and the
bass is a degree of the root's major scale ('3', 'b7'), not a note name. Three tables say what a
model's word is to us: LABEL_QUALITY (our name for it), LABEL_SHOWN (what is written after the
root) and LABEL_TONES (its notes above the root). 'minmaj7' and '7sus4' are shown and have notes,
but have no name of ours: hearsight/harmony.py has no such chord. LABEL_BUILT_ON gives the chord
of ours each is built on (a minor chord, a sus4), which is what it counts as for the key.

The names of the 12 notes written back (SPELLED), the degrees of the major scale (DEGREE_STEPS)
and the notes of a quality (LABEL_TONES) are facts of a 12-note octave.
"""

import re
from dataclasses import dataclass
from typing import Literal

from hearsight.harmony import CHORDS, EXTENDED, chord_kind, extensions_of
from hearsight.pitch import Interval, Kind, PitchClass, Quality, interval, note, semitones, up
from hearsight.scales import MAJOR_SCALE

SPELLED = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]  # a root or a bass, written back
_NAME = re.compile(r"([A-G][#b]?)(.*?)(?:/([A-G][#b]?))?(\??)")

# A chord model's word for a quality -> ours (the 13 that harmony.CHORDS names)
LABEL_QUALITY: dict[str, Quality] = {
    "maj": "", "min": "m", "7": "7", "maj7": "maj7", "min7": "m7", "dim": "dim", "aug": "aug", "sus2": "sus2",
    "sus4": "sus4", "maj6": "6", "min6": "m6", "dim7": "dim7", "hdim7": "m7♭5"}
# ... -> what is written after the root, and its notes above the root
LABEL_SHOWN: dict[str, str] = {**LABEL_QUALITY, "minmaj7": "m(maj7)", "7sus4": "7sus4"}
LABEL_TONES: dict[str, tuple[Interval, ...]] = {
    **{word: CHORDS[ours] for word, ours in LABEL_QUALITY.items()},
    "minmaj7": semitones(0, 3, 7, 11), "7sus4": semitones(0, 5, 7, 10)}
# The two words harmony.py has no chord for, by the chord of ours each is built on: what it counts as for the key
# and for the kind of its triad (a minor-major seventh is a minor chord; a 7sus4 counts as a sus4 does)
LABEL_BUILT_ON: dict[str, Quality] = {"minmaj7": "m", "7sus4": "sus4"}
# A bass written as a degree of the root's major scale: its distance above the root (9, 11, 13: the 2nd, 4th, 6th)
DEGREE_STEPS = {str(d): MAJOR_SCALE[(d - 1) % len(MAJOR_SCALE)] for d in (1, 2, 3, 4, 5, 6, 7, 9, 11, 13)}


@dataclass(frozen=True)
class ChordName:
    root: PitchClass
    quality: str  # what follows the root, as written, with # and b ('m7b5', '7sus4(9)', '6/9', 'maj' for Δ)
    bass: PitchClass | None  # the note after a slash
    guess: bool  # written with '?'

    @property
    def plain(self) -> str:
        """The quality without its brackets: 'm(maj7)' -> 'mmaj7'."""
        return self.quality.replace("(", "").replace(")", "")

    @property
    def text(self) -> str:
        """The name written back with the usual note names: 'A#m7/G#' -> 'Bbm7/Ab'."""
        return SPELLED[self.root] + self.plain + (f"/{SPELLED[self.bass]}" if self.bass is not None else "")

    @property
    def kind(self) -> str:
        """maj, min, dim, aug, sus or 5: the generous reading."""
        return _generous(self.plain)[0]

    @property
    def seventh(self) -> str:
        """'', '7', 'maj7', '6', 'dim7' or 'm7♭5': the generous reading (a 9, 11 or 13 holds its 7th)."""
        return _generous(self.plain)[1]

    @property
    def named(self) -> Quality | None:
        """The quality as hearsight/harmony.py names it, when it is exactly one of its chords."""
        q = self.quality.replace("#", "♯").replace("b", "♭")
        return q if q in CHORDS or q in EXTENDED else None

    @property
    def scored_kind(self) -> Kind | Literal["other"]:
        """maj, min, dim or aug when the quality is one harmony names (or 'mmaj7'), else 'other': the
        exact reading."""
        q = self.named
        if q is None:
            return "min" if self.quality == "mmaj7" else "other"
        return chord_kind(q) or ("aug" if q == "aug" else "other")

    @property
    def extensions(self) -> frozenset[Interval]:
        """The colour tones as distances above the root ({2} for a 9th, {9} for a 6th or a 13th), empty
        for a plain triad or seventh and for a quality harmony does not name: the exact reading."""
        q = self.named
        return frozenset(extensions_of(q)) if q is not None else frozenset()


def _generous(q: str) -> tuple[str, str]:
    """(kind, seventh) of a quality without brackets."""
    low = q.lower()
    if re.match(r"(m7b5|m7-5|ø|min7b5)", low):
        return "dim", "m7♭5"
    if re.match(r"(dim7|°7|o7)", low):
        return "dim", "dim7"
    if re.match(r"(dim|°|o$)", low):
        return "dim", ""
    if re.match(r"(aug|\+)", low):
        return "aug", "7" if "7" in low else ""
    if q.startswith(("m", "min", "-")) and not q.startswith(("maj", "M")):
        rest = re.sub(r"^(min|m|-)", "", q)
        return "min", ("maj7" if re.match(r"(maj|M|Δ)", rest) else "7" if re.match(r"(7|9|11|13)", rest)
                       else "6" if rest.startswith("6") else "")
    if q == "5":
        return "5", ""
    if "sus" in low or q in ("2", "4"):
        return "sus", "7" if re.search(r"(7|9|11|13)", low) and not low.startswith("maj") else ""
    return "maj", ("maj7" if re.match(r"(maj|M)(7|9|11|13)", q) or q in ("maj", "M") else
                   "7" if re.match(r"(7|9|11|13)", q) else "6" if q.startswith("6") else "")


def read(text: str) -> ChordName | None:
    """A written chord name -> its parts, or None when it is not one."""
    m = _NAME.fullmatch(text.strip().replace("♯", "#").replace("♭", "b").replace("Δ", "maj"))
    if not m:
        return None
    quality = m.group(2).strip()
    if "/" in quality.replace("6/9", ""):
        return None  # a slash that is neither the one of '6/9' nor in front of a bass note
    return ChordName(note(m.group(1)), quality, note(m.group(3)) if m.group(3) else None, bool(m.group(4)))


@dataclass(frozen=True)
class Label:
    root: PitchClass
    root_name: str  # the root as the label writes it ('C#')
    quality: str  # the model's word ('min7', 'sus4(b7)'); 'maj' when the label has none
    bass: str | None  # after the slash, as written: a degree of the root's major scale ('3', 'b7')

    @property
    def named(self) -> Quality | None:
        """Our name for the quality, when harmony.py has the chord."""
        return LABEL_QUALITY.get(self.quality)

    @property
    def bass_note(self) -> PitchClass | None:
        """The bass as a note: the degree above the root, lowered or raised by its flats and sharps; None
        without a bass or for a degree that is not one (DEGREE_STEPS)."""
        if self.bass is None or self.bass.lstrip("b#") not in DEGREE_STEPS:
            return None
        step = DEGREE_STEPS[self.bass.lstrip("b#")] + self.bass.count("#") - self.bass.count("b")
        return up(self.root, interval(step))


def read_label(label: str) -> Label | None:
    """A chord model's label ('C#:min7', 'G:maj/3', 'F') -> its parts, or None for no chord ('N', 'X', '')."""
    if not label or label in ("N", "X"):
        return None
    chord, _, bass = label.partition("/")
    root, _, quality = chord.partition(":")
    return Label(note(root), root, quality or "maj", bass or None)
