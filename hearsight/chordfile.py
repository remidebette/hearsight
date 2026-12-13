"""A song's chords, one file: <private>/songs/<song>/chords.json (local: chord names only, never lyrics).

  {"format": 1,
   "form": ["intro", "verse", "chorus", ...],   the song's sections in order, or null
   "sources": [{"id": "community", ...}, {"id": "sheet", ...}, {"id": "chart", ...}, {"id": "typed", ...}]}

Each source says where its chords come from, and is kept apart: they are different opinions on the
same song, and only `validated` ones are facts.

  id          "community"  sections with chords in beats and a key each; not the song in order
              "chart"      the whole song in bars, typed against the recording
              "sheet"      a chord sheet: the chords in order per section, without lengths
              "typed"      section notes typed by hand, kept as written in `raw`
              "heard"      a sheet's sections with lengths measured on the recording (band mode's
                           beats and chords), shaped like "community": read in its place when a
                           song has none (no community analysis of the song exists)
              "placed"     the other sources' chords laid on the sheet's bars (reference.mid), section
                           by section (scripts/place_chords.py), with its hand `edits`
  url, note   where it comes from; validated: false until checked by ear
  bpm, beats_per_bar, capo   for the source as a whole (capo: a sheet's shapes sound that many
              semitones higher)
  bar_times   chart: the start of each bar on the song's capture.wav, in seconds, once placed and
              heard right (a tempo that drifts, a part pushed ahead of the beat): the chart is then
              scored on these times instead of being aligned on what the scored system shows
  sections    [{"name", "bpm", "beats_per_bar", "keys": [{"tonic", "scale", "beat"}], "chords": [...]}]
              (a key's beat: from 1, in the section, where it starts; a section can change key)
  chords      [{"name": "Dm7", "beats": 4, "beat": 1}] (beat: from 1, in the section)
              or [{"name": "Dm7", "bar": 3, "at": 2, "beats": 2}] (chart, placed: bar from 1, beats into it;
              placed: the sheet's bars, which may be short, and "guess": true on a chord named from the
              sheet's notes, not scored until heard)
              or [{"name": "Dm7"}] (sheet: no length known)
              placed: its chords on the source itself, no sections (the TypedDicts below have every key)
              names as in scripts/chart_eval.py: extensions allowed (Dm9, Cmaj7#11), a slash bass
              (D7/A), "?" after a chord leaves its extensions unscored; "N" no chord, "X" not scored

`form` names sections of the community source. Where a section of the sheet has no chords in beats,
its entry is the sheet's name, and timeline() returns None: the form alone can't give the lengths.

Standard library only: imported from every model environment.
"""

import json
from pathlib import Path
from typing import NotRequired, TypedDict

FILE = "chords.json"


# The file's layout, for a type checker: the data stays the plain dicts json.loads gives, nothing is
# converted or checked. A key not marked NotRequired is read with [] by this module or its callers.

class ChordEntry(TypedDict):
    name: str
    beats: NotRequired[float]   # community, heard, chart, placed (a chart's may be fractional: 2.5)
    beat: NotRequired[int]      # community, heard: from 1, in the section
    bar: NotRequired[int]       # chart, placed: from 1
    at: NotRequired[float]      # chart (0 when absent), placed: beats into the bar
    guess: NotRequired[bool]    # placed: named from the sheet's notes, read "X" until heard


class KeyEntry(TypedDict):
    tonic: str                  # a note name: "A", "C#"
    scale: str                  # as the source writes it ("minor", "Phrygian dominant"), not checked
    beat: NotRequired[int]      # from 1, in the section; scripts/labels.py reads 1 when absent


class Section(TypedDict):
    name: str
    chords: list[ChordEntry]
    bpm: NotRequired[float]             # community, heard
    beats_per_bar: NotRequired[int]     # community, heard
    keys: NotRequired[list[KeyEntry]]        # community, heard


class Source(TypedDict):
    id: str     # "community", "chart", "sheet", "typed", "heard", "placed"
    url: NotRequired[str]
    note: NotRequired[str]
    validated: NotRequired[bool]
    bpm: NotRequired[float]             # chart
    beats_per_bar: NotRequired[int]     # chart
    capo: NotRequired[int]              # sheet
    bar_times: NotRequired[list[float]]     # chart
    sections: NotRequired[list[Section]]    # community, heard, sheet; chart: one section, the whole song
    raw: NotRequired[str]               # typed
    # placed (scripts/place_chords.py): chords on the source itself; hand edits [[bar, beat in bar, beats,
    # name or "X", why(, "guess")]]; the parts heard [[seconds, part, [loops allowed]]]; loops written by
    # hand {name: [[chord, beats]]}; "heard": a listen recorded on it, copied through, never read
    chords: NotRequired[list[ChordEntry]]
    edits: NotRequired[list[list[int | str]]]
    form: NotRequired[list[list[float | str | list[str]]]]
    form_note: NotRequired[str]
    loops: NotRequired[dict[str, list[list[str | float]]]]
    loops_note: NotRequired[str]
    heard: NotRequired[object]


class ChordsFile(TypedDict, total=False):   # {} when a song has no chords.json
    format: int
    form: list[str] | None
    sources: list[Source]


def load(folder: str | Path) -> ChordsFile:
    """The song's chords.json as a dict, {} when it has none."""
    f = Path(folder) / FILE
    held: ChordsFile = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return held


def source(data: ChordsFile, id_: str) -> Source | None:
    return next((s for s in data.get("sources", []) if s["id"] == id_), None)


def sections(folder: str | Path) -> list[Section]:
    """The community source's sections, with their chords in beats (else the heard source's), [] when
    there are none."""
    data = load(folder)
    s = source(data, "community") or source(data, "heard")
    return s["sections"] if s else []


def keys(folder: str | Path) -> list[tuple[str, str, int]]:
    """[(tonic, scale, chords in the section)] of the community source, section by section."""
    return [(k["tonic"], k["scale"], len(s["chords"])) for s in sections(folder) for k in s.get("keys", [])]


def has_chart(folder: str | Path) -> bool:
    return source(load(folder), "chart") is not None


def chart(path: str | Path) -> tuple[float, int, list[tuple[int, float, float, str]]] | None:
    """(bpm, beats per bar, [(bar, at, beats, name)]) of the chart source of a chords.json or of a
    song's folder; None when it has none."""
    path = Path(path)
    s = source(load(path) if path.is_dir() else json.loads(path.read_text(encoding="utf-8")), "chart")
    if s is None:
        return None
    return s["bpm"], s["beats_per_bar"], [(c["bar"], c.get("at", 0), c["beats"], c["name"]) for c in s["sections"][0]["chords"]]


def bar_times(path: str | Path) -> list[float] | None:
    """The chart source's bar starts on the recording (seconds), None when it has none."""
    path = Path(path)
    s = source(load(path) if path.is_dir() else json.loads(path.read_text(encoding="utf-8")), "chart")
    return s.get("bar_times") if s else None


def placed(folder: str | Path, guesses: bool = False) -> list[tuple[int, float, float, str]] | None:
    """[(bar, at, beats, name)] of the placed source (on the sheet's bars), None when it has none. A chord
    marked "guess" (named from the sheet's notes where no source has the music) reads "X" until heard,
    unless `guesses`."""
    s = source(load(folder), "placed")
    return None if s is None else [(c["bar"], c["at"], c["beats"], "X" if c.get("guess") and not guesses else c["name"])
                                   for c in s["chords"]]


def order(folder: str | Path) -> tuple[int, list[tuple[int, str]]] | None:
    """(capo, [(section index, name)]) of the sheet source, None when it has none."""
    s = source(load(folder), "sheet")
    if s is None:
        return None
    return s.get("capo", 0), [(i, c["name"]) for i, sec in enumerate(s["sections"]) for c in sec["chords"]]


def timeline(folder: str | Path) -> list[tuple[str, str, float]] | None:
    """The whole song from the form and the community sections, [(section, name, beats)], or None
    when a section of the form has no chords in beats."""
    data = load(folder)
    by_name = {s["name"]: s for s in sections(folder) if s["chords"]}
    form = data.get("form")     # a local, for the type checker: a null form has no sections to iterate
    if not form or any(name not in by_name for name in form):
        return None
    return [(name, c["name"], c["beats"]) for name in form for c in by_name[name]["chords"]]
