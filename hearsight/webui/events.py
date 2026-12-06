"""Events for the web display (hearsight/webui/index.html), built from the analysis objects.

Types: hello, note, chord, beat, tempo, key, loop, tick, stats (band mode's load, for ?perf), harmony
(the chord's numeral and the notes heard off it, hearsight/offchord.py). Every event carries `now`, the stream
time it describes, so the page's piano roll can follow the music clock.
"""

from collections.abc import Iterable
from typing import TYPE_CHECKING, Literal, TypedDict

if TYPE_CHECKING:  # for the types only: the events are plain dicts
    from hearsight.harmony import KeyTracker
    from hearsight.pitch import PitchClass
    from hearsight.theory import NoteRole


class KeyEvent(TypedDict):
    type: Literal["key"]
    now: float
    key: str
    mode: str | None
    tonic: int | None
    scale: list["PitchClass"]
    added: list[tuple["PitchClass", "NoteRole"]]
    leans: str | None
    altered: list["PitchClass"]
    choice: str | None
    names: list[str]
    heard: list[float]


class ChordEvent(TypedDict):
    type: Literal["chord"]
    now: float
    time: float
    name: str
    root: int | None
    pcs: list[int]
    provisional: bool
    refines: bool
    where: str
    predicted: bool


class BeatEvent(TypedDict):
    type: Literal["beat"]
    now: float
    beat: int
    length: int
    bar: int | None
    label: str
    time: float | None
    number: int | None


def key_event(kt: "KeyTracker", now: float) -> KeyEvent:
    """The shown (committed) tonality and its scale, notes heard and spelling.

    The scale lit on the pads is the committed key's, so it stays put through borrowed chords;
    until a key is committed (~8 s of music) nothing is lit and the key reads "listening…".
    `scale` is the scale shown (seven notes for a minor key: scales.shown), the one the keyboard gets; `added`
    the notes shown beside it, [pitch class, role] ([[8, "leading tone"]] in A minor); `altered` the scale's
    notes outside plain major / natural minor (F♯ in A Dorian; none in a minor key); `leans` the form of minor the
    added notes lean towards (scales.leans: "harmonic minor", "melodic minor" or None), said beside the key, never
    as its name; `choice` the name of the
    scale chosen (scales.SCALES: "minor + leading tone", "harmonic minor"...), for the evaluation, or None.
    Older dumps have no `added`, `leans` or `choice`, and the 8 or 9 notes chosen as `scale`: a
    reader takes `added` as empty and `leans` as None.
    """
    share = kt.total / max(kt.total.sum(), 1e-9)
    choice = kt.choice if kt.key is not None else None  # the choice is set with the key
    return {"type": "key", "now": now, "key": kt.tonality() or "listening…", "mode": kt.scale_text(),
            "tonic": int(choice[0]) if choice else None, "scale": kt.scale, "added": kt.added, "leans": kt.leans,
            "altered": kt.altered, "choice": choice[1] if choice else None, "names": list(kt.names),
            "heard": [float(x) for x in share]}


def chord_event(name: str, root: int | None, pcs: Iterable[int], now: float, time: float, provisional: bool = False,
                refines: bool = False, where: str = "", predicted: bool = False) -> ChordEvent:
    """`predicted`: a provisional chord foreseen from the song's history (band mode's --predict), not heard yet;
    the page shows it as the big chord, dimmed until its beat confirms it."""
    return {"type": "chord", "now": now, "time": time, "name": name, "root": root,
            "pcs": sorted(int(p) for p in pcs), "provisional": provisional, "refines": refines, "where": where,
            "predicted": predicted}


def beat_event(now: float, beat: int, length: int, bar: int | None = None, label: str = "", time: float | None = None,
               number: int | None = None) -> BeatEvent:
    """`beat`: from 1, in the bar (band mode) or the loop (keys mode, `bar` beats a bar); `time`: when the
    beat began (the roll draws a line there); `number`: its bar's number (band mode). The page takes a beat as a
    bar's first when `(beat - 1) % bar == 0`, or without `bar` when it has a number and is beat 1."""
    return {"type": "beat", "now": now, "beat": beat, "length": length, "bar": bar, "label": label,
            "time": time, "number": number}

