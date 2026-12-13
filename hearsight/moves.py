"""Chord moves: short successions of chords that players have a name for, and a finder that labels them.

A chord move is two to four chords heard as one gesture: the resolution V → I, the two-five-one, the
"crying turn" III7 → vi, the minor fourth IV → iv → I. A long progression reads as a chain of them
(`find`), each junction between two chords labelled by the longest move that covers it (`by_junction`);
of two as long, the one that names more basses, the more precise: F/G → C is the dominant with no third,
F → C the amen.

  degrees    every root and bass is a distance up from the "major home": the tonic of the major scale
             the key's notes belong to. A minor key's major home is its relative major, a minor third
             above its tonic (`major_home`), so the minor two-five-one is viiø → III7 → vi and its
             home chord is vi
  levels     each move is written three times (LEVELS): with triads ("tri"), with sevenths ("sev"),
             and with colour notes ("col": 9ths, 13ths, a ♭9). A chord of a chart fits a move's
             chord when it fits it at one level at least
  family     what a chord does, from its notes above the root (`family`), tested in this order:
               a major third (4):  with a minor seventh (10) "dominant"; else with a sharp fifth (8)
                                   and no fifth (7) "augmented"; else "major"
               else a minor third (3): with a fifth (7) "minor"; else with a flat fifth (6) and a
                                   minor seventh "half-diminished", a flat fifth alone "diminished";
                                   else none
               else (no third):    with a fifth "suspended" (sus2, sus4, 7sus4, 5); else none
             so every set of notes gets one family or none (a bass alone, two notes a third apart
             with no fifth). C7♯9 holds both thirds and is a dominant; Caug7 too
  fits       a chart chord fits position k of a move when, at some level, the move's chord there has
             the same root and the same family, and the same bass when the move's chord names one (a
             move chord with no bass takes any bass: C/E fits I). A move marked `exact` (the line
             inside a held chord) needs the same set of notes instead of the same family: its chords
             differ by one note, not by family
  points     where the ear follows a voice: at a junction, a note of the chord before (a tone or its
             bass) moving a half step to a note of the chord after (the leading note of V rising
             into home). Every point of the catalogue holds at all three levels (`point_holds`)
  find       on a list of chords, successive equal chords (same root, notes and bass) count as one,
             a chord held; then every move that fits from each chord, by start, longest first (the
             move's own number of chords), then in catalogue order. `find_names` takes chord names as
             charts write them ("C7(b9)", "Ebm7/Ab", "Db(9)"), read by hearsight/chordname.py: the family
             comes from its generous reading (`name_family`), the notes from our tables when they hold
             the quality (needed only by an `exact` move). A name it cannot read breaks the chain there
             and is reported
  reading    three rules of reading a chart, not moves: each chord has its own reading (root, family,
             bass) and may have more (`readings`), and every move but an exact one fits a reading:
               1 a chord held while its colour changes is one chord (`held`): C7♯9 C7♭9 Fm7 is a
                 dominant on C going to F minor. An exact move still sees each chord
               2 a slash chord with no third is a suspended chord on its bass (`suspended_on_bass`):
                 F/G, Dm7/G, Dm7♭5/G read as G sus; a suspended chord fits where a move asks for a
                 dominant on its root, except next to the same root in the move (`_fits_reading`)
               3 a diminished chord leading up a half step is a dominant without its root
                 (`rootless_dominant`): E° → Fm reads as C7/E → Fm
             A move found may then cover more chords than it has (`Found.length`); a junction is
             labelled as before, by the longest move, then the one that names more basses
  longer     a move may begin with another's chords: the bass walks down (I → V/7 → vi) is the bass
             steps down (I → V/7) with the chord it goes on to. Both are found from the same chord, the
             longer first, and the longer labels the junctions it covers; where the bass steps down and
             goes elsewhere (C G/B E7), the two-chord move alone
  plain      a junction no move covers is not labelled, but it says what moves (`plain_move`,
             `plain_by_junction`): the root move in words with strong or weak ("up a 4th: strong",
             "down a 3rd: weak"), or, when the root stays, the bass ("the bass moves up a step"), the
             family ("minor turns dominant") or the colour ("the colour changes"). It is kept apart from
             the labels and never counted as one
  runs       a bass run is three chords or more in a row (held chords merged) whose basses, each chord's
             bass or else its root, each move a half step or a whole step the same way (`bass_runs`): C G/B
             Am, the bass C B A. Maximal runs only; a turn, a bass played twice or a leap ends one; no key is
             used. A description, not a move, never a label: a junction no move covers inside a run says it
             after its plain words ("down a 3rd: weak; the bass line falls by step, C B A", `run_words`). Not
             the moves the bass walks down and the bass steps down, which name chords (`bass_runs` says how
             the three relate)
  tendency   at every junction, moved by a move or not, the tendency tones of the chord before and what the chord after
             does with each (`tendencies`, `tendencies_by_junction`): the leading note (a dominant's major third, a
             diminished chord's root when it rises a half step) up a half step; a seventh, and a dominant's ninth, down
             a half or a whole step; a suspended fourth down to the third when the root stays; a dominant's thirteenth a
             third down onto the next root; a raised fifth up a half step. A dominant falling a half step is the tritone
             substitute: its seventh leads and its third is the seventh, so D♭7 → C says what G7 → C says. Each
             "resolves", "stays" or "does not resolve" ("the seventh B♭ falls to A", `tendency_words`,
             `chord_tendency_words`: each note named by its chord). A description from the notes of a chart, not of its
             voices: never a label, never counted, no move found changes; its words are kept apart from the plain words
  applied    for every chord (held chords merged), whether it is added in front of the chord right after it, and how
             (`applied_by_chord`, from the chords' readings): the applied dominant of the next (a dominant or a
             suspended chord a fifth above it; a plain major triad only when it holds a note outside the key, or is V
             going to I; never a maj7 chord), the tritone substitute of that dominant (a dominant a half step above),
             the backdoor dominant (♭VII7 → I), the applied ii (a minor or half-diminished chord a fifth above a
             dominant or a chord read so, or a half step above a tritone substitute). The chords left without them
             (`left_chords`): Cmaj7 Am7 D7 Gm7 C7 Fmaj7 leaves Cmaj7 Fmaj7. Words: "the applied dominant of F", "the ii
             of C7" (`applied_words`, `chord_applied_words`), "Left without the applied chords: Cmaj7 Fmaj7"
             (`chord_left_words`). One pass, each chord against the next; read across (`applied_across`), a chord
             the one pass leaves is tried against the chords the next one leads to, so D7 Dm7 G7 C reads D7 as V of
             G7, across Dm7 (its words "V of G7, across Dm7"; the guide's marks and line use this reading). Told that
             the key is minor, a minor chord on the minor home is never an applied ii (Am7 D7 in A minor is i → IV). A
             description: never a label, never counted, no move found changes
  minor      told that the key is minor (`minor=True` on every function that takes a chart; the home given
             is still the major home), the finder ALSO reads the chart from the minor home, a minor third
             below (`MINOR_HOME`: A for C), where three moves of the catalogue have a form of their own
             (`MINOR_FORMS`, under the names they have): the resolution V → i, the false ending V → VI, the
             two-five-one iiø → V → i. Side by side, C major and A minor:
               the resolution     G7 → Cmaj7          E7 → Am7
               the false ending   G7 → Am7            E7 → Fmaj7
               the two-five-one   Dm7 → G7 → Cmaj7    Bø7 → E7 → Am7
             Where a junction has both readings, the minor home's labels it (`MinorFound`): in A minor E7 → Am
             is the resolution, not the crying turn it is from C. Two of them are moves the catalogue has
             already, written from the major home: the minor resolution IS the crying turn (III7 → vi), the
             minor two-five-one IS the two-five into vi (viiø → III7 → vi), each read from vi; they are built
             from those moves, not copied. Their points are the major forms': the leading note rising a half
             step to home's root, which i and VI both hold (G♯ → A). Sources (Open Music Theory): "Introduction
             to Harmony, Cadences, and Phrase Endings" (V-i is the authentic cadence in minor, its V major for
             the leading note), "Puff Schemas" (E-Ami a V-i in A minor, V/vi-vi in C; E-F a V-VI, the deceptive
             resolution in A minor), "ii-V-I" and the glossary (iiø-V-i in minor, qualities ø7-7-mi7).
             With the key major (the default) nothing changes

What depends on there being 12 notes: the tables of chord qualities (pitch.CHORDS, pitch.EXTENDED and
QUALITY_TONES here), the distances of `family` (3, 4, 6, 7, 8, 10), the half step of a point, the strong
root moves (loop_shape.STRONG), the catalogue's degrees, the names of the 12 major keys (KEYS), the
letters of each interval (LETTER_STEPS), the root moves in words (ROOT_WORDS), the distances of the
reading rules (a whole step, a fourth, a major third, a half step), the steps of a bass run (STEPS), and the intervals
of each kind of tendency tone, the root moves that change them (a half step down, a half step up) and the steps it is
expected to take (`tendency_tones`, `_expected`), the root distances of the applied chords (a fifth, a half step, a
whole step: `_applied_test`, `_applied_ii`), the major scale a plain triad is measured against (`_outside_scale`) and V
of the home, and the qualities 7♭5, m(maj9), add11 and 11. What does
not: merging held chords, holding a chord through its colours, the order of the moves found, the junctions they
cover, which junctions are plain, how runs are cut from the junctions, the order of the outcomes of a tendency tone
(resolves, then stays), the minor home a minor third below the major home, the order of the applied chords' kinds, a
chord applied only to the chord right after it, reading a loop twice, the minor home chord left in a minor key, and
reading across: the chain a chord is tried along, a loop's n − 1 chords on.

  names      a chord is named in one of the 12 major keys (`spelled`): its root on the letter of its numeral's
             degree, its bass on its own degree's letter. Its other notes (`note_names`) sit on letters up
             from the root's by what each interval is (`letter_steps`): a third two letters up, a fifth four, a
             seventh six, a sixth or a thirteenth five, a ninth (♭9 too) one, a sus4's fourth three; nine half
             steps over a flat fifth with no other seventh is the seventh of a diminished seventh chord (B♭ in
             C♯°7). Where a letter would need C♭, F♭, E♯, B♯ or a double sign, the key's usual name of the note

The catalogue and its minor forms, `family`, `point_holds`, `fits`, the reading rules (`readings`, `held`,
`_fits_reading`), `find` (on notes, the key major or minor), the root moves, the bass runs (`step_down`,
`bass_runs`), the tendency tones (`tendency_tones`, `tendencies`, `tendencies_by_junction`) and the applied chords
(`applied_by_chord` with and without `loop`, `_applied_test`, `_triad_applies`, `_dominant_kind`, `_heads`,
`_applied_ii`, `left_chords`, the key told minor: `_home_left`; read across: `applied_across`, `_across`,
`_across_target`) are a copy of spec/lean/MusicSpec/Moves.lean, compared with it by scripts/spec_test.py.
The names (`numeral`,
`spelled`, `note_names`, `letter_steps`, the root moves in words `root_words`), the words of a plain junction
(`plain_move`, `plain_by_junction`), of a bass run (`run_words`), of a tendency tone (`tendency_words`,
`chord_tendency_words`) and of an applied chord (`applied_words`, `applied_mark`, `chord_applied_words`,
`chord_left_words`, the chords between: `_between`, `_across_words`), the
reading of chord names (`name_family`, `find_names`, `names_bass_runs`, `names_tendencies_by_junction`,
`names_applied_by_chord`, `names_applied_across`, with a name read by its family only), `common`, `leads` and the page's data (`as_json`) are
Python only.
The guide docs/moves.html draws the catalogue, and the minor forms in the relative minor of the key chosen, from
`as_json` and names its chords and notes with its own
copy of these rules, compared with them by scripts/guide_page_test.py. Limits: a move is found by its
roots and families alone, not by the rhythm or the bass line around it, and not in a key other than the
home given (major, or minor when told); a chord with no family fits nothing; in minor only the three moves
above have a form of their own, every other move is read from the major home as before.
"""

import json
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, NamedTuple, get_args

from hearsight import loop_shape, theory
from hearsight.chordname import ChordName, read
from hearsight.pitch import (CHORDS, EXTENDED, FLAT_NAMES, LETTERS, MAJOR_THIRD, MINOR_THIRD, NATURAL, SHARP_NAMES,
                            Interval, PitchClass, between, semitones, tones_of, up)
from hearsight.scales import MAJOR_SCALE, degree_name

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


# ---------- the facts of a chord and of a move ----------

def tones(quality: str) -> tuple[Interval, ...]:
    """Intervals above the root of a quality: pitch.py's chords, or QUALITY_TONES. ValueError for another text."""
    found = tones_of(quality) or QUALITY_TONES.get(quality)
    if found is None:
        raise ValueError(f"not a chord quality: {quality!r}")
    return found


def family(chord_tones: Collection[Interval]) -> Family | None:
    """What a chord does, from its intervals above the root, by the tests in the order of the module's text."""
    if MAJOR_THIRD in chord_tones:
        if MINOR_SEVENTH in chord_tones:
            return "dominant"
        return "augmented" if SHARP_FIFTH in chord_tones and FIFTH not in chord_tones else "major"
    if MINOR_THIRD in chord_tones:
        if FIFTH in chord_tones:
            return "minor"
        if FLAT_FIFTH in chord_tones:
            return "half-diminished" if MINOR_SEVENTH in chord_tones else "diminished"
        return None
    return "suspended" if FIFTH in chord_tones else None


def name_family(name: ChordName) -> Family | None:
    """The family of a chord name as charts write it, from chordname's generous reading (kind, seventh): a major
    or augmented chord with a minor seventh is a dominant, a diminished one with a minor seventh half-diminished,
    sus and 5 suspended. Agrees with `family` on every quality both know (scripts/theory_props_test.py)."""
    kind, seventh = name.kind, name.seventh
    if kind in ("maj", "aug"):
        return "dominant" if seventh == "7" else "major" if kind == "maj" else "augmented"
    if kind == "dim":
        return "half-diminished" if seventh == "m7♭5" else "diminished"
    by_kind: dict[str, Family] = {"min": "minor", "sus": "suspended", "5": "suspended"}
    return by_kind.get(kind)


def major_home(tonic: PitchClass, minor: bool) -> PitchClass:
    """The major home of a key: its tonic, or for a minor key its relative major, a minor third above (C for A minor)."""
    return up(tonic, MINOR_THIRD) if minor else tonic


def notes(home: PitchClass, chord: Chord) -> frozenset[PitchClass]:
    """The chord's notes, its bass with them, in the key whose major home is `home`."""
    root = up(home, chord.root)
    return frozenset({up(root, i) for i in tones(chord.quality)} | {bass_note(home, chord)})


def bass_note(home: PitchClass, chord: Chord) -> PitchClass:
    """The chord's lowest note: its bass, or its root."""
    return up(home, chord.root if chord.bass is None else chord.bass)


def root_moves(move: Move, level: Level) -> list[tuple[Interval, bool]]:
    """At each junction, the distance up from one root to the next and whether the move is strong (loop_shape)."""
    roots = [up(HOME, c.root) for c in move.at(level)]
    return [(between(a, b), loop_shape.strong(a, b)) for a, b in zip(roots, roots[1:])]


def common(a: Chord, b: Chord, home: PitchClass = HOME) -> frozenset[PitchClass]:
    """The notes the two chords share."""
    return notes(home, a) & notes(home, b)


def leads(a: Chord, b: Chord, home: PitchClass = HOME) -> list[tuple[PitchClass, PitchClass]]:
    """The half steps from chord a to chord b: (x, y) with x a note of a only, y a note of b only, a half step apart."""
    na, nb = notes(home, a), notes(home, b)
    return sorted((x, y) for x in na - nb for y in nb - na if between(x, y) in HALF_STEPS)


def point_holds(move: Move, level: Level, point: Point) -> bool:
    """Whether the point's start is a note of the chord before its junction, its end a note of the chord after,
    a half step away."""
    chords = move.at(level)
    if not 0 <= point.junction < len(chords) - 1:
        return False
    start, end = up(HOME, point.start), up(HOME, point.end)
    return (start in notes(HOME, chords[point.junction]) and end in notes(HOME, chords[point.junction + 1])
            and between(start, end) in HALF_STEPS)


# ---------- finding moves ----------

class Seen(NamedTuple):
    """A chord of a chart, up from the major home: what `fits` compares. `tones` None: not known (a name whose
    quality no table holds); `written`: the quality as written, to tell such names apart."""
    root: Interval
    family: Family | None
    tones: frozenset[Interval] | None
    bass: Interval  # the root when no bass is written
    written: str = ""


class Found(NamedTuple):
    """A move found: its id, its first chord and the number of chords it covers (held chords counted once: the
    move's own number, or more when it holds a chord through its colours, rule 1 of `readings`), and the indices in
    the list given of its first chord and one past its last."""
    move: str
    start: int
    length: int
    first: int
    end: int


class MinorFound(Found):
    """A move found read from the minor home, the key told minor: one of MINOR_FORMS, its id the catalogue's. The
    same fields as `Found`, and equal to a Found with them; `isinstance` tells the two readings apart."""
    __slots__ = ()


def _fits(move: Move, k: int, seen: Seen) -> bool:
    for level in LEVELS:
        chord = move.at(level)[k]
        if chord.root != seen.root or chord.bass is not None and chord.bass != seen.bass:
            continue
        if seen.tones == frozenset(tones(chord.quality)) if move.exact else seen.family == family(tones(chord.quality)):
            return True
    return False


def fits(move: Move, k: int, root: Interval, chord_tones: Collection[Interval], bass: Interval | None = None) -> bool:
    """Whether a chord (root and bass up from home, its intervals above the root) fits position k of the move."""
    return _fits(move, k, Seen(root, family(chord_tones), frozenset(chord_tones), root if bass is None else bass))


# The catalogue longest first, in catalogue order within a length (sorted keeps the order of equals). The bass walks
# down begins with the bass steps down's chords: found on one chord, the walk is listed first
_LONGEST_FIRST = sorted(CATALOGUE, key=lambda m: -len(m.tri))
_MINOR_LONGEST_FIRST = sorted(MINOR_FORMS, key=lambda m: -len(m.tri))  # the two-five-one, the resolution, the false ending


# ---------- reading a chart: three rules ----------
# Rules of reading the chords of a chart, on the finder's side: they add no move to the catalogue and change none.
# Each chord of a chart has its own reading and may have more; every move but an exact one fits a reading.

class Reading(NamedTuple):
    """One way to hear a chord of a chart, for every move but an exact one: its root, its family and its bass, up
    from the major home."""
    root: Interval
    family: Family
    bass: Interval


def _note(distance: Interval) -> PitchClass:
    return up(HOME, distance)


def suspended_on_bass(seen: Seen) -> Reading | None:
    """Rule 2, a slash chord that is a dominant with no third. A major chord over the note a whole step above its root
    (F/G: G under F, A, C, its seventh, ninth and fourth), or a minor seventh or half-diminished chord over the note
    a fourth above its root (Dm7/G, Dm7♭5/G), also reads as a suspended chord on its bass (G sus): it holds the
    fourth and the seventh of the bass and not its third (spec: `slash_holds_fourth_and_seventh`). With
    `_fits_reading` such a chord then fits where a move asks for a dominant on G: Dm7/G → C is a resolution.
    A reading of the chart, not a new move. Limits: a minor triad over its fourth (Dm/G holds no fourth of G) and a
    minor chord whose notes no table holds (a name we read only by family) keep their own reading; F/G holds no fifth
    of G, so its notes alone would have no family (`family` wants a fifth for a suspended chord)."""
    if seen.family is None:
        return None
    step = between(_note(seen.root), _note(seen.bass))
    seventh = seen.family == "half-diminished" or (seen.family == "minor" and seen.tones is not None
                                                   and MINOR_SEVENTH in seen.tones)
    if seen.family == "major" and step == WHOLE_STEP or seventh and step == FOURTH:
        return Reading(seen.bass, "suspended", seen.bass)
    return None


def rootless_dominant(seen: Seen, next_root: Interval | None) -> Reading | None:
    """Rule 3, a diminished chord is a dominant without its root. A diminished triad or seventh chord a half step under
    the root of the next chord of another root also reads as the dominant a major third below its own root, over the
    same bass: E° (E G B♭) is C7 without its C, E°7 (E G B♭ D♭) C7♭9 without it (spec: `diminished_is_rootless`),
    so E° → Fm reads as C7/E → Fm, the crying turn. Only when it leads up a half step: E° going to D, to E♭ or to
    nothing keeps its own reading. A reading of the chart, not a new move. Limits: the half-diminished chord (Eø,
    C9 without its root) is not read so; the passing diminished C → C♯° → Dm then also holds a dominant for ii
    (A7/C♯ → Dm), but the longer move still labels it."""
    if seen.family != "diminished" or next_root is None or between(_note(seen.root), _note(next_root)) != HALF_STEPS[0]:
        return None
    return Reading(between(_note(MAJOR_THIRD), _note(seen.root)), "dominant", seen.bass)


def readings(seen: Sequence[Seen | None]) -> list[tuple[Reading, ...]]:
    """Each chord's readings: its own (root, family, bass), then rule 2's and rule 3's when they apply; none for a
    chord with no family or a name not read. Rule 3's next chord is the first after it with another root; a name
    not read ends the search."""
    out: list[tuple[Reading, ...]] = []
    for i, s in enumerate(seen):
        if s is None or s.family is None:
            out.append(())
            continue
        after = next((t for t in seen[i + 1:] if t is None or t.root != s.root), None)
        others = (suspended_on_bass(s), rootless_dominant(s, None if after is None else after.root))
        out.append((Reading(s.root, s.family, s.bass),) + tuple(r for r in others if r is not None))
    return out


def held(reading: Reading, after: Sequence[tuple[Reading, ...]]) -> int:
    """Rule 1, a chord held while its colour changes is one chord: how many of the chords right after one heard as
    `reading` can be heard so too (the same root, family and bass), and so hold it. C7♯9 C7♭9 Fm7 is a dominant on C
    going to F minor: Just the Two of Us after D♭maj7. A move fits a reading, which all the chords held share: no
    colour is chosen, neither the last nor the union (a family fit sees none). Not for an exact move (the line inside
    the chord, Am Am(maj7) Am7 Am6: one root, family and bass, the colour change is the move); a change of family or
    of bass is no hold (D7 → Dm, G7sus4 → G7, C → C/E). A reading of the chart, not a new move. Limit: a hold is taken
    whole (greedy); no move of the catalogue needs it cut, as none has two chords of one root and family in a row."""
    n = 0
    while n < len(after) and reading in after[n]:
        n += 1
    return n


def _holds_root(chords: Sequence[Chord], k: int) -> bool:
    """Whether the move's chord k has a neighbour in the move on the same root (Held, then let go; Major turns minor)."""
    return any(0 <= j < len(chords) and chords[j].root == chords[k].root for j in (k - 1, k + 1))


def _fits_reading(move: Move, k: int, r: Reading) -> bool:
    """`_fits` on a reading, for a move that is not exact; and a suspended chord fits where the move asks for a
    dominant on its root (rule 2: G sus, F/G, Dm7/G in the place of G7), unless the move has the same root next to
    it, where the change of the third is the move (G7sus4 → G7, D7 → Dm)."""
    for level in LEVELS:
        chord = move.at(level)[k]
        if chord.root != r.root or chord.bass is not None and chord.bass != r.bass:
            continue
        want = family(tones(chord.quality))
        if r.family == want or (r.family == "suspended" and want == "dominant" and not _holds_root(move.at(level), k)):
            return True
    return False


def _run(move: Move, k: int, chords: Sequence[tuple[Reading, ...]], first: tuple[Reading, ...]) -> int | None:
    """The number of chords that chords k and after of the move cover, from the first of `chords` (heard by `first`,
    its readings left to try), or None when they do not fit: each chord by the first of its readings that fits and
    leads to a fit, with the chords that hold it (`held`)."""
    if k == len(move.tri):
        return 0
    if not chords:
        return None
    for r in first:
        if _fits_reading(move, k, r):
            a = held(r, chords[1:])
            rest = chords[1 + a:]
            after = _run(move, k + 1, rest, rest[0] if rest else ())
            if after is not None:
                return 1 + a + after
    return None


def _merge(seen: Sequence[Seen | None]) -> list[tuple[Seen | None, int, int]]:
    """Successive equal chords (same root, notes and bass) as one: (chord, first index, one past the last)."""
    merged: list[tuple[Seen | None, int, int]] = []
    for i, s in enumerate(seen):
        if merged and s is not None and merged[-1][0] == s:
            merged[-1] = (s, merged[-1][1], i + 1)
        else:
            merged.append((s, i, i + 1))
    return merged


def _scan(seen: Sequence[Seen | None], catalogue: Sequence[Move] = _LONGEST_FIRST,
          made: type[Found] = Found) -> tuple[list[Found], int]:
    """The moves of `catalogue` (longest first) found in chords read already, as `made`, and the number of chords once
    held chords are merged. None (a name not read) is a chord of its own that fits nothing. A move that is not exact
    is not looked for from a chord by a reading the chord before it has (it was found from there, holding this one)."""
    merged = _merge(seen)
    chords = [s for s, _, _ in merged]
    heard = readings(chords)
    found = []
    for start in range(len(merged)):
        fresh = tuple(r for r in heard[start] if start == 0 or r not in heard[start - 1])
        for move in catalogue:
            n = len(move.tri)
            span: int | None = None
            if move.exact:
                window = chords[start:start + n]
                if len(window) == n and all(s is not None and _fits(move, k, s) for k, s in enumerate(window)):
                    span = n
            else:
                span = _run(move, 0, heard[start:], fresh)
            if span is not None:
                found.append(made(move.id, start, span, merged[start][1], merged[start + span - 1][2]))
    return found, len(merged)


def _from_minor_home(s: Seen) -> Seen:
    """A chord of a chart as distances up from the minor home in place of the major home (E up 4 from C is up 7 from
    A): its family, notes and writing kept."""
    def shift(d: Interval) -> Interval:
        return between(_note(MINOR_HOME), _note(d))
    return Seen(shift(s.root), s.family, s.tones, shift(s.bass), s.written)


def _scan_key(seen: Sequence[Seen | None], minor: bool) -> tuple[list[Found], int]:
    """`_scan`, and in a minor key also the minor forms found from the minor home (`MinorFound`): by start, the minor
    forms first at a start (longest first, then in catalogue order), then the catalogue's as `_scan` gives them. The
    reading rules read the chart the same from either home: they look at distances between its notes only."""
    found, n = _scan(seen)
    if not minor:
        return found, n
    from_minor, _ = _scan([None if s is None else _from_minor_home(s) for s in seen], _MINOR_LONGEST_FIRST, MinorFound)
    return sorted(from_minor + found, key=lambda f: f.start), n  # sorted keeps the order of equals


ChartChord = tuple[PitchClass, str | Collection[Interval], PitchClass | None]


def _seen(home: PitchClass, chord: ChartChord) -> Seen:
    root, quality, bass = chord
    t = tones(quality) if isinstance(quality, str) else quality
    up_root = between(home, root)
    return Seen(up_root, family(t), frozenset(t), up_root if bass is None else between(home, bass))


def find(chords: Sequence[ChartChord], home: PitchClass, minor: bool = False) -> list[Found]:
    """Every move that fits the chords (root, quality or intervals above the root, bass or None), read in the key
    whose major home is `home`: by start, longest first, then in catalogue order. With `minor`, also the minor forms
    found from the minor home (`MinorFound`), first at their start: in A minor (home C) E7 Am finds the resolution
    (from A) and the crying turn (from C), where in C major it finds the crying turn alone."""
    return _scan_key([_seen(home, c) for c in chords], minor)[0]


def _junctions(found: Sequence[Found], n: int) -> list[list[Found]]:
    """For each junction of n chords, the moves that cover it: those found from the minor home first (where a
    junction has both readings, the minor home's labels it), then longest first (the move's own number of chords,
    not the chords it holds), then the one that names more basses (it fits fewer chords: the more precise label), then
    in catalogue order."""
    def key(f: Found) -> tuple[bool, int, int, int]:
        minor = isinstance(f, MinorFound)
        move = (MINOR_BY_ID if minor else BY_ID)[f.move]
        return (not minor, -len(move.tri), -sum(c.bass is not None for c in move.tri), _ORDER[f.move])
    return [sorted((f for f in found if f.start <= j < f.start + f.length - 1), key=key) for j in range(n - 1)]


_ORDER = {m.id: i for i, m in enumerate(CATALOGUE)}  # a minor form's place is its move's


def by_junction(chords: Sequence[ChartChord], home: PitchClass, minor: bool = False) -> list[list[Found]]:
    """For each junction of the chords (held chords merged), the moves found that cover it, the label first; with
    `minor`, the minor home's before the major home's."""
    return _junctions(*_scan_key([_seen(home, c) for c in chords], minor))


def name_tones(name: ChordName) -> frozenset[Interval] | None:
    """The intervals of a chord name's quality when our tables hold it ('7(b9)' is 7♭9, 'm(maj7)'; a capital M before
    a number is 'maj': 'M7' is maj7, 'M9' maj9), else None."""
    q = name.quality.replace("#", "♯").replace("b", "♭")
    plain = q.replace("(", "").replace(")", "")
    capital = "maj" + plain[1:] if plain[:1] == "M" and plain[1:2].isdigit() else plain
    for text in (q, plain, capital):
        try:
            return frozenset(tones(text))
        except ValueError:
            pass
    return None


# The qualities a chord typed by name can have: every quality `tones` knows that has a family (not the bass alone)
NAMED_QUALITIES: tuple[str, ...] = tuple(q for q in dict.fromkeys([*CHORDS, *EXTENDED, *QUALITY_TONES])
                                         if family(tones(q)) is not None)
# Spellings charts use for a quality our tables write otherwise: the whole text after the root (brackets kept) ...
QUALITY_SPELLINGS: dict[str, str] = {
    "maj": "", "M": "", "Ma": "", "Maj": "", "min": "m", "mi": "m", "-": "m", "ø": "m7♭5", "ø7": "m7♭5",
    "°": "dim", "o": "dim", "°7": "dim7", "o7": "dim7", "+": "aug", "+5": "aug", "sus": "sus4",
    "+7": "7♯5", "aug7": "7♯5", "7+": "7♯5", "7+5": "7♯5", "7aug": "7♯5", "7-5": "7♭5", "-7♭5": "m7♭5",
    "min7♭5": "m7♭5", "mi7♭5": "m7♭5", "m7-5": "m7♭5", "mM7": "m(maj7)", "mmaj7": "m(maj7)", "-maj7": "m(maj7)",
    "minmaj7": "m(maj7)", "mΔ7": "m(maj7)", "-Δ7": "m(maj7)", "7sus": "7sus4", "2": "sus2", "4": "sus4",
    "69": "6/9", "6(9)": "6/9", "add2": "add9", "m(add9)": "madd9", "-add9": "madd9", "minadd9": "madd9"}
# ... and the start of it: 'Maj7', 'Ma9', 'min7', 'mi9', '-7', '-9' (the rest as our tables write it). Words, not a
# fact of 12 notes
QUALITY_PREFIXES: tuple[tuple[str, str], ...] = (("Maj", "maj"), ("Ma", "maj"), ("min", "m"), ("mi", "m"), ("-", "m"))


def name_quality(name: ChordName) -> str | None:
    """The quality of a chord name as our tables write it (one of NAMED_QUALITIES), or None when it is none of them:
    the quality as written ('m7b5' is m7♭5, '7(b9)' 7♭9), a spelling charts use (QUALITY_SPELLINGS: 'min', '-',
    'ø', '°', '+', 'sus'; 'Δ' is read as 'maj' by chordname.read), its start written otherwise (QUALITY_PREFIXES:
    'Maj7', '-7'), or a capital M before a number ('M7' is maj7, as `name_tones` reads it). A name is never guessed:
    'Cxyz' and 'C7alt' give None."""
    q = name.quality.replace("#", "♯").replace("b", "♭")
    found: list[str | None] = []
    for text in (q, q.replace("(", "").replace(")", "")):
        found += [text, QUALITY_SPELLINGS.get(text)]
        found += [to + text[len(p):] for p, to in QUALITY_PREFIXES if text.startswith(p)]
        found += ["maj" + text[1:]] if text[:1] == "M" and text[1:2].isdigit() else []
    return next((t for t in found if t is not None and t in NAMED_QUALITIES), None)


def _seen_name(home: PitchClass, text: str) -> Seen | None:
    name = read(text)
    if name is None:
        return None
    root = between(home, name.root)
    return Seen(root, name_family(name), name_tones(name), root if name.bass is None else between(home, name.bass),
                name.plain)


def find_names(names: Sequence[str], home: PitchClass, minor: bool = False) -> tuple[list[Found], list[int]]:
    """`find` on chord names as charts write them ('C7(b9)', 'Ebm7/Ab'), and the indices of the names that could not
    be read ('N.C.'): each breaks the chain where it stands."""
    seen = [_seen_name(home, n) for n in names]
    return _scan_key(seen, minor)[0], [i for i, s in enumerate(seen) if s is None]


def names_by_junction(names: Sequence[str], home: PitchClass,
                      minor: bool = False) -> tuple[list[list[Found]], list[int]]:
    """`by_junction` on chord names, and the indices of the names that could not be read."""
    seen = [_seen_name(home, n) for n in names]
    return _junctions(*_scan_key(seen, minor)), [i for i, s in enumerate(seen) if s is None]


# ---------- a junction no move covers ----------

def plain_move(a: Seen, b: Seen) -> str:
    """What moves at a junction no move covers, in words: the root move and whether it is strong (loop_shape.strong),
    'up a 4th: strong', 'down a 3rd: weak'; when the root stays, the bass ('the bass moves up a step'), else the family
    ('minor turns dominant'), else 'the colour changes'. In C: Dm7 → F 'up a 3rd: weak', F → F/G 'the bass moves up a
    step', Cm → C7 'minor turns dominant', Fmaj7 → F6 'the colour changes'. Not a move: it names no gesture, and a
    junction that has only this is not labelled. Limit: each chord by its own root, not by the readings of the rules
    (C7 → E°, heard as C7 → C7/E, says 'up a 3rd: weak')."""
    if a.root != b.root:
        strength = "strong" if loop_shape.strong(_note(a.root), _note(b.root)) else "weak"
        return f"{root_words(between(_note(a.root), _note(b.root)))}: {strength}"
    if a.bass != b.bass:
        return "the bass moves " + root_words(between(_note(a.bass), _note(b.bass)))
    if a.family != b.family:
        return f"{a.family or 'no family'} turns {b.family or 'no family'}"
    return "the colour changes"


def _plain(seen: Sequence[Seen | None], minor: bool = False, home: PitchClass | None = None) -> list[str | None]:
    """For each junction of the chords once merged, `plain_move` where no move covers it (from either home when
    `minor`), None where one does or where a chord is a name not read; with `home` (the key's major home, to name
    notes), a junction inside a bass run adds the run's words after a '; ' (`run_words`)."""
    found, _ = _scan_key(seen, minor)
    chords = [s for s, _, _ in _merge(seen)]
    covered = {j for f in found for j in range(f.start, f.start + f.length - 1)}
    words = [None if j in covered or a is None or b is None else plain_move(a, b)
             for j, (a, b) in enumerate(zip(chords, chords[1:]))]
    if home is not None:
        for run in _bass_runs(seen):
            for j in range(run.start, run.start + run.length - 1):
                if words[j] is not None:
                    words[j] = f"{words[j]}; {run_words(run, home)}"
    return words


def plain_by_junction(chords: Sequence[ChartChord], home: PitchClass, minor: bool = False,
                      runs: bool = True) -> list[str | None]:
    """For each junction of the chords (held chords merged, as `by_junction`), what moves where no move covers it
    (`plain_move`), None where a move does: apart from the labels, never one. Inside a bass run (`bass_runs`) the
    words go on to say the bass line moving by step, with its notes named in the key of `home`: in C, Fmaj7 Em7 Dm7
    G says 'down a half step: strong; the bass line falls by step, F E D', then 'down a step: strong; the bass line
    falls by step, F E D', then 'up a 4th: strong'; `runs=False` leaves that out. The root words are the same from
    either home (a root move), the run's in any case; only which junctions a move covers depends on `minor`."""
    return _plain([_seen(home, c) for c in chords], minor, home if runs else None)


def names_plain_by_junction(names: Sequence[str], home: PitchClass, minor: bool = False,
                            runs: bool = True) -> list[str | None]:
    """`plain_by_junction` on chord names; a junction next to a name not read says nothing (None)."""
    return _plain([_seen_name(home, n) for n in names], minor, home if runs else None)


# ---------- a bass line that moves by step ----------

class BassRun(NamedTuple):
    """A bass run (`bass_runs`): `length` chords from chord `start` of the chords once merged, whose basses each move a
    step `down` (else up); `notes` those basses, up from the major home; `first` and `end` the indices in the list
    given of its first chord and one past its last, as `Found`'s."""
    start: int
    length: int
    down: bool
    notes: tuple[Interval, ...]
    first: int
    end: int


def step_down(a: Interval, b: Interval) -> bool | None:
    """The way the bass moves from a to b (distances up from home): False up a half step or a whole step, True down
    by one, None otherwise (the same note, a leap)."""
    if between(_note(a), _note(b)) in STEPS:
        return False
    return True if between(_note(b), _note(a)) in STEPS else None


def _same_way(down: bool, ways: Sequence[bool | None]) -> int:
    """How many junctions in a row, from the first, step the way `down`."""
    n = 0
    while n < len(ways) and ways[n] is down:
        n += 1
    return n


def _bass_runs(seen: Sequence[Seen | None]) -> list[BassRun]:
    """The bass runs of chords read already, on the chords once merged; a name not read (None) breaks a run."""
    merged = _merge(seen)
    chords = [s for s, _, _ in merged]
    ways = [None if a is None or b is None else step_down(a.bass, b.bass) for a, b in zip(chords, chords[1:])]
    runs = []
    for k, way in enumerate(ways):
        n = 0 if way is None else _same_way(way, ways[k:])
        if way is not None and (k == 0 or ways[k - 1] is not way) and n >= 2:
            notes = tuple(s.bass for s in chords[k:k + n + 1] if s is not None)
            runs.append(BassRun(k, n + 1, way, notes, merged[k][1], merged[k + n][2]))
    return runs


def bass_runs(chords: Sequence[ChartChord], home: PitchClass) -> list[BassRun]:
    """The chart's bass lines that move by step: three chords or more in a row (held chords merged, as `find` merges
    them) whose bass notes, each chord's bass when it names one, else its root, each move a half step or a whole step
    the same way. Only maximal runs, in order. In C, C G/B Am is a run down, the bass C B A, and so is C E7/B Am;
    C D Em runs up by whole steps, C C♯° Dm by half steps, C C/B Am down with the line in the bass only.
    Limits, chosen: a change of direction ends a run (C G/B C has none; C Dm Em Dm C has two, up then down, the
    turning chord E ending one and beginning the next: two runs share no junction); a bass played twice ends it (C
    G/B G7/B Am has none: rule 1 holds G through its colours, but its bass B is played twice); a leap ends it (C G/B G
    Am); two chords are no run; no key is used, so a run may leave the scale (C C♯° Dm).
    A description, not a move: it is never a label, never counted as one, and changes no move found. The words it
    gives (`plain_by_junction`) say "the bass line falls by step" or "rises by step", never "walks" or "steps down",
    so as not to be taken for two moves of the catalogue: the bass walks down (I → V/7 → vi) and the bass steps down
    (I → V/7) name chords, with the half step home's root falls by into the leading note; a run names no chord, and
    their bass lines are runs or the start of one (C G/B Am is the walk and a run; where the walk is found its
    junctions are labelled, and the run's words, which go only where no move covers a junction, do not show).
    The spec: `bassRuns` in spec/lean/MusicSpec/Moves.lean, its theorems for every chart."""
    return _bass_runs([_seen(home, c) for c in chords])


def names_bass_runs(names: Sequence[str], home: PitchClass) -> list[BassRun]:
    """`bass_runs` on chord names as charts write them ('C', 'G/B', 'Am'); a name not read breaks a run there."""
    return _bass_runs([_seen_name(home, n) for n in names])


def run_words(run: BassRun, home: PitchClass) -> str:
    """What a bass run says in the key whose major home is `home`, its notes by the key's usual names (`_usual`; a
    chart gives notes, not spellings): 'the bass line falls by step, C B A', 'the bass line rises by step, F G A'."""
    return _run_words(run, home, _usual(KEYS[home]))


def _run_words(run: BassRun, home: PitchClass, names: Sequence[str]) -> str:
    return f"{RUN_WORDS[run.down]}, {' '.join(names[up(home, d)] for d in run.notes)}"


# ---------- tendency tones ----------

class Tendency(NamedTuple):
    """A tendency tone at a junction (`tendencies`): its kind, the note as a distance up from the major home, what the
    next chord does with it, and the note it goes to there (the note it resolves to, itself when it stays; None when
    it does not resolve)."""
    kind: TendencyKind
    note: Interval
    outcome: Outcome
    to: Interval | None


def _plus(d: Interval, i: Interval) -> Interval:
    """The note `i` above the note `d`, both distances up from the major home."""
    return between(HOME, up(_note(d), i))


def _minus(d: Interval, i: Interval) -> Interval:
    """The note `i` below the note `d`."""
    return between(_note(i), _note(d))


def tendency_tones(chord_tones: Collection[Interval], to_root: Interval | None) -> list[tuple[TendencyKind, Interval]]:
    """The tendency tones of a chord, from its intervals above the root and the distance up from its root to the next
    chord's root (`to_root`, None when no chord follows): (kind, interval), each kind once at most but the seventh and
    the ninth, in the order of TENDENCY_KINDS, then up. By `family`:
      leading note  the major third (4) of a dominant; the minor seventh (10) of a dominant whose root is a half step
                    above the next root, read as the tritone substitute of the dominant a tritone away (D♭7 → C: its
                    C♭, written B, is G7's leading note); the root of a diminished chord whose root is a half step
                    below the next root (vii°, applied vii°: the same condition as `rootless_dominant`)
      seventh       a minor or major seventh (10, 11) of any chord, but the substitute's minor seventh; the substitute's
                    major third (4: D♭7's F, G7's seventh); in a diminished chord with neither seventh, the 9 above the
                    root (the diminished seventh, B♭ in C♯°7: as `letter_steps` names it)
      ninth         on a dominant, a ninth or ♭9 (2, 1)
      fourth        on a suspended chord, the fourth (5)
      thirteenth    on a dominant, the 9 above the root (G13's E)
      raised fifth  on a dominant or augmented chord with no fifth, the 8 above the root (G7♯5's D♯; with a fifth
                    beside it, the 8 is a ♭13, not read)
    each kept only when the chord holds it (the spec: `tendencyTones`). A substitute's ninth, thirteenth and raised fifth
    are read as a dominant's."""
    t = frozenset(chord_tones)
    fam = family(t)
    dominant, diminished = fam == "dominant", fam == "diminished"
    substitute = dominant and to_root == HALF_STEPS[1]
    leads = diminished and to_root == HALF_STEPS[0]
    candidates: list[tuple[TendencyKind, Interval, bool]] = [
        ("leading note", MAJOR_THIRD, dominant and not substitute), ("leading note", MINOR_SEVENTH, substitute),
        ("leading note", ROOT, leads),
        ("seventh", MAJOR_THIRD, substitute), ("seventh", MINOR_SEVENTH, not substitute),
        ("seventh", MAJOR_SEVENTH, True),
        ("seventh", SIXTH, diminished and MINOR_SEVENTH not in t and MAJOR_SEVENTH not in t),
        ("ninth", FLAT_NINTH, dominant), ("ninth", WHOLE_STEP, dominant),
        ("fourth", FOURTH, fam == "suspended"), ("thirteenth", SIXTH, dominant),
        ("raised fifth", SHARP_FIFTH, fam in ("dominant", "augmented") and FIFTH not in t)]
    return [(kind, i) for kind, i, when in candidates if when and i in t]


def _expected(kind: TendencyKind, root: Interval, i: Interval, after: Seen) -> list[Interval]:
    """Where the tendency tone `i` above `root` is expected to go in the chord after, the likeliest first (up from home):
    the leading note and a raised fifth up a half step; a seventh and a ninth down a half step, else a whole step; a
    suspended fourth, when the root stays, down to the next chord's third (a half step to a major third, a whole step to
    a minor one), and nowhere when the root moves (it is then the dominant's eleventh, which stays); a thirteenth a
    third down, a leap of 3 or 4 half steps, onto the next chord's root."""
    x = _plus(root, i)
    if kind in ("leading note", "raised fifth"):
        return [_plus(x, HALF_STEPS[0])]
    if kind in ("seventh", "ninth"):
        return [_minus(x, HALF_STEPS[0]), _minus(x, WHOLE_STEP)]
    if kind == "fourth":
        has = after.tones or frozenset()
        return [_plus(after.root, third) for third in (MAJOR_THIRD, MINOR_THIRD) if after.root == root and third in has]
    return [after.root] if between(_note(after.root), _note(x)) in (MINOR_THIRD, MAJOR_THIRD) else []


def tendencies(before: Seen, after: Seen) -> list[Tendency]:
    """At a junction of a chart, the tendency tones of the chord before (`tendency_tones`, in that order) and what the
    chord after does with each, tested in this order: "resolves" when a note it is expected to go to (`_expected`, the
    likeliest first: a half step before a whole step) is a note of the chord after (its tones or its bass), "stays"
    when the note itself is one, else "does not resolve". Resolving is tested first on purpose: G7 → Cmaj7 says the
    leading note B rises to C, as the resolution's point does, though Cmaj7 holds B too. Nothing when either chord's
    notes are not known (a name whose quality no table holds). Each chord by its own root and notes, not by the readings
    of the rules (F/G is an F chord). The spec: `tendencies` in spec/lean/MusicSpec/Moves.lean.

    A description, like the plain words and the bass runs: never a label, never counted as a move, changing no move
    found. Sources (Open Music Theory, version 2): the active notes of V7 and their tendencies, the leading note up to
    the tonic, the chordal seventh down to the third ("Strengthening Endings with V7", pp. 386-387); the leading note
    of a leading-tone chord (vii°7) up to the tonic, its diminished seventh down ("Prolongation at Phrase Beginnings
    using the Leading-Tone Chord", pp. 415-416); a chordal seventh resolves down by step ("Predominant Seventh Chords",
    p. 436); an applied chord's secondary leading tone and seventh resolve as in their own key ("Tonicization", p.
    444); on a dominant, the ninth down by step, the eleventh by common tone, the thirteenth a leap down a third, a
    raised fifth up by step ("Altered and Extended Dominant Chords", pp. 510-511); the suspended fourth falling to the
    third ("Chord Symbols", p. 535; "Fourth-Species Counterpoint", p. 229).
    Limits: a chart gives chords, not voices, so "resolves" says that the next chord holds the note the tendency tone
    would go to, not that a player takes it; these are habits of classical and jazz writing, and pop often leaves a
    seventh or a suspended chord unresolved on purpose; a major seventh on a home chord is often colour, not a pull;
    ninths, thirteenths and raised fifths are read on dominants only (the pages read cover no other chord); the fifth of
    the dominant falling home (the second degree, p. 387) is not read. The tritone substitute ("Tritone Substitutions",
    p. 558: it shares the dominant's tritone and functions the same way, recognised by its fall of a half step) is read
    from the root move: a dominant falling a half step gives the leading note and the seventh of the dominant a tritone
    away, so D♭7 → C says what G7 → C says; a diminished chord's root is a leading note only where it leads up a half
    step (vii°: B° → C, not the ii° of B° → E)."""
    if before.tones is None or after.tones is None:
        return []
    there = {_plus(after.root, i) for i in after.tones} | {after.bass}
    out = []
    for kind, i in tendency_tones(before.tones, between(_note(before.root), _note(after.root))):
        x = _plus(before.root, i)
        to = next((y for y in _expected(kind, before.root, i, after) if y in there), None)
        if to is not None:
            out.append(Tendency(kind, x, "resolves", to))
        else:
            out.append(Tendency(kind, x, "stays", x) if x in there else Tendency(kind, x, "does not resolve", None))
    return out


def _tendencies(seen: Sequence[Seen | None]) -> list[list[Tendency]]:
    """For each junction of the chords once merged (as `_scan` merges them), `tendencies`; none next to a name not
    read."""
    chords = [s for s, _, _ in _merge(seen)]
    return [[] if a is None or b is None else tendencies(a, b) for a, b in zip(chords, chords[1:])]


def tendencies_by_junction(chords: Sequence[ChartChord], home: PitchClass) -> list[list[Tendency]]:
    """For each junction of the chords (held chords merged, as `by_junction` and `plain_by_junction`: the lists line up
    junction for junction), the tendency tones of the chord before and what the chord after does with them
    (`tendencies`), at every junction, whether a move covers it or not. In C, Dm7 G7 Cmaj7 gives [the seventh C falls to
    B], [the leading note B rises to C, the seventh F falls to E]. No key is used: the same from either home."""
    return _tendencies([_seen(home, c) for c in chords])


def names_tendencies_by_junction(names: Sequence[str], home: PitchClass) -> list[list[Tendency]]:
    """`tendencies_by_junction` on chord names as charts write them; a name not read, or one whose quality no table
    holds ('C7(#11)' is read by its family only), says nothing at its junctions. Its words come from `tendency_words`
    without the chords' names, so a note outside the key takes the key's usual name ('the seventh A♯' for C7's B♭
    in C)."""
    return _tendencies([_seen_name(home, n) for n in names])


def tendency_words(t: Tendency, home: PitchClass, before: Mapping[PitchClass, str] | None = None,
                   after: Mapping[PitchClass, str] | None = None) -> str:
    """A tendency tone in words in the key whose major home is `home`: the tendency tone named as the chord before
    names its notes (`before`, as `note_names` gives them), the note it goes to as the chord after names its notes
    (`after`), each by the key's usual names (`_usual`) where no names are given or they do not hold the note: 'the
    leading note B rises to C', 'the seventh B♭ falls to A' (C7 → F), 'the thirteenth E leaps down to C', 'the fourth C
    stays'. Without the chords' names (a chart read from names or notes, `names_tendencies_by_junction`), a note outside
    the key takes the key's usual name: 'the seventh A♯ does not resolve' for C7 → G in C, where C7 writes B♭."""
    usual = _usual(KEYS[home])

    def name(d: Interval, names: Mapping[PitchClass, str] | None) -> str:
        note = up(home, d)
        return (names.get(note) if names else None) or usual[note]
    head = f"the {t.kind} {name(t.note, before)}"
    if t.outcome == "resolves" and t.to is not None:
        return f"{head} {TENDENCY_VERBS[t.kind]} {name(t.to, after)}"
    return f"{head} {t.outcome}"


def chord_tendency_words(home_name: str, before: Chord, after: Chord) -> list[str]:
    """The tendency tones of a junction of two chords (written up from the major home, as the catalogue writes them) in
    the major key `home_name` (one of KEYS), in words, each note named by its chord (`note_names`): in C, C7 → F says
    'the leading note E rises to F', 'the seventh B♭ falls to A'. What the guide page writes under a junction."""
    home = PitchClass(KEYS.index(home_name))
    a, b = (_seen(home, (up(home, c.root), c.quality, None if c.bass is None else up(home, c.bass))) for c in (before, after))
    return [tendency_words(t, home, note_names(home_name, before), note_names(home_name, after)) for t in tendencies(a, b)]


# ---------- applied chords ----------

class Applied(NamedTuple):
    """An applied chord (`applied_by_chord`, `applied_across`): its kind and the index, in the chords once merged, of
    the chord it is applied to. In `applied_by_chord` always the chord right after it (with `loop`, the first chord for
    the last); in `applied_across` a later chord too, the chords between being applied to it themselves (D7 Dm7 G7 C:
    D7 is applied to G7, index 2; with `loop` a target past the end counts again from the first chord)."""
    kind: AppliedKind
    to: int


def _outside_scale(s: Seen) -> bool:
    """Whether a chord whose notes are known holds a note outside the major scale of the major home, a tone or its
    bass (12-note octave: scales.MAJOR_SCALE)."""
    return any(d not in MAJOR_SCALE for d in [s.bass, *(_plus(s.root, i) for i in s.tones or ())])


def _triad_applies(a: Seen | None, t: Reading) -> bool:
    """Whether the chord `a`, a plain major triad (the major family, its notes known, no seventh: C, C6, Cadd9; not
    Cmaj7), counts as an applied dominant before the reading t of the next chord: only when the key says so, the triad
    holding a note outside the major home's scale (an altered diatonic chord: D in C, its F♯) or being V of the home
    going to its I (G → C, Cmaj7)."""
    return (a is not None and a.family == "major" and a.tones is not None and MAJOR_SEVENTH not in a.tones
            and (_outside_scale(a) or a.root == FIFTH and t.root == ROOT and t.family == "major"))


def _applied_test(kind: AppliedKind, r: Reading, t: Reading, triad: bool) -> bool:
    """Whether the reading r of a chord is of the kind (one of the first three) before the reading t of the next chord;
    `triad`: `_triad_applies` for them. By the distance up from r's root to t's root (12-note octave):
      applied dominant    a fourth (r's root a fifth above), r dominant or suspended (rule 2, as `_fits_reading`
                          lets a suspended chord stand for a dominant), or a plain major triad that `triad` lets in
      tritone substitute  down a half step (r's root a half step above), r dominant
      backdoor dominant   a whole step (r's root a whole step below), r dominant and t major (♭VII7 → I; G7 → Am,
                          the false ending, is not one)
    A diminished chord leading up a half step is read as its dominant by rule 3 (`rootless_dominant`), so it is an
    applied dominant by its reading."""
    up_to = between(_note(r.root), _note(t.root))
    if kind == "applied dominant":
        return up_to == FOURTH and (r.family in ("dominant", "suspended") or r.family == "major" and triad)
    if kind == "tritone substitute":
        return r.family == "dominant" and up_to == HALF_STEPS[1]
    return kind == "backdoor dominant" and r.family == "dominant" and up_to == WHOLE_STEP and t.family == "major"


def _dominant_kind(a: Seen | None, ra: Sequence[Reading], rb: Sequence[Reading]) -> AppliedKind | None:
    """The first of the three dominant kinds that a reading of the chord `a` (its readings ra) has before a reading of
    the next chord (rb), or None."""
    return next((k for k in APPLIED_KINDS[:3] if any(_applied_test(k, r, t, _triad_applies(a, t)) for r in ra for t in rb)),
                None)


def _heads(b: Seen | None, rb: Sequence[Reading], rc: Sequence[Reading], kind: AppliedKind | None) -> list[Reading]:
    """The readings of the chord b an applied ii is measured from: when b is itself an applied chord of the kind (its
    next chord's readings rc), the readings by which it is one; else its readings of the dominant family (a ii-V that
    does not resolve: Dm7 G7 at the end of a chart)."""
    if kind is None:
        return [r for r in rb if r.family == "dominant"]
    return [r for r in rb if any(_applied_test(kind, r, t, _triad_applies(b, t)) for t in rc)]


def _applied_ii(ra: Sequence[Reading], heads: Sequence[Reading], kind: AppliedKind | None) -> bool:
    """Whether a reading of a chord (ra) is minor or half-diminished with its root a fifth above one of the next chord's
    `heads`, or, the next chord being a tritone substitute (`kind`), a half step above it (Dm7 D♭7 C: the ii of the
    dominant replaced)."""
    return any(r.family in ("minor", "half-diminished") and any(
        between(_note(r.root), _note(h.root)) == FOURTH
        or kind == "tritone substitute" and between(_note(h.root), _note(r.root)) == HALF_STEPS[0] for h in heads)
        for r in ra)


def _home_left(s: Seen | None, kind: AppliedKind | None, minor: bool) -> AppliedKind | None:
    """The kind kept for the chord `s`: with the key minor, a chord of the minor family on the minor home is never an
    applied ii (Am7 D7 in A minor is i → IV, not a ii-V); nothing else changes, as no other chord's kind depends on
    whether a chord is an applied ii."""
    if minor and kind == "applied ii" and s is not None and s.root == MINOR_HOME and s.family == "minor":
        return None
    return kind


def _applied(chords: Sequence[Seen | None], loop: bool, minor: bool = False) -> list[Applied | None]:
    """`applied_by_chord` on chords once merged. With `loop` the chords are read twice in a row, so that the last
    chord's next one, and the readings of rule 3 near the end, are the first chords'; the first pass is kept. With
    `minor`, the minor home chord is left (`_home_left`)."""
    n = len(chords)
    seq = list(chords) * (2 if loop else 1)
    heard = readings(seq)
    out: list[Applied | None] = []
    for i in range(n):
        if i + 1 == len(seq):
            out.append(None)
            continue
        rb, rc = heard[i + 1], heard[i + 2] if i + 2 < len(seq) else ()
        kind = _dominant_kind(seq[i], heard[i], rb)
        if kind is None:
            next_kind = _dominant_kind(seq[i + 1], rb, rc)
            if _applied_ii(heard[i], _heads(seq[i + 1], rb, rc, next_kind), next_kind):
                kind = "applied ii"
        kind = _home_left(seq[i], kind, minor)
        out.append(None if kind is None else Applied(kind, (i + 1) % n))
    return out


def applied_by_chord(chords: Sequence[ChartChord], home: PitchClass, loop: bool = False,
                     minor: bool = False) -> list[Applied | None]:
    """For each chord of a chart once held chords are merged (as `by_junction`, `plain_by_junction` and
    `tendencies_by_junction` merge them: the indices line up), whether it is a chord added in front of the chord right
    after it, and of which kind, else None. With `loop`, the last chord's next is the first. The chords are read by
    the reading rules (`readings`: F/G as G sus, E° before F as C7). For a chord and the next:
      1 applied dominant    a reading of it a fifth above a reading of the next, of the dominant family or suspended,
                            or a plain major triad when the key says so (`_triad_applies`). A maj7 chord never is
                            one: Cmaj7 → Fmaj7 is I → IV
      2 tritone substitute  of the applied dominant of the next: a dominant a half step above it
      3 backdoor dominant   of the next, a major chord: a dominant a whole step below it (♭VII7 → I)
      4 applied ii          of the next: a minor or half-diminished reading a fifth above the next chord, the next
                            being of the dominant family or itself one of 1 to 3 (measured from the reading that
                            makes it so, `_heads`), or a half step above a next chord that is a tritone substitute
    1 to 3 are tested before 4, each in that order; a chord is at most one of them. With `minor` (the key told minor,
    `home` still its major home), a chord of the minor family on the minor home (`MINOR_HOME`) is never an applied ii:
    in A minor, Am7 D7 is the home chord going to a dominant on the fourth degree, i → IV (Tagg, Everyday Tonality II,
    p. 375, calls i → IV the "dorian" shuttle), not a ii-V of G; with the key major nothing changes. Chains come by
    themselves: in C,
    Am7 D7 Gm7 C7 F gives the ii of D7, the applied dominant of Gm7, the ii of C7, the applied dominant of F, and F is
    left (`left_chords`); Am7 A♭7 Gm7 G♭7 F the same with tritone substitutes. The spec: `applied` and `appliedLoop` in
    spec/lean/MusicSpec/Moves.lean.

    A description, like the bass runs and the tendency tones: never a label, never counted as a move, changing no move
    found. Sources: Open Music Theory, version 2: any chord can be embellished by its applied V7 ("Embellishing Chords",
    p. 552); an applied ii, "the mi7 or ø7 chord a fifth above" a dominant-quality chord (p. 551); the whole ii-V-I
    applied to another chord, a ii-V that need not resolve (“ii-V-I”, p. 547), the turnaround's chain (p. 549); the
    tritone substitution of any V7, applied or diatonic, recognised by its resolution down a minor second ("Substitutions",
    p. 558), preceded by its ii7 (p. 559); the leading-tone chord in place of V (p. 415); a secondary dominant as an
    altered diatonic chord ("Tonicization", p. 447). Tagg, Everyday Tonality II, p. 405, Table 32: a turnaround's partial
    tritone substitution, the ii then a chord a half step under it. Rohrmeier, "The Syntax of Jazz Harmony", Music
    Theory and Analysis 7(1), 2020: the applied dominant before any chord, rule (9), p. 18; the tritone substitution,
    rule (18), p. 22; the "backdoor dominant" ♭VII-I, rule (19), pp. 22-23.
    Limits: one pass, each chord against the next only: a chord whose target comes later, past chords that are
    applied to it themselves, is left (D7 Dm7 G7 C leaves D7; `applied_across` reads it as V of G7, across Dm7); in a
    style where every chord is
    dominant-quality, the blues, many are read as applied; a chart of triads with no note outside the key shows only
    the home's V going to I (and its ii); a ii-V that does not resolve leaves its V; the key matters for plain major
    triads (the V of the minor home holds the raised seventh degree, outside the major home's scale, so it counts in
    either mode) and, told minor, for the minor home chord; no rhythm is used, though an applied chord usually takes
    part of its target's time (p. 552)."""
    return _applied([s for s, _, _ in _merge([_seen(home, c) for c in chords])], loop, minor)


def names_applied_by_chord(names: Sequence[str], home: PitchClass, loop: bool = False,
                           minor: bool = False) -> list[Applied | None]:
    """`applied_by_chord` on chord names as charts write them; a name not read is no applied chord and nothing is
    applied to it. A name read by its family only (a quality no table holds) takes every rule but the plain triad's,
    which needs its notes."""
    return _applied([s for s, _, _ in _merge([_seen_name(home, n) for n in names])], loop, minor)


def _across_target(seq: Sequence[Seen | None], heard: Sequence[tuple[Reading, ...]], out: Sequence[Applied | None],
                   i: int, n: int | None) -> Applied | None:
    """The chord i of `seq` (its readings `heard`) tried against the chords after it, `out` holding what
    `applied_across` gives them (targets as indices of `seq`): the next chord, then the chord that one is applied to,
    and so on along that chain; the first for which a test holds is the target. The tests are `applied_by_chord`'s:
    one of the three dominant kinds against the candidate's readings, else the applied ii, measured from the
    candidate's `_heads`: its readings by which it is of a dominant kind before its own target, else its dominant
    readings (an applied ii, like a chord left, has its dominant readings as heads, as in `applied_by_chord`). With
    `n` (a loop read twice), a candidate stays less than n chords on."""
    j: int | None = i + 1
    while j is not None and j < len(seq) and (n is None or j - i < n):
        to = out[j]
        kd = to.kind if to is not None and to.kind != "applied ii" else None
        rc = heard[to.to] if to is not None and kd is not None else ()
        kind = _dominant_kind(seq[i], heard[i], heard[j])
        if kind is None and _applied_ii(heard[i], _heads(seq[j], heard[j], rc, kd), kd):
            kind = "applied ii"
        if kind is not None:
            return Applied(kind, j)
        j = None if to is None else to.to
    return None


def _across(chords: Sequence[Seen | None], loop: bool, minor: bool = False) -> list[Applied | None]:
    """`applied_across` on chords once merged, computed from the last chord to the first. With `loop`, as
    `_applied`: the chords read twice in a row, the first copy kept, targets counted again from the first chord."""
    n = len(chords)
    seq = [*chords, *chords] if loop else list(chords)
    heard = readings(seq)
    one = _applied(seq, False)  # the one pass, before the minor home is left
    out: list[Applied | None] = [None] * len(seq)
    for i in reversed(range(len(seq))):
        found = one[i] or _across_target(seq, heard, out, i, n if loop else None)
        kind = _home_left(seq[i], None if found is None else found.kind, minor)
        out[i] = None if kind is None or found is None else Applied(kind, found.to)
    return [None if a is None else Applied(a.kind, a.to % n) for a in out[:n]]


def applied_across(chords: Sequence[ChartChord], home: PitchClass, loop: bool = False,
                   minor: bool = False) -> list[Applied | None]:
    """`applied_by_chord`, with a chord it leaves tried again against the chords further on: for each chord of a chart
    once held chords are merged, its kind and the chord it is applied to, else None. A chord `applied_by_chord` gives a
    kind keeps it, applied to the next chord. A chord it leaves is tried, in order, against the next chord, then the
    chord that one is applied to here, then the chord that one is applied to, along the chain, and takes the first for
    which `applied_by_chord`'s tests hold (`_across_target`); the chain ends at a chord left. In C, D7 Dm7 G7 C: Dm7 is
    the ii of G7, G7 the applied dominant of C, and D7, left by `applied_by_chord` (it is compared with Dm7 only), is
    the applied dominant of G7, across Dm7: only C is left. G7 Dm7 G7 C: the first G7 is applied to C, across Dm7 G7.
    With `loop`, as `applied_by_chord`: read twice, and a chord is never tried against itself or a chord past it.
    With `minor`, the minor home chord is left as in `applied_by_chord` (`_home_left`), and so ends a chain. The spec:
    `appliedAcross`, `appliedAcrossLoop`, `appliedAcrossIn` in spec/lean/MusicSpec/Moves.lean.

    Why this shape: every chord between a chord and the chord it is applied to is itself applied, directly or through
    others, to that same chord (proved: `across_between`), so the chart can still be read chord by chord, each
    arrow landing on a chord the chords under it lead into, and no two arrows cross. A source for the shape: in
    Rohrmeier, "The Syntax of Jazz Harmony", Music Theory and Analysis 7(1), 2020, p. 18, a chord can be prepared by
    the chord a diatonic fifth above it, rule (5), and by its applied dominant, rule (9); both rules rewrite a chord
    into a chord before it and itself, so they can be used one after the other on the same chord: G7 → D7 G7 by (9),
    then the second G7 → Dm7 G7 by (5), which gives D7 Dm7 G7, D7 depending on G7 across Dm7 (this derivation is ours;
    the paper states the rules). Limits: those of `applied_by_chord`, but for the one pass; a chord is tried only along
    the chain of the chord after it, never across a chord left (D7 Am G7 C: D7 stays left, Am being left); it can read
    a chord far from its target as applied to it across a whole chain, where a musician may hear something else: D♭7
    Dm7 G7 C reads D♭7 as the tritone substitute of V of C, across Dm7 G7, though it may rather be heard as a chord
    passing up a half step to Dm7, and B♭7 Dm7 G7 C reads B♭7 as the backdoor dominant of C, across Dm7 G7; no rhythm is
    used, though how long a chord lasts and where it falls in the bar would weigh in such a reading. A description:
    never a label, never counted, no move found changes."""
    return _across([s for s, _, _ in _merge([_seen(home, c) for c in chords])], loop, minor)


def names_applied_across(names: Sequence[str], home: PitchClass, loop: bool = False,
                         minor: bool = False) -> list[Applied | None]:
    """`applied_across` on chord names as charts write them, read as `names_applied_by_chord` reads them."""
    return _across([s for s, _, _ in _merge([_seen_name(home, n) for n in names])], loop, minor)


def left_chords(applied: Sequence[Applied | None]) -> list[int]:
    """The indices of the chords left when the applied chords are taken away (those `applied_by_chord` or
    `applied_across` gives None)."""
    return [i for i, a in enumerate(applied) if a is None]


def _across_words(across: Sequence[str]) -> str:
    """What the words of a chord applied to a chord not next to it add: ', across Dm7' (ACROSS_WORD, then the chords
    between, named as given); nothing for a chord applied to the next."""
    return f", {ACROSS_WORD} {' '.join(across)}" if across else ""


def applied_words(kind: AppliedKind, target: str, across: Sequence[str] = ()) -> str:
    """An applied chord in words, the chord it is applied to named as given: 'the applied dominant of F', 'the tritone
    substitute of the dominant of F', 'the backdoor dominant of C', 'the ii of C7'; with the chords between it and its
    target (`applied_across`), 'the applied dominant of G7, across Dm7'."""
    return f"{APPLIED_WORDS[kind]} {target}" + _across_words(across)


def applied_mark(kind: AppliedKind, target: str, across: Sequence[str] = ()) -> str:
    """The same, short, for a mark under a chord: 'V of F', 'tritone sub of V of F', 'backdoor dominant of C',
    'ii of C7', 'V of G7, across Dm7'."""
    return f"{APPLIED_MARKS[kind]} {target}" + _across_words(across)


def _merged_chords(home_name: str, chords: Sequence[Chord]) -> list[Chord]:
    """The chords (written up from the major home) once held chords are merged, as `applied_by_chord` merges them in the
    major key `home_name`."""
    home = PitchClass(KEYS.index(home_name))
    return [chords[first] for _, first, _ in _merge([_seen(home, c) for c in _chart_of(chords, home)])]


def _between(i: int, to: int, n: int) -> list[int]:
    """The indices of the chords strictly between the chord i and the chord `to` it is applied to, among n chords (a
    loop's target may come round past the end)."""
    return [(i + 1 + s) % n for s in range((to - i - 1) % n)]


def chord_applied_words(home_name: str, chords: Sequence[Chord], loop: bool = False,
                        short: bool = False) -> list[str | None]:
    """For each chord of a chart written up from the major home (held chords merged), in the major key `home_name`, the
    words of an applied chord (`applied_words`, or `applied_mark` when `short`) naming the chord it is applied to as
    `spelled` names it, and the chords between when it is not the next ('V of G7, across Dm7'), None for a chord
    left: what the guide page writes under a chord of a strip. Read by `applied_across`."""
    home = PitchClass(KEYS.index(home_name))
    merged = _merged_chords(home_name, chords)
    say = applied_mark if short else applied_words
    found = applied_across(_chart_of(chords, home), home, loop)
    return [None if a is None else say(a.kind, spelled(home_name, merged[a.to]),
                                       [spelled(home_name, merged[k]) for k in _between(i, a.to, len(found))])
            for i, a in enumerate(found)]


def chord_left_words(home_name: str, chords: Sequence[Chord], loop: bool = False) -> str | None:
    """The chords left without the applied chords (`applied_across`), named as `spelled` names them in the major key
    `home_name`, after LEFT_WORDS: 'Left without the applied chords: Cmaj7 Fmaj7'; None when no chord is applied. The
    line the guide page writes under a strip."""
    home = PitchClass(KEYS.index(home_name))
    merged, applied = _merged_chords(home_name, chords), applied_across(_chart_of(chords, home), home, loop)
    if len(left_chords(applied)) == len(applied):
        return None
    return f"{LEFT_WORDS}: {' '.join(spelled(home_name, merged[i]) for i in left_chords(applied))}"


# ---------- names ----------

def _degree(chord: Chord) -> tuple[int, int]:
    """The root's degree (signs, number) above home: the plain one, but a diminished chord a flat degree up is
    written as the degree below raised (♯i°, not ♭ii°: it leads up, a half step under the next chord)."""
    signs, number = theory.degree_in(up(HOME, chord.root), HOME)
    if signs < 0 and family(tones(chord.quality)) == "diminished":
        return 1, number - 1
    return signs, number


def numeral(chord: Chord) -> str:
    """The chord's Roman numeral above the major home, its bass as a degree: 'III7', 'V/7', '♯i°7', 'vi7'. The
    bass's degree is on the letter `spelled` writes it on: 'III7/♯5' (the chord's third, G♯ under E7 in C)."""
    root = up(HOME, chord.root)
    signs, number = _degree(chord)
    head = theory.numeral(root, chord.quality, HOME)
    if (signs, number) != theory.degree_in(root, HOME):  # a raised diminished chord: its numeral is written here
        head = "♯" + theory.ROMAN[number - 1].lower() + theory.SUFFIX.get(chord.quality, chord.quality)
    if chord.bass is None:
        return head
    bass = _bass_name(KEYS[HOME], chord)  # in C a note's sign is its degree's sign, its letter the degree's number
    return f"{head}/{bass[1:]}{LETTERS.index(bass[0]) + 1}"


def spelled(home_name: str, chord: Chord) -> str:
    """The chord's name in the major key `home_name` (one of KEYS): its root on the letter of its numeral's degree
    (B♭ for ♭VII of C, C♯ for ♯i°, E for III), then the quality, then '/' and the bass: as the chord's note when
    it is one (E7/G♯, its third), on its own degree's letter otherwise (F/G). Where that needs a rare sign (B♯, a
    double flat), the key's usual name of the note."""
    text = _root_name(home_name, chord) + chord.quality
    if chord.bass is not None:
        text += "/" + _bass_name(home_name, chord)
    return text


def _usual(home_name: str) -> list[str]:
    """The key's usual names of the 12 notes: flats in F and in the keys with a flat in their name, else sharps."""
    return FLAT_NAMES if "♭" in home_name or home_name == "F" else SHARP_NAMES


def _on_degree(home_name: str, note: PitchClass, number: int) -> str:
    return degree_name(note, home_name, number) or _usual(home_name)[note]


def _root_name(home_name: str, chord: Chord) -> str:
    """The chord's root on the letter of its numeral's degree, as `spelled` writes it."""
    return _on_degree(home_name, up(PitchClass(KEYS.index(home_name)), chord.root), _degree(chord)[1])


def _tone_names(home_name: str, chord: Chord) -> dict[PitchClass, str]:
    """The names of the notes of the chord's quality: the root as `spelled` writes it, every other note on the
    letter `letter_steps` puts it on, up from the root's."""
    root = up(PitchClass(KEYS.index(home_name)), chord.root)
    root_name = _root_name(home_name, chord)
    names = {up(root, i): degree_name(up(root, i), root_name, s + 1) or _usual(home_name)[up(root, i)]
             for i, s in zip(tones(chord.quality), letter_steps(chord.quality))}
    names[root] = root_name
    return names


def _bass_name(home_name: str, chord: Chord) -> str:
    """The chord's bass as `spelled` writes it after the '/': the chord's own note when it is one, else on the
    letter of its own degree."""
    bass = chord.root if chord.bass is None else chord.bass
    note = up(PitchClass(KEYS.index(home_name)), bass)
    return _tone_names(home_name, chord).get(note) or _on_degree(home_name, note, theory.degree_in(up(HOME, bass), HOME)[1])


def letter_steps(quality: str) -> tuple[int, ...]:
    """For each interval of the quality (in the order of `tones`), the letters above the root's its note is
    written on (LETTER_STEPS): (0, 2, 4, 6) for 7; nine half steps over a flat fifth with no other seventh is
    a seventh, 6 (dim7: B♭ in C♯°7, not A♯); three half steps beside a major third is a raised ninth, on the
    ninth's letter (7♯9: D♯ in C7♯9, not E♭)."""
    t = tones(quality)
    diminished_seventh = FLAT_FIFTH in t and MINOR_SEVENTH not in t and MAJOR_SEVENTH not in t
    raised_ninth = MAJOR_THIRD in t
    return tuple(LETTER_STEPS[MINOR_SEVENTH if i == SIXTH and diminished_seventh
                              else WHOLE_STEP if i == MINOR_THIRD and raised_ninth else i] for i in t)


def note_names(home_name: str, chord: Chord) -> dict[PitchClass, str]:
    """The names of the chord's notes (`notes`, the bass with them) in the major key `home_name` (one of KEYS):
    the root and a bass of its own as `spelled` writes them, every other note on the letter `letter_steps` puts
    it on, up from the root's; where that needs C♭, F♭, E♯, B♯ or a double sign, the key's usual name."""
    names = _tone_names(home_name, chord)
    if chord.bass is not None:
        names.setdefault(bass_note(PitchClass(KEYS.index(home_name)), chord), _bass_name(home_name, chord))
    return names


def root_words(distance: Interval) -> str:
    """A root move in words, from the distance up between the roots: 'up a 4th', 'down a step', 'no move'."""
    return ROOT_WORDS[distance]


# ---------- as data ----------

def _chord_data(c: Chord) -> list[int | str | None]:
    return [int(c.root), c.quality, None if c.bass is None else int(c.bass)]


def _labels(p: Progression) -> list[str | None]:
    """The label of each junction of a progression (the first move `by_junction` gives on it), None where no move
    covers it. A progression holds no chord twice in a row, so its junctions are those of its chords."""
    return [found[0].move if found else None for found in by_junction(_home_chart(p), HOME)]


def _home_chart(p: Progression) -> list[ChartChord]:
    return _chart_of(p.chords)


def _chart_of(chords: Sequence[Chord], home: PitchClass = HOME) -> list[ChartChord]:
    """Chords written up from the major home as a chart in the key whose major home is `home`."""
    return [(up(home, c.root), c.quality, None if c.bass is None else up(home, c.bass)) for c in chords]


def used_qualities() -> list[str]:
    """Every quality the catalogue (at the three levels) and the progressions use, sorted."""
    chords = [c for m in CATALOGUE + MINOR_FORMS for level in LEVELS for c in m.at(level)]
    return sorted({c.quality for c in chords + [c for p in PROGRESSIONS for c in p.chords]})


def _tendency_data(found: Sequence[Tendency]) -> list[list[int | str | None]]:
    return [[t.kind, int(t.note), t.outcome, None if t.to is None else int(t.to)] for t in found]


def _move_data(m: Move) -> dict[str, object]:
    """A move as data; its tendency tones at each level and junction (`tendencies`, on the chords as the move writes
    them: a minor form's up from the minor home, as its chords)."""
    def at(level: Level) -> list[list[list[int | str | None]]]:
        seen = [_seen(HOME, c) for c in _chart_of(m.at(level))]
        return [_tendency_data(tendencies(a, b)) for a, b in zip(seen, seen[1:])]
    return {"id": m.id, "name": m.name, "jp": m.jp, "group": m.group, "say": m.say, "exact": m.exact,
            "points": [[p.junction, int(p.start), int(p.end)] for p in m.points],
            **{level: [_chord_data(c) for c in m.at(level)] for level in LEVELS},
            "tendencies": {level: at(level) for level in LEVELS}}


def as_json() -> str:
    """The catalogue and the progressions as plain JSON, with what the guide page (docs/moves.html) needs to name and
    draw them and keep no table of its own: each quality used, its intervals with their letters (`letter_steps`), its
    suffix and case in a numeral and its family; the 12 major keys with their usual note names; each letter's note;
    the degree of each distance up from home; the root moves in words; each progression's junction labels and, apart
    from them, what moves at a junction no move covers (`plain_by_junction` with `runs=False`), its bass runs
    (`bass_runs`: start, length, down, the notes up from home) and the words a run adds (RUN_WORDS: the page names the
    notes in its key, as `run_words` does); the tendency tones of every junction of each move at each level, of each
    minor form and of each progression (`tendencies`: kind, note, outcome, the note it goes to, up from the home the
    chords are written from) and the verb of each kind that resolves (TENDENCY_VERBS: the page writes the words, naming
    each note by its chord in its key, as `chord_tendency_words` does); each progression's applied chords
    (`applied_across`: kind and the index of the chord applied to, null for a chord left) and the chords left
    (`left_chords`), with the words of each kind, long and short, of the chords between a chord and a target not next
    to it, and of the line of the chords left (APPLIED_WORDS, APPLIED_MARKS, ACROSS_WORD, LEFT_WORDS: the page names
    the chords in its key, as `chord_applied_words` and `chord_left_words` do); the minor forms (MINOR_FORMS, as the moves, written up from the minor
    home) and the minor home (MINOR_HOME), for their cards in the relative minor of the key chosen. The page
    holds a copy of it, compared by scripts/theory_props_test.py. For the guide's section on making another progression:
    the progressions it starts from (`variations.starts_data`), and the qualities include every quality a chart made from
    them can hold (`variations.qualities_reached`); the rules themselves are theory.js's."""
    from hearsight import variations  # imports this module: read here, when the data is made
    data = {
        "levels": list(LEVELS), "groups": [{"name": g, "jp": GROUP_JP.get(g, "")} for g in GROUPS],
        "strong": sorted(int(d) for d in loop_shape.STRONG),
        "keys": [{"name": k, "names": _usual(k)} for k in KEYS],
        "letters": [[letter, int(NATURAL[letter])] for letter in LETTERS],
        "degrees": [list(theory.degree_in(up(HOME, Interval(d)), HOME)) for d in range(len(KEYS))],
        "roman": list(theory.ROMAN), "root_words": list(ROOT_WORDS),
        "qualities": {q: {"tones": [[int(i), s] for i, s in zip(tones(q), letter_steps(q))],
                          "suffix": theory.SUFFIX.get(q, q), "lower": theory.kind(q) in ("min", "dim"),
                          "family": family(tones(q))} for q in sorted({*used_qualities(), *variations.qualities_reached()})},
        "moves": [_move_data(m) for m in CATALOGUE],
        "progressions": [{"name": p.name, "jp": p.jp, "chords": [_chord_data(c) for c in p.chords], "junctions": _labels(p),
                          "plain": plain_by_junction(_home_chart(p), HOME, runs=False),
                          "runs": [[r.start, r.length, r.down, [int(d) for d in r.notes]]
                                   for r in bass_runs(_home_chart(p), HOME)],
                          "tendencies": [_tendency_data(ts) for ts in tendencies_by_junction(_home_chart(p), HOME)],
                          "applied": [None if a is None else [a.kind, a.to] for a in applied_across(_home_chart(p), HOME)],
                          "left": left_chords(applied_across(_home_chart(p), HOME))}
                         for p in PROGRESSIONS],
        "run_words": list(RUN_WORDS),
        "tendency_verbs": dict(TENDENCY_VERBS),
        "applied_words": dict(APPLIED_WORDS), "applied_marks": dict(APPLIED_MARKS), "left_words": LEFT_WORDS,
        "across_word": ACROSS_WORD,
        "minor_home": int(MINOR_HOME), "minor_forms": [_move_data(m) for m in MINOR_FORMS],
        "starts": variations.starts_data(),
    }
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))
