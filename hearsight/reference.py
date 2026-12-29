"""A song's reference: its notes, beats, bars and chord symbols, from reference.mid and the sheets.

The reference MIDI (scripts/gp_to_midi.py: a Guitar Pro tab or MuseScore score played out, one
track per instrument) gives perfect notes and the exact beat grid. This module reads:

  notes        every pitched note (onset, offset in seconds, pitch, velocity, track, family);
               drums (channel 10) are kept apart. Exact duplicates across tracks (a part doubled
               on two tracks for two sounds) are kept once. A bent note has the pitch it reaches, not
               its fret's (hearsight/reached.py); one that rests between two pitches (a quarter tone)
               keeps the written pitch, marked `between`: it is left out where notes are counted into
               the 12 pitch classes (chords, key, scale).
  beats, bars  from the tempo map and the time signatures (the MIDI's, else the Guitar Pro
               tab's bars in played order, else 4/4). The beat is the time signature's unit,
               a dotted quarter in 6/8, 9/8 and 12/8.
  chords       chord symbols written in the sheets, placed on the MIDI's time line:
               - Guitar Pro 3-5 chord names on beats (PyGuitarPro), in the same played order as
                 gp_to_midi.py;
               - MusicXML <harmony> (MuseScore Studio exports .gp/.gpx/.mscz to MusicXML),
                 repeats, endings, D.S./D.C. and coda played out here; used only when the
                 played-out length matches the MIDI's;
               - a chart (hearsight/chordfile.py: bars + chords, written against the recording):
                 placed on the MIDI's bars at the bar offset where its chords best fit the MIDI's notes.
               A symbol holds until the next one, but at most MAX_HOLD_BARS bars (tabs often name
               a chord only the first time a riff is played): beyond that, no reference.
  key          from the chords (which key's diatonic chords they are, the tonic and dominant
               counting extra) and the key signature when the sheet has one. Only a reference:
               the relative major/minor is decided by the chords.
  markers      section names written in the sheet (MuseScore's rehearsal marks in the MIDI, or
               the tab's section markers), with their times.

The chord names are parsed into RefChord: root, kind (maj, min, dim, aug, sus, 5), the seventh
(7, maj7, 6, dim7, m7♭5) and the slash bass. Tests compare root and triad kind; sus and power
chords count for the root only.
"""

import re
import subprocess
import xml.etree.ElementTree as ET
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import mido
import numpy as np
import numpy.typing as npt

from hearsight import chordfile, chordname, gm, modes, paths, reached, songs
from hearsight.pitch import CHORDS, FIFTH, TRIAD_QUALITY, Interval, Pitch, PitchClass, Quality, between, interval, up

MAX_HOLD_BARS = 4
MUSESCORE = Path(r"C:\Program Files\MuseScore 4\bin\MuseScore4.exe")
XML_CACHE = paths.OUT / "study" / "xml"

# Instrument families: by GM program (gm.reference_family), track names override (voice, bass)
VOICE_WORDS = ("voc", "voice", "voix", "vox", "voz", "singer", "sing ", "choir", "oohs", "chant")
BASS_WORDS = ("bass", "basse", "bajo", "baixo")
CHORD_FAMILIES = ("piano", "organ", "guitar", "strings", "synth pad", "mallets", "brass", "reed", "pipe", "synth lead", "other")


def family(program: int | None, name: str) -> str:
    low = name.lower()
    if any(w in low for w in VOICE_WORDS):
        return "voice"
    if any(w in low for w in BASS_WORDS):
        return "bass"
    return gm.reference_family(program or 0)


# ---------- chord names ----------

@dataclass(frozen=True)
class RefChord:
    root: PitchClass
    kind: str  # maj, min, dim, aug, sus, 5
    seventh: str  # "", "7", "maj7", "6", "dim7", "m7♭5"
    name: str  # as written (normalised spelling)
    bass: PitchClass | None = None

    @property
    def triad(self) -> tuple[PitchClass, str] | None:
        """(root, kind) when the kind is a triad the tests score, else None."""
        return (self.root, self.kind) if self.kind in ("maj", "min", "dim", "aug") else None


def parse_name(text: str) -> RefChord | None:
    """A chord name ('Am9', 'F#7sus4', 'Bbmaj7/D', 'C#m7b5', 'G13', 'E5') -> RefChord, or None
    for no chord (N.C.) or a name it can't read: hearsight/chordname.py's generous reading. A '?'
    after the name (a guess in a chart) is left out of the RefChord."""
    c = chordname.read(text)
    return None if c is None else RefChord(c.root, c.kind, c.seventh, c.text, c.bass)


XML_KINDS = {"major": "", "minor": "m", "augmented": "aug", "diminished": "dim", "dominant": "7",
             "major-seventh": "maj7", "minor-seventh": "m7", "diminished-seventh": "dim7", "augmented-seventh": "aug7",
             "half-diminished": "m7b5", "major-minor": "mmaj7", "major-sixth": "6", "minor-sixth": "m6",
             "dominant-ninth": "9", "major-ninth": "maj9", "minor-ninth": "m9", "dominant-11th": "11",
             "major-11th": "maj11", "minor-11th": "m11", "dominant-13th": "13", "major-13th": "maj13",
             "minor-13th": "m13", "suspended-second": "sus2", "suspended-fourth": "sus4", "power": "5"}


def _xml_chord(h: ET.Element) -> RefChord | None:
    """A MusicXML <harmony> element -> RefChord, or None (N.C., unreadable)."""
    root = h.find("root")
    kind = h.find("kind")
    if root is None or kind is None or kind.text in (None, "none"):
        return None
    step = cast(str, root.findtext("root-step"))
    alter = int(float(root.findtext("root-alter") or 0))
    quality = XML_KINDS.get(kind.text.strip())
    if quality is None:
        quality = (kind.get("text") or "").strip()
    for d in h.findall("degree"):
        value, alt, typ = d.findtext("degree-value"), int(float(d.findtext("degree-alter") or 0)), d.findtext("degree-type")
        if typ == "add":
            quality += f"add{'b' if alt < 0 else '#' if alt > 0 else ''}{value}"
    name = step + {1: "#", -1: "b", 0: ""}.get(alter, "") + quality
    b = h.find("bass")
    if b is not None:
        name += "/" + cast(str, b.findtext("bass-step")) + {1: "#", -1: "b", 0: ""}.get(int(float(b.findtext("bass-alter") or 0)), "")
    return parse_name(name)


# ---------- the MIDI: notes, tempo map, bars ----------

@dataclass
class Note:
    onset: float
    offset: float
    pitch: Pitch  # the one reached, for a bent note
    velocity: int
    track: str
    family: str
    between: bool = False  # it rests between two pitches: `pitch` is then the written one, and no pitch class counts it


@dataclass
class Reference:
    song: str
    notes: list[Note]  # pitched Notes, by onset
    drums: list[tuple[float, int]]  # (time, GM drum note)
    beats: npt.NDArray[np.float64]  # beat times (s)
    beat_in_bar: npt.NDArray[np.int_]  # 0 = downbeat
    beats_per_bar: npt.NDArray[np.int_]  # bar length (beats) of each beat's bar
    bpm: npt.NDArray[np.float64]  # tempo at each beat (beats per minute, in the beat unit)
    chords: list[tuple[float, float, RefChord]] = field(default_factory=list)  # (start s, end s, RefChord)
    chord_source: str = ""
    chord_fit: float | None = None  # web chord order: how well the aligned chords fit the notes (template score)
    markers: list[tuple[float, str]] = field(default_factory=list)  # (time s, section name written in the sheet)
    key_signature: int | None = None  # sharps (+) or flats (-) of the sheet, if it has one
    key: tuple[PitchClass, bool] | None = None  # (tonic, minor) from the chords, if there are chords
    meter_source: str = ""
    ticks_per_beat: int = 480
    tick_to_s: "TempoMap | None" = None

    @property
    def downbeats(self) -> npt.NDArray[np.float64]:
        downs: npt.NDArray[np.float64] = self.beats[self.beat_in_bar == 0]
        return downs

    @property
    def tracks(self) -> dict[str, str]:
        """{track name: family} of the pitched tracks."""
        return {n.track: n.family for n in self.notes}

    def chord_at(self, t: float) -> RefChord | None:
        """The reference chord sounding at time t, or None (unknown, or no chord)."""
        for s, e, c in self.chords:
            if s <= t < e:
                return c
        return None


class TempoMap:
    def __init__(self, tempos: Sequence[tuple[int, int]], tpq: int) -> None:
        self.tpq = tpq
        self.ticks = [t for t, _ in tempos]
        self.secs: list[float]
        self.secs, s = [], 0.0
        for i, (t, tempo) in enumerate(tempos):
            if i:
                s += (t - tempos[i - 1][0]) * tempos[i - 1][1] / 1e6 / tpq
            self.secs.append(s)
        self.tempos = [tempo for _, tempo in tempos]

    def __call__(self, tick: float) -> float:
        i = max(0, int(np.searchsorted(self.ticks, tick, side="right")) - 1)
        return self.secs[i] + (tick - self.ticks[i]) * self.tempos[i] / 1e6 / self.tpq

    def bpm(self, tick: float) -> float:
        i = max(0, int(np.searchsorted(self.ticks, tick, side="right")) - 1)
        return 60e6 / self.tempos[i]


def in_ticks(mid: mido.MidiFile) -> list[tuple[float, Any]]:
    """Every message of the file with its tick, in order."""
    t, out = 0, []
    for msg in mido.merge_tracks(mid.tracks):
        t += msg.time
        out.append((t, msg))
    return out


def read_midi(path: str | Path) -> tuple[list[Note], list[tuple[float, int]], TempoMap,
                                        list[tuple[int, tuple[int, int]]], int, dict[int, str]]:
    """-> (notes, drums, tempo map, time signatures [(tick, num, den)], last tick, section
    markers {tick: name})."""
    mid = mido.MidiFile(path)
    tpq: int = mid.ticks_per_beat
    tempos: dict[int, int] = {}
    sigs: dict[int, tuple[int, int]] = {}
    markers: dict[int, str] = {}
    programs: dict[int, int] = {}  # channel -> first program (MuseScore puts a second staff in its own track)
    # (on tick, pitch, velocity, track index, track name, program, off tick)
    raw: list[tuple[int, Pitch, int, int, str, int | None, int]] = []
    channels: list[int] = []  # the channel of each note of raw
    drums: list[tuple[int, int]] = []
    open_: dict[tuple[int, int], tuple[int, Pitch, int, int, str, int | None]]
    prog: int | None
    last: int = 0
    for track in mid.tracks:
        tick = 0
        for msg in track:
            tick += msg.time
            if msg.type == "program_change":
                programs.setdefault(msg.channel, msg.program)
    for ti, track in enumerate(mid.tracks):
        tick, name, prog, open_ = 0, track.name.strip(), None, {}
        for msg in track:
            tick += msg.time
            last = max(last, tick)
            if msg.type == "set_tempo":
                tempos[tick] = msg.tempo
            elif msg.type == "time_signature":
                sigs[tick] = (msg.numerator, msg.denominator)
            elif msg.type == "marker" and msg.text.strip():
                # MuseScore writes a rehearsal mark's letter and its text as two markers: keep the longer
                if len(msg.text.strip()) > len(markers.get(tick, "")):
                    markers[tick] = msg.text.strip()
            elif msg.type == "program_change" and prog is None:
                prog = msg.program
            elif msg.type in ("note_on", "note_off"):
                key = (msg.channel, msg.note)
                if msg.type == "note_on" and msg.velocity > 0:
                    if msg.channel == 9:
                        drums.append((tick, msg.note))
                        continue
                    if key in open_:  # re-struck before its note-off: close the first
                        raw.append((*open_.pop(key), tick))
                        channels.append(msg.channel)
                    open_[key] = (tick, msg.note, msg.velocity, ti, name, prog if prog is not None else programs.get(msg.channel))
                elif key in open_:
                    raw.append((*open_.pop(key), tick))
                    channels.append(msg.channel)
        for (channel, _), v in open_.items():
            raw.append((*v, tick))
            channels.append(channel)
    tmap = TempoMap(sorted(tempos.items()) or [(0, 500000)], tpq)
    if tmap.ticks[0] != 0:
        tmap = TempoMap([(0, tmap.tempos[0])] + list(zip(tmap.ticks, tmap.tempos)), tpq)
    wheels = reached.wheels(in_ticks(mid))
    out: list[Note] = []
    seen = set()
    for (on, pitch, vel, ti, name, prog, off), channel in sorted(zip(raw, channels)):
        label = name or f"track {ti}"
        fam = family(prog, label)
        sounds = reached.reached(pitch, wheels.get(channel, []), on, max(off, on + 1))
        between = sounds is None
        shown = pitch if sounds is None else sounds
        if (on, shown, between, fam) in seen:
            continue  # the same part doubled on another track
        seen.add((on, shown, between, fam))
        out.append(Note(tmap(on), tmap(max(off, on + 1)), shown, vel, label, fam, between))
    out.sort(key=lambda n: (n.onset, n.pitch))
    return out, [(tmap(t), n) for t, n in sorted(drums)], tmap, sorted(sigs.items()), last, markers


def beat_grid(tmap: TempoMap, sigs: list[tuple[int, tuple[int, int]]],
              end_tick: int) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.int_], npt.NDArray[np.int_]]:
    """Beats from tick 0 to past the last note: (ticks, beat in bar, beats per bar)."""
    tpq = tmap.tpq
    sigs = sigs or [(0, (4, 4))]
    if sigs[0][0] != 0:
        sigs = [(0, sigs[0][1])] + sigs
    ticks: list[float] = []
    pos: list[int] = []
    per_bar: list[int] = []
    t: float
    for i, (start, (num, den)) in enumerate(sigs):
        stop = sigs[i + 1][0] if i + 1 < len(sigs) else end_tick + 1
        unit = tpq * 4 / den
        compound = num in (6, 9, 12) and den == 8
        beat = unit * 3 if compound else unit
        n = num // 3 if compound else num
        t, k = start, 0
        while t < stop - 1e-6:
            ticks.append(t)
            pos.append(k % n)
            per_bar.append(n)
            t += beat
            k += 1
    return np.array(ticks), np.array(pos), np.array(per_bar)


# ---------- Guitar Pro 3-5: played order, bars, chord names ----------

def parse_gp(path: Path) -> Any:
    """guitarpro.parse with the tab's text read as cp1252 (PyGuitarPro's default) or, when a name holds a byte
    cp1252 lacks (0x81, 0x8D, 0x8F, 0x90, 0x9D), as latin-1, which reads every byte: only names change."""
    import guitarpro
    try:
        return guitarpro.parse(str(path))
    except guitarpro.GPException as e:
        if not isinstance(e.__cause__, UnicodeDecodeError):
            raise
        return guitarpro.parse(str(path), encoding="latin-1")


def gp_play_order(headers: Sequence[Any]) -> list[int]:
    """Indices of the measures in played order, repeats and alternate endings expanded.

    A repeat-end with no repeat-start of its own repeats from the bar after the previous repeat's end,
    or from the beginning when there is none. The section's start never moves back and each start is
    returned to at most as often as the largest repeat-end asks, so the order is finite on any input."""
    order: list[int] = []
    i = 0
    start = 0
    passes: dict[int, int] = {}
    while i < len(headers):
        h = headers[i]
        if h.isRepeatOpen and passes.get(i, 0) == 0:
            start = i
        done = passes.get(start, 0)  # repeats of the current section already played
        if h.repeatAlternative and not (h.repeatAlternative >> done) & 1:
            i += 1  # an ending for another pass
            continue
        order.append(i)
        if h.repeatClose > 0 and done < h.repeatClose:
            passes[start] = done + 1
            i = start
            continue
        if h.repeatClose > 0:
            passes[start] = 0
            start = i + 1  # the next repeat-end with no start of its own goes back to the bar after this one
        i += 1
    return order


def read_gp(path: Path, tpq: int) -> tuple[list[tuple[int, tuple[int, int]]], list[tuple[int, RefChord]], int | None,
                                          dict[int, str]]:
    """Guitar Pro 3-5 -> (time signatures [(tick, (num, den))], chords [(tick, RefChord)], key
    signature in sharps or None, section markers {tick: name}), ticks scaled to the MIDI's
    resolution."""
    import guitarpro
    song = parse_gp(path)
    order = gp_play_order(song.measureHeaders)
    scale = tpq / guitarpro.Duration.quarterTime
    starts: list[int] = []
    t = 0
    sigs: list[tuple[int, tuple[int, int]]] = []
    for i in order:
        h = song.measureHeaders[i]
        sig = (h.timeSignature.numerator, h.timeSignature.denominator.value)
        if not sigs or sigs[-1][1] != sig:
            sigs.append((round(t * scale), sig))
        starts.append(t)
        t += h.length
    best: list[tuple[int, RefChord]] = []
    for track in song.tracks:
        found: list[tuple[int, RefChord]] = []
        for pos, i in enumerate(order):
            measure = track.measures[i]
            offset = starts[pos] - measure.header.start
            for voice in measure.voices:
                for beat in voice.beats:
                    c = beat.effect.chord
                    if c is not None and c.name and (chord := parse_name(c.name)):
                        found.append((round((beat.start + offset) * scale), chord))
        if len(found) > len(best):
            best = found
    ks: int = song.measureHeaders[0].keySignature.value[0] if song.measureHeaders else 0
    markers: dict[int, str] = {round(starts[pos] * scale): song.measureHeaders[i].marker.title.strip()
               for pos, i in enumerate(order) if song.measureHeaders[i].marker and song.measureHeaders[i].marker.title.strip()}
    return sigs, sorted(set(best), key=lambda x: x[0]), (ks or None), markers


# ---------- MusicXML: repeats played out, chord symbols ----------

def musicxml_for(path: Path) -> Path | None:
    """MusicXML export of a .gp/.gpx/.mscz sheet (MuseScore Studio's command line), cached in out/."""
    XML_CACHE.mkdir(parents=True, exist_ok=True)
    out = XML_CACHE / f"{songs.name(path)}.{path.suffix[1:]}.musicxml"
    if not out.exists() and MUSESCORE.exists():
        subprocess.run([str(MUSESCORE), "-o", str(out), str(path)], capture_output=True, timeout=300)
    return out if out.exists() else None


# A measure read from MusicXML: (length in quarters, [(offset, RefChord or None)], marks, time signature).
# The marks' values differ by key: "time" (num, den), "key" fifths, "forward"/"backward" repeat times,
# "ending" the set of pass numbers, "segno", "coda", "dalsegno", "dacapo", "tocoda", "fine" their text
Measure = tuple[float, list[tuple[float, RefChord | None]], dict[str, Any], tuple[int, int]]


def _xml_measures(part: ET.Element) -> list[Measure]:
    """[(length in quarters, [(offset, RefChord or None)], marks)] for one <part>."""
    measures: list[Measure]
    measures, divisions, sig = [], 1, (4, 4)
    harm: list[tuple[float, RefChord | None]]
    marks: dict[str, Any]
    for m in part.findall("measure"):
        pos = 0.0
        longest = 0.0
        harm = []
        marks = {}
        for el in m:
            if el.tag == "attributes":
                divisions = int(el.findtext("divisions") or divisions)
                t = el.find("time")
                if t is not None and t.findtext("beats"):
                    sig = (int(cast(re.Match[str], re.match(r"\d+", cast(str, t.findtext("beats")))).group()),
                           int(cast(str, t.findtext("beat-type"))))
                    marks["time"] = sig
                k = el.find("key/fifths")
                if k is not None and "key" not in marks:
                    marks["key"] = int(cast(str, k.text))
            elif el.tag == "harmony":
                off = el.findtext("offset")
                harm.append((pos + (float(off) / divisions if off else 0.0), _xml_chord(el)))
            elif el.tag == "note":
                if el.find("chord") is None:
                    pos += float(el.findtext("duration") or 0) / divisions
            elif el.tag == "backup":
                pos -= float(cast(str, el.findtext("duration"))) / divisions
            elif el.tag == "forward":
                pos += float(cast(str, el.findtext("duration"))) / divisions
            elif el.tag == "barline":
                r = el.find("repeat")
                if r is not None:
                    marks["forward" if r.get("direction") == "forward" else "backward"] = int(r.get("times") or 2)
                e = el.find("ending")
                if e is not None and e.get("type") == "start":
                    marks["ending"] = {int(x) for x in re.findall(r"\d+", e.get("number") or "")}
            longest = max(longest, pos)
            for s in el.iter("sound"):
                for mark in ("segno", "coda", "dalsegno", "dacapo", "tocoda", "fine"):
                    if s.get(mark):
                        marks[mark] = s.get(mark)
        nominal = sig[0] * 4 / sig[1]
        measures.append((longest if 0 < longest < nominal - 1e-6 else nominal, harm, marks, sig))
    return measures


def _xml_order(measures: Sequence[Measure], repeats_after_jump: bool) -> list[int]:
    """Measure indices in played order: repeats (with their times), numbered endings, D.S. /
    D.C., To Coda and Fine. Whether repeats are taken again after a jump is a setting of each
    jump in MuseScore, which MusicXML doesn't keep: the caller tries both. A backward repeat with no
    forward one of its own repeats from the bar after the previous repeat's end, or from the beginning
    (or the jump's target) when there is none."""
    segno = {m[2]["segno"]: i for i, m in enumerate(measures) if "segno" in m[2]}
    coda = {m[2]["coda"]: i for i, m in enumerate(measures) if "coda" in m[2]}
    order: list[int] = []
    i = 0
    start = 0
    passes: dict[int, int] = {}
    jumped = False
    while i < len(measures) and len(order) < 5000:
        marks = measures[i][2]
        if "forward" in marks and not passes.get(i):
            start = i
        current = passes.get(start, 0) + 1
        if "ending" in marks and current not in marks["ending"]:
            i += 1
            continue
        order.append(i)
        if jumped and "tocoda" in marks and marks["tocoda"] in coda:
            i = coda[marks["tocoda"]]
            continue
        if jumped and "fine" in marks:
            break
        if "backward" in marks and (repeats_after_jump or not jumped):
            if current < marks["backward"]:
                passes[start] = current
                i = start
                continue
            passes[start] = 0
            start = i + 1  # the next backward repeat with no forward one goes back to the bar after this one
        if not jumped and ("dalsegno" in marks or "dacapo" in marks):
            jumped = True
            passes = {}
            i = segno.get(marks.get("dalsegno"), 0) if "dalsegno" in marks else 0
            start = i
            continue
        i += 1
    return order


def read_musicxml(path: str | Path, repeats_after_jump: bool = False) -> tuple[
        float, list[tuple[float, RefChord | None]], int | None, list[tuple[float, tuple[int, int]]]]:
    """-> (played length in quarters, [(quarter, RefChord or None)], key signature, time
    signatures [(quarter, (num, den))]) from the part with the most chord symbols."""
    root = ET.parse(path).getroot()
    parts = sorted(root.findall("part"), key=lambda p: -len(p.findall("measure/harmony")))
    measures = _xml_measures(parts[0])
    for other in parts[1:]:
        # Repeat and jump marks may be written on another part; chord symbols too, in a measure
        # where the main part has none
        for i, (_, harm, marks, _) in enumerate(_xml_measures(other)[:len(measures)]):
            length, own, own_marks, sig = measures[i]
            measures[i] = (length, own or harm, {**marks, **own_marks}, sig)
    order = _xml_order(measures, repeats_after_jump)
    t = 0.0
    chords: list[tuple[float, RefChord | None]] = []
    sigs: list[tuple[float, tuple[int, int]]] = []
    for i in order:
        length, harm, marks, sig = measures[i]
        if not sigs or sigs[-1][1] != sig:
            sigs.append((t, sig))
        chords += [(t + off, c) for off, c in harm]
        t += length
    key: int | None = next((m[2]["key"] for m in measures if "key" in m[2]), None)
    return t, chords, key, sigs


# ---------- the chart on the MIDI's bars ----------

def read_chart(folder: str | Path) -> tuple[int, list[tuple[int, float, float, RefChord | None]]]:
    """The song's chart -> (beats per bar, [(bar, beat in bar start, beats, RefChord or None)])."""
    chart = chordfile.chart(folder)
    assert chart is not None  # read only for a song that has a chart (chordfile.has_chart)
    _, per_bar, spans = chart
    return per_bar, [(n, at, beats, None if name == "X" else parse_name(name.rstrip("?"))) for n, at, beats, name in spans]


def chord_fit(notes: Iterable[Note], t0: float, t1: float, chord: RefChord) -> float | None:
    """Share of the note time in [t0, t1) on the chord's root, third and fifth (bass and chord
    instruments; voice left out)."""
    from hearsight import study
    w = study.pc_time((n for n in notes if n.family != "voice"), t0, t1)
    if w.sum() == 0:
        return None
    # the triad's third and fifth (a sus chord's 4th in place of the third; a power chord, or a kind
    # not known, counts its fifth twice)
    qualities: dict[str, Quality] = {"sus": "sus4", **{kind: q for kind, q in TRIAD_QUALITY.items()}}
    tones = CHORDS[qualities.get(chord.kind, "5")]
    return float(w[[chord.root, up(chord.root, tones[1]), up(chord.root, tones[-1])]].sum() / w.sum())


def place_chart(ref: Reference, folder: str | Path) -> tuple[list[tuple[float, float, RefChord]], int, float]:
    """Chart chords on the MIDI's bars, at the bar offset (-8..+24) where they fit the notes
    best -> ([(start, end, RefChord)], offset in bars, mean fit)."""
    per_bar, spans = read_chart(folder)
    bar_starts = list(np.flatnonzero(ref.beat_in_bar == 0))
    best: tuple[float, int, list[tuple[float, float, RefChord]]] = (-1, 0, [])
    for shift in range(-8, 25):
        placed: list[tuple[float, float, RefChord]] = []
        for bar, at, length, chord in spans:
            k = bar - 1 + shift
            if chord is None or not 0 <= k < len(bar_starts):
                continue
            b0 = bar_starts[k] + int(at)
            b1 = b0 + int(length)
            if b1 >= len(ref.beats):
                continue
            placed.append((ref.beats[int(b0)], ref.beats[int(b1)], chord))
        fits = [f for s, e, c in placed if (f := chord_fit(ref.notes, s, e, c)) is not None]
        if len(fits) >= 0.5 * len(spans):
            score = float(np.mean(fits))
            if score > best[0]:
                best = (score, shift, placed)
    return best[2], best[1], best[0]


# ---------- the whole reference ----------

# ---------- a chord order without bar lengths (the sheet source) on the MIDI's beats ----------

def read_order(folder: str | Path) -> tuple[int, list[tuple[int, RefChord]]]:
    """The song's sheet source -> (capo, [(section index, RefChord)]): the chords in order, a chord
    repeated in a section kept once."""
    sheet = chordfile.order(folder)
    assert sheet is not None  # read only for a song that has a sheet source (load, chords="web")
    capo, names = sheet
    out: list[tuple[int, RefChord]] = []
    for section, name in names:
        c = parse_name(name)
        if c is not None and not (out and out[-1][1].name == c.name and out[-1][0] == section):
            out.append((section, c))
    return capo, out


def _template(chord: RefChord, shift: Interval) -> int:
    """Index in study.STATES of the template closest to a RefChord, transposed by `shift`."""
    from hearsight import study
    quality = {("maj", ""): "", ("maj", "7"): "7", ("maj", "maj7"): "maj7", ("maj", "6"): "6", ("min", ""): "m",
               ("min", "7"): "m7", ("min", "6"): "m6", ("min", "maj7"): "m", ("dim", ""): "dim",
               ("dim", "m7♭5"): "m7♭5", ("dim", "dim7"): "dim7", ("sus", ""): "sus4", ("sus", "7"): "sus4",
               ("5", ""): "5"}.get((chord.kind, chord.seventh), "aug" if chord.kind == "aug" else "")
    return study.STATES.index((up(chord.root, shift), cast(Quality, quality)))


def place_order(ref: Reference, folder: str | Path, advance: float = 0.3, skip: float = 0.6, jump: float = 1.5,
                idle: float = 1.0) -> tuple[list[tuple[float, float, RefChord]], Interval, float]:
    """The chords of the song's sheet source on the MIDI's beats -> ([(start, end, RefChord)], semitones
    the sheet was moved by, mean fit). A left-to-right alignment over the beats (Viterbi): each
    beat stays on the current chord, moves to the next (`advance`, half that on a bar start),
    skips a few chords (`skip` each: lines the MIDI doesn't play), jumps back to the start of a
    section (`jump`: sheets write a repeat once), or rests on no chord (`idle` to enter: intros,
    solos the sheet leaves out). A chord's score on a beat is the live tracker's template score
    on that beat's notes (voice left out). The 12 transpositions are tried (a tab may be in
    another key than the sheet), on top of the sheet's capo."""
    from hearsight import study
    capo, order = read_order(folder)
    if len(order) < 2:
        return [], Interval(0), 0.0
    notes = [n for n in ref.notes if n.family != "voice"]
    prof, basses = study.beat_profiles(notes, ref.beats)
    emit_all = np.zeros((len(ref.beats), len(study.STATES)))
    active = np.zeros(len(ref.beats), bool)
    for k in range(len(ref.beats)):
        energy = prof[k].sum()
        if energy >= 0.25:
            emit_all[k] = study.template_scores(prof[k] / energy, basses[k])
            active[k] = True
    starts = [i for i, (s, _) in enumerate(order) if i == 0 or order[i - 1][0] != s]
    best: tuple[float, int, list[int], npt.NDArray[np.float64]] | None  # (total, shift, states, emit)
    n, best = len(order), None
    bar_start = ref.beat_in_bar == 0
    for shift in range(12):
        idx = np.array([_template(c, interval(capo + shift)) for _, c in order])
        emit = np.where(active[:, None], emit_all[:, idx], -0.3)  # (beats, chords); silence fits no chord
        score = np.full(n + 1, -1e9)  # last state: no chord
        score[n], score[0] = 0.0, emit[0, 0]
        back = np.zeros((len(ref.beats), n + 1), int)
        for k in range(1, len(ref.beats)):
            a = advance * (0.5 if bar_start[k] else 1.0)
            cand, src = score[:n].copy(), np.arange(n)  # stay
            moves = [(np.concatenate([[-1e9], score[:n - 1] - a]), np.arange(n) - 1)]
            for step in range(2, min(9, n)):  # skipped chords
                moves.append((np.concatenate([np.full(step, -1e9), score[:n - step] - a - skip * (step - 1)]), np.arange(n) - step))
            j = int(np.argmax(score[:n]))
            back_jump = np.full(n, -1e9)
            back_jump[starts] = score[j] - jump  # back (or ahead) to a section start
            moves.append((back_jump, np.full(n, j)))
            moves.append((np.full(n, score[n] - a), np.full(n, n)))  # out of a rest
            for value, origin in moves:
                better = value > cand
                cand, src = np.where(better, value, cand), np.where(better, origin, src)
            rest_from = int(np.argmax(score[:n]))
            rest = max(score[n], score[rest_from] - idle)
            back[k, :n] = src
            back[k, n] = n if score[n] >= score[rest_from] - idle else rest_from
            score = np.append(cand + emit[k], rest + (-0.2 if active[k] else 0.0))
        total = float(score.max())
        if best is None or total > best[0]:
            path_ = [int(np.argmax(score))]
            for k in range(len(ref.beats) - 1, 0, -1):
                path_.append(back[k, path_[-1]])
            best = (total, shift, path_[::-1], emit)
    assert best is not None  # set by the first of the 12 transpositions
    total, shift, states, emit = best
    spans: list[tuple[float, float, RefChord]] = []
    fits: list[float] = []
    edges = np.append(ref.beats, ref.beats[-1] + np.median(np.diff(ref.beats)))
    for k, s in enumerate(states):
        if s == n:
            continue
        c = order[s][1]
        moved = interval(capo + shift)
        chord = RefChord(up(c.root, moved), c.kind, c.seventh, c.name, None if c.bass is None else up(c.bass, moved))
        fits.append(emit[k, s])
        if spans and spans[-1][2] == chord and abs(spans[-1][1] - edges[k]) < 1e-6:
            spans[-1] = (spans[-1][0], edges[k + 1], chord)
        else:
            spans.append((edges[k], edges[k + 1], chord))
    return spans, interval(capo + shift), float(np.mean(fits)) if fits else 0.0


def load(song: str | Path, chords: str = "sheet") -> Reference:
    """The song's Reference (notes, beats, bars, chords and where they came from). `chords`:
    "sheet" (the chart, tab or score chord names) or "web" (the sheet source's chord order aligned
    on the MIDI's beats, place_order)."""
    folder = songs.folder(song)
    assert folder is not None  # loaded only for a song that has a folder
    path = folder / "reference.mid"
    notes, drums, tmap, sigs, last, markers = read_midi(path)
    tpq = tmap.tpq
    sheets = folder / "sheets"
    gp_old = next((p for ext in ("*.gp5", "*.gp4", "*.gp3") for p in sorted(sheets.glob(ext))), None)
    xml_src = [p for ext in ("*.gp", "*.gpx", "*.mscz") for p in sorted(sheets.glob(ext))]
    meter_source = "MIDI"
    gp_chords: list[tuple[int, RefChord]] = []
    key_sig: int | None = None
    if gp_old is not None:
        gp_sigs, gp_chords, key_sig, gp_markers = read_gp(gp_old, tpq)
        markers = markers or gp_markers
        if not sigs:
            sigs, meter_source = gp_sigs, "tab"
    if not sigs:
        meter_source = "assumed 4/4"
    end_tick = max(last, 1)
    ticks, pos, per_bar = beat_grid(tmap, sigs, end_tick)
    beats = np.array([tmap(t) for t in ticks])
    unit =np.diff(ticks, append=ticks[-1] + (ticks[-1] - ticks[-2] if len(ticks) > 1 else tpq))
    bpm = np.array([tmap.bpm(float(t)) * tpq / float(u) for t, u in zip(ticks, unit)])
    ref = Reference(folder.name, notes, drums, beats, pos, per_bar, bpm, meter_source=meter_source,
                    ticks_per_beat=tpq, tick_to_s=tmap, key_signature=key_sig,
                    markers=[(tmap(t), name) for t, name in sorted(markers.items())])

    events: list[tuple[float, RefChord | None]] = []
    source = ""
    if chords == "web":
        if chordfile.source(chordfile.load(folder), "sheet"):
            ref.chords, moved, fit = place_order(ref, folder)
            ref.chord_fit = fit
            ref.chord_source = f"web chord order aligned (moved {moved} semitones, fit {fit:.2f})"
        return _finish(ref)
    if chordfile.has_chart(folder):
        placed, shift, fit = place_chart(ref, folder)
        if placed:
            ref.chords, ref.chord_source = placed, f"chart (bar 1 = MIDI bar {1 + shift}, fit {fit:.0%})"
            return _finish(ref)
    if gp_chords:
        assert gp_old is not None  # the tab's chords come from it
        events = [(tmap(t), c) for t, c in gp_chords]
        source = f"tab chord names ({gp_old.suffix})"
    else:
        for src in xml_src:
            xml = musicxml_for(src)
            if xml is None:
                continue
            midi_q = end_tick / tpq
            length, xml_chords, ks, _ = min((read_musicxml(xml, again) for again in (False, True)),
                                            key=lambda r: abs(r[0] - midi_q))
            if sum(c is not None for _, c in xml_chords) < 4:
                continue
            if abs(length - midi_q) > 8:  # repeats played out differently from MuseScore's MIDI
                source = f"score chord symbols not used: {length:.0f} quarters played out vs the MIDI's {midi_q:.0f}"
                continue
            events, source, key_sig = [(tmap(q * tpq), c) for q, c in xml_chords], f"score chord symbols ({src.suffix})", ks
            ref.key_signature = ks
            break
    if events:
        downs = ref.downbeats
        out: list[tuple[float, float, RefChord]] = []
        events.sort(key=lambda e: e[0])
        for (t, c), nxt in zip(events, events[1:] + [(beats[-1], None)]):
            if c is None:
                continue
            k = int(np.searchsorted(downs, t + 1e-6))
            limit = downs[min(k + MAX_HOLD_BARS - 1, len(downs) - 1)] if k + MAX_HOLD_BARS - 1 < len(downs) else beats[-1]
            end = min(nxt[0], limit)
            if end > t:
                out.append((t, end, c))
        ref.chords = out
    ref.chord_source = source
    return _finish(ref)


def _finish(ref: Reference) -> Reference:
    ref.key = key_from_chords(ref.chords, ref.key_signature)
    return ref


# ---------- the key from the chords ----------

def key_from_chords(chords: Sequence[tuple[float, float, RefChord]],
                    key_signature: int | None = None) -> tuple[PitchClass, bool] | None:
    """(tonic, minor) the chords point to, or None: the share of chord time on chords of the key
    (modes.key_chords: a minor key's with its V and vii°), plus the tonic chord's share (it is where music rests) and half the dominant's; the first
    chord on the tonic adds a little, the last less (a tab may stop anywhere); a key signature in
    the sheet favours its two keys."""
    if not chords:
        return None
    dur: dict[tuple[PitchClass, str], float] = {}
    for s, e, c in chords:
        if c.kind in ("maj", "min", "dim"):
            dur[(c.root, c.kind)] = dur.get((c.root, c.kind), 0) + (e - s)
        elif c.kind in ("sus", "5"):
            dur[(c.root, "maj")] = dur.get((c.root, "maj"), 0) + 0.5 * (e - s)
    total = sum(dur.values())
    if total == 0:
        return None
    firsts = [c for _, _, c in chords if c.kind in ("maj", "min")]
    best: tuple[float, tuple[PitchClass, bool]] | None = None
    for tonic in map(PitchClass, range(12)):
        for minor in (False, True):
            own = modes.key_chords(minor)
            fit = sum(w for (r, k), w in dur.items() if (between(tonic, r), k) in own) / total
            fit += dur.get((tonic, "min" if minor else "maj"), 0) / total
            fit += 0.5 * dur.get((up(tonic, Interval(7)), "maj"), 0) / total
            for c, bonus in zip(firsts[:1] + firsts[-1:], (0.1, 0.05)):
                fit += bonus * (c.root == tonic and c.kind == ("min" if minor else "maj"))
            if key_signature is not None:
                major_of = up(PitchClass(0), interval(key_signature * FIFTH))  # from C each sharp a fifth up, each flat a fifth down
                fit += 0.1 * (up(tonic, Interval(3 if minor else 0)) == major_of)  # the relative major's tonic
            if best is None or fit > best[0]:
                best = (fit, (tonic, minor))
    assert best is not None  # set by the first key tried
    return best[1]
