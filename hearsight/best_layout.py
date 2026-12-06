"""Which layout of the device is best: four measures of a layout over the Exquis's 61 pads.

A layout is two whole numbers of semitones, the device's step up-right ("4st" in the Exquis app) and up-left
("3st"), the device held straight (hearsight/pads.py: `Steps`, `WINDOW`). How the device is held does not change
which note is on which pad, so it enters no measure: it only decides which way runs left to right. The measures:

  span            the highest note minus the lowest (pads.span): 70 in the tilted Tonnetz (7, 4)
  distinct        how many different notes (pads.distinct): 61, every pad its own note
  complete        the longest run of semitones in a row that are all on some pad, the range where any melody
                  fits: 53 in the tilted Tonnetz, 61 in the most chromatic layout (6, 5)
  hand_variety    for each pad, how many of the clock's notes are on the device's pads at most two steps from it
                  (the pad and up to 18 around it), summed over the 61 pads: 670 of the 732 possible in the
                  tilted Tonnetz (10.98 a pad), 522 in the most chromatic one (8.56)

The first three do not depend on the size of the clock; the hand variety does (`size`, 12 by default: a fact of the
12-note octave), and only through the steps round the clock.

What is found (spec/lean/MusicSpec/BestLayout.lean proves it for every pair of whole numbers): the hand variety is at
most 670, reached by 16 pairs of steps round the clock; the complete range is at most the number of different notes,
at most 61, and 61 exactly for (±5, ±6) and (±6, ±5); steps of more than 20 semitones together leave at most 11
semitones in a row. Among the layouts with the most notes under the hand the longest complete range is 53, reached
exactly by the tilted Tonnetz, the same with its thirds swapped (4, 7) and both upside down; any longer complete range
leaves at most 522 notes under the hand. So the tilted Tonnetz is the best balance of the two, not the winner of
each: the most chromatic layout has more complete range, and the range alone grows without end with the steps.
The 4th-across Tonnetz (5, -4) comes next (51).

A Tonnetz (`is_tonnetz`): the three directions, up-right, up-left and right (up-right minus up-left), are a fifth, a
major third and a minor third, each up or down, in some order (on 12 notes). Then every small triangle of pads is a
major or a minor triad.

How soon a line of pads names the same note again (`comes_back`): steps of k semitones bring a note back after
size / gcd(size, k) of them, a fact of the clock, not of 12. Read with pads.room, the longest line in each direction
of a setting: on the tilted Tonnetz the minor thirds, back after 4 pads, have the short lines of 6, and the fifths
(back after 12) and the major thirds (after 3) the lines of 11.

Limits: the reach of a hand (two steps) is a choice of this measure, not a fact about hands; the device's pads are a
fact of the instrument. scripts/spec_test.py compares these measures with the spec's on the 841 layouts with
|up-right| + |up-left| <= 20 (best.tsv).

Standard library only.
"""

import math
from typing import Literal

from hearsight.pads import WINDOW, Pad, SettingName, Steps, distinct, on_device, span, steps_of, window_notes
from hearsight.pitch import Interval, interval

Leg = Literal["fifth", "major third", "minor third"]

REACH = 2  # how many steps from a pad the hand reaches: a choice of this measure
# On 12 notes: the interval a step plays, up or down, as a distance within the octave
LEGS: dict[Interval, Leg] = {Interval(7): "fifth", Interval(5): "fifth", Interval(4): "major third",
                             Interval(8): "major third", Interval(3): "minor third", Interval(9): "minor third"}


def steps_away(difference: Pad) -> int:
    """How many steps apart two pads are, given the difference between them: 1 for the six neighbours, 2 for the
    pad two rows up (1, 1)."""
    a, b = difference
    return max(abs(a), abs(b), abs(a + b))


WITHIN_REACH: tuple[Pad, ...] = tuple((a, b) for a in range(-REACH, REACH + 1) for b in range(-REACH, REACH + 1)
                                      if steps_away((a, b)) <= REACH)


def nearby(pad: Pad) -> list[Pad]:
    """The device's pads at most REACH steps from `pad`: 19 in the middle of the device, 7 at pad 0 (a corner)."""
    return [(pad[0] + a, pad[1] + b) for a, b in WITHIN_REACH if on_device((pad[0] + a, pad[1] + b))]


def complete(setting: SettingName | Steps) -> int:
    """The longest run of semitones in a row that are all on some pad: 53 in the tilted Tonnetz, 41 with the Exquis
    setting (every semitone of its 40), 61 for (6, 5)."""
    notes, best = set(window_notes(setting)), 0
    for n in notes:
        if n - 1 not in notes:  # a run starts here
            k = 0
            while n + k in notes:
                k += 1
            best = max(best, k)
    return best


def under_hand(setting: SettingName | Steps, pad: Pad, size: int = 12) -> int:
    """How many of a clock of `size` notes are on the device's pads at most REACH steps from `pad` (12 by default, a
    fact of the 12-note octave): 12 on the middle pad of the tilted Tonnetz, 7 at pad 0, a corner."""
    up_right, up_left = steps_of(setting)
    return len({(up_right * a + up_left * b) % size for a, b in nearby(pad)})


def hand_variety(setting: SettingName | Steps, size: int = 12) -> int:
    """The notes under the hand at each pad, summed over the 61 pads: 670 in the tilted Tonnetz and with the Exquis
    setting (10.98 of 12 a pad), 522 for (6, 5)."""
    return sum(under_hand(setting, pad, size) for pad in WINDOW)


def measures(setting: SettingName | Steps) -> tuple[int, int, int, int]:
    """Span, different notes, complete range and notes under the hand on 12 notes: (70, 61, 53, 670) for the tilted
    Tonnetz, (50, 51, 51, 670) for the 4th-across one."""
    return span(setting), distinct(setting), complete(setting), hand_variety(setting)


def leg(semitones: int) -> Leg | None:
    """On 12 notes, the interval a step plays up or down: a fifth for 7 or 5 (a fifth down), a major third for 4 or
    -4, a minor third for 3 or 9; None for any other."""
    return LEGS.get(interval(semitones))


def comes_back(semitones: int, size: int = 12) -> int:
    """After how many steps of `semitones` the same note comes back, on a clock of `size` notes (12 by default): size
    divided by the greatest common divisor of size and the step. On 12 notes 12 for a fifth (7 or 5, up or down) and for
    a half step, 3 for a major third, 4 for a minor third, 2 for the tritone, 1 for no step; on 24 notes 12 for a fifth
    (14). So a line of pads a fifth apart names 12 notes before one comes back, a line of minor thirds only 4."""
    return size // math.gcd(size, semitones)


def is_tonnetz(setting: SettingName | Steps) -> bool:
    """Whether up-right, up-left and right are a fifth, a major third and a minor third, each up or down, in some
    order (on 12 notes): the tilted Tonnetz (7, 4) and the 4th-across one (5, -4) are, the Exquis setting (4, 3) is
    not (right is a half step)."""
    up_right, up_left = steps_of(setting)
    legs = [leg(up_right), leg(up_left), leg(up_right - up_left)]
    return None not in legs and len(set(legs)) == 3
