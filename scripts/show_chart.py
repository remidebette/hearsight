"""Print band-mode predictions (models/band/run.py JSON) as a chord chart in bars.

Each beat gets the chord sounding at its middle; beats are grouped into bars at the
downbeats, repeated chords within a bar are merged ("Ebm7 . . ." = Ebm7 for 4 beats).
Spelling follows the flats/sharps of the key estimated from the chords.

Usage:
  uv run scripts/show_chart.py PRED.json [--from SECONDS] [--to SECONDS]
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from band_test import key_from_chords  # noqa: E402
from hearsight import chordname  # noqa: E402
from hearsight.harmony import FLAT_NAMES, SHARP_NAMES  # noqa: E402


def pretty(label, names):
    c = chordname.read_label(label)
    if c is None:
        return "N.C."
    # a quality with no short form is shown as the label writes it, with its bass
    return names[c.root] + chordname.LABEL_SHOWN.get(c.quality, c.quality + (f"/{c.bass}" if c.bass else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pred", type=Path)
    ap.add_argument("--from", dest="t0", type=float, default=0)
    ap.add_argument("--to", dest="t1", type=float, default=1e9)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    r = json.loads(args.pred.read_text())
    segs, beats, downs = r["chords"], r["beats"], set(round(d, 3) for d in r["downbeats"])
    key = key_from_chords([tuple(s) for s in segs])
    names = FLAT_NAMES if key and key.flats else SHARP_NAMES

    def at(t):
        return next((pretty(l, names) for s, e, l in segs if s <= t < e), "N.C.")

    bars, current = [], []
    for i, b in enumerate(beats):
        if not (args.t0 <= b < args.t1):
            continue
        nxt = beats[i + 1] if i + 1 < len(beats) else b + 0.5
        if round(b, 3) in downs and current:
            bars.append(current)
            current = []
        current.append((b, at((b + nxt) / 2)))
    if current:
        bars.append(current)

    gaps = [b2 - b1 for b1, b2 in zip(beats, beats[1:])]
    bpm = 60 / sorted(gaps)[len(gaps) // 2] if gaps else 0
    print(f"{args.pred.stem}: ~{bpm:.0f} bpm, key {key.name() if key else '?'}\n")
    for n, bar in enumerate(bars, 1):
        cells = []
        for j, (_, c) in enumerate(bar):
            cells.append(c if j == 0 or c != bar[j - 1][1] else ".")
        print(f"bar {n:>3}  {bar[0][0]:6.1f}s  |  " + "  ".join(f"{c:<7}" for c in cells))


if __name__ == "__main__":
    main()
