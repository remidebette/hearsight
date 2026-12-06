"""Cut the start of the next song off the end of a capture.

When a player moves on to the next track before Ctrl+C, the capture ends with a few seconds of
another song. Between tracks there is (near) silence, so the cut goes in the middle of the last
gap of at least `--gap` seconds below -70 dB that is followed by sound, within the last
`--within` seconds (the middle, so a fade-out's tail is kept). The next track can have quiet
dips of its own: `--spill SECONDS` (roughly how much of it was recorded) takes the gap nearest
to that point instead of the last one. `--at` cuts at a given time. capture.wav, capture_full.wav and the
events in capture.json are trimmed together; the originals are kept as capture_untrimmed.*.

Usage (main environment):
  uv run scripts/trim_capture.py my_song [--spill SECONDS | --at SECONDS] [--gap 1.0] [--within 60]
      [--dry-run]
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import songs  # noqa: E402


def find_cut(y, sr, gap, within, near=None):
    """Time (s) in the middle of the last silent gap followed by sound (or of the gap nearest to
    `near`, in s), or None."""
    hop = int(0.05 * sr)
    n = len(y) // hop
    rms = np.sqrt((y[:n * hop].reshape(n, hop) ** 2).mean(1))
    quiet = 20 * np.log10(rms + 1e-12) < -70
    gaps, i = [], max(0, n - int(within / 0.05))
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) * 0.05 >= gap and j < n:  # a gap, then sound again
                gaps.append((i + j) / 2 * 0.05)
            i = j
        else:
            i += 1
    if not gaps:
        return None
    return min(gaps, key=lambda t: abs(t - near)) if near is not None else gaps[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song", help="song name (songs/<song>/ in the private folder)")
    ap.add_argument("--at", type=float, help="cut at this time (s) instead of finding the gap")
    ap.add_argument("--spill", type=float, help="about how many seconds of the next track were recorded")
    ap.add_argument("--gap", type=float, default=1.0, help="shortest silence between two tracks (s)")
    ap.add_argument("--within", type=float, default=60.0, help="look for the gap in the last N seconds")
    ap.add_argument("--dry-run", action="store_true", help="only print where the cut would be")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    folder = songs.folder(args.song)
    wav = folder / "capture.wav"
    if (folder / "capture_untrimmed.wav").exists():
        raise SystemExit(f"{args.song}: already trimmed (capture_untrimmed.wav exists)")
    y, sr = sf.read(wav, dtype="float32")
    near, within = None, args.within
    if args.spill is not None:
        near, within = len(y) / sr - args.spill, max(args.within, args.spill + 30)
    cut = args.at if args.at is not None else find_cut(y if y.ndim == 1 else y.mean(1), sr, args.gap, within, near)
    if cut is None:
        raise SystemExit(f"{args.song}: no gap of {args.gap} s followed by sound in the last {args.within} s; use --at")
    print(f"{args.song}: {len(y) / sr:.1f} s -> cut at {cut:.2f} s")
    if args.dry_run:
        return
    for name in ("capture.wav", "capture_full.wav", "capture.json"):
        src = folder / name
        if not src.exists():
            continue
        backup = folder / name.replace("capture", "capture_untrimmed", 1)
        shutil.copy2(src, backup)
        if name.endswith(".wav"):
            audio, rate = sf.read(backup, dtype="int16")
            sf.write(src, audio[:int(cut * rate)], rate, subtype="PCM_16")
        else:
            log = json.loads(backup.read_text(encoding="utf-8"))
            before = len(log["events"])
            log["events"] = [e for e in log["events"] if e.get("time", 0) <= cut]
            src.write_text(json.dumps(log, default=float), encoding="utf-8")
            print(f"  events {before} -> {len(log['events'])}")
        print(f"  {name} trimmed (original kept as {backup.name})")


if __name__ == "__main__":
    main()
