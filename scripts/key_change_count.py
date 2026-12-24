"""How often songs change key, how far the home moves, and which chord leads into the new key: counted on public charts.

The sets are those of scripts/next_count.py, from ChoCo: the Rock Corpus (T. de Clercq and D. Temperley, 2011) and McGill
Billboard (J. A. Burgoyne, J. Wild and I. Fujinaga, 2011), whose charts give the home note at every moment. A song that
sounds in both is read once, from the Rock Corpus. A home counts when at least STAY chords in a row are heard above it, so that
a passing label is not a change of key. A song counts once for each distance, however often it goes there.

  distance   half steps from the old home up to the new one, 0 to 11
  and back   songs that leave a home and come back to it: the last chord before each of the two changes, in both keys
  way in     the last chord before the change, as its numeral above the new home and above the old one

  lifted by  a half or a whole step up: the chords just before the first new I, whichever key they are labelled in, sorted in the four
             ways of D. Griffiths, "Elevating Form and Elevating Modulation", Popular Music 34(1), 2015, pp. 22-44 (the author's copy, pp. 10-17): the old I
             or the old V straight to the new I, or either by the new V; any other chord apart, and a new I that comes late

What it is for: which changes of key the sketchpad offers.

Limits: the homes are the annotators'; both sets give a home note and no mode, so a move from a major key to its relative minor is
seen only when they moved the home. How a change sounds is not said by a count.

Usage:
  uv run scripts/key_change_count.py [--choco DIR]
"""

import argparse
import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import keypath_eval  # noqa: E402
import next_count  # noqa: E402
from hearsight import schemas  # noqa: E402
from hearsight.pitch import PitchClass, between  # noqa: E402

LATE = 4   # chords of the new key before its I, past which no chord is said to lead to it: our choice
STAY = 4   # chords in a row above a home for it to count: our choice


def homes(song: keypath_eval.Song) -> list[tuple[PitchClass, list[tuple[PitchClass, schemas.ThirdFamily]]]]:
    """The song's homes in order, each with the chords heard above it (one held or struck again counted once), those too
    short left out and the same home on both sides of one joined."""
    heard = [(PitchClass(label.tonic), (PitchClass(h.triad[0]), h.triad[1]))
             for h, label in zip(song.chords, song.labels, strict=True) if h.triad is not None and label is not None]
    parts = [(tonic, [c for c, _ in groupby(c for _, c in part)]) for tonic, part in groupby(heard, key=lambda x: x[0])]
    out: list[tuple[PitchClass, list[tuple[PitchClass, schemas.ThirdFamily]]]] = []
    for tonic, chords in parts:
        if len(chords) < STAY:
            continue
        if out and out[-1][0] == tonic:
            out[-1][1].extend(chords)
        else:
            out.append((tonic, list(chords)))
    return out


def both(chord: tuple[PitchClass, schemas.ThirdFamily], old: PitchClass, new: PitchClass) -> str:
    """A chord's numerals in the old key and in the new one."""
    here, there = (schemas.word_of((between(home, chord[0]), chord[1])) for home in (old, new))
    return f"{here} of the old key, {there} of the new"


def way_up(before: list[tuple[PitchClass, schemas.ThirdFamily]], after: list[tuple[PitchClass, schemas.ThirdFamily]],
           old: PitchClass, new: PitchClass) -> str:
    """Which of Griffiths's four ways leads from the chords `before` a change to the first new I in those `after` it."""
    word = lambda home, chord: schemas.word_of((between(home, chord[0]), chord[1])).replace("i", "I")  # noqa: E731
    at = next((i for i, c in enumerate(after[:LATE + 1]) if word(new, c) == "I"), None)
    if at is None:
        return "the new I late"
    *_, second, last = [*before, *after[:at]]
    by = schemas.word_of((between(new, last[0]), last[1])) == "V"
    said = {"I": "the old I", "V": "the old V"}.get(schemas.word_of((between(old, (c := second if by else last)[0]), c[1])).replace("i", "I"), "another chord")
    return said + (", the new V" if by else "")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--choco", type=Path, default=ROOT / "data" / "choco")
    args = ap.parse_args()
    if not (args.choco / "partitions").is_dir():
        sys.exit(f"no ChoCo in {args.choco}: scripts/move_count.py says how to fetch it")
    seen: set[str] = set()
    for name, (partition, folder) in next_count.SETS.items():
        songs: dict[str, list] = {}
        for f in keypath_eval.choco_files(args.choco / "partitions" / partition / "choco" / folder, partition):
            title, whole = next_count.names(f)
            if whole in songs or title in seen or (song := keypath_eval.choco(f)) is None:
                continue
            songs[whole] = homes(song)
        seen |= {whole.split("/")[0] for whole in songs}
        far: Counter[int] = Counter()
        ways: dict[int, Counter[str]] = defaultdict(Counter)
        trips: Counter[int] = Counter()
        goes: dict[int, Counter[str]] = defaultdict(Counter)
        returns: dict[int, Counter[str]] = defaultdict(Counter)
        lifted: dict[int, Counter[str]] = {1: Counter(), 2: Counter()}
        moved = back = last = 0
        for parts in songs.values():
            steps = [(int(between(a[0], b[0])), a, b) for a, b in zip(parts, parts[1:], strict=False)]
            moved += bool(steps)
            back += len(parts) > 2 and any(a[0] == b[0] for a, b in zip(parts, parts[2:], strict=False))
            last += len(parts) == 2
            for d, a, b in {int(between(a[0], b[0])): (int(between(a[0], b[0])), a, b)
                            for a, b, c in zip(parts, parts[1:], parts[2:], strict=False) if a[0] == c[0]}.values():
                trips[d] += 1
                goes[d][both(a[1][-1], a[0], b[0])] += 1
                returns[d][both(b[1][-1], a[0], b[0])] += 1
            for d, a, b in {d: (d, a, b) for d, a, b in reversed(steps) if d in lifted}.values():
                lifted[d][way_up(a[1], b[1], a[0], b[0])] += 1
            far.update({d for d, _, _ in steps})
            for d, words in {(d, f"{schemas.word_of((between(b[0], a[1][-1][0]), a[1][-1][1]))} of the new key, "
                                 f"{schemas.word_of((between(a[0], a[1][-1][0]), a[1][-1][1]))} of the old") for d, a, b in steps}:
                ways[d][words] += 1
        print(f"\n{name}: {len(songs)} songs, {moved} change key ({moved / len(songs):.0%}); {last} move once and stay, {back} go and come back")
        for d, n in far.most_common():
            print(f"  up {d:2} half steps: {n:3} songs   before it: " + "; ".join(f"{w} {k}" for w, k in ways[d].most_common(3)))
        for d, by in lifted.items():
            print(f"  lifted by {d}: {by.total():3} songs   " + "; ".join(f"{w} {k}" for w, k in by.most_common()))
        for d, n in trips.most_common(4):
            print(f"  up {d:2} and back: {n:3} songs   leaves by " + "; ".join(f"{w} {k}" for w, k in goes[d].most_common(2))
                  + "   comes back by " + "; ".join(f"{w} {k}" for w, k in returns[d].most_common(2)))


if __name__ == "__main__":
    main()
