"""Compare our chord tables with two public libraries, music21 and pychord.

For each of the 12 roots and each chord quality of hearsight/harmony.py (CHORDS and EXTENDED), the
chord's notes are worked out three ways: from our table, by music21's chord-symbol reader and by
pychord. The libraries are a second opinion, not the answer key: where they differ from us the
difference is listed in KNOWN with its reason, and the test fails only on a difference that is not
listed (a table edited by mistake, a library that changed its reading) or on a listed one that has
gone (the list is out of date).

What the differences are today:
  left out on purpose  our 13, maj13 and m11 leave out the 9th or 11th that players leave out; the
                       libraries stack every third
  not read             a library has no such name
  misread              pychord reads 6/9 as a 6 chord (the 9 is taken for a bass note)

Limits: the notes only (pitch classes), not the spelling, the bass or the voicing; music21 is given
flat roots in its own writing (B-), since it reads "Bb7" as a chord on B.

Usage:
  uv run scripts/theory_libs_test.py
"""

import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from music21 import harmony as m21  # noqa: E402
from pychord import Chord as PyChord  # noqa: E402

from hearsight import harmony  # noqa: E402
from hearsight.pitch import FLAT_NAMES  # noqa: E402

OURS = {q: iv for q, iv in {**harmony.CHORDS, **harmony.EXTENDED}.items() if q != " (bass)"}

# (library, quality) -> what the library does: "unread", or the semitones above the root it gives
KNOWN: dict[tuple[str, str], str | tuple[int, ...]] = {
    ("music21", "6/9"): "unread", ("music21", "maj9"): "unread", ("music21", "maj13"): "unread",
    ("music21", "maj9♯11"): "unread",
    ("music21", "13"): (0, 2, 4, 5, 7, 9, 10), ("music21", "m11"): (0, 2, 3, 5, 7, 10),
    ("pychord", "maj9♯11"): "unread",
    ("pychord", "6/9"): (0, 4, 7, 9),
    ("pychord", "13"): (0, 2, 4, 5, 7, 9, 10), ("pychord", "maj13"): (0, 2, 4, 5, 7, 9, 11),
    ("pychord", "m11"): (0, 2, 3, 5, 7, 10),
}


def written(quality: str) -> str:
    return quality.replace("♭", "b").replace("♯", "#")


def music21_notes(root: int, quality: str) -> set[int]:
    name = FLAT_NAMES[root].replace("♭", "-") + written(quality)
    return set(m21.ChordSymbol(name).pitchClasses)


def pychord_notes(root: int, quality: str) -> set[int]:
    name = FLAT_NAMES[root].replace("♭", "b") + written(quality)
    return {n % 12 for n in PyChord(name).components(visible=False)}


def main() -> int:
    unexpected: list[str] = []
    for library, read in (("music21", music21_notes), ("pychord", pychord_notes)):
        same = listed = 0
        for quality, above in OURS.items():
            for root in range(12):
                ours = {(root + int(i)) % 12 for i in above}
                try:
                    got: str | tuple[int, ...] = tuple(sorted((n - root) % 12 for n in read(root, quality)))
                    agrees = {(root + i) % 12 for i in got} == ours
                except Exception:  # each library has its own error for a name it can't read
                    got, agrees = "unread", False
                known = KNOWN.get((library, quality))
                if agrees and known is None:
                    same += 1
                elif not agrees and got == known:
                    listed += 1
                else:
                    unexpected.append(f"{library} {FLAT_NAMES[root]}{quality}: ours "
                                      f"{tuple(sorted(int(i) for i in above))}, theirs {got}, listed {known}")
        total = 12 * len(OURS)
        print(f"{library}: {same}/{total} chords the same, {listed} differ as listed "
              f"({sum(1 for lib, _ in KNOWN if lib == library)} qualities)")
    for line in unexpected:
        print("  NOT LISTED", line)
    print("OK" if not unexpected else f"{len(unexpected)} differences not listed")
    return 1 if unexpected else 0


if __name__ == "__main__":
    sys.exit(main())
