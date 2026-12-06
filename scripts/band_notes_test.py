"""Notes on full-band mixes: piano model (keys mode) vs YourMT3+ filtered by instrument, live windows.

Test songs: data/band (scripts/render_band.py). Their answer key comes from the same
arrangement code: keys (GM electric piano or your Stage-73), bass, plus a string pad, a "voice"
melody and drums that a note display should leave out.

Scores (onset within 50 ms, same pitch, after the first second):
  keys+bass F1   notes shown vs the keys and bass notes
  keys F1        notes shown vs the keys notes only (bass notes excluded from both sides
                 when the model names instruments; the piano model can't, so all its notes count)
  junk           share of shown notes that match no played note of any instrument

Systems:
  piano          the piano model on live windows (as keys mode), all notes shown
  yourmt3-all    YourMT3+ live windows, all pitched notes
  yourmt3-keys   YourMT3+ keeping keyboard families (piano, chromatic percussion, organ)
                 and bass (program families 0-23, 32-39)

Usage:
  uv run scripts/band_notes_test.py [--record LABEL]
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from compare_models import Tally, count_matches  # noqa: E402
from render_band import BASS, KEYS, SONGS, arrange  # noqa: E402

from hearsight.gm import BASS_PROGRAMS, KEY_PROGRAMS  # noqa: E402

BAND = ROOT / "data" / "band"
PREDS = ROOT / "out" / "band_notes"


def run(system):
    out = PREDS / system
    wavs = sorted(BAND.glob("*.wav"))
    todo = [w for w in wavs if not (out / f"{w.stem}.json").exists()]
    if not todo:
        return
    if system == "piano":
        cmd, cwd = ["uv", "run", "scripts/run_piano.py", str(out), *map(str, todo), "--mode", "window"], ROOT
    else:
        cmd, cwd = (["uv", "run", "run.py", str(out), *[str(w.resolve()) for w in todo], "--mode", "window",
                     "--hop", "0.5", "--lookahead", "0.25"], ROOT / "models" / "yourmt3")
    subprocess.run(cmd, cwd=cwd, check=True)


def truth(stem):
    name = stem.split("__")[0]
    notes, _, _, _ = arrange(SONGS[name])
    by = {"keys": [], "bass": [], "any": []}
    for chn, on, off, p, _ in notes:
        if chn == 9:
            continue  # drums: no pitch
        n = (on, off, p, 0, False)
        by["any"].append(n)
        if chn == KEYS:
            by["keys"].append(n)
        elif chn == BASS:
            by["bass"].append(n)
    return by


f1 = Tally.f1  # (matched, reference notes, estimated notes) -> F1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    for system in ("piano", "yourmt3"):
        run(system)
    rows = {}
    for wav in sorted(BAND.glob("*.wav")):
        t = truth(wav.stem)
        for system in ("piano", "yourmt3-all", "yourmt3-keys"):
            pred = json.loads((PREDS / ("piano" if system == "piano" else "yourmt3") / f"{wav.stem}.json").read_text())
            est = [tuple(n) for n in pred["notes"] if not n[4] and n[0] >= 1.0]
            if system == "yourmt3-keys":
                est = [n for n in est if n[3] in KEY_PROGRAMS or n[3] in BASS_PROGRAMS]
            kb = t["keys"] + t["bass"]
            r = rows.setdefault(system, np.zeros(7))
            r[0] += count_matches(kb, est)
            r[1] += len(kb)
            r[2] += len(est)
            keys_est = est if system != "yourmt3-keys" else [n for n in est if n[3] in KEY_PROGRAMS]
            r[3] += count_matches(t["keys"], keys_est)
            r[4] += len(t["keys"])
            r[5] += len(keys_est)
            r[6] += len(est) - count_matches(t["any"], est)  # matches nothing played
    print(f"\n{'system':<14}{'keys+bass F1':>14}{'keys F1':>10}{'junk':>8}{'notes shown':>13}")
    for system, r in rows.items():
        print(f"{system:<14}{f1(r[0], r[1], r[2]):>14.1%}{f1(r[3], r[4], r[5]):>10.1%}{r[6] / max(r[2], 1):>8.1%}{int(r[2]):>13}")
    if args.record:
        from hearsight import results as store
        store.record(args.record, [store.row("band-rendered", "*", "keys" if system == "piano" else "band", "notes", "keys_f1", f1(r[3], r[4], r[5]),
                                             options=system, reference="exact", tool="band_notes_test")
                                   for system, r in rows.items() if system != "yourmt3-all"])


if __name__ == "__main__":
    main()
