"""Download a few short MAESTRO v3 test-split pieces (audio + aligned MIDI).

Source: Hugging Face mirror ddPn08/maestro-v3.0.0 of Google Magenta's MAESTRO v3.0.0
(CC BY-NC-SA 4.0). The piano model was trained on the train split, so only test
pieces are used for evaluation.

Usage:
  uv run scripts/get_maestro.py [--count 3] [--min-s 150] [--max-s 300] [--dry-run]
"""

import argparse
import csv
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://huggingface.co/datasets/ddPn08/maestro-v3.0.0/resolve/main/"
OUT = ROOT / "data" / "maestro"


def download(rel_path, dest):
    if dest.exists():
        return dest.stat().st_size
    tmp = dest.with_suffix(dest.suffix + ".part")
    with requests.get(BASE + rel_path, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    tmp.replace(dest)
    return dest.stat().st_size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=3)
    ap.add_argument("--min-s", type=float, default=150)
    ap.add_argument("--max-s", type=float, default=300)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    csv_path = OUT / "maestro-v3.0.0.csv"
    download("maestro-v3.0.0.csv", csv_path)
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    candidates = sorted(
        (r for r in rows if r["split"] == "test" and args.min_s <= float(r["duration"]) <= args.max_s),
        key=lambda r: float(r["duration"]),
    )
    picked, composers = [], set()
    for r in candidates:
        if r["canonical_composer"] in composers:
            continue  # one piece per composer, for variety
        picked.append(r)
        composers.add(r["canonical_composer"])
        if len(picked) == args.count:
            break

    total = 0
    for r in picked:
        name = Path(r["audio_filename"]).stem
        print(f"{r['canonical_composer']} - {r['canonical_title']} ({float(r['duration']):.0f} s) -> {name}")
        if args.dry_run:
            continue
        total += download(r["midi_filename"], OUT / f"{name}.midi")
        total += download(r["audio_filename"], OUT / f"{name}.wav")
    if not args.dry_run:
        print(f"Downloaded {total / 1e6:.0f} MB into {OUT}")


if __name__ == "__main__":
    main()
