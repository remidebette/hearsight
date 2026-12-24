"""Stock progressions of pop, rock, soul and blues, and the chord each would play next: what the sketchpad's "What
songs do next" reads (docs/sketch.html).

A schema is a stock progression that stays recognisable under variation (*Open Music Theory*, version 2, the pop
schemas, pp. 605-643). SCHEMAS names each in numerals above its home note, with where it is described; a loop is the
same schema begun on any of its chords (its rotations), a cadence is heard once, from its first chord to its last.

What comes next (`next_in_schemas`): the chords played so far, a chord held counted once, are laid against each schema
of the key's kind (major or minor). Where the last chords played are chords of the schema in its order, the schema's
following chord is offered: the more chords in a row agree the earlier it comes, then the more schemas agree with that
many, then the earlier the first of them stands in SCHEMAS.
Chords are compared by their root and family (C, Cmaj7 and C7 are one; Csus4 and C5, with no third, agree with either),
so a loop in triads and the same loop in sevenths are the same schema.

The chord offered is as rich as the one it follows (`dressed`): a triad after a triad, a power chord after a power
chord, a seventh chord after a seventh chord: the schema's own when it is written with one (the blues), else the key's
(variations.key_seventh). A chord already played comes back as it was (C7 in a blues, not Cmaj7).

How often songs go there (`next_chords`). NEXT_COUNTS (hearsight/next_data.py, written by scripts/next_count.py) holds,
for real songs, how many go from one chord, or from two in a row, to each next one, in numerals above the home note:
199 rock songs (the Rock Corpus: T. de Clercq and D. Temperley, "A corpus analysis of rock harmony", Popular Music 30(1),
2011) and the songs of the Billboard Hot 100, 1958-1991 (McGill Billboard: J. A. Burgoyne, J. Wild and I. Fujinaga, ISMIR
2011), both from ChoCo (J. de Berardinis et al., Scientific Data 10, 2023, CC BY 4.0). A song counts once for each way it
goes, however often it plays it. The last two chords are looked up, or the last one alone when under MIN_AMONG songs play
the two. The chords counted come first, the most songs first; one no schema gives is added when at least a tenth of the
songs go there; the schemas' chords with no count follow in their own order. Rock reads the Rock Corpus, pop the Billboard
songs, no style both. Soul, neo soul and blues read users' charts by the artists' genres (Chordonomicon: S. Kantarelis et
al., arXiv 2410.22046, 2024, CC BY-NC 4.0: 3597, 1068 and 2860 songs), where each song's home is guessed, not given.
After a power chord the roots alone are counted, whatever the songs' chords on them, and each root comes once; after a sus chord nothing is.

Why they go there (`borrowed_pull`): one reason in the words of the key, the borrowed dominant. A major chord whose third
is outside the key goes a fifth down to a chord of the key, the third climbing a half step to its root: in C and in A
minor D to G (F♯ to G), E to Am, A to Dm, B to Em, and no other. It is the applied dominant ("a chord altered from the
key": Open Music Theory, "Tonicization", p. 447; moves.py reads it in a chart); that songs go there more than other rules
say is measured in scripts/theory_songs.py.

The other reason (`phrase_step`), in a major key: its chords go in the order of a phrase, away from home and back to it. iii and vi (the
weak predominants) lead away and go to ii or IV (the strong ones), which prepare the dominant, V: in C, Em or Am to Dm or F, Dm or F to G.
*Open Music Theory*, version 2, "Introduction to Harmony, Cadences, and Phrase Endings", pp. 376-384, "The Mediant Harmonizing Mi in the
Bass", pp. 433-435, and "La in the Bass at Beginnings, Middles, and Endings", pp. 426-432. Songs above a minor home do not show it
(scripts/theory_songs.py), so it is not said there.

Sources. The pop and rock ones: *Open Music Theory*; N. Biamonte, "Triadic Modal and Pentatonic Patterns in Rock
Music", Music Theory Spectrum 32(2) 2010; D. Temperley, *The Musical Language of Rock*, Oxford UP 2018; P. Tagg,
*Everyday Tonality II*, 2014 (his two-chord shuttles pp. 371-400, his loops pp. 401-450). The blues: M. Levine, *The
Jazz Theory Book*, Sher Music 1995, ch. 10. Generic progressions, not songs.

What is ours, not the books': the styles each schema is listed under (Tagg says that a shuttle between I and V is
absent from gospel, soul and blues, p. 400, and names the I ♭VII IV loop in a soul tune, pp. 431, 449; the rest is our
reading), the group "neo soul" (ii-V chains and applied dominants, whose rules have sources, put together under that
name by us), the ranking, and the dressing.

Limits: the 12-note clock (the numerals name its notes); no rhythm: how long each chord lasts is not read. The counts are
of triads (a seventh is folded in, a sus or power chord in a song breaks its chain), of songs in English, most from before
1992 for rock and pop; a home is minor when its minor chord is played longer than its major one (ours: the rock and pop sets do not say; guessed with the home in the third).
"""

import re
from collections import defaultdict
from collections.abc import Collection, Mapping, Sequence
from typing import Literal, NamedTuple

from hearsight import moves, theory
from hearsight.moves import MAJOR_SEVENTH, MINOR_HOME, Chord
from hearsight.next_data import NEXT_COUNTS
from hearsight.pitch import FIFTH, FLAT_FIFTH, MAJOR_THIRD, MINOR_THIRD, Interval, between, up
from hearsight.variations import SCALE, key_seventh

Style = Literal["pop", "rock", "soul", "neo soul", "blues"]
STYLES: tuple[Style, ...] = ("pop", "rock", "soul", "neo soul", "blues")   # "soul": soul and funk
ThirdFamily = Literal["maj", "min", "dim", "open"]
Heard = tuple[Interval, ThirdFamily]   # a chord as compared: its root as a distance, its family

OMT = "Open Music Theory, version 2, the pop schemas, pp. 605-643"
TAGG = "P. Tagg, Everyday Tonality II (2014)"
BIAMONTE = "N. Biamonte, Music Theory Spectrum 32(2) (2010)"
ROCK = "D. Temperley, The Musical Language of Rock (2018)"
LEVINE = "M. Levine, The Jazz Theory Book (1995)"
OURS = "Open Music Theory, version 2, \"ii-V-I\", pp. 546-547, and \"Embellishing Chords\", p. 552; listed as neo soul by us"


class Schema(NamedTuple):
    """A stock progression: its name, its numerals above the home note, whether the home chord is minor, whether it goes
    round (a loop) or is heard once, the styles it is listed under, its source."""
    name: str
    numerals: str
    minor: bool
    loop: bool
    styles: tuple[Style, ...]
    source: str

    @property
    def chords(self) -> tuple[tuple[Interval, str], ...]:
        """Each chord as (distance above the home note, quality)."""
        return tuple(_read(word) for word in self.numerals.split())


SCHEMAS: tuple[Schema, ...] = (
    Schema("doo-wop", "I vi IV V", False, True, ("pop", "soul"), OMT),
    Schema("singer/songwriter", "I V vi IV", False, True, ("pop", "rock"), OMT),
    Schema("hopscotch", "IV V vi I", False, True, ("pop",), OMT),
    Schema("circle of fifths", "vi ii V I", False, True, ("pop", "soul"), OMT),
    Schema("three-chord loop", "I IV V", False, True, ("pop", "rock"), f"{TAGG}, pp. 448-450"),
    Schema("three-chord loop, backwards", "V IV I", False, True, ("rock", "blues"), f"{TAGG}, pp. 426-429"),
    Schema("plagal shuttle", "I IV", False, True, ("rock", "soul", "blues"), f"{TAGG}, pp. 399-400"),
    Schema("quintal shuttle", "I V", False, True, ("pop",), f"{TAGG}, pp. 399-400"),
    Schema("submediantal shuttle", "I vi", False, True, ("pop",), f"{TAGG}, pp. 399-400"),
    Schema("puff", "I iii IV", False, False, ("pop", "rock"), OMT),
    Schema("puff with a major III", "I III IV", False, False, ("pop", "rock"), OMT),
    Schema("plagal sigh", "IV iv I", False, False, ("pop",), OMT),
    Schema("double plagal", "I ♭VII IV", False, True, ("rock", "soul"), f"{OMT}; {TAGG}, pp. 431, 449; {BIAMONTE}, p. 98"),
    Schema("extended plagal", "♭VI ♭III ♭VII IV I", False, False, ("rock",), OMT),
    Schema("subtonic shuttle", "I ♭VII", False, True, ("rock", "soul"), f"{OMT}; {TAGG}, pp. 399-400"),
    Schema("rock Dorian", "I ♭III IV", False, True, ("rock", "blues"), f"{TAGG}, pp. 442-444; {BIAMONTE}, p. 106"),
    Schema("Aeolian cadence to a major home", "♭VI ♭VII I", False, False, ("rock",), f"{BIAMONTE}, pp. 98, 101"),
    Schema("chorus with a ♭VII", "I V IV ♭VII", False, True, ("rock",), f"{ROCK}, pp. 53-54"),
    Schema("Lydian shuttle", "I II", False, True, ("rock",), OMT),
    Schema("Lydian cadence", "II IV I", False, False, ("pop", "rock"), OMT),
    Schema("basic blues", "I7 IV7 I7 V7 IV7", False, True, ("blues", "rock", "soul"), f"{LEVINE}, Fig. 10-2, p. 221"),
    Schema("singer/songwriter in minor", "i ♭VI ♭III ♭VII", True, True, ("pop", "rock"), OMT),
    Schema("hopscotch in minor", "♭VI ♭VII i ♭III", True, True, ("pop",), OMT),
    Schema("circle of fifths in minor", "i iv ♭VII ♭III", True, True, ("pop", "soul"), OMT),
    Schema("lament", "i ♭VII ♭VI V", True, True, ("pop", "rock"), OMT),
    Schema("Aeolian shuttle", "i ♭VII ♭VI ♭VII", True, True, ("rock",), OMT),
    Schema("Aeolian cadence", "♭VI ♭VII i", True, False, ("rock",), OMT),
    Schema("submediantal shuttle in minor", "i ♭VI", True, True, ("rock",), f"{TAGG}, pp. 399-400"),
    Schema("Dorian shuttle", "i7 IV7", True, True, ("soul", "rock", "neo soul"), f"{OMT}; {TAGG}, pp. 377-380, 399-400"),
    Schema("folk Dorian", "i ♭III IV", True, True, ("rock",), f"{TAGG}, p. 443"),
    Schema("Phrygian ♭II", "i ♭II", True, True, ("rock",), f"{BIAMONTE}, pp. 98, 108"),
    Schema("minor blues", "i7 iv7 i7 ♭VI7 V7", True, True, ("blues", "soul"), f"{LEVINE}, Fig. 10-5, p. 224"),
    Schema("ii-V-I", "ii7 V7 Imaj7", False, True, ("neo soul",), OURS),
    Schema("two two-fives", "iii7 VI7 ii7 V7", False, True, ("neo soul",), OURS),
    Schema("dominants into vi and IV", "IVmaj7 III7 vi7 I7", False, True, ("neo soul", "soul"), OURS),
    Schema("ii-V-i in minor", "iiø7 V7 i7", True, True, ("neo soul",), OURS),
    Schema("dominants into i and ♭VI", "♭VImaj7 V7 i7 ♭III7", True, True, ("neo soul", "soul"), OURS),
)


class Next(NamedTuple):
    """A chord that a schema plays next: the chord, written up from the major home as a chart's are, how many of the last
    chords played agree with a schema that goes there (`run`, the longest), and those schemas by their place in SCHEMAS,
    the ones that agree longest first."""
    chord: Chord
    run: int
    schemas: tuple[int, ...]


_WORD = re.compile(r"([♭♯]?)([IViv]+)(.*)")


def _read(word: str) -> tuple[Interval, str]:
    """A numeral of SCHEMAS as (distance above the home note, quality): 'vi' (9, 'm'), '♭VI7' (8, '7'), 'iiø7' (2, 'm7♭5')."""
    m = _WORD.fullmatch(word)
    assert m is not None, word
    sign, roman, seventh = str(m[1]), str(m[2]), str(m[3])
    if seventh == "°":
        return Interval(theory.NUMERALS.index(sign + roman.upper())), "dim"
    root = Interval(theory.NUMERALS.index(sign + roman.upper()))
    if roman.isupper():
        return root, seventh
    return root, "m7♭5" if seventh == "ø7" else "m" + seventh


def third_family(quality: str) -> ThirdFamily:
    """A quality's family by its third, a minor one's diminished by its fifth; "open" with no third (sus chords, C5)."""
    tones = moves.tones(quality)
    if MAJOR_THIRD in tones:
        return "maj"
    if MINOR_THIRD not in tones:
        return "open"
    return "dim" if FLAT_FIFTH in tones and FIFTH not in tones else "min"


def _agree(a: Heard, b: Heard) -> bool:
    return a[0] == b[0] and (a[1] == b[1] or "open" in (a[1], b[1]))


def _from_major_home(schema: Schema, i: int) -> Chord:
    root, quality = schema.chords[i % len(schema.chords)]
    return Chord(between(moves.HOME, up(up(moves.HOME, MINOR_HOME), root)) if schema.minor else root, quality)


def dressed(chord: Chord, after: Chord | None, like: str) -> Chord:
    """A schema's chord as rich as the quality `like` it follows: a power chord after a power chord, the triad after a
    chord of three notes, a seventh after a richer one: the schema's own, else the key's (`key_seventh`)."""
    family = third_family(chord.quality)
    triad = {"maj": "", "min": "m", "dim": "dim", "open": chord.quality}[family]
    if like == "5":
        return Chord(chord.root, "5")
    if len(moves.tones(like)) <= 3:
        return Chord(chord.root, triad)
    return chord if chord.quality != triad else key_seventh(chord, after)


def _once(chords: Sequence[Heard]) -> list[Heard]:
    """The chords with one held counted once."""
    return [x for i, x in enumerate(chords) if not i or x != chords[i - 1]]


def _back(chart: Sequence[Chord], x: Heard) -> Chord | None:
    """The chart's last chord on this root and of this family, without its bass: a chord comes back as it was."""
    return next((Chord(c.root, c.quality) for c in reversed(chart) if (c.root, third_family(c.quality)) == x), None)


def next_in_schemas(chart: Sequence[Chord], home_minor: bool = False, styles: Collection[Style] = ()) -> list[Next]:
    """What the schemas play after the chart's last chord, in the order the module docstring says. `styles`: only the
    schemas listed under one of them (none given: all)."""
    heard = _once([(c.root, third_family(c.quality)) for c in chart])
    if not heard:
        return []
    found: dict[Chord, dict[int, int]] = {}   # for each chord, the schemas that go there and how many chords agree
    for at, schema in enumerate(SCHEMAS):
        if schema.minor != home_minor or (styles and not set(styles) & set(schema.styles)):
            continue
        n = len(schema.chords)
        cs = [_from_major_home(schema, i) for i in range(n)]
        own = [(c.root, third_family(c.quality)) for c in cs]
        for p in range(n if schema.loop else n - 1):
            run = 0
            while run < min(len(heard), n) and (schema.loop or run <= p) and _agree(heard[-1 - run], own[(p - run) % n]):
                run += 1
            if not run:
                continue
            q = (p + 1) % n
            follows = cs[(q + 1) % n] if schema.loop or q + 1 < n else None
            c = _back(chart, own[q]) or dressed(cs[q], follows, chart[-1].quality)
            by = found.setdefault(c, {})
            by[at] = max(by.get(at, 0), run)

    def rank(c: Chord) -> tuple[int, int, int]:
        best = max(found[c].values())
        agree = [at for at, run in found[c].items() if run == best]
        return -best, -len(agree), agree[0]
    return [Next(c, max(found[c].values()), tuple(sorted(found[c], key=lambda at: (-found[c][at], at))))
            for c in sorted(found, key=rank)]


# ---------- how often songs go there ----------

MIN_AMONG = 10   # songs that play a chord, or two in a row, for what follows to be counted
MIN_SONGS = 3    # songs that go to a chord for it to be kept,
ONE_IN = 50      # and at least one in ONE_IN of those that go on
SHARE = 10       # a chord no schema gives is offered when one song in SHARE goes there
# The songs each style is counted in (the keys of NEXT_COUNTS); None: every style
COUNTED_IN: dict[Style | None, str] = {None: "both", "pop": "pop", "rock": "rock", "soul": "soul", "neo soul": "neo soul", "blues": "blues"}


class Follow(NamedTuple):
    """A chord to go on to: the chord, up from the major home; the schemas that go there, by their place in SCHEMAS;
    the songs that go there, among those that play the last `after` chords (all 0 when not counted)."""
    chord: Chord
    schemas: tuple[int, ...]
    songs: int
    among: int
    after: int


def word_of(x: Heard) -> str:
    """A chord as NEXT_COUNTS writes it, above its home note: 'IV', 'vi', 'vii°', 'I5' for a root alone."""
    numeral = theory.NUMERALS[int(x[0])]
    return {"maj": numeral, "min": numeral.lower(), "dim": numeral.lower() + "°", "open": numeral + "5"}[x[1]]


def count_next(songs: Mapping[str, Sequence[tuple[bool, Sequence[Heard]]]]) -> dict[str, dict[str, tuple[int, dict[str, int]]]]:
    """NEXT_COUNTS for one set of songs, each its runs of chords (whether the home is minor, the chords above it): for
    "major" and "minor", after one chord or two in a row, how many songs go on from there and how many to each next chord,
    the most first (MIN_AMONG, MIN_SONGS); the same with the roots alone."""
    seen: dict[tuple[str, str], dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for song, runs in songs.items():
        for minor, chords in runs:
            for run in (_once(chords), _once([(root, "open") for root, _ in chords])):
                words = [word_of(x) for x in run]
                for i in range(1, len(words)):
                    for before in range(1, min(i, 2) + 1):
                        seen["minor" if minor else "major", " ".join(words[i - before:i])][words[i]].add(song)
    out: dict[str, dict[str, tuple[int, dict[str, int]]]] = {"major": {}, "minor": {}}
    for (kind, before_words), after in sorted(seen.items()):
        among = len(set[str]().union(*after.values()))
        kept = {w: len(s) for w, s in sorted(after.items(), key=lambda ws: (-len(ws[1]), ws[0])) if len(s) >= max(MIN_SONGS, among / ONE_IN)}
        if among >= MIN_AMONG and kept:
            out[kind][before_words] = among, kept
    return out


def borrowed_pull(a: Chord, b: Chord) -> tuple[Interval, Interval] | None:
    """The note of `a` from outside the key and the root of `b` it climbs a half step to, when `a` is a borrowed dominant
    of `b` (the module docstring); None when it is not. Both up from the major home: a minor key's seven notes are the
    same (the natural minor). A chord with a major seventh is no dominant (moves.py)."""
    def above(c: Chord, d: Interval) -> Interval:
        return between(moves.HOME, up(up(moves.HOME, c.root), d))
    third, family = above(a, MAJOR_THIRD), third_family(b.quality)
    if third_family(a.quality) != "maj" or MAJOR_SEVENTH in moves.tones(a.quality) or third in SCALE or b.root != above(a, theory.FOURTH):
        return None
    own = family in ("maj", "min") and all(d in SCALE for d in (b.root, above(b, MAJOR_THIRD if family == "maj" else MINOR_THIRD), above(b, FIFTH)))
    return (third, b.root) if own else None


PHRASE: tuple[tuple[int, ...], ...] = ((3, 6), (2, 4), (5,))   # degrees of a major key: away, preparing the dominant, the dominant
PhraseStep = Literal["away", "ready"]


def phrase_step(a: Chord, b: Chord) -> PhraseStep | None:
    """The step of a phrase from `a` to `b`, chords of a major key up from its home (the module docstring): "away", iii or vi to ii
    or IV; "ready", ii or IV to V; None for the others. A chord is the key's when its root and its third are."""
    def stage(c: Chord) -> int | None:
        family = third_family(c.quality)
        if family not in ("maj", "min") or c.root not in SCALE:
            return None
        third = between(moves.HOME, up(up(moves.HOME, c.root), MAJOR_THIRD if family == "maj" else MINOR_THIRD))
        degree = SCALE.index(c.root) + 1
        return next((k for k, degrees in enumerate(PHRASE) if third in SCALE and degree in degrees), None)
    steps: dict[tuple[int | None, int | None], PhraseStep] = {(0, 1): "away", (1, 2): "ready"}
    return steps.get((stage(a), stage(b)))


def _target(c: Chord) -> Chord | None:
    """The chord of the key a fifth below, that an off-key major chord leans on (D in C: G), or None."""
    root = between(moves.HOME, up(up(moves.HOME, c.root), theory.FOURTH))
    return Chord(root, "") if root in SCALE else None


def _by_root(known: Sequence[Next], last: Interval) -> list[Next]:
    """After a power chord on `last`, whose third nobody plays: one chord on each root, the first in the order given, with the
    schemas of all of them; none on `last` itself, which would be the same chord again."""
    out: dict[Interval, Next] = {}
    for x in known:
        if x.chord.root != last:
            had = out.setdefault(x.chord.root, x)
            out[x.chord.root] = had._replace(schemas=tuple(dict.fromkeys(had.schemas + x.schemas)))
    return list(out.values())


def next_chords(chart: Sequence[Chord], home_minor: bool = False, style: Style | None = None) -> list[Follow]:
    """Where songs go after the chart's last chord, in the style (None: every one): the chords counted, the most songs
    first, then the schemas' others (the module docstring)."""
    known = next_in_schemas(chart, home_minor, () if style is None else (style,))
    heard = _once([(c.root, third_family(c.quality)) for c in chart])
    if not heard:
        return []
    home = MINOR_HOME if home_minor else Interval(0)
    power = chart[-1].quality == "5"
    if power:
        known = _by_root(known, chart[-1].root)
    said = _once([(x[0], "open") for x in heard]) if power else heard
    words = [word_of((between(up(moves.HOME, home), up(moves.HOME, x[0])), x[1])) for x in said[-2:]]
    counts = NEXT_COUNTS[COUNTED_IN[style]]["minor" if home_minor else "major"] if power or heard[-1][1] != "open" else {}
    after = next((n for n in range(len(words), 0, -1) if " ".join(words[-n:]) in counts), 0)
    among, to = counts[" ".join(words[-after:])] if after else (0, dict[str, int]())
    out: list[Follow] = []
    for word, songs in to.items():
        root, quality = _read(word)
        c = Chord(between(moves.HOME, up(up(moves.HOME, home), root)), quality)
        x = (c.root, third_family(quality))
        given = next((k for k in known if k.chord.root == c.root and (power or third_family(k.chord.quality) == x[1])), None)
        if given is not None:
            out.append(Follow(given.chord, given.schemas, songs, among, after))
        elif songs * SHARE >= among:
            out.append(Follow(_back(chart, x) or dressed(c, _target(c), chart[-1].quality), (), songs, among, after))
    counted = {f.chord for f in out}
    return out + [Follow(x.chord, x.schemas, 0, 0, 0) for x in known if x.chord not in counted]
