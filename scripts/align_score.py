"""Warp a MIDI made from sheet music onto a recording: chroma DTW, then checks without GPU.

A sheet has no timing and OMR misreads shift bars, so a linear fit (scripts/midi_eval.py) is not
enough. Both sides become 12-bin chroma at 10 frames/s: the recording by librosa's CQT chroma,
the MIDI from its notes (each note fading over ~1 s, like a struck string). The MIDI is first
stretched to the recording's active span (above -40 dB of its peak), then dynamic time warping
(librosa.sequence.dtw, both ends pinned to that span) gives a path, smoothed over 1 s into an
increasing time map. Steps "free" allow pauses and skips (bars the sheet lacks or has extra);
"bounded" keep the local tempo within x0.5-x2. With --per-part, each track gets its own path
(parts recognised from separate PDFs can disagree by bars); otherwise all tracks move together.
--refine then sharpens the map on the notes the capture's log heard (`refine`): for solo piano,
from chroma frames to note onsets.
--linear places the sheet with one straight line instead (`linear`): for records at a steady tempo
(drum machines, click tracks), where the DTW slips by whole loops of a repeating progression. The
tempo factor (0.85-1.15) and start come from the chroma, the start is then tuned on the logged
notes (±0.6 s), and the drum tracks are checked against the recording's attacks: if they fit half a
beat later, the beat is there (`beat_shift`: a riff written on the beat, played off the drums). If no
pitched part's notes clearly beat their floor (2x and +5 points), the placement is marked
`unreliable` and scripts/score_eval.py skips it.
Limits: chroma can't tell repeats of a loop apart, so a part can slip by whole loops where the
harmony repeats, and sparse parts (a melody alone) give a weak path against the full mix.

Checks (printed per part):
  bars ok    share of the sheet's bars whose chroma fits the recording better untransposed than
             in any of the 11 other keys (chance: about 1 in 12)
  bar line   with --bar1/--bpm (the grid scripts/chart_eval.py finds for the song's chord chart):
             median distance of the warped bar lines to the chart's, in beats (0-2; 1 = random)
  root       the share of chart beats where the MIDI's own chord (best major/minor triad of its
             notes) has the chart's root (weak for extended chords: Dm9 reads as F)
  notes      share of the MIDI's notes that the capture's logged notes (live_piano.py --log)
             have, same note name in any octave, onset within 80 ms; "floor" is the median of
             the same with the part shifted 0.2-1 s either way. Calibration: a real song's MIDI,
             linearly aligned, gets 24-25% against a 15-19% floor on its main tracks (the
             logged notes are keys mode's, noisy on a band mix)
Note content is never printed.

Usage (main environment):
  uv run scripts/align_score.py my_song [--per-part] [--steps free|bounded]
      [--bar1 4.0 --bpm 87.95] [--skip-track NAME] [--refine | --linear]
      reads the song's capture.wav, reference.mid, capture.json (notes check) and chords.json's chart
      (root check, with --bar1/--bpm); writes aligned.mid and aligned.align.json (the checks, the time map
and the sheet's bar lines on the recording)
  uv run scripts/align_score.py --audio x.wav --midi x.mid --out y.mid [--log x.json] [--chart chords.json]
"""

import argparse
import json
import sys
from pathlib import Path

import librosa
import mido
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from chart_eval import read_chart  # noqa: E402
from hearsight import chordfile, songs  # noqa: E402

SR, HOP = 16000, 1600  # 10 frames/s
FPS = SR / HOP
DECAY = 1.0  # s, fade of a note's weight in the MIDI chroma


def read_midi(path):
    """(tracks [(name, program or None, [(on s, off s, pitch, velocity)])], bar starts in s)."""
    mid = mido.MidiFile(path)
    tempo, sigs, tracks = 500000, [], []
    for tr in mid.tracks:
        t = 0
        for m in tr:
            t += m.time
            if m.type == "set_tempo":
                tempo = m.tempo  # sheet MIDIs have one tempo
            elif m.type == "time_signature":
                sigs.append((t, m.numerator, m.denominator))
    sec = tempo / 1e6 / mid.ticks_per_beat
    for tr in mid.tracks:
        t, on, notes, prog = 0, {}, [], None
        for m in tr:
            t += m.time
            if m.type == "program_change":
                prog = m.program
            elif m.type == "note_on" and m.velocity > 0:
                on[m.note] = (t, m.velocity)
            elif m.type in ("note_off", "note_on") and m.note in on:
                t0, v = on.pop(m.note)
                notes.append((t0 * sec, t * sec, m.note, v))
        if notes:
            tracks.append((tr.name, prog, sorted(notes)))
    end = max(n[1] for _, _, ns in tracks for n in ns)
    sigs = sigs or [(0, 4, 4)]
    bars, k = [], 0
    t = sigs[0][0] * sec
    while t < end:
        while k + 1 < len(sigs) and sigs[k + 1][0] * sec <= t + 1e-6:
            k += 1
        bars.append(t)
        t += sigs[k][1] * 4 / sigs[k][2] * mid.ticks_per_beat * sec
    return tracks, np.array(bars)


def unit(c):
    return c / (np.linalg.norm(c, axis=0, keepdims=True) + 1e-9)


def audio_chroma(y):
    c = np.log1p(10 * librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=HOP, bins_per_octave=36))
    c[:, c.sum(0) < 1e-6] = 1e-3  # digital silence: flat, as in notes_chroma
    return unit(c)


def notes_chroma(notes, n_frames):
    c = np.zeros((12, n_frames))
    for on, off, pitch, vel in notes:
        a, b = int(on * FPS), max(int(on * FPS) + 1, int(off * FPS))
        b = min(b, n_frames)
        if a >= n_frames or b <= 0:
            continue
        lo = max(a, 0)  # a note sounding since before the window: its fade so far still counts
        c[pitch % 12, lo:b] += vel / 127 * np.exp(-np.arange(lo - a, b - a) / FPS / DECAY)
    c = np.log1p(10 * c)
    c[:, c.sum(0) == 0] = 1e-3  # silence: flat, so cosine is defined
    return unit(c)


def active_span(y):
    """(start s, end s) of the recording above -40 dB of its peak."""
    rms = librosa.feature.rms(y=y, frame_length=2 * HOP, hop_length=HOP)[0]
    on = np.flatnonzero(rms > rms.max() * 0.01)
    return on[0] / FPS, (on[-1] + 1) / FPS


STEPS = {  # (steps (MIDI, recording), weights): "free" allows pauses and jumps over missing bars,
    # "bounded" keeps the local tempo within x0.5-x2 of the stretched sheet (weights ~ path length)
    "free": (np.array([[1, 1], [0, 1], [1, 0]]), np.array([1.0, 1.0, 1.0])),
    "bounded": (np.array([[1, 1], [2, 1], [1, 2]]), np.array([2.0, 3.0, 3.0])),
}


def warp(notes, audio_c, span, steps="free"):
    """Time map MIDI s -> recording s (as two arrays for np.interp): the MIDI is stretched to the
    recording's active span, then a DTW with both ends pinned to that span."""
    end = max(n[1] for n in notes)
    stretch = (span[1] - span[0]) / end
    scaled = [(a * stretch, b * stretch, p, v) for a, b, p, v in notes]
    n = int(end * stretch * FPS) + 1
    midi_c = notes_chroma(scaled, n)
    lo, hi = int(span[0] * FPS), min(audio_c.shape[1], int(span[1] * FPS) + 1)
    sigma, weights = STEPS[steps]
    _, wp = librosa.sequence.dtw(C=1 - midi_c.T @ audio_c[:, lo:hi], step_sizes_sigma=sigma,
                                 weights_mul=weights)
    wp = wp[::-1] + [0, lo]
    on_path = np.unique(wp[:, 0])
    j = np.interp(np.arange(n), on_path, [wp[wp[:, 0] == i, 1].mean() for i in on_path])
    j = np.maximum.accumulate(np.convolve(np.pad(j, 5, mode="edge"), np.ones(11) / 11, "valid"))
    return np.arange(n) / FPS / stretch, j / FPS


def apply(notes, tmap):
    src, dst = tmap
    return [(float(np.interp(a, src, dst)), float(np.interp(b, src, dst)), p, v) for a, b, p, v in notes]


def bars_ok(notes, bars, tmap, audio_c):
    """Share of bars whose warped MIDI chroma fits the recording best untransposed."""
    src, dst = tmap
    ok = total = 0
    n_audio = audio_c.shape[1]
    end = max(n[1] for n in notes)
    for a, b in zip(bars, list(bars[1:]) + [end]):
        frames = np.arange(int(a * FPS), int(b * FPS))
        if len(frames) == 0:
            continue
        inside = [(on - a, off - a, p, v) for on, off, p, v in notes if on < b and off > a]
        if not inside:
            continue
        mc = notes_chroma(inside, len(frames))
        j = np.clip((np.interp(frames / FPS, src, dst) * FPS).astype(int), 0, n_audio - 1)
        ac = audio_c[:, j]
        sims = [np.mean(np.sum(np.roll(mc, k, axis=0) * ac, axis=0)) for k in range(12)]
        ok += int(np.argmax(sims) == 0)
        total += 1
    return ok / max(1, total), total


TRIADS = [(r, kind, unit(np.array([[1.0 if (pc - r) % 12 in iv else 0.0] for pc in range(12)]))[:, 0])
          for r in range(12) for kind, iv in (("maj", {0, 4, 7}), ("min", {0, 3, 7}))]


def chart_checks(notes, bars, tmap, bar1, bpm, chart):
    """(median |bar line - chart bar line| in beats, share of chart beats with the chart's root)."""
    beat = 60 / bpm
    starts = np.interp(bars, *tmap)
    dist = np.abs(((starts - bar1) / beat + 2) % 4 - 2)  # to the nearest chart bar line
    root_ok = n = 0
    if chart:
        _, _, spans = read_chart(chart)
        for s, e, ref in spans:
            if ref is None:
                continue
            for b in np.arange(s, e):
                a = bar1 + b * beat
                c = np.zeros(12)
                for on, off, p, v in notes:
                    lo, hi = max(on, a), min(off, a + beat)
                    if hi > lo:
                        c[p % 12] += hi - lo
                if c.sum() == 0:
                    continue
                c = unit(c[:, None])[:, 0]
                best = max(TRIADS, key=lambda t: float(t[2] @ c))
                root_ok += int(best[0] == ref[0])
                n += 1
    return float(np.median(dist)), (root_ok / n if n else None)


def logged_onsets(path):
    events = json.loads(Path(path).read_text())["events"]
    on = np.array([[e["time"], int(round(e["pitch"])) % 12] for e in events if e["kind"] == "on"])
    return [np.sort(on[on[:, 1] == pc, 0]) for pc in range(12)]


def note_hits(notes, onsets, shift=0.0, tol=0.08):
    hit = 0
    for on, _, p, _ in notes:
        t = onsets[p % 12]
        k = np.searchsorted(t, on + shift)
        near = [abs(t[i] - on - shift) for i in (k - 1, k) if 0 <= i < len(t)]
        hit += bool(near) and min(near) <= tol
    return hit / max(1, len(notes))


def refine(notes, tmap, path, window=2.0, rounds=(0.3, 0.15)):
    """Sharpen a chroma time map with the notes the capture's log heard (same pitch): each note
    of the MIDI that has a heard onset of its pitch near its warped time gives an offset; the
    median offset over the notes within `window` s (MIDI time) moves the map there, kept
    increasing. Two rounds, the second with a tighter search. For a part the note model hears
    well (solo piano), this takes the map from chroma frames (0.1 s) to note onsets."""
    events = json.loads(Path(path).read_text())["events"]
    heard = {}
    for e in events:
        if e["kind"] == "on":
            heard.setdefault(int(round(e["pitch"])), []).append(e["time"])
    heard = {p: np.sort(t) for p, t in heard.items()}
    src, dst = (np.asarray(a, float) for a in tmap)
    for tol in rounds:
        pairs = []
        for on, _, p, _ in notes:
            t, w = heard.get(p), float(np.interp(on, src, dst))
            if t is None:
                continue
            k = np.searchsorted(t, w)
            near = [t[i] for i in (k - 1, k) if 0 <= i < len(t) and abs(t[i] - w) <= tol]
            if near:
                pairs.append((on, min(near, key=lambda x: abs(x - w)) - w))
        if len(pairs) < 10:
            break
        pairs = np.array(sorted(pairs))
        shift = np.array([np.median(pairs[np.abs(pairs[:, 0] - s) <= window / 2, 1])
                          if np.any(np.abs(pairs[:, 0] - s) <= window / 2) else np.nan for s in src])
        ok = ~np.isnan(shift)
        shift = np.interp(src, src[ok], shift[ok])
        dst = np.maximum.accumulate(dst + shift)
    return src, dst


def linear(notes, audio_c, onsets, drums, y, beat_s):
    """(time map as two points, beat shift s, line) for a steady-tempo record: see the docstring."""
    end = max(n[1] for n in notes)
    best = (-1.0, 1.0, 0.0)
    for k in np.arange(0.85, 1.151, 0.0025):
        n = int(end * k * FPS) + 1
        if n >= audio_c.shape[1] + 30 * FPS:   # much longer than the recording
            continue
        mc = notes_chroma([(a * k, b * k, p, v) for a, b, p, v in notes], n)[:, : audio_c.shape[1] - 1]
        sim = sum(np.correlate(audio_c[i], mc[i], mode="valid") for i in range(12)) / mc.shape[1]
        i = int(np.argmax(sim))
        if sim[i] > best[0]:
            best = (float(sim[i]), float(k), i / FPS)
    _, k, o = best
    if onsets:
        o = max((note_hits([(a * k + x, b * k + x, p, v) for a, b, p, v in notes], onsets), x)
                for x in np.arange(o - 0.6, o + 0.6, 0.01))[1]
    shift = 0.0
    if drums:
        env = librosa.onset.onset_strength(y=y, sr=SR, hop_length=160)
        env = (env - env.mean()) / env.std()

        def strength(x):
            idx = np.array([int((a * k + x) * 100) for a, b, p, v in drums])
            idx = idx[(idx >= 0) & (idx < len(env))]
            return float(env[idx].mean()) if len(idx) else 0.0
        def near(c):   # drum hits are sharp: the best start within 80 ms of c
            return max((strength(x), x) for x in np.arange(c - 0.08, c + 0.085, 0.01))
        at = near(o)
        half = max(near(o + 0.5 * beat_s * k), near(o - 0.5 * beat_s * k))
        drum_fit = (round(at[0], 2), round(half[0], 2))
        if half[0] > 1.5 * max(at[0], 0.05):
            shift = float(half[1] - o)
    else:
        drum_fit = None
    return (np.array([0.0, end]), np.array([o, o + k * end])), shift, (k, o, drum_fit)


def write_midi(path, tracks):
    mid = mido.MidiFile(ticks_per_beat=480)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=500000, time=0)]))
    tick = 960  # per second at 120 bpm
    for ch, (name, prog, notes) in enumerate(tracks):
        # past 15 pitched tracks, channels are shared (and with them a program: only for listening)
        ch = 9 if prog is None and "drum" in name.lower() else ch % 15 + (ch % 15 >= 9)
        tr = mido.MidiTrack([mido.MetaMessage("track_name", name=name, time=0)])
        if prog is not None:
            tr.append(mido.Message("program_change", program=prog, channel=ch, time=0))
        ev = sorted([(round(a * tick), 1, p, v) for a, b, p, v in notes] +
                    [(round(max(b, a + 0.02) * tick), 0, p, 0) for a, b, p, v in notes])
        last = 0
        for t, kind, p, v in ev:
            tr.append(mido.Message("note_on" if kind else "note_off", note=p, velocity=v, channel=ch,
                                   time=t - last))
            last = t
        mid.tracks.append(tr)
    mid.save(path)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("song", nargs="?", help="song name (songs/<song>/ in the private folder) or folder")
    ap.add_argument("--audio", type=Path)
    ap.add_argument("--midi", type=Path, help="MIDI from scripts/sheet_to_midi.py (bars on track 0)")
    ap.add_argument("--out", type=Path, help="aligned MIDI to write")
    ap.add_argument("--per-part", action="store_true", help="one time map per track")
    ap.add_argument("--steps", choices=list(STEPS), default="free")
    ap.add_argument("--log", type=Path, help="the capture's log (live_piano.py --log) for the note check")
    ap.add_argument("--chart", type=Path)
    ap.add_argument("--bar1", type=float, help="chart bar 1 in the recording, s")
    ap.add_argument("--bpm", type=float)
    ap.add_argument("--skip-track", action="append", default=[], help="leave out tracks containing NAME")
    ap.add_argument("--refine", action="store_true",
                    help="sharpen the map with the notes the capture's log heard (solo piano: to note onsets)")
    ap.add_argument("--linear", action="store_true", help="one straight line, for a record at a steady tempo")
    args = ap.parse_args(argv)
    if args.song:
        f = lambda kind: songs.file(args.song, kind)  # noqa: E731
        args.audio, args.midi, args.out = args.audio or f("capture.wav"), args.midi or f("reference.mid"), args.out or f("aligned.mid")
        args.log = args.log or (f("capture.json") if f("capture.json").exists() else None)
        args.chart = args.chart or (f("chords.json") if chordfile.has_chart(songs.folder(args.song)) and args.bar1 is not None else None)
    if not (args.audio and args.midi and args.out):
        ap.error("give a song, or --audio, --midi and --out")

    y, _ = librosa.load(args.audio, sr=SR, mono=True)
    audio_c = audio_chroma(y)
    span = active_span(y)
    tracks, bars = read_midi(args.midi)
    tracks = [t for t in tracks if not any(s.lower() in t[0].lower() for s in args.skip_track)]
    onsets = logged_onsets(args.log) if args.log else None
    sheet_bpm = 60 / ((bars[1] - bars[0]) / 4) if len(bars) > 1 else 120

    beat_shift, fit = 0.0, None
    if args.linear:
        drum_names = {tr.name for tr in mido.MidiFile(args.midi).tracks if any(m.type == "note_on" and m.channel == 9 for m in tr)}
        pitched = [n for name, _, ns in tracks if name not in drum_names for n in ns]
        drums = [n for name, _, ns in tracks if name in drum_names for n in ns]
        tempo = next((m.tempo for tr in mido.MidiFile(args.midi).tracks for m in tr if m.type == "set_tempo"), 500000)
        tmap, beat_shift, fit = linear(pitched, audio_c, onsets, drums, y, tempo / 1e6)
        maps = [tmap] * len(tracks)
    elif args.per_part:
        maps = [warp(notes, audio_c, span, args.steps) for _, _, notes in tracks]
    else:
        maps = [warp([n for _, _, ns in tracks for n in ns], audio_c, span, args.steps)] * len(tracks)
    if args.refine and args.log:
        if args.per_part:
            maps = [refine(notes, m, args.log) for (_, _, notes), m in zip(tracks, maps)]
        else:
            maps = [refine([n for _, _, ns in tracks for n in ns], maps[0], args.log)] * len(tracks)

    how = (f"a straight line: x{fit[0]:.4f}, sheet start at {fit[1]:.2f} s" + (f", beat {beat_shift:+.2f} s off the sheet's (drums)" if beat_shift else "")
           if fit else f"{'one map per part' if args.per_part else 'one map for all parts'}, {args.steps} steps"
           + (", refined on the logged notes" if args.refine and args.log else ""))
    print(f"{songs.name(args.audio)}: active {span[0]:.1f}-{span[1]:.1f} s; sheet {len(bars)} bars at {sheet_bpm:g} bpm; {how}")
    head = f"  {'part':24s} {'bars ok':>8s}"
    if args.bar1 is not None:
        head += f" {'bar line':>9s}" + (f" {'root':>6s}" if args.chart else "")
    if onsets:
        head += f" {'notes':>6s} {'floor':>6s}"
    print(head + "   first bar at   last bar at")
    out_tracks, report = [], []
    shifts = [s for s in np.arange(-1.0, 1.01, 0.1) if abs(s) > 0.15]
    for (name, prog, notes), tmap in zip(tracks, maps):
        warped = [(max(a, 0.0), b, p, v) for a, b, p, v in apply(notes, tmap) if b > 0]   # before the recording: cut
        out_tracks.append((name, prog, warped))
        share, n_bars = bars_ok(notes, bars, tmap, audio_c)
        line, r = f"  {name[:24]:24s} {100 * share:7.0f}%", {"part": name, "bars_ok": share, "bars": n_bars}
        if args.bar1 is not None:
            dist, root = chart_checks(warped, bars, tmap, args.bar1, args.bpm, args.chart)
            line += f" {dist:6.2f} bt"
            r.update(bar_line_beats=dist, chart_root=root)
            if args.chart:
                line += f" {100 * root:5.0f}%" if root is not None else "      -"
        if onsets:
            hit, floor = note_hits(warped, onsets), float(np.median([note_hits(warped, onsets, s) for s in shifts]))
            line += f" {100 * hit:5.0f}% {100 * floor:5.0f}%"
            r.update(notes=hit, notes_floor=floor)
        b = np.interp(bars, *tmap)
        print(f"{line}   {b[0]:8.1f} s   {b[-1]:8.1f} s")
        report.append(r)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    write_midi(args.out, out_tracks)
    # The time map (MIDI s -> recording s, of the first part) and the sheet's bar lines on the
    # recording: what scoring a mode against the sheet needs (beats, bars, local tempo)
    src, dst = maps[0]
    info = {"parts": report, "map": [list(map(float, src)), list(map(float, dst))],
            "bars_midi": list(map(float, bars)), "bars": list(map(float, np.interp(bars, src, dst)))}
    if fit:
        info.update(linear={"factor": fit[0], "start": fit[1], "drums": fit[2]}, beat_shift=beat_shift)
        clear = [r for r in report if "notes" in r and r["notes"] >= max(2 * r["notes_floor"], r["notes_floor"] + 0.05)]
        if onsets and not clear:
            info["unreliable"] = "no part's notes clearly above chance on a straight line"
            print("  unreliable: no part's notes clearly above chance")
    args.out.with_suffix(".align.json").write_text(json.dumps(info, indent=1))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
