"""Score the live chords on a real recording against reference sections found in it.

Some references give a song's sections (intro, verse, chorus...) with their chords in beats, but
not the whole song in order: the "community" source of <private>/songs/<song>/chords.json, or for a song
the community hasn't analysed, the "heard" one (a chord sheet timed on the recording; hearsight/chordfile.py).
Such a reference timed by band mode favours band mode until it is checked by ear.

Each section is looked for in the recording: at every tempo (the section's within ±3%, or half
or double it) and start time, the share of its beats where the chords shown by the aligning
system have its root (at beat middles). The best placements of all sections then claim the
recording in turn, best first, none overlapping another, while at least `--min-agree` of the
beats agree (sections that share chords, a chorus and its lead-out, take the stretches that fit
each best). Sections under `--min-beats` are skipped (two chords match almost anywhere). Every system is then scored on the same occurrences, on each beat's middle:
  root    the shown root is right
  chord   root and triad kind right (major / minor / diminished / augmented; sus and others
          count as their own kind, the bass is not scored)
  seventh, seventh_plain   as in chart_eval.seventh_scores. A plain name here may only mean nobody
          wrote the seventh and these sections have no notes to check it: read seventh_plain to
          compare runs, not as a count of errors
Finding the sections with one system's chords favours it a little; compare systems aligned on
the same one (`--align-with`), and on a whole chart (chart_eval.py) where there is one.
`--align-with score` finds them on the placed score instead (songs with trust.json only: heard
right): sections start on its bar lines, the beat is its beat, and they are found by the score's own
chords (score_eval.score_truth), so no system is favoured. Its limit is those chords: from the
notes they are a weak guess, and on the 23 heard songs it finds sections on 59% as many beats as
the band-live placement (none on 3 songs). Where sections share their chords it can name the wrong one
(a verse for a chorus), and a song whose notes give no chords (a bass line alone) finds none.

Systems:
  keys        keys mode as live, on the notes the piano model found in the file
              (`live_piano.py --file <private>/songs/SONG/capture.wav --log <private>/out/keys_notes/SONG.json`)
  band-live   band mode's live display (models/band/live.py --notes, as chart_eval.py runs it)

Usage:
  uv run scripts/section_eval.py my_song [--systems band-live keys] [--align-with band-live|keys|score]
      [--min-agree 0.6] [--min-beats 8] [--band-args "--hop-frames 1"] [--reuse] [--record LABEL]
      (--reuse: band mode's earlier dumps, if any)
"""

import argparse
import json
import sys
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import chart_eval  # noqa: E402
from hearsight import chordfile, chordname, paths, results as store, songs  # noqa: E402
from hearsight.analysis import Analyzer  # noqa: E402
from hearsight.live_piano import NoteEvent  # noqa: E402

BAND_ARGS = {"band-live": []}  # roots and chord kinds need no notes (--band-args "--notes" for extensions)


def run_keys(song):
    """[(time, (root, kind, seventh) or None)] shown by keys mode, replayed on its logged notes."""
    cached = paths.OUT / "keys_notes" / f"{song}.json"
    log = json.loads((cached if cached.exists() else songs.file(song, "capture.json")).read_text())
    batches = {}
    for e in log["events"]:
        batches.setdefault(round(e["emitted_at"], 2), []).append(
            NoteEvent(e["kind"], int(e["pitch"]), e["velocity"], e["time"], e["emitted_at"]))
    a, shown = Analyzer(provisional=True), []
    for now in sorted(batches):
        for c in a.update(batches[now], now):
            ch = c.chord
            shown.append((c.time, None if ch is None or ch.quality == " (bass)"
                          else (ch.root, chart_eval.KIND.get(ch.quality, "other"), chart_eval.SEVENTHS.get(ch.quality, ""))))
    return shown


def run_band(wav, system, reuse, extra=()):
    """[(time, (root, kind, seventh) or None)] of band mode's live display with the system's options."""
    chart_eval.LIVE_ARGS[:] = BAND_ARGS[system] + list(extra)
    tag = "_".join(a.lstrip("-") for a in chart_eval.LIVE_ARGS)
    dump = store.band_dump(songs.name(wav)).parent / f"{songs.name(wav)}{'_' + tag if tag else ''}.json"   # as chart_eval names it
    if not (reuse and dump.exists()):
        chart_eval.run_band_live(wav)
    return [(d["time"], chart_eval.label_chord(d["label"])) for d in json.loads(dump.read_text())["decisions"]]


def lookup(shown):
    """Shown chord at times t (array): (roots with 12 for none, list of chords)."""
    times = np.array([t for t, _ in shown])
    roots = np.array([12 if e is None else e[0] for _, e in shown])

    def at(t):
        i = np.searchsorted(times, t, side="right") - 1
        return np.where(i >= 0, roots[np.clip(i, 0, None)], 12), i
    return at


def section_beats(section):
    """[(beat from 0, (root, kind, seventh) or None)] for every beat of the section."""
    out = []
    for c in section["chords"]:
        name = None if c["name"] in ("N", "X") else chordname.read(c["name"])
        ref = name and (name.root, name.scored_kind, name.seventh)
        out += [(c["beat"] - 1 + k, ref) for k in range(int(c["beats"]))]
    return out


def placements(section, at, duration, min_agree):
    """[(agreement, start time, seconds per beat, end time)] where the section fits at least
    `min_agree`, any tempo and start (overlapping)."""
    beats = section_beats(section)
    pos = np.array([b + 0.5 for b, _ in beats])
    refs = [r for _, r in beats]
    ok = np.array([r is not None for r in refs])
    allowed = np.zeros((len(refs), 13), bool)
    for i, r in enumerate(refs):
        if r is not None:
            for pc in ((r[0], (r[0] + 4) % 12, (r[0] + 8) % 12) if r[1] == "aug" else (r[0],)):
                allowed[i, pc] = True
    candidates = []  # (agreement, start, period)
    for factor in (0.5, 1.0, 2.0):
        for bpm in section["bpm"] * factor * np.arange(0.97, 1.0301, 0.005):
            period = 60 / bpm
            length = (pos[-1] + 0.5) * period
            starts = np.arange(0, max(duration - length, 0) + 0.01, 0.05)
            if not len(starts):
                continue
            roots, _ = at(starts[:, None] + pos[None, :] * period)
            agree = (allowed[np.arange(len(refs))[None, :], roots] & ok[None, :]).sum(1) / max(ok.sum(), 1)
            keep = agree >= min_agree
            candidates += [(float(a), float(s), period, float(s + length)) for a, s in zip(agree[keep], starts[keep])]
    return candidates


def score_grid(song):
    """(the placed score's beats on the recording, the root of its chord on each beat, 12 for none,
    the scored spans): score_eval's truth, from the score's names or notes, on timed.mid or aligned.mid."""
    import score_eval
    beats, truth, _, _, bars, spans = score_eval.score_truth(song)
    down = np.flatnonzero(np.min(np.abs(beats[:, None] - np.asarray(bars)[None, :]), axis=1) < 1e-3)
    return beats, np.array([12 if c is None else c[0] for _, c in truth]), spans, down


def grid_placements(section, grid, min_agree):
    """placements() on the score's beats: [(agreement, first score beat, score beats per section beat,
    end)], starting on the score's bar lines. No system's chords are used, so no system is favoured;
    the score's own chords only have to be near enough (min_agree) to say where a section is."""
    beats, roots, _, down = grid
    sec = section_beats(section)
    pos = np.array([b + 0.5 for b, _ in sec])
    ok = np.array([r is not None for _, r in sec])
    want = np.array([12 if r is None else r[0] for _, r in sec])
    aug = np.array([r is not None and r[1] == "aug" for _, r in sec])
    bpm = 60 / np.median(np.diff(beats))
    step = min((0.5, 1.0, 2.0), key=lambda s: abs(np.log(s * section["bpm"] / bpm)))    # score beats per section beat
    starts = down[down <= len(roots) - (pos[-1] + 0.5) * step].astype(float)     # a section starts on a bar line
    if not len(starts):
        return []
    have = roots[np.clip(np.floor(starts[:, None] + pos[None, :] * step).astype(int), 0, len(roots) - 1)]
    d = (have - want[None, :]) % 12
    agree = (((d == 0) | (aug[None, :] & ((d == 4) | (d == 8)))) & (have < 12) & ok[None, :]).sum(1) / max(ok.sum(), 1)
    keep = agree >= min_agree
    return [(float(a), float(s), step, float(s + (pos[-1] + 0.5) * step)) for a, s in zip(agree[keep], starts[keep])]


def claim(sections, place):
    """{section index: [(start, period, agreement)]}: the best placements first (place(section) ->
    [(agreement, start, period, end)]), none overlapping an earlier one (of any section)."""
    cands = sorted(((a, s, p, e, i) for i, sec in enumerate(sections)
                    for a, s, p, e in place(sec)), reverse=True)
    taken, found = [], {i: [] for i in range(len(sections))}
    for a, s, p, e, i in cands:
        if all(e <= ts or s >= te for ts, te in taken):
            taken.append((s, e))
            found[i].append((s, p, a))
    return {i: sorted(v) for i, v in found.items()}


def beat_pairs(section, occurrences, shown, grid=None):
    """[(shown, written)] on every named beat of the occurrences, for one system's shown chords.
    grid: occurrences counted in the score's beats; a section beat outside the scored spans (a hole in
    the placed score, a span trust.json leaves out) isn't scored."""
    times = np.array([t for t, _ in shown])
    pairs = []
    for start, period, _ in occurrences:
        for b, ref in section_beats(section):
            if ref is None:
                continue
            x = start + (b + 0.5) * period
            if grid is not None:
                x = float(np.interp(x, np.arange(len(grid[0])), grid[0]))
                if not any(a <= x <= z for a, z in grid[2]):
                    continue
            i = np.searchsorted(times, x, side="right") - 1
            pairs.append((shown[i][1] if i >= 0 else None, ref))
    return pairs


def rates(beats):
    """(share of root right, share of chord right) of [(shown, written)]."""
    n = max(len(beats), 1)
    return sum(chart_eval.same_root(e, r) for e, r in beats) / n, sum(chart_eval.same_chord(e, r) for e, r in beats) / n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song", help="song name (songs/<song>/ in the private folder, with capture.wav and chords.json)")
    ap.add_argument("--systems", nargs="+", default=["band-live", "keys"])
    ap.add_argument("--align-with", help="system whose chords find the sections (default: the first)")
    ap.add_argument("--min-agree", type=float, default=0.6, help="share of a section's roots right to count it as found")
    ap.add_argument("--min-beats", type=int, default=8, help="skip sections shorter than this")
    ap.add_argument("--band-args", default="", help='more models/band/live.py options: "--hop-frames 1"')
    ap.add_argument("--reuse", action="store_true", help="band mode: use the dumps of an earlier run when present")
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    wav = songs.file(args.song, "capture.wav")
    duration = librosa.get_duration(path=str(wav))
    shown = {s: run_keys(args.song) if s == "keys" else run_band(wav, s, args.reuse, args.band_args.split())
             for s in args.systems}
    align = args.align_with or args.systems[0]
    sections = [sec for sec in chordfile.sections(songs.folder(args.song)) if len(section_beats(sec)) >= args.min_beats]
    grid = None
    if align == "score":
        if not (songs.folder(args.song) / "trust.json").exists():
            print(f"{args.song}: no trust.json, the placed score hasn't been heard: sections not placed on it")
            return
        grid = score_grid(args.song)
        found = claim(sections, lambda sec: grid_placements(sec, grid, args.min_agree))
    else:
        at = lookup(shown[align])
        found = claim(sections, lambda sec: placements(sec, at, duration, args.min_agree))
    pairs = {s: [] for s in args.systems}
    for i, section in enumerate(sections):
        occ = found[i]
        when = (lambda s: float(np.interp(s, np.arange(len(grid[0])), grid[0]))) if grid else (lambda s: s)
        where = ", ".join(f"{when(s):.0f} s ({a:.0%})" for s, _, a in occ) or "not found"
        line = f"{section['name']:<22} {len(section_beats(section)):>3} beats, found at {where}"
        if occ:
            for s in args.systems:
                beats = beat_pairs(section, occ, shown[s], grid)
                pairs[s] += beats
                r, c = rates(beats)
                line += f"\n    {s:<10} root {r:6.1%}   chord {c:6.1%}   ({len(beats)} beats)"
        print(line)
    where = "on the score's beats" if grid else f"aligned with {align}"
    print(f"\nall sections found ({where}):")
    for s, beats in pairs.items():
        r, c = rates(beats)
        sevenths = chart_eval.seventh_scores(beats)
        print(f"  {s:<10} root {r:6.1%}   chord {c:6.1%}   ({len(beats)} beats)  " + "  ".join(f"{k} {v:.1%}" for k, v in sevenths.items()))
    if args.record:
        rows = []
        for s, beats in pairs.items():
            if beats:
                kw = dict(reference=f"sections ({where})", tool="section_eval",
                          options=f"{s} {args.band_args}".strip() if s != "keys" else "")
                mode = "keys" if s == "keys" else "band"
                r, c = rates(beats)
                rows += [store.row("real", songs.name(wav), mode, "chords", k, v, len(beats), **kw)
                         for k, v in {"root": r, "chord": c, **chart_eval.seventh_scores(beats)}.items()]
        store.record(args.record, rows)


if __name__ == "__main__":
    main()
