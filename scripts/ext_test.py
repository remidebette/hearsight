"""Band mode's chord extensions (9ths, 11ths, 13ths from the notes) on the rendered band songs.

BTC names chords only up to 7ths and 6ths; with --notes, models/band/live.py adds the extensions
heard in the YourMT3+ notes over the chord (Display.extensions_heard). This runs live.py --file
--notes --dump on the rendered songs (data/band, scripts/render_band.py: the "ext" songs voice
9ths, 11ths and 13ths, next to the same chords plain; the other songs have none) for each
variant of live.py options, and scores the chord on screen in real time (each chord from the
stream time it appeared), every 50 ms after the first 4 s:
  root        the right root on screen
  ext right   where the song's chord has extensions, the same ones shown (on frames with root and
              triad right; a 13th and a 6th count alike)
  any         ... some extension shown
  false ext   where the chord has none, some shown (BTC's own 6ths included)
  ext delay   from the start of a chord with extensions to their first showing (median), and the
              share of those chords where they never showed
  lines       chord lines per real chord change (refinements rewrite a line: not counted)
Notes reach live.py when they would live (window end + decode time, notes.py sync/take).

Usage (band environment):
  uv run --project models/band scripts/ext_test.py [--only SONG ...]
      [--variants "plain=--no-extensions" "ext=" "strict=--ext-ratio 0.5"] [--rescore]
"""

import argparse
import json
import shlex
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from hearsight import chordname  # noqa: E402
from hearsight.harmony import CHORDS, EXTENDED, chord_kind, extensions_of  # noqa: E402
from render_band import MIR_QUALITY  # noqa: E402

BAND = ROOT / "data" / "band"
OUT = ROOT / "out" / "ext_test"
FROM_MIR = {v: k for k, v in MIR_QUALITY.items()}  # mir_eval quality -> ours
FRAME, WARM = 0.05, 4.0


def chord(root, quality):
    """(root pitch class, kind, extensions) of a root and our quality."""
    known = quality in CHORDS or quality in EXTENDED
    return root, chord_kind(quality) if known else None, frozenset(extensions_of(quality) if known else ())


def truth_chord(label):
    c = chordname.read_label(label)
    return chord(c.root, FROM_MIR.get(c.quality, "?"))


def shown_chord(d):
    c = chordname.read_label(d["label"])
    if c is None:
        return None
    name = d.get("name")
    return chord(c.root, name if name is not None else chordname.LABEL_QUALITY.get(c.quality, "?"))


def run(wav, name, options, rescore=False):
    dump = OUT / f"{wav.stem}__{name}.json"
    if not (rescore and dump.exists()):
        subprocess.run(["uv", "run", "--project", "models/band", "models/band/live.py", "--file", str(wav), "--notes",
                        "--dump", str(dump), *options], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    return json.loads(dump.read_text())["decisions"]


def score(decisions, chords, end):
    events = sorted(((d["shown"], shown_chord(d)) for d in decisions), key=lambda e: e[0])
    times = np.array([t for t, _ in events])
    starts = np.array([s for s, _, _ in chords])
    truth = [truth_chord(label) for _, _, label in chords]
    c = Counter()
    for t in np.arange(WARM, end, FRAME):
        k = np.searchsorted(starts, t, side="right") - 1
        i = np.searchsorted(times, t, side="right") - 1
        if k < 0 or t >= chords[k][1]:
            continue
        ref, est = truth[k], events[i][1] if i >= 0 else None
        c["frames"] += 1
        right = est is not None and est[0] == ref[0]
        c["root"] += right
        if not right or est[1] != ref[1]:
            continue
        if ref[2]:
            c.update(ext_frames=1, ext_right=est[2] == ref[2], ext_any=bool(est[2]))
        else:
            c.update(plain_frames=1, false_ext=bool(est[2]))
    delays, never = [], 0
    for (s, e, _), ref in zip(chords, truth):
        if not ref[2] or s < WARM:
            continue
        first = next((t for t, est in events if s <= t < e and est and est[0] == ref[0] and est[2] == ref[2]), None)
        if first is None:
            never += 1
        else:
            delays.append(first - s)
    lines = sum(1 for d in decisions if d["new_line"] and d["shown"] >= WARM)
    changes = sum(1 for (s, _, a), (_, _, b) in zip(chords[1:], chords) if s >= WARM and a != b)
    return c, delays, never, lines, changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--variants", nargs="+", default=["plain=--no-extensions", "ext="],
                    help="name=live.py options, compared on every song")
    ap.add_argument("--rescore", action="store_true", help="score the runs already in out/ext_test (no new runs)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    variants = [(v.partition("=")[0], shlex.split(v.partition("=")[2])) for v in args.variants]
    totals = {name: [Counter(), [], 0, 0, 0] for name, _ in variants}
    for wav in sorted(BAND.glob("*.wav")):
        if args.only and wav.stem.split("__")[0] not in args.only:
            continue
        info = json.loads(wav.with_suffix(".json").read_text())
        chords, end = info["chords"], info["chords"][-1][1]
        line = []
        for name, options in variants:
            c, delays, never, lines, changes = score(run(wav, name, options, args.rescore), chords, end)
            tot = totals[name]
            tot[0].update(c); tot[1] += delays; tot[2] += never; tot[3] += lines; tot[4] += changes
            ext = f"ext {c['ext_right'] / c['ext_frames']:.0%}" if c["ext_frames"] else "ext –"
            line.append(f"{name}: root {c['root'] / c['frames']:.0%} {ext} "
                        f"false {c['false_ext'] / max(c['plain_frames'], 1):.0%}")
        print(f"{wav.stem:<28} " + "   ".join(line), flush=True)
    print(f"\n{'variant':<10}{'root':>7}{'ext right':>11}{'any':>7}{'false ext':>11}{'ext delay':>11}{'never':>7}{'lines':>7}")
    for name, (c, delays, never, lines, changes) in totals.items():
        delay = f"{np.median(delays):.2f} s" if delays else "–"
        print(f"{name:<10}{c['root'] / c['frames']:>7.1%}{c['ext_right'] / max(c['ext_frames'], 1):>11.1%}"
              f"{c['ext_any'] / max(c['ext_frames'], 1):>7.1%}{c['false_ext'] / max(c['plain_frames'], 1):>11.1%}"
              f"{delay:>11}{never / max(never + len(delays), 1):>7.0%}{lines / max(changes, 1):>7.2f}")


if __name__ == "__main__":
    main()
