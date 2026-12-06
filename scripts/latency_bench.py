"""Latency and accuracy benchmark of the keys-mode live chain, fed like live audio (no playback).

Notes (MAESTRO test pieces in data/maestro):
  F1                note F1 (onset within 50 ms), as scripts/window_test.py
  stream lag        audio received after a note's onset when the note is emitted (algorithmic delay)
  step compute      per 0.1 s step: model (CUDA graph + copy; on a Mac, Core ML) and post-processing, median / p95
Chords (rendered progressions from scripts/chord_test.py, in out/chord_test; none rendered: no chord scores):
  chord lag         from a real chord change to the first time its root is shown (stream time of
                    emission, so it includes the engine lag and the chord tracker's beat wait)
  root accuracy     as chord_test.py, after the first loop

Each step is timed; wall-clock lag adds capture buffering (~20-40 ms) and the step compute.

Usage:
  uv run scripts/latency_bench.py [--lookahead 0.1] [--label NAME] [--provisional] [--record LABEL]
"""

import argparse
import json
import sys
import time
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from chord_test import PROGRESSIONS, score_notes  # noqa: E402
from hearsight.analysis import Analyzer  # noqa: E402
from hearsight.live_piano import LivePianoTranscriber  # noqa: E402
from window_test import Tally, read_midi_notes  # noqa: E402

CHECKPOINT = ROOT / "data" / "note_F1=0.9677_pedal_F1=0.9186.pth"
BLOCK = 320  # 20 ms, as the capture


def feed(engine, audio, on_events=None):
    engine.reset()
    events = []
    for i in range(0, len(audio) + 16000, BLOCK):
        b = audio[i:i + BLOCK]
        if len(b) < BLOCK:
            b = np.pad(b, (0, BLOCK - len(b)))
        ev = engine.push(b)
        events += ev
        if on_events:
            on_events(ev)
    return events


def notes_bench(engine):
    tally, lags, model_ms, post_ms = Tally(), [], [], []
    for wav in sorted((ROOT / "data" / "maestro").glob("*.wav")):
        audio, _ = librosa.load(str(wav), sr=16000, mono=True)
        events = feed(engine, audio)
        ons = [e for e in events if e.kind == "on"]
        tally.add(read_midi_notes(wav.with_suffix(".midi")), [(e.time, e.time + 0.1, e.pitch) for e in ons])
        lags += [e.emitted_at - e.time for e in ons]
        model_ms += [m for m, _ in engine.timing]
        post_ms += [p for _, p in engine.timing]
    p, r, f, err = tally.scores()
    return {"F1": f, "precision": p, "recall": r, "onset_err_ms": err,
            "lag_median_ms": 1000 * float(np.median(lags)), "lag_p95_ms": 1000 * float(np.percentile(lags, 95)),
            "model_ms": (float(np.median(model_ms)), float(np.percentile(model_ms, 95))),
            "post_ms": (float(np.median(post_ms)), float(np.percentile(post_ms, 95)))}


def chords_bench(engine, provisional):
    lags, ok, n = [], 0, 0
    for inst in ("Stage-73-V2", "GM-Grand-Piano"):
        for style in ("block", "arp", "sparse"):
            for name, (prog, bpm, repeats, bar, key, drift) in PROGRESSIONS.items():
                wav = ROOT / "out" / "chord_test" / f"{inst}__{style}__{name.replace(' ', '-').replace('/', '')}.wav"
                if not wav.exists():
                    continue
                _, truth, beats = score_notes(prog, bpm, repeats, bar, drift, style)
                audio, _ = librosa.load(str(wav), sr=16000, mono=True)
                analyzer = Analyzer(provisional=provisional)
                shown = []  # (emitted at, chord)

                def on_events(ev):
                    for c in analyzer.update(ev, engine.committed_time):
                        shown.append((engine.received / 16000, c.chord))
                feed(engine, audio, on_events)
                warm = beats[sum(b for _, b in prog)]
                for t0, t1, chord in truth:
                    if t0 < warm:
                        continue
                    # first emission at or after the change showing the right root
                    hit = next((t for t, c in shown if t >= t0 and c is not None and c.root == chord.root
                                and c.quality != " (bass)"), None)
                    if hit is not None and hit < t1 + 1.0:
                        lags.append(hit - t0)
                    # accuracy: chord shown (by emission time) every 50 ms within the segment
                    for t in np.arange(t0, t1, 0.05):
                        c = next((c for e, c in reversed(shown) if e <= t), None)
                        n += 1
                        ok += c is not None and c.root == chord.root and c.quality != " (bass)"
    if not lags:  # none of the progressions rendered here (scripts/chord_test.py renders them)
        return {"chord_lag_median_ms": None, "chord_lag_p95_ms": None, "root_accuracy_by_emission": None}
    return {"chord_lag_median_ms": 1000 * float(np.median(lags)), "chord_lag_p95_ms": 1000 * float(np.percentile(lags, 95)),
            "root_accuracy_by_emission": ok / max(n, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lookahead", type=float, default=0.1)
    ap.add_argument("--hop", type=float, default=0.1)
    ap.add_argument("--post", choices=["stream", "batch"], default="stream")
    ap.add_argument("--label", default="baseline")
    ap.add_argument("--provisional", action="store_true", help="provisional chords")
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    engine = LivePianoTranscriber(CHECKPOINT, lookahead_s=args.lookahead, hop_s=args.hop, post=args.post)
    t0 = time.perf_counter()
    result = {"label": args.label, "lookahead": args.lookahead, "hop": args.hop, "post": args.post,
              "provisional": args.provisional, **notes_bench(engine), **chords_bench(engine, args.provisional)}
    result["bench_s"] = time.perf_counter() - t0
    out = ROOT / "out" / "latency"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{args.label}.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    if args.record:
        from hearsight import results as store
        fast = "_fast" if args.lookahead < 0.1 else ""
        kw = dict(tool="latency_bench", options=f"lookahead {args.lookahead} hop {args.hop} {args.post}")
        rows = [store.row("maestro", "*", "keys", "notes", f"f1{fast}", result["F1"], **kw),
                store.row("maestro", "*", "keys", "delay", f"note_lag{fast}_s", result["lag_median_ms"] / 1000, **kw)]
        if result["chord_lag_median_ms"] is not None:
            rows.append(store.row("progressions", "*", "keys", "delay", f"chord_lag{fast}_s", result["chord_lag_median_ms"] / 1000, **kw))
        store.record(args.record, rows)


if __name__ == "__main__":
    main()
