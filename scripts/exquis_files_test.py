"""Check the Exquis app's layout and scale files in exquis/ against the code and against exquis/README.md.

The files are the app's own XML (Intuitive Instruments' Exquis app). A layout is
<LAYOUT name=... topLeftInterval=... topRightInterval=... transpose=...> holding a <NOTE_LIST> of 61 notes:
topLeftInterval is "3st" (the step up-left, the device held straight), topRightInterval "4st" (up-right), and the
notes are the pads' MIDI notes, pad 0 to pad 60 (the order of pads.WINDOW). A scale is <SCALE name=... m2 M2 m3
M3 P4 TT P5 m6 M6 m7 M7>, one flag (0 or 1) for each distance above the home note. Checked:

  layouts   each layout's 4st and 3st are a setting of hearsight/pads.py (SETTINGS), and the device is held
            as the README's "Held" column says (straight, tilted, counter-tilted: the setting's turns)
  notes     the note stored on every pad is pad 0's plus what pads.device_pitch gives for the file's steps
  readme    the README's span and different-notes columns are pads.span and pads.distinct of the file's
            steps, and of the notes stored; "(each note once)" means 61, "(every note in the span)" span + 1
  names     the name stored inside each file is its file name
  24 notes  the layouts for 24 notes to the octave (layouts-24/, MIDI notes read as quarter tones by
            docs/tonnetz24.html): the README's steps, each pad's note pad 0's plus pads.device_pitch, each note once,
            MIDI 60 (C4) on the middle pad, all within MIDI's 0-127, the colours (C, the quarter-tone notes, the rest)
  scales    each scale file's notes are a scale of hearsight/scales.py (SYMMETRIC or SCALES, named by the
            file name) and the README's "Notes on C"
  strips    the README's "On the tilted Tonnetz" column: on the Tonnetz layout (pads.pitch "tonnetz", the
            tilted Tonnetz as the player sees it) the scale's pads are whole lines along the axis it names
            (up-right, or down-right), its strip through the home pad is as many lines wide as it says, and
            "the same strip, home note on its other line" has the width of the row above with the home pad
            at another place across it (spec/lean/MusicSpec/Symmetric.lean proves these on every pad)

Not checked: pad 0's note. The transpose does not give it: the six files put pad 0 on notes from 27 to 74
with transposes 0 to -2, and on no pad is the note, less the transpose in octaves or in semitones, the same in
all six (the app keeps an anchor it does not save). So the notes are checked from pad 0's, as stored. The
colours stored with the notes are the app's.

Usage:
  uv run scripts/exquis_files_test.py
      one line a part ("n/m as expected"); exit code: the number of parts with a failure
"""

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import pads, scales  # noqa: E402
from hearsight.pitch import Interval, PitchClass, between, interval, note  # noqa: E402

FOLDER = ROOT / "exquis"
# The app's scale flags, the distances 1 to 11 above the home note (a fact of the app and of the 12-note octave)
FLAGS = ["m2", "M2", "m3", "M3", "P4", "TT", "P5", "m6", "M6", "m7", "M7"]
HELD = {"straight": 0, "tilted": 1, "counter-tilted": -1}  # the README's "Held" column: turns of 60° clockwise
WIDTH = {"one": 1, "two": 2, "three": 3, "four": 4}
LINES = range(-8, 9)  # the lines across the axis looked at, and the pads along each: each pattern repeats in 3 or 4


def readme_table(heading):
    """The rows of the README's table under `heading`, each a {column: text}."""
    lines = (FOLDER / "README.md").read_text(encoding="utf-8").split(heading, 1)[1].splitlines()
    first = next(i for i, line in enumerate(lines) if line.startswith("|"))
    last = next((i for i in range(first, len(lines)) if not lines[i].startswith("|")), len(lines))
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines[first:last]]
    return {r[0]: dict(zip(rows[0], r)) for r in rows[2:]}  # the header, the rule, then a row a file


def number(text):
    """The first whole number in a README cell: "−3" -> -3, "61 (each note once)" -> 61."""
    return int(re.search(r"[−-]?\d+", text).group().replace("−", "-"))


def report(part, files, what, problems):
    """One line for a part, "n/m as expected" over `files`, then what is wrong: `problems` is [(file, what is
    wrong)], a file of the README's table that is missing too."""
    failing = {file for file, _ in problems}
    ok = not problems
    print(f"{'ok  ' if ok else 'FAIL'} {part:8s} {sum(f not in failing for f in files)}/{len(files)} as expected: {what}")
    for file, problem in problems:
        print(f"     {file}: {problem}")
    return not ok


def check_layouts():
    """The layouts, their notes, the README's columns and the names: a line for each."""
    table = readme_table("## Layouts")
    files = sorted(FOLDER.glob("layouts/*.xqilayout"))
    by_steps = {st.steps: name for name, st in pads.SETTINGS.items()}
    found = {}
    problems: dict[str, list[tuple[str, str]]] = {part: [] for part in ("layouts", "notes", "readme", "names")}
    for path in files:
        root = ET.parse(path).getroot()
        steps = (int(root.get("topRightInterval")), int(root.get("topLeftInterval")))
        stored = [int(n.get("noteNumber")) for n in root.iter("NOTE")]
        setting = by_steps.get(steps)
        row = table.get(path.stem)
        if setting is None:
            problems["layouts"].append((path.name, f"4st {steps[0]}, 3st {steps[1]} is no setting of pads.py"))
        elif row is None:
            problems["layouts"].append((path.name, "not in the README's table"))
        elif (number(row["4st"]), number(row["3st"])) != steps or HELD.get(row["Held"]) != pads.SETTINGS[setting].turns:
            problems["layouts"].append((path.name, f"the README says 3st {row['3st']}, 4st {row['4st']}, held "
                                                   f"{row['Held']}; the file and pads.py ({setting}) say 3st {steps[1]}, "
                                                   f"4st {steps[0]}, turns {pads.SETTINGS[setting].turns}"))
        else:
            found[path.stem] = setting
        computed = [stored[0] + n for n in pads.window_notes(steps)] if stored else []
        wrong = [i for i, (s, c) in enumerate(zip(stored, computed)) if s != c]
        if len(stored) != len(pads.WINDOW) or wrong:
            problems["notes"].append((path.name, f"{len(stored)} notes, pads {wrong[:8]} differ from pad 0's plus "
                                                 "pads.device_pitch"))
        if row is not None:
            span, distinct = pads.span(steps), pads.distinct(steps)
            said = (number(row["Span (semitones)"]), number(row["Different notes"]))
            remark = row["Different notes"]
            if said != (span, distinct) or (max(stored) - min(stored), len(set(stored))) != said \
                    or ("each note once" in remark and distinct != len(pads.WINDOW)) \
                    or ("every note in the span" in remark and distinct != span + 1):
                problems["readme"].append((path.name, f"the README says span {said[0]}, {remark}; pads.py measures "
                                                      f"{span}, {distinct}; the notes stored {max(stored) - min(stored)}, "
                                                      f"{len(set(stored))}"))
        if root.get("name") != path.stem:
            problems["names"].append((path.name, f"named {root.get('name')!r} inside"))
    problems["readme"] += [(name, "in the README's table, no such file") for name in sorted(set(table) - {p.stem for p in files})]
    checked = [p.name for p in files]
    return (report("layouts", checked, "each file's 4st and 3st are a setting of pads.py, held as the README says ("
                   + ", ".join(f"{k}: {v}" for k, v in found.items()) + ")", problems["layouts"])
            + report("notes", checked, "every pad's stored note is pad 0's plus pads.device_pitch of the file's steps",
                     problems["notes"])
            + report("readme", checked, "the README's span and different notes are those of pads.py and of the notes stored",
                     problems["readme"])
            + report("names", checked, "the name inside each file is its file name", problems["names"]))


# The 24-note layouts: a MIDI note is a quarter tone, MIDI 60 is C4 (docs/tonnetz24.html reads them so). A fact of
# 24 notes to the octave, not of the 12-note settings of pads.py, so these steps are not among pads.SETTINGS
C4, MIDDLE_PAD = 60, 30
COLOURS = {"C": "FFFFBF7F", "quarter tone": "FFAE46CE", "usual": "00000000"}


def kind_24(note):
    """What a MIDI note is on the 24-note layouts: C, a quarter-tone note (odd steps from C) or one of the usual notes."""
    step = (note - C4) % 24
    return "C" if step == 0 else "quarter tone" if step % 2 else "usual"


def check_layouts_24():
    """The 24-note layouts: one line."""
    table = readme_table("## Layouts for 24 notes")
    files = sorted(FOLDER.glob("layouts-24/*.xqilayout"))
    problems = []
    for path in files:
        root = ET.parse(path).getroot()
        steps = (int(root.get("topRightInterval")), int(root.get("topLeftInterval")))
        notes = [(int(n.get("noteNumber")), n.get("colour")) for n in root.iter("NOTE")]
        stored = [n for n, _ in notes]
        row = table.get(path.stem)
        if row is None or (number(row["4st"]), number(row["3st"])) != steps:
            problems.append((path.name, "not in the README's table with these steps"))
        if len(stored) != len(pads.WINDOW) or stored != [stored[0] + n for n in pads.window_notes(steps)]:
            problems.append((path.name, "the notes are not pad 0's plus pads.device_pitch of the file's steps"))
        elif len(set(stored)) != len(stored):
            problems.append((path.name, "a note on two pads: the page could not tell them apart"))
        elif stored[MIDDLE_PAD] != C4 or min(stored) < 0 or max(stored) > 127:
            problems.append((path.name, f"middle pad {stored[MIDDLE_PAD]}, notes {min(stored)} to {max(stored)}"))
        wrong = [n for n, c in notes if c != "argb:" + COLOURS[kind_24(n)]]
        if wrong:
            problems.append((path.name, f"colours of notes {wrong[:6]}"))
        if root.get("name") != path.stem:
            problems.append((path.name, f"named {root.get('name')!r} inside"))
    problems += [(name, "in the README's table, no such file") for name in sorted(set(table) - {p.stem for p in files})]
    return report("24 notes", [p.name for p in files], "each pad its own note, pad 0's plus pads.device_pitch, C4 in the "
                  "middle, coloured as the README says", problems)


def scale_name(stem):
    """The scale of scales.py a file is named for: "Augmented inverse (hexatonic)" -> "augmented inverse"."""
    name = re.sub(r"\s*\((hexatonic|octatonic)\)$", "", stem)
    name = re.sub(r"^Diminished (half-whole|whole-half)$", r"diminished (\1)", name)
    return name[0].lower() + name[1:] if not name.startswith("Messiaen") else name


def scale_notes(name):
    return scales.symmetric(name) if name in scales.SYMMETRIC else scales.SCALES[name][0] if name in scales.SCALES \
        else None


def pads_in(notes, axis, line, k):
    """Whether the pad k steps along `line` holds one of `notes` (distances above the home pad's note): lines
    running up-right have b fixed, lines running down-right a fixed."""
    pad = (k, line) if axis == "up-right" else (line, -k)
    return interval(pads.pitch("tonnetz", pad)) in notes


def strip(notes, axis):
    """(lines whole, the width of the strip through the home pad's line, the home line's place across it from
    its first line) for a set of notes on the Tonnetz layout, the lines running along `axis`."""
    full = {line for line in LINES if all(pads_in(notes, axis, line, k) for k in LINES)}
    whole = all(line in full or not any(pads_in(notes, axis, line, k) for k in LINES) for line in LINES)
    low = high = 0
    while low - 1 in full:
        low -= 1
    while high + 1 in full:
        high += 1
    return whole and 0 in full, high - low + 1, -low


def check_scales():
    """The scales' notes and names, and the README's strips: a line for each."""
    table = readme_table("## Scales")
    files = sorted(FOLDER.glob("scales/*.xqiscale"))
    problems: list[tuple[str, str]] = []
    strips: list[tuple[str, str]] = []
    names, last = [], (None, 0, None)
    for path in files:
        root = ET.parse(path).getroot()
        stored = (Interval(0), *(Interval(d) for d, flag in enumerate(FLAGS, 1) if root.get(flag) == "1"))
        name = scale_name(path.stem)
        code = scale_notes(name)
        row = table.get(path.stem)
        readme = tuple(sorted(between(PitchClass(0), note(n)) for n in row["Notes on C"].split())) if row else None
        if code is None:
            problems.append((path.name, f"no scale {name!r} in scales.py"))
        elif stored != code or readme != code:
            problems.append((path.name, f"the file has {stored}, scales.py {code}, the README {readme}"))
        else:
            names.append(name)
        if root.get("name") != path.stem:
            problems.append((path.name, f"named {root.get('name')!r} inside"))
        claim = row["On the tilted Tonnetz"] if row else ""
        found = re.search(r"(\w+) pads wide, running (up-right|down-right)", claim)
        axis, width, home = last if claim.startswith("the same strip") else \
            (found[2], WIDTH.get(found[1], 0), None) if found else (None, 0, None)
        whole, seen, place = strip(set(code), axis) if code and axis else (False, 0, None)
        if not whole or seen != width or place == home:
            strips.append((path.name, f"the README says {claim!r}; on the Tonnetz layout the lines running {axis} "
                                      f"{'are' if whole else 'are not'} whole, the strip through the home pad is {seen} "
                                      f"wide, the home line {place} from its first"))
        last = (axis, width, place)
    problems += [(name, "in the README's table, no such file") for name in sorted(set(table) - {p.stem for p in files})]
    checked = [p.name for p in files]
    return (report("scales", checked, "each file's notes are a scale of scales.py and the README's notes on C, named as its "
                   "file (" + ", ".join(names) + ")", problems)
            + report("strips", checked, "each scale's pads on the tilted Tonnetz are the strip the README says, the home "
                     "note on another line where it says so", strips))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    fails = check_layouts() + check_layouts_24() + check_scales()
    sys.exit(fails)


if __name__ == "__main__":
    main()
