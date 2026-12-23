"""How long songs hold a chord: each chord's length beside its song's usual one, counted on McGill Billboard's charts.

The set is the one scripts/next_count.py reads, from ChoCo: McGill Billboard (J. A. Burgoyne, J. Wild and I. Fujinaga, 2011), whose
charts are timed on the recordings. A chord struck again without a change is one chord. A song's usual length is the one most of
its chords last (within NEAR of it); each other length is said as a multiple of it, so that no bar has to be known: a song that
changes chord twice a bar counts its half bars as 1. A song counts for a length when it plays it TWICE.

What it is for: the lengths a chord may last in the sketchpad (docs/sketch_music.js, LENGTHS).

Limits: a length is beside the usual one, not in bars: "2" is two bars only where the chords change once a bar. The Rock Corpus is
left out: ChoCo's copy of it drops the bars a chord is held for, so its lengths over a bar are wrong.

Usage:
  uv run scripts/chord_length_count.py [--choco DIR]
"""

import argparse
import json
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEAR = 0.06    # how far from a length still counts as it: the recordings breathe; our choice
TWICE = 2
TIMES = (0.125, 0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8)


def lengths(path: Path) -> tuple[str, list[float]]:
    """The song's title, and how many seconds each of its chords lasts."""
    data = json.loads(path.read_text(encoding="utf-8"))
    raw = [(str(o["value"]), float(o["duration"])) for a in data["annotations"] if a["namespace"] == "chord" for o in a["data"]]
    held = [(name, sum(d for _, d in part)) for name, part in groupby(raw, key=lambda x: x[0])]
    return data["file_metadata"]["title"], [d for name, d in held if name not in ("N", "X") and d > 0]


def times(held: list[float]) -> list[float | None]:
    """Each length as a multiple of the usual one, None when it is near no multiple of TIMES."""
    usual = max(held, key=lambda u: sum(abs(d / u - 1) < NEAR for d in held))
    near = [min(TIMES, key=lambda k: abs(d / usual / k - 1)) for d in held]
    return [k if abs(d / usual / k - 1) < NEAR else None for d, k in zip(held, near, strict=True)]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--choco", type=Path, default=ROOT / "data" / "choco")
    folder = ap.parse_args().choco / "partitions" / "billboard" / "choco" / "jams"
    if not folder.is_dir():
        sys.exit(f"no Billboard in {folder}: scripts/move_count.py says how to fetch it")
    chords: Counter[float | None] = Counter()
    songs: Counter[float | None] = Counter()
    seen: set[str] = set()
    for path in sorted(folder.glob("*.jams")):
        title, held = lengths(path)
        if title in seen or len(held) < 8:
            continue
        seen.add(title)
        got = Counter(times(held))
        chords.update(got)
        songs.update(k for k, n in got.items() if n >= TWICE)
    print(f"{len(seen)} songs, {chords.total()} chords; beside the song's usual length")
    for k, n in chords.most_common():
        print(f"  {'near none' if k is None else k:>9}: {n / chords.total():5.1%} of the chords, {songs[k]:3} songs ({songs[k] / len(seen):.0%})")


if __name__ == "__main__":
    main()
