"""Catalogue data and core types for chord moves (re-exported by hearsight.moves).

Separated from hearsight/moves.py so the catalogue tables (QUALITY_TONES, CATALOGUE,
PROGRESSIONS, MINOR_FORMS, and wording constants) live apart from the matching and
analysis logic.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal, NamedTuple, get_args

from hearsight import theory
from hearsight.pitch import (MAJOR_THIRD, MINOR_THIRD, Interval, PitchClass,
                             between, semitones, up)

Family = Literal["major", "dominant", "minor", "half-diminished", "diminished", "augmented", "suspended"]
FAMILIES: tuple[Family, ...] = get_args(Family)
Level = Literal["tri", "sev", "col"]
LEVELS: tuple[Level, ...] = get_args(Level)

# On 12 notes: the qualities the catalogue needs that pitch.py has no chord for (pitch.CHORDS and EXTENDED stay as
# they are: other code names chords from them), as intervals above the root
QUALITY_TONES: dict[str, tuple[Interval, ...]] = {
    "7♭9": semitones(0, 4, 7, 10, 1), "7sus4": semitones(0, 5, 7, 10),
    theory.MINOR_MAJOR_SEVENTH: theory.MINOR_MAJOR_SEVENTH_TONES,
    "7♯5": semitones(0, 4, 8, 10),  # not in the catalogue: the dominant with a raised fifth, for the tendency tones
    "7♯9": semitones(0, 4, 7, 10, 3),  # not in the catalogue: charts write it; its ♯9 is no tendency tone here
    "7♭5": semitones(0, 4, 6, 10),  # not in the catalogue: charts write it (a tritone substitute, E9♭5); a dominant
    # Not in the catalogue, three more names charts write (so that such a chord has notes, not a family alone): the minor
    # chord with a major seventh and a ninth (minor); the major triad with an added eleventh (major); the eleventh chord's
    # full stack (a dominant). An eleventh chord is usually played without its third (Tagg, Everyday Tonality II, p. 238:
    # removing it is mandatory, the third clashing with the eleventh above it; p. 306: played as F/G or Dm7/G for G11;
    # Open Music Theory, "Altered and Extended Dominant Chords", p. 511: "the V11 chord replaces the third with an
    # eleventh"), and the reading rule 2 reads F/G and Dm7/G as G sus; the name's full stack holds the third
    "m(maj9)": semitones(0, 3, 7, 11, 2), "add11": semitones(0, 4, 7, 5), "11": semitones(0, 4, 7, 10, 2, 5)}
# The distances `family` reads (12-note octave): the thirds are pitch.py's
FLAT_FIFTH, FIFTH, SHARP_FIFTH, MINOR_SEVENTH = Interval(6), Interval(7), Interval(8), Interval(10)
HALF_STEPS = (Interval(1), Interval(11))  # a half step up, a half step down
WHOLE_STEP, FOURTH = Interval(2), Interval(5)  # the distances of the reading rule for slash chords (12-note octave)
HOME = PitchClass(0)  # the major home as a note: the degrees are then notes of C
# The 12 major keys, as a home is named (12-note octave)
KEYS: tuple[str, ...] = ("C", "D♭", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B")
# The letters above the root's that each interval of a chord takes (12-note octave): a ninth (2) and a ♭9 (1) one
# letter up, a third two, a sus4's fourth three, a fifth (♭5, ♯5 too) four, a sixth or thirteenth (9) five, a seventh
# six; nine half steps over a flat fifth with no other seventh is a diminished seventh (`letter_steps`)
LETTER_STEPS: tuple[int, ...] = (0, 1, 1, 2, 2, 3, 4, 4, 4, 5, 6, 6)
SIXTH, MAJOR_SEVENTH = Interval(9), Interval(11)
# A root move in words, by the distance up from one root to the next (12-note octave): the shorter way round
ROOT_WORDS: tuple[str, ...] = ("no move", "up a half step", "up a step", "up a 3rd", "up a 3rd", "up a 4th", "a tritone",
                               "down a 4th", "down a 3rd", "down a 3rd", "down a step", "down a half step")
# A step of the bass in a bass run, up (12-note octave): a half step or a whole step
STEPS = (HALF_STEPS[0], WHOLE_STEP)
# What a bass run says, up then down (`run_words`): not the names of the moves the bass walks down and the bass steps down
RUN_WORDS: tuple[str, str] = ("the bass line rises by step", "the bass line falls by step")
# The tendency tones (`tendencies`): their kinds, in the order a junction lists them, what one does at a junction, and
# the words of one that resolves, by kind (`tendency_words`)
TendencyKind = Literal["leading note", "seventh", "ninth", "fourth", "thirteenth", "raised fifth"]
TENDENCY_KINDS: tuple[TendencyKind, ...] = get_args(TendencyKind)
Outcome = Literal["resolves", "stays", "does not resolve"]
OUTCOMES: tuple[Outcome, ...] = get_args(Outcome)
TENDENCY_VERBS: dict[TendencyKind, str] = {"leading note": "rises to", "seventh": "falls to", "ninth": "falls to",
                                           "fourth": "falls to", "thirteenth": "leaps down to", "raised fifth": "rises to"}
ROOT, FLAT_NINTH = Interval(0), Interval(1)  # the ninth is WHOLE_STEP, the thirteenth SIXTH (12-note octave)
# The applied chords (`applied_by_chord`): their kinds, the first three tested in this order before the fourth, and their
# words, long (`applied_words`) and short (`applied_mark`, under a chord's numeral), each followed by the chord applied to
AppliedKind = Literal["applied dominant", "tritone substitute", "backdoor dominant", "applied ii"]
APPLIED_KINDS: tuple[AppliedKind, ...] = get_args(AppliedKind)
APPLIED_WORDS: dict[AppliedKind, str] = {
    "applied dominant": "the applied dominant of", "tritone substitute": "the tritone substitute of the dominant of",
    "backdoor dominant": "the backdoor dominant of", "applied ii": "the ii of"}
APPLIED_MARKS: dict[AppliedKind, str] = {"applied dominant": "V of", "tritone substitute": "tritone sub of V of",
                                         "backdoor dominant": "backdoor dominant of", "applied ii": "ii of"}
LEFT_WORDS = "Left without the applied chords"  # then the chords left (`chord_left_words`)
ACROSS_WORD = "across"  # then the chords between an applied chord and its target, when it is not the next


class Chord(NamedTuple):
    """A chord of a move: its root up from the major home, its quality, and its bass up from home (None: the root)."""
    root: Interval
    quality: str
    bass: Interval | None = None


class Point(NamedTuple):
    """A voice the ear follows: at `junction` (0 between chords 0 and 1), `start` moves a half step to `end`,
    both up from the major home."""
    junction: int
    start: Interval
    end: Interval


@dataclass(frozen=True)
class Move:
    id: str
    name: str
    jp: str  # the Japanese community's name, "" for none
    group: str
    say: str  # what it does, in one sentence
    tri: tuple[Chord, ...]  # with triads
    sev: tuple[Chord, ...]  # with sevenths
    col: tuple[Chord, ...]  # with colour notes
    points: tuple[Point, ...]
    exact: bool = False  # fits only the same notes, not the same family

    def at(self, level: Level) -> tuple[Chord, ...]:
        return {"tri": self.tri, "sev": self.sev, "col": self.col}[level]


class Progression(NamedTuple):
    name: str
    jp: str
    chords: tuple[Chord, ...]


def _c(root: int, quality: str = "", bass: int | None = None) -> Chord:
    return Chord(Interval(root), quality, None if bass is None else Interval(bass))


def _p(junction: int, start: int, end: int) -> Point:
    return Point(junction, Interval(start), Interval(end))


def _move(id: str, name: str, jp: str, group: str, say: str, roots: Sequence[tuple[int, int | None]],
          qualities: Sequence[tuple[str, str, str]], points: Sequence[Point], exact: bool = False) -> Move:
    """A move from its roots and basses (the same at the three levels) and each chord's three qualities."""
    levels = [tuple(_c(r, q[i], b) for (r, b), q in zip(roots, qualities, strict=True)) for i in range(3)]
    return Move(id, name, jp, group, say, levels[0], levels[1], levels[2], tuple(points), exact)


HOME_GROUP, SECONDARY, COLOUR, BASS_LINES, CHAINS = (
    "Coming home", "A dominant for another chord", "Colour on the spot", "Bass lines and passing chords", "Famous chains")
GROUPS: tuple[str, ...] = (HOME_GROUP, SECONDARY, COLOUR, BASS_LINES, CHAINS)
GROUP_JP: dict[str, str] = {SECONDARY: "セカンダリードミナント"}  # a note for the group: the moves have their own names

# The qualities of the most used chords at the three levels, by what the chord is: a major chord at rest (I, IV),
# a major chord that pulls (V, and every dominant for another chord), a minor chord (ii, vi)
MAJOR, DOMINANT, MINOR = ("", "maj7", "maj9"), ("", "7", "9"), ("m", "m7", "m9")
CATALOGUE: tuple[Move, ...] = (
    _move("resolution", "The resolution", "ドミナントモーション", HOME_GROUP,
          "The tense chord leans on home and falls into it: the ear hears “done”.",
          [(7, None), (0, None)], [DOMINANT, MAJOR], [_p(0, 11, 0)]),
    _move("two-five-one", "Two-five-one", "ツーファイブワン", HOME_GROUP,
          "One more strong step before home: two pulls in a row make the arrival feel earned.",
          [(2, None), (7, None), (0, None)], [MINOR, ("", "7", "13"), MAJOR], [_p(1, 11, 0)]),
    _move("amen", "The amen", "アーメン終止", HOME_GROUP, "Home from the other side: no leading note, a soft settling.",
          [(5, None), (0, None)], [MAJOR, MAJOR], [_p(0, 5, 4)]),
    _move("false-ending", "The false ending", "偽終止", HOME_GROUP,
          "The dominant promises home and lands next door, on its sad neighbour.",
          [(7, None), (9, None)], [DOMINANT, MINOR], [_p(0, 11, 0)]),
    Move("no-third", "Dominant with no third", "", HOME_GROUP,
         "The dominant without its leading note: a soft, open pull home instead of a sharp one.",
         (_c(5, "", 7), _c(0)), (_c(2, "m7", 7), _c(0, "maj7")), (_c(5, "maj7", 7), _c(0, "maj9")), ()),
    _move("sus-release", "Held, then let go", "サスフォー", HOME_GROUP,
          "The dominant holds back its third, then lets it fall into place.",
          [(7, None), (7, None)], [("sus4", "7sus4", "7sus4"), DOMINANT], [_p(0, 0, 11)]),
    _move("tritone-sub", "The tritone substitution", "裏コード", HOME_GROUP,
          "The dominant's stand-in from a tritone away: the same two tense notes, over a bass that slides a half step "
          "down into home.", [(1, None), (0, None)], [("7", "7", "9"), MAJOR], [_p(0, 1, 0)]),
    _move("back-door", "The back door", "", HOME_GROUP,
          "Home reached from a whole step below, through chords borrowed from minor: warm instead of sharp.",
          [(5, None), (10, None), (0, None)], [MINOR, DOMINANT, MAJOR], [_p(1, 5, 4)]),
    _move("aeolian-cadence", "The aeolian cadence", "", HOME_GROUP,
          "Two major chords borrowed from minor step up into a major home, its form with a Picardy third: a bright, "
          "heroic arrival.",
          [(8, None), (10, None), (0, None)], [("", "maj7", "maj7"), DOMINANT, MAJOR], [_p(1, 5, 4)]),
    _move("crying", "The crying turn", "泣きの進行", SECONDARY,
          "A major chord from outside the key, whose raised note climbs a half step into the minor chord: a sudden, "
          "tearful lift.", [(4, None), (9, None)], [("", "7", "7♭9"), MINOR], [_p(0, 8, 9)]),
    _move("two-five-vi", "Two-five into vi", "", SECONDARY,
          "The crying turn with its own run-up: the two-five-one of the minor key.",
          [(11, None), (4, None), (9, None)], [("dim", "m7♭5", "m7♭5"), ("", "7", "7♭9"), MINOR], [_p(1, 8, 9)]),
    _move("home-dominant", "Home turns dominant", "", SECONDARY,
          "Home takes a lowered seventh and turns restless: now it leans into IV.",
          [(0, None), (5, None)], [("7", "7", "9"), MAJOR], [_p(0, 10, 9)]),
    _move("two-five-iv", "Two-five into IV", "", SECONDARY,
          "Home borrows a seventh and becomes a dominant: the music tips forward into IV instead of resting.",
          [(7, None), (0, None), (5, None)], [MINOR, DOMINANT, MAJOR], [_p(1, 4, 5)]),
    _move("dominants-dominant", "The dominant's dominant", "ドッペルドミナント", SECONDARY,
          "A dominant aimed at the dominant: the pull home gets a pull of its own.",
          [(2, None), (7, None)], [DOMINANT, DOMINANT], [_p(0, 6, 7)]),
    _move("dominant-of-ii", "A dominant for ii", "", SECONDARY,
          "The vi chord turns major and pushes into ii: a lift where the ear expected calm.",
          [(9, None), (2, None)], [("", "7", "7♭9"), MINOR], [_p(0, 1, 2)]),
    _move("major-minor", "Major turns minor", "", COLOUR,
          "Same root, one note sinks a half step: bright turns soft without going anywhere.",
          [(2, None), (2, None)], [DOMINANT, MINOR], [_p(0, 6, 5)]),
    _move("minor-fourth", "The minor fourth", "サブドミナントマイナー", COLOUR,
          "IV darkens to minor; its lowered note sinks a half step into home: bittersweet.",
          [(5, None), (5, None), (0, None)], [MAJOR, ("m", "m6", "m6"), MAJOR], [_p(1, 8, 7)]),
    _move("cliche", "The line inside the chord", "クリシェ", COLOUR,
          "The chord stands still while one inner note walks down by half steps.",
          [(9, None)] * 4, [("m", "m", "m"), (theory.MINOR_MAJOR_SEVENTH, theory.MINOR_MAJOR_SEVENTH, theory.MINOR_MAJOR_SEVENTH),
                              ("m7", "m7", "m7"), ("m6", "m6", "m6")],
          [_p(0, 9, 8), _p(1, 8, 7), _p(2, 7, 6)], exact=True),
    _move("bass-walks", "The bass walks down", "オンコード", BASS_LINES,
          "The bass slides down the scale while the notes above barely move: one smooth singing line.",
          [(0, None), (7, 11), (9, None)], [MAJOR, DOMINANT, MINOR], [_p(0, 0, 11)]),
    _move("passing-dim", "The passing diminished", "パッシングディミニッシュ", BASS_LINES,
          "A tense chord squeezed between two neighbours: the bass climbs by half steps.",
          [(0, None), (1, None), (2, None)], [MAJOR, ("dim", "dim7", "dim7"), MINOR], [_p(0, 0, 1), _p(1, 1, 2)]),
    _move("slide-down", "The half-step slide", "", BASS_LINES,
          "The whole chord sinks by half steps: everything moves together, nothing resolves.",
          [(9, None), (8, None), (7, None)], [MINOR, MINOR, MINOR], [_p(0, 9, 8), _p(1, 8, 7)]),
    _move("two-of-us", "Just the Two of Us", "丸サ進行", CHAINS,
          "IV slips down a half step to a dominant that crowns the minor chord: smooth, wistful, urban.",
          [(5, None), (4, None), (9, None)], [MAJOR, ("", "7", "7♭9"), MINOR], [_p(0, 5, 4), _p(1, 8, 9)]),
    _move("royal-road", "The royal road", "王道進行", CHAINS,
          "Up a step, a drop that dodges home, then a fall of a fifth: J-pop's favourite four chords.",
          [(5, None), (7, None), (4, None), (9, None)], [MAJOR, DOMINANT, ("m", "m7", "m7"), MINOR], [_p(2, 11, 0)]),
    _move("komuro", "The Komuro progression", "小室進行", CHAINS,
          "Start sad, end home: the minor chord opens the door and the resolution closes it.",
          [(9, None), (5, None), (7, None), (0, None)], [MINOR, MAJOR, DOMINANT, MAJOR], [_p(2, 11, 0)]),
    _move("andalusian", "The Andalusian descent", "", CHAINS,
          "Four steps down the scale to a major chord that begs to climb back.",
          [(9, None), (7, None), (5, None), (4, None)], [MINOR, DOMINANT, MAJOR, ("", "7", "7♭9")], [_p(2, 5, 4), _p(2, 9, 8)]),
    _move("fifths-chain", "The chain of fifths", "", CHAINS,
          "Every root falls a fifth: three strong moves in a row, each chord the target of the last.",
          [(9, None), (2, None), (7, None), (0, None)], [MINOR, MINOR, ("", "7", "13"), MAJOR], [_p(2, 11, 0)]),
    # Added after the others, kept last so that the catalogue's earlier entries keep their places: the
    # first two chords of the bass walks down, found where the bass steps down and goes elsewhere
    _move("bass-step", "The bass steps down", "", BASS_LINES,
          "Home's bass slips a half step down under the dominant: the leading note sings in the bass, and a line "
          "begins, wherever it goes next.", [(0, None), (7, 11)], [MAJOR, DOMINANT], [_p(0, 0, 11)]),
)
BY_ID: dict[str, Move] = {m.id: m for m in CATALOGUE}

# Three long progressions, to be read move by move
PROGRESSIONS: tuple[Progression, ...] = (
    Progression("The Canon", "カノン進行", (_c(0), _c(7), _c(9, "m"), _c(4, "m"), _c(5), _c(0), _c(5), _c(7))),
    Progression("The Canon with two-fives", "", (_c(0), _c(7, "", 11), _c(4, "7", 8), _c(9, "m"), _c(7, "m7"),
                                                  _c(0, "7"), _c(5, "maj7"), _c(4, "m7"), _c(2, "m7"), _c(7))),
    # Made up for the applied chords (`applied_by_chord`): I → IV with a chain of them in front of IV (IV's ii-V, Gm7
    # C7 in C, with Gm7's own ii-V in front, its V the tritone substitute A♭7), and home again through iv7 and the
    # backdoor dominant
    Progression("Home and IV, with applied chords", "", (_c(0, "maj7"), _c(9, "m7"), _c(8, "7"), _c(7, "m7"), _c(0, "7"),
                                                         _c(5, "maj7"), _c(5, "m7"), _c(10, "7"), _c(0, "maj7"))),
    # Made up for a chord applied to a chord not next to it (`applied_across`), added after the others:
    # D7 prepared by its V, A7, then by its ii, Am7; G7 the same by D7 and Dm7. A7 and D7 are each applied across a ii
    Progression("Each dominant after its own V and ii", "", (_c(0, "maj7"), _c(9, "7"), _c(9, "m7"), _c(2, "7"),
                                                              _c(2, "m7"), _c(7, "7"), _c(0, "maj7"))),
)


# ---------- the minor home ----------

# The minor home as a distance up from the major home: a minor third below it (A for C, E♭ for G♭)
MINOR_HOME: Interval = between(up(HOME, MINOR_THIRD), HOME)


def _read_from(move: Move, home: Interval, like: Move, say: str = "") -> Move:
    """`move` read from the note `home` above the major home: its roots, basses and points as distances up from that
    note, under `like`'s id, name and group (and its sentence, unless `say` gives one). The crying turn III7 → vi read
    from vi is V7 → i."""
    def shift(d: Interval) -> Interval:
        return between(up(HOME, home), up(HOME, d))

    def chords(cs: tuple[Chord, ...]) -> tuple[Chord, ...]:
        return tuple(Chord(shift(c.root), c.quality, None if c.bass is None else shift(c.bass)) for c in cs)
    return Move(like.id, like.name, like.jp, like.group, say or like.say, chords(move.tri), chords(move.sev),
                chords(move.col), tuple(Point(p.junction, shift(p.start), shift(p.end)) for p in move.points), move.exact)


# Three moves of the catalogue in their minor form, written up from the minor home, under the names they have (in
# catalogue order). The resolution and the two-five-one are moves the catalogue has already, written from the major
# home: the crying turn and the two-five into vi, read from vi. The false ending's VI is a major chord, a half step
# above V; its colour level keeps the major seventh (as the aeolian cadence's ♭VI), its dominant the ♭9 of the minor key
MINOR_FORMS: tuple[Move, ...] = (
    _read_from(BY_ID["crying"], MINOR_HOME, BY_ID["resolution"]),
    _read_from(BY_ID["two-five-vi"], MINOR_HOME, BY_ID["two-five-one"]),
    _move("false-ending", BY_ID["false-ending"].name, BY_ID["false-ending"].jp, HOME_GROUP,
          "The dominant promises home and lands next door, a half step up, on the major chord of the sixth degree.",
          [(7, None), (8, None)], [("", "7", "7♭9"), ("", "maj7", "maj7")], [_p(0, 11, 0)]),
)
MINOR_BY_ID: dict[str, Move] = {m.id: m for m in MINOR_FORMS}
