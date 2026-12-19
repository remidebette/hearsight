"""The key path (hearsight/keypath.py) against labelled chords with keys over time: key changes, borrowed chords and
planted recognition errors. An experiment: nothing in the live tools changes.

Sources of labelled chords (`--source`):
  community        the community sections of each song (<private>/songs/<song>/chords.json, hearsight/chordfile.py):
                   chords in beats, a key and mode per section (or several in one section), the sections in the order
                   the analysis gives them. The songs of the results store's split, dev by default (`--holdout`: the
                   songs set aside, `--all`: both)
  choco:PARTITION  a partition of ChoCo (J. de Berardinis et al., "ChoCo: a chord corpus and a data transformation
                   workflow for musical harmony knowledge graphs", Scientific Data 10, 2023), its JAMS files in
                   <private>/datasets/choco/v1.0.0/jams/ (`--choco DIR`): billboard (McGill Billboard: J. A. Burgoyne,
                   J. Wild and I. Fujinaga, ISMIR 2011), isophonics, rock-corpus, when-in-rome, ... Its first "key_mode"
                   annotation gives the key over time ("E", "A:minor", "G:mixolydian"); a key with no mode (billboard's
                   bare tonic, isophonics' often; rock-corpus's, all ":major", minor songs too: TONIC_ONLY) is scored on
                   its home note only, and the chords under no key ("N:major", robbie-williams) are left out. Where it
                   has sections ("segment_open": isophonics, jaah), the first chord of each opens it
                   (keypath.Costs.section). Each chord's metrical strength (keypath.Heard.strength) comes from the
                   partition's own beats: isophonics' "beat" annotation, or the scores' bar.beat times, the bars counted
                   from the first. Its "chord" annotation, or "chord_harte" in the partitions converted from scores, in
                   Harte's notation (a chord written as degrees only read from them). Chords are weighted by length,
                   scaled so that the median chord is 2 beats: seconds, or in the scores (times written bar.beat, kept
                   in that order) their lengths in beats. Songs listed twice in meta.csv (same title, performers or
                   composers, collection and movement: its "artist" column is empty) are read once.
                   Whole by default (every setting before the split was chosen on all of it); `--dev` and
                   `--holdout` read one half of each partition, fixed by the file's name (`choco_half`: never
                   changes, needs no file), so that a setting chosen on the dev half can be checked on songs it has
                   not seen.

  band             band mode's chords of each song, one per beat from its cached dump (models/band/live.py --dump,
                   results.band_dump; none is made here: run section_eval.py or chart_eval.py first), consecutive equal
                   ones merged, against the community sections placed on the recording by band mode's own roots
                   (section_eval.placements and claim, `--min-agree`): the key of the section placed on each beat, and
                   its chord there. Stretches no section was placed on are not scored. Each chord's metrical strength
                   from the dump's bars and beats in the bar, the bars counted from the first. Real songs: split as
                   community

Readers compared, on the same chords:
  path       keypath.read, the whole song at once (study mode)
  live-N     keypath.follow, each chord read N beats after it starts (N in `--lags`), the key shown changing only
             after another key was read for `--hold` beats, and to a key with the same notes only when its tonic
             leads by `--rethink` votes (keypath.votes)
  tracker    harmony.KeyTracker (the current key of both modes), fed each beat the notes of the chord labelled,
             at the section's tempo (120 bpm when none is given): the key it shows on that beat. With band: the key
             band mode itself showed live (the dump's "key_log")

Scores, weighted by beats:
  key        same home note and same third (major or minor: Dorian as minor, Mixolydian as major), as key_eval.py;
             home note only when the label has no mode
  notes      the same seven notes (the relative key or another mode of them); labels with a mode only
  changes    the changes of key (home note or third) in the labels found within `--within` beats, as precision,
             recall; `moves R`: the recall of the labelled changes where the seven notes change (not to the
             relative key or another mode of the same notes); `false/song`: changes found matching none, per song
  borrowed   chords whose triad leaves the labelled key's scale, and chords the reader tags borrowed or secondary:
             precision, recall (the readers that tag: path, live)
  suspect    with `--errors R`, a share R of the chords is replaced by a likely recognition error (a P, L or R flip,
             the root a half or whole step off, the same kind), chosen with `--seed`; precision and recall of the
             chords tagged suspect or outside against those planted. With band, no chord is planted: the errors are
             band mode's own, its chord's triad differing from the placed section's
  interval   the key %'s 95% bootstrap interval, songs resampled with their beats (evalstats.ratio_ci): beats
             within a song are not independent, so the song is the unit. A change inside it may be noise

Usage:
  uv run scripts/keypath_eval.py [--source community|band|choco:billboard] [--dev | --holdout | --all] [--min-agree 0.6] [--errors 0.1] [--seed 1]
      [--lags 8 16 32] [--hold 8] [--rethink 8] [--within 4] [--out FILE] [--timeline FILE.json] [--limit N]
      prints the counts only; the per-song table (it names the songs: private) goes to <private>/out/keypath/ by
      default
"""

import argparse
import hashlib
import csv
import json
import random
import statistics
import sys
from collections.abc import Callable, Sequence
from typing import Any
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import chordfile, evalstats, keypath as kp, modes, paths, results, scales, songs, theory, triads  # noqa: E402
from hearsight.harmony import Chord as LiveChord, KeyTracker  # noqa: E402
from hearsight.modes import CLOCK  # noqa: E402
from hearsight.pitch import SHARP_NAMES, Interval, PitchClass, interval, note, triad, up  # noqa: E402

# The community sources' scale names -> ours (scales.SCALES)
SCALE_NAMES = {"major": "major", "minor": "minor", "dorian": "Dorian", "phrygian": "Phrygian", "lydian": "Lydian",
               "mixolydian": "Mixolydian", "locrian": "Locrian", "harmonicminor": "harmonic minor",
               "phrygiandominant": "Phrygian dominant", "melodicminor": "melodic minor", "aeolian": "minor",
               "ionian": "major"}
TEMPO = 120.0


@dataclass(frozen=True)
class Label:
    tonic: PitchClass
    scale: str | None  # ours (scales.SCALES), None when the label gives the home note only

    @property
    def minor(self) -> bool | None:
        if self.scale is None:
            return None
        notes = scales.SCALES[self.scale][0]
        return 3 in notes and 4 not in notes

    def notes(self) -> frozenset[PitchClass] | None:
        return None if self.scale is None else frozenset(up(self.tonic, d) for d in scales.SCALES[self.scale][0])


@dataclass
class Song:
    name: str
    chords: list[kp.Heard]
    labels: list[Label | None]       # None: no key known there (band: a stretch no section was placed on)
    bpm: list[float]
    truth: list[kp.Heard | None] | None = None   # the labelled chord under each chord heard (band); else the chords
    errors: list[bool] | None = None             # the chord heard differs from the labelled one (band)
    shown: list[tuple[PitchClass, bool] | None] | None = None   # the key band mode showed at each chord (band)


def strength(beat: float, per_bar: int) -> int:
    """The metrical strength of a chord starting on `beat` (from 1) of a section: 0 off the bar line, 1 on it, 2 on
    the first bar of a pair, 3 on the first bar of a 4-bar group (keypath.Heard.strength)."""
    pos = beat - 1
    if pos % per_bar:
        return 0
    bar = int(pos // per_bar)
    return 3 if bar % 4 == 0 else 2 if bar % 2 == 0 else 1


def community(folder: Path, form: bool = False) -> Song | None:
    """A song's community sections, each once in the file's order, or with `form` in the order of the song's form
    (repeats played again; a form entry with no section in beats is left out, a song with no form keeps the file's)."""
    chords: list[kp.Heard] = []
    labels: list[Label] = []
    bpm: list[float] = []
    secs = chordfile.sections(folder)
    order = chordfile.load(folder).get("form") if form else None
    if order:
        by_name = {sec["name"]: sec for sec in secs}
        secs = [by_name[name] for name in order if name in by_name] or secs
    for sec in secs:
        keys = sorted(sec.get("keys") or [], key=lambda k: k["beat"])
        if not keys:
            continue
        first = True
        for c in sec["chords"]:
            h = kp.heard(c["name"], float(c["beats"]))
            if h is None:
                continue
            h, first = replace(h, opens=first, strength=strength(float(c["beat"]), int(sec.get("beats_per_bar") or 4))), False
            k = [k for k in keys if k["beat"] <= c["beat"]] or keys[:1]
            name = SCALE_NAMES.get(k[-1]["scale"].replace(" ", "").lower())
            chords.append(h)
            labels.append(Label(note(k[-1]["tonic"]), name))
            bpm.append(float(sec.get("bpm") or TEMPO))
    return Song(folder.name, chords, labels, bpm) if chords else None


# Partitions whose key labels name the home note only, whatever their mode says: rock-corpus writes every key
# ":major", its minor songs too (their Roman numerals, relative to the home note, are mostly "i" in 38 of 200)
TONIC_ONLY = ("rock-corpus_",)


def _key_label(value: str) -> Label | None:
    tonic, _, mode = value.replace(" ", ":").partition(":")
    try:
        t = note(tonic)
    except (KeyError, ValueError, IndexError):
        return None
    return Label(t, SCALE_NAMES.get(mode.lower()) if mode else None)


# Harte's degrees (C. Harte et al., "Symbolic representation of musical chords", ISMIR 2005, section 4), in
# semitones of the 12-note octave above the root
_DEGREES = {"1": 0, "2": 2, "3": 4, "4": 5, "5": 7, "6": 9, "7": 11, "9": 2, "11": 5, "13": 9}


def _harte(label: str) -> kp.Heard | None:
    """A Harte label as heard. One written as a list of degrees only ('C:(bb3,b5,bb7)', '(*3,4,*5,b7)': ChoCo's
    partitions converted from Roman numerals, a few in rock-corpus) is read from its degrees, the root included
    unless '*1', a starred degree left out; kp.heard_label would read it as major."""
    root, _, rest = label.partition(":")
    if not rest.startswith("("):
        return kp.heard_label(label)
    degrees = rest[1:].split(")")[0].split(",")
    tones: set[Interval] = {Interval(0)}
    for d in (d.strip() for d in degrees):
        base = d.lstrip("*b#")
        if base not in _DEGREES:
            return None
        step = interval(_DEGREES[base] - d.count("b") + d.count("#"))
        (tones.discard if d.startswith("*") else tones.add)(step)
    try:
        r = note(root)
    except (KeyError, ValueError, IndexError):
        return None
    kind = triad(tones)
    return kp.Heard((r, kind) if kind in ("maj", "min", "dim") else None, frozenset(up(r, t) for t in tones), 1.0,
                    label)


def _bar_strength(bar: int, beat_in_bar: float) -> int:
    """`strength` from a bar's number (from 0, the first bar counted) and the beat in it (from 1)."""
    if abs(beat_in_bar - 1) > 1e-3:
        return 0
    return 3 if bar % 4 == 0 else 2 if bar % 2 == 0 else 1


def _choco_strength(anns: list[dict[str, Any]], score: bool) -> Callable[[float], int]:
    """Each chord's metrical strength from the partition's own beats: its "beat" annotation (isophonics: each beat's
    place in its bar, the bars counted from the first beat 1), or the scores' bar.beat times (when-in-rome,
    rock-corpus: 2.3 is bar 2, beat 3; 2.1666 bar 2, beat 1.666). 0 for all when there are neither."""
    if score:
        first = None

        def from_time(t: float) -> int:
            nonlocal first
            bar = int(t)
            first = bar if first is None else first
            return _bar_strength(bar - first, round((t - bar) * 10, 3))
        return from_time
    beats = sorted((o["time"], float(o["value"])) for a in anns if a.get("namespace") == "beat" for o in a["data"])
    if not beats:
        return lambda t: 0
    bars, n = [], -1
    for t, v in beats:
        n += abs(v - 1) < 1e-3
        bars.append((t, max(n, 0), v))
    times = np.array([t for t, _, _ in bars])
    gap = float(np.median(np.diff(times))) if len(times) > 1 else 0.5

    def from_beats(t: float) -> int:
        i = int(np.argmin(np.abs(times - t)))
        if abs(times[i] - t) > gap / 4:   # not on a beat
            return 0
        return _bar_strength(bars[i][1], bars[i][2])
    return from_beats


def choco(path: Path) -> Song | None:
    data = json.loads(path.read_text(encoding="utf-8"))
    anns = data.get("annotations", [])
    # The first key annotation and the first chord one: schubert-winterreise-audio has two of each (two annotators);
    # the partitions converted from scores name their chords "chord_harte" (beside "chord_roman")
    key_ann = next((a for a in anns if a.get("namespace") == "key_mode"), None)
    chord_ann = next((a for n in ("chord", "chord_harte") for a in anns if a.get("namespace") == n), None)
    if key_ann is None or not key_ann["data"] or chord_ann is None:
        return None
    key_obs = sorted(key_ann["data"], key=lambda o: o["time"])
    raw = [(o["time"], o["duration"], _harte(str(o["value"]))) for o in chord_ann["data"]]
    raw = [(t, d, h) for t, d, h in raw if h is not None and d > 0]
    if not raw:
        return None
    unit = statistics.median(d for _, d, _ in raw) / 2
    # The sections, where a partition has them ("segment_open": isophonics, jaah): the first chord at or after each
    # section's start opens it (keypath.Costs.section); silence is no section
    starts = sorted(o["time"] for a in anns if a.get("namespace") == "segment_open" for o in a["data"]
                    if str(o["value"]).lower() != "silence")
    strong = _choco_strength(anns, any(a.get("namespace") == "chord_roman" for a in anns))
    chords: list[kp.Heard] = []
    labels: list[Label] = []
    for t, d, h in raw:
        h = replace(h, strength=strong(t))
        if starts and starts[0] <= t + 1e-6:
            h = replace(h, opens=True)
            while starts and starts[0] <= t + 1e-6:
                starts.pop(0)
        k = [o for o in key_obs if o["time"] <= t + 1e-6] or key_obs[:1]
        lab = _key_label(str(k[-1]["value"]))
        if lab is not None and path.stem.startswith(TONIC_ONLY):
            lab = Label(lab.tonic, None)
        if lab is None:
            continue
        chords.append(replace(h, beats=d / unit))
        labels.append(lab)
    return Song(path.stem, chords, labels, [TEMPO] * len(chords)) if chords else None


def choco_half(path: Path) -> str:
    """The half of ChoCo a file is in, "dev" or "holdout": the parity of the first byte of its name's SHA-256, so the
    split is fixed by the name alone and about even in every partition."""
    return "holdout" if hashlib.sha256(path.stem.encode()).digest()[0] % 2 else "dev"


def choco_files(folder: Path, partition: str) -> list[Path]:
    files = sorted(folder.glob(f"{partition}_*.jams"), key=lambda p: int(p.stem.rsplit("_", 1)[1]))
    meta = folder.parent / "meta.csv"
    if not meta.exists():
        return files
    seen, keep = set(), set()
    with meta.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rid = row.get("id") or ""
            if not rid.startswith(partition + "_"):
                continue
            # meta.csv leaves "artist" empty: the audio partitions name the performers, the scores the composers, and
            # a song cycle's or a sonata's movements share their title with others
            who = tuple((row.get(c) or "").strip().lower() for c in
                        ("title", "artist", "performers", "composers", "collection", "movement", "movement_no"))
            if not who[0] or who not in seen:
                keep.add(rid)
            seen.add(who)
    return [p for p in files if p.stem in keep] if keep else files


def _section_label(sec: chordfile.Section, beat: float) -> Label:
    keys = sorted(sec["keys"], key=lambda k: k["beat"])
    k = [k for k in keys if k["beat"] <= beat] or keys[:1]
    return Label(note(k[-1]["tonic"]), SCALE_NAMES.get(k[-1]["scale"].replace(" ", "").lower()))


def beat_sureness(beats: Sequence[Sequence[object]], spread: float = 0.05, wide: float = 0.15, around: int = 4) -> dict[float, float]:
    """How sure each of band mode's beats is (its time -> 0-1), from the beats alone (Beat This! saves no
    probabilities): the steadiness of the beat intervals around it (1 up to `spread` of their coefficient of
    variation, 0 from `wide`), times the share of the bars around it (`around` on each side) that have the song's
    usual number of beats. A beat grid that drifts or bars that come and go make the arrivals on strong places guesses."""
    t = [float(str(b[0])) for b in beats]
    if len(t) < 3:
        return {}
    gaps = [b - a for a, b in zip(t, t[1:])]
    starts = [i for i, b in enumerate(beats) if int(str(b[2])) == 1]
    lengths = [b - a for a, b in zip(starts, starts[1:])]
    usual = statistics.mode(lengths) if lengths else 0
    out: dict[float, float] = {}
    for i, x in enumerate(t):
        g = gaps[max(0, i - around):i + around]
        cv = statistics.pstdev(g) / statistics.fmean(g) if len(g) > 1 and statistics.fmean(g) > 0 else 0.0
        steady = min(1.0, max(0.0, (wide - cv) / (wide - spread)))
        k = sum(1 for s in starts if s <= i) - 1
        near = lengths[max(0, k - around):k + around] if k >= 0 else lengths[:around]
        bars = sum(1 for n in near if n == usual) / len(near) if near else 1.0
        out[round(x, 3)] = steady * bars
    return out


def band(folder: Path, min_agree: float) -> Song | None:
    """Band mode's chords of a song (its cached dump's "beat_labels", results.band_dump; none is made here), one per
    beat, consecutive equal ones merged, with the key of the community section placed there (section_eval's
    placements, found with band mode's own roots, at least `min_agree` of a section's roots agreeing), the section's
    chord on that beat, and the key band mode showed (its "key_log")."""
    import chart_eval
    import section_eval
    dump_path = results.band_dump(folder.name)
    if not dump_path.exists():
        return None
    dump = json.loads(dump_path.read_text(encoding="utf-8"))
    # each beat's bar (the dump's "beats": time, bar, beat in bar, ...), the bars counted from the first
    bar_of = {round(float(b[0]), 3): int(b[1]) for b in dump.get("beats") or []}
    bar0 = min(bar_of.values(), default=0)
    beats = dump.get("beat_labels") or []
    sections = [sec for sec in chordfile.sections(folder) if sec.get("keys") and len(section_eval.section_beats(sec)) >= 8]
    if not beats or not sections:
        return None
    shown = [(float(a), chart_eval.label_chord(str(lab))) for a, _, lab, _ in beats]
    at = section_eval.lookup(shown)
    found = section_eval.claim(sections, lambda sec: section_eval.placements(sec, at, float(beats[-1][1]), min_agree))
    placed = [(start, period, sec) for i, sec in enumerate(sections) for start, period, _ in found[i]]

    def where(t: float) -> tuple[Label | None, kp.Heard | None]:
        for start, period, sec in placed:
            b = (t - start) / period + 1   # the section's beats count from 1
            if 1 <= b < max(c["beat"] + c["beats"] for c in sec["chords"]):
                c = next((c for c in sec["chords"] if c["beat"] <= b < c["beat"] + c["beats"]), None)
                return _section_label(sec, b), None if c is None else kp.heard(c["name"])
        return None, None
    key_log = dump.get("key_log") or []

    def band_key(t: float) -> tuple[PitchClass, bool] | None:
        k = [e for e in key_log if e[0] <= t]
        if not k:
            return None
        tonic, pcs = PitchClass(int(k[-1][1])), {int(p) for p in k[-1][3]}
        return tonic, up(tonic, 3) in pcs and up(tonic, 4) not in pcs
    sure = beat_sureness(dump.get("beats") or [])
    song = Song(folder.name, [], [], [], [], [], [])
    assert song.truth is not None and song.errors is not None and song.shown is not None
    for a, e, lab, n in beats:
        h = kp.heard_label(str(lab), 1.0)
        if h is None:
            continue
        bar = bar_of.get(round(float(a), 3))
        h = replace(h, strength=0 if bar is None else _bar_strength(bar - bar0, float(n)), sure=sure.get(round(float(a), 3), 1.0))
        label, truth = where((float(a) + float(e)) / 2)
        if song.chords and song.chords[-1].name == h.name and song.labels[-1] == label \
                and (song.truth[-1] is None) == (truth is None) and (truth is None or song.truth[-1].name == truth.name):
            song.chords[-1] = replace(song.chords[-1], beats=song.chords[-1].beats + 1)
            continue
        song.chords.append(h)
        song.labels.append(label)
        song.bpm.append(TEMPO)
        song.truth.append(truth)
        song.errors.append(truth is not None and truth.triad is not None and h.triad != truth.triad)
        song.shown.append(band_key(float(a)))
    return song if any(lab is not None for lab in song.labels) else None


def plant(chords: Sequence[kp.Heard], rate: float, rng: random.Random) -> tuple[list[kp.Heard], list[bool]]:
    """The chords with a share `rate` replaced by a likely recognition error (module's docstring)."""
    out, planted = [], []
    for h in chords:
        if h.triad is None or h.triad[1] == "dim" or rng.random() >= rate:
            out.append(h)
            planted.append(False)
            continue
        t = triads.Triad(h.triad[0], h.triad[1] == "maj")
        how = rng.choice(["P", "L", "R", "+1", "-1", "+2", "-2"])
        if how in "PLR":
            n = {"P": triads.P, "L": triads.L, "R": triads.R}[how](t)
        else:
            n = triads.Triad(up(t.root, int(how) % CLOCK), t.major)
        name = f"{n.root}{'' if n.major else 'm'}"
        notes = frozenset(modes.notes((n.root, "maj" if n.major else "min")))
        out.append(kp.Heard((n.root, "maj" if n.major else "min"), notes, h.beats, f"planted:{name}", h.opens, h.strength))
        planted.append(True)
    return out, planted


def tracker_keys(song: Song, chords: Sequence[kp.Heard]) -> list[tuple[PitchClass, bool] | None]:
    """KeyTracker's key at the start of each chord, fed beat by beat."""
    tr = KeyTracker()
    out: list[tuple[PitchClass, bool] | None] = []
    t = 0.0
    for h, bpm in zip(chords, song.bpm, strict=True):
        out.append((tr.key.tonic, tr.key.minor) if tr.key else None)
        prof = np.zeros(CLOCK)
        for n in h.notes:
            prof[n] = 1.0
        live = LiveChord(h.triad[0], {"maj": "", "min": "m", "dim": "dim"}[h.triad[1]], h.triad[0]) if h.triad else None
        for _ in range(max(1, round(h.beats))):
            t += 60.0 / bpm
            tr.add_beat(prof, live, t)
    return out


@dataclass
class Tally:
    key: float = 0.0
    key_n: float = 0.0
    notes: float = 0.0
    notes_n: float = 0.0
    found: int = 0          # changes found
    found_hit: int = 0      # of those, matching a labelled change
    truth: int = 0          # labelled changes
    truth_hit: int = 0      # of those, found
    visit_hit: int = 0      # of those, found or heard as a visit: a chord tagged secondary resolving to the new tonic
    moved: int = 0          # labelled changes where the seven notes change (not a relative key or a mode)
    moved_hit: int = 0      # of those, found
    songs: int = 0
    bor_tp: float = 0.0
    bor_pred: float = 0.0
    bor_true: float = 0.0
    sus_tp: int = 0
    sus_pred: int = 0
    sus_true: int = 0

    def add(self, other: "Tally") -> None:
        for k, v in vars(other).items():
            setattr(self, k, getattr(self, k) + v)

    def row(self) -> list[str]:
        def pct(a: float, b: float) -> str:
            return f"{100 * a / b:.1f}" if b else "-"
        return [pct(self.key, self.key_n), pct(self.notes, self.notes_n), pct(self.found_hit, self.found),
                pct(self.truth_hit, self.truth), pct(self.visit_hit, self.truth), pct(self.moved_hit, self.moved), f"{(self.found - self.found_hit) / max(self.songs, 1):.2f}",
                pct(self.bor_tp, self.bor_pred), pct(self.bor_tp, self.bor_true), pct(self.sus_tp, self.sus_pred),
                pct(self.sus_tp, self.sus_true)]


HEADER = ["key %", "notes %", "changes P", "changes R", "visits R", "moves R", "false/song", "borrowed P", "borrowed R", "suspect P",
          "suspect R"]


def _parent(tonic: PitchClass, notes: frozenset[PitchClass]) -> PitchClass | None:
    for p in map(PitchClass, range(CLOCK)):
        if notes == frozenset(modes.key_scale(p, False)):
            return p
    return None


def score(song: Song, chords: Sequence[kp.Heard], planted: Sequence[bool],
          keys: Sequence[tuple[PitchClass, bool | None, frozenset[PitchClass] | None] | None],
          tags: Sequence[kp.Tag] | None, within: float) -> Tally:
    t = Tally(songs=1)
    starts, s = [], 0.0
    for h in chords:
        starts.append(s)
        s += h.beats
    refs = song.truth or song.chords
    for i, (h, lab, k) in enumerate(zip(chords, song.labels, keys, strict=True)):
        w = h.beats
        if lab is None:
            continue
        t.key_n += w
        if k is not None and k[0] == lab.tonic and (lab.minor is None or k[1] == lab.minor):
            t.key += w
        ln = lab.notes()
        if ln is not None and (_parent(lab.tonic, ln) is not None or lab.scale in kp.HARMONIC):   # the reader's scales
            t.notes_n += w
            if k is not None and k[2] is not None and k[2] == ln:
                t.notes += w
        ref = refs[i]
        if tags is not None and not planted[i] and ref is not None and ref.triad is not None and ln is not None:
            outside = not frozenset(modes.notes(ref.triad)) <= ln
            said = tags[i] in ("borrowed", "secondary")
            t.bor_true += w * outside
            t.bor_pred += w * said
            t.bor_tp += w * (outside and said)
        if tags is not None and chords[i].triad is not None:
            said = tags[i] in ("suspect", "outside")
            t.sus_true += planted[i]
            t.sus_pred += said
            t.sus_tp += planted[i] and said

    def visited(i: int) -> bool:
        """Whether the new key's tonic triad, at a labelled change at chord i, is reached from a chord tagged
        secondary within `within` beats of the change or in the first 16 beats of the new key (a tonicization)."""
        lab = song.labels[i]
        if lab is None or tags is None:
            return False
        tonic = (lab.tonic, "min" if lab.minor else "maj")
        return any(tags[j] == "secondary" and chords[j + 1].triad == tonic for j in range(max(i - 1, 0), len(chords) - 1)
                   if starts[j] <= starts[i] + 16 and starts[j] >= starts[i] - within and song.labels[j + 1] == lab)

    def changes(seq: Sequence[tuple[PitchClass, bool | None] | None]) -> list[float]:
        return [starts[i] for i in range(1, len(seq)) if seq[i] != seq[i - 1] and seq[i] is not None
                and seq[i - 1] is not None]
    truth = changes([None if lab is None else (lab.tonic, lab.minor) for lab in song.labels])
    found = changes([(k[0], k[1]) if k else None for k in keys])
    t.truth, t.found = len(truth), len(found)
    t.truth_hit = sum(any(abs(a - b) <= within for b in found) for a in truth)
    t.found_hit = sum(any(abs(a - b) <= within for b in truth) for a in found)
    t.visit_hit = sum(any(abs(starts[i] - b) <= within for b in found) or visited(i)
                      for i in range(1, len(chords)) if starts[i] in truth)
    notes = [None if lab is None else lab.notes() for lab in song.labels]
    moved = [starts[i] for i in range(1, len(notes)) if notes[i] is not None and notes[i - 1] is not None
             and notes[i] != notes[i - 1]]
    t.moved = len(moved)
    t.moved_hit = sum(any(abs(a - b) <= within for b in found) for a in moved)
    return t


QUALITY = {"maj": "", "min": "m", "dim": "dim", "aug": "aug"}


def stretches(chords: Sequence[kp.Heard], reading: kp.Reading, costs: kp.Costs) -> list[dict[str, object]]:
    """The study reading's stretches with the homes the listener may pick (keypath.candidates): each home's vote, the
    chords' tags and Roman numerals read from it (theory.numeral), for --timeline."""
    path = [kp.KEYS.index(k) for k in reading.keys if k is not None]
    out: list[dict[str, object]] = []
    for st in kp.candidates(chords, path, costs):
        homes = []
        for home, vote, tags in st.homes:
            nums = [h.name if h.triad is None else theory.numeral(h.triad[0], QUALITY.get(h.triad[1], ""), home.tonic, kp.scale(home))
                    for h in chords[st.first:st.last]]
            homes.append({"home": home.name(), "vote": round(vote, 2), "tags": tags, "numerals": nums})
        out.append({"first": st.first, "last": st.last, "homes": homes})
    return out


def place_key(p: kp.Place | None) -> tuple[PitchClass, bool, frozenset[PitchClass]] | None:
    return None if p is None else (p.tonic, p.minor, kp.scale(p))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", default="community")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--holdout", action="store_true")
    group.add_argument("--all", action="store_true")
    group.add_argument("--dev", action="store_true", help="the dev songs (the default but for ChoCo, read whole by default)")
    ap.add_argument("--choco", type=Path, default=paths.PRIVATE / "datasets" / "choco" / "v1.0.0" / "jams")
    ap.add_argument("--errors", type=float, default=0.0)
    ap.add_argument("--min-agree", type=float, default=0.6, help="band: share of a section's roots right to place it")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--lags", type=float, nargs="*", default=[8.0, 16.0, 32.0])
    ap.add_argument("--hold", type=float, default=0.0, help="beats another key must be read before the live key changes")
    ap.add_argument("--rethink", type=float, help="live: lead in tonic votes that lets the home change within the same notes")
    ap.add_argument("--within", type=float, default=4.0)
    ap.add_argument("--no-tracker", action="store_true")
    ap.add_argument("--form", action="store_true", help="community: sections in the order of the song's form, repeats again")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--timeline", type=Path, help="also write each song's chords, labels, keys and tags read (JSON)")
    ap.add_argument("--cost", nargs="*", default=[], help="NAME=VALUE: a keypath.Costs setting changed, for trials")
    args = ap.parse_args()

    song_list: list[Song] = []
    if args.source == "community":
        split = results.split()
        want = None if args.all else ("holdout" if args.holdout else "dev")
        for folder in songs.every():
            if want and split.get(folder.name) != want:
                continue
            s = community(folder, args.form)
            if s:
                song_list.append(s)
    elif args.source == "band":
        split = results.split()
        want = None if args.all else ("holdout" if args.holdout else "dev")
        for folder in songs.every():
            if want and split.get(folder.name) != want:
                continue
            s = band(folder, args.min_agree)
            if s:
                song_list.append(s)
    elif args.source.startswith("choco:"):
        half = "holdout" if args.holdout else "dev" if args.dev else None
        for f in choco_files(args.choco, args.source.split(":", 1)[1]):
            if half and choco_half(f) != half:
                continue
            s = choco(f)
            if s:
                song_list.append(s)
    else:
        sys.exit(f"unknown source {args.source}")
    song_list = song_list[:args.limit] if args.limit else song_list

    readers = ["path"] + [f"live-{lag:g}" for lag in args.lags] + ([] if args.no_tracker else ["tracker"])
    totals = {r: Tally() for r in readers}
    per_song: dict[str, list[Tally]] = {r: [] for r in readers}   # for the interval: songs are resampled, not beats
    lines = ["| song | reader | " + " | ".join(HEADER) + " |", "|" + "---|" * (len(HEADER) + 2)]
    rng = random.Random(args.seed)
    costs = replace(kp.Costs(), **{k: float(v) for k, v in (c.split("=") for c in args.cost)})
    # band mode's beats: no arrival or loop votes where they are unsure (keypath.BAND_ARRIVAL_GATE), unless --cost says
    if args.source == "band" and not any(c.startswith("arrival_gate=") for c in args.cost):
        costs = replace(costs, arrival_gate=kp.BAND_ARRIVAL_GATE)
    # band mode's heard chords, whole song: a root heard major and minor counts by root and fifth (keypath.BAND_THIRD_UNSURE)
    whole = (replace(costs, third_unsure=kp.BAND_THIRD_UNSURE)
             if args.source == "band" and not any(c.startswith("third_unsure=") for c in args.cost) else costs)
    timeline: list[dict[str, object]] = []
    for song in song_list:
        if song.errors is not None:
            chords, planted = song.chords, song.errors   # band mode's own errors against the sections
        else:
            chords, planted = plant(song.chords, args.errors, rng) if args.errors else (song.chords, [False] * len(song.chords))
        row: dict[str, object] = {
            "song": song.name, "chords": [h.name for h in chords], "beats": [h.beats for h in chords],
            "label": [None if lb is None else f"{SHARP_NAMES[lb.tonic]} {lb.scale or '?'}" for lb in song.labels],
            "planted": list(planted), "notes": [sorted(h.notes) for h in chords]}
        keys_read: dict[str, list[str | None]] = {}
        tags_read: dict[str, list[kp.Tag]] = {}
        row["keys"], row["tags"] = keys_read, tags_read
        timeline.append(row)
        for r in readers:
            if r == "tracker":
                tk = song.shown if song.shown is not None else tracker_keys(song, chords)
                keys = [(k[0], k[1], frozenset(modes.key_scale(k[0], k[1]))) if k else None for k in tk]
                tally = score(song, chords, planted, keys, None, args.within)
                keys_read[r] = [None if k is None else f"{SHARP_NAMES[k[0]]} {'minor' if k[1] else 'major'}" for k in tk]
            else:
                reading = kp.read(chords, whole) if r == "path" else kp.follow(chords, float(r.split("-")[1]), costs, args.hold, args.rethink)
                tally = score(song, chords, planted, [place_key(p) for p in reading.keys], reading.tags, args.within)
                keys_read[r] = [None if p is None else p.name() for p in reading.keys]
                if r == "path" and args.timeline:
                    row["stretches"] = stretches(chords, reading, whole)
                tags_read[r] = reading.tags
            totals[r].add(tally)
            per_song[r].append(tally)
            lines.append(f"| {song.name} | {r} | " + " | ".join(tally.row()) + " |")

    print(f"{args.source}: {len(song_list)} songs, {sum(len(s.chords) for s in song_list)} chords, "
          f"{sum(t.truth for t in [totals['path']])} labelled key changes, "
          + (f"{sum(sum(s.errors or []) for s in song_list)} chords unlike the label" if args.source == "band"
             else f"planted errors {args.errors:.0%}"))
    print("reader     " + "  ".join(h.rjust(10) for h in HEADER))
    for r in readers:
        print(f"{r:<10} " + "  ".join(v.rjust(10) for v in totals[r].row()))
    for r in readers:
        ci = evalstats.ratio_ci([t.key for t in per_song[r]], [t.key_n for t in per_song[r]])
        print(f"interval   {r}: key % 95% [{ci[0]:.1%}, {ci[1]:.1%}] over {len(per_song[r])} songs resampled"
              if ci else f"interval   {r}: too few songs")
    out = args.out or paths.OUT / "keypath" / f"keypath_eval_{args.source.replace(':', '_')}_e{args.errors:g}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"per song: {out}")
    if args.timeline:
        args.timeline.write_text(json.dumps(timeline, ensure_ascii=False), encoding="utf-8")
        print(f"timeline: {args.timeline}")


if __name__ == "__main__":
    main()
