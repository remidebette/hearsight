"""Another progression from one you have: chords added in front, chords replaced, a loop started elsewhere.

A chart (a list of `moves.Chord`, each root and bass a distance up from the major home, as the catalogue writes its
moves) becomes a new chart by one of the ways the textbooks give, each a `Rule` of one of three families. Open Music
Theory keeps the first two apart ("VI. Jazz", p. 524): embellishing chords ADD a chord in front of a chord of the
chart, which stays; substitutions REPLACE a chord by another with the same function. The third turns a loop round.

  adding     applied-v7       the applied V7 of a chord, put in front of it (F → C7 F)
             ii-v             the applied ii and V7 at once: the ii-V of a major, minor or dominant chord, in both
                              forms, the ii m7 or ø7: first the form of the chord's mode (ø7 before a minor chord, as
                              the ii-V-i of a minor key; m7 before a major or dominant one), then the other (F → Gm7 C7
                              F, then Gm7♭5 C7 F; Dm7 → Em7♭5 A7 Dm7, then Em7 A7 Dm7)
             applied-ii       the applied ii of a dominant-quality chord, the m7 or ø7 chord a fifth above it, both:
                              first the ø7 when the dominant goes on to a minor chord a fifth below it, else the m7
                              (C7 F → Gm7 C7 F, then Gm7♭5 C7 F)
             diatonic-fifth   the chord of the key on the degree a diatonic fifth above the chord's root, put in front
                              of it, with the quality the key gives there (a triad before a triad, a seventh chord
                              before a chord of four notes or more): Am7 before Dm7, Em7 before A7, Bø7 before Em7, B°
                              before F; only on a root that is a note of the key
             plagal           the IV of the chord, put in front of it: major before a major or dominant chord, minor
                              before a minor one, a triad before a triad, a maj7 or m7 chord otherwise (C → F C; Am →
                              Dm Am)
             leading-tone-before  the leading-tone diminished chord of a major, minor or dominant chord, a half step
                              below it: a diminished triad before a triad, a diminished seventh otherwise (Dm → C♯° Dm)
             iv-before-v      before the key's dominant (V; in a minor key, the minor home's V), the key's IV (in a
                              minor key, iv) (G → F G; E7 → Dm E7 in A minor)
             flat-vi-before-v before the key's dominant, ♭VI (in a minor key, VI) (G → A♭ G; E7 → F E7 in A minor)
             common-tone-dim7 the common-tone diminished seventh of a major or dominant chord: the diminished seventh
                              chord that holds the chord's root, written on that root (C → C°7 C: C D♯ F♯ A, the root
                              kept, E down a half step to D♯, G down a half step to F♯ and up a whole step to A)
  replacing  applied-seventh  a chord whose root is a fifth above the next chord's becomes the dominant seventh on its
                              root, an applied chord (Am7 Dm7 → A7 Dm7)
             tritone          a dominant becomes the dominant a tritone away, of the same quality (G7 C → D♭7 C)
             mode-mixture     in a major key, the chord's minor-mode variant: ii and ii7 become ii° and iiø7, V7 and V9
                              become V7♭9, IV, IVmaj7, IVmaj9 become iv, iv7, iv9 (Dm7 → Dm7♭5)
             leading-tone     the V or V7 of the next chord becomes its leading-tone chord: vii°7 for a V7, vii° in
                              first inversion for a V triad (G7 C → B°7 C; G C → B°/D C)
             ii-for-iv        in a major key, IV before V becomes ii, at the same level (C Am F G → C Am Dm G)
             flat-vii-for-v   before a major chord a fifth below it, a dominant becomes the backdoor dominant, the
                              dominant a whole step below that chord (G7 C → B♭7 C); in a major key the home's V triad
                              going to I becomes ♭VII (G C → B♭ C)
             v-for-flat-vii   in a minor key, VII going to i becomes V (G Am → E Am, in A minor)
             interrupted      after the home's V, the home chord becomes vi (G7 C → G7 Am); in a minor key, after V,
                              i becomes VI (E7 Am → E7 F), the interrupted cadence
             eleven           the V or V7 of the next chord becomes the eleven chord on its root: IV over V's root for
                              a triad, ii7 over it for a seventh or more (G7 C → Dm7/G C; G C → F/G C)
  rotating   rotation         the loop started on another of its chords (C Am F G → Am F G C)

`options` lists every rule at every place of a chart it can be used, in a fixed order (by rule as above, then by
place, then the two forms of the ii in their order). An adding option that gives exactly the chords another adding
option gives at the same place is offered once, under the rule listed first: the order above is that of precedence,
the more specific rule first (Dm7 before G7 is the applied ii, not also the diatonic fifth; G7 before Cmaj7 the applied
V7, not also the diatonic fifth; Bø7 before E7 the applied ii). `apply` gives the new chart and where it changed; `words` says it ("C7 added before F: the applied V7 of F",
"G7 replaced by D♭7: its tritone substitute"); `rotations` gives every rotation. `read_back` ties the adding rules and
the dominant substitutions to the applied chords the finder reads (`moves.applied_by_chord`): the chord added or put
in place is read as the kind it was made as, and the chords left are the same, except where a chord in front is
itself changed by what is put after it (Gm7 F with C7 added before F gives Gm7 C7 F, whose Gm7 becomes the ii of
C7; Bm7♭5 E7 Am with B7 added before E7 leaves Bm7♭5 before B7, no longer a ii): the condition of
`left_after_insert` in spec/lean/MusicSpec/Moves.lean. In a minor key an applied ii that falls on the minor home's
minor chord is not read as one (Am7 D7 before G in A minor).

Sources (each page read): Open Music Theory, version 2: "ii-V-I" (the ii-V-i of a minor key, ø7-7-mi7, p. 546; applied
ii-Vs, p. 547), "Embellishing Chords" (the applied V7 of any chord, p. 552; the applied ii of a dominant-quality chord,
"the mi7 or ø7 chord a fifth above it", pp. 551-552; the common-tone diminished seventh, the root kept and the other
voices moving by step, p. 553), "Common-Tone Chords" (embellishing a major triad or a dominant seventh chord, pp.
473-474), "Substitutions" (applied chords as substitutions, pp. 556-557; mode mixture, ii7 to iiø7 and V7 to V7♭9,
la to le, pp. 557-558; tritone substitutions, p. 558), the leading-tone chord in place of V7 and the triad in first
inversion (p. 415), ii for IV (p. 437; "Four-Chord Schemas", pp. 612-613, with rotation), V for VII in minor (p. 616),
♭VII with dominant function in place of V (p. 628), the minor iv (p. 609). Tagg, Everyday Tonality II: the interrupted
cadence, V → vi, and in minor V → ♭VI (p. 260); the eleven chord as substitute for a dominant (p. 350), written as IV
or ii7 over V's root (p. 306). Rohrmeier, "The Syntax of Jazz Harmony", Music Theory and Analysis 7(1), 2020: the
applied dominant before any chord, rule (9), p. 18; the auxiliary diminished on the same root, rule (10), p. 19; the
tritone substitution, rule (18), p. 22; the "backdoor dominant", rule (19), pp. 22-23; borrowing from the parallel
key, rule (20), p. 23; and the preparations of rule (4) it lists, p. 18: "the diatonic fifth (such as in ii-V-I, or
Dm G C in C major)", rule (5); V → IV V, rule (6), and V → ♭VI V, rule (7) (the "IV-V, (♭)VI-V" progressions of p. 17);
the leading-tone diminished chord before any chord, X → vii°/X X, rule (8); and, p. 19, "the plagal dependency", X →
IV/X X, rule (13), with its limit in fn. 78: IV-V-I can then be read with IV as a left branch of I, an ambiguity, so it
is used sparingly outside the Blues. The rules "abstract from chord additions (such as 7, ♭9, etc.)" (p. 18): the
qualities written are ours, below.

The qualities each rule writes: a rule that names a seventh chord writes one at every level (the applied V7, the
applied ii in both its forms, the dominant seventh of applied-seventh, the diminished seventh); the rules of Rohrmeier's
preparations, which name a degree and not a seventh, write a triad before a triad and a seventh chord before a chord of
four notes or more (`_seventh`): the diatonic fifth the key's chord there (`DIATONIC`), IV of the chord, the
leading-tone diminished chord, the key's IV and ♭VI; a rule that changes a chord's root keeps
its quality where the page keeps it (the tritone substitute, the backdoor dominant, V for VII); the others follow the
chord they replace through a table (triad to triad, seventh to seventh, ninth to ninth) and are not offered on a
quality the table does not hold. A chord replaced on the same root keeps its bass when the new chord holds it; one
replaced by a chord on another root is written in root position, but the leading-tone triad (first inversion, as the
page has it) and the eleven chord (over V's root).

Limits: a chart has chords, not rhythm, so where a page cuts a chord's time in two (the applied V7 takes the first half
of its chord's, p. 552; the common-tone chord goes in the middle of its chord's time, or in place of its start, p. 553)
the chord is put in front, once; the melody is not known, and some rules depend on it (the eleven chord when the tune
has no leading note, Tagg p. 350; mode mixture where the tune holds la); a rule is offered where the chords allow it,
not where it sounds best; a replacement equal to the chord before or after it is not offered (a chord played twice); an adding rule is not offered where the chord in front already is what it would add: the
chord's V (a dominant a fifth above it, or a major triad the finder reads as its V: E before Am), or its ii; in a loop (`loop=True`) the chord before the first is the last and the chord after the last
the first. Rules the pages give that are left out, and why, are listed in PLAN.md.

What depends on there being 12 notes: the distances of the rules (a fifth, a fourth, a tritone, a whole step, a
major third, a half step), the degrees of the major home (ii, IV, V, ♭VI, vi, ♭VII) and of the minor home (iv, V, VI,
VII, i), the tables of qualities (`MIXTURE`, `MINOR_OF`, `MAJOR_OF`, `DIATONIC`, the key's seven chords), the qualities
written (7, m7, m7♭5, dim7, dim, maj7). In a minor key the diatonic fifth takes the natural minor's chords: its seven
notes are the major home's (A minor's are C major's), so `DIATONIC` serves both; the raised seventh's chords (E7 in A
minor) are those of the applied V7 and the leading-tone chord. What
does not: the order of the options, where a chord is put, a rotation.

The ladder (`ladder`, the Jazz tab's figure J3) takes a chart up four rungs, each from the one below: the key's
seventh chords (`key_seventh`), the ii-V of each chord put in front of it, each dominant's tritone substitute, the
ninths the key holds (`ninth_of`). Each rung is one rule above, applied everywhere it is offered at once; the order
(sevenths, applied ii-Vs, substitutes, colour) is ours, the rules' sources giving them in that order (Open Music
Theory, "ii-V-I", "Embellishing Chords", "Substitutions"); the ninths as tensions the key holds: Tymoczko, A Geometry
of Music, §10.1, p. 354.

The rules and `options`, `apply`, `rotations`, `ladder` are a copy of spec/lean/MusicSpec/Variations.lean, compared with it by
scripts/spec_test.py; `words` and `read_back` are Python only.
"""

import re
from collections.abc import Sequence
from functools import cache
from typing import Literal, NamedTuple, get_args

from hearsight import chordname, moves
from hearsight.moves import HOME, MINOR_HOME, AppliedKind, Chord
from hearsight.pitch import Interval, PitchClass, between, up

RuleId = Literal["applied-v7", "ii-v", "applied-ii", "diatonic-fifth", "plagal", "leading-tone-before", "iv-before-v",
                 "flat-vi-before-v", "common-tone-dim7", "applied-seventh", "tritone", "mode-mixture", "leading-tone",
                 "ii-for-iv", "flat-vii-for-v", "v-for-flat-vii", "interrupted", "eleven", "rotation"]
RULE_IDS: tuple[RuleId, ...] = get_args(RuleId)
Group = Literal["adding", "replacing", "rotating"]

# The distances of the rules (12-note octave)
WHOLE_STEP, MAJOR_THIRD, FOURTH, TRITONE, FIFTH, MINOR_SEVENTH, MAJOR_SEVENTH = (
    Interval(2), Interval(4), Interval(5), Interval(6), Interval(7), Interval(10), Interval(11))
# Degrees up from the major home (12-note octave): ii, IV, V, vi, ♭VII; and from the minor home, as distances up from the
# major home: its V (E for C), VI (F), VII (G), i (A: MINOR_HOME)
HOME_ROOT, II, IV, V, FLAT_VI, VI, FLAT_VII = (Interval(0), Interval(2), Interval(5), Interval(7), Interval(8), Interval(9),
                                              Interval(10))
MINOR_IV, MINOR_V, MINOR_VI, MINOR_VII = Interval(2), Interval(4), Interval(5), Interval(7)
# A major chord's quality and the minor chord's that takes its place at the same level (IV → ii, I → vi, IV → iv), and
# the other way (i → VI in minor, as the minor form of the false ending writes VI: maj7 at the colour level too)
MINOR_OF: dict[str, str] = {"": "m", "maj7": "m7", "maj9": "m9"}
MAJOR_OF: dict[str, str] = {"m": "", "m7": "maj7", "m9": "maj7"}
# Mode mixture in a major key, by degree: the quality of the chord there and its minor-mode variant (la, the sixth
# degree, lowered to le; IV's maj7 and maj9 also lower mi, the parallel minor's iv7 and iv9)
MIXTURE: dict[Interval, dict[str, str]] = {II: {"m": "dim", "m7": "m7♭5"}, V: {"7": "7♭9", "9": "7♭9"}, IV: MINOR_OF}
# The key's seven chords (12-note octave), by degree up from the major home in the scale's order: the triad and the
# seventh chord there (I, ii, iii, IV, V, vi, vii°; Imaj7, ii7, iii7, IVmaj7, V7, vi7, viiø7). A minor key's natural
# minor has the same seven notes, so the same chords.
DIATONIC: dict[Interval, tuple[str, str]] = {
    Interval(0): ("", "maj7"), Interval(2): ("m", "m7"), Interval(4): ("m", "m7"), Interval(5): ("", "maj7"),
    Interval(7): ("", "7"), Interval(9): ("m", "m7"), Interval(11): ("dim", "m7♭5")}
SCALE: tuple[Interval, ...] = tuple(DIATONIC)
# A diatonic fifth: four steps of the seven-note scale up (C to G, B to F)
SCALE_FIFTH = 4


class Rule(NamedTuple):
    """A way to make another chart: its id, its family, its name (a source's term or a plain description), its source
    in words, what it says in one sentence."""
    id: RuleId
    family: Group
    name: str
    source: str
    says: str


OMT = "Open Music Theory, version 2"
ROHRMEIER = 'Rohrmeier, "The Syntax of Jazz Harmony", Music Theory and Analysis 7(1), 2020'
TAGG = "Tagg, Everyday Tonality II"
RULES: tuple[Rule, ...] = (
    Rule("applied-v7", "adding", "applied V7", f'{OMT}, "Embellishing Chords", p. 552; {ROHRMEIER}, rule (9), p. 18',
         "Any chord can be preceded by its applied dominant seventh."),
    Rule("ii-v", "adding", "ii-V", f'{OMT}, "ii-V-I", pp. 546-547; "Embellishing Chords", pp. 551-552',
         "A chord can be preceded by its own ii-V, as a ii-V-I in its key; the ii m7 or ø7."),
    Rule("applied-ii", "adding", "applied ii",
         f'{OMT}, "Embellishing Chords", pp. 551-552; "ii-V-I", pp. 546-547',
         "A dominant-quality chord can be preceded by the m7 or ø7 chord a fifth above it, making a ii-V."),
    Rule("diatonic-fifth", "adding", "the diatonic fifth", f"{ROHRMEIER}, rule (5), p. 18",
         "A chord can be prepared by the chord of the key a diatonic fifth above it, as in ii-V-I."),
    Rule("plagal", "adding", "its IV (plagal)", f"{ROHRMEIER}, rule (13) and fn. 78, p. 19",
         "A chord can be prepared by its IV, a plagal step, rarer in jazz than in the blues."),
    Rule("leading-tone-before", "adding", "leading-tone diminished chord", f"{ROHRMEIER}, rule (8), p. 18",
         "A chord can be prepared by the diminished chord on its leading note, a half step below it."),
    Rule("iv-before-v", "adding", "IV before V", f"{ROHRMEIER}, rule (6), pp. 17-18",
         "The key's dominant can be prepared by IV (iv in a minor key)."),
    Rule("flat-vi-before-v", "adding", "♭VI before V", f"{ROHRMEIER}, rule (7), pp. 17-18",
         "The key's dominant can be prepared by ♭VI (VI in a minor key)."),
    Rule("common-tone-dim7", "adding", "common-tone diminished seventh",
         f'{OMT}, "Embellishing Chords", p. 553; "Common-Tone Chords", pp. 473-474; {ROHRMEIER}, rule (10), p. 19',
         "A major or dominant chord can be embellished by the diminished seventh chord that keeps its root, its other "
         "notes moving by step."),
    Rule("applied-seventh", "replacing", "applied chord as a substitution", f'{OMT}, "Substitutions", pp. 556-557',
         "In a move by fifth, the first chord can become the dominant seventh on its root, applied to the second."),
    Rule("tritone", "replacing", "tritone substitution",
         f'{OMT}, "Substitutions", p. 558; {ROHRMEIER}, rule (18), p. 22',
         "A dominant seventh chord can be replaced by the dominant seventh chord a tritone away."),
    Rule("mode-mixture", "replacing", "mode mixture",
         f'{OMT}, "Substitutions", pp. 557-558, the minor iv, p. 609; {ROHRMEIER}, rule (20), p. 23',
         "In a major key, a chord can be replaced by its minor-mode variant, with the same function: ii7 by iiø7, V7 by "
         "V7♭9, IV by iv."),
    Rule("leading-tone", "replacing", "leading-tone chord", f'{OMT}, "Prolongation at Phrase Beginnings using the '
         'Leading-Tone Chord", pp. 414-415', "The leading-tone chord can take the place of V or V7."),
    Rule("ii-for-iv", "replacing", "ii in place of IV", f'{OMT}, "Predominant Seventh Chords", p. 437; "Four-Chord '
         'Schemas", pp. 612-613', "ii shares IV's function before V and can take its place."),
    Rule("flat-vii-for-v", "replacing", "backdoor dominant; ♭VII in place of V",
         f'{ROHRMEIER}, rule (19), pp. 22-23; {OMT}, "Modal Schemas", p. 628',
         "A dominant seventh can become the backdoor dominant, a whole step below the major chord it goes to; ♭VII, "
         "with dominant function, can take the place of V."),
    Rule("v-for-flat-vii", "replacing", "V in place of VII", f'{OMT}, "Four-Chord Schemas", p. 616',
         "In a minor key, V can take the place of VII going to i: the same function, another colour."),
    Rule("interrupted", "replacing", "interrupted cadence", f"{TAGG}, p. 260",
         "After the dominant, the home chord can be replaced by a close chord, most often vi (VI in a minor key)."),
    Rule("eleven", "replacing", "eleven chord", f"{TAGG}, pp. 306, 350",
         "The eleven chord, IV or ii7 over the dominant's root, can take the place of a dominant."),
    Rule("rotation", "rotating", "rotation", f'{OMT}, "Four-Chord Schemas", pp. 612-613, 616',
         "A loop can start on another of its chords and go through the same succession."),
)
BY_ID: dict[RuleId, Rule] = {r.id: r for r in RULES}


class Option(NamedTuple):
    """A rule usable on a chart: the rule, the index `at` of the chord it acts on (the chord the chords are put in
    front of, the chord replaced, the chord a rotation starts on), and the chords it gives (those put in front, the
    chord put in place; none for a rotation)."""
    rule: RuleId
    at: int
    gives: tuple[Chord, ...]


class Varied(NamedTuple):
    """A new chart and the indices in it of the chords added or put in place (none for a rotation)."""
    chart: tuple[Chord, ...]
    changed: tuple[int, ...]


def _plus(root: Interval, d: Interval) -> Interval:
    """The distance up from the major home of the note `d` above the note `root`."""
    return between(HOME, up(up(HOME, root), d))


def _dist(a: Interval, b: Interval) -> Interval:
    """The distance up from the note a to the note b, both up from the major home."""
    return between(up(HOME, a), up(HOME, b))


@cache
def _quality_family(quality: str) -> moves.Family | None:
    return moves.family(moves.tones(quality))


def _family(c: Chord) -> moves.Family | None:
    return _quality_family(c.quality)


def _plain_major(c: Chord) -> bool:
    """A major chord with no major seventh: a triad, or with a sixth or an added ninth (not a maj7 chord)."""
    return _family(c) == "major" and MAJOR_SEVENTH not in moves.tones(c.quality)


def _v_of(c: Chord, after: Chord | None) -> bool:
    """Whether c is the V or V7 of the chord after it, as the finder reads one by c's own notes (`moves._triad_applies`):
    a dominant a fifth above it, or a plain major chord a fifth above it that holds a note outside the major home's scale
    or is V of the home going to its I."""
    if after is None or _dist(c.root, after.root) != FOURTH:
        return False
    if _family(c) == "dominant":
        return True
    seen = moves._seen(HOME, moves._chart_of([c])[0])
    fam = _family(after)
    return fam is not None and moves._triad_applies(seen, moves.Reading(after.root, fam, after.root))


def _held_bass(c: Chord, quality: str) -> Interval | None:
    """The bass of c kept under a chord of `quality` on the same root when that chord holds it, else none (root
    position)."""
    if c.bass is None or _dist(c.root, c.bass) not in moves.tones(quality):
        return None
    return c.bass


def _around(chart: Sequence[Chord], i: int, loop: bool) -> tuple[Chord | None, Chord | None]:
    """The chord before chord i and the chord after it (with `loop`, round the end)."""
    n = len(chart)

    def at(j: int) -> Chord | None:
        if 0 <= j < n:
            return chart[j]
        return chart[j % n] if loop else None
    return at(i - 1), at(i + 1)


def _is(c: Chord | None, root: Interval, families: Sequence[str]) -> bool:
    return c is not None and c.root == root and _family(c) in families


def _seventh(c: Chord) -> bool:
    """Whether c has four notes or more: a rule naming a degree writes a seventh chord before it, else a triad."""
    return len(moves.tones(c.quality)) >= 4


def diatonic_fifth(root: Interval) -> Interval | None:
    """The degree of the key a diatonic fifth above `root` (four scale steps up), or None when `root` is not a note
    of the key: G for C, F for B."""
    if root not in SCALE:
        return None
    return SCALE[(SCALE.index(root) + SCALE_FIFTH) % len(SCALE)]


def _degree_chord(root: Interval, seventh: bool) -> Chord:
    """The key's chord on a degree of it, as a triad or a seventh chord."""
    return Chord(root, DIATONIC[root][1 if seventh else 0])


def _gives(rule: RuleId, c: Chord, before: Chord | None, after: Chord | None, minor: bool) -> tuple[Chord, ...] | None:
    """What `rule` gives on the chord c (the chord before it, the chord after it), the key minor or not; None where it
    is not offered."""
    fam = _family(c)
    if rule == "applied-v7":
        new = Chord(_plus(c.root, FIFTH), "7")
        return None if fam is None or (before is not None and _v_of(before, c)) else (new,)
    if rule == "applied-ii":
        ii = Chord(_plus(c.root, FIFTH), "m7♭5" if _is(after, _plus(c.root, FOURTH), ("minor",)) else "m7")
        return (ii,) if fam == "dominant" and not _is(before, ii.root, ("minor", "half-diminished")) else None
    if rule == "ii-v":
        ii, v = Chord(_plus(c.root, II), "m7♭5" if fam == "minor" else "m7"), Chord(_plus(c.root, FIFTH), "7")
        if fam not in ("major", "minor", "dominant") or (before is not None and _v_of(before, c)) \
                or _is(before, ii.root, ("minor", "half-diminished")):
            return None
        return ii, v
    if rule == "diatonic-fifth":
        above = diatonic_fifth(c.root)
        return None if fam is None or above is None else (_degree_chord(above, _seventh(c)),)
    if rule == "plagal":
        if fam not in ("major", "minor", "dominant"):
            return None
        q = ("m7" if _seventh(c) else "m") if fam == "minor" else ("maj7" if _seventh(c) else "")
        return (Chord(_plus(c.root, FOURTH), q),)
    if rule == "leading-tone-before":
        ok = fam in ("major", "minor", "dominant") and not (before is not None and _v_of(before, c))
        return (Chord(_plus(c.root, MAJOR_SEVENTH), "dim7" if _seventh(c) else "dim"),) if ok else None
    if rule in ("iv-before-v", "flat-vi-before-v"):
        if c.root != (MINOR_V if minor else V) or fam not in ("major", "dominant", "suspended"):
            return None
        if rule == "iv-before-v":
            return (_degree_chord(MINOR_IV, _seventh(c)) if minor else _degree_chord(IV, _seventh(c)),)
        return (_degree_chord(MINOR_VI, _seventh(c)) if minor else Chord(FLAT_VI, "maj7" if _seventh(c) else ""),)
    if rule == "common-tone-dim7":
        dim = Chord(c.root, "dim7")
        return (dim,) if fam in ("major", "dominant") and not _is(before, c.root, ("diminished",)) else None
    if rule == "applied-seventh":
        ok = fam is not None and fam != "dominant" and after is not None and _dist(c.root, after.root) == FOURTH
        return (Chord(c.root, "7", _held_bass(c, "7")),) if ok else None
    if rule == "tritone":
        return (Chord(_plus(c.root, TRITONE), c.quality),) if fam == "dominant" else None
    if rule == "mode-mixture":
        to = MIXTURE.get(c.root, {}).get(c.quality)
        return None if minor or to is None else (Chord(c.root, to, _held_bass(c, to)),)
    if rule == "leading-tone":
        if not _v_of(c, after):
            return None
        if fam == "dominant":
            return (Chord(_plus(c.root, MAJOR_THIRD), "dim7"),)
        return (Chord(_plus(c.root, MAJOR_THIRD), "dim", _plus(c.root, FIFTH)),)  # first inversion: V's fifth below
    if rule == "ii-for-iv":
        to = MINOR_OF.get(c.quality)
        ok = not minor and c.root == IV and to is not None and _is(after, V, ("major", "dominant", "suspended"))
        return (Chord(II, to),) if ok and to is not None else None
    if rule == "flat-vii-for-v":
        if after is None or _dist(c.root, after.root) != FOURTH or _family(after) != "major":
            return None
        if fam == "dominant":
            return (Chord(moves._minus(after.root, WHOLE_STEP), c.quality),)
        home_v = not minor and c.root == V and after.root == HOME_ROOT and _plain_major(c)
        return (Chord(FLAT_VII, c.quality),) if home_v else None
    if rule == "v-for-flat-vii":
        ok = minor and c.root == MINOR_VII and _plain_major(c) and _is(after, MINOR_HOME, ("minor",))
        return (Chord(MINOR_V, c.quality),) if ok else None
    if rule == "interrupted":
        v_root, home, to_root, table = (MINOR_V, MINOR_HOME, MINOR_VI, MAJOR_OF) if minor else (V, HOME_ROOT, VI, MINOR_OF)
        to = table.get(c.quality)
        ok = (c.root == home and to is not None and before is not None and before.root == v_root
              and (_family(before) == "dominant" or _plain_major(before)))
        return (Chord(to_root, to),) if ok and to is not None else None
    if rule == "eleven":
        if not _v_of(c, after):
            return None
        if fam == "dominant":
            return (Chord(_plus(c.root, FIFTH), "m7", c.root),)  # ii7 over V's root: Dm7/G
        return (Chord(_plus(c.root, MINOR_SEVENTH), "", c.root),)  # IV over V's root: F/G
    return None


def _other(rule: RuleId, c: Chord, before: Chord | None, after: Chord | None, minor: bool) -> tuple[Chord, ...] | None:
    """The second form a rule gives on the chord c, after `_gives`'s: the applied ii and the ii-V with the ii of the
    other quality, m7 for ø7 and ø7 for m7 ("the mi7 or ø7 chord a fifth above it", Open Music Theory p. 551); None for
    every other rule."""
    if rule not in ("applied-ii", "ii-v"):
        return None
    first = _gives(rule, c, before, after, minor)
    if first is None:
        return None
    ii = first[0]
    return (Chord(ii.root, "m7" if ii.quality == "m7♭5" else "m7♭5"), *first[1:])


def _forms(rule: RuleId, c: Chord, before: Chord | None, after: Chord | None, minor: bool) -> list[tuple[Chord, ...]]:
    """What a rule gives on the chord c, each form in its order (one, or two for the applied ii and the ii-V)."""
    return [g for g in (_gives(rule, c, before, after, minor), _other(rule, c, before, after, minor)) if g is not None]


def _played_twice(family: Group, gives: Sequence[Chord], before: Chord | None, after: Chord | None) -> bool:
    """Whether a step would play a chord twice: a replacing rule's chord equal to the chord before or the chord after
    the one it replaces (C Am F G as a loop: C replaced by Am, the interrupted cadence, gives Am Am F G), or the first
    chord an adding rule puts in front equal to the chord already before (F G: F, IV before V, again)."""
    if family == "adding":
        return bool(gives) and gives[0] == before
    return family == "replacing" and any(g in (before, after) for g in gives)


def options(chart: Sequence[Chord], home_minor: bool = False, loop: bool = False) -> list[Option]:
    """Every rule at every place of the chart where it can be used, by rule (in the order of RULES), then by place. A
    chart is written up from its major home, as the catalogue writes its moves; `home_minor`: the key is minor (its home
    the minor home, a minor third below); `loop`: the chart is a loop, the chord before the first is the last, and a
    rotation is offered from each chord but the first. A replacement equal to the chord before or after the chord it
    replaces (with `loop`, round the end), or chords added whose first is the chord already before, are left out: they
    would only play a chord twice (`_played_twice`). An adding option giving the very chords an adding option listed
    before it gives at the same place is left out (`_first_only`): the rule listed first, the more specific, keeps it."""
    out = []
    for rule in RULES:
        for i, c in enumerate(chart):
            if rule.id == "rotation":
                if loop and i > 0:
                    out.append(Option("rotation", i, ()))
                continue
            before, after = _around(chart, i, loop)
            for gives in _forms(rule.id, c, before, after, home_minor):
                if not _played_twice(rule.family, gives, before, after):
                    out.append(Option(rule.id, i, gives))
    return _first_only(out)


def _first_only(found: Sequence[Option]) -> list[Option]:
    """The options without an adding option that gives the chords an earlier adding option gives at the same place."""
    out: list[Option] = []
    for o in found:
        if BY_ID[o.rule].family == "adding" and any(BY_ID[p.rule].family == "adding" and (p.at, p.gives) == (o.at, o.gives)
                                                    for p in out):
            continue
        out.append(o)
    return out


def apply(chart: Sequence[Chord], option: Option) -> Varied:
    """The chart the option gives: the chords put in front of chord `at`, or in its place, or the chart started on it;
    with the indices of the chords added or put in place."""
    at, gives, family = option.at, option.gives, BY_ID[option.rule].family
    if family == "adding":
        return Varied((*chart[:at], *gives, *chart[at:]), tuple(range(at, at + len(gives))))
    if family == "replacing":
        return Varied((*chart[:at], *gives, *chart[at + 1:]), (at,))
    return Varied((*chart[at:], *chart[:at]), ())


def rotations(chart: Sequence[Chord]) -> list[tuple[Chord, ...]]:
    """The loop started on each of its chords but the first, in order: C Am F G gives Am F G C, F G C Am, G C Am F."""
    return [(*chart[k:], *chart[:k]) for k in range(1, len(chart))]


# ---------- the ladder: a loop jazzed up a rung at a time ----------

RungId = Literal["triads", "sevenths", "ii-v", "tritone", "ninths"]
RUNG_IDS: tuple[RungId, ...] = get_args(RungId)
# The ninth a seventh chord takes on the top rung, where the key holds it (12-note octave: the qualities)
NINTH_OF: dict[str, str] = {"maj7": "maj9", "m7": "m9", "7": "9"}


class Rung(NamedTuple):
    """A rung of the ladder: its id, its chart, and the indices in it of the chords added or changed from the rung
    below."""
    id: RungId
    chart: tuple[Chord, ...]
    changed: tuple[int, ...]


def key_seventh(c: Chord, after: Chord | None) -> Chord:
    """A triad as the seventh chord on its root (`ladder`'s first rung): on a degree of the key with the key's triad
    there, the key's seventh chord (`DIATONIC`: C → Cmaj7, Dm → Dm7, G → G7, B° → Bø7); off the key, a major triad a
    fifth above the chord after it becomes a dominant seventh (E before Am → E7), another major triad a maj7, a minor
    triad a m7, a diminished triad a diminished seventh. Any other chord is kept. The bass is kept when the new chord
    holds it."""
    if c.quality not in ("", "m", "dim"):
        return c
    if DIATONIC.get(c.root, ("?",))[0] == c.quality:
        q = DIATONIC[c.root][1]
    elif c.quality == "":
        q = "7" if after is not None and _dist(c.root, after.root) == FOURTH else "maj7"
    else:
        q = "m7" if c.quality == "m" else "dim7"
    return Chord(c.root, q, _held_bass(c, q))


def ninth_of(c: Chord) -> Chord:
    """A maj7, m7 or dominant seventh chord with its ninth added where the key holds it (`ladder`'s top rung: Cmaj7 →
    Cmaj9, Dm7 → Dm9, G7 → G9; Em7 is kept, its ninth F♯ is not in C major, nor E7's). A ninth that is a note of the
    key is one of the chord's tensions in the key, never an avoid note: no chord of these holds the note a half step
    below it (`shapes.tensions`). Any other chord is kept."""
    q = NINTH_OF.get(c.quality)
    if q is None or _plus(c.root, WHOLE_STEP) not in SCALE:
        return c
    return Chord(c.root, q, _held_bass(c, q))


def _replaced(chart: Sequence[Chord], new: Sequence[Chord]) -> tuple[int, ...]:
    return tuple(i for i, (a, b) in enumerate(zip(chart, new, strict=True)) if a != b)


def ladder(chart: Sequence[Chord], home_minor: bool = False, loop: bool = False) -> list[Rung]:
    """A chart jazzed up one rung at a time, each rung made from the one below: (1) the triads as it is; (2) sevenths,
    each triad as its seventh chord (`key_seventh`, with the chord after it); (3) the ii-V of each chord put in front of
    it where the ii-V rule offers one (`_gives("ii-v")`, its first form, the ii of the chord's own mode; not where the
    chord before is already its V or its ii, nor where it would play a chord twice); in a loop the ii-V of the first
    chord goes at the end, in the time of the last; (4) each dominant seventh a fifth above the chord after it replaced
    by its tritone substitute, all at once, each against the chords of the rung below (not where it would play a chord
    twice); (5) ninths, where the key holds them (`ninth_of`). C Am F G as a loop: C Am F G; Cmaj7 Am7 Fmaj7 G7; Cmaj7
    Bø7 E7 Am7 Gm7 C7 Fmaj7 Am7 D7 G7; Cmaj7 Bø7 B♭7 Am7 Gm7 G♭7 Fmaj7 Am7 A♭7 D♭7; Cmaj9 Bø7 B♭9 Am9 Gm9 G♭7 Fmaj9
    Am9 A♭7 D♭7. The order is that of the rules' sources (sevenths, applied ii-Vs, then their substitutes, then
    colour); each rung adds one idea, so each can be heard against the one below."""
    rungs = [Rung("triads", tuple(chart), ())]
    sev = tuple(key_seventh(c, _around(chart, i, loop)[1]) for i, c in enumerate(chart))
    rungs.append(Rung("sevenths", sev, _replaced(chart, sev)))
    adds: list[tuple[Chord, ...]] = []
    for i, c in enumerate(sev):
        before, after = _around(sev, i, loop)
        g = _gives("ii-v", c, before, after, home_minor)
        adds.append(() if g is None or _played_twice("adding", g, before, after) else g)
    items: list[tuple[Chord, bool]] = []
    for i, c in enumerate(sev):
        if not (loop and i == 0):
            items += [(a, True) for a in adds[i]]
        items.append((c, False))
    if loop and sev:
        items += [(a, True) for a in adds[0]]
    two = tuple(c for c, _ in items)
    rungs.append(Rung("ii-v", two, tuple(k for k, (_, added) in enumerate(items) if added)))
    subs = []
    for i, c in enumerate(two):
        before, after = _around(two, i, loop)
        g = _gives("tritone", c, before, after, home_minor)
        fifth_down = after is not None and _dist(c.root, after.root) == FOURTH
        subs.append(g[0] if g is not None and fifth_down and not _played_twice("replacing", g, before, after) else c)
    three = tuple(subs)
    rungs.append(Rung("tritone", three, _replaced(two, three)))
    four = tuple(ninth_of(c) for c in three)
    rungs.append(Rung("ninths", four, _replaced(three, four)))
    return rungs


# ---------- progressions to start from ----------

class Start(NamedTuple):
    """A progression to start from, made up for the guide (docs/moves.html, "Making another progression from one"),
    at the three levels of the catalogue (triads, sevenths, colour), written up from the major home; `loop`: played
    round, `minor`: the key read as minor (its chords from the minor home, A minor for C)."""
    name: str
    loop: bool
    minor: bool
    tri: tuple[Chord, ...]
    sev: tuple[Chord, ...]
    col: tuple[Chord, ...]

    def at(self, level: moves.Level) -> tuple[Chord, ...]:
        return {"tri": self.tri, "sev": self.sev, "col": self.col}[level]


def _start(name: str, loop: bool, minor: bool, roots: Sequence[int], *levels: Sequence[str]) -> Start:
    tri, sev, col = (tuple(Chord(Interval(r), q) for r, q in zip(roots, qs, strict=True)) for qs in levels)
    return Start(name, loop, minor, tri, sev, col)


# Made up (no piece's): home and IV; two four-chord loops of the major key; the ii-V-I; a minor loop i iv V (A minor
# for C: A, D, E up from C). The colour level adds ninths, and a thirteenth or a ♭9 on V where the catalogue does
STARTS: tuple[Start, ...] = (
    _start("Home, then IV", False, False, (0, 5), ("", ""), ("maj7", "maj7"), ("maj9", "maj9")),
    _start("I vi IV V, as a loop", True, False, (0, 9, 5, 7), ("", "m", "", ""), ("maj7", "m7", "maj7", "7"),
           ("maj9", "m9", "maj9", "9")),
    _start("ii V I", False, False, (2, 7, 0), ("m", "", ""), ("m7", "7", "maj7"), ("m9", "13", "maj9")),
    _start("I V vi IV, as a loop", True, False, (0, 7, 9, 5), ("", "", "m", ""), ("maj7", "7", "m7", "maj7"),
           ("maj9", "9", "m9", "maj9")),
    _start("i iv V in a minor key, as a loop", True, True, (9, 2, 4), ("m", "m", ""), ("m7", "m7", "7"),
           ("m9", "m9", "7♭9")),
)
def qualities_reached() -> list[str]:
    """Every quality a chart made from the starts, or typed by name, can hold, sorted: the qualities a chord name is
    read as (moves.NAMED_QUALITIES). They hold the starts' own, those a rule writes and those of the tables (MIXTURE,
    MINOR_OF, MAJOR_OF, DIATONIC), as the properties check; a rule that keeps a quality keeps one of these."""
    return sorted(moves.NAMED_QUALITIES)


def starts_data() -> list[dict[str, object]]:
    """The starts as plain data for the guide's block (`moves.as_json`): name, loop, minor, the chords at each level."""
    return [{"name": s.name, "loop": s.loop, "minor": s.minor,
             **{level: [[int(c.root), c.quality, None if c.bass is None else int(c.bass)] for c in s.at(level)]
                for level in moves.LEVELS}} for s in STARTS]


# ---------- a start typed by name ----------

# What separates the names of a typed progression: spaces, commas, bars and arrows
NAME_SEPARATORS = re.compile(r"(?:->|=>|→|[|,\s])+")


def typed_chart(text: str, home: PitchClass) -> tuple[list[Chord], list[str]]:
    """The chords of a progression typed by name ('Cmaj7 Fmaj7', 'Am | Dm -> E7', 'Bb/D, E7(b9)'), each written up from
    the major home `home` (the key the page shows), and the names that could not be read: a name chordname.read does
    not read ('N.C.', 'H7', 'C/'), or whose quality is not in our tables (`moves.name_quality`: 'Cxyz', 'C7alt'). A
    name is absolute: its root is a note, not a degree; a chord left unread is not guessed."""
    chart: list[Chord] = []
    unread: list[str] = []
    for word in (w for w in NAME_SEPARATORS.split(text) if w):
        name = chordname.read(word)
        quality = None if name is None else moves.name_quality(name)
        if name is None or quality is None:
            unread.append(word)
            continue
        chart.append(Chord(between(home, name.root), quality, None if name.bass is None else between(home, name.bass)))
    return chart, unread


# ---------- words ----------

# The numerals the words of IV and ♭VI before V give, in a major key and in a minor key
BEFORE_V: dict[RuleId, tuple[str, str]] = {"iv-before-v": ("IV", "iv"), "flat-vi-before-v": ("♭VI", "VI")}
# The words after the second form of the ii, by the quality of its ii: the form of the other mode (p. 546)
OTHER_FORM: dict[str, str] = {"m7": "its ii as in a major key", "m7♭5": "its ii as in a minor key"}

WHAT: dict[RuleId, str] = {
    "applied-v7": "the applied V7 of {target}", "applied-ii": "the applied ii of {target}",
    "ii-v": "the ii-V of {target}", "common-tone-dim7": "the common-tone diminished seventh of {target}",
    "diatonic-fifth": "the diatonic fifth of {target}", "plagal": "the IV of {target}, a plagal step",
    "leading-tone-before": "the leading-tone diminished chord of {target}", "iv-before-v": "{numeral} before V",
    "flat-vi-before-v": "{numeral} before V",
    "applied-seventh": "the dominant seventh on its root, applied to {after}", "tritone": "its tritone substitute",
    "mode-mixture": "its minor-mode variant, by mode mixture", "leading-tone": "the leading-tone chord of {after}",
    "ii-for-iv": "ii in place of IV", "interrupted": "the interrupted cadence, {numeral}",
    "eleven": "the eleven chord on its root"}


def form_words(chart: Sequence[Chord], option: Option, home_minor: bool = False, loop: bool = False) -> str:
    """Which form of the ii an option is, when it is the second of the applied ii or the ii-V ("its ii as in a major
    key" for a m7 ii, "its ii as in a minor key" for a ø7 one), else "": the row of a step says it beside the rule."""
    if option.rule not in ("applied-ii", "ii-v"):
        return ""
    before, after = _around(chart, option.at, loop)
    first = _gives(option.rule, chart[option.at], before, after, home_minor)
    return "" if option.gives == first else OTHER_FORM[option.gives[0].quality]


def words(home_name: str, chart: Sequence[Chord], option: Option, home_minor: bool = False, loop: bool = False) -> str:
    """The option in words, in the major key `home_name` (one of moves.KEYS), each chord named as `moves.spelled` names
    it: "C7 added before F: the applied V7 of F", "G7 replaced by D♭7: its tritone substitute", "G7 replaced by B♭7:
    the backdoor dominant of C", "the loop started on Am: Am F G C". The second form of the ii says which it is: "Em7
    A7 added before Dm7: the ii-V of Dm7, its ii as in a major key" (the first, Em7♭5 A7, says nothing more)."""
    def name(c: Chord) -> str:
        return moves.spelled(home_name, c)
    if option.rule == "rotation":
        return f"the loop started on {name(chart[option.at])}: {' '.join(name(c) for c in apply(chart, option).chart)}"
    c = chart[option.at]
    before, after = _around(chart, option.at, loop)
    if option.rule in BEFORE_V:
        what = WHAT[option.rule].format(numeral=BEFORE_V[option.rule][1 if home_minor else 0])
    elif option.rule == "flat-vii-for-v":
        assert after is not None
        what = f"the backdoor dominant of {name(after)}" if _family(c) == "dominant" else "♭VII in place of V"
    elif option.rule == "v-for-flat-vii":
        what = "V in place of VII"
    else:
        what = WHAT[option.rule].format(target=name(c), after="" if after is None else name(after),
                                        numeral="VI in place of i" if home_minor else "vi in place of I")
    if form := form_words(chart, option, home_minor, loop):
        what += ", " + form
    new = " ".join(name(g) for g in option.gives)
    if BY_ID[option.rule].family == "adding":
        return f"{new} added before {name(c)}: {what}"
    return f"{name(c)} replaced by {new}: {what}"


# ---------- tied to the applied chords the finder reads ----------

class ReadBack(NamedTuple):
    """What the finder (`moves.applied_by_chord`) reads on the new chart: the kinds the chords added or put in place
    were made as (`expected`), the kinds it reads on them (`got`), and the indices in the chart given of the chords
    whose being left changed (the chord replaced counted as itself)."""
    expected: tuple[AppliedKind, ...]
    got: tuple[AppliedKind | None, ...]
    changed: tuple[int, ...]

    @property
    def reads(self) -> bool:
        """The chords added or put in place read as the kinds they were made as."""
        return self.got == self.expected

    @property
    def same_left(self) -> bool:
        """They read so, and the chords left are the chords left before."""
        return self.reads and not self.changed


# The kinds the chords an adding rule puts in front are made as
ADDED_KINDS: dict[RuleId, tuple[AppliedKind, ...]] = {
    "applied-v7": ("applied dominant",), "applied-ii": ("applied ii",), "ii-v": ("applied ii", "applied dominant"),
    "leading-tone-before": ("applied dominant",)}
# Not read by the finder, which has no kind for them: IV in front (the plagal step), IV and ♭VI before V, the diatonic
# fifth before a chord that is not a dominant (Am7 before Dm7); the diatonic fifth before a dominant is a minor or
# half-diminished chord a fifth above it, read as its applied ii (`read_back` ties it so)
# The kind a chord put in place of an applied dominant is made as
REPLACED_KINDS: dict[RuleId, AppliedKind] = {"tritone": "tritone substitute", "leading-tone": "applied dominant",
                                            "flat-vii-for-v": "backdoor dominant", "eleven": "applied dominant"}


def _kinds(chart: Sequence[Chord], minor: bool, loop: bool) -> list[AppliedKind | None]:
    """The applied kind of each chord of the chart (held chords take the kind of the chord they hold)."""
    cs = moves._chart_of(chart)
    merged = moves._merge([moves._seen(HOME, c) for c in cs])
    found = moves.applied_by_chord(cs, HOME, loop, minor)
    out: list[AppliedKind | None] = []
    for a, (_, first, end) in zip(found, merged, strict=True):
        out += [None if a is None else a.kind] * (end - first)
    return out


def read_back(chart: Sequence[Chord], option: Option, home_minor: bool = False, loop: bool = False) -> ReadBack | None:
    """For an option of applied-v7, applied-ii, ii-v, leading-tone-before, of diatonic-fifth before a dominant when it
    gives a minor or half-diminished chord, and of tritone, leading-tone, flat-vii-for-v (a dominant) and eleven on a
    chord the finder reads as an applied dominant: what the finder reads on the new chart (`ReadBack`); None for another
    option. A chord held (two equal chords in a row) counts as one, as the finder merges it."""
    before = _kinds(chart, home_minor, loop)
    varied = apply(chart, option)
    after = _kinds(varied.chart, home_minor, loop)
    ii_fifth = (option.rule == "diatonic-fifth" and _family(chart[option.at]) == "dominant"
                and _family(option.gives[0]) in ("minor", "half-diminished"))
    if option.rule in ADDED_KINDS or ii_fifth:
        expected = ("applied ii",) if ii_fifth else ADDED_KINDS[option.rule]
        kept = [i if i < option.at else i + len(option.gives) for i in range(len(chart))]
    elif option.rule in REPLACED_KINDS and before[option.at] == "applied dominant" and (
            option.rule != "flat-vii-for-v" or _family(chart[option.at]) == "dominant"):
        expected = (REPLACED_KINDS[option.rule],)
        kept = list(range(len(chart)))
    else:
        return None
    got = tuple(after[i] for i in varied.changed)
    changed = tuple(i for i, j in enumerate(kept) if (before[i] is None) != (after[j] is None))
    return ReadBack(expected, got, changed)
