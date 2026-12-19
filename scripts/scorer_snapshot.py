"""Snapshot of what the scorers return, so that a change to how a mode's output is scored is seen and accepted on purpose.

The scorers are the functions that turn what a mode showed into scores (root right, change on the beat,
key right, notes found...) and the statistics that compare two runs. A change to one of them moves every
score it makes, on every run, while the modes stay the same: the scorecard would read it as the modes
getting better or worse. This calls each scorer on a fixed set of made-up inputs (no audio, no song, no
model, no GPU) and compares what it returns with what it returned when last accepted, case by case, as
scripts/theory_snapshot.py does for the theory code. It pins behaviour, right or wrong: a difference may
be a fix, to be explained and accepted (`--accept`, the digests file changing in the same commit).

What it returned is committed as digests (scripts/scorer_snapshot.digests.json: per function, the number
of cases and a hash of them). A check that agrees keeps the cases in out/, so that a later check that
differs can print the cases that changed; `--show NAME` prints a function's cases as they are now.

Covered (made-up inputs; the output says how many cases each function got):
  score_eval    within, tempo_shares, written_seventh, scores (beat F, CMLt, AMLt, root, chord, root in
                real time, sevenths, lines per bar: exact, late, off-beat and double-tempo beats, no beats,
                no chords, two spans with a hole, augmented and sus chords), note_pairs, keys_notes_f1,
                piano_tracks and part_scores (logged notes on a piano, a bass and a guitar part: 79 and
                81 ms off, an octave off, nowhere, two on one note), change_scores (on the beat,
                1, 4 and 5 beats late, early, a tie between early and late, a decision between two beats,
                no chord, repeated roots, a change never shown, nothing to score), meter_scores (exact,
                bars counted from elsewhere, 50 and 80 ms off, wrong places, ties, one beat, none), AREA
  chart_eval    parse_name, read_chart and chordfile.bar_times (a chords.json written to a temporary
                folder), TimeMap.at and .beat (steady, heard bar times, before and after the ends),
                same_root and same_chord (every pair of a set, None and augmented included),
                seventh_scores (19 and 20 beats, a written None), chart_loop, meter_score, on_screen,
                label_kind, label_chord, parse_label, score (the alignment search; heard bar times;
                nothing shown), label and runs
  key_eval      pc, family, parent_of, shown_parent, score_key (right, late, relative major, ambiguous,
                key changes with lags, nothing after 15 s), score_form, tempo_shares, band_timeline (the
                choice's notes from its name, not the notes shown; dumps written to a temporary folder)
  section_eval  section_beats, lookup, placements, grid_placements, claim, beat_pairs (with and without
                the score's grid), rates
  loop_eval     root, kind, slots, slots_right, score
  midi_eval     midi_notes (MIDI files written to a temporary folder: tempo changes, drums, a note-on of
                velocity 0, a track with no notes), align, found, note_scores, the family sets
  results       missing_parts (trust.json files written to a temporary folder: none, two parts, no file) and
                unmissed (notes in and out of a part's span and range, at its edges, explained by a score note
                79 and 81 ms off or an octave off, several parts, none), with note_scores and keys_notes_f1 on
                what it leaves: recall unchanged
  evalstats     mean_ci, ratio_ci, flip_p (exact up to 16 songs, random beyond), paired, holm, verdict, the constants;
                scorecard's LOWER_BETTER and HEADLINE (which way a score is better, which scores compare)
Not covered: what reads a song or a mode's run (score_truth, placed_score, the run_* replays, reference(),
band_notes, worker_notes, score_grid, logic and band in loop_eval, scorecard's compared, which reads the
results store), and the lookups the run_* functions build over their decisions: the cases here build
theirs the way run_band does. score_eval, key_eval and section_eval import keys mode's note engine
(hearsight/live_piano.py, torch) for their replays only: a stand-in with its NoteEvent is put in its
place, so nothing here loads torch.

Values are stored as plain JSON (dataclasses as their field dict, sets as sorted lists, numpy values as
Python numbers, floats rounded to 9 decimals, NaN and infinities as text; a call that raises stores the
exception's type), so the digests are the same on any machine with the same numpy and mir_eval.

Usage:
  uv run scripts/scorer_snapshot.py --check          against the committed digests (also the default)
  uv run scripts/scorer_snapshot.py --accept         the current behaviour becomes the committed digests
  uv run scripts/scorer_snapshot.py --show NAME      a function's cases now (NAME: score_eval.change_scores)
      exit code of a check: 1 when a function differs
"""

import argparse
import dataclasses
import gzip
import hashlib
import itertools
import json
import math
import sys
import tempfile
import time
import types
import warnings
from pathlib import Path

import mido
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


# The scripts import keys mode's note engine (torch) for their replays only: a stand-in takes its place, with a
# NoteEvent that only those replays, left out here, would make
_live_piano = types.ModuleType("hearsight.live_piano")
_live_piano.NoteEvent = type("NoteEvent", (), {})
sys.modules.setdefault("hearsight.live_piano", _live_piano)
import chart_eval  # noqa: E402
import key_eval  # noqa: E402
import loop_eval  # noqa: E402
import midi_eval  # noqa: E402
import score_eval  # noqa: E402
import scorecard  # noqa: E402
import section_eval  # noqa: E402
from hearsight import chordfile, evalstats, reference, results  # noqa: E402

DIGESTS = Path(__file__).with_suffix(".digests.json")  # committed: the number of cases and their hash, per function
ACCEPTED = ROOT / "out" / "scorer_snapshot.accepted.json.gz"  # the cases behind the digests, kept to show differences
SHOW = 3  # differing cases printed per function


# ---------- plain values ----------

def plain(x):
    """`x` as plain JSON data, the same for equal values in any process."""
    if x is None:
        return x
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, str):
        return str.__str__(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        x = float(x)
        return repr(x) if not math.isfinite(x) else round(x, 9) + 0.0  # + 0.0: no -0.0
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return {f.name: plain(getattr(x, f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, (types.SimpleNamespace, chart_eval.TimeMap)):
        return plain(vars(x))
    if isinstance(x, dict):
        if all(isinstance(k, str) for k in x):
            return {str.__str__(k): plain(v) for k, v in x.items()}
        return sorted(([plain(k), plain(v)] for k, v in x.items()), key=canonical)
    if isinstance(x, (set, frozenset)):
        return sorted((plain(v) for v in x), key=canonical)
    if isinstance(x, np.ndarray):
        return plain(x.tolist())
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    raise TypeError(f"no plain form for {type(x).__name__}")


def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def call(f, *args):
    """f's result as plain data, or the type of the exception it raises."""
    try:
        return plain(f(*args))
    except Exception as e:  # noqa: BLE001: a raise is behaviour too
        return {"!raises": type(e).__name__}


def table(inputs, f):
    """[[input, output]] with f(*input) for each input tuple."""
    return [[plain(args), call(f, *args)] for args in inputs]


def lookup(seq):
    """time -> the chord of [(start, chord)] shown then, as score_eval.run_band reads its decisions (a chord
    starting exactly at t is not yet shown)."""
    times = np.array([t for t, _ in seq], float)
    return lambda t: seq[np.searchsorted(times, t) - 1][1] if np.searchsorted(times, t) > 0 else None


# ---------- score_eval ----------

BEATS = np.arange(33) * 0.5  # 16 s at 120 bpm: 32 beats, 8 bars of 4
MIDS = (BEATS[:-1] + BEATS[1:]) / 2
LOOP = [(0, "maj", "")] * 4 + [(9, "min", "")] * 4 + [(5, "maj", "7")] * 4 + [(7, "maj", "7")] * 4  # C Am F7 G7, a bar each
TRUTH = list(zip(MIDS, LOOP * 2))


def starts(chords, shift=0.0):
    """[(start, chord)] of a chord per beat of BEATS, each change from its beat, moved by `shift` seconds."""
    return [(BEATS[k] + shift, c) for k, c in enumerate(chords) if k == 0 or c != chords[k - 1]]


def scores_case(beats, truth, bars, est, decided, live, lines, spans):
    beats = np.asarray(beats, float)
    return score_eval.scores(beats, truth, bars, est, lookup(decided), live and lookup(live), lines, spans)


def snap_score_eval():
    out = {}
    out["score_eval.within"] = table([
        ([0.0, 1.0, 2.0], []), ([], [(0.0, 1.0)]), ([0.0, 0.5, 1.0, 1.5], [(0.5, 1.0)]),
        ([0.0, 1.0, 2.0, 3.0, 4.0], [(0.0, 1.0), (3.0, 3.5)]), ([2.0], [(1.0, 3.0), (2.0, 4.0)]), ([5.0], [(4.0, 4.0)])],
        lambda t, spans: score_eval.within(t, spans))
    slow = np.r_[np.arange(17) * 0.5, 8.0 + np.arange(1, 21) * 0.4]  # 120 bpm, then 150 bpm
    out["score_eval.tempo_shares"] = table([
        ([], BEATS, []), ([120.0] * 4, BEATS, [1.0, 4.0, 8.0, 15.0]), ([240.0, 60.0, 180.0, 120.0], BEATS, [2.0, 4.0, 6.0, 8.0]),
        ([129.0, 129.6, 110.4, 111.0], BEATS, [2.0, 4.0, 6.0, 8.0]), ([120.0, 120.0, 150.0, 150.0, 300.0], slow, [4.0, 7.9, 8.4, 12.0, 14.0]),
        ([120.0, 120.0], BEATS, [-3.0, 30.0]), ([120.0, 0.0], BEATS, [2.0, 3.0])],
        lambda bpms, beats, times: score_eval.tempo_shares(np.asarray(bpms, float), np.asarray(beats, float), np.asarray(times, float)))
    # (name, [(onset, offset, pitch)], start, end): a seventh held 4.9%, 5%, 10% of the beat, an octave down, a 6th
    out["score_eval.written_seventh"] = table([
        ("C7", [], 0.0, 1.0), ("Cmaj7", [], 0.0, 1.0), ("C", [], 0.0, 1.0), ("C", [(0.0, 0.049, 70)], 0.0, 1.0),
        ("C", [(0.0, 0.05, 70)], 0.0, 1.0), ("C", [(0.9, 1.5, 59)], 0.0, 1.0), ("C", [(-1.0, 0.03, 46), (0.98, 2.0, 82)], 0.0, 1.0),
        ("C", [(0.0, 1.0, 69)], 0.0, 1.0), ("Am", [(0.0, 1.0, 67)], 0.0, 1.0), ("Am", [(2.0, 3.0, 67)], 0.0, 1.0),
        ("C6", [(0.0, 1.0, 70)], 0.0, 1.0)],
        lambda name, notes, a, b: score_eval.written_seventh(
            reference.parse_name(name), [types.SimpleNamespace(onset=on, offset=off, pitch=p) for on, off, p in notes], a, b))
    bars, chords = list(BEATS[::4]), LOOP * 2
    exact = starts(chords)
    holed = [(m, None if 6.0 < m < 8.0 else c) for m, c in TRUTH]
    aug = [(m, (0, "aug", "")) for m in MIDS]
    sus = [(m, (2, "sus", "")) for m in MIDS]
    sevenths = [(m, (7, "maj", "7") if k < 24 else (0, "maj", None if k == 31 else "")) for k, m in enumerate(MIDS)]
    plain_named = [(m, (9, "min", "") if k < 20 else (9, "min", "7")) for k, m in enumerate(MIDS)]
    out["score_eval.scores"] = table([
        (BEATS, TRUTH, bars, BEATS, exact, exact, 8, [(0.0, 16.0)]),
        (BEATS, TRUTH, bars, BEATS, starts(chords, 0.5), exact, 16, [(0.0, 16.0)]),
        (BEATS, TRUTH, bars, BEATS + 0.25, exact, None, 8, [(0.0, 16.0)]),
        (BEATS, TRUTH, bars, np.arange(65) * 0.25, exact, starts(chords, 1.0), 8, [(0.0, 16.0)]),
        (BEATS, TRUTH, bars, BEATS * 1.02, starts([(0, "min", "")] * 32), None, 1, [(0.0, 16.0)]),
        (BEATS, TRUTH, bars, [], exact, exact, 0, [(0.0, 16.0)]),
        (BEATS, [(m, None) for m in MIDS], bars, BEATS, exact, exact, 8, [(0.0, 16.0)]),
        (BEATS, holed, bars, np.r_[BEATS[:13], BEATS[16:] + 0.03], exact, exact, 8, [(0.0, 6.0), (8.0, 16.0)]),
        (BEATS, aug, bars, BEATS, starts([(4, "maj", "")] * 16 + [(8, "aug", "")] * 8 + [(1, "aug", "")] * 8), None, 3, [(0.0, 16.0)]),
        (BEATS, sus, bars, BEATS, starts([(2, "maj", "")] * 32), None, 1, [(0.0, 16.0)]),
        (BEATS, sevenths, bars, BEATS, starts([(7, "maj", "7")] * 12 + [(7, "maj", "")] * 12 + [(0, "maj", "maj7")] * 8), None, 3, [(0.0, 16.0)]),
        (BEATS, plain_named, bars, BEATS, starts([(9, "min", "7")] * 5 + [(9, "min", "")] * 27), None, 2, [(0.0, 16.0)]),
        (BEATS, TRUTH, [0.0], BEATS, [], [], 0, [(0.0, 16.0)])],
        scores_case)
    gaps = [c if not 4 <= k < 6 else None for k, c in enumerate(chords)]
    tie = starts(chords[:3] + [(9, "min", ""), (0, "maj", "")] + chords[5:])  # Am a beat early and a beat late
    far = [(t, c) for t, c in exact if c[0] != 5]  # F never shown
    out["score_eval.change_scores"] = table([
        (BEATS, TRUTH, exact), (BEATS, TRUTH, starts(chords, 0.5)), (BEATS, TRUTH, starts(chords, 2.0)),
        (BEATS, TRUTH, starts(chords, 2.5)), (BEATS, TRUTH, starts(chords, -1.0)), (BEATS, TRUTH, tie),
        (BEATS, TRUTH, [(t + 0.25, c) for t, c in exact]), (BEATS, TRUTH, far),
        (BEATS, TRUTH, [(0.0, (0, "maj", "")), (1.0, (0, "min", "")), (1.5, None), (2.0, (9, "min", "")), (2.5, (9, "min", "7"))]),
        (BEATS, [(m, c) for m, c in zip(MIDS, gaps)], exact), (BEATS, [(m, (0, "maj", "")) for m in MIDS], exact),
        (BEATS, [], exact), (BEATS, TRUTH, [])],
        lambda beats, truth, decided: score_eval.change_scores(np.asarray(beats, float), truth, decided))
    t16 = np.arange(16) * 0.5
    meter = (t16, np.arange(16) % 4 + 1, np.arange(16) // 4 + 1)
    shown = lambda times, bar0=1, wrong=(): [[t, k // 4 + bar0, (k % 4 + 1) if k not in wrong else 0, 0] for k, t in enumerate(times)]
    split = [[t, k // 4 + (1 if k < 8 else 2), k % 4 + 1, 0] for k, t in enumerate(t16)]  # the count jumps a bar halfway
    tied = [x for k, t in enumerate(t16) for x in ([t - 0.0625, k // 4 + 1, k % 4 + 1, 0], [t + 0.0625, k // 4 + 1, 0, 0])]
    out["score_eval.meter_scores"] = table([
        (meter, shown(t16)), (meter, shown(t16, bar0=3)), (meter, shown(t16 + 0.05)), (meter, shown(t16 + 0.08)),
        (meter, shown(t16, wrong=(0, 4, 8, 12))), (meter, split), (meter, tied), (meter, shown([1.0])),
        (meter, []), (([], [], []), shown(t16))],
        lambda m, s: score_eval.meter_scores(tuple(np.asarray(x) for x in m), s))
    # notes: [(onset, pitch)]; a piano part, a bass part, a guitar part; logged notes on them, 79 and 81 ms off,
    # an octave off, nowhere, two on one score note
    piano = [(0.0, 60), (0.5, 64), (1.0, 67), (1.5, 72)]
    bass = [(0.0, 36), (1.0, 43)]
    gtr = [(0.25, 55), (0.75, 59)]
    logged = [(0.01, 60), (0.579, 64), (1.081, 67), (1.5, 60), (0.0, 36), (0.25, 55), (3.0, 50), (0.02, 60)]
    out["score_eval.note_pairs"] = table([
        (piano, logged), (piano, []), ([], logged), (bass + gtr, logged), (piano, piano), ([(0.0, 60)], [(0.05, 60), (-0.05, 60)])],
        lambda ref, est: sorted(map(list, score_eval.note_pairs(ref, est))))
    out["score_eval.keys_notes_f1"] = table([
        (logged, [(on, on + 0.5, p, "P") for on, p in piano + bass], [(0.0, 4.0)]),
        (logged, [(on, on + 0.5, p, "P") for on, p in piano], [(1.0, 4.0)]), ([], [(0.0, 0.5, 60, "P")], [(0.0, 4.0)]),
        (logged, [], [(0.0, 4.0)]), (logged, [(on, on + 0.5, p, "P") for on, p in piano], [])],
        score_eval.keys_notes_f1)
    out["score_eval.piano_tracks"] = table([
        ({"Piano", "Electric Piano", "Bass", "Drumkit"}, None), ({"Grand PIANO", "Keys"}, None), ({"Keys", "Bass"}, ["Keys"]),
        ({"Piano", "Bass"}, []), ({"Piano"}, ["Organ"]), (set(), None)],
        lambda tracks, named: sorted(score_eval.piano_tracks(tracks, named)))
    out["score_eval.part_scores"] = table([
        ({"Piano": piano, "Bass": bass, "Gtr": gtr}, logged, {"Piano"}),
        ({"Piano": piano, "Bass": bass, "Gtr": gtr}, logged, set()),
        ({"Piano": piano, "Bass": bass}, [(0.0, 36), (1.0, 43)], {"Piano"}),
        ({"Piano": piano}, piano, {"Piano"}), ({"Piano": piano}, [], {"Piano"}), ({}, logged, set()),
        ({"Piano": piano, "Empty": []}, [(3.0, 50)], {"Piano"})],
        score_eval.part_scores)
    out["score_eval.AREA"] = [[k, v] for k, v in sorted(score_eval.AREA.items())] + [["MIN_NAMES", score_eval.MIN_NAMES],
                                                                                     ["HELD_SEVENTH", score_eval.HELD_SEVENTH]]
    return out


# ---------- chart_eval ----------

CHART = {"format": 1, "sources": [
    {"id": "chart", "bpm": 96, "beats_per_bar": 4, "bar_times": [1.0, 3.5, 6.0, 8.5, 11.0], "sections": [{"name": "song", "chords": [
        {"name": "Am", "bar": 1, "beats": 4}, {"name": "F", "bar": 2, "at": 0, "beats": 2}, {"name": "G7?", "bar": 2, "at": 2, "beats": 2},
        {"name": "X", "bar": 3, "beats": 4}, {"name": "Cmaj9", "bar": 4, "at": 1.5, "beats": 2.5}, {"name": "N", "bar": 5, "beats": 4}]}]}]}
WALTZ = {"format": 1, "sources": [
    {"id": "chart", "bpm": 150, "beats_per_bar": 3, "sections": [{"name": "song", "chords": [
        {"name": "D", "bar": 1, "beats": 6}, {"name": "Bm7", "bar": 3, "beats": 3}, {"name": "Em/G", "bar": 4, "beats": 3}]}]}]}


def spans_of(names, beats=4):
    """[(start, end, parse_name)] of names a bar each (None: no chord)."""
    return [(k * beats, (k + 1) * beats, n and chart_eval.parse_name(n)) for k, n in enumerate(names)]


def chart_score(shown, bpm0, spans, per_bar=4, bar_times=None):
    r = chart_eval.score(shown, bpm0, spans, per_bar, bar_times)
    tm = r.pop("map")
    return {**r, "map": [tm.bar1_at, tm.bpm, tm.per_bar, tm.bars]}


def played(names, bpm, at, beats_each=4):
    """What a display shows for chords of `beats_each` beats from `at` s: [(time, (root, kind) or None, new line)]."""
    return [(at + k * beats_each * 60 / bpm, n and chart_eval.parse_name(n)[:2], True) for k, n in enumerate(names)]


def snap_chart_eval(scratch):
    out = {}
    names = ["C", "Am", "G#aug", "E7", "Dm9", "Cmaj7#11", "G7?", "Dm7/C", "Dmmaj7", "C6/9", "Bbsus4", "F#dim7", "Bm7b5", "C5",
             "X", "N", "", "H", "Am?"]
    out["chart_eval.parse_name"] = table([(n,) for n in names], chart_eval.parse_name)
    files = []
    for name, data in (("chart", CHART), ("waltz", WALTZ), ("none", {"format": 1, "sources": []})):
        f = scratch / f"{name}.chords.json"
        f.write_text(json.dumps(data), encoding="utf-8")
        files.append(f)
    out["chart_eval.read_chart"] = [[f.name, call(chart_eval.read_chart, f)] for f in files]
    out["chordfile.bar_times"] = [[f.name, call(chordfile.bar_times, f)] for f in files]
    maps = {"steady 120": chart_eval.TimeMap(1.0, 120), "steady 90 in 3": chart_eval.TimeMap(0.25, 90, 3),
            "heard bars": chart_eval.TimeMap(0.5, 100, 4, [0.5, 2.9, 5.3, 7.7]), "heard bars in 3": chart_eval.TimeMap(0.0, 100, 3, [0.0, 2.0, 3.8])}
    out["chart_eval.TimeMap.at"] = [[m, call(tm.at, [-4, -1, 0, 0.5, 3, 4, 7.5, 11.9, 12, 16, 20])] for m, tm in maps.items()]
    out["chart_eval.TimeMap.beat"] = [[m, call(tm.beat, [-1.0, 0.0, 0.5, 1.0, 2.9, 4.0, 7.7, 9.0])] for m, tm in maps.items()]
    ests = [None, (0, "maj"), (0, "min"), (4, "maj"), (8, "aug"), (4, "aug"), (0, "aug"), (7, "maj", "7"), (0, "other")]
    refs = [None, (0, "maj"), (0, "min"), (0, "aug"), (0, "dim"), (0, "other"), (4, "aug", "")]
    out["chart_eval.same_root"] = table(list(itertools.product(ests, refs)), chart_eval.same_root)
    out["chart_eval.same_chord"] = table(list(itertools.product(ests, refs)), chart_eval.same_chord)
    g7, c, am = (7, "maj", "7"), (0, "maj", ""), (9, "min", "")
    out["chart_eval.seventh_scores"] = table([
        ([],), ([(g7, g7)] * 19 + [(c, c)] * 19,), ([(g7, g7)] * 10 + [((7, "maj", ""), g7)] * 5 + [((7, "min", "7"), g7)] * 5,),
        ([((0, "maj", "maj7"), (0, "maj", "maj7"))] * 20 + [((0, "maj", "7"), (0, "maj", "maj7"))] * 4,),
        ([(c, c)] * 12 + [((0, "maj", "maj7"), c)] * 6 + [(None, c)] * 2 + [((0, "maj", "6"), am)] * 3,),
        ([(g7, (7, "maj", None))] * 30 + [(g7, (7, "dim", "7"))] * 30,), ([(c, (0, "min", "")), (g7, (0, "maj", ""))] * 10,)],
        chart_eval.seventh_scores)
    loops = [["C", "Am", "F", "G"] * 4, ["C", "Am", "F", "G"] * 4 + ["Dm"], ["C", None, "F", "G"] * 4, ["C", "C", "C", "C"],
             ["C", "Am", "F", "G", "C", "Am", "Dm", "G"] * 3, ["C"] * 31 + ["G"], ["C", "Am"], [], [None, None]]
    out["chart_eval.chart_loop"] = table([(spans_of(x, 2),) for x in loops] + [(spans_of(["Am", "F"] * 8, 3),)], chart_eval.chart_loop)
    tm, tm3 = chart_eval.TimeMap(1.0, 120), chart_eval.TimeMap(0.0, 120, 3)
    good = [(1.0 + k * 0.5, k // 4 + 1, k % 4 + 1, 0, 8) for k in range(32)]
    shifted = [(t, bar, beat % 4 + 1, 0, 4) for t, bar, beat, _, _ in good]
    threes = [(k * 0.5, k // 3 + 1, k % 3 + 1, 0, 6) for k in range(30)]
    out["chart_eval.meter_score"] = table([
        (good, tm, 4, spans_of(["C", "Am"] * 4, 4)), (shifted, tm, 4, spans_of(["C", "Am"] * 4, 4)),
        (good[:10] + good[12:], tm, 4, spans_of(["C", "Am", "F", "G"] * 2, 4)), ([], tm, 4, spans_of(["C"], 4)),
        (threes, tm3, 3, spans_of(["D", "G"] * 5, 3)), (good, tm, 4, spans_of(["C", "Am", "F", "G", "E", "Dm", "B", "Bb"], 4))],
        chart_eval.meter_score)
    decisions = [{"shown": 1.1, "label": "C:maj"}, {"shown": 3.4, "label": "A:min7", "name": "m9"}, {"shown": 5.2, "label": "G:7"},
                 {"shown": 7.0, "label": "N"}, {"shown": 9.6, "label": "E:aug"}, {"shown": 0.2, "label": "F:maj"},
                 {"shown": 11.0, "label": "C:maj7", "name": "maj7"}, {"shown": 13.5, "label": "C:maj6"}]
    out["chart_eval.on_screen"] = table([
        (decisions, tm, spans_of(["C", "Am9", "G7?", "Dm", "G#aug", "C6", "Cmaj7", None])),
        (decisions, chart_eval.TimeMap(0.5, 100, 4, [0.5, 2.9, 5.3, 7.7]), spans_of(["C", "Am", "G", "D"])),
        (decisions[:1], tm, spans_of(["C", "C", "F", "F"])), ([{"shown": 30.0, "label": "C:maj"}], tm, spans_of(["Am", "C"]))],
        chart_eval.on_screen)
    labels = ["C:maj", "A:min7", "G:7", "N", "X", "C#:hdim7", "D:sus4", "E:maj6", "Bb:minmaj7", "F:aug", "B:dim7", "A:min6",
              "C:maj/3", "G:7/b7", "nonsense", ""]
    out["chart_eval.label_kind"] = table([(x,) for x in labels], chart_eval.label_kind)
    out["chart_eval.label_chord"] = table([(x,) for x in labels], chart_eval.label_chord)
    out["chart_eval.parse_label"] = table([(x, None) for x in labels] + [("A:min7", "m9"), ("C:maj", "add9"), ("C:maj", "xyz"),
                                                                         ("G:7", "13"), ("N", "m9")], chart_eval.parse_label)
    loop = ["C", "Am", "F", "G"] * 4
    out["chart_eval.score"] = table([
        (played(loop, 100, 2.0), 100, spans_of(loop)),
        (played(loop, 100.6, 3.1), 100, spans_of(loop)),
        (played(loop, 100, 2.0)[:3] + [(7.0, (0, "maj"), False), (7.2, (5, "maj"), True)] + played(loop, 100, 2.0)[3:], 100, spans_of(loop)),
        (played(loop, 100, 2.0), 100, spans_of(["C", "Am", None, "G"] * 4)),
        (played(["D", "Bm", "G", "A"] * 3, 150, 0.4, beats_each=3), 150, spans_of(["D", "Bm", "G", "A"] * 3, 3), 3),
        (played(loop, 100, 2.0), 100, spans_of(loop), 4, [2.0 + k * 2.4 for k in range(17)]),
        (played(["C", "Am", "F", "G#aug"] * 2, 100, 1.0), 100, spans_of(["C", "Am", "F", "Caug"] * 2)),
        ([], 100, spans_of(loop))],
        chart_score)
    out["chart_eval.label"] = table([(None,), ((0, "maj"),), ((9, "min"),), ((8, "aug"),), ((11, "dim"),), ((2, "other"),)], chart_eval.label)
    out["chart_eval.runs"] = table([([],), ([None, (0, "maj"), (0, "maj"), (9, "min"), None, None, (0, "maj")],)], chart_eval.runs)
    out["chart_eval.tables"] = [["KIND", chart_eval.KIND], ["MIR_KIND", chart_eval.MIR_KIND], ["SEVENTHS", chart_eval.SEVENTHS],
                                ["MIN_SEVENTHS", chart_eval.MIN_SEVENTHS]]
    return out


# ---------- key_eval ----------

C_MAJOR = (0, 2, 4, 5, 7, 9, 11)  # also A natural minor
A_HARMONIC = (0, 2, 4, 5, 8, 9, 11)
A_DORIAN = (0, 2, 4, 6, 7, 9, 11)  # G major's notes, E minor's
E_MINOR = A_DORIAN
D_MINOR = (0, 2, 4, 5, 7, 9, 10)


def key_ref(tonic, minor, exact, others=(), changes=()):
    """key_eval.reference()'s tuple for a made-up label: (tonic, minor?, parent, source, exact, tempo, others, changes)."""
    exact = frozenset(exact) if exact is not None else None
    parent = key_eval.shown_parent(tonic, exact) if exact is not None else None
    return tonic, minor, parent, "labels", exact, 100.0, list(others), list(changes)


def snap_key_eval(scratch):
    out = {}
    out["key_eval.pc"] = table([(n,) for n in ["C", "c", "C#", "Db", "D♭", "F♯", "B", "Cb", "E#", "Bb", "H", "", "Am"]], key_eval.pc)
    sets = [C_MAJOR, A_HARMONIC, A_DORIAN, D_MINOR, (0, 3, 4, 7), (0, 4, 7), (0, 3, 7), (), (0, 2, 3, 5, 7, 9, 11), (0, 1, 3, 5, 7, 8, 10)]
    out["key_eval.family"] = table([(t, frozenset(s)) for s in sets for t in range(12)], key_eval.family)
    out["key_eval.parent_of"] = table([(frozenset(s),) for s in sets], key_eval.parent_of)
    out["key_eval.shown_parent"] = table([(t, frozenset(s)) for s in sets for t in range(12)], key_eval.shown_parent)
    a_minor = key_ref(9, True, C_MAJOR)
    changing = key_ref(9, True, C_MAJOR, changes=[(0.0, 9, True, 0, frozenset(C_MAJOR)), (60.0, 4, True, 7, frozenset(E_MINOR)),
                                                  (120.0, 2, True, 5, frozenset(D_MINOR))])
    timelines = {
        "right throughout": [(0.0, 9, C_MAJOR, "minor")],
        "C major, then A minor": [(0.0, 0, C_MAJOR, "major"), (40.0, 9, C_MAJOR, "minor")],
        "A dorian": [(5.0, 9, A_DORIAN, "dorian")],
        "harmonic, then natural": [(0.0, 9, A_HARMONIC, "harmonic minor"), (30.0, 9, C_MAJOR, "natural minor")],
        "E minor at the end": [(0.0, 9, C_MAJOR, "minor"), (80.0, 4, E_MINOR, "minor")],
        "follows the changes": [(0.0, 9, C_MAJOR, "minor"), (70.0, 4, E_MINOR, "minor"), (110.0, 2, D_MINOR, "minor")],
        "E minor early": [(0.0, 9, C_MAJOR, "minor"), (50.0, 4, E_MINOR, "minor")],
        "after the end": [(100.0, 9, C_MAJOR, "minor")],
    }
    cases = [(tl, 90.0, ref) for tl in timelines.values() for ref in (a_minor,)]
    cases += [(timelines["C major, then A minor"], 90.0, key_ref(9, True, C_MAJOR, others=[(0, False)])),
              (timelines["right throughout"], 90.0, key_ref(9, True, None)), (timelines["A dorian"], 90.0, key_ref(9, True, A_DORIAN)),
              (timelines["right throughout"], 10.0, a_minor)]
    cases += [(timelines[k], 180.0, changing) for k in ("right throughout", "follows the changes", "E minor early", "E minor at the end")]
    out["key_eval.score_key"] = table(cases, key_eval.score_key)
    forms = [(timelines["right throughout"], 90.0, a_minor, "natural"), (timelines["harmonic, then natural"], 90.0, a_minor, "natural"),
             (timelines["harmonic, then natural"], 90.0, a_minor, "harmonic"), (timelines["harmonic, then natural"], 90.0, a_minor, None),
             (timelines["harmonic, then natural"], 24.0, a_minor, "natural"), (timelines["harmonic, then natural"], 34.0, a_minor, "natural"),
             ([(0.0, 9, A_HARMONIC, "harmonic minor"), (17.0, 9, C_MAJOR, "minor")], 90.0, a_minor, "harmonic"),
             (timelines["C major, then A minor"], 90.0, a_minor, "natural"), ([(0.0, 9, A_HARMONIC, "melodic minor")], 60.0, a_minor, "melodic"),
             (timelines["E minor at the end"], 90.0, a_minor, "natural")]
    out["key_eval.score_form"] = table(forms, key_eval.score_form)
    out["key_eval.tempo_shares"] = table([
        ([], 100.0), ([(1.0, 100.0), (10.0, 100.0)], 100.0), ([(20.0, 100.0), (21.0, 200.0), (22.0, 50.0), (23.0, 108.0), (24.0, 107.9)], 100.0),
        ([(15.0, 92.5), (16.0, 0.0), (17.0, None), (18.0, 216.0)], 100.0)], key_eval.tempo_shares)
    dumps = {"key log": {"beats": [[0.5 * k, 1, 1] for k in range(12)], "key_log": [[2.0, 9, "minor", [9, 11, 0, 2, 4, 5, 7]],
                                                                                    [4.5, 0, "major", [0, 2, 4, 5, 7, 9, 11]]]},
             "no key log": {"beats": [[0.4 * k, 1, 1] for k in range(10)]}, "too few beats": {"beats": [[0.0, 1, 1]], "key_log": []},
             "no beats": {"beats": [], "key_log": [[1.0, 2, "dorian", [2, 4, 5, 7, 9, 11, 0]]]},
             # a minor choice logged with the seven notes shown: the scorer reads the choice's own notes
             "shown is not chosen": {"beats": [[0.5 * k, 1, 1] for k in range(12)],
                                     "key_log": [[2.0, 9, "harmonic minor", [0, 2, 4, 5, 7, 9, 11]],
                                                 [3.0, 9, "minor + leading tone", [0, 2, 4, 5, 7, 9, 11]],
                                                 [4.0, 9, "no such scale", [0, 2, 4, 5, 7, 9, 11]]]}}
    out["key_eval.band_timeline"] = []
    for name, d in dumps.items():
        f = scratch / f"{name.replace(' ', '_')}.dump.json"
        f.write_text(json.dumps(d), encoding="utf-8")
        out["key_eval.band_timeline"].append([name, call(key_eval.band_timeline, f)])
    out["key_eval.tables"] = [[k, plain(getattr(key_eval, k))] for k in ("MINOR", "MAJOR_SCALE", "MODE_STEP", "CLAIMS", "START",
                                                                          "MIN_IN_KEY", "MIN_CLAIMED")]
    return out


# ---------- section_eval ----------

VERSE = {"name": "verse", "bpm": 120, "chords": [{"name": "C", "beat": 1, "beats": 4}, {"name": "Am", "beat": 5, "beats": 4},
                                                 {"name": "F", "beat": 9, "beats": 4}, {"name": "G7", "beat": 13, "beats": 4}]}
CHORUS = {"name": "chorus", "bpm": 120, "chords": [{"name": "F", "beat": 1, "beats": 2}, {"name": "N", "beat": 3, "beats": 2},
                                                   {"name": "Caug", "beat": 5, "beats": 4}, {"name": "Dm7", "beat": 9, "beats": 4},
                                                   {"name": "X", "beat": 13, "beats": 2}, {"name": "Gsus4", "beat": 15, "beats": 2}]}
SHORT = {"name": "tag", "bpm": 60, "chords": [{"name": "E", "beat": 1, "beats": 2}, {"name": "Am", "beat": 3, "beats": 2}]}


def display(parts):
    """[(time, (root, kind, seventh) or None)]: sections played back to back, [(section, start s, s a beat)]."""
    out = []
    for sec, at, period in parts:
        for c in sec["chords"]:
            name = None if c["name"] in ("N", "X") else chart_eval.parse_name(c["name"])
            out.append((at + (c["beat"] - 1) * period, name and (name[0], name[1], "")))
    return sorted(out, key=lambda e: e[0])


SHOWN = display([(VERSE, 2.0, 0.5), (CHORUS, 10.0, 0.5), (VERSE, 18.0, 0.5), (SHORT, 26.0, 1.0)])


def score_grid():
    """section_eval.score_grid's tuple for made-up score beats: (beats, root per beat, spans, bar lines)."""
    beats = np.arange(48) * 0.5
    roots = np.array([0] * 4 + [9] * 4 + [5] * 4 + [7] * 4 + [5, 5, 12, 12] + [0] * 4 + [2] * 4 + [7] * 4 + [0, 9, 5, 7] * 4)
    return beats, roots, [(0.0, 15.0), (17.0, 23.5)], np.arange(0, 48, 4)


def placements_case(section, shown, duration, min_agree):
    return section_eval.placements(section, section_eval.lookup(shown), duration, min_agree)


def snap_section_eval():
    out = {}
    out["section_eval.section_beats"] = table([(VERSE,), (CHORUS,), (SHORT,), ({"name": "empty", "bpm": 90, "chords": []},)],
                                              section_eval.section_beats)
    at = section_eval.lookup(SHOWN)
    out["section_eval.lookup"] = [[t, call(at, np.array(t))] for t in ([0.0, 1.99, 2.0, 2.01, 9.9, 11.0], [[12.0, 30.0], [-1.0, 26.0]])]
    found = {}
    cases = [(VERSE, SHOWN, 30.0, 0.9), (CHORUS, SHOWN, 30.0, 0.8), (SHORT, SHOWN, 30.0, 0.9), (VERSE, SHOWN, 5.0, 0.6),
             (VERSE, [], 10.0, 0.5)]
    out["section_eval.placements"] = []
    for case in cases:
        got = call(placements_case, *case)
        out["section_eval.placements"].append([[case[0]["name"], len(case[1]), case[2], case[3]], got])
        found[case[0]["name"]] = found.get(case[0]["name"], got)
    grid = score_grid()
    out["section_eval.grid_placements"] = table([(VERSE, grid, 0.6), (CHORUS, grid, 0.5), (SHORT, grid, 0.5), (VERSE, grid, 1.0),
                                                 ({**VERSE, "bpm": 240}, grid, 0.6), (VERSE, (grid[0][:8], grid[1][:8], grid[2], grid[3][:2]), 0.5)],
                                                section_eval.grid_placements)
    made_up = {"verse": [(0.9, 2.0, 0.5, 10.0), (0.95, 18.0, 0.5, 26.0), (0.9, 10.5, 0.5, 18.5)],
               "chorus": [(0.95, 9.0, 0.5, 17.0), (0.8, 26.0, 0.5, 34.0)], "tag": [(0.9, 26.0, 1.0, 30.0), (0.9, 25.0, 1.0, 29.0)]}
    out["section_eval.claim"] = [
        ["placements", call(section_eval.claim, [VERSE, CHORUS, SHORT], lambda s: [tuple(x) for x in found[s["name"]]])],
        ["made up, ties and overlaps", call(section_eval.claim, [VERSE, CHORUS, SHORT], lambda s: made_up[s["name"]])],
        ["none", call(section_eval.claim, [VERSE], lambda s: [])], ["no sections", call(section_eval.claim, [], lambda s: [])]]
    out["section_eval.beat_pairs"] = table([
        (VERSE, [(2.0, 0.5, 1.0), (18.0, 0.5, 0.9)], SHOWN, None), (CHORUS, [(10.0, 0.5, 0.8)], SHOWN, None),
        (VERSE, [(0.5, 0.5, 1.0)], SHOWN, None), (VERSE, [(2.0, 0.5, 1.0)], [], None),
        (VERSE, [(0.0, 1.0, 1.0), (16.0, 1.0, 0.7)], SHOWN, grid), (CHORUS, [(12.0, 1.0, 0.5)], SHOWN, grid)],
        section_eval.beat_pairs)
    g7, c = (7, "maj", "7"), (0, "maj", "")
    out["section_eval.rates"] = table([([],), ([(c, c), (None, c), ((0, "min", ""), c), ((4, "aug", ""), (0, "aug", "")), (g7, (7, "maj", ""))],)],
                                      section_eval.rates)
    return out


# ---------- loop_eval ----------

LINES = ["Cascade loop (balanced): C destination · Am→F signpost · G connector · E connector — rests on C",
         "Disc loop (balanced): Am destination · F connector · C signpost · G connector — rests on Am (vi)",
         "extreme loop (all connectors): C♯ connector · F♯ connector · B connector · E connector — never rests",
         "extreme loop (signpost and destination): D destination · G signpost · D destination · G signpost — rests on D and G",
         "subdued loop (islands): B♭ destination · B♭→Gm connector · E♭ signpost · F connector — rests on B♭",
         "Cascade loop: C destination · F signpost · G connector — rests on C", "no shape here", ""]


def snap_loop_eval():
    out = {}
    out["loop_eval.root"] = table([(n,) for n in ["C", "C♯", "C#", "D♭", "Db", "B♭m7", "E", "Fb", "B#", "Cm", "H", "x", "bB", ""]], loop_eval.root)
    out["loop_eval.kind"] = table([(x,) for x in LINES] + [(None,)], loop_eval.kind)
    out["loop_eval.slots"] = table([(x,) for x in LINES] + [(None,)], loop_eval.slots)
    shapes = [loop_eval.slots(x) for x in LINES[:5]]
    pairs = [(a, b) for a in shapes for b in shapes] + [(None, shapes[0]), (shapes[0], None),
                                                        (((0,), (9, 5), (7,), (4,)), ((7,), (4,), (0,), (9,))),
                                                        (((0,), (5,), (7,), (2,)), ((0,), (2,), (7,), (5,)))]
    out["loop_eval.slots_right"] = table(pairs, loop_eval.slots_right)
    refs = [(LINES[0], LINES[:2], "sections"), ("", LINES[1:3], "chart"), (LINES[4], [], "loops")]
    out["loop_eval.score"] = table([(s, r) for r in refs for s in LINES[:6] + [""]], loop_eval.score)
    return out


# ---------- midi_eval ----------

def write_midi(path, tracks, tpq=480):
    """tracks: [(name, [(tick, message kind, fields)])] with absolute ticks."""
    mid = mido.MidiFile(ticks_per_beat=tpq)
    for name, events in tracks:
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage("track_name", name=name, time=0))
        last = 0
        for tick, kind, fields in sorted(events, key=lambda e: e[0]):
            msg = mido.MetaMessage(kind, **fields) if kind == "set_tempo" else mido.Message(kind, **fields)
            tr.append(msg.copy(time=tick - last))
            last = tick
        mid.tracks.append(tr)
    mid.save(path)


def note(tick, pitch, channel=0, velocity=80):
    return (tick, "note_on", {"note": pitch, "velocity": velocity, "channel": channel})


def snap_midi_eval(scratch):
    out = {}
    piano = [note(0, 60), note(480, 64), note(960, 67, velocity=0), note(1920, 72), note(2400, 76), note(2880, 48, channel=3)]
    drums = [note(0, 36, channel=9), note(480, 38, channel=9)]
    files = {"two tempos": [("conductor", [(0, "set_tempo", {"tempo": 500000}), (1920, "set_tempo", {"tempo": 250000})]),
                            ("Piano", piano), ("Drums", drums), ("empty", [])],
             "no tempo": [("Bass", [note(0, 40), note(240, 43), note(960, 45)])],
             "tempo in a note track": [("Keys", piano + [(960, "set_tempo", {"tempo": 1000000})])],
             "drums only": [("Kit", drums)]}
    out["midi_eval.midi_notes"] = []
    for name, tracks in files.items():
        f = scratch / f"{name.replace(' ', '_')}.mid"
        write_midi(f, tracks)
        out["midi_eval.midi_notes"].append([name, call(midi_eval.midi_notes, f)])
    ref = [(0.5 * i, 60 + (i * 7) % 12) for i in range(24)]
    moved = [(t * 1.01 + 2.0, p) for t, p in ref] + [(3.33, 50), (7.77, 90)]
    out["midi_eval.align"] = table([
        (ref, moved, 0.01, (1.0, 1.02), (1.5, 2.5)), (ref, moved, 0.01, (0.97, 1.03), (-10, 40)),
        (ref, [(t - 1.0, p) for t, p in ref if t >= 1.0], 0.01, (0.99, 1.01), (-2, 1)),
        (ref, [(5.0, 61)], 0.01, (0.99, 1.01), (0, 2)), (ref, [], 0.01, (0.99, 1.01), (0, 2))],
        lambda r, e, step, sc, off: midi_eval.align(r, e, step, sc, off))
    est = [(0.02, 60), (0.48, 64), (0.55, 64), (1.06, 55), (1.5, 79), (2.01, 60), (2.04, 60)]
    refs = [(0.0, 60), (0.5, 64), (1.0, 67), (1.5, 67), (2.0, 60), (2.03, 60)]
    out["midi_eval.found"] = table([(refs, est, 0.05, False), (refs, est, 0.05, True), (refs, est, 0.1, False), (refs, [], 0.05, False),
                                    ([], est, 0.05, False), ([(0.0, 60), (0.0, 60)], [(0.05, 60)], 0.05, False)], midi_eval.found)
    out["midi_eval.note_scores"] = table([(refs, est, 0.08), (refs, est, 0.02), (refs, refs, 0.08), (refs, [], 0.08), ([], est, 0.08),
                                          ([], [], 0.08), ([(1.0, 60)], [(0.92, 60), (1.08, 60)], 0.08), ([(1.0, 60), (1.01, 60)], [(1.05, 60)], 0.08)],
                                         midi_eval.note_scores)
    out["midi_eval.tables"] = [["SHOWN", plain(midi_eval.SHOWN)], ["KEYS_BASS", plain(midi_eval.KEYS_BASS)], ["MIN_BASS", midi_eval.MIN_BASS]]
    return out


# ---------- results: the parts a score lacks ----------

def snap_results(scratch):
    out = {}
    trusts = {"none": {"placement": "timed"}, "two": {"missing_parts": [[10, 20.5, 43, 55, "a low piano"], [30.0, 31.0, 60, 60, "one note"]]}}
    out["results.missing_parts"] = []
    for name, t in trusts.items():
        (scratch / name).mkdir()
        (scratch / name / "trust.json").write_text(json.dumps(t), encoding="utf-8")
        out["results.missing_parts"].append([name, call(results.missing_parts, scratch / name)])
    out["results.missing_parts"].append(["no file", call(results.missing_parts, scratch / "nowhere")])
    part = [(10.0, 20.0, 43, 55, "low piano")]
    ref = [(10.0, 43), (12.0, 50), (15.0, 60)]
    # in the span and range; at its edges (10.0, 20.0; 43, 55); out of the range (42, 56) or the span (9.99, 20.01);
    # explained by a ref note 79 ms off; not 81 ms off; an octave off a ref note
    est = [(11.0, 45), (10.0, 43), (20.0, 55), (15.0, 42), (15.0, 56), (9.99, 50), (20.01, 50), (12.079, 50), (12.081, 50), (15.0, 48),
           (10.05, 43, "keys")]
    out["results.unmissed"] = table([
        (est, part, ref, 0.08), (est, [], ref, 0.08), ([], part, ref, 0.08), (est, part, [], 0.08), (est, part, ref, 0.02),
        (est, part + [(0.0, 30.0, 56, 56, "high")], ref, 0.08), (est, [(15.0, 15.0, 0, 127, "one moment")], ref, 0.08)],
        lambda e, parts, r, tol: results.unmissed(e, parts, r, tol))
    left = results.unmissed([n[:2] for n in est], part, ref)
    out["results.unmissed_recall"] = [["note_scores before, after", [call(midi_eval.note_scores, ref, [n[:2] for n in est]),
                                                                     call(midi_eval.note_scores, ref, left)]],
                                      ["keys_notes_f1 before, after", [call(score_eval.keys_notes_f1, [n[:2] for n in est], [(on, on + 0.5, p, "P") for on, p in ref], [(0.0, 30.0)]),
                                                                       call(score_eval.keys_notes_f1, left, [(on, on + 0.5, p, "P") for on, p in ref], [(0.0, 30.0)])]]]
    return out


# ---------- evalstats and the scorecard's comparison ----------

def snap_evalstats():
    out = {}
    samples = [[], [0.5], [0.5, 0.7], [None, 0.2, 0.4, None], [0.8] * 5, [0.61, 0.72, 0.55, 0.9, 0.48, 0.66, 0.7, 0.81],
               [k / 20 for k in range(20)]]
    out["evalstats.mean_ci"] = table([(s,) for s in samples] + [([0.1, 0.9, 0.5], 100)], evalstats.mean_ci)
    out["evalstats.ratio_ci"] = table([([], []), ([3.0], [4.0]), ([3.0, 0.0], [4.0, 0.0]), ([3.0, 1.0], [4.0, 2.0]),
                                       ([10.0, 0.0, 8.0, 5.0, 0.0, 12.0], [10.0, 6.0, 8.0, 10.0, 4.0, 12.0]), ([1.0, 2.0, 3.0], [1.0, 2.0, 3.0], 100)],
                                      evalstats.ratio_ci)
    out["evalstats.flip_p"] = table([([],), ([0.0, 0.0],), ([0.1],), ([0.1, 0.2, 0.3, 0.4, 0.5, 0.6],), ([0.1, -0.2, 0.3, -0.1, 0.05, 0.0, 0.2],),
                                     ([0.1, -0.1] * 4,), ([0.02 * (k + 1) for k in range(16)],), ([0.02 * (k + 1) * (-1) ** k for k in range(16)],),
                                     ([0.01 * (k + 1) for k in range(17)],), ([0.05, -0.04] * 9,)], evalstats.flip_p)
    before = [0.6, 0.7, 0.5, 0.8, 0.65, 0.72, 0.55, 0.9, 0.4, 0.61, 0.33, 0.7, 0.8, 0.5, 0.6, 0.77, 0.69]
    after = [b + d for b, d in zip(before, [0.05, 0.02, 0.1, -0.01, 0.04, 0.0, 0.06, 0.03, 0.08, -0.02, 0.05, 0.01, 0.0, 0.07, 0.02, 0.03, 0.04])]
    out["evalstats.paired"] = table([(before[:1], after[:1]), (before[:2], after[:2]), (before[:6], after[:6]), (before[:8], before[:8]),
                                     (after[:8], before[:8]), (before, after), ([], []), (before[:6], [b + 0.1 for b in before[:6]])],
                                    evalstats.paired)
    out["evalstats.holm"] = table([([],), ([0.01],), ([0.01, 0.04, 0.03, 0.2],), ([0.02, 0.02, 0.02],), ([1.0, 0.5],), ([0.001, 0.3, 0.012, 0.04, 0.9],)],
                                  evalstats.holm)
    out["evalstats.verdict"] = table(list(itertools.product((0.01, 0.0499, 0.05, 0.2), (-0.1, 0.0, 0.02, 0.1), (5, 6, 10), (False, True), (0.0, 0.05))),
                                     evalstats.verdict)
    out["evalstats.constants"] = [["SEED", evalstats.SEED], ["Z_POWER", evalstats.Z_POWER], ["MIN_SONGS", evalstats.MIN_SONGS]]
    out["scorecard.LOWER_BETTER"] = [[m] for m in sorted(scorecard.LOWER_BETTER)]
    out["scorecard.HEADLINE"] = [[area, sorted(metrics)] for area, metrics in sorted(scorecard.HEADLINE.items())]
    return out


# ---------- snapshot, digests, check ----------

def snapshot():
    with warnings.catch_warnings(), tempfile.TemporaryDirectory() as tmp:
        warnings.simplefilter("ignore")  # mir_eval and numpy warn on empty inputs: the result is what counts
        scratch = Path(tmp)
        out = {}
        for part in (snap_score_eval(), snap_chart_eval(scratch), snap_key_eval(scratch), snap_section_eval(), snap_loop_eval(),
                     snap_midi_eval(scratch), snap_results(scratch), snap_evalstats()):
            out.update(part)
    return json.loads(canonical(out))  # tuples as lists, keys as JSON has them: the same as read back


def short(x, limit=300):
    text = canonical(x)
    return text if len(text) <= limit else text[:limit] + "…"


def check(before, after):
    """Print per function 'same' or the cases that differ; returns the number of functions that differ."""
    bad = 0
    width = max(map(len, set(before) | set(after)))
    for name in sorted(set(before) | set(after)):
        if name not in before or name not in after:
            print(f"  {name:<{width}}  only {'now' if name in after else 'before'}")
            bad += 1
            continue
        old, new = before[name], after[name]
        if old == new:
            print(f"  {name:<{width}}  same ({len(old)} cases)")
            continue
        bad += 1
        diff = [(o, n) for o, n in zip(old, new) if o != n]
        print(f"  {name:<{width}}  " + (f"{len(old)} cases before, {len(new)} now" if len(old) != len(new) else
                                        f"{len(diff)} of {len(old)} cases differ"))
        for o, n in diff[:SHOW]:
            if o[0] != n[0]:
                print(f"      input changed: {short(o[0])} -> {short(n[0])}")
            else:
                print(f"      input   {short(o[0])}\n      before  {short(o[1])}\n      now     {short(n[1])}")
    return bad


def digests(snap):
    """{function: [number of cases, hash of the cases]}: small enough to commit."""
    return {name: [len(cases), hashlib.sha256(canonical(cases).encode("utf-8")).hexdigest()[:16]]
            for name, cases in sorted(snap.items())}


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def write(snap, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as f:
        f.write(canonical(snap).encode("utf-8"))


def check_digests(snap):
    """Compare with the committed digests; where they differ, show the cases if the snapshot behind them
    was kept here (out/, written by the last check that agreed). Returns the number of functions that differ."""
    committed = json.loads(DIGESTS.read_text(encoding="utf-8"))
    now = digests(snap)
    differ = sorted(name for name in set(committed) | set(now) if committed.get(name) != now.get(name))
    if not differ:
        if not ACCEPTED.exists() or ACCEPTED.stat().st_mtime < DIGESTS.stat().st_mtime:
            write(snap, ACCEPTED)
        return 0
    kept = read(ACCEPTED) if ACCEPTED.exists() else None
    if kept is not None and digests(kept) == committed:
        check({name: kept[name] for name in differ if name in kept}, {name: snap[name] for name in differ if name in snap})
    else:
        width = max(map(len, differ))
        for name in differ:
            before, after = committed.get(name), now.get(name)
            print(f"  {name:<{width}}  " + ("new" if before is None else "gone" if after is None else
                                             f"differs ({before[0]} cases before, {after[0]} now)"))
        print(f"The cases behind the committed digests are not in {ACCEPTED.relative_to(ROOT)}: to see which cases "
              "differ, run --check once on the unchanged code (it keeps them), then again on the change.")
    return len(differ)


def show(snap, name):
    """Print each case of the function `name` (or of every function whose name starts with it)."""
    names = [n for n in sorted(snap) if n == name] or [n for n in sorted(snap) if n.startswith(name)]
    if not names:
        sys.exit(f"no function {name!r}; there are: " + ", ".join(sorted(snap)))
    for n in names:
        print(f"{n}  ({len(snap[n])} cases)")
        for case in snap[n]:
            print(f"  input   {canonical(case[0])}\n  output  {canonical(case[1])}" if len(case) == 2 else f"  {canonical(case)}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="compare the current code with the committed digests (the default)")
    mode.add_argument("--accept", action="store_true", help="make the current behaviour the committed digests")
    mode.add_argument("--show", metavar="NAME", help="print a function's cases now (score_eval.change_scores, or a prefix: score_eval)")
    args = ap.parse_args()
    start = time.perf_counter()
    snap = snapshot()
    total = f"{sum(map(len, snap.values()))} cases in {len(snap)} functions, {time.perf_counter() - start:.1f} s"
    if args.show:
        show(snap, args.show)
        return
    if args.accept:
        old = json.loads(DIGESTS.read_text(encoding="utf-8")) if DIGESTS.exists() else {}
        new = digests(snap)
        for name in sorted(set(old) | set(new)):
            if old.get(name) != new.get(name):
                print(f"  {name}: " + ("new" if name not in old else "gone" if name not in new else "changed"))
        rows = ",\n".join(f"{json.dumps(name)}: {json.dumps(value)}" for name, value in new.items())  # a line a function
        DIGESTS.write_text("{\n" + rows + "\n}\n", encoding="utf-8", newline="\n")
        write(snap, ACCEPTED)
        print(f"accepted: {total} -> {DIGESTS.relative_to(ROOT)}")
        return
    if not DIGESTS.exists():
        sys.exit(f"no {DIGESTS.relative_to(ROOT)}: write it with --accept")
    bad = check_digests(snap)
    print(f"same as the committed digests ({total})" if bad == 0 else f"{bad} function(s) differ ({total})")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
