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

Sources. The pop and rock ones: *Open Music Theory*; N. Biamonte, "Triadic Modal and Pentatonic Patterns in Rock
Music", Music Theory Spectrum 32(2) 2010; D. Temperley, *The Musical Language of Rock*, Oxford UP 2018; P. Tagg,
*Everyday Tonality II*, 2014 (his two-chord shuttles pp. 371-400, his loops pp. 401-450). The blues: M. Levine, *The
Jazz Theory Book*, Sher Music 1995, ch. 10. Generic progressions, not songs.

What is ours, not the books': the styles each schema is listed under (Tagg says that a shuttle between I and V is
absent from gospel, soul and blues, p. 400, and names the I ♭VII IV loop in a soul tune, pp. 431, 449; the rest is our
reading), the group "neo soul" (ii-V chains and applied dominants, whose rules have sources, put together under that
name by us), the ranking, and the dressing.

Limits: the 12-note clock (the numerals name its notes); no rhythm: how long each chord lasts is not read; how often a
song goes there is not counted, so a schema offered is a known way to go on, not the likeliest.
"""

import re
from collections.abc import Collection, Sequence
from typing import Literal, NamedTuple

from hearsight import moves, theory
from hearsight.moves import MINOR_HOME, Chord
from hearsight.pitch import FIFTH, FLAT_FIFTH, MAJOR_THIRD, MINOR_THIRD, Interval, between, up
from hearsight.variations import key_seventh

Style = Literal["pop", "rock", "soul", "neo soul", "blues"]
STYLES: tuple[Style, ...] = ("pop", "rock", "soul", "neo soul", "blues")   # "soul": soul and funk
ThirdFamily = Literal["maj", "min", "dim", "open"]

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


def _agree(a: tuple[Interval, ThirdFamily], b: tuple[Interval, ThirdFamily]) -> bool:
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


def next_in_schemas(chart: Sequence[Chord], home_minor: bool = False, styles: Collection[Style] = ()) -> list[Next]:
    """What the schemas play after the chart's last chord, in the order the module docstring says. `styles`: only the
    schemas listed under one of them (none given: all)."""
    heard: list[tuple[Interval, ThirdFamily]] = []
    for c in chart:
        x = (c.root, third_family(c.quality))
        if not heard or heard[-1] != x:
            heard.append(x)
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
            c = next((Chord(x.root, x.quality) for x in reversed(chart) if (x.root, third_family(x.quality)) == own[q]),
                     None) or dressed(cs[q], follows, chart[-1].quality)
            by = found.setdefault(c, {})
            by[at] = max(by.get(at, 0), run)

    def rank(c: Chord) -> tuple[int, int, int]:
        best = max(found[c].values())
        agree = [at for at, run in found[c].items() if run == best]
        return -best, -len(agree), agree[0]
    return [Next(c, max(found[c].values()), tuple(sorted(found[c], key=lambda at: (-found[c][at], at))))
            for c in sorted(found, key=rank)]
