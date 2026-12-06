"""Likely placement problems in a song's placed score, found before listening, so the user hears only the spans
flagged. Each suspect is named with a term of docs/listening_terms.md, the words the user hears them in.

A listening file plays the recording left and timed.mid right (scripts/timed_score.py). The scan reads the same
two, with the score (reference.mid, less the tracks hints.json drops), timed.json and the recording's attacks
(timed_score.attacks: 7 octave bands and the hi-hats, 10 ms frames, in spreads over each band). Each detector,
with its strength (higher = surer):

  scrambled run / snapped note  The score's notes and timed.mid's are paired per track (by name) and per pitch, in
      the order the map puts them (timed.json's stretches, or the placement's own beats where the aligned candidate
      won), so sections the record plays in another order pair right. A repeat's copies (hints "repeats") are taken out
      first; a track whose counts still differ (copies made by hints "form", a track renamed since) is skipped and said. Strokes are notes within STROKE in the score. Two
      strokes in a row the map keeps in one stretch are stacked when the score has them APART or more and they are
      placed under STACKED apart, or in the other order. Stacked pairs of one track within RUN_GAP of each other
      make a span: RUN_PAIRS or more is a scrambled run. Fewer is a snapped note only when on one attack (under
      SNAP_GAP) and written SNAP_APART or more apart; the same lone pair at one place of the 2-bar loop is one
      suspect with its repeats listed. A pair a motif stacks alike in six repeats or more (within MOTIF_SPREAD:
      timed_score.keep_motif moved them together) is the record's own figure, measured on all its repeats: left
      out, and said. Strength: the stacked pairs' count (a lone pair's repeats). Tracks hints "written" keeps on
      the map can't scramble: they are scanned as a clean control. Limits: a run written faster than APART isn't
      checked; a note snapped 60 ms off without stacking isn't seen here.
  seam bump / catch-up  timed.mid's beat lengths (its tempo map: a beat each, the offset from the score's beats
      being the one that lands the most score notes on placed ones) over the score's at the same beat, so the
      score's own tempo changes don't count. A beat whose ratio departs from the median of the BUMP_SPAN beats on
      each side by over BUMP, or over BUMP_NOISE times the song's usual departure (a rubato piano's beats are
      uneven all through), is off. Off beats within 4 beats of each other make one event: off both ways (fast then
      slow) or for under CATCH_BEATS beats, a seam bump; one way for CATCH_BEATS or more, a catch-up. A beat HOLD
      times its neighbours with HOLD_S s or more without a placed onset, over a record louder than HOLD_DB, is a
      missing section instead (the map waits, silent, while the record plays). Strength: the largest departure
      over the limit. Beats outside the placed stretches (a cut the path jumps) aren't read; songs placed on the
      drum line (timed.json source "drums") are straight by construction and skipped. Limit: a placement a whole
      beat off with even beats has no uneven beat to find.
  part lag  Each pitched track's own-pitch onsets: the rise of the CQT at the note's semitone and the octave above
      (8 ms frames), each semitone in spreads over its own song-long rise, averaged over the track's notes around
      their placed onsets (within LAG_REACH); the peak of that mean curve, less LAG_BIAS (the lag of parts heard
      right), is the lag (positive: the record plays the part later than placed) and its height in spreads of the
      curve its confidence. Windows of LAG_WINDOW s, every half window, LAG_NOTES notes or more; those of
      WINDOW_SURE or more whose peak isn't at the search's edge count. The track's lag is their median (with three
      or more; else the whole song's curve). Beyond PART_LAG, with LAG_STEADY of the windows beyond half of it the
      same way: a part lag all through. A window off the track's own lag by over LOCAL_LAG, with the next one off
      the same way: a part lag there. Strength: the lag over its threshold. The term covers a push too (the
      record ahead): the evidence has the "leads" value that would fix it. Limits: a part buried in the mix has a
      flat curve (no window counts); a pad's slow rise reads late.
  drift  In the same windows, the whole mix's best shift of the placed pitched notes against the attacks (the
      attack fit of timed_score, -DRIFT_REACH..DRIFT_REACH s in 10 ms steps). DRIFT_RUN windows in a row with the
      best shift over DRIFT the same way, each better than none by DRIFT_GAIN, are a drift. A hi-hat grid makes a
      whole 16th look nearly as good as 0: the second-best shift and its fit are in the evidence. Strength: the
      median shift over DRIFT. Limit: a whole beat off reads as on time.
  early / late start, short / long ending, missing section  The record's sound start (timed_score.sound_start)
      against the first placed note (pitched or drums: a drum intro on both is no late start); the record's last
      sound (above END_DB of its peak) against the end of the last placed note. Over EDGE s apart: flagged.
      Notes placed after the recording's end are bars no stretch places: counted in the ending's evidence.
      timed.json "gaps" (spans of the recording the score lacks) are each a missing section. Strength: the
      difference over EDGE, a gap's length over 6 s.
  detuned record  librosa's estimate_tuning on the capture, over DETUNE semitone; a "tuning" entry in labels.json
      makes it handled (strength 0). Strength: the tuning over DETUNE.
  octave slip / phantom part  Per pitched track, the share of its placed notes present (timed_score.present: the
      spectrum peaks at the pitch) an octave up and down, each against the share at the written pitch on the same
      notes: those whose two pitches are OCTAVE_LOW or higher (present's 0.2 s window can't tell semitones apart
      lower down), OCTAVE_NOTES or more. An octave off present on OCTAVE_MARGIN more of them, and 1.5 times as
      many: an octave slip. Present on under PHANTOM at every octave: a phantom part, weak (strength under 1: a
      part buried in the mix looks the same). Strength: the margin over OCTAVE_MARGIN. Limits: basses aren't
      tested; a part written an octave too high still shows at its written pitch (the 2nd harmonic).
  entry slip  A pitched stroke after ENTRY_GAP s or more with no placed note (any track) is an entry. Its attack
      is the strongest within ENTRY_REACH in the octave bands of its pitches (timed_score.attacks, ATTACK_LAG
      taken off; librosa's onsets read about 40 ms late against these bands), or within ENTRY_FAR when none
      reaches ENTRY_MIN spreads near (a stroke heard a third of a second early). Over ENTRY_OFF from it: flagged.
      Strength: the distance over ENTRY_OFF, times the attack's height over 2 * ENTRY_MIN when lower.

Every suspect goes to <private>/out/listen_scan/<label or "latest">.md (per song, by strength), and with --record LABEL to
<private>/results/suspects.jsonl, one JSON line each: run, date, song, term, from, to (recording s), track, strength,
evidence, detector ("name vN"), version (first 10 hex of the sha1 of the timed MIDI, reference.mid and hints.json
read) and midi (the scanned file, from the song folder). A backup scanned with --midi reads the backups of the
same date beside it in old/ (timed.before_X.json, hints.before_X.json, reference.before_X.mid) where they exist.
The costly arrays of a recording (attack bands, CQT, tuning) are kept in <private>/out/listen_scan/cache/, keyed on the
capture's size and time.

What the user hears of a flagged span goes back with `verdict`, one JSON line appended to
<private>/results/verdicts.jsonl. --control plants known mistakes in a copy of a song's timed.mid (a run squeezed
onto one time, a part moved 80 ms for 30 s, four beats 12 % fast then four 12 % slow, an entry moved 60 ms) and
counts those found and the new suspects that match none.

Usage:
  uv run scripts/listen_scan.py                                   every song with a timed.mid
  uv run scripts/listen_scan.py my_song other_song --record scan-20261118
  uv run scripts/listen_scan.py my_song --midi old/timed.before_20261118.mid
  uv run scripts/listen_scan.py --control my_song other_song
  uv run scripts/listen_scan.py verdict my_song "scrambled run" 2:33 2:41 --track "Synth" --verdict confirmed --said "the solo piles up"
  uv run scripts/listen_scan.py verdict my_song "seam bump" 38 42 --verdict "false alarm" --said "fine" --suspect scan-20261118
"""

import argparse
import datetime
import hashlib
import json
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import librosa
import mido
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import timed_score as ts  # noqa: E402
from hearsight import paths, reference, songs  # noqa: E402

OUT = paths.OUT / "listen_scan"
SUSPECTS = paths.RESULTS / "suspects.jsonl"
VERDICTS = paths.RESULTS / "verdicts.jsonl"
WORKERS = 4

STROKE, APART, STACKED = 0.015, 0.040, 0.030    # s: one stroke; a score gap that should stay heard; placed closer is stacked
RUN_GAP, RUN_PAIRS = 4.0, 3                      # s between stacked pairs of one span; pairs that make a scrambled run
SNAP_GAP, SNAP_APART = 0.015, 0.080              # s: a lone pair counts on one attack, written this far apart
MOTIF_SPREAD = 0.010                             # s: a motif's repeats stacked alike
BUMP, BUMP_SPAN, CATCH_BEATS = 0.08, 8, 4        # beat ratio off its neighbours' median; beats each side; a catch-up's length
BUMP_NOISE = 4.0                                 # a song's usual unevenness (spreads of its departures) a beat must pass
HOLD, HOLD_S, HOLD_DB = 2.0, 3.0, -30.0          # a beat this many times its neighbours, this long, empty, over a record this loud
SEAM_NEAR = 2.0                                  # s: a segment boundary this near is said
LAG_HOP = 128                                    # CQT hop at ts.SR: 8 ms
LAG_REACH = 0.15                                 # s each side of a placed onset
LAG_BIAS = 0.008                                 # s: the lag of parts heard right (+5 to +14 ms on four songs)
PART_LAG, LAG_SURE, LAG_STEADY = 0.050, 4.0, 0.6     # s; spreads of the mean curve; share of windows the same way
WINDOW_SURE = 3.0                                # spreads: a window's curve that says something
LAG_WINDOW, LAG_NOTES, LOCAL_LAG = 20.0, 12, 0.050   # s, notes a window needs, s off the track's own
DRIFT, DRIFT_REACH, DRIFT_RUN, DRIFT_GAIN = 0.050, 0.2, 3, 0.15   # s; s; windows in a row; attack fit over no shift
EDGE, END_DB = 1.5, -40.0                        # s; the record's last sound
DETUNE = 0.25                                    # semitone
OCTAVE_NOTES, OCTAVE_MARGIN, PHANTOM = 20, 0.15, 0.08
OCTAVE_LOW = 53                                  # MIDI: below, timed_score.present's 0.2 s window can't tell a semitone
ENTRY_GAP, ENTRY_REACH, ENTRY_OFF, ENTRY_MIN = 2.0, 0.15, 0.030, 1.0   # s, s, s, spreads
ENTRY_FAR = 0.4                                  # s: where no attack is within ENTRY_REACH

TERMS = ["early start", "late start", "drift", "catch-up", "seam bump", "section swap", "missing section", "short ending",
         "long ending", "part lag", "part push", "grid slip", "wobbly ostinato", "swing", "entry slip",
         "snapped note", "scrambled run", "rolled chord", "held over", "octave slip", "phantom part", "missing part", "different figure",
         "wrong sound", "clipped notes", "detuned record"]
VERDICT_KINDS = ["confirmed", "false alarm", "fixed", "not fixed", "unsure"]


# ---------- what a scan reads ----------

def cached(song, y):
    """The recording's costly arrays, kept in <private>/out/listen_scan/cache/ keyed on the capture's size and time:
    attack bands (10 ms), each semitone's onset rise in spreads (8 ms, MIDI 24 up), the tuning."""
    wav = songs.folder(song) / "capture.wav"
    st = wav.stat()
    path = OUT / "cache" / f"{song}_{st.st_size}_{int(st.st_mtime)}.npz"
    if path.exists():
        with np.load(path) as z:
            return z["bands"], z["rise"].astype(np.float32), float(z["tuning"])
    bands = ts.attacks(y)
    c = np.abs(librosa.cqt(y, sr=ts.SR, hop_length=LAG_HOP, fmin=librosa.midi_to_hz(24), n_bins=84, bins_per_octave=12, filter_scale=0.6))
    log = np.log1p(30 * c / max(c.max(), 1e-9))
    rise = np.pad(np.maximum(log[:, 2:] - log[:, :-2], 0), ((0, 0), (1, 1)))
    rise = (rise - np.median(rise, axis=1, keepdims=True)) / (rise.std(axis=1, keepdims=True) + 1e-9)
    tuning = float(librosa.estimate_tuning(y=y, sr=ts.SR))
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, bands=bands.astype(np.float32), rise=rise.astype(np.float16), tuning=tuning)
    return bands, rise, tuning


def sha(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()[:10] if path and path.exists() else None


def beside(midi, folder, name):
    """The file of the same backup as `midi` (old/timed.before_X.mid -> old/<stem>.before_X.<ext>), else the song's own."""
    stem, ext = name.split(".")
    if midi.parent.name == "old" and ".before_" in midi.name:
        tag = midi.name.split(".before_")[1].rsplit(".", 1)[0]
        other = midi.parent / f"{stem}.before_{tag}.{ext}"
        if other.exists():
            return other
    return folder / name


def score_beats(path):
    """The score's beat times and bar starts, as reference.load counts them (time signatures of the MIDI, else 4/4)."""
    _, _, tmap, sigs, last, _ = reference.read_midi(path)
    ticks, pos, _ = reference.beat_grid(tmap, sigs, max(last, 1))
    beats = np.array([tmap(t) for t in ticks])
    return beats, beats[pos == 0]


def tempo_clock(path):
    """(ticks per beat, [tick], [s]) at each tempo change of a MIDI: seconds and ticks are linear between them."""
    mid = mido.MidiFile(path)
    ev = sorted((sum(m.time for m in tr[:i + 1]), m.tempo) for tr in mid.tracks for i, m in enumerate(tr) if m.type == "set_tempo")
    ev = ev if ev and ev[0][0] == 0 else [(0, 500000)] + ev
    ticks, secs = [ev[0][0]], [0.0]
    for (t0, v0), (t1, _) in zip(ev, ev[1:]):
        ticks.append(t1)
        secs.append(secs[-1] + (t1 - t0) * v0 / 1e6 / mid.ticks_per_beat)
    return mid.ticks_per_beat, np.array(ticks, float), np.array(secs), ev[-1][1]


def load(song, midi=None):
    """Everything a scan reads of one song, with `midi` (a path in the song's folder) as the placement."""
    folder = songs.folder(song)
    midi = (folder / midi) if midi else folder / "timed.mid"
    y, _ = librosa.load(folder / "capture.wav", sr=ts.SR, mono=True)
    bands, rise, tuning = cached(song, y)
    files = {k: beside(midi, folder, k) for k in ("timed.json", "hints.json", "reference.mid")}
    hints = json.loads(files["hints.json"].read_text(encoding="utf-8-sig")) if files["hints.json"].exists() else {}
    drops = hints.get("drop", [])
    gone = lambda name, a: any(x[0] == name and (len(x) < 4 or x[2] <= a < x[3]) for x in drops)   # as timed_score drops them
    labels = folder / "labels.json"
    beats, bars = score_beats(files["reference.mid"])
    return {"song": song, "folder": folder, "midi": midi, "y": y, "end": len(y) / ts.SR, "bands": bands, "rise": rise,
            "tuning": tuning, "hints": hints, "cache": {},
            "timed": json.loads(files["timed.json"].read_text()) if files["timed.json"].exists() else {},
            "score": [t for t in ((n, p, [x for x in ns if not gone(n, x[0])]) for n, p, ns in ts.read_tracks(files["reference.mid"])) if t[2]],
            "beats": beats, "bars": bars,
            "labels": json.loads(labels.read_text(encoding="utf-8")) if labels.exists() else {},
            "version": {"timed.mid": sha(midi), "reference.mid": sha(files["reference.mid"]), "hints.json": sha(files["hints.json"])},
            "files": {k: v.relative_to(folder).as_posix() for k, v in files.items() if v.exists()}}


def other(s, midi):
    """The same song with another placement: what was worked out from the first one is left behind."""
    return {k: v for k, v in s.items() if k not in ("placed", "pairs", "beat_map", "skipped", "motifs")} | {"midi": midi}


def placed(s):
    """timed.mid's tracks, read once per scan."""
    if "placed" not in s:
        s["placed"] = ts.read_tracks(s["midi"])
    return s["placed"]


def by_name(tracks):
    out = {}
    for name, _, notes in tracks:
        out.setdefault(name, []).extend(notes)
    return {k: sorted(v) for k, v in out.items()}


def suspect(term, a, b, track, strength, evidence, detector, why):
    return {"term": term, "from": round(float(a), 2), "to": round(float(b), 2), "track": track, "strength": round(float(strength), 2),
            "evidence": evidence, "detector": detector, "why": why}


def beat_map(s):
    """(recording time of each MIDI beat of the placement, the MIDI beat of score beat 0): timed.mid's beats are
    the score's, after a lead-in of whole bars, so the offset is the one that puts the most score notes within
    80 ms of a placed note of their pitch."""
    if "beat_map" in s:
        return s["beat_map"]
    ppq, ticks, secs, last = tempo_clock(s["midi"])
    n = int(ticks[-1] / ppq) + 400
    mt = np.interp(np.arange(n) * ppq, ticks, secs, right=np.nan)
    tail = np.isnan(mt)
    mt[tail] = secs[-1] + (np.arange(n)[tail] * ppq - ticks[-1]) * last / 1e6 / ppq
    sb = s["beats"]
    sc = [(a, p) for name, _, ns in s["score"] if "drums" not in name for a, _, p, _ in ns]
    if not sc:
        s["beat_map"] = (mt, 0)
        return s["beat_map"]
    pl = np.sort([a + 1e4 * p for name, _, ns in placed(s) if "drums" not in name for a, _, p, _ in ns])
    k = np.interp([a for a, _ in sc], sb, np.arange(len(sb)))
    pitch = 1e4 * np.array([p for _, p in sc])

    def hits(off):
        want = np.interp(k + off, np.arange(n), mt) + pitch
        i = np.clip(np.searchsorted(pl, want), 1, len(pl) - 1)
        return np.mean(np.minimum(np.abs(pl[i] - want), np.abs(pl[i - 1] - want)) < 0.08)
    off = max(range(-32, n - 1), key=hits)
    s["beat_map"] = (mt, off)
    return s["beat_map"]


def stretches(s):
    """timed.json's stretches (score s -> recording s), with the short bridges between them that timed_score.on_map
    places notes in; none for a placement the aligned candidate won (its map isn't in timed.json)."""
    if s["timed"].get("source") == "aligned":
        return []
    out = sorted(s["timed"].get("segments", []), key=lambda x: x["ren"][0])
    return out + [{"ren": [a["ren"][-1], b["ren"][0]], "rec": [a["rec"][-1], b["rec"][0]]} for a, b in zip(out, out[1:])
                  if 0 < b["ren"][0] - a["ren"][-1] <= ts.BRIDGE and 0 <= b["rec"][0] - a["rec"][-1] <= 2 * ts.BRIDGE]


def on_map(s, times):
    """Where the map puts score times: through timed.json's stretches, else the placement's beats (aligned); a time
    no stretch places goes after the end, in the score's order, as timed_score does."""
    found = stretches(s)
    if not found:
        mt, off = beat_map(s)
        return np.interp(np.interp(times, s["beats"], np.arange(len(s["beats"]))) + off, np.arange(len(mt)), mt)
    out = []
    for a in times:
        x = next((x for x in found if x["ren"][0] <= a < x["ren"][-1]), None)
        out.append(float(np.interp(a, x["ren"], x["rec"])) if x else s["end"] + 1000 + a)
    return np.array(out)


def pairs(s):
    """{track: (score onsets, the map's times for them, placed onsets)} by score time, each score note paired with
    a placed note of its pitch: per pitch, in the order the map puts them (sections the record plays in another
    order move with it). And {track: why skipped}."""
    if "pairs" in s:
        return s["pairs"]
    score, timed = by_name(s["score"]), by_name(placed(s))
    out, skipped = {}, {}
    for name, notes in score.items():
        if "drums" in name:
            continue
        mine = timed.get(name)
        for c in ts.repeat(notes, name, s["hints"].get("repeats", [])):    # a repeat's copies aren't the score's notes
            k = next((i for i, n in enumerate(mine or []) if n[2] == c[2] and abs(n[0] - c[0]) < 0.01), None)
            if k is not None:
                mine = mine[:k] + mine[k + 1:]
        if mine is None or len(mine) != len(notes):
            skipped[name] = "not in the placed MIDI" if mine is None else f"{len(notes)} notes in the score, {len(mine)} placed"
            continue
        want = on_map(s, [n[0] for n in notes])
        a, b = {}, {}
        for n, w in zip(notes, want):
            a.setdefault(n[2], []).append((w, n[0]))
        for n in mine:
            b.setdefault(n[2], []).append(n[0])
        if any(len(a[p]) != len(b.get(p, [])) for p in a):
            skipped[name] = "the pitches differ"
            continue
        got = sorted((x, w, y) for p in a for (w, x), y in zip(sorted(a[p]), sorted(b[p])))
        out[name] = tuple(np.array(c) for c in zip(*got))
    skipped.update({n: "not in the score" for n in timed if n not in score and "drums" not in n})
    s["pairs"] = (out, skipped)
    return s["pairs"]


# ---------- the detectors ----------

def scrambled(s):
    """Strokes the score keeps apart, placed stacked or out of order (see the docstring)."""
    found = []
    got, skipped = pairs(s)
    written = {x[0] for x in s["hints"].get("written", [])}
    for name, (sc, mp, pl) in got.items():
        starts = np.flatnonzero(np.r_[True, np.diff(sc) >= STROKE])
        cut = lambda x: np.array([x[i:j].mean() for i, j in zip(starts, np.r_[starts[1:], len(sc)])])
        ss, ms, ps = sc[starts], cut(mp), cut(pl)
        gs, gm, gp = np.diff(ss), np.diff(ms), np.diff(ps)
        # the map keeps the two in one stretch, about as far apart as written: not a section's last stroke and the next
        kept = (gs >= APART) & (gm >= gs / 2) & (gm <= 2 * gs + 0.1) & (np.maximum(ps[:-1], ps[1:]) < s["end"])
        bad = np.flatnonzero(kept & (gp < STACKED))     # reversed ones included
        # a motif's repeats moved together (timed_score.keep_motif: the median of six or more) stacked the same way
        # each time: the record's own tight figure, measured on all its repeats, not one stroke's search
        alike = {}
        for k in bad:
            alike.setdefault((ts.loop_place(ss[k], s["bars"]), ts.loop_place(ss[k + 1], s["bars"])), []).append(k)
        motif = {k for ks in alike.values() if len(ks) >= ts.MIN_REPEATS and np.ptp(gp[ks]) <= MOTIF_SPREAD for k in ks}
        if motif:
            s.setdefault("motifs", {})[name] = len(motif)
        bad = [k for k in bad if k not in motif]
        spans = []
        for k in bad:
            if spans and ps[k] - ps[spans[-1][-1] + 1] <= RUN_GAP:
                spans[-1].append(k)
            else:
                spans.append([k])
        lone = {}
        for ks in spans:
            n = len(ks)
            if n < RUN_PAIRS and not all(gp[k] < SNAP_GAP and gs[k] >= SNAP_APART for k in ks):
                continue
            place = ts.loop_place(ss[ks[0]], s["bars"])
            if n < RUN_PAIRS and place is not None:     # the same lone pair in repeats of the loop: one suspect, below
                lone.setdefault(place, []).append(ks)
                if len(lone[place]) > 1:
                    continue
            ev = {"pairs": n, "reversed": int(sum(gp[k] < 0 for k in ks)), "score_gap_min_ms": round(float(min(gs[k] for k in ks)) * 1000),
                  "placed_gap_min_ms": round(float(min(gp[k] for k in ks)) * 1000), "strokes": len(ss), "written": name in written}
            term = "scrambled run" if n >= RUN_PAIRS else "snapped note"
            both = np.r_[ps[ks], ps[np.array(ks) + 1]]
            found.append(suspect(term, both.min(), both.max(), name, n, ev, "stacked v1",
                                 f"{n} stroke pair(s) the score keeps {ev['score_gap_min_ms']} ms+ apart placed within {STACKED * 1000:.0f} ms or reversed"))
        for group in lone.values():
            if len(group) < 2:
                continue
            first = next(x for x in found if x["track"] == name and x["term"] == "snapped note" and abs(x["from"] - min(ps[group[0][0]], ps[group[0][0] + 1])) < 0.01)
            first["evidence"]["repeats"] = [round(float(ps[ks[0]]), 2) for ks in group]
            first["strength"] = float(len(group))
            first["why"] = f"one stroke stacked on the next at the same place of the loop in {len(group)} repeats (first here)"
    s["skipped"] = skipped
    return found


def beat_ratios(s):
    """(recording time of each score beat's start, timed.mid's beat length over the score's, the beat's score time)
    for the score's beats the placement's stretches hold, or None for a song on the drum line."""
    if s["timed"].get("source") == "drums":
        return None
    mt, off = beat_map(s)
    sb = s["beats"]
    k = np.arange(len(sb) - 1)
    m = k + off
    ok = (m >= 0) & (m + 1 < len(mt))
    k, m = k[ok], m[ok]
    joined = []     # the score spans a stretch places, bridges merged
    for x in sorted(stretches(s), key=lambda x: x["ren"][0]):
        if joined and x["ren"][0] - joined[-1][1] <= 1e-3:
            joined[-1][1] = max(joined[-1][1], x["ren"][-1])
        else:
            joined.append([x["ren"][0], x["ren"][-1]])
    inside = np.array([any(a - 1e-3 <= sb[i] and sb[i + 1] <= b + 1e-3 for a, b in joined) for i in k], bool) if joined else np.ones(len(k), bool)
    at = mt[m]
    ratio = (mt[m + 1] - mt[m]) / np.maximum(sb[k + 1] - sb[k], 1e-6)
    keep = inside & (at >= 0) & (mt[m + 1] <= s["end"])
    return at[keep], ratio[keep], sb[k][keep]


def seams(s):
    """Beats placed faster or slower than the beats around them (see the docstring)."""
    got = beat_ratios(s)
    if got is None:
        return []
    at, ratio, _ = got
    if len(at) < 2 * BUMP_SPAN:
        return []
    dep = np.array([ratio[i] / np.median(np.r_[ratio[max(i - BUMP_SPAN, 0):i], ratio[i + 1:i + 1 + BUMP_SPAN]]) - 1 for i in range(len(ratio))])
    noise = float(np.median(np.abs(dep)) * 1.48)
    limit = max(BUMP, BUMP_NOISE * noise)
    found = []
    # a beat held twice as long or more with no note in it: the map waits while the record plays something else
    onsets = np.sort([n[0] for _, _, ns in placed(s) for n in ns])
    ends = np.r_[at[1:], at[-1]]
    hop = int(ts.SR / ts.FPS)
    rms = librosa.feature.rms(y=s["y"], frame_length=2 * hop, hop_length=hop)[0]
    hole = set()
    for i in np.flatnonzero(dep >= HOLD - 1):
        inner = np.r_[at[i], onsets[(onsets > at[i]) & (onsets < ends[i])], ends[i]]
        j = int(np.argmax(np.diff(inner)))
        a, b = inner[j], inner[j + 1]
        if b - a >= HOLD_S:
            hole.add(i)
            loud = float(np.median(rms[int(a * ts.FPS):int(b * ts.FPS)]) / rms.max())
            if loud >= 10 ** (HOLD_DB / 20):
                found.append(suspect("missing section", a, b, None, (b - a) / ts.MIN_SEGMENT, {"beat_ratio": round(float(ratio[i]), 2), "record_db": round(20 * np.log10(loud), 1)},
                                     "beats v2", f"the MIDI waits {b - a:.1f} s, silent, inside one beat while the record plays"))
    for r0, r1 in ((x[2], x[3]) for x in s["hints"].get("repeats", [])):   # a beat mostly a repeat's copies: timed.mid's beats
        for i in range(len(at)):                                            # are the score's, the copies sit inside one
            if min(ends[i], r1) - max(at[i], r0) > 0.5 * (ends[i] - at[i]):
                hole.add(i)
    bad = np.array([i for i in np.flatnonzero(np.abs(dep) > limit) if i not in hole], int)
    events = []
    for i in bad:
        if events and i - events[-1][-1] <= 4:
            events[-1].append(i)
        else:
            events.append([i])
    bounds = [x["rec"][0] for x in stretches(s)] + [x["rec"][-1] for x in stretches(s)]
    for ev in events:
        signs = {int(np.sign(dep[i])) for i in ev}
        long_one = len(signs) == 1 and ev[-1] - ev[0] + 1 >= CATCH_BEATS and len(ev) >= CATCH_BEATS - 1
        term = "catch-up" if long_one else "seam bump"
        a, b = at[ev[0]], at[min(ev[-1] + 1, len(at) - 1)]
        near = min((abs(x - (a + b) / 2) for x in bounds), default=None)
        peak = float(np.max(np.abs(dep[ev])))
        e = {"beats_off": len(ev), "departures": [round(float(dep[i]), 3) for i in ev], "limit": round(limit, 3),
             "seam_s": round(near, 1) if near is not None and near <= SEAM_NEAR else None}
        how = "fast then slow" if len(signs) > 1 and dep[ev[0]] < 0 else "slow then fast" if len(signs) > 1 else "fast" if dep[ev[0]] < 0 else "slow"
        found.append(suspect(term, a, b, None, peak / limit, e, "beats v2",
                             f"{len(ev)} beat(s) {how}, up to {peak:.0%} off the beats around"
                             + (f", a seam {near:.1f} s away" if e["seam_s"] is not None else "")))
    return found


def lag_curve(s, notes):
    """The mean own-pitch rise around the notes' placed onsets -> (lag s, confidence in spreads of the curve)."""
    rise, fps = s["rise"], ts.SR / LAG_HOP
    r = int(LAG_REACH * fps)
    acc, n = np.zeros(2 * r + 1), 0
    for a, _, p, _ in notes:
        i, q = int(round(a * fps)), p - 24
        if not 0 <= q < rise.shape[0] or i - r < 0 or i + r + 1 > rise.shape[1]:
            continue
        acc += rise[q, i - r:i + r + 1] + (rise[q + 12, i - r:i + r + 1] if q + 12 < rise.shape[0] else 0)
        n += 1
    if n == 0:
        return 0.0, 0.0
    curve = acc / n
    k = int(np.argmax(curve))
    frac = 0.0
    if 0 < k < len(curve) - 1:
        den = curve[k - 1] - 2 * curve[k] + curve[k + 1]
        frac = 0.5 * (curve[k - 1] - curve[k + 1]) / den if den < 0 else 0.0
    mid = np.median(curve)
    spread = max(np.median(np.abs(curve - mid)) * 1.48, 1e-6)
    return (k + frac - r) / fps - LAG_BIAS, float((curve[k] - mid) / spread)


def windows(lo, hi):
    return [(a, a + LAG_WINDOW) for a in np.arange(lo, max(hi - LAG_WINDOW / 2, lo + 1e-6), LAG_WINDOW / 2)]


def part_lags(s):
    """A part played behind or ahead of its placed notes, all through or in a stretch (see the docstring)."""
    found = []
    edge = LAG_REACH - 2 * LAG_HOP / ts.SR
    for name, notes in by_name(placed(s)).items():
        if "drums" in name:
            continue
        notes = [n for n in notes if n[0] < s["end"]]
        if len(notes) < LAG_NOTES:
            continue
        lag, sure = lag_curve(s, notes)
        wins = []
        for a, b in windows(notes[0][0], notes[-1][0]):
            mine = [n for n in notes if a <= n[0] < b]
            if len(mine) >= LAG_NOTES:
                wins.append((a, b, *lag_curve(s, mine), len(mine)))
        good = [w for w in wins if w[3] >= WINDOW_SURE and abs(w[2] + LAG_BIAS) < edge]     # a peak at the search's edge is no peak
        if len(good) >= 3:     # the windows' median: a part heard right in a few windows can win the song-long curve
            lag = float(np.median([w[2] for w in good]))
        same = np.mean([np.sign(w[2]) == np.sign(lag) and abs(w[2]) > PART_LAG / 2 for w in good]) if good else 0.0
        if abs(lag) > PART_LAG and (sure >= LAG_SURE or len(good) >= 3) and same >= LAG_STEADY:
            ev = {"lag_ms": round(lag * 1000), "confidence": round(sure, 1), "windows_same_way": round(float(same), 2),
                  "windows": len(good), "notes": len(notes), "lead": round(lag, 3)}
            found.append(suspect("part lag", notes[0][0], notes[-1][1], name, abs(lag) / PART_LAG, ev, "pitch lag v1",
                                 f"the record plays it {abs(lag) * 1000:.0f} ms {'later' if lag > 0 else 'earlier'} all through (lead {lag:+.3f})"))
            continue
        off = [(w, w[2] - lag) for w in good if abs(w[2] - lag) > LOCAL_LAG]
        runs = []
        for w, d in off:     # windows half a window apart, departing the same way
            if runs and w[0] - runs[-1][-1][0][0] <= LAG_WINDOW / 2 + 1e-6 and np.sign(d) == np.sign(runs[-1][-1][1]):
                runs[-1].append((w, d))
            else:
                runs.append([(w, d)])
        for run in (r for r in runs if len(r) >= 2):
            d = float(np.median([x for _, x in run]))
            ev = {"lag_ms": round((lag + d) * 1000), "track_lag_ms": round(lag * 1000), "confidence": [round(w[3], 1) for w, _ in run],
                  "notes": [w[4] for w, _ in run], "lead": round(d, 3)}
            found.append(suspect("part lag", run[0][0][0], run[-1][0][1], name, abs(d) / LOCAL_LAG, ev, "pitch lag v1",
                                 f"{abs(d) * 1000:.0f} ms {'later' if d > 0 else 'earlier'} on the record than the part's own lag, over {len(run)} windows"))
    return found


def shifts(s, notes):
    """Attack fit of the notes moved by each shift -> {shift s: fit}."""
    out = {}
    for ms in range(-int(DRIFT_REACH * 1000), int(DRIFT_REACH * 1000) + 1, 10):
        moved = [(a + ms / 1000, b + ms / 1000, p, v) for a, b, p, v in notes]
        out[ms / 1000] = ts.attack_fit([("x", 0, moved)], [[True] * len(moved)], s["bands"], 1e9)
    return out


def drift(s):
    """Windows of the whole mix best fitting the attacks a steady shift away (see the docstring)."""
    notes = sorted(n for name, _, ns in placed(s) if "drums" not in name for n in ns if n[0] < s["end"])
    if len(notes) < LAG_NOTES:
        return []
    rows = []
    for a, b in windows(notes[0][0], notes[-1][0]):
        mine = [n for n in notes if a <= n[0] < b]
        if len(mine) < LAG_NOTES:
            continue
        f = shifts(s, mine)
        best = max(f, key=f.get)
        peaks = [x for x in f if x != best and abs(x - best) >= 0.04 and f[x] >= f.get(round(x - 0.01, 2), -1e9) and f[x] >= f.get(round(x + 0.01, 2), -1e9)]
        second = max(peaks, key=f.get) if peaks else None
        rows.append((a, b, best, f[best], f[0.0], second, f[second] if second is not None else None))
    found, run = [], []
    for row in rows + [None]:
        ok = row is not None and abs(row[2]) > DRIFT and row[3] - row[4] >= DRIFT_GAIN and (not run or np.sign(row[2]) == np.sign(run[-1][2]))
        if ok:
            run.append(row)
            continue
        if len(run) >= DRIFT_RUN:
            med = float(np.median([r[2] for r in run]))
            ev = {"shifts_ms": [round(r[2] * 1000) for r in run], "fit": [round(r[3], 2) for r in run], "fit_at_0": [round(r[4], 2) for r in run],
                  "second_ms": [None if r[5] is None else round(r[5] * 1000) for r in run], "second_fit": [None if r[6] is None else round(r[6], 2) for r in run]}
            found.append(suspect("drift", run[0][0], run[-1][1], None, abs(med) / DRIFT, ev, "mix shift v1",
                                 f"the MIDI sits {abs(med) * 1000:.0f} ms {'early' if med > 0 else 'late'} on the record's attacks over {len(run)} windows"))
        run = [row] if row is not None and abs(row[2]) > DRIFT and row[3] - row[4] >= DRIFT_GAIN else []
    return found


def edges(s):
    """The start and the end against the record's, and the spans the score lacks (see the docstring)."""
    y, found = s["y"], []
    start = ts.sound_start(y) / ts.FPS
    hop = int(ts.SR / ts.FPS)
    rms = librosa.feature.rms(y=y, frame_length=2 * hop, hop_length=hop)[0]
    loud = np.flatnonzero(rms > rms.max() * 10 ** (END_DB / 20))
    last = (loud[-1] + 1) / ts.FPS if len(loud) else s["end"]
    notes = [(name, n) for name, _, ns in placed(s) for n in ns]
    inside = [(name, n) for name, n in notes if n[0] < s["end"]]
    if not inside:
        return []
    first = min(n[0] for _, n in inside)
    first_pitched = min((n[0] for name, n in inside if "drums" not in name), default=None)
    ev = {"sound_start": round(start, 2), "first_note": round(first, 2), "first_pitched": None if first_pitched is None else round(first_pitched, 2)}
    if first < start - EDGE:
        found.append(suspect("early start", first, start, None, (start - first) / EDGE, ev, "edges v1", f"the MIDI starts {start - first:.1f} s before the record's sound"))
    elif first > start + EDGE:
        found.append(suspect("late start", start, first, None, (first - start) / EDGE, ev, "edges v1", f"the MIDI starts {first - start:.1f} s after the record's sound"))
    stop = max(min(n[1], s["end"]) for _, n in inside)
    after = sum(n[0] >= s["end"] for _, n in notes)
    ev = {"last_sound": round(last, 2), "last_note_end": round(stop, 2), "notes_after_the_end": after}
    if stop < last - EDGE:
        found.append(suspect("short ending", stop, last, None, (last - stop) / EDGE, ev, "edges v1",
                             f"the MIDI stops {last - stop:.1f} s before the record" + (f"; {after} notes no stretch places" if after else "")))
    elif stop > last + EDGE:
        found.append(suspect("long ending", last, stop, None, (stop - last) / EDGE, ev, "edges v1", f"the MIDI plays on {stop - last:.1f} s after the record"))
    for a, b in s["timed"].get("gaps", []):
        found.append(suspect("missing section", a, b, None, (b - a) / ts.MIN_SEGMENT, {"gap_s": round(b - a, 1)}, "gaps v1",
                             f"{b - a:.0f} s of the record the score lacks (timed.json gaps)"))
    return found


def detuned(s):
    t = s["tuning"]
    if abs(t) <= DETUNE:
        return []
    handled = "tuning" in s["labels"]
    return [suspect("detuned record", 0, s["end"], None, 0.0 if handled else abs(t) / DETUNE,
                    {"tuning": round(t, 3), "handled": handled}, "tuning v1",
                    f"tuned {t:+.2f} semitone" + (" (labels.json has a tuning: handled)" if handled else ""))]


def octaves(s):
    """Parts present an octave off, or at no octave (see the docstring)."""
    found = []
    for name, notes in by_name(placed(s)).items():
        notes = [n for n in notes if n[0] < s["end"] - 0.3]
        if "drums" in name or len(notes) < OCTAVE_NOTES:
            continue
        there = {(n[0], n[2] + k): ts.present(s["y"], n[0], n[2] + k, s["cache"]) for n in notes for k in (-12, 0, 12) if n[2] + min(k, 0) >= OCTAVE_LOW}
        share, on = {}, {}
        for k in (-12, 12):     # each octave against the written pitch on the same notes, both high enough to tell
            mine = [n for n in notes if n[2] + min(k, 0) >= OCTAVE_LOW]
            if len(mine) >= OCTAVE_NOTES:
                share[k] = float(np.mean([there[(a, p + k)] for a, _, p, _ in mine]))
                on[k] = float(np.mean([there[(a, p)] for a, _, p, _ in mine]))
        if not share:
            continue
        best = max(share, key=lambda k: share[k] - on[k])
        ev = {"present": {str(k): round(v, 2) for k, v in share.items()}, "as_written": {str(k): round(v, 2) for k, v in on.items()}, "notes": len(notes),
              "tested": {str(k): sum(n[2] + min(k, 0) >= OCTAVE_LOW for n in notes) for k in share}}
        if share[best] >= on[best] + OCTAVE_MARGIN and share[best] >= 1.5 * on[best]:
            found.append(suspect("octave slip", notes[0][0], notes[-1][1], name, (share[best] - on[best]) / OCTAVE_MARGIN, ev, "octave v1",
                                 f"present on {share[best]:.0%} of its notes an octave {'up' if best > 0 else 'down'}, {on[best]:.0%} as written"))
        elif max(list(share.values()) + list(on.values())) < PHANTOM:
            top = max(list(share.values()) + list(on.values()))
            found.append(suspect("phantom part", notes[0][0], notes[-1][1], name, 0.5 * (1 - top / PHANTOM), ev, "octave v1",
                                 f"present on {top:.0%} of its notes or fewer at every octave (or buried in the mix)"))
    return found


def strokes_after_silence(s, tracks):
    """[(time, gap before it, pitches)] of the pitched strokes after ENTRY_GAP s or more with no placed note."""
    notes = sorted((n[0], n[2], "drums" in name) for name, _, ns in tracks for n in ns if n[0] < s["end"])
    out, prev = [], -1e9
    for i, (a, p, drum) in enumerate(notes):
        gap, prev = a - prev, max(prev, a)
        if gap >= ENTRY_GAP and not drum:
            out.append((a, gap, [q for b, q, d in notes[i:i + 40] if b - a < STROKE and not d]))
    return out


def entry_attack(s, a, pitches):
    """(the attack's time from the stroke s, its height in spreads, the reach looked in s) in the octave bands of the
    stroke's pitches, or None at the recording's edges."""
    bands, fine = s["bands"], 100
    t = int(round(a * fine))
    which = sorted({min(max((q - 21) // 12, 0), 6) for q in pitches})
    got = None
    for r in (int(ENTRY_REACH * fine), int(ENTRY_FAR * fine)):     # no attack near: look further, as a stroke a third of a second off was
        if t - r < 0 or t + r + 1 > bands.shape[1]:
            break
        line = bands[which, t - r:t + r + 1].mean(axis=0)
        k = int(np.argmax(line))
        got = ((k - r) / fine - ts.ATTACK_LAG, float(line[k]), r / fine)
        if line[k] >= ENTRY_MIN:
            break
    return got


def entries(s):
    """The first stroke after a silence, against the attack beside it (see the docstring)."""
    found = []
    for a, gap, pitches in strokes_after_silence(s, placed(s)):
        got = entry_attack(s, a, pitches)
        if got is None:
            continue
        d, height, reach = got
        if abs(d) > ENTRY_OFF and height >= ENTRY_MIN:
            ev = {"move_ms": round(d * 1000), "attack": round(height, 2), "reach_ms": round(reach * 1000), "at_edge": abs(abs(d + ts.ATTACK_LAG) - reach) < 0.005,
                  "silence_s": round(min(gap, 99.0), 1), "pitches": len(pitches)}
            found.append(suspect("entry slip", a + min(d, 0), a + max(d, 0) + 0.2, None, abs(d) / ENTRY_OFF * min(1.0, height / (2 * ENTRY_MIN)), ev, "entry v1",
                                 f"the first stroke after {min(gap, 99):.0f} s of silence is {abs(d) * 1000:.0f} ms {'early' if d > 0 else 'late'}"
                                 f" (its attack {'at the search edge, maybe further' if ev['at_edge'] else 'beside it'})"))
    return found


DETECTORS = [scrambled, seams, part_lags, drift, edges, detuned, octaves, entries]


def scan(s):
    """All the detectors on one loaded song -> suspects, sorted by strength, with the song's fields."""
    out = []
    for f in DETECTORS:
        out += f(s)
    for x in out:
        x.update({"song": s["song"], "version": s["version"], "midi": s["midi"].relative_to(s["folder"]).as_posix() if s["midi"].is_relative_to(s["folder"]) else s["midi"].name})
        if s.get("skipped") and x["term"] in ("scrambled run", "snapped note"):
            x["evidence"]["tracks_skipped"] = s["skipped"]
    return sorted(out, key=lambda x: -x["strength"])


def notes(s):
    """What the scan left out, by track, for the report."""
    out = {k: f"not paired: {v}" for k, v in s.get("skipped", {}).items()}
    out.update({k: f"{v} stacked pairs of a motif's repeats left out" for k, v in s.get("motifs", {}).items()})
    return out


def scan_song(job):
    song, midi = job
    s = load(song, midi)
    return song, scan(s), notes(s)


# ---------- the planted mistakes ----------

def rebuild(s, tracks, path, tempo_scale=None):
    """A copy of the scanned MIDI with these tracks (seconds through its own tempo map), its tempo events kept;
    tempo_scale {tempo event index: factor} changes some beats' lengths, the notes in them moving with them."""
    ppq, ticks, secs, last = tempo_clock(s["midi"])
    rate = ppq * 1e6 / last

    def tick(t):
        return int(round(np.interp(t, secs, ticks) if t <= secs[-1] else ticks[-1] + (t - secs[-1]) * rate))
    old = mido.MidiFile(s["midi"])
    head = mido.MidiTrack([m.copy() for m in old.tracks[0] if m.is_meta and m.type in ("set_tempo", "time_signature", "end_of_track")])
    if tempo_scale:
        k = -1
        for m in head:
            if m.type == "set_tempo":
                k += 1
                if k in tempo_scale:
                    m.tempo = int(m.tempo * tempo_scale[k])
    mid = mido.MidiFile(ticks_per_beat=ppq)
    mid.tracks.append(head)
    ts.add_notes(mid, [(n[:-len(" drums")] if n.endswith(" drums") and p is None else n, p, ns) for n, p, ns in tracks], tick)
    mid.save(path)


def same(a, b, slack=1.0):
    return a["term"] == b["term"] and a["track"] == b["track"] and a["from"] - slack <= b["to"] and b["from"] - slack <= a["to"]


def plant(s, base):
    """Four known mistakes in a copy of the song's placement (see the docstring) -> (tracks, tempo_scale, plants)."""
    rng = np.random.default_rng(sum(map(ord, s["song"])))
    tracks = [(n, p, list(ns)) for n, p, ns in placed(s)]
    end = s["end"]
    got, _ = pairs(s)
    written = {x[0] for x in s["hints"].get("written", [])}
    taken, plants = [], []
    short = [x for x in base if x["to"] - x["from"] < 30]     # a suspect over the whole song leaves room
    free = lambda a, b: all(b + 10 < x or a - 10 > y for x, y in taken) and all(not (x["from"] - 3 <= b and a <= x["to"] + 3) for x in short)

    # a busy track's run of strokes squeezed onto one time
    busy = sorted(((len(np.unique(np.round(sc / STROKE))), name) for name, (sc, _, _) in got.items() if name not in written), reverse=True)
    for _, name in busy:
        t = next(i for i, x in enumerate(tracks) if x[0] == name)
        notes = sorted(tracks[t][2])
        on = np.array([n[0] for n in notes])
        starts = np.flatnonzero(np.r_[True, np.diff(on) >= STROKE])
        cand = [i for i in range(len(starts) - 9) if on[starts[i]] > 10 and on[starts[i + 8]] < end - 10 and on[starts[i + 8]] - on[starts[i]] < 4.0
                and np.all(np.diff(on[starts[i:i + 9]]) >= APART) and free(on[starts[i]], on[starts[i + 8]])]
        if cand:
            i = cand[rng.integers(len(cand))]
            at = on[starts[i]]
            members = range(starts[i], starts[i + 8])
            for j in members:
                a, b, p, v = notes[j]
                notes[j] = (at, max(b, at + 0.05), p, v)
            tracks[t] = (name, tracks[t][1], notes)
            taken.append((at, on[starts[i + 8]]))
            plants.append({"term": "scrambled run", "track": name, "from": round(at, 2), "to": round(float(on[starts[i + 8]]), 2), "what": "8 strokes on one time"})
            break

    # a pitched track moved 80 ms for 30 s
    for name, _, ns in sorted(tracks, key=lambda x: -len(x[2])):
        if "drums" in name or any(x["track"] == name for x in plants):
            continue
        on = np.array(sorted(n[0] for n in ns))
        cand = [a for a in np.arange(20, end - 50, 5.0) if np.sum((on >= a) & (on < a + 30)) >= 3 * LAG_NOTES and free(a, a + 30)]
        if cand:
            a = float(cand[rng.integers(len(cand))])
            t = next(i for i, x in enumerate(tracks) if x[0] == name)
            tracks[t] = (name, tracks[t][1], [(x + 0.08, y + 0.08, p, v) if a <= x < a + 30 else (x, y, p, v) for x, y, p, v in tracks[t][2]])
            taken.append((a, a + 30))
            plants.append({"term": "part lag", "track": name, "from": round(a, 2), "to": round(a + 30, 2), "what": "80 ms late for 30 s"})
            break

    # four beats 12 % fast, then four 12 % slow
    scale = None
    got_beats = beat_ratios(s)
    if got_beats is not None:
        ppq, ticks, secs, _ = tempo_clock(s["midi"])
        each = np.flatnonzero(np.diff(ticks) == ppq)
        cand = [k for k in each[::4] if k + 9 < len(ticks) and 20 < secs[k] < end - 20 and all(ticks[k + j + 1] - ticks[k + j] == ppq for j in range(8))
                and free(secs[k], secs[k + 8]) and any(abs(x - secs[k]) < 0.5 for x in got_beats[0])]
        if cand:
            k = int(cand[rng.integers(len(cand))])
            scale = {k + j: 0.88 if j < 4 else 1.12 for j in range(8)}
            taken.append((secs[k], secs[k + 8]))
            plants.append({"term": "seam bump", "track": None, "from": round(float(secs[k]), 2), "to": round(float(secs[k + 8]), 2), "what": "4 beats 12% fast, 4 slow"})

    # the first stroke after a silence, one the scan finds on its attack, moved 60 ms
    cand = []
    for a, _, pitches in strokes_after_silence(s, tracks):
        got = entry_attack(s, a, pitches)
        if 5 < a < end - 5 and all(b + 10 < a or a + 10 < c for b, c in taken) and got and abs(got[0]) <= ENTRY_OFF and got[1] >= 2 * ENTRY_MIN:
            cand.append(a)
    if cand:
        a = cand[rng.integers(len(cand))]
        tracks = [(n, p, [(x + 0.06, y + 0.06, q, v) if abs(x - a) < STROKE else (x, y, q, v) for x, y, q, v in ns]) for n, p, ns in tracks]
        plants.append({"term": "entry slip", "track": None, "from": round(a, 2), "to": round(a + 0.06, 2), "what": "entry 60 ms late"})
    return tracks, scale, plants


def control(song):
    """The song's placement as it is, then with planted mistakes -> (song, plants with what found them, new false
    alarms, baseline suspects)."""
    s = load(song)
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "copy.mid"
        rebuild(s, placed(s), copy)
        base = scan(other(s, copy))
        tracks, scale, plants = plant(s, base)
        planted = Path(tmp) / "planted.mid"
        rebuild(s, tracks, planted, scale)
        got = scan(other(s, planted))
    accept = {"seam bump": ("seam bump", "catch-up"), "scrambled run": ("scrambled run",), "part lag": ("part lag",), "entry slip": ("entry slip",)}
    used = set()
    for p in plants:
        hit = [i for i, x in enumerate(got) if x["term"] in accept[p["term"]] and (p["track"] is None or x["track"] == p["track"])
               and x["from"] - 2 <= p["to"] and p["from"] - 2 <= x["to"]]
        p["found"] = [f"{got[i]['term']} {got[i]['from']:.1f}-{got[i]['to']:.1f} ({got[i]['strength']})" for i in hit]
        used |= set(hit)
    new = [x for i, x in enumerate(got) if i not in used and not any(same(x, b) for b in base)]
    return song, plants, new, base


# ---------- output ----------

def clock(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def report(results, label, extra=""):
    lines = [f"# Listening scan: {label}", "", f"{datetime.date.today()}. Suspects by strength (higher = surer); times in the recording.", ""]
    if extra:
        lines += [extra, ""]
    for song, found, left in results:
        lines += [f"## {song}", ""]
        if left:
            lines += ["Left out: " + "; ".join(f"{k} ({v})" for k, v in left.items()), ""]
        if not found:
            lines += ["No suspect.", ""]
            continue
        lines += ["| strength | term | from | to | track | why |", "|---:|---|---|---|---|---|"]
        lines += [f"| {x['strength']:.1f} | {x['term']} | {clock(x['from'])} | {clock(x['to'])} | {x['track'] or ''} | {x['why']} |" for x in found]
        lines.append("")
    path = OUT / f"{label}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def record(results, label):
    today = str(datetime.date.today())
    SUSPECTS.parent.mkdir(parents=True, exist_ok=True)
    with SUSPECTS.open("a", encoding="utf-8") as f:
        for song, found, _ in results:
            for x in found:
                row = {"run": label, "date": today, "song": song, "term": x["term"], "from": x["from"], "to": x["to"], "track": x["track"],
                       "strength": x["strength"], "evidence": x["evidence"], "detector": x["detector"], "version": x["version"], "midi": x["midi"]}
                f.write(json.dumps(row, ensure_ascii=False) + "\n")


def seconds(text):
    m, _, s = text.rpartition(":")
    return round(float(m or 0) * 60 + float(s), 2)


def verdict(argv):
    ap = argparse.ArgumentParser(prog="listen_scan.py verdict")
    ap.add_argument("song")
    ap.add_argument("term")
    ap.add_argument("start", metavar="FROM", help="m:ss or seconds")
    ap.add_argument("stop", metavar="TO", help="m:ss or seconds")
    ap.add_argument("--track")
    ap.add_argument("--verdict", required=True, choices=VERDICT_KINDS)
    ap.add_argument("--said", required=True, help="what the user said, in their words")
    ap.add_argument("--fix", default="")
    ap.add_argument("--suspect", metavar="RUN", help="the scan run that flagged it")
    a = ap.parse_args(argv)
    term = {"hiccup": "seam bump", "blurp": "seam bump"}.get(a.term.lower(), a.term.lower())
    if term not in TERMS:
        raise SystemExit(f"{a.term}: not a term of docs/listening_terms.md ({', '.join(TERMS)})")
    if songs.folder(a.song) is None:
        raise SystemExit(f"{a.song}: no such song folder")
    row = {"date": str(datetime.date.today()), "song": a.song, "term": term, "from": seconds(a.start), "to": seconds(a.stop), "track": a.track,
           "source": "scan" if a.suspect else "user", "suspect": a.suspect, "verdict": a.verdict, "said": a.said, "fix": a.fix, "files": [], "run": None}
    with VERDICTS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps(row, ensure_ascii=False))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["verdict"]:
        return verdict(sys.argv[2:])
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*")
    ap.add_argument("--midi", help="another placement of one song (a backup in old/), from its folder")
    ap.add_argument("--record", metavar="LABEL", help="append the suspects to the private folder's results/suspects.jsonl under this run label")
    ap.add_argument("--control", action="store_true", help="plant known mistakes in a copy and count those found")
    ap.add_argument("--workers", type=int, default=WORKERS)
    args = ap.parse_args()
    every = songs.need()   # without the private songs: one line, and out
    names = args.songs or [d.name for d in every if (d / "timed.mid").exists() and (d / "capture.wav").exists()]
    if args.midi and len(names) != 1:
        raise SystemExit("--midi takes one song")
    workers = max(1, min(args.workers, WORKERS))
    if args.control:
        rows = []
        with ProcessPoolExecutor(workers) as pool:
            for song, plants, new, base in pool.map(control, names):
                found = sum(bool(p["found"]) for p in plants)
                print(f"{song:<26}found {found}/{len(plants)} planted, {len(new)} new suspect(s), {len(base)} before", flush=True)
                for p in plants:
                    print(f"    {p['what']:<26}{p['track'] or '':<20}{clock(p['from'])}-{clock(p['to'])}  {'; '.join(p['found']) or 'MISSED'}", flush=True)
                for x in new:
                    print(f"    new: {x['term']} {clock(x['from'])}-{clock(x['to'])} {x['track'] or ''} ({x['strength']}) {x['why']}", flush=True)
                rows.append((song, plants, new))
        lines = ["# Listening scan: planted mistakes", "", "| song | planted | found | new suspects |", "|---|---:|---:|---:|"]
        lines += [f"| {song} | {len(p)} | {sum(bool(x['found']) for x in p)} | {len(n)} |" for song, p, n in rows]
        for song, p, n in rows:
            lines += ["", f"## {song}", ""] + [f"- {x['what']}, {x['track'] or 'all'}, {clock(x['from'])}-{clock(x['to'])}: {'; '.join(x['found']) or 'missed'}" for x in p]
            lines += [f"- new: {x['term']} {clock(x['from'])}-{clock(x['to'])} {x['track'] or ''}: {x['why']}" for x in n]
        (OUT / "control.md").parent.mkdir(parents=True, exist_ok=True)
        (OUT / "control.md").write_text("\n".join(lines), encoding="utf-8")
        print(OUT / "control.md")
        return
    run(names, args.midi, args.record, workers)


def run(names, midi=None, label=None, workers=WORKERS):
    """Scan the songs, print and report their suspects (and record them under `label`); timed_score calls this
    after placing, so each new placement comes with its spans to hear first."""
    results = []
    with ProcessPoolExecutor(workers) as pool:
        for song, found, left in pool.map(scan_song, [(n, midi) for n in names]):
            counts = {}
            for x in found:
                counts[x["term"]] = counts.get(x["term"], 0) + 1
            print(f"{song:<26}{len(found):3d} suspect(s)  " + "  ".join(f"{k} {v}" for k, v in sorted(counts.items())), flush=True)
            for x in found:
                print(f"    {x['strength']:5.1f}  {x['term']:<15}{clock(x['from'])}-{clock(x['to'])}  {x['track'] or '':<18}{x['why']}", flush=True)
            results.append((song, found, left))
    print(report(results, label or "latest", f"Placement scanned: {midi}" if midi else ""))
    if label:
        record(results, label)
        print(f"{sum(len(f) for _, f, _ in results)} suspects appended to {SUSPECTS}")


if __name__ == "__main__":
    main()
