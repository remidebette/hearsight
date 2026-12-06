"""A placed score (timed.mid, scripts/timed_score.py) measured against what the recording itself says: the notes
keys mode logged on it (live_piano.py --log: capture.json) and its chroma. For the score placer: pins measured by
script instead of by ear, and two checks before the first listen.

Keys mode's log is noisy on a band mix but its onsets are sharp on a piano: where the placement and the log
disagree, the log is the better clock for a free-tempo piano, and a pin (hints.json "pins": [score from, to,
recording from, to, why]) moves the placed notes onto it.

  stroke_pins   each stroke of the placement (notes placed together) in the recording spans gets the median
                time of its notes' nearest logged onsets of the same pitch class (within LOG_REACH), less the
                song's usual log delay (the median offset of the logged onsets within BIAS_REACH of every placed
                note). A stroke with fewer than half its notes logged is skipped. Each stroke's own reading is
                noisy (a run's notes find each other's onsets), so the offsets are a median over 2*half + 1
                strokes (half 0: stroke by stroke, where strokes are sparse). Consecutive strokes, in order on
                both sides, become pins: the notes between move linearly.
  bar_pins      for an arpeggio keys mode misreads (stroke pins made from its misreadings rush it): one track's
                strokes (a left hand's bass notes on the downbeats) each get the nearest logged onset of their
                lowest note's pitch class below BASS_BELOW, within BAR_REACH, less LOG_LAG. Consecutive strokes
                become pins, so everything between keeps the score's even spacing.
  log_offsets   per window of the recording: how many placed onsets have a logged onset of their pitch class
                within OFFSET_REACH, and the median offset (log - placed). A drift or a catch-up shows as the
                offset leaving its usual value; check it before listening.
  shift_fits    a score's pitch-class counts against the recording's mean chroma at each transposition: as
                written (0) against the best (best_shift). It caught a score written a tone high and a tab that
                fits no key of its record.

Limits: both pin kinds pair the score's notes with the placement's by their order in time (sorted onsets, or one
track's strokes), as timed.mid keeps every note once and moves strokes in order; a placement whose notes changed
order pairs wrong, and the lengths must agree. The pins are printed, not written: they go into hints.json by hand,
then timed_score.py places again.
"""

import json
import math
import os
from collections.abc import Sequence

import mido
import numpy as np

from hearsight.pitch import pc

Note = tuple[float, int]          # (onset s, MIDI pitch)
Span = tuple[float, float]        # recording from, to (s)
Pin = list[float | str]           # [score from, to, recording from, to, why]

LOG_REACH = 0.45     # s: how far a stroke's notes look for their logged onsets
BIAS_REACH = 0.08    # s: the logged onsets that say the song's usual log delay
SMOOTH = 2           # strokes each side whose offsets make a stroke's (2: a 5-stroke median)
BAR_REACH = 0.3      # s: how far a bar's stroke looks for its logged bass note
BASS_BELOW = 60      # MIDI: a logged bass note is below middle C
LOG_LAG = 0.007      # s: a logged bass onset reads this late
OFFSET_REACH = 0.5   # s: how far log_offsets looks for a placed onset's logged one


def logged(capture: str | os.PathLike[str]) -> list[Note]:
    """The onsets of a log (capture.json, live_piano.py --log): [(s, MIDI pitch)] as logged."""
    with open(capture, encoding="utf-8") as f:
        events = json.load(f)["events"]
    return [(float(e["time"]), int(e["pitch"])) for e in events if e["kind"] == "on"]


def midi_onsets(path: str | os.PathLike[str], digits: int | None = 4) -> list[Note]:
    """A MIDI's pitched onsets [(s, pitch)] in time order, through its tempo changes (any track's), rounded to
    `digits` decimals (None: as counted): the drums (channel 10) left out."""
    mid = mido.MidiFile(path)
    out, t, tempo = [], 0.0, 500000
    for msg in mido.merge_tracks(mid.tracks):
        t += mido.tick2second(msg.time, mid.ticks_per_beat, tempo)
        if msg.type == "set_tempo":
            tempo = msg.tempo
        if msg.type == "note_on" and msg.velocity > 0 and msg.channel != 9:
            out.append((t if digits is None else round(t, digits), int(msg.note)))
    return sorted(out)


def track_strokes(path: str | os.PathLike[str], track: str) -> list[Note]:
    """The strokes of the track named `track`: [(s, its lowest pitch)] for each tick where it strikes, through the
    tempo changes of the first track (a type 1 MIDI's tempo track)."""
    mid = mido.MidiFile(path)
    tempos, tick = [], 0
    for msg in mid.tracks[0]:
        tick += msg.time
        if msg.type == "set_tempo":
            tempos.append((tick, msg.tempo))

    def sec(at: int) -> float:
        s, last, tempo = 0.0, 0, 500000
        for t, value in tempos:
            if t >= at:
                break
            s += mido.tick2second(t - last, mid.ticks_per_beat, tempo)
            last, tempo = t, value
        return float(s + mido.tick2second(at - last, mid.ticks_per_beat, tempo))
    for tr in mid.tracks:
        if tr.name == track:
            struck: dict[int, list[int]] = {}
            tick = 0
            for msg in tr:
                tick += msg.time
                if msg.type == "note_on" and msg.velocity > 0:
                    struck.setdefault(tick, []).append(int(msg.note))
            return [(sec(k), min(v)) for k, v in sorted(struck.items())]
    raise ValueError(f"no track named {track!r}")


def _nearest(times: np.ndarray, classes: np.ndarray, t: float, pitch_class: int, reach: float) -> float | None:
    """The nearest logged onset of this pitch class within `reach` of t, as an offset from t; None if there is none."""
    c = np.where((classes == pitch_class) & (abs(times - t) < reach))[0]
    return float(times[c[np.argmin(abs(times[c] - t))]] - t) if len(c) else None


def stroke_pins(ref: Sequence[Note], placed: Sequence[Note], log: Sequence[Note], spans: Sequence[Span], why: str,
                half: int = SMOOTH) -> tuple[list[Pin], float]:
    """Pins from the logged notes, stroke by stroke: ref, the score's onsets (midi_onsets of reference.mid, less
    nothing: the same notes as placed), placed the placement's (of timed.mid), log the logged onsets, spans the
    recording spans to pin; half: strokes each side in the median of offsets. -> (pins, the log delay in s)."""
    if len(ref) != len(placed):
        raise ValueError(f"the score has {len(ref)} notes, the placement {len(placed)}")
    times = np.array([t for t, _ in log], float)
    classes = np.array([pc(p) for _, p in log], int)
    offsets = [o for t, p in placed if (o := _nearest(times, classes, t, pc(p), BIAS_REACH)) is not None]
    if not offsets:
        raise ValueError("no logged onset near any placed note")
    bias = float(np.median(offsets))
    strokes: dict[float, list[Note]] = {}
    for (s, _), (t, p) in zip(ref, placed):
        strokes.setdefault(round(t, 3), []).append((s, p))
    pins: list[Pin] = []
    for a, b in spans:
        measured = []
        for t in sorted(strokes):
            if not a <= t <= b:
                continue
            found = [_nearest(times, classes, t, pc(p), LOG_REACH) for _, p in strokes[t]]
            got = [x for x in found if x is not None]
            if len(got) * 2 < len(found):
                continue
            measured.append((min(s for s, _ in strokes[t]), t, float(np.median(got)) - bias))
        own = [m[2] for m in measured]
        smooth = [float(np.median(own[max(0, i - half):i + half + 1])) for i in range(len(own))]
        at = [(s, round(t + x, 3)) for (s, t, _), x in zip(measured, smooth)]
        pins += [[s0, s1, r0, r1, why] for (s0, r0), (s1, r1) in zip(at, at[1:]) if s1 > s0 and r1 > r0]
    return pins, bias


def bar_pins(ref: Sequence[Note], placed: Sequence[Note], log: Sequence[Note], spans: Sequence[Span],
             why: str) -> tuple[list[Pin], list[tuple[float, float, float]]]:
    """Pins bar by bar from one track's strokes: ref and placed its strokes (track_strokes) in reference.mid and in
    timed.mid, log the logged onsets, spans the recording spans to pin. -> (pins, [(score s, logged s, placed s)]
    of each stroke measured)."""
    if len(ref) != len(placed):
        raise ValueError(f"the score's track has {len(ref)} strokes, the placement's {len(placed)}")
    measured = []
    for (s, p), (t, _) in zip(ref, placed):
        if not any(a <= t <= b for a, b in spans):
            continue
        near = [lt for lt, lp in log if pc(lp) == pc(p) and lp < BASS_BELOW and abs(lt - t) < BAR_REACH]
        if near:
            measured.append((round(s, 4), round(min(near, key=lambda x: abs(x - t)) - LOG_LAG, 3), round(t, 3)))
    pins: list[Pin] = [[s0, s1, r0, r1, why] for (s0, r0, _), (s1, r1, _) in zip(measured, measured[1:])]
    return pins, measured


def log_offsets(placed: Sequence[Note], log: Sequence[Note], window: float = 5.0, start: float = 0.0,
                end: float = math.inf) -> list[tuple[float, int, float, float | None]]:
    """The placement against the log, per window of `window` s from 0 (the onsets placed from start to end only):
    [(window start s, placed onsets, share with a logged onset of their pitch class within OFFSET_REACH, median
    offset log - placed in s or None)]."""
    times = np.array([t for t, _ in log], float)
    classes = np.array([pc(p) for _, p in log], int)
    rows: dict[int, list[float | None]] = {}
    for t, p in placed:
        if start <= t <= end:
            rows.setdefault(int(t // window), []).append(_nearest(times, classes, t, pc(p), OFFSET_REACH))
    out = []
    for k in sorted(rows):
        got = [x for x in rows[k] if x is not None]
        out.append((k * window, len(rows[k]), len(got) / len(rows[k]), float(np.median(got)) if got else None))
    return out


def shift_fits(counts: Sequence[float], chroma: Sequence[float]) -> list[float]:
    """How well a score's pitch-class counts fit a recording's mean chroma (both from C up) moved up by each number
    of steps of the clock: the correlation, for 0 (as written) up to one step short of the octave."""
    h, c = np.asarray(counts, float), np.asarray(chroma, float)
    return [float(np.corrcoef(np.roll(h, k), c)[0, 1]) for k in range(len(h))]


def best_shift(fits: Sequence[float]) -> tuple[int, float]:
    """The transposition that fits best, as the nearer way round (up to half the clock up, else down), and its fit."""
    best = int(np.argmax(fits))
    return (best if best <= len(fits) // 2 else best - len(fits)), float(fits[best])
