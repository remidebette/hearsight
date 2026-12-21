"""Harmony trees (hearsight/harmony_tree.py) against the experts' trees of the Jazz Harmony Treebank.

The treebank (Harasim, Finkensiep, Ericson, O'Donnell and Rohrmeier, "The Jazz Harmony Treebank", ISMIR 2020;
https://github.com/DCMLab/JazzHarmonyTreebank, CC BY-NC-SA 4.0) is not in this repository: give the path of its
`treebank.json` (default `<private>/datasets/jht/treebank.json`).

For each of its 150 analysed tunes, as music-conjectures' test bench reads them (`scripts/jht_convert.py`,
`scripts/jht_metre.py`): the chords are the leaves of the first complete tree, the key is the tune's `key` field (or,
with --key-from-head, the root of the chord heading the experts' tree, minor when that chord is minor), the strength of
each chord from its bar and beat (bars counted from the tune's first; the chord after the last, when the tree ends on
the first chord played again, the bar after the last). The score is the share of the program's parts of two chords or
more that are parts of the experts' tree, over every tune (as the bench counts it: both trees have one part fewer than
chords, so it is also the share of the experts' parts found).

Chord forms: the treebank's (its readme) read as waiting.py's families and sevenths; m6 and m^7 as minor, 6 as major,
sus and + as none (waiting.py reads no sus or augmented chord), unless --sus-as-dominant reads sus as a dominant
seventh.

Usage:
  uv run scripts/tree_eval.py [--treebank PATH] [--key-from-head] [--sus-as-dominant] [--rule B] [--unexplained B]
                              [--rhythm W] [--pop]
      prints the score with the costs given and, beside it, with no rhythm and with the rhythm alone (every cut
      explained); nothing names a tune
"""

import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import harmony_tree as ht, paths, waiting  # noqa: E402

# The treebank's chord forms as half steps above the root (m6, m^7: the minor triad; 6: the major one)
FORMS = {"": [0, 4, 7], "^": [0, 4, 7], "^7": [0, 4, 7, 11], "6": [0, 4, 7], "7": [0, 4, 7, 10], "m": [0, 3, 7],
         "m7": [0, 3, 7, 10], "m6": [0, 3, 7], "m^7": [0, 3, 7], "%7": [0, 3, 6, 10], "%": [0, 3, 6, 10],
         "o7": [0, 3, 6, 9], "o": [0, 3, 6], "sus": [], "sus7": [], "+": [], "+7": []}


def read_chord(label: str, sus_as_dominant: bool) -> waiting.Chord | None:
    m = re.fullmatch(r"([A-G])([#b]?)(.*)", label)
    if not m:
        raise ValueError(label)
    root = m.group(1) + {"#": "♯", "b": "♭", "": ""}[m.group(2)]
    form = m.group(3)
    if sus_as_dominant and form.startswith("sus"):
        return waiting.Chord(waiting.place_of_name(root), "maj", "7")
    return waiting.chord_of(root, FORMS[form])


def leaves_and_spans(tree: dict, start: int = 0) -> tuple[list[str], set[tuple[int, int]]]:
    if not tree["children"]:
        return [tree["label"]], set()
    leaves: list[str] = []
    out: set[tuple[int, int]] = set()
    pos = start
    for child in tree["children"]:
        ls, sp = leaves_and_spans(child, pos)
        leaves += ls
        out |= sp
        pos += len(ls)
    if pos - start >= 2:
        out.add((start, pos))
    return leaves, out


def strength_at(measure: int, beat: int, per_bar: int) -> int:
    return ht.strength(Fraction((measure - 1) * per_bar + beat - 1), Fraction(per_bar))


def tunes(path: Path, key_from_head: bool, sus_as_dominant: bool) -> list[tuple[list, list[int], waiting.Key, set]]:
    out = []
    for tune in json.load(open(path, encoding="utf-8")):
        if "trees" not in tune:
            continue
        root = tune["trees"][0]["complete_constituent_tree"]
        leaves, gold = leaves_and_spans(root)
        when = list(zip(tune["measures"], tune["beats"])) + [(tune["measures"][-1] + 1, 1)]
        chords = tune["chords"] + tune["chords"][:1]
        per_bar = tune["meter"]["numerator"]
        if chords[:len(leaves)] != leaves:
            continue   # the leaves are not the tune's first chords (four tunes): left out
        strong = [strength_at(m, b, per_bar) for m, b in when[:len(leaves)]]
        if key_from_head:
            head = read_chord(root["label"], sus_as_dominant)
            mode = "minor" if head is not None and head.family == "min" else "major"
            place = head.place if head is not None else 0
        else:
            k = tune["key"]
            mode = "minor" if k[0].islower() else "major"
            m = re.fullmatch(r"([A-G])([#b]?)", k[0].upper() + k[1:].replace("-", "b"))
            if not m:
                raise ValueError(k)
            place = waiting.place_of_name(m.group(1) + {"#": "♯", "b": "♭", "": ""}[m.group(2)])
        out.append(([read_chord(c, sus_as_dominant) for c in leaves], strong, waiting.Key(place, mode), gold))
    return out


def score(data: list, costs: ht.Costs, pop: bool) -> tuple[int, int]:
    hit = total = 0
    for chords, strong, key, gold in data:
        best = ht.trees(chords, strong, key, waiting.CLOCKS[12], pop, costs, 1)[0]
        got = ht.spans(best)
        hit += len(got & gold)
        total += len(got)
    return hit, total


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--treebank", type=Path, default=paths.PRIVATE / "datasets" / "jht" / "treebank.json")
    ap.add_argument("--key-from-head", action="store_true")
    ap.add_argument("--sus-as-dominant", action="store_true")
    ap.add_argument("--rule", type=float, default=ht.Costs.rule)
    ap.add_argument("--unexplained", type=float, default=ht.Costs.unexplained)
    ap.add_argument("--rhythm", type=float, default=ht.Costs.rhythm)
    ap.add_argument("--pop", action="store_true")
    a = ap.parse_args()
    if not a.treebank.exists():
        sys.exit(f"no treebank at {a.treebank}: give --treebank PATH (README of this script)")
    data = tunes(a.treebank, a.key_from_head, a.sus_as_dominant)
    rows = [("costs given", ht.Costs(a.rule, a.unexplained, a.rhythm)),
            ("no rhythm", ht.Costs(a.rule, a.unexplained, 0.0)),
            ("rhythm alone", ht.Costs(a.rule, a.rule, a.rhythm))]
    print(f"{len(data)} tunes")
    for label, costs in rows:
        h, n = score(data, costs, a.pop)
        print(f"{label:14} rule {costs.rule:g} unexplained {costs.unexplained:g} rhythm {costs.rhythm:g}: "
              f"{h} of {n} parts, {100 * h / n:.1f}%")


if __name__ == "__main__":
    main()
