"""The pads of a hexagonal keyboard in two note layouts, and the shape of a chord on them.

A pad is reached from a starting pad by `a` steps up-right and `b` steps up-left (negative for the
other way): Pad (a, b). The pad to the right is one step up-right and one down-left, (a + 1, b - 1),
and the pad two rows straight up is (a + 1, b + 1). A layout gives the two steps in semitones, and
pad (a, b) holds the note `up-right * a + up-left * b` above the starting pad's (`pitch`):

  exquis   the instrument's own: up-right +4 (a major third), up-left +3 (a minor third), so the pad
           to the right is +1 (4 - 3) and two rows up +7 (4 + 3)
  tonnetz  up-right +4, up-left -3 (a minor third down), so right is +7 and two rows up +1: the pads
           are the Tonnetz, every small triangle a major or a minor triad. On the device it is the
           tilted setting, the device held turned (below)

The two layouts are a slanted mirror of each other: the note on (a, b) in one is on (a, -b) in the
other (`mirror`), the same place along the major-third diagonal, the other side of it. Pad for pad,
counted from the same starting pad, the Tonnetz layout's note is the Exquis layout's taken round the
circle of fifths (`circle_of_fifths`: times 7), which keeps strong root moves strong.

A chord's shape (`shape`) is one pad per chord tone, at its exact pitch above the root (a
close-position voicing: a 9th is played as a 2nd), each the pad nearest the root that holds it
(`nearest`). Nearest means the shortest straight line on the grid: a pad (a, b) is at distance
sqrt(a² + ab + b²) pad widths, as the two diagonals are 60° apart (the six neighbours at 1, the pad two
rows up at sqrt 3). A tie goes to the higher pad, then the one further right; within an octave there
is none. A shape is the same from every pad (each layout is linear), so one drawing per chord quality
and layout is the whole map. A chord's root, placed from a home note's pad, goes on the nearest pad
holding that note in any octave (`nearest_note`; there ties happen, a fourth up against a fifth
down).

The layouts above are the pads as the player sees them. On the device, the Exquis (61 pads in 11 rows,
alternately 6 and 5, the bottom row of 6; pad 0 bottom left, pad 60 top right: `WINDOW`), a layout is
a setting of the instrument's own app (its isomorphic layout: "4st", the step up-right, and "3st", the
step up-left) and a way of holding it. Held turned 60° clockwise (`turn`), the device's up-right becomes
the player's right, its up-left the player's up-right and its right the player's down-right, so device
pad (a, b) is seen at (a + b, -a). The settings considered (`SETTINGS`):

  exquis            4st 4, 3st 3, held straight: the Exquis layout, notes 0 to 40 (41 notes, repeats)
  tonnetz           4st 7, 3st 4, held turned 60° clockwise: the Tonnetz layout, with the 11-pad diagonal
                    from pad 0 to pad 60 running left to right. Notes 0 to 70, each on one pad: bass under
                    the left hand, high octaves under the right. The device setting for the Tonnetz layout
  tonnetz_straight  4st 4, 3st -3, held straight: the Tonnetz layout too, but notes 0 to 40 with repeats;
                    the tilted one replaces it
  tonnetz_counter   4st -3, 3st -7, held turned 60° counter-clockwise: the Tonnetz layout, notes over 70
                    semitones but only 57 different ones (rejected)
  exquis_tilted     4st 1, 3st 4, held turned 60° clockwise: the Exquis layout, notes over 40 semitones
                    (rejected)
  exquis_counter    4st 3, 3st -1, held turned 60° counter-clockwise: the Exquis layout, notes over 30 semitones,
                    29 different ones (rejected; one of the app files in exquis/layouts)
  tonnetz_fourths   4st 5, 3st -4, held turned 60° clockwise: the 4th-across Tonnetz. Right is up a fourth;
                    as pitch classes the Tonnetz layout with every direction reversed (not either layout
                    note for note: `layout` None). Notes 0 to 50, every semitone between them, 10 on two pads
  chromatic         4st 6, 3st 5, held straight: the most chromatic layout, every semitone of 0 to 60 on a
                    pad (61 notes), but fewer different notes under the hand (no layout as such)

`span` and `distinct` give those counts over the window, for a setting or any steps;
hearsight/best_layout.py adds the complete range and the notes under the hand, and says which is best.
`room` gives, for each of the player's right, up-right and up-left as a setting holds the device, the step a pad
makes that way and the longest line of pads along it (`line`: a row holds 6 pads, each diagonal 11): the tilted
Tonnetz has its fifths and major thirds on lines of 11, its minor thirds on lines of 6; the counter-tilted one its
minor thirds on 11 and its major thirds on 6.
`strips` gives, along the same three directions, the most triangles in a row between two neighbouring lines of pads
(`strip`: 9 along a row, 17 along a diagonal; `zigzag` walks them). On the Tonnetz layout such a row of triangles is
a cycle of two flips (hearsight/triads.py): along the fifths the L and R cycle, along the major thirds P and L, along
the minor thirds P and R, each triangle the one before flipped, the two flips in turn (from every pad, in both
directions, on either side). So the tilted Tonnetz holds 17 chords in a row of the 24 of L and R, 17 of P and L
(nearly three times round its 6) and 9 of P and R (its 8 and the first again, an octave away); on the
counter-tilted one the two thirds swap (9 of P and L, 17 of P and R).
On the Tonnetz layout a line of pads up-right, the major thirds, holds an augmented triad (three pads in a row), and
the six triangles on the three sides from a pad to the fourth pad along it (C, E, G♯ and C again) are that augmented
triad's Weitzmann region (`region_triangles`; hearsight/triads.py, `region`): its three major triads on one side of the
line, its three minor ones on the other. `bands` gives, along the same three directions, the most sides in a row with
both their triangles on the device (`band`: 5 along a row, 8 along a diagonal): the tilted Tonnetz has 8 along its
major thirds, room for the region twice (the same one, an octave apart: one line holds one augmented triad), the
counter-tilted one 5, room for it once.

The numbers of the two layouts and of the settings are a fact of the 12-note octave; the window is a
fact of the instrument. They are also in the live page's own table (PAD_LAYOUTS in
hearsight/webui/exquis_view.js, with how the device is held) and in spec/lean/MusicSpec/Pads.lean, which
states the mirror, times seven, the triangles, this shape rule, the turn, the window, each setting's
range, its room and its strips, and that a row of triangles on the Tonnetz layout is a cycle, and is compared with
this file by scripts/spec_test.py (pads.tsv, nearest.tsv, window.tsv, room.tsv, strips.tsv, bands.tsv);
spec/lean/MusicSpec/Augmented.lean states the regions on the pads and each setting's bands;
spec/lean/MusicSpec/Lattice.lean counts the same Tonnetz in fifths and major thirds.

Limits: a shape is one voicing among many. The app lights every pad that holds a note of the chord,
in every octave, and a player may take another copy of a note, or another inversion; the shape here is
the closest one built up from the root. Shapes and nearest pads are on an endless grid: the device's
edges do not enter them, and pads are searched within REACH steps of the root (more than any distance
within an octave needs: the farthest nearest pad is 3 steps away). The window has the bottom row of 6
pads (the device can also be set to start with 5; not modelled).

Standard library only: imported by the guide's tests.
"""

from typing import Literal, NamedTuple

from hearsight.pitch import Interval, PitchClass, Quality, chord_tones, interval, up

Layout = Literal["exquis", "tonnetz"]
Pad = tuple[int, int]  # (steps up-right, steps up-left) from a starting pad
SettingName = Literal["exquis", "tonnetz", "tonnetz_straight", "tonnetz_counter", "exquis_tilted", "tonnetz_fourths",
                      "chromatic", "exquis_counter"]
Steps = tuple[int, int]  # semitones up-right ("4st") and up-left ("3st") on the device held straight

# On 12 notes: the semitones up-right and up-left in each layout (the live page's PAD_LAYOUTS, and Pads.lean)
STEPS: dict[Layout, tuple[int, int]] = {"exquis": (4, 3), "tonnetz": (4, -3)}
LAYOUTS: tuple[Layout, ...] = ("exquis", "tonnetz")
# The six pads that touch a pad: right, up-right, up-left, left, down-left, down-right
NEIGHBOURS: tuple[Pad, ...] = ((1, -1), (1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1))
REACH = 8  # the pads searched for the nearest one: this many steps each way


def pitch(layout: Layout, pad: Pad) -> int:
    """The note on `pad`, in semitones above the starting pad's (negative below it): 1 for the pad to the right
    in the Exquis layout, 7 in the Tonnetz one."""
    up_right, up_left = STEPS[layout]
    return up_right * pad[0] + up_left * pad[1]


def note(layout: Layout, home: PitchClass, pad: Pad) -> PitchClass:
    """The note on `pad` when the starting pad holds `home`: E♭ (3) up-left of C in the Exquis layout, A (9) in
    the Tonnetz one."""
    return up(home, interval(pitch(layout, pad)))


def mirror(pad: Pad) -> Pad:
    """Where the note on `pad` sits in the other layout: the same steps up-right, the steps up-left turned round.
    The same both ways, and the pads on the major-third diagonal (b = 0) stay put."""
    return pad[0], -pad[1]


def circle_of_fifths(distance: Interval) -> Interval:
    """A distance taken round the circle of fifths: 7 times it. On 12 notes this swaps the half step and the fifth
    (1 and 7), keeps the major third (28 is 4), turns the minor third round (3 becomes 9), and undoes itself
    (49 is 1). Pad for pad, the Tonnetz layout's distance from the starting pad is the Exquis layout's taken so."""
    return interval(7 * distance)


def distance(pad: Pad) -> int:
    """The square of the straight-line distance from the starting pad, in pad widths: 1 for the six neighbours, 3
    for the pad two rows up."""
    a, b = pad
    return a * a + a * b + b * b


def _first(pads: list[Pad]) -> Pad:
    """The nearest pad, a tie going to the higher pad, then the one further right."""
    return min(pads, key=lambda p: (distance(p), -(p[0] + p[1]), -(p[0] - p[1])))


_SEARCHED = [(a, b) for a in range(-REACH, REACH + 1) for b in range(-REACH, REACH + 1)]


def nearest(layout: Layout, by: Interval) -> Pad:
    """The pad nearest the starting pad that holds the note exactly `by` semitones above it: where a chord tone
    goes in a chord's shape. The fifth (7) is two rows up (1, 1) in the Exquis layout, right (1, -1) in the
    Tonnetz one."""
    return _first([p for p in _SEARCHED if pitch(layout, p) == by])


def nearest_note(layout: Layout, by: Interval) -> Pad:
    """The pad nearest the starting pad that holds the note `by` above it in any octave: where a chord's root
    goes, placed from the home note's pad. A fourth (5) is (2, -1) in the Exquis layout, up a fourth one row up
    and a pad and a half right, rather than a fifth down two rows straight down."""
    return _first([p for p in _SEARCHED if interval(pitch(layout, p)) == by])


def shape(layout: Layout, quality: Quality) -> list[Pad]:
    """The pads of a chord quality from its root's pad, one per chord tone in the order of its intervals:
    [(0, 0), (1, 0), (1, 1)] for a major triad in the Exquis layout (the third up-right, the fifth two rows
    up), [(0, 0), (1, 0), (1, -1)] in the Tonnetz one (a triangle pointing up)."""
    return [nearest(layout, tone) for tone in chord_tones(quality)]


# ---------- the device: its pads, how it is held, its settings ----------

# A fact of the instrument (the Exquis), not of the notes: 11 rows of pads, alternately 6 and 5, the bottom row of
# 6, the left and right edges 10 half pads apart
ROWS = 11
WIDTH = 10


def on_device(pad: Pad) -> bool:
    """Whether `pad`, counted from the bottom-left pad (pad 0), is one of the device's: its row a + b is 0 to 10, and
    it is a - b half pads (0 to 10) right of the left edge. (10, 0) is pad 60, the top-right one; (5, -5) the
    bottom-right one."""
    a, b = pad
    return 0 <= a + b < ROWS and 0 <= a - b <= WIDTH


# The device's 61 pads in the order of their numbers: row by row from the bottom, each row left to right
WINDOW: tuple[Pad, ...] = tuple(((x + r) // 2, (r - x) // 2) for r in range(ROWS) for x in range(WIDTH + 1)
                                if (x + r) % 2 == 0)


def turn(pad: Pad) -> Pad:
    """Where the player sees a pad when the device is held turned 60° clockwise: its up-right step becomes the
    player's right, (1, 0) to (1, -1), and its up-left step the player's up-right, (0, 1) to (1, 0). Six turns are
    a full turn."""
    a, b = pad
    return a + b, -a


def unturn(pad: Pad) -> Pad:
    """The turn undone: a pad seen with the device held turned 60° counter-clockwise. Up-right becomes up-left,
    (1, 0) to (0, 1), and up-left becomes left, (0, 1) to (-1, 1)."""
    a, b = pad
    return -b, a + b


def held(pad: Pad, turns: int) -> Pad:
    """Where the player sees a device pad when the device is held turned `turns` times 60° clockwise (counter-clockwise
    when negative)."""
    for _ in range(abs(turns)):
        pad = turn(pad) if turns > 0 else unturn(pad)
    return pad


class Setting(NamedTuple):
    """A note layout as set on the device and how the device is held."""
    steps: Steps            # semitones up-right ("4st" in the Exquis app) and up-left ("3st"), the device held straight
    turns: int              # how it is held: turns of 60° clockwise, negative counter-clockwise
    layout: Layout | None   # the layout the player then sees, note for note (None: neither of the two)
    kept: bool              # one of the two the player settled on


# On 12 notes: the settings considered on the device (the module's docstring says why two were rejected)
SETTINGS: dict[SettingName, Setting] = {
    "exquis": Setting((4, 3), 0, "exquis", True),
    "tonnetz": Setting((7, 4), 1, "tonnetz", True),
    "tonnetz_straight": Setting((4, -3), 0, "tonnetz", False),
    "tonnetz_counter": Setting((-3, -7), -1, "tonnetz", False),
    "exquis_tilted": Setting((1, 4), 1, "exquis", False),
    "tonnetz_fourths": Setting((5, -4), 1, None, False),
    "chromatic": Setting((6, 5), 0, None, False),
    "exquis_counter": Setting((3, -1), -1, "exquis", False),
}


def steps_of(setting: SettingName | Steps) -> Steps:
    """A setting's steps up-right and up-left, or the steps given: (7, 4) for the tilted Tonnetz."""
    return setting if isinstance(setting, tuple) else SETTINGS[setting].steps


def device_pitch(setting: SettingName | Steps, pad: Pad) -> int:
    """The note on a device pad, in semitones above pad 0's, for a setting or any steps: 70 on pad 60, (10, 0), in
    the tilted Tonnetz, 40 with the Exquis setting. The same as the player's layout on the pad as seen (`held`)."""
    up_right, up_left = steps_of(setting)
    return up_right * pad[0] + up_left * pad[1]


def window_notes(setting: SettingName | Steps) -> list[int]:
    """The notes of the device's pads, pad 0 to pad 60, in semitones above pad 0's."""
    return [device_pitch(setting, pad) for pad in WINDOW]


def span(setting: SettingName | Steps) -> int:
    """How many semitones lie between the lowest and the highest pad: 70 in the tilted Tonnetz, 40 with the Exquis
    setting."""
    notes = window_notes(setting)
    return max(notes) - min(notes)


def distinct(setting: SettingName | Steps) -> int:
    """How many different notes the pads play: 61 in the tilted Tonnetz (each on one pad), 41 with the Exquis
    setting."""
    return len(set(window_notes(setting)))


def line(step: Pad) -> int:
    """The longest straight line of the device's pads along `step`, a direction of the device held straight: 6 to the
    right (a row), 11 up-right (pad 0 to pad 60) and 11 up-left (the bottom-right pad to the top-left one). A fact of
    the instrument. Counted as the most pads met from one pad going `step` at a time, up to 61 steps (the device has
    no hollow, so they are in a row)."""
    return max(sum(on_device((a + k * step[0], b + k * step[1])) for k in range(len(WINDOW))) for a, b in WINDOW)


# The three directions the player looks along (NEIGHBOURS' first three): right, up-right, up-left
FORWARD: tuple[Pad, ...] = NEIGHBOURS[:3]


def room(setting: SettingName) -> list[tuple[int, int]]:
    """The room a setting gives along the player's right, up-right and up-left, the device held as it says: for each,
    the step in semitones a pad makes that way and the longest line of pads along it. The tilted Tonnetz: [(7, 11),
    (4, 11), (-3, 6)], fifths and major thirds on 11 pads, minor thirds (down) on 6."""
    turns = SETTINGS[setting].turns
    return [(device_pitch(setting, d), line(d)) for d in (held(p, -turns) for p in FORWARD)]


def zigzag(start: Pad, step: Pad, side: Pad, k: int) -> Pad:
    """The k-th pad of a zigzag between two neighbouring lines along `step`: start, start + side, start + step,
    start + step + side, start + 2 step... Each three pads in a row touch (side is `step` turned 60° either way), so
    they are a triangle, and each triangle shares a side with the next."""
    half, odd = divmod(k, 2)
    return start[0] + half * step[0] + odd * side[0], start[1] + half * step[1] + odd * side[1]


def strip(step: Pad) -> int:
    """The most triangles in a row between two neighbouring lines of the device's pads along `step`, a direction of
    the device held straight, each sharing a side with the next, all corners on the device: from each pad, a zigzag
    on either side (`step` turned 60° clockwise or counter-clockwise), its pads counted while on the device, two
    fewer triangles. 9 to the right (a row of 6 with a row of 5), 17 up-right and up-left (two neighbouring
    diagonals, of 11 and 10 pads; from one end, 19 of them in a row). A fact of the instrument; at most 122 pads
    are counted (no step: always the same two pads)."""
    fuel = 2 * len(WINDOW)
    best = 0
    for start in WINDOW:
        for side in (turn(step), unturn(step)):
            pads = next((k for k in range(fuel) if not on_device(zigzag(start, step, side, k))), fuel)
            best = max(best, pads - 2)
    return best


def strips(setting: SettingName) -> list[tuple[int, int]]:
    """The most triangles in a row a setting gives along the player's right, up-right and up-left, the device held as
    it says: for each, the step in semitones a pad makes that way and the triangles (`strip`). The tilted Tonnetz:
    [(7, 17), (4, 17), (-3, 9)]. On the Tonnetz layout such a row of triangles is a cycle of two flips
    (hearsight/triads.py): along the fifths L and R (17 of its 24 chords in a row), along the major thirds P and L
    (17: nearly three times round its 6), along the minor thirds P and R (9: its 8 and the first again)."""
    seen = [held(p, -SETTINGS[setting].turns) for p in FORWARD]   # the device's directions under the player's
    return [(device_pitch(setting, d), strip(d)) for d in seen]


def region_triangles(start: Pad) -> list[list[Pad]]:
    """The six triangles with a side on the line of pads up-right from `start`, between it and the third pad on: for
    each of its three sides, the triangle on its right (an up triangle) then the one on its left (a down triangle).
    On the Tonnetz layout the line up-right is the major thirds, so its pads hold an augmented triad (C E G♯ from C),
    and these six are its Weitzmann region (hearsight/triads.py, `region`): the up triangles its three major triads
    (C, E, A♭), the down ones its three minor triads (Am, C♯m, Fm). Proved for every pad of the unbounded grid."""
    out: list[list[Pad]] = []
    for k in range(3):
        side = [(start[0] + k, start[1]), (start[0] + k + 1, start[1])]
        out += [[*side, (start[0] + k + 1, start[1] - 1)], [*side, (start[0] + k, start[1] + 1)]]
    return out


def band(step: Pad) -> int:
    """The most sides in a row along a straight line of the device's pads along `step`, a direction of the device held
    straight, with both triangles on each side on the device (the pads `step` turned 60° either way). 5 to the right
    (a row of 6 between two rows of 5), 8 up-right and up-left. A fact of the instrument; at most 61 sides are counted
    (no step: the one pad's sides, never ending, stop there)."""
    def full(p: Pad) -> bool:
        return all(on_device((p[0] + d[0], p[1] + d[1])) for d in ((0, 0), step, turn(step), unturn(step)))
    return max(next((k for k in range(len(WINDOW)) if not full((a + k * step[0], b + k * step[1]))), len(WINDOW))
               for a, b in WINDOW)


def bands(setting: SettingName) -> list[tuple[int, int]]:
    """For the player's right, up-right and up-left as a setting holds the device: the step a pad makes that way and
    the most sides in a row along it with their two triangles on the device (`band`). On the Tonnetz layout a line of
    major thirds is an augmented triad, and three sides of it with their six triangles its Weitzmann region: the tilted
    Tonnetz has 8 sides in a row along its major thirds, room for that region twice, the same one an octave apart (and
    two sides to spare); the counter-tilted one 5, room for it once."""
    seen = [held(p, -SETTINGS[setting].turns) for p in FORWARD]
    return [(device_pitch(setting, d), band(d)) for d in seen]
