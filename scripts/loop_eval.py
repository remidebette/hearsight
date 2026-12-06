"""Loop shapes: the loop each mode shows, against the shapes read from the song's agreed chords.

Reference: <private>/songs/<song>/loop_shape.json (kept by the scorecard): the song's loop (the chorus, else
the verse, else the first section with a shape) and each named section's shape, read with
hearsight/loop_shape.py from the chords agreed for the song (its sections, the chart heard on the
recording, or the placed loops: its "source" says which).

Systems:
  logic  the study analysis (hearsight/study.py) on the song's reference.mid, perfect notes: the loop the
         study page shows for the sheet (scripts/study_report.py). Set "reference-midi"
  band   band mode's loop at the end of its replay of the capture (the dump's "loop_shape", made by
         scorecard.py's run: <private>/out/chart_eval/band_live/<song>.json). Set "real"

Scores per song, area "loops" (0 or 1, the scorecard's means are shares of songs; slots: a share):
  loop_found     a shape is shown where the song's loop has one
  loop_kind      its kind (Cascade, Disc, extreme (all connectors / signpost and destination), subdued) is
                 the song's loop's
  loop_kind_any  its kind is one of the song's sections' (band mode's last loop is often the outro's)
  loop_slots     the share of its four slots holding a root of the song's loop's slot there, read from the
                 slot that matches best (a loop read from another chord is the same loop): 1 is the same
                 loop, 0.75 one chord off; loop_slots_any: the best over the sections' loops
  loop_sections  logic only: the share of the song's section kinds that one of the analysis's blocks shows
                 (when the study data holds each block's loop)

Limits: band mode's dump keeps the loop it showed at the end only, not when each loop was shown; a song
whose sections all lack a 4-slot shape is not scored. The reference shapes are read from chords
agreed by ear or by the community, not heard on each section.

Usage:
  uv run scripts/loop_eval.py [my_song ...] [--systems logic band] [--record LABEL]
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from hearsight import results as store, songs  # noqa: E402

ROOT_NAME = re.compile(r"^([A-G])([♯♭#b]?)")
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def root(name):
    m = ROOT_NAME.match(name)
    if not m:
        return None
    return (PC[m.group(1)] + {"♯": 1, "#": 1, "♭": -1, "b": -1}.get(m.group(2), 0)) % 12


def kind(line):
    """The loop's kind (loop_shape.label) from its describe() line: 'Cascade loop (balanced): ...' -> 'Cascade loop'."""
    if not line:
        return ""
    head = line.split(": ")[0]
    return head.replace(" (balanced)", "").replace(" (islands)", "")


def slots(line):
    """The four slots' roots from a describe() line: ((roots of slot 1), ...), or None."""
    if not line or ": " not in line:
        return None
    body = line.split(": ", 1)[1].split(" — ")[0]
    out = []
    for part in body.split(" · "):
        names = part.rsplit(" ", 1)[0].split("→")
        out.append(tuple(root(n) for n in names))
    return tuple(out) if len(out) == 4 else None


def slots_right(a, b):
    """The share of the four slots of a sharing a root with b's, read from the slot of a that matches best."""
    if not (a and b):
        return 0.0
    return max(sum(bool(set(x) & set(y)) for x, y in zip(a[i:] + a[:i], b)) for i in range(4)) / 4


def reference(song):
    """(the song's loop line, [section lines with a shape], source), or None without a loop shape."""
    f = songs.SONGS / song / "loop_shape.json"
    if not f.exists():
        return None
    d = json.loads(f.read_text(encoding="utf-8"))
    loop = (d.get("loop") or {}).get("line") or ""
    lines = [s["line"] for s in d.get("sections", []) if s.get("line")]
    if not loop and not lines:
        return None
    return loop, lines, d.get("source", "").split(" (")[0]


def score(shown, ref):
    """{metric: 0/1} for the line shown against the reference (loop line, section lines)."""
    loop, lines, _ = ref
    out = {}
    if loop:
        out["loop_found"] = float(bool(shown))
        out["loop_kind"] = float(kind(shown) == kind(loop))
        out["loop_slots"] = slots_right(slots(shown), slots(loop))
    if lines:
        out["loop_kind_any"] = float(bool(shown) and kind(shown) in {kind(x) for x in lines})
        out["loop_slots_any"] = max(slots_right(slots(shown), slots(x)) for x in lines)
    return out


def logic(song, ref):
    """The study page's loop on the sheet (scripts/study_report.py, the other blocks' loops when it has them)."""
    import study_report
    data = study_report.song_data(song)
    if data is None:
        return None, None
    loop = data.get("loop") or {}
    out = score(loop.get("shape") or "", ref)
    blocks = {s["loop"]["kind"] for s in data.get("sections", []) if isinstance(s.get("loop"), dict) and s["loop"].get("kind")}
    if ref[1] and any("loop" in s for s in data.get("sections", [])):
        wanted = [kind(x) for x in ref[1]]
        out["loop_sections"] = sum(k in blocks for k in wanted) / len(wanted)
    return loop.get("shape") or "", out


def band(song, ref):
    f = store.band_dump(song)
    if not f.exists():
        return None, None
    d = json.loads(f.read_text(encoding="utf-8"))
    if "loop_shape" not in d:     # a dump made before band mode kept its loop
        return None, None
    return d["loop_shape"] or "", score(d["loop_shape"] or "", ref)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*")
    ap.add_argument("--systems", nargs="+", default=["logic", "band"], choices=["logic", "band"])
    ap.add_argument("--record", metavar="LABEL")
    args = ap.parse_args()
    every = songs.need()   # without the private songs: one line, and out
    names = args.songs or [d.name for d in every]
    rows, sums = [], {}
    for song in names:
        ref = reference(song)
        if ref is None:
            continue
        for system in args.systems:
            if system == "logic":
                if not (songs.SONGS / song / "reference.mid").exists():
                    continue
                shown, out = logic(song, ref)
                set_, mode = "reference-midi", "logic"
            else:
                if not (songs.SONGS / song / "capture.wav").exists():
                    continue
                shown, out = band(song, ref)
                set_, mode = "real", "band"
            if out is None:
                continue
            print(f"{song:24s} {mode:6s} {' '.join(f'{k}={v:.2f}' for k, v in out.items())}")
            print(f"{'':24s}   shown: {shown or '(no shape)'}\n{'':24s}   song:  {ref[0] or '(sections only)'}")
            for k, v in out.items():
                sums.setdefault((mode, k), []).append(v)
                rows.append(store.row(set_, song, mode, "loops", k, v, reference=f"loop shape ({ref[2]})", tool="loop_eval"))
    print()
    for (mode, k), v in sorted(sums.items()):
        print(f"{mode:6s} {k:15s} {sum(v) / len(v):5.0%}  ({len(v)} songs)")
    store.record(args.record, rows)


if __name__ == "__main__":
    main()
