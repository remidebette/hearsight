"""Score a live run (scripts/live_piano.py --play FILE --log LOG) against the file's real notes.

Finds where the played file starts in the captured audio (cross-correlation), shifts the
answer key to stream time, then reports note F1 and how late each note was printed:
  - stream lag: audio received after the note's onset when it was emitted (the algorithm)
  - wall lag: wall-clock time from the onset reaching the capture to the note being
    emitted (adds capture buffering and compute)

Usage:
  uv run scripts/live_eval.py out/live_test.json [--midi FILE]
"""

import argparse
import json
import sys
from pathlib import Path

import librosa
import numpy as np
import scipy.signal as ss
from mir_eval.transcription import match_notes
from mir_eval.util import midi_to_hz

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from window_test import read_midi_notes  # noqa: E402

SR = 16000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log", type=Path)
    ap.add_argument("--midi", type=Path, help="answer key (default: the played file with .midi)")
    args = ap.parse_args()
    run = json.loads(args.log.read_text())
    play_file = Path(run["play_file"])
    midi = args.midi or play_file.with_suffix(".midi")

    captured, _ = librosa.load(str(args.log.with_suffix(".wav")), sr=SR)
    source, _ = librosa.load(str(play_file), sr=SR, duration=len(captured) / SR)
    corr = ss.correlate(captured, source, mode="full", method="fft")
    offset = (int(np.argmax(corr)) - (len(source) - 1)) / SR  # file time 0 -> stream time `offset`
    end = len(captured) / SR - 0.5  # notes after this could not be emitted before the run stopped

    truth = [(on + offset, off + offset, p) for on, off, p in read_midi_notes(midi) if on + offset < end]
    ons = [e for e in run["events"] if e["kind"] == "on" and e["time"] < end]
    ri = np.array([[on, max(off, on + 0.01)] for on, off, _ in truth])
    ei = np.array([[e["time"], e["time"] + 0.1] for e in ons])
    pairs = match_notes(ri, midi_to_hz(np.array([p for *_, p in truth], float)),
                        ei, midi_to_hz(np.array([e["pitch"] for e in ons], float)),
                        onset_tolerance=0.05, offset_ratio=None)
    p, r = len(pairs) / max(len(ons), 1), len(pairs) / max(len(truth), 1)
    f1 = 2 * p * r / max(p + r, 1e-9)

    print(f"Played file starts {offset * 1000:.0f} ms into the capture; {len(truth)} real notes, {len(ons)} emitted")
    print(f"precision {p:.1%}, recall {r:.1%}, F1 {f1:.1%}, "
          f"onset error {np.mean([abs(ri[i, 0] - ei[j, 0]) for i, j in pairs]) * 1000:.1f} ms")

    matched = [ons[j] for _, j in pairs]
    stream_lag = np.array([e["emitted_at"] - e["time"] for e in matched])
    # Wall clock when the onset sample was captured ~ capture start + its stream time
    wall_lag = np.array([e["wall"] - (run["capture_started"] + e["time"]) for e in matched])
    compute = np.array([e["compute_ms"] for e in run["events"]])
    for label, x in (("stream lag", stream_lag), ("wall lag", wall_lag)):
        print(f"{label:>10}: median {np.median(x) * 1000:.0f} ms, p95 {np.percentile(x, 95) * 1000:.0f} ms, "
              f"max {x.max() * 1000:.0f} ms")
    print(f"compute per step with events: median {np.median(compute):.0f} ms, max {compute.max():.0f} ms")


if __name__ == "__main__":
    main()
