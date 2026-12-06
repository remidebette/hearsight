"""Build the chord prior (hearsight/chord_prior.py) from the public chord labels in data/chord_labels/.

Three label sets, labels only (data/chord_labels/README.md: sources and licences; nothing of them is
committed):

  isophonics  chord files with key files (the key of each stretch: 'E', 'C:minor', 'D:mixolydian'); a modal
              key counts as major or minor by its third
  billboard   chord files (full.lab) and the score-like salami_chords.txt, whose '# tonic:' lines give the
              tonic of each stretch but not the mode: the mode is the one whose tonic chord lasts longer
              there (C or Cm in C), else the one reference.key_from_chords picks on that tonic, else major.
              Songs listed twice in the index (the same title and artist) are read once
  marl        chord files alone: the key of the whole song is reference.key_from_chords on its chords

A song also in another set (the same title and artist) is read once, from the first set above that has it.
Files listed in data/chord_labels/exclude.txt (paths under data/chord_labels, or Billboard folder numbers:
the test songs and others that may become one) are left out.

The loop prior (chord_prior.LoopMotionPrior) comes from Billboard alone, the one set with bars: each
section's chords bar by bar ('.' repeats the chord before, a bar's chords share it equally, 'x3' repeats a
line), its cycle (loop_shape.cycle) and that cycle's shape (loop_shape.shape), when it has one.

The report checks that the key estimates agree with the keys given where both exist, and shows what the
prior says in musical terms: the numerals' shares, the borrowed and secondary chords against the key's own,
the commonest moves, the loops' kinds against 12tone's survey.

Usage:
  uv run scripts/chord_prior_build.py [--out data/chord_prior.json] [--alpha 0.5]
"""

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import loop_shape  # noqa: E402
from hearsight.chord_prior import ChordPrior, LoopMotionPrior, Numeral, kind_of, numeral, read_harte  # noqa: E402
from hearsight.pitch import Interval, PitchClass, note, triad  # noqa: E402
from hearsight.reference import RefChord, key_from_chords  # noqa: E402

LABELS = ROOT / "data" / "chord_labels"
MARL = "marl/files/Chord-Annotations-4b022ff5a95ff1d9ba1057ea4c982e45484d764f"
MINOR_MODES = {"minor", "aeolian", "dorian", "phrygian", "locrian"}
MAJOR_MODES = {"major", "ionian", "mixolydian", "lydian"}
# The numerals in words, for the report (a fact of the 12-note octave: one name per distance)
DEGREES = ["I", "♭II", "II", "♭III", "III", "IV", "♯IV", "V", "♭VI", "VI", "♭VII", "VII"]


def roman(n: Numeral) -> str:
    d, k = n
    return DEGREES[d].lower() if k == "min" else DEGREES[d] + ("" if k == "maj" else "x")


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower().replace("&", "and").removeprefix("the "))


def read_lab(path: Path) -> list[tuple[float, float, str]]:
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        p = line.split()
        if len(p) >= 3:
            out.append((float(p[0]), float(p[1]), " ".join(p[2:])))
    return out


def ref_chord(root: PitchClass, tones: frozenset[Interval]) -> RefChord:
    """For reference.key_from_chords: the kind its generous reading gives (sus and power chords count half there)."""
    k = triad(tones)
    return RefChord(root, k if k else ("5" if tones <= {Interval(0), Interval(7)} else "sus"), "", "")


def chords_of(lab: list[tuple[float, float, str]], unread: Counter[str]) -> list[tuple[float, float, PitchClass | None, frozenset[Interval]]]:
    out = []
    for s, e, label in lab:
        got = read_harte(label)
        if got is None and label not in ("N", "X"):
            unread[label] += 1
        out.append((s, e, got[0] if got else None, got[1] if got else frozenset()))
    return out


def by_key(chords, keys):
    """Split a song's chords by the key each starts in: [(minor, [(start, end, numeral or None)])]."""
    stretches: list[tuple[bool, list]] = []
    current = None
    for s, e, root, tones in chords:
        key = next((k for a, b, *k in keys if a <= s + 1e-6 < b), None)
        if key is None or key[0] is None:
            current = None
            continue
        tonic, minor = key
        if current != (tonic, minor):
            stretches.append((minor, []))
            current = (tonic, minor)
        stretches[-1][1].append((s, e, None if root is None else numeral(root, kind_of(tones), tonic)))
    return stretches


def song_key(chords):
    got = key_from_chords([(s, e, ref_chord(r, t)) for s, e, r, t in chords if r is not None])
    return got


def billboard_bars(text: str):
    """Billboard's salami_chords.txt -> (tonic stretches [(time, tonic)], sections [[(root or None, units)]])."""
    lines = text.splitlines()
    metre = 4
    tonics: list[tuple[float, PitchClass]] = []
    pending_tonic: PitchClass | None = None
    sections: list[list[tuple[PitchClass | None, int]]] = []
    for line in lines:
        if line.startswith("# tonic:"):
            pending_tonic = note(line.split(":", 1)[1].strip())
            continue
        if line.startswith("# metre:"):
            metre = int(line.split(":", 1)[1].strip().split("/")[0])
            continue
        if line.startswith("#") or not line.strip():
            continue
        t, _, rest = line.partition("\t")
        if pending_tonic is not None:
            tonics.append((float(t), pending_tonic))
            pending_tonic = None
        head = rest.split("|", 1)[0]
        if re.match(r"\s*[A-Z]'*,", head) or "silence" in head or "end" in head or "|" not in rest:
            sections.append([])
        bars = re.findall(r"\|([^|]*)(?=\|)", rest)
        repeat = re.search(r"\|\s*,?\s*x(\d+)", rest)
        line_bars = []
        if not sections:
            sections.append([])
        for bar in bars:
            beats = metre
            m = re.match(r"\s*\((\d+)/\d+\)", bar)
            if m:
                beats, bar = int(m.group(1)), bar[m.end():]
            chords = bar.split()
            if not chords:
                continue
            line_bars.append((beats, chords))
        for _ in range(int(repeat.group(1)) if repeat else 1):
            for beats, chords in line_bars:
                units = 60 * beats // len(chords)
                for c in chords:
                    sec = sections[-1]
                    if c == ".":
                        if sec:
                            sec[-1] = (sec[-1][0], sec[-1][1] + units)
                        continue
                    got = read_harte(c)
                    sec.append((got[0] if got else None, units))
    return tonics, [s for s in sections if s]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "chord_prior.json")
    ap.add_argument("--alpha", type=float, default=0.5)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    exclude_file = LABELS / "exclude.txt"
    exclude = {x.strip().replace("\\", "/") for x in exclude_file.read_text(encoding="utf-8").splitlines()
               if x.strip() and not x.startswith("#")} if exclude_file.exists() else set()
    prior, loops = ChordPrior(args.alpha), LoopMotionPrior(args.alpha)
    seen: set[str] = set()  # title + artist, normalised
    unread: Counter[str] = Counter()
    used: Counter[str] = Counter()
    left: Counter[str] = Counter()
    keys_by: Counter[str] = Counter()
    check: Counter[str] = Counter()  # key estimate against the given key
    three_up: Counter[str] = Counter()  # loops of 3 chords or more, as the survey counts them

    # Isophonics: keys given
    keyfiles = {(k.relative_to(LABELS / "isophonics/files/keylab").parts[0], k.stem): k
                for k in (LABELS / "isophonics/files/keylab").rglob("*.lab")}
    for f in sorted((LABELS / "isophonics/files/chordlab").rglob("*.lab")):
        rel = f.relative_to(LABELS).as_posix()
        artist = f.relative_to(LABELS / "isophonics/files/chordlab").parts[0]
        title = re.sub(r"^(CD\d_-_)?\d+\w*\s*(_-_)?\s*", "", f.stem).replace("_", " ")
        if rel in exclude:
            left["excluded"] += 1
            continue
        kf = keyfiles.get((artist, f.stem))
        if kf is None:
            left["isophonics: no key file"] += 1
            continue
        keys = []
        for s, e, text in read_lab(kf):
            if not text.startswith("Key"):
                continue
            tonic_s, _, mode = text.split()[-1].partition(":")
            mode = (mode or "major").lower()
            minor = True if mode in MINOR_MODES else False if mode in MAJOR_MODES else None
            try:
                tonic = note(tonic_s)
            except ValueError:
                minor = None
            keys.append((s, e, tonic if minor is not None else None, minor))
        chords = chords_of(read_lab(f), unread)
        main_key = max(((k[2], k[3]) for k in keys if k[2] is not None),
                       key=lambda x: sum(b - a for a, b, *k in keys if (k[0], k[1]) == x), default=None)
        est = song_key(chords)
        if main_key and est:
            check["isophonics key"] += est == (main_key[0], main_key[1])
            check["isophonics tonic"] += est[0] == main_key[0]
            check["isophonics n"] += 1
        for minor, stretch in by_key(chords, [(a, b, t, m) for a, b, t, m in keys]):
            prior.add(stretch, minor)
        seen.add(norm(title) + norm(artist))
        used["isophonics"] += 1
        keys_by["isophonics: key files"] += 1

    # Billboard: tonic given, mode from the chords
    index = {r["id"].zfill(4): r for r in csv.DictReader(open(LABELS / "billboard/archive/billboard-2.0-index.csv", encoding="utf-8"))}
    for folder in sorted((LABELS / "billboard/files/McGill-Billboard").iterdir()):
        rel = folder.relative_to(LABELS).as_posix()
        text = (folder / "salami_chords.txt").read_text(encoding="utf-8", errors="replace")
        title = re.search(r"# title: (.*)", text)
        artist = re.search(r"# artist: (.*)", text)
        ident = norm(title.group(1) if title else folder.name) + norm(artist.group(1) if artist else "")
        if folder.name in exclude or rel in exclude:
            left["excluded"] += 1
            continue
        if ident in seen:
            left["billboard: read already"] += 1
            continue
        seen.add(ident)
        tonics, sections = billboard_bars(text)
        for sec in sections:
            known = loop_shape.held(sec)
            cyc = loop_shape.cycle(known)
            if known and sum(n for _, n in cyc) < sum(n for _, n in known):  # the section repeats a cycle
                sh = loop_shape.shape(cyc)
                if sh:
                    loops.add(sh)
                    if len({r for slot in sh["slots"] for r in slot}) >= 3:
                        three_up[loop_shape.label(sh)] += 1
        chords = chords_of(read_lab(folder / "full.lab"), unread)
        bounds = [t for t, _ in tonics] + [float("inf")]
        keys = []
        for (t0, tonic), t1 in zip(tonics, bounds[1:]):
            part = [c for c in chords if t0 - 1e-6 <= c[0] < t1 and c[2] is not None]
            dur = Counter()
            for s, e, r, tones in part:
                if r == tonic:
                    dur[kind_of(tones)] += e - s
            if dur["min"] != dur["maj"]:
                minor = dur["min"] > dur["maj"]
                keys_by["billboard: tonic chord"] += 1
            else:
                est = song_key(part)
                if est and est[0] == tonic:
                    minor = est[1]
                    keys_by["billboard: key_from_chords"] += 1
                else:
                    minor = False
                    keys_by["billboard: major by default"] += 1
            keys.append((t0 if keys else 0.0, t1, tonic, minor))
        if tonics:
            est = song_key(chords)
            first = tonics[0][1]
            if est:
                check["billboard tonic"] += est[0] == first
                check["billboard n"] += 1
        for minor, stretch in by_key(chords, keys):
            prior.add(stretch, minor)
        used["billboard"] += 1
        _ = index  # the index's ranks and dates are not used

    # MARL: key estimated
    for f in sorted((LABELS / MARL).rglob("*.lab")):
        rel = f.relative_to(LABELS).as_posix()
        parts = f.relative_to(LABELS / MARL).parts
        artist = parts[1] if parts[0] == "uspopLabels" else "rwc"
        title = re.sub(r"^\d+-", "", f.stem).replace("_", " ")
        if rel in exclude:
            left["excluded"] += 1
            continue
        ident = norm(title) + norm(artist.replace("_", " "))
        if ident in seen:
            left["marl: read already"] += 1
            continue
        seen.add(ident)
        chords = chords_of(read_lab(f), unread)
        est = song_key(chords)
        if est is None:
            left["marl: no key"] += 1
            continue
        for minor, stretch in by_key(chords, [(0.0, float("inf"), est[0], est[1])]):
            prior.add(stretch, minor)
        used["marl"] += 1
        keys_by["marl: key_from_chords"] += 1

    prior.save(args.out, loops)
    print(f"Wrote {args.out}")
    print("Songs read:", dict(used), "left out:", dict(left))
    print("Keys:", dict(keys_by), "| stretches in one key: major", prior.songs[False], "minor", prior.songs[True])
    print(f"Key from the chords against the key given: Isophonics key {check['isophonics key']}/{check['isophonics n']}, "
          f"tonic {check['isophonics tonic']}/{check['isophonics n']}; Billboard tonic {check['billboard tonic']}/{check['billboard n']}")
    print(f"Chords {len(prior.lengths)}, mean length {prior.mean_length:.2f} s; labels not read: {sum(unread.values())} "
          f"({', '.join(f'{k} {v}' for k, v in unread.most_common(8))})")
    for minor in (False, True):
        k = "minor" if minor else "major"
        print(f"\n== {k} keys: share of the time (and of the changes)")
        ranked = sorted(prior.numerals, key=lambda n: -prior.share(minor, n))
        print("  " + "  ".join(f"{roman(n)} {100 * prior.share(minor, n):.1f} ({100 * prior.frequency(minor, n):.1f})" for n in ranked[:18]))
        pairs = [((2, "maj"), (2, "min")), ((4, "maj"), (4, "min")), ((5, "maj"), (5, "min")), ((7, "maj"), (7, "min")),
                 ((9, "maj"), (9, "min")), ((0, "maj"), (0, "min")), ((10, "maj"), (11, "other")), ((3, "maj"), (8, "maj"))]
        print("  pairs: " + "  ".join(f"{roman(a)} {100 * prior.share(minor, a):.1f} / {roman(b)} {100 * prior.share(minor, b):.1f}"
                                      for a, b in ((tuple(map(lambda x: (Interval(x[0]), x[1]), p)))for p in pairs)))
        moves = Counter({(a, n): v for a, f in prior.keys[minor].after1.items() for n, v in f.items()})
        total = sum(moves.values())
        print("  commonest moves: " + "  ".join(f"{roman(a)}→{roman(n)} {100 * v / total:.1f}" for (a, n), v in moves.most_common(14)))
        three = Counter({(ab, n): v for ab, f in prior.keys[minor].after2.items() for n, v in f.items()})
        t3 = sum(three.values())
        print("  commonest 3 chords: " + "  ".join(f"{roman(a)}-{roman(b)}-{roman(n)} {100 * v / t3:.1f}" for ((a, b), n), v in three.most_common(12)))
        tonic = (Interval(0), "min" if minor else "maj")
        for before in ([tonic], [(Interval(7), "maj")], [(Interval(5), "maj")], [(Interval(0), "min" if minor else "maj"), (Interval(5), "maj")]):
            print(f"  after {'-'.join(map(roman, before))}: " + "  ".join(f"{roman(n)} {100 * p:.0f}%" for n, p in prior.likeliest(minor, before, 5)))
    total = sum(loops.kinds.values())
    print(f"\n== loops (Billboard sections that repeat a cycle with a 4-slot shape): {total}")
    print("  " + "  ".join(f"{k} {100 * v / total:.0f}%" for k, v in loops.kinds.most_common()))
    print(f"  of 3 chords or more ({sum(three_up.values())}): " + "  ".join(f"{k} {100 * v / sum(three_up.values()):.0f}%" for k, v in three_up.most_common()))
    print("  anchors (slot: loops): " + "  ".join(f"{k}: {v}" for k, v in sorted(loops.anchors.items())))
    print("  next change after a change by: " + "; ".join(
        f"{m}: " + ", ".join(f"{x} {100 * p:.0f}%" for x, p in loops.next_change(m).items()) for m in ("fourth or fifth", "step", "weak")))


if __name__ == "__main__":
    main()
