"""Score keys and band mode against a song's score: on the recording, or on the score rendered to audio.

Real recordings: the score must have been placed on the capture first (scripts/align_score.py, which
writes aligned.mid and aligned.align.json: the time map and the bar lines on the recording), and
the placement must pass results.placement_problem (naming a song runs it anyway). Its
beats are the MIDI's beats (hearsight/reference.py: tempo map and meter) through that map, plus
`beat_shift` from aligned.align.json, for a tab whose riff is written off the drums: the beat is
where the drums say, and the notes move with it (played notes peak there, not where aligned.mid
has them). scripts/grid_check.py then folds the recording's attacks on those beats: its
offset (aligned.align.json, "grid") moves the beats, the bars and the score's notes together, and
scorecard.py leaves out the beat scores of a song it can't confirm. Only the span between the
score's first and last bar is scored.
A song whose timed.mid (scripts/timed_score.py) has been heard against the recording and found right
reads it instead, as <private>/songs/<song>/trust.json says (results.trust): its beats through timed.json's
map, its notes from timed.mid; the bars no stretch of the map holds aren't scored. trust.json also
lists the recording spans not to score, on either placement: where the score lacks the music or its
notes were heard off; a span marked "notes" is left out of notes_f1 only (the score's notes aren't the
recording's there, its beats and chords are). Its "missing_parts" (a part the recording plays and the score
lacks: a span and a pitch range) leave out the logged notes there that no score note explains, from every note
score (results.unmissed): they can't be checked, and recall stays as it was. A hole in the song leaves the beat pair across it unscored, and the beat scores
are taken stretch by stretch. A sheet written in half time (its beats at half the tempo labels.json
validated by ear) is counted at the pulse heard: a beat is added between each two of the sheet's,
under the same chord.

The chord on each beat, best source first:
  placed chart  a chart's chords laid on the sheet's bars section by section (scripts/place_chords.py:
                chords.json's "placed" source); beats it marks X aren't scored. Recordings only: the
                rendered score plays the sheet's own notes, a tab's wrong voicing included
  score names   the chord names written in the sheet or chart (hearsight/reference.py), when they
                cover half the song's beats; beats without a name aren't scored
  score notes   else the chords of the score's notes without the voice, held across beats
                (study.label_chords, segments of 1-8 beats). Judging each beat alone sways: on the
                songs with written chords it changes root 1.51 times a bar (0.90 written, 0.85
                held) and agrees 75% with the names (83% held). Leaving out lead lines or
                weighting the bass doesn't help. Even so this is a weak reference: on these songs
                band mode gets 56% where community sections give it 86%. Use it to compare runs,
                not as an absolute: read chords on charts, score names and sections for that.
A score with a bass line alone gives no chords: its chord scores are absent, not low.

  keys   keys mode as live: the Analyzer on the notes the capture logged (capture.json), with the
         tempo found, and with the tempo given (the tempo a user would set: on a recording the one
         labels.json validated by ear, else the score's median)
  band   band mode's dump (models/band/live.py --dump, made here or reused with --reuse); system
         band-given runs it with --tempo set to the same given tempo

Scores:
  root            the chord on screen at each score beat's middle has the score's root (decided
                  for that beat; band mode: confirmed chords)
  chord           the same with the triad kind (beats with a major, minor, dim or aug chord)
  seventh         score names only: of the beats named with a 7, m7 or maj7, the share shown with
                  root, kind and seventh right (20 beats at least; a song named only in triads has none)
  seventh_plain   of the beats named as a plain major or minor, the share shown with a seventh added.
                  A beat whose notes hold a seventh isn't counted: there the plain name doesn't settle it
  root_real_time  the root with what the screen showed at that moment (guesses included)
  change_on_beat  band: of the score's root changes, the share where band mode's decided chords start
                  that root on the same beat (the nearest such start within 4 beats); change_near:
                  within one beat; change_early / change_late: 1-4 beats before / after (the rest:
                  not within 4 beats). Lost beats in root say how much, these say which way
  beat_f          beats within 70 ms of the score's (mir_eval)
  beat_place      band: of the score's beats, the share whose beat shown (within 70 ms) has the score's
                  place in the bar; bar_number: and the score's bar number, once band mode's count
                  (from its first beat) is offset by the one difference most beats share. Not on a
                  sheet written in half time (its bars aren't the ones heard)
  beat_cmlt      the share of beats on the right tempo and phase, within 17.5% of the beat
                  (mir_eval's CMLt); beat_amlt also accepts double, half and off-beat
  tempo_right     share of the time the tempo shown is within 8% of the score's local tempo (median
                  of 9 beats, so a placement's kink doesn't count)
  tempo_double    ... of twice it; tempo_half: half; tempo_one_half: 1.5x
  lines_per_bar   chord lines per bar of the score (each a new line in the terminal)
  notes_f1        keys mode's logged notes against the score's without the voice (same pitch,
                  onset within 80 ms; on a recording it means something for solo piano only, where
                  the score is the piece's notes: on a band mix the piano model hears the band)
  notes_precision    of keys mode's logged notes, the share some score part plays (the voice left out)
  notes_piano_recall of the piano's notes, the share logged: the tracks trust.json names as the record's piano
                  ("piano_parts"), else those whose name says piano (a drum kit or a guitar saved as program 0
                  isn't one). No piano part: absent. Each part's share logged is printed
  notes_piano_f1  that recall with the precision taken over the logged notes no other part explains: on a band
                  mix the piano model logs the band's notes too, and these aren't the piano's mistakes

--rendered scores the same on synthetic audio instead: the song's reference.mid rendered through
FluidSynth's General MIDI sounds (drums included; scripts/render_band.py's renderer), keys mode run
on it as on a file (live_piano.py --file --log) and band mode (live.py --file --dump), all in
<private>/out/reference_render/<song>/. The MIDI is its own answer (no placement): exact notes, beats, tempo
and chords for every song with a reference, recordings or not.

Usage:
  uv run scripts/score_eval.py my_song [--systems keys band band-given] [--reuse] [--record LABEL]
  uv run scripts/score_eval.py --all [--reuse] [--record LABEL]   every song with aligned.align.json
  uv run scripts/score_eval.py --rendered [my_song ...] [--reuse] [--record LABEL]   (no song: every reference.mid)
A song's scores are recorded when it is done, so a stopped run keeps what it finished.
"""

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import mido
import mir_eval
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from chart_eval import KIND, SEVENTHS, label_chord, same_chord, same_root, seventh_scores  # noqa: E402
from hearsight import chordfile, paths, reference, results as store, songs, study  # noqa: E402
from hearsight.analysis import Analyzer  # noqa: E402
from hearsight.live_piano import NoteEvent  # noqa: E402

RENDERED = paths.OUT / "reference_render"
FOLDERS = {}  # song -> folder with capture.wav, capture.json (--rendered)
MIN_NAMES = 0.5  # chord names are the reference when they cover this share of the scored beats
HELD_SEVENTH = 0.05  # share of a beat the score's notes hold a seventh for a plain name not to settle it


def folder(song):
    return FOLDERS.get(song) or songs.folder(song)


def render(song, reuse, keys=True):
    """The song's reference.mid as audio, with keys mode's notes (keys False: the audio alone, which placing a score
    needs; its notes come with the next render that asks). A render of an older reference.mid (a score replaced or
    laid out again) is moved to <private>/out/stale first, its notes and band dumps with it: none of them answer for the score."""
    import render_band
    out = RENDERED / song
    out.mkdir(parents=True, exist_ok=True)
    FOLDERS[song] = out
    score = (songs.folder(song) / "reference.mid").read_bytes()
    if (out / "reference.mid").exists() and (out / "reference.mid").read_bytes() != score:
        stale = paths.OUT / "stale" / f"reference_render_{song}"
        stale.mkdir(parents=True, exist_ok=True)
        for f in list(out.iterdir()):
            f.replace(stale / f.name)
    source = songs.folder(song) / "reference.mid"
    if not store.keep(out / "capture.wav", "render", [source], reuse=reuse):
        (out / "reference.mid").write_bytes(score)
        render_band.fluidsynth(out / "reference.mid", out / "capture.wav")
        store.stamp(out / "capture.wav", "render", [source])
    if keys and not store.keep(out / "capture.json", "keys", [out / "capture.wav"], reuse=reuse):
        subprocess.run(["uv", "run", "scripts/live_piano.py", "--file", str(out / "capture.wav"), "--log", str(out / "capture.json")],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        store.stamp(out / "capture.json", "keys", [out / "capture.wav"])


def placed_clock(ref, path):
    """True MIDI seconds -> the seconds align_score.read_midi counted in (one tempo for the whole
    file, the last set; its time maps start from those), by way of the ticks."""
    last = next(m.tempo for tr in reversed(mido.MidiFile(path).tracks) for m in reversed(tr) if m.type == "set_tempo")
    tmap = ref.tick_to_s
    ticks = np.array(tmap.ticks + [tmap.ticks[-1] + 10 ** 7], float)
    secs = np.array([tmap(t) for t in ticks])
    return lambda t: np.interp(t, secs, ticks) * last / 1e6 / tmap.tpq


def written_seventh(chord, notes, start, end):
    """The seventh a name writes; None if it writes none but the score's notes hold one on that beat."""
    if chord.seventh:
        return chord.seventh
    held = sum(max(0.0, min(n.offset, end) - max(n.onset, start)) for n in notes if (n.pitch - chord.root) % 12 in (10, 11))
    return None if held >= HELD_SEVENTH * (end - start) else ""


def timed_truth(song, ref):
    """The score's beats and notes where timed.mid has them (scripts/timed_score.py): each beat through the
    map of the stretch that holds it, nan where none does (a bar the recording doesn't play); a beat the record
    plays again (copies of a loop, timed_score.py "form") keeps its first place."""
    t = json.loads((songs.folder(song) / "timed.json").read_text(encoding="utf-8"))
    if t["source"] not in ("timed", "drums"):
        raise ValueError("trust.json reads timed.mid, but its notes are aligned.mid's now: hear it again")
    times = np.full(len(ref.beats), np.nan)
    for s in t["segments"]:
        inside = (ref.beats >= s["ren"][0]) & (ref.beats <= s["ren"][-1]) & np.isnan(times)
        times[inside] = np.interp(ref.beats[inside], s["ren"], s["rec"])
    return times, reference.read_midi(songs.folder(song) / "timed.mid")[0]


def placed_score(song, ref):
    """The score on the recording -> (each of ref's beats there, nan where the placed score doesn't hold
    it; its notes there; its bar lines there; the spans trust.json leaves out)."""
    skip = store.trust(songs.folder(song))[1]
    if store.trust(songs.folder(song))[0] == "timed":
        times, notes = timed_truth(song, ref)
        return times, notes, list(times[(ref.beat_in_bar == 0) & ~np.isnan(times)]), skip
    al = json.loads((songs.folder(song) / "aligned.align.json").read_text())
    clock = placed_clock(ref, songs.folder(song) / "reference.mid")
    moved = al.get("grid", {}).get("offset", 0.0)
    times = np.interp(clock(ref.beats), al["map"][0], al["map"][1]) + al.get("beat_shift", 0.0) + moved
    notes = reference.read_midi(songs.folder(song) / "aligned.mid")[0]
    moved_notes = moved + al.get("beat_shift", 0.0)
    for n in notes:
        n.onset, n.offset = n.onset + moved_notes, n.offset + moved_notes
    return times, notes, [b + moved for b in al["bars"]], skip


def placed_chords(song, ref):
    """The placed chart on each of ref's beats (the chord at its start): RefChord, or None (X, or no
    chord placed); None when the song has no placed chart."""
    spans = chordfile.placed(songs.folder(song))
    if spans is None:
        return None
    starts = np.flatnonzero(ref.beat_in_bar == 0)
    out = [None] * len(ref.beats)
    for bar, at, beats, name in spans:
        b0 = starts[bar - 1] + at
        out[b0:b0 + beats] = [None if name == "X" else reference.parse_name(name)] * len(out[b0:b0 + beats])
    return out


def score_truth(song, rendered=False):
    """(beats on the audio, [(beat middle, (root, kind) or None)], where the chords come from or
    None, score notes [(on, off, pitch, track)], bars, scored spans [(from, to)]). On a recording, the spans
    leave out what trust.json excludes and the bars the placed score doesn't hold: the beat pair across
    such a hole has no chord."""
    ref = reference.load(song)
    skip = []
    if rendered:
        times, notes = ref.beats, ref.notes
        # the grid of a partial transcription runs on past its music: only the bars that sound count
        heard = [n.onset for n in notes] + [t for t, _ in ref.drums]
        down = np.asarray(ref.downbeats)
        bars = list(down[max(np.searchsorted(down, min(heard), "right") - 1, 0):np.searchsorted(down, max(heard)) + 1])
    else:
        times, notes, bars, skip = placed_score(song, ref)
    lo, hi = bars[0], bars[-1]
    out = np.zeros(len(times), bool)
    for a, b, _ in skip:
        out |= (times >= a) & (times <= b)
    keep = np.flatnonzero((times >= lo) & (times <= hi) & ~out)
    keep = keep[np.concatenate([[True], np.diff(times[keep]) > 0.05])]   # beats squeezed into a skip
    beats = times[keep]
    mids = (beats[:-1] + beats[1:]) / 2
    dropped = out | np.isnan(times)
    hole = np.array([dropped[a + 1:b].any() for a, b in zip(keep, keep[1:])], bool)
    ends = np.r_[0, np.flatnonzero(hole) + 1, len(beats)]
    spans = [(beats[a], beats[b - 1]) for a, b in zip(ends, ends[1:]) if b - a > 1]
    placed = None if rendered else placed_chords(song, ref)     # rendered audio plays the sheet's own notes: they answer
    named = [placed[i] if placed else ref.chord_at((ref.beats[i] + ref.beats[i + 1]) / 2) for i in keep[:-1]]
    pitched = [n for n in notes if n.family != "voice"]
    if placed or sum(c is not None for c in named) >= MIN_NAMES * len(named):
        counted = [n for n in pitched if not n.between]
        chords = [None if c is None else (c.root, c.kind, written_seventh(c, counted, a, b)) for c, a, b in zip(named, beats, beats[1:])]
        source = "placed chart" if placed else "score names"
    elif all(n.family == "bass" for n in pitched):
        chords, source = [None] * len(mids), None
    else:
        prof, basses = study.beat_profiles(pitched, beats)
        found = study.label_chords(prof, basses, ref.beat_in_bar[keep], int(np.median(ref.beats_per_bar[keep])))
        chords, source = [None if c is None else (c.root, KIND.get(c.quality, "other")) for c in found[:-1]], "score notes"
    chords = [None if h else c for c, h in zip(chords, hole)]
    truth = list(zip(mids, chords))
    heard = None if rendered else heard_tempo(song)
    if heard and abs(heard * np.median(np.diff(beats)) / 60 / 2 - 1) < 0.08:
        # a sheet written in half time: the pulse heard falls between its beats, each holding its chord
        beats = np.sort(np.r_[beats, mids])
        truth = [x for (m, c), a, b in zip(truth, beats[::2], beats[2::2]) for x in (((a + m) / 2, c), ((m + b) / 2, c))]
    return (beats, truth, source, [(n.onset, n.offset, n.pitch, n.track) for n in pitched],
            [b for b in bars if any(x <= b <= y for x, y in spans)], spans)


def within(t, spans):
    """Which of the times t fall in the scored spans."""
    t = np.asarray(t, float)
    return np.any([(t >= a) & (t <= b) for a, b in spans], axis=0) if spans else np.zeros(len(t), bool)


def tempo_shares(bpms, beats, times):
    """Shares of the time the shown tempo is the score's local tempo, or twice, half, 1.5x it."""
    if not len(bpms):
        return {}
    gaps = np.diff(beats)
    steady = np.array([np.median(gaps[max(0, i - 4):i + 5]) for i in range(len(gaps))])
    local = 60 / np.interp(times, beats[1:], steady)
    r = np.asarray(bpms) / local
    return {k: float(np.mean(np.abs(r / m - 1) < 0.08)) for k, m in
            (("tempo_right", 1), ("tempo_double", 2), ("tempo_half", 0.5), ("tempo_one_half", 1.5))}


def scores(beats, truth, bars, est_beats, decided, shown_live, lines, spans):
    """decided / shown_live: functions time -> (root, kind) shown (decided for that beat / on screen then).
    The beat scores are taken span by span and weighted by their beats."""
    est = np.sort(np.asarray(est_beats))
    scored = [(t, c) for t, c in truth if c is not None]
    triads = [(t, c) for t, c in scored if c[1] in ("maj", "min", "dim", "aug")]
    parts = []
    for span in spans:
        ref, got = beats[within(beats, [span])], est[within(est, [span])]
        _, cmlt, _, amlt = mir_eval.beat.continuity(ref, got)
        parts.append((len(ref), mir_eval.beat.f_measure(ref, got), cmlt, amlt))
    w = np.array([p[0] for p in parts], float)
    f, cmlt, amlt = (float(np.dot(w, [p[k] for p in parts]) / w.sum()) for k in (1, 2, 3))
    out = {"beat_f": f, "beat_cmlt": cmlt, "beat_amlt": amlt, "lines_per_bar": lines / max(1, len(bars) - 1)}
    if scored:
        out["root"] = np.mean([same_root(decided(t), c) for t, c in scored])
        if shown_live:
            out["root_real_time"] = np.mean([same_root(shown_live(t), c) for t, c in scored])
    if triads:
        out["chord"] = np.mean([same_chord(decided(t), c) for t, c in triads])
    out.update(seventh_scores([(decided(t), c) for t, c in scored if len(c) > 2]))
    return out, len(scored)


def change_scores(beats, truth, decided):
    """change_on_beat, change_near, change_early, change_late (see the docstring) and the number of the
    score's root changes. decided: [(start, (root, kind) or None)] in time order."""
    root = lambda c: c[0] if c else None
    refs = [(k, root(c)) for k, ((_, p), (_, c)) in enumerate(zip(truth, truth[1:]), 1)
            if p is not None and c is not None and root(p) != root(c)]
    starts, last = [], object()
    for t, c in decided:
        if root(c) != last:
            starts.append((int(np.argmin(np.abs(beats - t))), root(c)))
            last = root(c)
    out = {"on": 0, "near": 0, "early": 0, "late": 0}
    for k, r in refs:
        offs = [i - k for i, x in starts if x == r and abs(i - k) <= 4]
        if not offs:
            continue
        o = min(offs, key=abs)
        out["on"] += o == 0
        out["near"] += abs(o) <= 1
        out["early" if o < 0 else "late"] += o != 0
    n = len(refs)
    return ({f"change_{'on_beat' if k == 'on' else k}": v / n for k, v in out.items()} if n else {}), n


def meter_truth(song, rendered, spans):
    """The score's beats on the audio inside the scored spans, with their place in the bar and their bar
    (from 1): (times, places, bars), or None for a sheet written in half time."""
    ref = reference.load(song)
    times = np.asarray(ref.beats if rendered else placed_score(song, ref)[0], float)
    heard = None if rendered else heard_tempo(song)
    if heard and abs(heard * np.nanmedian(np.diff(times)) / 60 / 2 - 1) < 0.08:
        return None
    ok = ~np.isnan(times)
    ok[ok] = within(times[ok], spans)
    return times[ok], ref.beat_in_bar[ok] + 1, np.cumsum(ref.beat_in_bar == 0)[ok]


def meter_scores(meter, shown):
    """beat_place and bar_number (see the docstring) and the number of beats: shown, band mode's beats
    [[time, bar, place in the bar, ...]]."""
    times, places, bars = meter
    if not len(times) or not shown:
        return {}, 0
    b = np.array([x[0] for x in shown])
    j = np.clip(np.searchsorted(b, times), 1, len(b) - 1)
    j = np.where(np.abs(b[j - 1] - times) <= np.abs(b[j] - times), j - 1, j)
    right = (np.abs(b[j] - times) <= 0.07) & (np.array([x[2] for x in shown])[j] == places)
    offset = np.array([x[1] for x in shown])[j] - bars
    common = Counter(offset[right]).most_common(1)
    return {"beat_place": right.mean(), "bar_number": (right & (offset == common[0][0])).mean() if common else 0.0}, len(times)


def run_keys(song, beats, truth, bars, spans, given=None):
    ev = json.loads((folder(song) / "capture.json").read_text())["events"]
    batches = {}
    for e in ev:
        batches.setdefault(round(e["emitted_at"], 2), []).append(
            NoteEvent(e["kind"], int(e["pitch"]), e["velocity"], e["time"], e["emitted_at"]))
    a = Analyzer(provisional=True)
    a.beats.fixed = given
    changes, bpms, times = [], [], []
    for now in sorted(batches):
        changes += a.update(batches[now], now)
        if a.beats.period and within([now], spans)[0]:
            bpms.append(60 / a.beats.period)
            times.append(now)
    firm = [c for c in changes if not c.provisional or c.refines]
    tf = np.array([c.time for c in firm])
    tl = np.array([c.time for c in changes])

    def at(arr, seq, t):
        i = np.searchsorted(arr, t) - 1
        c = seq[i].chord if i >= 0 else None
        return None if c is None or c.quality == " (bass)" else (c.root, KIND.get(c.quality, "other"), SEVENTHS.get(c.quality, ""))
    lines = int(within([c.time for c in changes if not c.refines], spans).sum())
    out, n = scores(beats, truth, bars, [t for _, t, _ in a.timeline], lambda t: at(tf, firm, t),
                    lambda t: at(tl, changes, t), lines, spans)
    out.update(tempo_shares(bpms, beats, np.array(times)))
    return out, n


def logged_notes(song, spans):
    """keys mode's logged note starts in the scored spans: [(onset, pitch)]."""
    ev = json.loads((folder(song) / "capture.json").read_text())["events"]
    return [(e["time"], int(e["pitch"])) for e in ev if e["kind"] == "on" and within([e["time"]], spans)[0]]


def note_pairs(ref, est):
    """mir_eval's one-to-one matching of [(onset, pitch)] lists: same pitch, onset within 80 ms -> [(ref i, est i)]."""
    if not ref or not est:
        return []
    iv = lambda xs: np.array([[on, on + 0.1] for on, _ in xs])
    hz = lambda xs: 440 * 2 ** ((np.array([p for _, p in xs], float) - 69) / 12)
    return mir_eval.transcription.match_notes(iv(ref), hz(ref), iv(est), hz(est), onset_tolerance=0.08, offset_ratio=None)


def keys_notes_f1(est, notes, spans):
    ref = [(on, p) for on, off, p, _ in notes if within([on], spans)[0]]
    if not est or not ref:
        return None
    n = len(note_pairs(ref, est))
    return 2 * n / (len(ref) + len(est))


def piano_tracks(tracks, named=None):
    """The score's tracks that are the record's piano: those trust.json names, else those whose name says piano
    (a family read from the program misleads: drum kits and guitars are often saved as program 0)."""
    return set(tracks) & set(named) if named is not None else {t for t in tracks if "piano" in t.lower()}


def part_scores(parts, est, piano):
    """keys mode's logged notes est [(onset, pitch)] against the score's parts {track: [(onset, pitch)]}, piano the
    tracks that are the record's piano. On a band mix the piano model also hears the other instruments: a note it
    logs that another part plays isn't a mistake, and the piano's notes are the ones it should find. ->
    ({notes_precision: share of the logged notes some part plays, notes_piano_recall: share of the piano's notes
    logged, notes_piano_f1: with the piano precision taken over the logged notes no other part explains},
    {track: share of its notes logged})."""
    heard = {t: len(note_pairs(v, est)) / len(v) for t, v in parts.items() if v}
    every = [x for v in parts.values() for x in v]
    out = {"notes_precision": len(note_pairs(every, est)) / len(est) if est and every else None,
           "notes_piano_recall": None, "notes_piano_f1": None}
    keys = [x for t, v in parts.items() if t in piano for x in v]
    if keys and est:
        got = note_pairs(keys, est)
        left = [e for i, e in enumerate(est) if i not in {j for _, j in got}]
        other = len(note_pairs([x for t, v in parts.items() if t not in piano for x in v], left))
        p, r = len(got) / max(1, len(est) - other), len(got) / len(keys)
        out.update(notes_piano_recall=r, notes_piano_f1=2 * p * r / (p + r) if p + r else 0.0)
    return out, heard


def run_band(song, beats, truth, bars, spans, reuse, bpm=None):
    """Band mode on the song's capture; bpm: the tempo set by the user (its own dump)."""
    dump = store.band_dump(song, song in FOLDERS, bpm is not None)
    wav, options = folder(song) / "capture.wav", ["--tempo", f"{bpm:.2f}"] if bpm else []
    if not store.keep(dump, "band", [wav], [*options, *store.band_args()], reuse):
        dump.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(store.band_live(wav, dump, *options), cwd=ROOT, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        store.stamp(dump, "band", [wav], [*options, *store.band_args()])
    d = json.loads(dump.read_text())
    dec = sorted(((x["time"], label_chord(x["label"])) for x in d["decisions"] if not x["provisional"]), key=lambda x: x[0])
    live = sorted(((x["shown"], label_chord(x["label"])) for x in d["decisions"]), key=lambda x: x[0])
    td, tl = np.array([t for t, _ in dec]), np.array([t for t, _ in live])
    at = lambda arr, seq, t: seq[np.searchsorted(arr, t) - 1][1] if np.searchsorted(arr, t) > 0 else None
    est = [b[0] for b in d["beats"]]
    lines = int(within([x["time"] for x in d["decisions"] if x["new_line"]], spans).sum())
    out, n = scores(beats, truth, bars, est, lambda t: at(td, dec, t), lambda t: at(tl, live, t), lines, spans)
    counts = {}
    got, counts["changes"] = change_scores(beats, truth, dec)
    out.update(got)
    meter = meter_truth(song, song in FOLDERS, spans)
    if meter is not None:
        got, counts["beats"] = meter_scores(meter, d["beats"])
        out.update(got)
    out["_n"] = {k: counts["changes"] if k.startswith("change_") else counts.get("beats") for k in out if k.startswith(("change_", "beat_place", "bar_number"))}
    e = np.array(est)
    times = e[8:]
    bpms = [60 / np.median(np.diff(e[i:i + 9])) for i in range(len(e) - 8)]
    sel = within(times, spans)
    out.update(tempo_shares(np.array(bpms)[sel], beats, times[sel]))
    return out, n


AREA = {"root": "chords", "chord": "chords", "seventh": "chords", "seventh_plain": "chords", "root_real_time": "chords", "change_on_beat": "chords", "change_near": "chords",
        "change_early": "chords", "change_late": "chords", "beat_place": "beats", "bar_number": "beats", "beat_f": "beats", "beat_cmlt": "beats", "beat_amlt": "beats",
        "lines_per_bar": "display", "tempo_right": "tempo", "tempo_double": "tempo", "tempo_half": "tempo",
        "tempo_one_half": "tempo", "notes_f1": "notes", "notes_precision": "notes", "notes_piano_recall": "notes",
        "notes_piano_f1": "notes"}


def heard_tempo(song):
    """The tempo labels.json has validated by ear (scripts/labels.py), or None: the tempo a user sets on
    a recording, where a sheet written in half time would give half of it."""
    f = songs.folder(song) / "labels.json"
    lab = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return lab.get("tempo") if "tempo" in lab.get("validated", []) else None


def evaluate(song, systems, reuse, set_="real"):
    rendered = set_ == "reference-render"
    beats, truth, source, notes, bars, spans = score_truth(song, rendered)
    roots = [c[0] if c else None for _, c in truth]
    changes = sum(1 for x, y in zip(roots, roots[1:]) if x != y) / max(1, len(bars) - 1)
    bpm = 60 / float(np.median(np.diff(beats)))
    print(f"{song}: score {beats[0]:.1f}-{beats[-1]:.1f} s, {bpm:.1f} bpm, {len(bars) - 1} bars, chords from {source or 'nowhere (a bass line alone)'}, "
          f"{changes:.2f} root changes per bar", flush=True)
    base = "midi" if rendered else "score"
    ref = source.replace("score", "midi") if rendered and source else source or base
    rows = [store.row(set_, song, "score", "chords", "root_changes_per_bar", changes, reference=ref, tool="score_eval")]
    given = bpm if rendered else heard_tempo(song) or bpm
    runs = []
    if "keys" in systems:
        runs += [("keys", "auto", run_keys(song, beats, truth, bars, spans)),
                 ("keys", "given", run_keys(song, beats, truth, bars, spans, given=60 / given))]
    if "band" in systems:
        runs.append(("band", "auto", run_band(song, beats, truth, bars, spans, reuse)))
    if "band-given" in systems:
        runs.append(("band", "given", run_band(song, beats, truth, bars, spans, reuse, given)))
    for mode, tempo, (out, n) in runs:
        counts = out.pop("_n", {})     # the change and meter scores count changes and beats, not chord beats
        if mode == "keys" and tempo == "auto":
            sp = spans if rendered else store.without(spans, store.trust(folder(song), notes=True)[1])
            parts = {}
            for on, _, p, t in notes:
                if within([on], sp)[0]:
                    parts.setdefault(t, []).append((on, p))
            est = logged_notes(song, sp)
            if not rendered:     # the notes of a part the score lacks can't be checked (trust.json, "missing_parts")
                est = store.unmissed(est, store.missing_parts(folder(song)), [x for v in parts.values() for x in v])
            out["notes_f1"] = keys_notes_f1(est, notes, sp)
            got, heard = part_scores(parts, est, piano_tracks(parts, None if rendered else store.piano_parts(folder(song))))
            out.update(got)
            print("  keys  parts heard: " + ", ".join(f"{t} {v:.0%}" for t, v in sorted(heard.items(), key=lambda x: -x[1])), flush=True)
        print(f"  {mode:<5} tempo {tempo:<6} " + "  ".join(f"{k} {v:.0%}" if k != "lines_per_bar" else f"{k} {v:.2f}"
                                                        for k, v in out.items() if v is not None), flush=True)
        rows += [store.row(set_, song, mode, AREA[k], k, v, counts.get(k, n if AREA[k] == "chords" else None), tempo=tempo,
                           reference=ref if AREA[k] == "chords" else base, tool="score_eval") for k, v in out.items()]
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*")
    ap.add_argument("--all", action="store_true", help="every song with a placed score (aligned.align.json)")
    ap.add_argument("--systems", nargs="+", default=["keys", "band"])
    ap.add_argument("--reuse", action="store_true", help="use the render and band dumps of an earlier run when present")
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    ap.add_argument("--rendered", action="store_true", help="on each reference.mid rendered to audio (<private>/out/reference_render/)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    FOLDERS.clear()   # a second call in one process would read a rendered song's dump for its recording
    def placed(d):
        if store.trust(d)[0] == "timed":
            return (d / "timed.mid").exists() and (d / "capture.json").exists()
        if not (d / "aligned.align.json").exists() or not (d / "capture.json").exists():
            return False
        a = json.loads((d / "aligned.align.json").read_text())
        return isinstance(a, dict) and "map" in a and not a.get("unreliable") and not store.placement_problem(a)
    every = songs.need()   # without the private songs: one line, and out
    names = args.songs or [d.name for d in every if ((d / "reference.mid").exists() if args.rendered else placed(d))]
    set_ = "reference-render" if args.rendered else "real"
    for song in names:
        try:
            if args.rendered:
                render(song, args.reuse)
            rows = evaluate(song, args.systems, args.reuse, set_)
        except Exception as e:   # a MIDI FluidSynth or the analysis can't take: say so, go on
            print(f"{song}: skipped ({type(e).__name__}: {e})", flush=True)
            store.gap(set_, song, f"{type(e).__name__}: {e}")
            continue
        store.gap(set_, song, None)
        if args.record:
            store.record(args.record, rows)


if __name__ == "__main__":
    main()
