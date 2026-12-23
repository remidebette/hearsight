"""Study data: a song's reference MIDI worked out into what the study page needs to teach the song.

From the song's reference.mid (hearsight/reference.py: the tab or score played out, one track per
instrument) and the study analysis on its own beats and bars (hearsight/study.py), one JSON file per
song, <private>/out/study/data/<song>.json, with:

  - tempo, meter, key and scale (with the notes that are altered from plain major or minor, and in a minor
    key the notes added beside its seven: the leading tone, the raised 6th, and the form they lean towards);
  - the notes (instrument family for the page's filters), beats, and bars with their section;
  - the chord changes, each with its degree in the key and, outside the scale, why it works; under
    each bar, the chord written in the sheet or chart when there is one, so the derived chords can
    be checked;
  - sections found as repeated chord blocks (A, B, C... with a guessed role: intro, verse?,
    chorus?, bridge?), next to the section names written in the sheet when it has some, with one
    pass of their chords and the bass line's role there (roots, root and fifth, walking, pedal, riff);
  - the chords that recur, and the chords of the block heard most, in order (the song's loop);
  - the notes outside the scale and what they do over the chords;
  - which instruments carry the harmony (chords, arpeggios, bass) and which play melodies.

The file holds facts only, no page: the study page (hearsight/webui/index.html in song mode, served by
scripts/study_web.py) draws them, so the page can change without making the data again. DATA_VERSION
goes up when the format changes; study_web.py makes the data again (no GPU: a few seconds a song) for a
file older than that or than its sources. Voice tracks are left out of the analysis (their notes are the
melody, not the chords), but their notes are kept for the page. The data is private study material: it
stays in <private>/out/study/ and is never committed or published.

With --test, a test song's reference as the scores read it, in its recording's time (<song>_test.json): the
score placed on the recording (timed.mid, else aligned.mid: scripts/score_eval.py), its beats and bars there,
the chords the chord scores read (the chart, when its bars were placed on the recording and heard; else the
placed chords; else the score's own names), the key from labels.json once checked by ear, and the loop
shapes read from the agreed chart (loop_shape.json), with the stretches trust.json leaves out of the scores.
Under each bar stand the chords from the notes, as for a recording.

With --transcribed, for songs with no tab or score, the data comes from the recording instead
(scripts/study_transcribe.py): <song>_transcribed.json. MuScriptor gives the notes; SheetSage2 gives
the key, beats, bars, named sections and the chords, which beat what the transcribed notes give on
recordings (PLAN.md, "Models considered"). When the key changes within a song, the data keeps the one
that lasts longest. Under each bar, in place of the sheet's, stand the chords from the transcribed
notes. Times are the recording's seconds for a song from a recording (the MIDI's for one from a sheet).

Usage:
  uv run scripts/study_report.py [my_song ...] [--out <private>/out/study/data] [--transcribed | --test]
  With no song, every song with a reference.mid (or, with --transcribed, every transcribed recording; with
  --test, every song with a placed score).
"""

import argparse
import json
import sys
import wave
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import chordfile, loop_shape, moves, paths, reference, results as store, scales, songs, study, theory  # noqa: E402
from hearsight.harmony import Chord, Key, chord_kind, chord_tones  # noqa: E402

DATA_VERSION = 6  # 2: the loop's shape; 3: read in bars, from the chorus when the main block has none; 4: test songs; 5: each block's loop;
# 6: a minor key's scale shown as the natural minor's seven, its leading tone and raised 6th added beside it (key.added),
# with the form they lean towards (key.leans: harmonic minor, melodic minor)
TICKS = 420  # a bar's length in the loop shape: whole ticks for bars of 1 to 7 beats
TRANSCRIBED = paths.OUT / "study" / "transcribed"
SUFFIX = {"sheet": "", "recording": "_transcribed", "test": "_test"}  # a data file's name after the song's
DATA = paths.OUT / "study" / "data"
PITCH_NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
LABEL_QUALITY = {"maj": "", "min": "m", "min7": "m7", "min6": "m6", "maj6": "6", "hdim7": "m7b5"}  # others read as they are
LABEL_BASS = {"2": 2, "b3": 3, "3": 4, "4": 5, "5": 7, "6": 9, "b7": 10, "7": 11}  # above the root
KIND_QUALITY = {"maj": "", "min": "m", "dim": "dim", "aug": "aug", "sus": "sus4", "5": "5"}
SEVENTH_QUALITY = {("maj", "7"): "7", ("maj", "maj7"): "maj7", ("maj", "6"): "6", ("min", "7"): "m7", ("min", "6"): "m6",
                   ("dim", "m7♭5"): "m7♭5", ("dim", "dim7"): "dim7"}
# The live page's instrument families (hearsight/webui/index.html, FAMILIES) for the reference's
LIVE_FAMILY = {"piano": "keys", "organ": "keys", "mallets": "keys", "guitar": "guitar", "bass": "bass", "strings": "strings",
               "brass": "winds", "reed": "winds", "pipe": "winds", "synth lead": "synth", "synth pad": "synth", "voice": "voice"}


def chord_text(res, root, quality, bass=None):
    """The chord's name in the study's key, its root on the letter of its degree and a bass of its own as the
    chord writes it, E7/G♯ in C (moves.chord_names)."""
    names = moves.chord_names(root, quality, res.tonic, res.scale, res.names)
    tones = {(root + i) % 12 for i in chord_tones(quality)} if quality else {root}
    slash = f"/{names[bass]}" if bass is not None and bass != root and bass in tones else ""
    return names[root] + quality + slash


def label_name(label):
    """A chord model's label ('A:min7', 'C:maj/3', 'N') -> RefChord, or None."""
    root, _, rest = label.partition(":")
    quality, _, bass = rest.partition("/")
    chord = reference.parse_name(root + LABEL_QUALITY.get(quality, quality)) if label not in ("N", "X") else None
    if chord and bass in LABEL_BASS:
        return reference.parse_name(f"{chord.name}/{PITCH_NAMES[(chord.root + LABEL_BASS[bass]) % 12]}")
    return chord


def lead(song):
    """How much later the MIDI is than the recording, in seconds (scripts/study_transcribe.py)."""
    return json.loads((TRANSCRIBED / f"{song}.lead.json").read_text())["lead"]


def lab(song, name):
    """Rows of one of SheetSage2's .lab files."""
    return [line.split("\t") for line in (TRANSCRIBED / song / f"{name}.lab").read_text(encoding="utf-8").splitlines() if line.strip()]


def heard_sections(song, bars):
    """The sections SheetSage2 heard: {first bar: name}, each on the bar line nearest its start."""
    starts = np.array([b["start"] for b in bars])
    return {int(np.argmin(np.abs(starts - float(a) - lead(song)))): name for a, _, name in lab(song, "structure")}


def heard_first(res, ref, source="SheetSage2, heard in the recording"):
    """The main line from the reference's chords (heard in the recording, or the test reference's), and the
    chords from the notes under the bars in their place (res, ref)."""
    mids = (ref.beats[:-1] + ref.beats[1:]) / 2
    heard = [ref.chord_at(m) for m in mids] + [None]

    def chord(h):
        quality = "sus2" if "sus2" in h.name else SEVENTH_QUALITY.get((h.kind, h.seventh), KIND_QUALITY[h.kind])
        return Chord(h.root, quality, h.root if h.bass is None else h.bass)

    def named(c):   # as the rest of the report names it: its root on the letter of its degree
        return c.name(names=scales.root_names(c.root, c.quality, res.tonic, res.scale, res.names))

    under = [(a, b, reference.RefChord(c.root, chord_kind(c.quality), "", named(c)))
             for a, b, c in zip(ref.beats, ref.beats[1:], res.chords) if c]
    return replace(res, chords=[chord(h) if h else None for h in heard]), replace(
        ref, chords=under, chord_source=f"{source}; under each bar, the chords from the notes")


def transcribed(song):
    """The song's Reference from the recording (scripts/study_transcribe.py), with no sheet behind it:
    MuScriptor's notes, and SheetSage2's beats, chords and key, moved to the MIDI's time, which starts
    before the recording."""
    notes, drums, *_ = reference.read_midi(TRANSCRIBED / f"{song}.mid")
    shift = lead(song)
    grid = lab(song, "beat")
    beats = np.array([float(r[0]) for r in grid]) + shift
    root, _, mode = max(lab(song, "key"), key=lambda r: float(r[1]) - float(r[0]))[2].partition(":")
    return reference.Reference(song, notes, drums, beats, np.array([int(r[1]) - 1 for r in grid]), np.array([int(r[2]) for r in grid]),
                               60 / np.diff(beats, append=2 * beats[-1] - beats[-2]),
                               chords=[(float(a) + shift, float(b) + shift, label_name(label)) for a, b, label in lab(song, "chord")
                                       if label_name(label)],
                               key=(reference.parse_name(root).root, mode == "minor"), meter_source="SheetSage2's beats")


def placed(folder):
    """Whether the song has a score placed on its recording that the scores read (scripts/score_eval.py)."""
    if not (folder / "capture.wav").exists() or not (folder / "reference.mid").exists():
        return False
    if store.trust(folder)[0] == "timed":
        return (folder / "timed.mid").exists()
    if not (folder / "aligned.align.json").exists():
        return False
    a = json.loads((folder / "aligned.align.json").read_text())
    return isinstance(a, dict) and "map" in a and not store.placement_problem(a)


def test_songs():
    return [d.name for d in songs.every() if placed(d)]


def test_reference(song):
    """The song's Reference as the scores read it, in the recording's time (see the module's docstring), with
    the chords' source and the spans left out of the scores: (ref, chord source, [[from s, to s, why]])."""
    import score_eval  # the scores' own reading of the placed score (heavier imports: only here)
    folder = songs.folder(song)
    ref = reference.load(song)
    times, notes, _, skip = score_eval.placed_score(song, ref)
    with wave.open(str(folder / "capture.wav")) as w:  # a placed score can carry notes on past the recording
        notes = [n for n in notes if n.onset < w.getnframes() / w.getframerate()]
    keep, last = [], -np.inf
    for i, t in enumerate(times):  # the beats the placed score holds, in order
        if not np.isnan(t) and t > last + 0.05:
            keep.append(i)
            last = t
    keep = np.array(keep)
    beats = times[keep]
    lo, hi = ref.beats[keep[0]], ref.beats[keep[-1]]
    to_rec = lambda t: float(np.interp(t, ref.beats[keep], beats))
    chords, source = [], ""
    bar_times = chordfile.bar_times(folder)
    on_beats = None if bar_times else score_eval.placed_chords(song, ref)
    if bar_times:
        _, per_bar, chart = chordfile.chart(folder)
        bars = np.asarray(bar_times, float)
        at = lambda pos: float(np.interp(pos / per_bar, np.arange(len(bars)), bars))
        for n, a, length, name in chart:
            c = None if name == "X" else reference.parse_name(name.rstrip("?"))
            s = (n - 1) * per_bar + a
            if c and s / per_bar < len(bars) - 1:
                chords.append((at(s), at(s + length), c))
        source = "the chart, its bars placed on the recording and heard"
    elif on_beats is not None:
        for i, j in zip(keep, keep[1:]):
            c = on_beats[i]
            if c is None:
                continue
            if chords and chords[-1][2] is c and chords[-1][1] == times[i]:
                chords[-1] = (chords[-1][0], times[j], c)
            else:
                chords.append((times[i], times[j], c))
        source = "the chords placed on the score's bars"
    else:
        chords = [(to_rec(s), to_rec(e), c) for s, e, c in ref.chords if lo <= s < hi]
        source = f"the score's own chord names ({ref.chord_source})"
        named = sum(any(s <= m < e for s, e, _ in chords) for m in (beats[:-1] + beats[1:]) / 2)
        if named < score_eval.MIN_NAMES * (len(beats) - 1):   # as the scores: too few names, the chords come from the notes
            chords, source = [], "from the score's notes (it names too few)"
    chords = [(float(s), float(e), c) for s, e, c in chords if e > s]
    labels = json.loads((folder / "labels.json").read_text(encoding="utf-8")) if (folder / "labels.json").exists() else {}
    key = ref.key
    if {"key", "scale"} <= set(labels.get("validated", [])):
        key = (reference.parse_name(labels["tonic"].replace("♯", "#").replace("♭", "b")).root, labels["scale"] == "minor")
    placement = "timed.mid" if store.trust(folder)[0] == "timed" else "aligned.mid"
    heard = "heard right" if (folder / "trust.json").exists() else "not heard yet"
    test = reference.Reference(song, notes, [], beats, ref.beat_in_bar[keep], ref.beats_per_bar[keep],
                               60 / np.diff(beats, append=2 * beats[-1] - beats[-2]), chords=chords, chord_source=source, key=key,
                               markers=[(to_rec(t), name) for t, name in ref.markers if lo <= t <= hi],
                               meter_source=f"the score's bars, placed on the recording ({placement}, {heard})")
    return test, source, [[float(a), float(b), why] for a, b, why in skip]


def sources(song, kind):
    """The files the data is made from (study_web.py makes it again when one is newer)."""
    if kind == "test":
        return [songs.SONGS / song / f for f in ("reference.mid", "timed.mid", "timed.json", "aligned.mid", "aligned.align.json",
                                                 "trust.json", "chords.json", "labels.json", "loop_shape.json")]
    if kind == "recording":
        return [TRANSCRIBED / f"{song}.mid", TRANSCRIBED / f"{song}.lead.json", *(TRANSCRIBED / song / f"{n}.lab"
                                                                               for n in ("beat", "chord", "key", "structure"))]
    return [songs.SONGS / song / "reference.mid"]


def song_data(song, kind="sheet"):
    """The song's study data (see the module's docstring), or None with no pitched notes. `kind`: "sheet",
    "recording" (transcribed) or "test" (the test reference)."""
    from_recording, skip, test_source = kind == "recording", [], ""
    if kind == "test":
        ref, test_source, skip = test_reference(song)
    else:
        ref = transcribed(song) if from_recording else reference.load(song)
    notes = [n for n in ref.notes if n.family != "voice"]
    if not notes:
        return None
    res = study.analyse(notes, grid=(ref.beats, ref.beat_in_bar, ref.beats_per_bar),
                        key=Key(*ref.key) if kind != "sheet" and ref.key else None)
    if from_recording:
        res, ref = heard_first(res, ref)
    elif kind == "test" and ref.chords:
        res, ref = heard_first(res, ref, test_source)
    names, tonic = res.names, res.tonic
    shift = lead(song) if from_recording else 0.0
    at = lambda t: round(float(t) - shift, 3)
    bars = study.bar_chart(res, notes)
    secs = study.sections(bars, named=heard_sections(song, bars) if from_recording else None)
    minor = (tonic + 3) % 12 in res.scale and (tonic + 4) % 12 not in res.scale
    meter = int(Counter(ref.beats_per_bar).most_common(1)[0][0])

    # Why a chord outside the scale works depends on where it goes: the root heard most after it
    runs = [(c, q) for b in bars for _, c, q in b["chords"] if c is not None]
    following = {}
    for (c0, q0), (c1, _) in zip(runs, runs[1:]):
        if c1.root != c0.root:
            following.setdefault((c0.root, q0), Counter())[c1.root] += 1

    def chord_facts(root, q, bass=None, next_root=None):
        tones = {(root + i) % 12 for i in chord_tones(q)}
        if next_root is None and (nxt := following.get((root, q))):
            next_root = nxt.most_common(1)[0][0]
        return {"name": chord_text(res, root, q, bass), "root": root, "pcs": sorted(tones),
                "numeral": theory.numeral(root, q, tonic, res.scale),
                "why": theory.outside(root, q, tones, tonic, minor, res.scale, names, next_root)}

    # Chord changes, beat by beat (the main line: the chord instruments' or, from a recording, SheetSage2's)
    changes, last = [], ()
    for k, c in enumerate(res.chords):
        if (sig := c and (c.root, c.quality, c.bass)) == last:
            continue
        last = sig
        if c is None:
            changes.append({"time": at(res.beats[k]), "name": "N.C.", "root": None, "pcs": []})
            continue
        following_root = next((d.root for d in res.chords[k + 1:] if d is not None and d.root != c.root), None)
        tones = set(c.pitch_classes)
        changes.append({"time": at(res.beats[k]), "name": chord_text(res, c.root, c.quality, c.bass), "root": c.root,
                        "pcs": sorted(tones), "numeral": theory.numeral(c.root, c.quality, tonic, res.scale),
                        "why": theory.outside(c.root, c.quality, tones, tonic, minor, res.scale, names, following_root)})

    # Bars: their section, the sheet's (or the notes') chords under them and whether the roots agree
    mids = (ref.beats[:-1] + ref.beats[1:]) / 2
    section_of = {i: k for k, s in enumerate(secs) for i in range(s["bar"], s["bar"] + s["bars"])}
    mark_at = {}
    for t, name in ref.markers:
        k = int(np.searchsorted([b["start"] for b in bars], t + 0.05, side="right") - 1)
        if 0 <= k < len(bars):
            mark_at.setdefault(k, name)
    bar_rows, check = [], Counter()
    for i, b in enumerate(bars):
        refs, agree = [], None
        for k in range(b["first_beat"], b["first_beat"] + b["beats"]):
            rc = ref.chord_at(mids[k]) if k < len(mids) else None
            if rc is None or k >= len(res.chords):
                continue
            c = res.chords[k]
            if not refs or refs[-1] != rc.name:
                refs.append(rc.name)
            same = c is not None and c.root == rc.root
            agree = same if agree is None else agree and same
            check["n"] += 1
            check["root"] += same
            if rc.triad:
                check["tn"] += 1
                check["triad"] += c is not None and (c.root, chord_kind(c.quality)) == rc.triad
        bar_rows.append({"start": at(b["start"]), "end": at(b["end"]), "n": i + 1, "beats": b["beats"],
                         "section": section_of.get(i), "ref": " ".join(refs) or None, "agree": agree, "mark": mark_at.get(i)})

    # Sections: one pass of their chords, the sheet's names in them, the bass line's role
    sections = []
    for s in secs:
        first, unit = s["bar"], s["unit"]
        t0, t1 = bars[first]["start"], bars[min(first + s["bars"], len(bars)) - 1]["end"]
        bass = study.bass_role(notes, res, bars, first, s["bars"])
        sections.append({"letter": s["letter"], "role": s["role"], "bar": first, "bars": s["bars"], "unit": unit, "times": s["times"],
                         "start": at(t0), "end": at(t1),
                         "passes": [" ".join(chord_text(res, c.root, q, c.bass) if c else "–" for _, c, q in b["chords"])
                                    for b in bars[first:first + unit]],
                         "marks": [name for t, name in ref.markers if t0 - 0.05 <= t < t1 - 0.05],
                         "bass": {"role": bass["role"], "line": bass["line"]} if bass else None})

    # Chords that recur (by beats), with their colour tones
    beats_of = Counter()
    for b in bars:
        for length, c, q in b["chords"]:
            if c is not None:
                beats_of[(c.root, q)] += length
    recurring = [chord_facts(root, q) | {"beats": beats_of[(root, q)]} for (root, q), _ in beats_of.most_common(8)]

    def block(s, n):  # [root, quality, beats, ticks] of section s's first n bars; beats with no chord join the one before
        seq = []
        for b in bars[s["bar"]:s["bar"] + n]:
            for length, c, q in b["chords"]:
                ticks = round(length * TICKS / b["beats"])
                if c is not None and (not seq or seq[-1][:2] != [c.root, q]):
                    seq.append([c.root, q, length, ticks])
                elif seq:
                    seq[-1][2] += length
                    seq[-1][3] += ticks
        return seq

    # The loop: the chords of the block heard most, in order (its first 4 bars at most)
    size = Counter()
    for s in secs:
        if s["letter"] != "–":
            size[s["letter"]] += s["bars"]
    loop = None
    if size:
        first = {}  # letter -> the index of its first section
        for k, s in enumerate(secs):
            first.setdefault(s["letter"], k)
        k = first[size.most_common(1)[0][0]]
        main = secs[k]
        seq = block(main, min(main["unit"], 4))
        # its shape (hearsight/loop_shape.py), in bars (a bar the beats make shorter still fills its slot): the
        # shortest cycle in the block's whole pass, else in its first 4 bars (when the block varies: a
        # turnaround at its end); from the block heard most, else from the next block that comes back
        # (heard twice or more), the chorus? ones first: a song whose main block is a long progression
        # often turns a loop in its chorus
        again = sorted((j for j in first.values() if j != k and secs[j]["letter"] != "–" and size[secs[j]["letter"]] >= 2 * secs[j]["unit"]),
                       key=lambda j: (secs[j]["role"] != "chorus?", -size[secs[j]["letter"]]))
        shape = None
        for j in [k, *again]:
            for n in dict.fromkeys([secs[j]["unit"], min(secs[j]["unit"], 4)]):
                cyc = block(secs[j], n)
                shape = loop_shape.shape(loop_shape.cycle([(root, ticks) for root, _, _, ticks in cyc]))
                if shape:
                    break
            if shape:
                break
        loop = {"section": k, "bars": size[main["letter"]],
                "chords": [chord_facts(root, q) | {"beats": length} for root, q, length, _ in seq[:8]],
                "shape": loop_shape.describe(shape, {root: chord_text(res, root, q) for root, q, _, _ in cyc}),
                "kind": loop_shape.label(shape), "shape_section": j if shape else None}

    # Each block's own loop, for the page to show the one playing: when one pass of it (or its first 4 bars) turns
    # a 4-slot loop, its slots with their chords and roles; else its chords in order (8 at most), each in a slot of
    # its own with no role. `moves`: whether the move out of each slot into the next is strong (the last one back
    # to the first, which `closed` says the music makes: a loop, or a block played again)
    def section_loop(s):
        shape = None
        for n in dict.fromkeys([s["unit"], min(s["unit"], 4)]):
            cyc = block(s, n)
            if (shape := loop_shape.shape(loop_shape.cycle([(root, ticks) for root, _, _, ticks in cyc]))):
                break
        if shape:
            quality = {}
            for root, q, _, _ in cyc:
                quality.setdefault(root, q)
            slots = [{"role": role, "chords": [chord_facts(r, quality[r]) for r in slot]} for slot, role in zip(shape["slots"], shape["roles"])]
        else:
            slots = [{"role": None, "chords": [chord_facts(root, q)]} for root, q, _, _ in block(s, min(s["unit"], 4))[:8]]
        if not slots:
            return None
        roots = [[c["root"] for c in x["chords"]] for x in slots]
        return {"kind": loop_shape.label(shape), "slots": slots, "closed": bool(shape) or s["times"] > 1,
                "moves": [loop_shape.strong(a[-1], b[0]) for a, b in zip(roots, roots[1:] + roots[:1])]}
    loops = {}
    for s, row in zip(secs, sections):
        if s["letter"] != "–":
            row["loop"] = loops.setdefault(s["letter"], section_loop(s))

    # Notes outside the scale: what they do over the chords
    edges = np.append(res.beats, np.inf)
    total = sum(n.offset - n.onset for n in ref.notes)
    found = {}
    for n in ref.notes:
        pc = n.pitch % 12
        if pc in res.scale:
            continue
        k = min(max(int(np.searchsorted(edges, n.onset + 0.03, side="right")) - 1, 0), len(res.chords) - 1)
        c = res.chords[k]
        if c is None:
            continue
        role, text = theory.note_role(pc, c.root, c.pitch_classes, tonic, minor, res.scale)
        o = found.setdefault(pc, {"time": 0.0, "roles": Counter(), "texts": {}, "over": Counter(), "tracks": Counter()})
        o["time"] += n.offset - n.onset
        o["roles"][role] += 1
        o["texts"][role] = text
        o["over"][theory.numeral(c.root, c.quality, tonic, res.scale)] += 1
        o["tracks"][n.family] += 1
    outside = []
    for pc, o in sorted(found.items(), key=lambda x: -x[1]["time"]):
        if o["time"] < 0.005 * total:
            continue
        role = o["roles"].most_common(1)[0][0]
        outside.append({"pc": pc, "name": names[pc], "degree": theory.degree(pc, tonic), "share": round(o["time"] / total, 4),
                        "role": role, "text": o["texts"][role], "over": [k for k, _ in o["over"].most_common(3)],
                        "by": [k for k, _ in o["tracks"].most_common(2)]})

    instruments = [{"track": r["track"], "family": r["family"], "group": LIVE_FAMILY.get(r["family"], "other"), "role": r["role"],
                    "poly": round(r["poly"], 2), "fit": round(r["fit"], 3), "bars": round(r["bars"], 3), "low": r["low"], "high": r["high"]}
                   for r in study.carriers(ref.notes, res, bars)]

    return {"version": DATA_VERSION, "name": song, "title": song.replace("_", " ").title(),
            "kind": kind,
            "sources": {"chords": ref.chord_source or "no chord names in the sheet", "bars": ref.meter_source},
            "shift": shift, "end": at(max(n.offset for n in ref.notes)), "length": round(max(n.offset for n in notes), 2),
            "tempo": round(float(np.median(ref.bpm)), 2), "meter": meter,
            "key": {"key": res.tonality, "mode": res.scale_text, "scale": sorted(res.scale), "altered": sorted(res.altered),
                    "added": [[int(p), role] for p, role in res.added], "leans": res.leans, "names": names, "tonic": tonic, "minor": bool(res.key.minor)},
            "check": {"against": "sheet" if kind == "sheet" else "notes", "root": round(check["root"] / check["n"], 3),
                      "chord": round(check["triad"] / check["tn"], 3) if check["tn"] else None} if check["n"] else None,
            "notes": [[at(n.onset), at(n.offset), n.pitch, n.velocity, LIVE_FAMILY.get(n.family, "other")] for n in ref.notes],
            "chords": changes,
            "beats": [[at(t), int(pos) + 1, int(per)] for t, pos, per in zip(ref.beats, ref.beat_in_bar, ref.beats_per_bar)],
            "bars": bar_rows, "sections": sections, "recurring": recurring, "loop": loop, "outside": outside,
            "instruments": instruments,
            "test": {"skip": skip, "shapes": shapes(song)} if kind == "test" else None}


def shapes(song):
    """The loop shapes read from the song's agreed chart (loop_shape.json, kept by the scorecard): {loop, sections, source}."""
    f = songs.SONGS / song / "loop_shape.json"
    if not f.exists():
        return None
    d = json.loads(f.read_text(encoding="utf-8"))
    return {"loop": d.get("loop"), "sections": d.get("sections", []), "source": d.get("source", "")}


def write(song, kind="sheet", out=DATA):
    """Make the song's data and write it: out/<song>[_transcribed|_test].json. Returns the data, or None."""
    data = song_data(song, kind)
    if data is not None:
        out.mkdir(parents=True, exist_ok=True)
        text = json.dumps(data, ensure_ascii=False, default=lambda x: x.item())  # numpy numbers as plain ones
        (out / f"{song}{SUFFIX[kind]}.json").write_text(text, encoding="utf-8")
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*")
    ap.add_argument("--out", type=Path, default=DATA)
    how = ap.add_mutually_exclusive_group()
    how.add_argument("--transcribed", action="store_true", help="from the transcribed recording (scripts/study_transcribe.py)")
    how.add_argument("--test", action="store_true", help="the test reference, in the recording's time")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    kind = "recording" if args.transcribed else "test" if args.test else "sheet"
    if args.transcribed:
        names = args.songs or sorted(p.stem for p in TRANSCRIBED.glob("*.mid"))
    elif args.test:
        names = args.songs or test_songs()
    else:
        names = args.songs or [d.name for d in songs.need() if (d / "reference.mid").exists()]
    for song in names:
        data = write(song, kind, args.out)
        if data is None:
            print(f"{song}: no pitched notes")
            continue
        check = f", matches the {data['check']['against']} chord roots {data['check']['root']:.0%}" if data["check"] else ""
        sections = "".join(s["letter"] for s in data["sections"] if s["letter"] != "–")
        print(f"{song}: {data['key']['key']}, {data['tempo']:.0f} bpm, {len(data['bars'])} bars, sections {sections}{check}")


if __name__ == "__main__":
    main()
