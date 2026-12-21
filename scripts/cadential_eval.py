"""Band mode's key against the cadential-set reading (hearsight/cadential.py), on band mode's cached dumps of the real
songs: an experiment, nothing in the live tools changes.

Both read the same chords: band mode's chord of each beat (its dump's "beat_labels", models/band/live.py --dump, in
<private>/out/chart_eval/band_live/; a song without one is skipped, none is made here) and band mode's key, the key its
KeyTracker showed at the end of the dump ("key_log"; KeyTracker reads band mode's chords only). The reference is the
song's labels.json (scripts/labels.py), the songs without one being skipped.

Each beat's chord counts by its triad (cadential.triad_of; sus, power and augmented chords as none), weight one beat,
read at the end of its beat. Three readings, their settings chosen before the run (not fitted to these songs):
  strict    tolerance 0, min_weight 0: the rule as stated
  tolerant  tolerance TOLERANCE of the beats outside the key, a triad counted once heard MIN_BEATS beats
  majority  the keys with the fewest beats outside them, a triad counted once heard MIN_BEATS beats
The rule finds a major scale's seven triads (a major key and its relative minor, or another mode of the same notes);
for the exact comparison it is read as the minor key when the vi chord was heard longer than the I chord
(cadential.major_or_minor), which is no part of the rule.

Each reading is compared with the label at the end of the song:
  exact      same tonic, and both major or both minor (Dorian minor, Mixolydian major, as scripts/key_eval.py)
  relative   not exact but the same seven notes (the relative major or minor; for a modal label, another mode)
  differ     other notes
  unsettled  (the cadential readings) no key settled at the end
and the table gives when the reading first settled and band mode first showed a key (seconds into the recording).

Usage:
  uv run scripts/cadential_eval.py [my_song ...] [--out FILE]
      writes the per-song table (it names the songs: keep it in the private folder; default
      <private>/out/cadential_eval.md) and prints only the counts
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from hearsight import cadential as cad, paths, results as store, scales, songs  # noqa: E402
from hearsight.chordname import LABEL_BUILT_ON, LABEL_QUALITY, read_label  # noqa: E402
from hearsight.pitch import MINOR_THIRD, SHARP_NAMES, Interval, PitchClass, up  # noqa: E402
from key_eval import family, reference, shown_parent  # noqa: E402

TOLERANCE = 0.10  # a tenth of the beats heard may lie outside the key: a borrowed chord now and then, a stray label
MIN_BEATS = 2     # a triad counts towards a cadential set once heard two beats: a one-beat label does not settle a key
READINGS = {"strict": (0.0, 0.0), "tolerant": (TOLERANCE, MIN_BEATS), "majority": (None, MIN_BEATS)}


def beat_triads(dump: dict) -> list[tuple[float, tuple | None, float]]:
    out = []
    for _, end, label, _ in dump["beat_labels"]:
        lab = read_label(label)
        quality = None if lab is None else LABEL_QUALITY.get(lab.quality, LABEL_BUILT_ON.get(lab.quality))
        out.append((end, None if lab is None or quality is None else cad.triad_of(lab.root, quality), 1.0))
    return out


def verdict(key, ref) -> str:
    """key: (tonic, minor?, parent) or None; ref: key_eval.reference's."""
    if key is None:
        return "unsettled"
    if key[0] == ref[0] and key[1] == ref[1]:
        return "exact"
    return "relative" if ref[2] is not None and key[2] == ref[2] else "differ"


def name(key) -> str:
    return "not settled" if key is None else f"{SHARP_NAMES[key[0]]} {'minor' if key[1] else 'major'}"


def at(t) -> str:
    return "-" if t is None else f"{int(t // 60)}:{t % 60:04.1f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*")
    ap.add_argument("--out", type=Path, default=paths.OUT / "cadential_eval.md")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    every = args.songs or [d.name for d in songs.need()]
    counts: Counter[tuple[str, str]] = Counter()
    skipped: Counter[str] = Counter()
    rows = []
    delays: dict[str, list[float]] = {}  # first settled minus band mode's first key, seconds
    for song in every:
        ref = reference(song)
        if ref is None or not ref[3].startswith("labels"):
            skipped["no key label"] += 1
            continue
        dump_path = store.band_dump(song)
        if not dump_path.exists():
            skipped["no cached chords"] += 1
            continue
        dump = json.loads(dump_path.read_text(encoding="utf-8"))
        if not dump.get("key_log") or not dump.get("beat_labels"):
            skipped["no cached chords"] += 1
            continue
        _, tonic, scale, _ = dump["key_log"][-1]
        pcs = frozenset(int(p) for p in scales.pcs(PitchClass(tonic), scale)) if scale in scales.SCALES else frozenset(dump["key_log"][-1][3])
        band = (tonic, family(tonic, pcs), shown_parent(tonic, pcs))
        row = {"song": song, "label": f"{SHARP_NAMES[ref[0]]} {'minor' if ref[1] else 'major'}"
               + ("" if ref[2] == up(PitchClass(ref[0]), MINOR_THIRD if ref[1] else Interval(0)) else " (modal)"),
               "band": name(band), "band_at": at(dump["key_log"][0][0]), "band_v": verdict(band, ref)}
        modal = row["label"].endswith("(modal)")
        counts[("band", row["band_v"])] += 1
        counts[("band, major/minor labels", row["band_v"])] += not modal
        triads = beat_triads(dump)
        for reading, (tolerance, min_weight) in READINGS.items():
            first_t, _, last, tracker = cad.follow(triads, tolerance=tolerance, min_weight=min_weight)
            key = None
            if last is not None:
                minor = cad.major_or_minor(tracker, last)
                key = (up(last, cad.RELATIVE_MINOR) if minor else last, minor, last)
            row[reading] = name(key) + ("" if key is None else f" ({SHARP_NAMES[last]} major / {SHARP_NAMES[up(last, cad.RELATIVE_MINOR)]} minor)")
            row[reading + "_at"] = at(first_t)
            row[reading + "_v"] = verdict(key, ref)
            counts[(reading, row[reading + "_v"])] += 1
            counts[(reading + ", major/minor labels", row[reading + "_v"])] += not modal
            counts[(reading + " vs band", verdict(key, band))] += 1
            if first_t is not None:
                delays.setdefault(reading, []).append(first_t - dump["key_log"][0][0])
        counts[("compared", "")] += 1
        counts[("modal label", "")] += modal
        rows.append(row)

    head = ["song", "label", "band mode (end)", "band first key at", "band vs label"]
    keys = ["song", "label", "band", "band_at", "band_v"]
    for reading in READINGS:
        head += [f"{reading} (end)", f"{reading} first settles at", f"{reading} vs label"]
        keys += [reading, reading + "_at", reading + "_v"]
    lines = [f"# Band mode's key and the cadential-set rule (scripts/cadential_eval.py; tolerant: {TOLERANCE:.0%} outside, "
             f"a triad counted from {MIN_BEATS} beats)", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    lines += ["| " + " | ".join(str(r[k]) for k in keys) + " |" for r in rows]
    summary = [f"compared {counts[('compared', '')]} (their label a mode other than major and minor: {counts[('modal label', '')]}), skipped: "
               + (", ".join(f"{v} {k}" for k, v in skipped.items()) or "none")]
    summary.append("against the label (relative: the same seven notes, another tonic or third):")
    for who in ("band", *READINGS, "band, major/minor labels", *(r + ", major/minor labels" for r in READINGS)):
        summary.append(f"  {who:<30}" + "  ".join(f"{v} {counts[(who, v)]}" for v in ("exact", "relative", "differ", "unsettled")))
    summary.append("against band mode's key (exact: the same key):")
    for reading in READINGS:
        summary.append(f"  {reading:<30}" + "  ".join(f"{v} {counts[(reading + ' vs band', v)]}" for v in ("exact", "relative", "differ", "unsettled")))
    summary.append("first settled, minus band mode's first key (median seconds, over the songs where it settles):")
    for reading, d in delays.items():
        summary.append(f"  {reading:<30}{sorted(d)[len(d) // 2]:+.1f} s over {len(d)}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines + ["", "```", *summary, "```", ""]), encoding="utf-8")
    print("\n".join(summary))
    print(f"table: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
