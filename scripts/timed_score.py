"""A song's reference MIDI with its timing taken from the recording: every note exactly once, only its
times changed, in a MIDI that carries the recording's tempo. And what the two don't share.

Why: scores are often written for their pitches, with a loose idea of when things fall. This is test
data, not inference: nothing here reaches the live tools, and no note model is used, so a score can't
end up shaped by what is being scored against it. The reference MIDI, rendered to audio
(scripts/score_eval.py --rendered), is aligned with the recording, sound against sound:
  1. chroma at 10 frames/s, with the score stretched by one tempo factor (the best of a grid);
  2. a path through recording against score (`best_path`), always forward so no note is used twice,
     which can run on, wait or skip a frame (tempo drifting), jump forward to a bar start (the record
     cuts a section) or leave the score (the record plays something the score lacks). It starts where the
     recording's sound starts. A song whose sections come in another order than the score's, which no
     forward path can follow, has them written down in hints.json, from listening; so does a stretch
     the path can't follow (a loop it waits on, a part the chroma misses), marked "straight": one tempo;
     or "pinned": a straight stretch whose ends were measured (a bass note's onset where soft strings give
     the attack steps nothing to hold), kept exactly as written after steps 3 and 4;
  3. the path, smoothed, is sharpened on the attacks (`refine`): each few seconds of the two onset
     strengths slide against each other, so drums and strums set the time to about 10 ms. In a loop those
     slides can land a little off, by up to 160 ms where the listening check heard it;
  4. the map is then settled beat by beat (`steady`): each beat's attacks are matched, and a path through
     the beats pays for leaving the tempo of the beats around it, so a slide can't pull a few beats away;
  5. the existing placement (aligned.mid, scripts/align_score.py) is the other candidate: of the two, the
     one whose notes land on more attacks of their own octave bands is kept (`attack_fit`), with no
     note model and whatever a scorer would say. A placement refined on a free-tempo piano wins here;
  6. each stroke then gets its own time (`place_notes`): notes struck together in a part keep together
     and look for their attack in the octave bands of their pitches, within NEAR of the map's time.
     A part that keeps to a motif moves by its repeats instead (`keep_motif`), so it stays regular.
     A part whose strokes come closer than the search tells apart (grace notes into a held note, a fast run)
     keeps the score's spacing on the map, named in hints.json ("written": [[track name, why]]): searched
     one by one, a run's notes each took the nearest attack and came out scrambled (a "scrambled run":
     notes of a fast solo or arpeggio heard stacked on one another or out of order; the other words for what a
     listening file gets wrong, and their fixes: docs/listening_terms.md).
     Whether a note is there at all is a separate test (`present`): the spectrum peaks at its pitch.
     An attack of one pitch alone can't be found in a dense mix: real and invented notes read the same;
  7. a part heard ahead of or behind the drums all through moves by a measured lead (`lead`, hints.json
     "leads"): keys pushing the beat by a tenth of a second, which the per-stroke search misses in a mix;
  8. strokes heard placed wrong are pinned by ear in hints.json (`pin`), last: a chord whose attack
     shows above its own octaves, or a roll the record spreads wider than the score writes.
A track the record doesn't play (a copy of another the score keeps for reading, written an octave off; a part
heard absent) is left out by name (hints.json "drop": [[track name, why]]) before any of this; with a score span
([track, why, score from, to]) only its notes struck there (a solo's last bars the record doesn't play).
A block the record plays once more than the score (a third time through a loop the score writes twice) is played
again on the record's span (hints.json "repeats": [[score from, to, recording from, to, why(, track)]], `repeat`):
copies, like the form's below, so the MIDI doesn't fall silent there.
A record played to a click needs none of steps 1-6 (`on_drums`): its drum beats are one straight line, and the
score's beats go on it (hints.json "drums": [recording time of the score's first beat, seconds a beat, why],
measured with Beat This! on the whole recording and the notes' attacks at their pitch classes, then heard). The
map's slow drift through a long song and the strokes' search in a dense mix are then left out; leads and pins
still apply. Its bars can follow the record's form (hints.json "form": [[from bar, to bar], ...], 1-based, in the
order the record plays them): a bar the record plays again gets copies of its notes (a loop repeated past the
score's written ending), on the drums but without leads or pins.
timed.mid holds exactly the score's notes, but for dropped tracks and copies: pitches, velocities and tracks unchanged, each once. Its
beats are the score's beats and its tempo changes beat by beat to follow the recording, so a DAW
shows the bars on the music. Notes of bars no stretch places have nowhere to go: they stay, in order,
after the end of the recording, and timed.json says so. Drums follow the map, then kicks, snares and hats move
by their place in the loop (`settle_drums`): placed hit by hit they scored no better, and a wide search
pulled one kick onto the next.
timed.json: "source" (timed, aligned or drums), "segments" (recording and score times of each stretch; a
stretch of copies holds score times a stretch before it already has, and the first is the score's beat),
"gaps" (recording spans the score lacks), "unused" (score bars not placed), "factor", "covered"
(share of the recording's sound placed), "fit" (mean match of the placed frames, in spreads above the
song's typical frame pair), "placed" (share of the notes placed), "heard" (share of the placed
pitched notes present), "moved_ms" (median stroke move), "attacks" (attack_fit of each candidate), "copies"
(notes the form plays again).
timed_notes.json: [[on, pitch, placed, present]] for the pitched notes, in timed.mid's times.
--listen writes <private>/out/listen/<song>.mp3 to judge by ear: the recording on the left, timed.mid on the right,
played on the study page's recorded instruments (scripts/sampled_render.py); --aligned plays aligned.mid
instead, as the scorers place it. Like the recordings it stays local.
--control checks the path where the answer is known: a rendered song is cut, moved in tempo, given a
stretch of another song and noise, and the map is compared with the true one. --control-notes checks
the notes: the rendered audio is the recording, the score's notes are put off time (swing and jitter),
a tenth of them are added that the audio doesn't have, and they must come back or be refused.
After placing, scripts/listen_scan.py reads each new timed.mid for the problems a listening file shows (seam bumps,
scrambled runs, entry slips...) and lists the spans to hear first in <private>/out/listen_scan/latest.md.
Status: a song's timed.mid becomes the scorers' reference only once heard right against the recording,
song by song, as <private>/songs/<song>/trust.json says (scripts/score_eval.py), with the spans heard off left out.
"unused" means little in a loop: the path can skip any repeat of it. A solo over chords the score
already has looks like those chords: it is not found here.
--pins-from-log and --bar-pins measure hints.json "pins" on keys mode's log of the recording (capture.json) instead
of by ear, from the song's current timed.mid, and print them as JSON to put in hints.json, then place again
(hearsight/placement.py): stroke by stroke for a free-tempo piano (--half 0 where strokes are sparse, else a 5-stroke
median), or bar by bar on one track's downbeats where keys mode misreads an arpeggio. Nothing is written.
Two checks before the first listen, printed only: --log-offsets, the placed notes against the logged ones per
window (a drift or a catch-up shows as the offset leaving its usual value), and --key-check, the score's pitch
classes against the recording's chroma at each transposition (a score written a tone off, a tab that fits no key
of its record), with the recording's tuning.

Usage:
  uv run scripts/timed_score.py [my_song ...]
  uv run scripts/timed_score.py --control [my_song ...]
  uv run scripts/timed_score.py --control-notes [my_song ...]
  uv run scripts/timed_score.py --listen my_song
  uv run scripts/timed_score.py --listen --aligned my_song
  uv run scripts/timed_score.py --listen --program 38 my_song      (every pitched part on a synth bass)
  uv run scripts/timed_score.py --listen --program 6 --transpose 24 --span 0 8 my_song   (harpsichord, the intro two octaves up)
  uv run scripts/timed_score.py --listen --program 6 --ring 0.6 my_song   (each note rings at least 0.6 s)
  uv run scripts/timed_score.py --listen --track-program "Piano 2=4" my_song   (that track on an electric piano)
  uv run scripts/timed_score.py my_song --pins-from-log 60-75 --why "heard: the piano slows into the chorus"
  uv run scripts/timed_score.py my_song --pins-from-log 10-20 40-52 --half 0 --why "..."   (stroke by stroke)
  uv run scripts/timed_score.py my_song --bar-pins "Piano LH" 60-75 --why "..."   (on the left hand's strokes)
  uv run scripts/timed_score.py my_song --log-offsets [--window 5] [--span 60 120]
  uv run scripts/timed_score.py --key-check my_song [other_song ...]
"""

import argparse
import json
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import librosa
import mido
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import score_eval  # noqa: E402
from align_score import SR, FPS, active_span, audio_chroma  # noqa: E402
from hearsight import paths, placement, reference, songs  # noqa: E402
from hearsight.pitch import pc  # noqa: E402

RENDERED = paths.OUT / "reference_render"
FACTORS = np.arange(0.76, 1.3, 0.02)     # recording time over score time
TEMPO_SLACK = 0.03    # of the stretch: a labelled tempo is known to about this
OUTSIDES = (0.05, 0.25)    # weak chroma (rap, dense mixes) needs the low one, a score missing whole parts the high one
STEP, JUMP, LEAVE, OUTSIDE = 0.6, 80.0, 30.0, 0.05   # costs in spreads of the frame match; OUTSIDE earned per frame off the score
MIN_SEGMENT = 6.0     # s: a shorter stretch is the path passing through
HINT_MARGIN = 4.0     # s: a hint's recording times are rough, by ear
BRIDGE = 1.5          # s of score: a gap between two stretches this short is the path's cut end, bridged
ONSET_HOP = 160       # 100 frames/s
SLIDE = 0.3           # s, how far `refine` looks
WINDOW = 4.0          # s
REACH = 0.25          # s, how far `steady` looks from the refined map
TEMPO_SPAN = 16       # beats each side that say the local tempo
STEADY = 200.0        # cost per s² of a beat's length off the local tempo, against a 0-1 attack match
NEAR = 0.12          # s: how far a stroke looks for its attack
DRIFT = 0.8           # spreads a far attack gives up against a near one, at NEAR
ATTACK_MIN = 1.0      # spreads: below, no attack was found and the stroke stays on the map
ATTACK_LAG = 0.012    # s: a rise reads this late (median on rendered songs, --control-notes)
PIN_SLACK = 0.03      # s: a pin's score span takes the notes of a chord written a hair apart
DRUMS = (({35, 36}, (0, 1)), ({38, 40}, (3, 4, 5)), ({42, 44, 46}, (7,)))    # kick, snare, hi-hat (General MIDI), the bands they strike
HAT_HZ = 5000         # the hi-hats' band: above the octave bands
LOOP_BARS, MIN_REPEATS = 2, 6    # a place in 2 bars, seen this many times
MOTIF_NOTES = 6       # `keep_motif`: notes per place in the loop of a part that keeps to a motif
SLOT_REACH, SLOT_MIN = 0.09, 0.02    # s: swing moves a hit this far; further is the hit beside it, less is noise
TONE_N, TONE_PAD, TONE_OVER = int(0.2 * SR), 16384, 1.5
TONE_EDGES = np.searchsorted(np.fft.rfftfreq(TONE_PAD, 1 / SR), librosa.midi_to_hz(np.arange(20, 111) - 0.5))


def match(rec, ren):
    """Frame against frame, in spreads above the typical pair of this song."""
    s = rec.T @ ren
    mid = np.median(s)
    return (s - mid) / max(np.median(np.abs(s - mid)) * 1.48, 1e-6)


def best_path(z, starts, opening=0, outside=OUTSIDE):
    """z: recording frames x score frames; starts: score frames a jump may land on. Always forward. A start
    after score frame `opening` costs a jump: a song seldom opens in the middle of its score. outside: earned
    per frame off the score. -> (total, [(recording frame, score frame or -1 off the score)])."""
    n, m = z.shape
    frames = np.arange(m)
    d = np.full(m, -1e9)
    d[starts] = z[0, starts] - JUMP * (starts > opening)
    off = np.full(m, -1e9)
    off[0] = 0.0
    back = np.zeros((n, m), np.int32)        # the score frame before; -1 - k: it came from off the score at k
    left = np.zeros((n, m), bool)            # off the score: just left it here
    for i in range(1, n):
        leaving = d - LEAVE
        left[i] = leaving > off + outside
        new_off = np.maximum(off + outside, leaving)
        one, two, stay = np.r_[-1e9, d[:-1]], np.r_[-1e9, -1e9, d[:-2]] - STEP, d - STEP
        run = np.maximum(np.maximum(one, two), stay)
        p = np.where(run == stay, frames, np.where(run == two, frames - 2, frames - 1))
        far, far_at = np.maximum.accumulate(d), np.maximum.accumulate(np.where(d >= np.maximum.accumulate(d), frames, 0))
        out, out_at = np.maximum.accumulate(off), np.maximum.accumulate(np.where(off >= np.maximum.accumulate(off), frames, 0))
        for s in starts[starts > 0]:
            if far[s - 1] - JUMP > run[s]:
                run[s], p[s] = far[s - 1] - JUMP, far_at[s - 1]
            if out[s] - LEAVE > run[s]:
                run[s], p[s] = out[s] - LEAVE, -1 - out_at[s]
        back[i], d, off = p, run + z[i], new_off
    on = d.max() >= off.max()
    j = int(np.argmax(d if on else off))
    total, path = max(d.max(), off.max()), []
    for i in range(n - 1, -1, -1):
        path.append((i, j if on else -1))
        if on:
            k = back[i, j]
            on, j = (True, int(k)) if k >= 0 else (False, int(-1 - k))
        elif left[i, j]:
            on = True
    return total, path[::-1]


def segments(path, factor):
    """The path as straight stretches: [(recording frames, score frames)]."""
    out, run = [], []
    for i, j in path:
        if run and (j < 0 or j < run[-1][1] or j > run[-1][1] + 2):
            out.append(run)
            run = []
        if j >= 0:
            run.append((i, j))
    if run:
        out.append(run)
    return [np.array(r, float) for r in out if len(r) >= MIN_SEGMENT * FPS]


def envelope(y):
    return librosa.onset.onset_strength(y=y, sr=SR, hop_length=ONSET_HOP)


def refine(rec_t, ren_t, env_rec, env_ren):
    """Sharpen a map (recording s, score s, increasing) on the attacks: see the docstring."""
    fine = 100
    rec_grid = np.arange(rec_t[0], rec_t[-1], 1 / fine)
    ren_grid = np.interp(rec_grid, rec_t, ren_t)
    mapped = env_ren[np.clip((ren_grid * fine).astype(int), 0, len(env_ren) - 1)]
    slide = int(SLIDE * fine)
    moves, at = [], []
    for a in range(0, max(len(rec_grid) - int(WINDOW * fine), 1), int(WINDOW * fine / 2)):
        b = min(a + int(WINDOW * fine), len(mapped))
        tpl = mapped[a:b] - mapped[a:b].mean()
        if tpl.std() < 1e-6:
            continue
        lo, hi = int(rec_grid[a] * fine) - slide, int(rec_grid[a] * fine) + slide
        sims = [float(tpl @ (env_rec[k:k + b - a] - env_rec[k:k + b - a].mean())) if 0 <= k and k + b - a <= len(env_rec) else -1e9
                for k in range(lo, hi + 1)]
        k = int(np.argmax(sims))
        moves.append((k - slide) / fine)
        at.append(rec_grid[a] + WINDOW / 2)
    if len(moves) < 3:
        return rec_t
    moves = np.array(moves)
    smooth = np.array([np.median(moves[max(i - 2, 0):i + 3]) for i in range(len(moves))])
    return np.maximum.accumulate(rec_t + np.interp(rec_t, at, smooth))


def steady(rec_t, ren_t, env_rec, env_ren, beats):
    """A refined map, beat by beat (see the docstring): each beat's attacks are matched within REACH of
    the map, and a path through them pays for leaving the tempo of the beats around it."""
    fine = 100
    b = np.asarray(beats, float)
    b = b[(b >= ren_t[0]) & (b <= ren_t[-1])]
    if len(b) < 8:
        return rec_t
    at = np.interp(b, ren_t, rec_t)
    half = max(int(np.median(np.diff(b)) * fine / 2), 2)
    offs = np.arange(-int(REACH * fine), int(REACH * fine) + 1)
    fit = np.zeros((len(b), len(offs)))
    for i, (s, t) in enumerate(zip(b, at)):
        tpl = env_ren[max(int(s * fine) - half, 0):int(s * fine) + half]
        if len(tpl) < 2 * half or tpl.std() < 1e-6:
            continue
        for j, o in enumerate(offs):
            k = int(t * fine) - half + o
            seg = env_rec[k:k + 2 * half]
            if k >= 0 and len(seg) == 2 * half and seg.std() > 1e-6:
                fit[i, j] = np.corrcoef(tpl, seg)[0, 1]
    gaps = np.diff(at)
    total, back = fit[0].copy(), np.zeros(fit.shape, np.int32)
    moves = (offs[None, :] - offs[:, None]) / fine     # previous beat's offset (rows) to this one's
    usual = np.median(gaps)
    for i in range(1, len(b)):
        near = gaps[max(i - 1 - TEMPO_SPAN, 0):i + TEMPO_SPAN]
        near = near[(near > usual / 1.5) & (near < usual * 1.5)]     # a stretched intro or a pause says nothing of the tempo
        want = np.median(near) if len(near) else gaps[i - 1]
        apart = abs(gaps[i - 1] - want) > want / 3                   # and such a beat is free
        step = total[:, None] - (0.0 if apart else STEADY) * (gaps[i - 1] + moves - want) ** 2
        back[i] = step.argmax(axis=0)
        total = step.max(axis=0) + fit[i]
    j = int(total.argmax())
    path = [j]
    for i in range(len(b) - 1, 0, -1):
        j = int(back[i, j])
        path.append(j)
    moved = offs[np.array(path[::-1])] / fine
    return np.maximum.accumulate(rec_t + np.interp(ren_t, b, moved))


def sound_start(y):
    """The frame the sound starts: a capture often opens on silence, and no note can be there."""
    hop = int(SR / FPS)
    rms = librosa.feature.rms(y=y, frame_length=2 * hop, hop_length=hop)[0]
    return int(np.argmax(rms > rms.max() * 1e-3))


def align(y_rec, y_ren, bars, beats, hints=None, factors=FACTORS, outside=OUTSIDE):
    """-> {"factor", "fit", "covered", "segments": [{"rec": [..], "ren": [..]} points of each map],
    "gaps": [[from, to]], "unused": [[from bar, to bar]]}. hints: [[recording from, to, score from, to]] heard
    by ear, in the recording's order, for a song whose sections the score has in another order; a fifth
    item "straight" places that stretch at one tempo, where the path waits on a loop. factors: the
    stretches to try: chroma alone can prefer one far from the song's tempo, by running through a loop."""
    rec, ren = audio_chroma(y_rec), audio_chroma(y_ren)
    lead, first = sound_start(y_rec), sound_start(y_ren)
    best = None
    for k in factors:
        idx = np.minimum(np.arange(0, ren.shape[1], 1 / k).astype(int), ren.shape[1] - 1)
        z = match(rec, ren[:, idx])
        starts = np.unique(np.clip((np.r_[np.asarray(bars), first / FPS] * FPS * k).astype(int), 0, len(idx) - 1))
        total, path = best_path(z[lead:], starts, int(first * k), outside)
        if best is None or total > best[0]:
            best = (total, float(k), [(i + lead, j) for i, j in path], z)
    total, k, path, z = best
    env_rec, env_ren = envelope(y_rec), envelope(y_ren)
    out, fits = [], []
    paths = [path]
    if hints:     # the same path, each hint in its own box of the match
        paths, joined = [], None
        for r0, r1, s0, s1, *how in hints:
            if how in (["straight"], ["pinned"]):     # heard at the score's tempo: a loop or a part the chroma can't follow
                rate = (s1 - s0) * k / (r1 - r0)
                p = [(int(r0 * FPS) + i, int(s0 * FPS * k + i * rate)) for i in range(int((r1 - r0) * FPS) + 1)]   # its end too
                if joined == r0:        # end to end (a slowing intro placed chord by chord): one stretch,
                    paths[-1] += p      # or each piece is shorter than MIN_SEGMENT and dropped
                else:
                    paths.append(p)
                joined = r1
                continue
            after, joined = joined == r0, None      # a straight piece ending where this box starts (a few bars the
            a, b, c, d = int(r0 * FPS), int((r1 + HINT_MARGIN) * FPS), int(s0 * FPS * k), int(s1 * FPS * k)    # chroma misses) leads into it
            if not after:
                span = np.arange(min(d - c, z.shape[0] - a - int(HINT_MARGIN * FPS)))     # by ear: the start is found first,
                a = max(max(range(a - int(HINT_MARGIN * FPS), a + int(HINT_MARGIN * FPS)), key=lambda o: z[o + span, c + span].mean() if o >= 0 else -1e9), 0)     # as a path must start on it
            p = [(i + a, j + c if j >= 0 else -1) for i, j in best_path(z[a:b, c:d], np.array([0]))[1]]
            p = [x for x in p if x[0] <= r1 * FPS] or p[:1]     # the margin finds a late start; at the end the path only
            end = max(j for _, j in p)                          # crawls there, and smoothed, a crawl or a wait slows the last bars
            p = p[:next(k for k, (_, j) in enumerate(p) if j == end) + 1]
            if after:
                paths[-1] += p
            else:
                paths.append(p)
    for s in (s for p in paths for s in segments(p, k)):
        fits.append(z[s[:, 0].astype(int), s[:, 1].astype(int)])
        i, j = s[:, 0], s[:, 1]
        w = 15
        js = np.convolve(np.pad(j, w, mode="reflect", reflect_type="odd"), np.ones(2 * w + 1) / (2 * w + 1), "valid")     # keeps the ends and the slope there, or the first notes bunch up
        rec_t, ren_t = i / FPS, np.maximum.accumulate(js) / FPS / k
        keep = np.r_[True, np.diff(ren_t) > 1e-6]
        rec_t, ren_t = rec_t[keep], ren_t[keep]
        if len(rec_t) >= 3:
            rec_t = np.maximum(steady(refine(rec_t, ren_t, env_rec, env_ren), ren_t, env_rec, env_ren, beats), lead / FPS)
            for r0, r1, s0, s1, *how in hints or []:
                if how == ["pinned"]:
                    m = (ren_t >= s0 - 1e-3) & (ren_t <= s1 + 1e-3)     # a frame's score time rounds a hair short
                    rec_t[m] = r0 + (ren_t[m] - s0) * (r1 - r0) / (s1 - s0)
            rec_t = np.maximum.accumulate(rec_t)
            every = np.r_[np.arange(0, len(rec_t) - 1, 2), len(rec_t) - 1]     # every other point, and the last: a stretch keeps its end
            out.append({"rec": [round(float(x), 3) for x in rec_t[every]], "ren": [round(float(x), 3) for x in ren_t[every]]})
    span = active_span(y_rec)
    held = sum(s["rec"][-1] - s["rec"][0] for s in out)
    cover = sorted((s["rec"][0], s["rec"][-1]) for s in out)
    gaps, at = [], span[0]
    for a, b in cover + [(span[1], span[1])]:
        if a - at > MIN_SEGMENT:
            gaps.append([round(at, 1), round(a, 1)])
        at = max(at, b)
    bars = np.asarray(bars)
    used = np.zeros(len(bars), bool)
    for s in out:
        used |= (bars + 0.1 >= s["ren"][0]) & (bars < s["ren"][-1])
    unused, i = [], 0
    while i < len(bars):
        if used[i]:
            i += 1
            continue
        a = i
        while i < len(bars) and not used[i]:
            i += 1
        unused.append([a + 1, i])
    return {"factor": k, "fit": round(float(np.mean(np.concatenate(fits))), 2) if fits else 0.0, "covered": round(held / max(span[1] - span[0], 1e-9), 3),
            "segments": out, "gaps": gaps, "unused": unused}


def read_tracks(path):
    """[(name, program or None, [(on s, off s, pitch, velocity)])] through the MIDI's tempo map, drums kept."""
    mid = mido.MidiFile(path)
    tempos = sorted((t, m.tempo) for t, m in ((sum(x.time for x in tr[:i + 1]), tr[i]) for tr in mid.tracks for i in range(len(tr))) if m.type == "set_tempo")
    ticks, secs, last, s, tempo = [], [], 0, 0.0, 500000
    for t, v in tempos:
        s += (t - last) * tempo / 1e6 / mid.ticks_per_beat
        ticks.append(t); secs.append(s)
        last, tempo = t, v
    ticks, secs, tempi = [0] + ticks, [0.0] + secs, [500000] + [v for _, v in tempos]

    def clock(t):
        i = np.searchsorted(ticks, t, side="right") - 1
        return secs[i] + (t - ticks[i]) * tempi[i] / 1e6 / mid.ticks_per_beat
    tracks = []
    for tr in mid.tracks:
        t, on, notes, prog, drum = 0, {}, [], None, False
        for m in tr:
            t += m.time
            if m.type == "program_change":
                prog = m.program
            elif m.type == "note_on" and m.velocity > 0:
                drum = drum or m.channel == 9
                on[(m.channel, m.note)] = (t, m.velocity)
            elif m.type in ("note_off", "note_on") and (m.channel, m.note) in on:
                t0, v = on.pop((m.channel, m.note))
                notes.append((clock(t0), clock(t), m.note, v))
        if notes:
            tracks.append(((tr.name or "track") + (" drums" if drum else ""), None if drum else prog, sorted(notes)))
    return tracks


def on_map(tracks, result):
    """The score's notes through the map, each once -> (tracks, the same shape of True where placed).
    A note in the short gap a path leaves before the next stretch (its end is cut where it starts to crawl, short of
    a pinned stretch heard after it) goes between the two; a note outside every stretch stays at its score time
    for now."""
    stretches = sorted(result["segments"], key=lambda s: s["ren"][0])
    stretches += [{"ren": [s["ren"][-1], t["ren"][0]], "rec": [s["rec"][-1], t["rec"][0]]} for s, t in zip(stretches, stretches[1:])
                  if 0 < t["ren"][0] - s["ren"][-1] <= BRIDGE and 0 <= t["rec"][0] - s["rec"][-1] <= 2 * BRIDGE]
    out, flags = [], []
    for name, prog, notes in tracks:
        moved, placed = [], []
        for a, b, p, v in notes:
            s = next((s for s in stretches if s["ren"][0] <= a < s["ren"][-1]), None)
            if s:
                moved.append((max(float(np.interp(a, s["ren"], s["rec"])), 0.0), max(float(np.interp(min(b, s["ren"][-1]), s["ren"], s["rec"])), 0.0), p, v))
            else:
                moved.append((a, b, p, v))
            placed.append(s is not None)
        out.append((name, prog, moved))
        flags.append(placed)
    return out, flags


def on_drums(score_tracks, ref, drums, form=None):
    """The score's beats on the record's drum line, its bars in the record's order (see the module's docstring)
    -> (tracks, flags, copies: [[note] per track], segments, unused bars [[from, to]], 1-based)."""
    first, beat = drums[0], drums[1]
    sb = np.asarray(ref.beats, float)
    idx = np.arange(len(sb), dtype=float)
    k = lambda s: float(np.interp(s, sb, idx)) if s <= sb[-1] else idx[-1] + (s - sb[-1]) / (sb[-1] - sb[-2])   # score s -> beat
    sec = lambda x: float(np.interp(x, idx, sb)) if x <= idx[-1] else sb[-1] + (x - idx[-1]) * (sb[-1] - sb[-2])
    bars = [k(d) for d in ref.downbeats]
    bars.append(bars[-1] + float(np.median(np.diff(bars))))
    form = form or [[1, len(bars) - 1]]
    order = [n for f, t in form for n in range(f, t + 1)]
    if min(order) < 1 or max(order) > len(bars) - 1:
        raise ValueError(f"form names bars the score hasn't (1 to {len(bars) - 1})")
    starts = bars[order[0] - 1] + np.r_[0.0, np.cumsum([bars[n] - bars[n - 1] for n in order])]   # each record bar's beat
    at = lambda x: max(first + beat * x, 0.0)
    tracks, flags, copies = [], [], []
    for name, prog, notes in score_tracks:
        moved, placed, extra = [], [], []
        for a, b, p, v in notes:
            ka, kb = k(a), k(b)
            n = int(np.searchsorted(bars, ka + 1e-6, side="right"))      # 1-based bar; 0: before the first
            js = [j for j, m in enumerate(order) if m == n] if n else ([None] if order[0] == 1 else [])
            spots = [ka if j is None else starts[j] + ka - bars[n - 1] for j in js]
            moved.append((at(spots[0]), at(spots[0] + kb - ka), p, v) if spots else (a, b, p, v))
            placed.append(bool(spots))
            extra += [(at(x), at(x + kb - ka), p, v) for x in spots[1:]]
        tracks.append((name, prog, moved))
        flags.append(placed)
        copies.append(sorted(extra))
    segments, j = [], 0
    for f, t in form:
        x = np.arange(np.ceil(bars[f - 1]), bars[t] + 1e-6)
        segments.append({"ren": [round(sec(u), 4) for u in x], "rec": [round(at(starts[j] + u - bars[f - 1]), 4) for u in x]})
        j += t - f + 1
    runs = []     # the bars the record never plays, in runs
    for n in (n for n in range(1, len(bars)) if n not in order):
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    return tracks, flags, copies, segments, runs


def after_the_end(tracks, flags, end):
    """Notes no stretch places, kept in order after the recording."""
    late = [a for (_, _, ns), fl in zip(tracks, flags) for (a, _, _, _), ok in zip(ns, fl) if not ok]
    start = min(late) if late else 0.0
    return [(name, prog, [n if ok else (n[0] - start + end + 2.0, n[1] - start + end + 2.0, n[2], n[3]) for n, ok in zip(ns, fl)])
            for (name, prog, ns), fl in zip(tracks, flags)]


def attack_fit(tracks, flags, bands, end):
    """How far above their band's usual the attacks are under the placed strokes: a candidate's fit,
    counted over all the notes so that placing few doesn't pay."""
    fine, seen, total, n = 100, set(), 0.0, 0
    for (name, _, notes), fl in zip(tracks, flags):
        if "drums" in name:
            continue
        for (a, _, p, _), ok in zip(notes, fl):
            n += 1
            k = (name, round(a / 0.015))
            if ok and a < end and k not in seen:
                seen.add(k)
                t = int((a + ATTACK_LAG) * fine)
                if 2 <= t < bands.shape[1] - 3:
                    total += float(bands[min(max((p - 21) // 12, 0), 6), t - 2:t + 3].max())
    return total / max(n, 1)


def attacks(y):
    """(attacks per band, 10 ms frames, in spreads over each band): 7 octave bands, the band's first semitone
    21 + 12 band, then one above HAT_HZ, where the hi-hats are and the octave bands don't reach."""
    c = np.abs(librosa.cqt(y, sr=SR, hop_length=ONSET_HOP, fmin=librosa.midi_to_hz(21), n_bins=84, bins_per_octave=12, filter_scale=0.6))
    log = np.log1p(30 * c / max(c.max(), 1e-9))
    rise = np.pad(np.maximum(log[:, 3:] - log[:, :-3], 0), ((0, 0), (2, 1)))
    s = np.abs(librosa.stft(y, n_fft=512, hop_length=ONSET_HOP))
    top = np.log1p(30 * s[librosa.fft_frequencies(sr=SR, n_fft=512) >= HAT_HZ] / max(s.max(), 1e-9))
    hat = np.pad(np.maximum(top[:, 3:] - top[:, :-3], 0), ((0, 0), (2, 1))).sum(axis=0)
    n = min(rise.shape[1], len(hat))
    bands = np.array([rise[i:i + 12, :n].sum(axis=0) for i in range(0, 84, 12)] + [hat[:n]])
    return (bands - np.median(bands, axis=1, keepdims=True)) / (bands.std(axis=1, keepdims=True) + 1e-9)


def present(y, t, pitch, cache):
    """Is the pitch in the 0.2 s after t? The spectrum peaks there against the semitones beside it."""
    k = round(t, 2)
    if k not in cache:
        i = int(t * SR)
        seg = y[max(i, 0):i + TONE_N]
        if len(seg) < TONE_N:
            return False
        power = np.abs(np.fft.rfft(seg * np.hanning(TONE_N), TONE_PAD)) ** 2
        cache[k] = np.array([power[a:max(b, a + 1)].max() for a, b in zip(TONE_EDGES[:-1], TONE_EDGES[1:])])
    i = pitch - 20
    return bool(2 <= i < len(cache[k]) - 2 and cache[k][i] > TONE_OVER * max(cache[k][i - 1], cache[k][i + 1]))


def place_notes(notes, sound):
    """notes [(on, off, pitch, velocity)] of one part -> the same with their own times, and whether
    each is present. Notes struck together in a part keep together: their attack is looked for in the
    octave bands of their pitches, and an arpeggio is a stroke per note."""
    bands, y, cache = sound
    fine = 100
    strokes = {}
    for i, n in enumerate(notes):
        strokes.setdefault(round(n[0] / 0.015), []).append(i)
    out, heard = list(notes), [False] * len(notes)
    near = int(NEAR * fine)
    n_frames = bands.shape[1]
    for members in strokes.values():
        t = int(np.mean([notes[i][0] for i in members]) * fine)
        if t - near < 0 or t + near + 1 >= n_frames:
            continue
        which = {min(max((notes[i][2] - 21) // 12, 0), 6) for i in members}
        line = bands[sorted(which), t - near:t + near + 1].mean(axis=0) - DRIFT * np.abs(np.arange(-near, near + 1)) / near
        move = int(np.argmax(line)) - near
        d = (move / fine - ATTACK_LAG) if line[move + near] >= ATTACK_MIN else 0.0
        for i in members:
            on, off, p, v = notes[i]
            out[i] = (max(on + d, 0.0), max(off + d, 0.0), p, v)
            heard[i] = present(y, on + d, p, cache)
    return out, heard


def loop_place(a, bars):
    """(bar in the loop, 48ths of the bar) of a score time, or None outside the bars."""
    b = int(np.searchsorted(bars, a + 1e-3)) - 1
    return (b % LOOP_BARS, round((a - bars[b]) / (bars[b + 1] - bars[b]) * 48)) if 0 <= b < len(bars) - 1 else None


def keep_motif(old, new, written, bars):
    """A part that keeps to a few places in the loop (a bass line, an ostinato) is regular on the record: each
    place moves by the median of its repeats, so a weak attack can't break the motif. Solos and voices
    spread over the loop and keep their own times."""
    places = {}
    for i, s in enumerate(written):
        places.setdefault(loop_place(s[0], bars), []).append(i)
    if len(written) < MOTIF_NOTES * len(places):
        return new
    out = list(new)
    for members in places.values():
        if len(members) >= MIN_REPEATS:
            d = float(np.median([new[i][0] - old[i][0] for i in members]))
            for i in members:
                out[i] = (max(old[i][0] + d, 0.0), max(old[i][1] + d, 0.0), old[i][2], old[i][3])
    return out


def retime(tracks, flags, sound, score_tracks, bars, written=()):
    """Every pitched part's placed notes through place_notes, but the parts named in `written`, which stay on the
    map -> (tracks, whether each note is present, share present among the placed, median move ms)."""
    done, among, moves, found = [], [], [], []
    for t, ((name, prog, notes), fl) in enumerate(zip(tracks, flags)):
        if "drums" in name:
            done.append((name, prog, notes))
            found.append([False] * len(notes))
            continue
        idx = [i for i, ok in enumerate(fl) if ok]
        if name in written:
            new, heard = [notes[i] for i in idx], [present(sound[1], notes[i][0], notes[i][2], sound[2]) for i in idx]
        else:
            new, heard = place_notes([notes[i] for i in idx], sound)
        if idx and name not in written:
            new = keep_motif([notes[i] for i in idx], new, [score_tracks[t][2][i] for i in idx], np.asarray(bars, float))
        now, there = list(notes), [False] * len(notes)
        for i, n, h in zip(idx, new, heard):
            moves.append(abs(n[0] - notes[i][0]))
            now[i], there[i] = n, h
        done.append((name, prog, now))
        found.append(there)
        among += [h for ok, h in zip(fl, there) if ok]
    share = float(np.mean(among)) if among else 0.0
    return done, found, share, float(np.median(moves) * 1000) if moves else 0.0


def lead(tracks, there, leads, sound):
    """Parts the record plays ahead of (negative) or behind the map by the same hair (hints.json "leads":
    [[track name, seconds, why]] all through, or [[track name, seconds, why, from s, to s]] for the notes the map
    puts in that stretch of the recording, which then wins over the track's lead; measured against the recording
    and heard): each note moves by its lead and keeps its length. A part the record plays ahead in the verses
    and on the beat in a bridge has a lead for each. Set after the strokes' own search, before the pins.
    -> (tracks, there)."""
    _, y, cache = sound
    unknown = {x[0] for x in leads} - {name for name, _, _ in tracks}
    if unknown:
        raise ValueError(f"leads name tracks the score hasn't: {sorted(unknown)}")
    out, there = [], [list(h) for h in there]
    for t, (name, prog, notes) in enumerate(tracks):
        mine = [x for x in leads if x[0] == name]
        if not mine:
            out.append((name, prog, notes))
            continue
        whole = next((x[1] for x in mine if len(x) < 5), 0.0)
        span = [x for x in mine if len(x) >= 5]
        moved = []
        for i, (a, b, p, v) in enumerate(notes):
            d = next((x[1] for x in span if x[3] <= a < x[4]), whole)
            if d:
                a, b = max(a + d, 0.0), max(b + d, a + d + 0.05)
                there[t][i] = present(y, a, p, cache)
            moved.append((a, b, p, v))
        out.append((name, prog, moved))
    return out, there


def pin(score_tracks, tracks, flags, there, pins, sound):
    """Strokes placed by ear (hints.json "pins": [[score from, to, recording from, to, why]]): the notes the
    score strikes from s0 to s1 start from r0 to r1, spread in the score's order, and keep their ends, but last no
    longer than written at the pin's pace (a chord held over a span the record plays and the score doesn't).
    For an attack the octave bands miss, or a roll the record spreads wider than the score writes; set
    last, so no map, attack or loop moves them. A sixth item names the one track the pin moves (a part
    played behind the beat while the drums keep it). -> (tracks, flags, there, whether each note was pinned)."""
    bands, y, cache = sound
    out, held = [], []
    flags, there = [list(f) for f in flags], [list(h) for h in there]
    for t, ((name, prog, notes), (_, _, written)) in enumerate(zip(tracks, score_tracks)):
        now, hl = list(notes), [False] * len(notes)
        for s0, s1, r0, r1, *rest in pins:
            if rest[1:] and rest[1] != name:
                continue
            for i, (s, n) in enumerate(zip(written, notes)):
                if s0 - PIN_SLACK <= s[0] <= s1 + PIN_SLACK:
                    a = r0 + (min(max(s[0], s0), s1) - s0) * (r1 - r0) / (s1 - s0) if s1 > s0 else r0
                    b = min(n[1], a + (s[1] - s[0]) * (r1 - r0) / (s1 - s0)) if s1 > s0 else n[1]   # no longer than written,
                    now[i], hl[i], flags[t][i] = (a, max(b, a + 0.05), n[2], n[3]), True, True        # at the pin's pace
                    if "drums" not in name:
                        there[t][i] = present(y, a, n[2], cache)
        out.append((name, prog, now))
        held.append(hl)
    return out, flags, there, held


def repeat(notes, name, repeats):
    """A block the record plays once more than the score (hints.json "repeats": [[score from, to, recording from,
    to, why(, track)]]): the notes the score strikes from s0 to s1 played again from r0 to r1, at that pace,
    lengths too; a sixth item names the one track it copies. Copies, like the form's: no lead or pin moves them."""
    out = []
    for s0, s1, r0, r1, *rest in repeats:
        if rest[1:] and rest[1] != name:
            continue
        k = (r1 - r0) / (s1 - s0)
        out += [(r0 + (a - s0) * k, r0 + (b - s0) * k, p, v) for a, b, p, v in notes if s0 <= a < s1]
    return sorted(out)


def settle_drums(score_tracks, tracks, flags, bars, bands):
    """Kicks, snares and hi-hats by their place in the loop: a hit alone is too weak a clue in a mix, but the same
    place over every repeat shows where the record has it (a swing the score writes straight), and all of
    them move together."""
    fine = 100
    near = int(SLOT_REACH * fine)
    bars = np.asarray(bars, float)
    done = []
    for (name, prog, notes), (_, _, written), fl in zip(tracks, score_tracks, flags):
        if "drums" not in name:
            done.append((name, prog, notes))
            continue
        now = list(notes)
        for pitches, heard_in in DRUMS:
            slots = {}
            for i, (n, s, ok) in enumerate(zip(notes, written, fl)):
                if ok and n[2] in pitches and loop_place(s[0], bars):
                    slots.setdefault(loop_place(s[0], bars), []).append(i)
            for members in slots.values():
                at = [t for t in (int(notes[i][0] * fine) for i in members) if near <= t < bands.shape[1] - near - 1]
                if len(at) < MIN_REPEATS:
                    continue
                heard = np.mean([bands[sorted(heard_in)][:, t - near:t + near + 1].mean(axis=0) for t in at], axis=0)
                m = int(np.argmax(heard - DRIFT * np.abs(np.arange(-near, near + 1)) / near))
                d = (m - near) / fine
                if heard[m] >= ATTACK_MIN and abs(d) >= SLOT_MIN:
                    for i in members:
                        now[i] = (max(notes[i][0] + d, 0.0), max(notes[i][1] + d, 0.0), notes[i][2], notes[i][3])
        done.append((name, prog, now))
    return done


def beat_times(score_tracks, tracks, flags, beats):
    """Where the recording has each of the score's beats: each beat moved as the placed notes around it."""
    a = np.array([s[0] for (_, _, ss), fl in zip(score_tracks, flags) for s, ok in zip(ss, fl) if ok])
    d = np.array([n[0] - s[0] for (_, _, ss), (_, _, ns), fl in zip(score_tracks, tracks, flags) for s, n, ok in zip(ss, ns, fl) if ok])
    if not len(a):
        return beats.copy()
    order = np.argsort(a)
    a, d = a[order], d[order]
    half = np.median(np.diff(beats)) if len(beats) > 1 else 0.5
    move = np.full(len(beats), np.nan)
    for i, b in enumerate(beats):
        x, y = np.searchsorted(a, b - half), np.searchsorted(a, b + half)
        if y > x:
            move[i] = np.median(d[x:y])
    known = ~np.isnan(move)
    move = np.interp(beats, beats[known], move[known]) if known.any() else np.zeros(len(beats))
    t = beats + np.array([np.median(move[max(i - 1, 0):i + 2]) for i in range(len(move))])
    for i in range(1, len(t)):    # a beat always after the one before, at under 400 bpm
        t[i] = max(t[i], t[i - 1] + 0.15 * (beats[i] - beats[i - 1]))
    return t


def write_timed(path, tracks, times, per_bar):
    """A MIDI whose beats are the score's and whose tempo follows `times`, the recording's time of each beat."""
    ppq = 480
    per_bar = max(per_bar, 1)
    skipped = int(np.argmax(times > 0))     # beats before the recording starts: tick 0 is its first instant
    times = times[skipped:]
    bar = ppq * per_bar
    first = bar * int(np.ceil(times[0] / 2.0 * ppq / bar)) + ppq * (skipped % per_bar)   # room before the first beat, bars stay bars
    ticks = first + ppq * np.r_[0, np.cumsum(np.maximum(np.ceil(np.diff(times) / 15.0), 1))].astype(int)   # a MIDI beat can't last over 16.7 s
    at, to = np.r_[0.0, times], np.r_[0, ticks]
    rate = (ticks[-1] - ticks[-2]) / max(times[-1] - times[-2], 1e-3)

    def tick(s):
        return int(round(np.interp(s, at, to) if s <= at[-1] else to[-1] + (s - at[-1]) * rate))
    mid = mido.MidiFile(ticks_per_beat=ppq)
    head = mido.MidiTrack([mido.MetaMessage("time_signature", numerator=max(per_bar, 1), denominator=4, time=0)])
    last = 0
    for k in range(len(at) - 1):
        beats_here = (to[k + 1] - to[k]) / ppq
        head.append(mido.MetaMessage("set_tempo", tempo=min(int(1e6 * (at[k + 1] - at[k]) / beats_here), 16777215), time=int(to[k]) - last))
        last = int(to[k])
    head.append(mido.MetaMessage("set_tempo", tempo=min(int(1e6 * ppq / rate), 16777215), time=int(to[-1]) - last))
    mid.tracks.append(head)
    add_notes(mid, tracks, tick)
    mid.save(path)


def add_notes(mid, tracks, tick, volume=None):
    """The tracks into `mid`, with tick(seconds); `volume` sets every channel but the drums'."""
    for c, (name, prog, notes) in enumerate(tracks):
        ch = 9 if prog is None and "drums" in name else c % 15 + (c % 15 >= 9)
        tr = mido.MidiTrack([mido.MetaMessage("track_name", name=name, time=0)])
        if prog is not None:
            tr.append(mido.Message("program_change", program=prog, channel=ch, time=0))
        if volume is not None and ch != 9:
            tr.append(mido.Message("control_change", channel=ch, control=7, value=volume, time=0))
        ev, by_pitch = [], {}
        for a, b, p, v in sorted(notes):
            by_pitch.setdefault(p, []).append([tick(a), tick(b), v])
        for p, held in by_pitch.items():   # a note of a pitch ends before the next starts: MIDI can't hold two
            for i, (a, b, v) in enumerate(held):
                if i:
                    a = held[i][0] = max(a, held[i - 1][0] + 2)
                ev += [(a, 1, p, v), (max(min(b, held[i + 1][0]) if i + 1 < len(held) else b, a + 1), 0, p, 0)]
        ev.sort()
        last = 0
        for t_, kind, p, v in ev:
            tr.append(mido.Message("note_on" if kind else "note_off", note=p, velocity=v, channel=ch, time=t_ - last))
            last = t_
        mid.tracks.append(tr)


def tempo_factors(song, ref):
    """The stretches near the song's labelled tempo against the score's, either way of counting the beat."""
    path = songs.folder(song) / "labels.json"
    tempo = json.loads(path.read_text(encoding="utf-8")).get("tempo") if path.exists() else None
    if not tempo:
        return FACTORS
    want = np.median(ref.bpm) / tempo
    near = [k for k in FACTORS if any(abs(k - want * m) <= TEMPO_SLACK for m in (0.25, 0.5, 1, 2, 4))]
    return np.array(near) if near else FACTORS


def one(song):
    folder = songs.folder(song)
    y_rec, _ = librosa.load(folder / "capture.wav", sr=SR, mono=True)
    score_eval.render(song, reuse=True, keys=False)     # renders again if reference.mid changed since; no note model
    y_ren, _ = librosa.load(RENDERED / song / "capture.wav", sr=SR, mono=True)
    ref = reference.load(song)
    score = read_tracks(folder / "reference.mid")
    given = json.loads((folder / "hints.json").read_text(encoding="utf-8-sig")) if (folder / "hints.json").exists() else {}
    drops = given.get("drop", [])
    if {x[0] for x in drops} - {name for name, _, _ in score}:
        raise ValueError(f"drop names tracks the score hasn't: {sorted({x[0] for x in drops} - {name for name, _, _ in score})}")
    gone = lambda name, a: any(x[0] == name and (len(x) < 4 or x[2] <= a < x[3]) for x in drops)   # a span: score s from, to
    score = [(name, prog, [n for n in ns if not gone(name, n[0])]) for name, prog, ns in score]
    score = [t for t in score if t[2]]
    written = {x[0] for x in given.get("written", [])}
    if written - {name for name, _, _ in score}:
        raise ValueError(f"written names tracks the score hasn't: {sorted(written - {name for name, _, _ in score})}")
    hints, pins = given.get("segments"), given.get("pins", [])
    bands = attacks(y_rec)
    end = len(y_rec) / SR
    fits = {"timed": -1e9}
    factors = tempo_factors(song, ref)
    for group in [[k] for k in factors if len(factors) < len(FACTORS)] + [FACTORS]:     # the attacks judge these two: chroma alone can't
        for outside in OUTSIDES:
            got = align(y_rec, y_ren, ref.downbeats, ref.beats, hints, np.array(group), outside)
            placed = on_map(score, got)
            fit = attack_fit(*placed, bands, end)
            if fit > fits["timed"]:
                fits["timed"], result, (tracks, flags) = fit, got, placed
    if (folder / "aligned.align.json").exists():
        al = json.loads((folder / "aligned.align.json").read_text())
        clock = score_eval.placed_clock(ref, folder / "reference.mid")
        shift = al.get("grid", {}).get("offset", 0.0) + al.get("beat_shift", 0.0)
        there = lambda s: max(float(np.interp(clock(np.array([s]))[0], al["map"][0], al["map"][1])) + shift, 0.0)
        other = [(n, p, [(there(a), there(b), q, v) for a, b, q, v in ns]) for n, p, ns in score]
        whole = [[True] * len(s[2]) for s in score]
        fits["aligned"] = attack_fit(other, whole, bands, end)
        if fits["aligned"] > fits["timed"]:
            tracks, flags, result["source"] = other, whole, "aligned"
    copies = [repeat(notes, name, given.get("repeats", [])) for name, _, notes in score]
    if "drums" in given:
        tracks, flags, form, result["segments"], result["unused"] = on_drums(score, ref, given["drums"], given.get("form"))
        copies = [sorted(r + f) for r, f in zip(copies, form)]
        result["source"], result["gaps"] = "drums", []
        fits["drums"] = attack_fit(tracks, flags, bands, end)
    result.setdefault("source", "timed")
    result["attacks"] = {k: round(v, 3) for k, v in fits.items()}
    sound = (bands, y_rec, {})
    heard = lambda name, ns, fl: [ok and "drums" not in name and present(y_rec, n[0], n[2], sound[2]) for n, ok in zip(ns, fl)]
    if result["source"] == "drums":     # on the drum line: no stroke search
        there = [heard(name, ns, fl) for (name, _, ns), fl in zip(tracks, flags)]
        among = [h for (name, _, _), fl, hs in zip(tracks, flags, there) if "drums" not in name for ok, h in zip(fl, hs) if ok]
        result["heard"], result["moved_ms"] = float(np.mean(among)) if among else 0.0, 0.0
    else:
        tracks, there, result["heard"], result["moved_ms"] = retime(tracks, flags, sound, score, ref.downbeats, written)
    tracks, there = lead(tracks, there, given.get("leads", []), sound)
    tracks, flags, there, held = pin(score, tracks, flags, there, pins, sound)
    rows = [*zip(tracks, flags, there),
            *(((name, prog, cp), [True] * len(cp), heard(name, cp, [True] * len(cp))) for (name, prog, _), cp in zip(tracks, copies))]
    table = sorted([round(n[0], 3), n[2], bool(ok), bool(h)] for (name, _, ns), fl, hs in rows
                   if "drums" not in name for n, ok, h in zip(ns, fl, hs))
    if result["source"] == "drums":
        times = given["drums"][0] + given["drums"][1] * np.arange(len(ref.beats), dtype=float)   # MIDI beat k: the record's
    else:
        times = beat_times(score, tracks, flags, np.asarray(ref.beats, float))
    free = [[ok and not h for ok, h in zip(fl, hl)] for fl, hl in zip(flags, held)]     # drums settle around the pins
    final = after_the_end(settle_drums(score, tracks, free, ref.downbeats, bands), flags, end)
    final = [(name, prog, ns + cp) for (name, prog, ns), cp in zip(final, copies)]
    write_timed(folder / "timed.mid", final, times, int(np.median(ref.beats_per_bar)))
    result["placed"] = round(float(np.mean([x for fl in flags for x in fl])), 3)
    result["copies"] = sum(len(cp) for cp in copies)
    back = Counter((p, v) for _, _, ns in read_tracks(folder / "timed.mid") for _, _, p, v in ns)
    if back != Counter((p, v) for _, _, ns in score for _, _, p, v in ns) + Counter((p, v) for cp in copies for _, _, p, v in cp):
        raise ValueError(f"{song}: timed.mid hasn't the score's notes")
    wrote = sorted(n[0] for _, _, ns in final for n in ns)
    read = sorted(n[0] for _, _, ns in read_tracks(folder / "timed.mid") for n in ns)
    if len(wrote) == len(read) and np.median(np.abs(np.array(wrote) - np.array(read))) > 0.005:
        raise ValueError(f"{song}: timed.mid's times aren't the ones computed")
    (folder / "timed.json").write_text(json.dumps(result))
    (folder / "timed_notes.json").write_text(json.dumps(table))
    return song, result


def listen(song, midi="timed.mid", shift=0.0, name=None, program=None, transpose=0, span=None, ring=0.0, programs=None, gains=None):
    """<private>/out/listen/<name or song>.mp3: the recording left, the placed score (timed.mid, or aligned.mid moved by its
    offset) right. Its pitched tracks play on the study page's recorded instruments (sampled_render.py), its drums
    on the soundfont, 6 dB under them. FluidSynth loses time on every tempo change (timed.mid has one a beat:
    100 ms early after 270 s), so the drums come from a copy at one tempo. program: a General MIDI program every
    pitched track plays instead of its own (a tab saved as a bass guitar the record plays on a synth); transpose:
    semitones the pitched notes move, those starting within span (from s, to s) if given (a tab of the bass line
    whose riff a high synth plays in the intro); ring: seconds each note sounds at least (a pluck rings past a
    short written note); programs: {track name: program} for some tracks only (a high piano part on an electric
    piano), over `program`. hints.json "sounds" ({track name: {"program": N, "db": gain, "why": ..}}) keeps a song's
    own choices for listening (a guitar part the score saves as piano; a lead heard too loud); the call's programs
    and gains ({track name: dB}) win. The MIDI stays as it is."""
    import render_band
    import sampled_render
    import soundfile
    folder = songs.folder(song)
    out = paths.OUT / "listen"
    out.mkdir(parents=True, exist_ok=True)
    name = name or song
    length = librosa.get_duration(path=folder / "capture.wav")
    up = lambda a, p, q: q + transpose if p is not None and (span is None or span[0] <= a < span[1]) else q
    programs = programs or {}
    unknown = set(programs) - {n for n, _, _ in read_tracks(folder / midi)}
    if unknown:
        raise ValueError(f"--track-program names tracks the MIDI hasn't: {sorted(unknown)}")
    hints = folder / "hints.json"
    sounds = json.loads(hints.read_text(encoding="utf-8-sig")).get("sounds", {}) if hints.exists() else {}
    programs = {**{k: v["program"] for k, v in sounds.items() if "program" in v}, **programs}   # the song's own, then the call's
    gains = {**{k: v["db"] for k, v in sounds.items() if "db" in v}, **(gains or {})}
    own = lambda n, p: programs.get(n, p if program is None else program) if p is not None or n in programs else p
    tracks = [(n, own(n, p),
               [(max(a + shift, 0.0), max(b + shift, 0.0), up(a + shift, p, q), v) for a, b, q, v in ns])
              for n, p, ns in read_tracks(folder / midi)]
    sound = sampled_render.render(tracks, length, exact=True if program is not None else set(programs), ring=ring, gains=gains)
    drums = [t for t in tracks if t[1] is None and "drums" in t[0]]
    if drums:
        mix = mido.MidiFile(ticks_per_beat=480)
        mix.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=500000, time=0)]))   # 960 ticks a second
        add_notes(mix, drums, lambda s: int(round(s * 960)))
        mid, dwav = out / f"{name}.drums.mid", out / f"{name}.drums.wav"
        mix.save(mid)
        render_band.fluidsynth(mid, dwav)
        mid.unlink()
        d, _ = librosa.load(dwav, sr=sampled_render.SR, mono=True)
        dwav.unlink()
        d = d[:len(sound)]
        rms = lambda x: float(np.sqrt(np.mean(x ** 2))) or 1.0
        sound[:len(d)] += d * (0.5 * rms(sound) / rms(d))
    wav = out / f"{name}.midi.wav"
    soundfile.write(wav, sound, sampled_render.SR)
    return left_right(folder / "capture.wav", wav, out / f"{name}.mp3")


def left_right(capture, wav, mp3):
    """An mp3 with the recording on the left and a render on the right, each evened out (dynaudnorm), as
    long as the recording; the render's wav is deleted."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(capture), "-i", str(wav), "-filter_complex",
                    "[0:a]aformat=channel_layouts=mono,dynaudnorm[a];[1:a]aformat=channel_layouts=mono,dynaudnorm[b];[a][b]join=inputs=2:channel_layout=stereo[o]",
                    "-map", "[o]", "-t", str(librosa.get_duration(path=capture)), "-b:a", "128k", str(mp3)], check=True)
    wav.unlink()
    return mp3


def control_notes(song):
    """The notes put off time and some invented -> (error before, after in ms, share within 30 ms,
    share of real notes heard, share of invented notes heard)."""
    rng = np.random.default_rng(sum(map(ord, song)))
    y, _ = librosa.load(RENDERED / song / "capture.wav", sr=SR, mono=True)
    y = y + rng.standard_normal(len(y)) * 0.2 * np.sqrt(np.mean(y ** 2))
    sound = attacks(y), y, {}
    tracks = [(n, p, ns) for n, p, ns in read_tracks(songs.folder(song) / "reference.mid") if "drums" not in n]
    before, after, real, fake = [], [], [], []
    every = sorted({(p, round(a / 0.25)) for _, _, ns in tracks for a, b, p, v in ns})
    every = set(every)
    for name, prog, notes in tracks:
        strokes = {}     # notes struck together move together, as players do, with a little of their own
        for a, *_ in notes:
            strokes.setdefault(round(a / 0.015), rng.normal(0, 0.03) + rng.choice([0.0, 0.05]))
        put = [(a + strokes[round(a / 0.015)] + d, b + strokes[round(a / 0.015)] + d, p, v)
               for (a, b, p, v), d in zip(notes, rng.normal(0, 0.005, len(notes)))]
        made = [(a + 0.4, b + 0.4, p + 6, v) for (a, b, p, v) in notes[::10]]    # a tritone off: nothing in the score there
        made = [m for m in made if not any((m[2], round(m[0] / 0.25) + k) in every for k in (-1, 0, 1))]
        new, heard = place_notes(put + made, sound)
        for k, (orig, moved, h) in enumerate(zip(notes, new, heard)):
            before.append(put[k][0] - orig[0])
            after.append(moved[0] - orig[0])
            real.append(h)
        fake += heard[len(put):]
    b, a = np.abs(before), np.abs(after)
    return song, float(np.median(b) * 1000), float(np.median(a) * 1000), float(np.mean(b < 0.03)), float(np.mean(a < 0.03)), float(np.median(after) * 1000), float(np.mean(real)), float(np.mean(fake)) if fake else 0.0


def control(song, other):
    """A rendered song made into a known recording -> (median error ms, share within 40 ms, the map's
    share right to 150 ms, what the check found)."""
    rng = np.random.default_rng(sum(map(ord, song)))
    ref = reference.load(song)
    bars = np.asarray(ref.downbeats)
    y, _ = librosa.load(RENDERED / song / "capture.wav", sr=SR, mono=True)
    x, _ = librosa.load(RENDERED / other / "capture.wav", sr=SR, mono=True)
    bars = bars[bars < len(y) / SR - 1]
    n = len(bars)
    cut = sorted(rng.choice(np.arange(n // 4, 3 * n // 4 - 8), 1).tolist())[0]
    plan = [(0, n // 5, 1.0), (n // 5, cut, 1.05), (cut + 8, 3 * n // 4 + 4, 0.95), (3 * n // 4 + 4, n - 1, 1.03)]
    plan = [(a, b, r) for a, b, r in plan if b > a]
    parts, truth, t = [], [], 0.0
    for idx, (a, b, r) in enumerate(plan):
        seg = y[int(bars[a] * SR):int(bars[b] * SR)]
        seg = librosa.effects.time_stretch(seg, rate=r) if r != 1.0 else seg
        d = len(seg) / SR
        truth.append((t, t + d, bars[a], bars[b]))
        parts.append(seg)
        t += d
        if idx == 1:
            extra = x[int(30 * SR):int(45 * SR)] * 0.8
            parts.append(extra)
            t += len(extra) / SR
    rec = np.concatenate(parts)
    rec = rec + rng.standard_normal(len(rec)) * 0.3 * np.sqrt(np.mean(rec ** 2))
    result = align(rec, y, bars, ref.beats)
    errs = []
    for s in result["segments"]:
        for a, b, ra, rb in truth:
            for u in np.linspace(a + 0.5, b - 0.5, 100):
                if s["rec"][0] <= u <= s["rec"][-1]:
                    est = float(np.interp(u, s["rec"], s["ren"]))
                    want = ra + (u - a) / (b - a) * (rb - ra)
                    errs.append(est - want)
    errs = np.abs(errs) if errs else np.array([9.0])
    return song, float(np.median(errs) * 1000), float(np.mean(errs < 0.04)), float(np.mean(errs < 0.15)), result, t


def spans_of(texts):
    """Recording spans written "FROM-TO" (s) -> [(from, to)]."""
    return [tuple(float(x) for x in s.split("-")) for s in texts]


def log_pins(song, spans, why, half=placement.SMOOTH):
    """hints.json "pins" in the recording spans, measured stroke by stroke on keys mode's log against the song's
    timed.mid (placement.stroke_pins) -> (pins, the log's usual delay in s)."""
    folder = songs.folder(song)
    return placement.stroke_pins(placement.midi_onsets(folder / "reference.mid"), placement.midi_onsets(folder / "timed.mid"),
                                 placement.logged(folder / "capture.json"), spans, why, half)


def track_pins(song, track, spans, why):
    """hints.json "pins" in the recording spans on one track's strokes, bar by bar (placement.bar_pins) -> (pins,
    [(score s, logged s, placed s)])."""
    folder = songs.folder(song)
    return placement.bar_pins(placement.track_strokes(folder / "reference.mid", track), placement.track_strokes(folder / "timed.mid", track),
                              placement.logged(folder / "capture.json"), spans, why)


def log_offsets(song, window=5.0, span=None):
    """The song's timed.mid against keys mode's log, per window (placement.log_offsets) -> printable lines."""
    folder = songs.folder(song)
    rows = placement.log_offsets(placement.midi_onsets(folder / "timed.mid", None), placement.logged(folder / "capture.json"),
                                 window, *(span or (0.0, np.inf)))
    return [f"{int(at) // 60}:{at % 60:04.1f}  n {n:3d}  found {share:4.0%}  median {(off if off is not None else np.nan) * 1000:+6.0f} ms"
            for at, n, share, off in rows]


def key_check(song):
    """The score's pitch classes against the recording's mean chroma at each transposition (placement.shift_fits)
    -> (fit as written, best shift in semitones, its fit, the recording's tuning in semitones)."""
    folder = songs.folder(song)
    y, sr = librosa.load(folder / "capture.wav", sr=22050, mono=True)
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr).mean(axis=1)
    counts = np.zeros(len(chroma))     # librosa's chroma: C to B, as MIDI's pitch classes
    for tr in mido.MidiFile(folder / "reference.mid").tracks:
        for m in tr:
            if m.type == "note_on" and m.velocity > 0 and m.channel != 9:
                counts[pc(m.note)] += 1
    fits = placement.shift_fits(counts, chroma)
    shift, fit = placement.best_shift(fits)
    return fits[0], shift, fit, float(librosa.estimate_tuning(y=y[:sr * 60], sr=sr))


def summary(song, r):
    """The line a placing prints for a song."""
    return (f"{song:<26}{r['source']:<8}placed {r['placed']:4.0%}  present {r['heard']:4.0%}  moved {r['moved_ms']:3.0f} ms  attacks {r['attacks']}  factor {r['factor']:.2f}  "
            f"gaps {r['gaps']}  unused bars {r['unused']}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*")
    ap.add_argument("--control", action="store_true")
    ap.add_argument("--control-notes", action="store_true")
    ap.add_argument("--listen", action="store_true", help="<private>/out/listen/<song>.mp3 to judge by ear")
    ap.add_argument("--aligned", action="store_true", help="with --listen: aligned.mid, the older placement (<song>_aligned.mp3)")
    ap.add_argument("--program", type=int, help="with --listen: the General MIDI program every pitched track plays (38: synth bass, 6: harpsichord)")
    ap.add_argument("--transpose", type=int, default=0, help="with --listen: semitones the pitched notes move")
    ap.add_argument("--span", type=float, nargs=2, help="with --transpose or --log-offsets: only the notes starting from .. to .. s")
    ap.add_argument("--ring", type=float, default=0.0, help="with --listen: seconds each note sounds at least")
    ap.add_argument("--track-program", action="append", default=[], metavar="TRACK=PROGRAM",
                    help="with --listen: one track on a General MIDI program (4: electric piano); repeatable")
    ap.add_argument("--pins-from-log", nargs="+", metavar="FROM-TO",
                    help="print hints.json pins measured on the logged notes in these recording spans (s), stroke by stroke")
    ap.add_argument("--half", type=int, default=placement.SMOOTH,
                    help="with --pins-from-log: strokes each side in the median of offsets (0: each stroke alone)")
    ap.add_argument("--bar-pins", nargs="+", metavar=("TRACK", "FROM-TO"),
                    help="print hints.json pins on one track's strokes in these recording spans (s), bar by bar")
    ap.add_argument("--why", help="with --pins-from-log or --bar-pins: why the pins are there, kept in each")
    ap.add_argument("--log-offsets", action="store_true", help="print the placed notes against the logged ones, per window")
    ap.add_argument("--window", type=float, default=5.0, help="with --log-offsets: seconds a window (--span: only from .. to .. s)")
    ap.add_argument("--key-check", action="store_true", help="print the score's pitch classes against the recording's chroma, at each shift")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if args.log_offsets:
        for song in args.songs:
            print(song)
            print("\n".join(log_offsets(song, args.window, args.span)), flush=True)
        return
    if args.key_check:
        for song in args.songs:
            written, shift, fit, tuning = key_check(song)
            print(f"{song:<26}as written {written:5.2f}  best shift {shift:+d} ({fit:.2f})  tuning {tuning:+.2f}", flush=True)
        return
    if args.pins_from_log or args.bar_pins:
        if len(args.songs) != 1 or not args.why or (args.pins_from_log and args.bar_pins) or len(args.bar_pins or "--") < 2:
            ap.error("pins: one song, --pins-from-log or --bar-pins TRACK with spans, and --why")
        if args.pins_from_log:
            pins, delay = log_pins(args.songs[0], spans_of(args.pins_from_log), args.why, args.half)
            print(f"log delay {delay * 1000:.0f} ms")
        else:
            pins, measured = track_pins(args.songs[0], args.bar_pins[0], spans_of(args.bar_pins[1:]), args.why)
            for s, r, t in measured:
                print(f"score {s:8.3f}  placed {t:7.2f}  logged {r:7.2f}  {1000 * (r - t):+5.0f} ms")
        print(json.dumps(pins, ensure_ascii=False))
        return
    if args.listen:
        programs = {k: int(v) for k, v in (x.rsplit("=", 1) for x in args.track_program)}
        for song in args.songs:
            if args.aligned:
                al = json.loads((songs.folder(song) / "aligned.align.json").read_text())
                shift = al.get("grid", {}).get("offset", 0.0) + al.get("beat_shift", 0.0)   # as the scorers place it
                print(listen(song, "aligned.mid", shift, f"{song}_aligned", args.program, args.transpose, args.span, args.ring, programs), flush=True)
            else:
                print(listen(song, program=args.program, transpose=args.transpose, span=args.span, ring=args.ring, programs=programs), flush=True)
        return
    have = [d.name for d in songs.need() if (RENDERED / d.name / "capture.wav").exists()]
    with ProcessPoolExecutor(args.workers) as pool:
        if args.control_notes:
            for song, was, now, close0, close, bias, real, fake in pool.map(control_notes, args.songs or have[::3]):
                print(f"{song:<26}off by {was:4.0f} -> {now:4.0f} ms, within 30 ms {close0:4.0%} -> {close:4.0%} (late by {bias:+3.0f})  real notes present {real:4.0%}  invented {fake:4.0%}", flush=True)
        elif args.control:
            names = args.songs or have[::3]
            for song, med, close, near, r, dur in pool.map(control, names, names[1:] + names[:1]):
                print(f"{song:<26}median {med:6.0f} ms  within 40 ms {close:4.0%}  within 150 ms {near:4.0%}  factor {r['factor']:.2f}  "
                      f"covered {r['covered']:4.0%}  gaps {r['gaps']}  unused {r['unused']}", flush=True)
        else:
            names = args.songs or [s for s in have if (songs.folder(s) / "capture.wav").exists()]
            for song, r in pool.map(one, names):
                print(summary(song, r), flush=True)
    if not (args.control or args.control_notes):
        import listen_scan     # the spans to hear first in each new placement (<private>/out/listen_scan/latest.md)
        listen_scan.run(names, workers=args.workers)


if __name__ == "__main__":
    main()
