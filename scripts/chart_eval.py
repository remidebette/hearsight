"""Score the live chord display on a real recording against a chord chart (bars + chords).

The chart is the "chart" source of <private>/songs/<song>/chords.json (hearsight/chordfile.py): the song
in bars, X = not scored. Chords may carry extensions (Dm9, G13, Cmaj9, Cmaj7#11, C6, Cadd9, C6/9,
Dm11); a "?" after a chord (G7?) leaves its extensions unscored, where the recording varies or
you're not sure.

The recording and the chart are aligned automatically: bar 1's start and the exact tempo are
the ones that maximise root agreement (tempo within ±1.5 bpm of the chart's). That lets the scored
system place the chart where it suits it, so a chart whose bars were placed on the recording and
heard right (chords.json's chart "bar_times") is scored on those times instead, the same for every
system, a drifting tempo included. Then, on every scored beat (at its middle):
  root      the shown chord's root is right (an augmented triad accepts any of its 3 notes)
  chord     root and triad kind right (major/minor/augmented/diminished; 7ths and bass ignored)
and lines per change = chord lines shown / chord changes in the chart (1.0 = no flicker; a
line that only rewrites the previous one is not counted). For band-live, also the bar counter
(shown beat in bar vs the chart's, and bars of the chart's length), the loop shown at the end,
and what the screen shows in real time (each chord from when it appeared, guesses included):
root right on the scored beats, and the delay from each change of root to the new root shown.
With --notes (band-live: models/band/live.py --notes, extensions from the notes heard), also the
extensions on screen, on the scored beats where root and triad are right:
  ext right   where the chart has extensions (Dm9), the same ones shown (a 13 and a 6 count alike)
  false ext   where the chart has none (Dm7), any shown (BTC's own 6ths included)

Systems:
  keys        keys mode, live simulation (piano model -> Analyzer), the default settings
  band        band mode's raw chord stream: models/band/run.py live windows (BTC chords)
  band-live   band mode's live display (models/band/live.py: beat-voted, held chords)

Usage:
  uv run scripts/chart_eval.py my_song [--systems keys band] [--chart FILE] [--record LABEL]
      [--early-frames N]   (band-live: mid-beat guesses, models/band/live.py --early-frames)
      [--notes]            (band-live: YourMT3+ notes add extensions, models/band/live.py --notes)
A song name takes capture.wav and chords.json from <private>/songs/<song>/ (hearsight/songs.py); an audio
path works too, with --chart (a chords.json).
"""

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import chordfile, chordname, paths, results as store, songs  # noqa: E402
from hearsight.harmony import CHORDS, EXTENDED, extensions_of  # noqa: E402

CHECKPOINT = ROOT / "data" / "note_F1=0.9677_pedal_F1=0.9186.pth"
KIND ={"": "maj", "7": "maj", "maj7": "maj", "6": "maj", "add9": "maj", "m": "min", "m7": "min", "m6": "min",
        "mmaj7": "min", "dim": "dim", "m7♭5": "dim", "dim7": "dim", "aug": "aug"}
MIR_KIND = {"maj": "maj", "7": "maj", "maj7": "maj", "maj6": "maj", "min": "min", "min7": "min", "min6": "min",
            "minmaj7": "min", "dim": "dim", "hdim7": "dim", "dim7": "dim", "aug": "aug"}  # minmaj7: as KIND's mmaj7
SEVENTHS = {"7": "7", "m7": "7", "min7": "7", "maj7": "maj7"}  # the Analyzer's qualities and BTC's, as RefChord writes them
MIN_SEVENTHS = 20  # beats, as a song with fewer says little


def parse_name(name):
    """'G#aug' / 'Am' / 'E7' / 'Dm9' / 'Cmaj7#11' -> (root pitch class, kind, extensions) or None.
    Extensions: the colour tones as intervals above the root ({2} for a 9th, {9} for a 6th or
    13th; empty for a plain triad or 7th), or None when the name ends with "?" (not scored).
    A slash bass ('Dm7/C') is ignored (scores are root and triad); 'Dmmaj7' counts as minor. The
    kind is hearsight/chordname.py's exact reading: a quality it does not name is 'other'."""
    c = chordname.read(name)
    return c and (c.root, c.scored_kind, None if c.guess else c.extensions)


def read_chart(path):
    """A chords.json or a song's folder -> (bpm, beats per bar, [(start beat, end beat, (root, kind)
    or None)]) from bar 1, beat 0."""
    bpm, bar, chords = chordfile.chart(path)
    starts = [(n - 1) * bar + at for n, at, _, _ in chords]
    return bpm, bar, [(s, s + beats, None if name == "X" else parse_name(name)) for s, (_, _, beats, name) in zip(starts, chords)]


class TimeMap:
    """Chart position (beats from bar 1, beat 0) <-> recording seconds: a steady tempo from bar 1's
    start, or the chart's heard bar starts (bar_times), each bar's beats spread evenly over it and
    the edge bars' length carried on past the ends."""

    def __init__(self, bar1_at, bpm, beats_per_bar=4, bar_times=None):
        self.bar1_at, self.bpm, self.per_bar = bar1_at, bpm, beats_per_bar
        self.bars = None if bar_times is None else np.asarray(bar_times, float)

    def at(self, pos):
        pos = np.asarray(pos, float)
        if self.bars is None:
            return self.bar1_at + pos * 60 / self.bpm
        k, b, last = pos / self.per_bar, self.bars, len(self.bars) - 1
        t = np.interp(k, np.arange(last + 1), b)
        t = np.where(k < 0, b[0] + k * (b[1] - b[0]), t)
        return np.where(k > last, b[-1] + (k - last) * (b[-1] - b[-2]), t)

    def beat(self, t):
        """The chart position at a recording time (the inverse of at())."""
        t = np.asarray(t, float)
        if self.bars is None:
            return (t - self.bar1_at) * self.bpm / 60
        b, last = self.bars, len(self.bars) - 1
        k = np.interp(t, b, np.arange(last + 1))
        k = np.where(t < b[0], (t - b[0]) / (b[1] - b[0]), k)
        return np.where(t > b[-1], last + (t - b[-1]) / (b[-1] - b[-2]), k) * self.per_bar


def same_root(est, ref):
    if est is None or ref is None:
        return False
    if ref[1] == "aug":
        return est[0] in {ref[0], (ref[0] + 4) % 12, (ref[0] + 8) % 12}
    return est[0] == ref[0]


def same_chord(est, ref):
    if not same_root(est, ref):
        return False
    if ref[1] == "aug":
        return est[1] == "aug"
    return est[1] == ref[1]


def seventh_scores(pairs):
    """[(shown, written)], each (root, kind, seventh): `seventh` of the beats written with a 7, m7 or
    maj7, the share shown with root, kind and seventh right; `seventh_plain` of the beats written as a
    plain major or minor, the share shown with a seventh added. Both are needed: always naming a
    seventh would win the first. Written None: the name doesn't settle it, not scored."""
    written = [(e, r) for e, r in pairs if r[1] in ("maj", "min") and r[2] in ("7", "maj7")]
    plain = [e for e, r in pairs if r[1] in ("maj", "min") and r[2] == ""]
    out = {}
    if len(written) >= MIN_SEVENTHS:
        out["seventh"] = float(np.mean([same_chord(e, r) and e[2] == r[2] for e, r in written]))
    if len(plain) >= MIN_SEVENTHS:
        out["seventh_plain"] = float(np.mean([e is not None and e[2] in ("7", "maj7") for e in plain]))
    return out


def run_keys(wav):
    """Keys mode as live; returns [(time shown, (root, kind) or None, is_new_line)]."""
    from hearsight.analysis import Analyzer
    from hearsight.live_piano import LivePianoTranscriber
    engine = LivePianoTranscriber(CHECKPOINT)
    analyzer = Analyzer(provisional=True)
    audio, _ = librosa.load(str(wav), sr=16000, mono=True)
    shown = []
    for i in range(0, len(audio), 320):
        for c in analyzer.update(engine.push(audio[i:i + 320]), engine.committed_time):
            chord = c.chord
            est = None if chord is None or chord.quality == " (bass)" else (chord.root, KIND.get(chord.quality, "other"))
            shown.append((c.time, est, not c.refines))
    return shown


def run_band(wav):
    out = paths.OUT / "chart_eval" / "band"
    subprocess.run(["uv", "run", "run.py", str(out), str(Path(wav).resolve()), "--mode", "window",
                    "--chord-hop", "0.25", "--chord-lookahead", "0.25"], cwd=ROOT / "models" / "band", check=True,
                   stdout=subprocess.DEVNULL)
    result = out / f"{Path(wav).stem}.json"   # run.py names its output after the file
    named = out / f"{songs.name(wav)}.json"
    result.replace(named)
    segs = json.loads(named.read_text())["chords"]
    return [(s, label_kind(label), True) for s, _, label in segs]


LIVE_EXTRA = {}


def chart_loop(spans):
    """The chart's loop length in beats: the smallest period over which the chord roots per beat
    repeat (95% of the comparable beats), or None."""
    roots = []
    for s, e, ref in spans:
        roots += [ref[0] if ref else None] * int(round(e - s))
    for p in range(2, 65):
        pairs = [(a, b) for a, b in zip(roots, roots[p:]) if a is not None and b is not None]
        if len(pairs) >= 2 * p and np.mean([a == b for a, b in pairs]) >= 0.95:
            return p
    return None


def meter_score(beats, tm, beats_per_bar, spans):
    """On the beats inside the chart, after alignment (tm: TimeMap): the share whose shown beat-in-bar
    is the chart's, the share of shown bars with the chart's length, and the share of beats where the
    loop shown has the chart's length."""
    start, end = tm.at(spans[0][0]), tm.at(spans[-1][1])
    inside = [(t, bar, beat, loop) for t, bar, beat, _, loop in beats if start <= t <= end]
    right = [beat == int(round(float(tm.beat(t)))) % beats_per_bar + 1 for t, _, beat, _ in inside]
    lengths = Counter(bar for _, bar, _, _ in inside)
    full = list(lengths.values())[1:-1]  # first and last bars may be cut by the span
    loop = chart_loop(spans)
    loop_ok = np.mean([n == loop for *_, n in inside]) if inside and loop else 0.0
    return ((np.mean(right) if right else 0.0), (np.mean([n == beats_per_bar for n in full]) if full else 0.0),
            loop, loop_ok)


LIVE_ARGS = []  # extra models/band/live.py options (--early-frames)


REUSE = [False]  # --reuse: band-live dumps of an earlier run are used when present


def run_band_live(wav):
    """Band mode's live display (beat-voted, held chords), as decided by models/band/live.py."""
    tag = "_".join(a.lstrip("-") for a in LIVE_ARGS)  # one dump per set of options
    # <private>/out/chart_eval/band_live, or BAND_DUMPS (replays set aside: results.band_dump)
    dump = store.band_dump(songs.name(wav)).parent / f"{songs.name(wav)}{'_' + tag if tag else ''}.json"
    if not store.keep(dump, "band", [wav], [*LIVE_ARGS, *store.band_args()], REUSE[0]):
        subprocess.run(store.band_live(wav, dump, *LIVE_ARGS), cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        store.stamp(dump, "band", [wav], [*LIVE_ARGS, *store.band_args()])
    data = json.loads(dump.read_text())
    LIVE_EXTRA[str(wav)] = data  # bar positions and loop, scored by meter_score()
    return [(d["time"], label_kind(d["label"]), d["new_line"]) for d in data["decisions"]]


def on_screen(decisions, tm, spans):
    """What the screen shows in real time (band-live: each chord from the stream time it
    appeared, guesses included): root right on the scored beats (at their middle, tm: TimeMap), and
    per chart change of root, the delay until the new root is first shown (within 4 beats; the rest
    count as missed)."""
    events = sorted(((d["shown"], parse_label(d["label"], d.get("name"))) for d in decisions), key=lambda e: e[0])
    times = np.array([t for t, _ in events])

    def at(t):
        i = np.searchsorted(times, t, side="right") - 1
        return events[i][1] if i >= 0 else None
    hits = [same_root(at(tm.at(b + 0.5)), ref) for s, e, ref in spans if ref for b in np.arange(s, e)]
    ext = Counter()  # extension beats: right / any shown / count; plain beats: false / count
    for s, e, ref in spans:
        if not ref or ref[2] is None:
            continue
        for b in np.arange(s, e):
            est = at(tm.at(b + 0.5))
            if not same_chord(est, ref):
                continue
            if ref[2]:
                ext.update(ext_beats=1, ext_right=est[2] == ref[2], ext_any=bool(est[2]))
            else:
                ext.update(plain_beats=1, false_ext=bool(est[2]))
    delays, missed = [], 0
    for (s0, e0, r0), (s1, e1, r1) in zip(spans, spans[1:]):
        if r1 is None or (r0 is not None and r0[0] == r1[0]):
            continue
        c, c4 = float(tm.at(s1)), float(tm.at(s1 + 4))
        first = next((t for t, est in events if c <= t <= c4 and same_root(est, r1)), None)
        if first is None:
            missed += 1
        else:
            delays.append(first - c)
    return float(np.mean(hits)), delays, missed, ext


def label_kind(label):
    """BTC label -> (root, kind) or None for no chord. The kind is MIR_KIND's: a quality it has none for
    (a sus chord) is 'other'."""
    c = chordname.read_label(label)
    return c and (c.root, MIR_KIND.get(c.quality, "other"))


def label_chord(label):
    """BTC label -> (root, kind, seventh) or None."""
    c = chordname.read_label(label)
    return c and (c.root, MIR_KIND.get(c.quality, "other"), SEVENTHS.get(c.quality, ""))


def parse_label(label, name=None):
    """BTC label (and the quality shown, with its extensions, when live.py sent one) ->
    (root, kind, extensions) or None."""
    c = chordname.read_label(label)
    if c is None:
        return None
    shown = name if name is not None else {"maj6": "6", "min6": "m6"}.get(c.quality, "")
    return c.root, MIR_KIND.get(c.quality, "other"), frozenset(extensions_of(shown) if shown in CHORDS or shown in EXTENDED else ())


def score(shown, bpm0, spans, beats_per_bar=4, bar_times=None):
    """Align (bar 1 time, bpm) on root agreement, or take the chart's heard bar_times, then score."""
    times = np.array([t for t, _, _ in shown])
    scored = [(s, e, ref) for s, e, ref in spans if ref is not None]
    beat_pos = np.array([b + 0.5 for s, e, _ in scored for b in np.arange(s, e)])
    refs = [ref for s, e, ref in scored for _ in np.arange(s, e)]
    # Which shown roots count as right on each scored beat (an augmented triad: any of its notes)
    allowed = np.zeros((len(refs), 13), bool)  # column 12: no chord shown
    for i, ref in enumerate(refs):
        for pc in ((ref[0], (ref[0] + 4) % 12, (ref[0] + 8) % 12) if ref[1] == "aug" else (ref[0],)):
            allowed[i, pc] = True
    shown_root = np.array([12 if e is None else e[0] for _, e, _ in shown])

    def roots_at(t):
        i = np.searchsorted(times, t, side="right") - 1
        return np.where(i >= 0, shown_root[np.clip(i, 0, None)], 12)

    if bar_times is not None:
        tm = TimeMap(bar_times[0], bpm0, beats_per_bar, bar_times)
    else:
        rows = np.arange(len(refs))
        best = (-1, bpm0, 0.0)
        for bpm in np.arange(bpm0 - 1.5, bpm0 + 1.5001, 0.05):
            offsets = np.arange(0, 30, 0.05)[:, None]
            t = offsets + beat_pos[None, :] * 60 / bpm
            hits = allowed[rows[None, :], roots_at(t)].sum(axis=1)
            k = int(np.argmax(hits))
            if hits[k] > best[0]:
                best = (int(hits[k]), bpm, float(offsets[k, 0]))
        _, bpm, offset = best
        fine_offsets = np.arange(offset - 0.1, offset + 0.1, 0.005)[:, None]
        hits = allowed[rows[None, :], roots_at(fine_offsets + beat_pos[None, :] * 60 / bpm)].sum(axis=1)
        tm = TimeMap(float(fine_offsets[int(np.argmax(hits)), 0]), bpm, beats_per_bar)
    t = tm.at(beat_pos)
    i = np.searchsorted(times, t, side="right") - 1
    ests = [shown[j][1] if j >= 0 else None for j in i]
    root_acc = np.mean([same_root(e, r) for e, r in zip(ests, refs)])
    chord_acc = np.mean([same_chord(e, r) for e, r in zip(ests, refs)])
    # Lines per real change, over the scored span
    start, end = tm.at(spans[0][0]), tm.at(spans[-1][1])
    lines = sum(1 for tt, _, new in shown if new and start <= tt <= end)
    changes = sum(1 for (s0, e0, r0), (s1, e1, r1) in zip(spans, spans[1:]) if (r0 and r0[:2]) != (r1 and r1[:2]))
    blocks = {}  # 8-bar block -> (hits, beats, chart chords, shown chords)
    for pos, e, r in zip(beat_pos, ests, refs):
        k = int(pos // 32)
        h, n, chart, seen = blocks.get(k, (0, 0, [], []))
        blocks[k] = (h + same_root(e, r), n + 1, chart + [r], seen + [e])
    return {"bpm": tm.bpm, "bar1_at": float(tm.at(0)), "map": tm, "heard": bar_times is not None, "root": root_acc, "chord": chord_acc,
            "lines_per_change": lines / max(changes, 1), "blocks": blocks}


NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]


def label(c):
    if c is None:
        return "-"
    return NAMES[c[0]] + {"maj": "", "min": "m", "aug": "aug", "dim": "dim"}.get(c[1], "?")


def runs(seq):
    out = []
    for x in map(label, seq):
        if not out or out[-1] != x:
            out.append(x)
    return " ".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song", help="song name (songs/<song>/ in the private folder) or audio file")
    ap.add_argument("--chart", type=Path, help="a chords.json with a chart (default: the song's)")
    ap.add_argument("--systems", nargs="+", default=["keys", "band"])
    ap.add_argument("--blocks", action="store_true", help="also show accuracy per 8-bar block")
    ap.add_argument("--early-frames", type=int, help="band-live: models/band/live.py --early-frames N (0: off)")
    ap.add_argument("--notes", action="store_true", help="band-live: models/band/live.py --notes (extensions from notes)")
    ap.add_argument("--live-args", nargs="+", default=[], help="band-live: more models/band/live.py options")
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    ap.add_argument("--reuse", action="store_true", help="band-live: use the dump of an earlier run with the same options")
    args = ap.parse_args()
    REUSE[:] = [args.reuse]
    sys.stdout.reconfigure(encoding="utf-8")
    if args.early_frames is not None:
        LIVE_ARGS[:] = ["--early-frames", str(args.early_frames)]
    if args.notes:
        LIVE_ARGS.append("--notes")
    LIVE_ARGS.extend(a for v in args.live_args for a in v.split())  # several in one: "--live-args=--early-frames 0 --no-provisional"
    args.audio = songs.file(args.song, "capture.wav")
    chart = args.chart or songs.file(args.song, "chords.json")
    bpm, beats_per_bar, spans = read_chart(chart)
    heard = chordfile.bar_times(chart)
    rows = []
    for system in args.systems:
        shown = {"keys": run_keys, "band": run_band, "band-live": run_band_live}[system](args.audio)
        r = score(shown, bpm, spans, beats_per_bar, heard)
        kw = dict(reference="chart", tool="chart_eval", options=f"{system} {' '.join(LIVE_ARGS)}".strip())
        mode = "keys" if system == "keys" else "band"
        add = lambda area, metric, v: rows.append(store.row("real", songs.name(args.audio), mode, area, metric, v, **kw))
        add("chords", "root", r["root"])
        add("chords", "chord", r["chord"])
        add("display", "lines_per_change", r["lines_per_change"])
        tempo = "heard bar times" if r["heard"] else f"{r['bpm']:.2f} bpm"
        print(f"{system:<5} bar 1 at {r['bar1_at']:.2f} s, {tempo}   root {r['root']:.1%}   "
              f"chord {r['chord']:.1%}   lines per change {r['lines_per_change']:.2f}", flush=True)
        extra = LIVE_EXTRA.get(str(args.audio))
        if system == "band-live" and extra:
            beat_ok, bars_ok, loop, loop_ok = meter_score(extra["beats"], r["map"], beats_per_bar, spans)
            print(f"      beat in bar right {beat_ok:.1%}   bars of {beats_per_bar} beats {bars_ok:.1%}   "
                  f"loop of {loop} beats shown {loop_ok:.1%} of the time", flush=True)
            add("beats", "beat_in_bar", beat_ok)
            add("chords", "loop_right", loop_ok)
            if "shown" in extra["decisions"][0]:
                live_root, delays, missed, ext = on_screen(extra["decisions"], r["map"], spans)
                print(f"      on screen in real time: root {live_root:.1%}   new root shown after "
                      f"{np.median(delays):.2f} s median, {np.percentile(delays, 90):.2f} s p90   "
                      f"({len(delays)} changes, {missed} not within 4 beats)", flush=True)
                add("chords", "root_real_time", live_root)
                add("delay", "new_root_s", float(np.median(delays)))
                if ext["ext_beats"] or ext["plain_beats"]:
                    eb, pb = max(ext["ext_beats"], 1), max(ext["plain_beats"], 1)
                    print(f"      extensions on screen (root and triad right): ext right {ext['ext_right'] / eb:.1%} "
                          f"(any shown {ext['ext_any'] / eb:.1%}) of {ext['ext_beats']} beats with extensions; "
                          f"false ext {ext['false_ext'] / pb:.1%} of {ext['plain_beats']} beats without", flush=True)
        if args.blocks:
            for k, (h, n, chart, seen) in sorted(r["blocks"].items()):
                if h / n < 0.9:
                    print(f"   bars {8 * k + 1:>3}-{8 * k + 8:<3} root {h / n:5.0%}   chart: {runs(chart):<22} shown: {runs(seen)}")
    if args.record:
        store.record(args.record, rows)


if __name__ == "__main__":
    main()
