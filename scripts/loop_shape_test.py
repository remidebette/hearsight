"""Test the loop shape (hearsight/loop_shape.py) on hand-made loops whose shape follows from the model's rules.

Each case is one cycle of (chord, beats) from the loop's first slot, with the kind, name, roles and
resting slots expected. Covers the four common chords in two rotations, I-vi-IV-V, a ii-V-I, a loop
of steps and 4ths only, an all-3rds one, a two-chord loop, a 3-chord loop (one chord over two slots),
a 5-chord loop (two chords in one slot), a length that doesn't split in four, a scale (too many
chords), a section starting within a chord, beats with no chord shown (band mode's cycle can have
them: the chord before still sounds); then the cycle found in a section's chords (cycle()):
a loop played twice, no repeat, and a loop played two or three times from within one of its chords.

Usage:
  uv run scripts/loop_shape_test.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight.harmony import SHARP_NAMES  # noqa: E402
from hearsight.loop_shape import cycle, describe, shape  # noqa: E402

PC = {n: i for i, n in enumerate(SHARP_NAMES)}
C, S, D, I = "connector", "signpost", "destination", "island"

CASES = [  # chords "root:beats ...", then (kind, name, roles, anchors), or None for no shape
    ("C:2 G:2 A:2 F:2", ("balanced", "Cascade", [C, C, D, S], [3])),  # I-V-vi-IV: arrives on vi
    ("A:2 F:2 C:2 G:2", ("balanced", "Cascade", [D, S, C, C], [1])),  # vi-IV-I-V: the same loop from vi
    ("D:2 G:2 C:4", ("balanced", "Cascade", [C, C, D, S], [3])),  # ii-V-I, I held 2 slots
    ("C:2 A:2 F:2 G:2", ("balanced", "Disc", [D, I, S, C], [1])),  # I-vi-IV-V, the doo-wop loop
    ("C:2 D:2 G:2 F:2", ("extreme", "all connectors", [C, C, C, C], [])),  # steps and 4ths only
    ("C:4 G:4", ("extreme", "signpost and destination", [D, S, D, S], [1, 3])),  # two chords a 5th apart
    ("C:2 A:2 F:2 D:2", ("subdued", "islands", [D, I, I, S], [1])),  # 3rds down, then a step back up
    ("C:4 G:2 F:2", ("balanced", "Cascade", [D, S, C, C], [1])),  # 3 chords: C over two slots
    ("C:2 G:2 A:2 F:1 G:1", ("balanced", "Cascade", [C, C, D, S], [3])),  # 5 chords: F->G in slot 4
    ("C:2 G:2 A:2", None),  # 6 beats: no four slots
    ("C:1 D:1 E:1 F:1 G:1 A:1 B:1 C:1", None),  # 8 chords: two in every slot, a scale, not a loop
    ("F:4 C:8 D#:8 A#:8 F:4", ("balanced", "Cascade", [C, D, S, C], [2])),  # starts a bar into F: read from F
    ("F:4 G:4 E:3 F:1 F:4", ("subdued", "islands", [S, D, I, I], [2])),  # E->F in slot 3: read from the start
    ("C:2 G:2 A:2 N:2", ("balanced", "Disc", [S, C, D, I], [3])),  # no chord shown: A still sounds, held 2 slots
    ("N:2 C:2 G:2 F:2", ("balanced", "Cascade", [S, C, C, D], [4])),  # no chord at the start: the last chord, F
]
CYCLES = [  # a section's chords, then the cycle found in it
    ("C:4 G:4 C:4 G:4", "C:4 G:4"),  # the loop twice
    ("C:2 G:2 A:2 F:2 C:2 G:2 A:2 E:2", "C:2 G:2 A:2 F:2 C:2 G:2 A:2 E:2"),  # no repeat: all of it
    ("C:2 G:4 A:4 F:4 C:4 G:4 A:4 F:4 C:2", "C:2 G:4 A:4 F:4 C:2"),  # the loop twice, from within its C
    ("C:1 G:4 A:4 F:4 C:4 G:4 A:4 F:4 C:4 G:4 A:4 F:4 C:3", "C:1 G:4 A:4 F:4 C:3"),  # three times, 3 beats into C
    ("C:2 G:4 A:4 F:4 C:4 G:4 A:4 E:4 C:2", "C:2 G:4 A:4 F:4 C:4 G:4 A:4 E:4 C:2"),  # ends on C, no repeat
]


def parse(text):
    """'C:2 N:2' -> [(0, 2), (None, 2)]: N for no chord shown."""
    return [(None if c.startswith("N:") else PC[c.split(":")[0].replace("#", "♯")], int(c.split(":")[1]))
            for c in text.split()]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    fails = 0
    for text, want in CASES:
        sh = shape(parse(text))
        got = (sh["kind"], sh["name"], sh["roles"], sh["anchors"]) if sh else None
        ok = got == want
        fails += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {text:22s} {describe(sh, SHARP_NAMES) or 'no shape'}")
        if not ok:
            print(f"     expected {want}")
    for text, want in CYCLES:
        got = cycle(parse(text))
        ok = got == parse(want)
        fails += not ok
        print(f"{'ok  ' if ok else 'FAIL'} cycle of {text}: {' '.join(f'{SHARP_NAMES[r]}:{b}' for r, b in got)}")
    total = len(CASES) + len(CYCLES)
    print(f"\n{total - fails}/{total} as expected")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
