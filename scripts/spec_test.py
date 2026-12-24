"""Compare the Lean spec (spec/lean) with the theory code in hearsight/, on every input where they are finite.

The Lean project states the loop-shape model (strong and weak root moves, roles, kinds) and the
flips P, L, R on the 24 major and minor triads, and proves their properties: the kind holds in
every key, from any slot and backwards, signposts and destinations come in pairs; four chords make
three loops, whose kinds come from how the chords pair up; each flip undoes itself, keeps two
notes and moves the third by a step; the two pad layouts are one grid mirrored, and the same pads
read as roots make loops of the same kind in both; and so on (spec/lean/README.md). Those
proofs are about the Lean definitions. This script ties them to the Python: it builds the project,
runs its `tables` executable, and compares each table with the Python on every row:

  strong  loop_shape.strong on the 144 root pairs
  roles   loop_shape.ROLES on the 4 strong/weak combinations in and out of a slot
  loops   loop_shape.shape on the 20,736 loops of four one-beat roots (C G Am F is 0 7 9 5): kind,
          name, roles and anchors, or no shape when all four roots are the same
  orders  loop_shape.pairings and reorderings on the same 20,736 lists of four roots: the strong
          moves in each of the three pairings, the three loops the roots can make, and the name of
          each from loop_shape.shape
  flips   triads.P, L, R and notes on the 24 triads
  cycles  triads.cycle: each pair of flips (P and L, P and R, L and R) from each of the 24 triads
  cyclesplit  triads.cycles: the cycles each pair of flips splits the 24 triads into
  kept    triads.held and leaving on the 576 pairs of triads: the notes kept and the notes that move
  modes   modes.steps, chords, tritone, parent and fifths on the 7 modes (spec/lean/MusicSpec/Scale.lean)
  triads  pitch.triad (a chord's kind from its third and fifth) on the 4,096 sets of distances above a root
  keys    modes.key_chords for a major and a minor key (the same chords, none twice), the notes of
          harmonic minor, the seven-note scales of scales.SCALES and its scales of other sizes, names and
          notes in order (spec/lean/MusicSpec/Keys.lean)
  shown   scales.shown on C for every scale of scales.SCALES in a minor and a major key: the scale shown (a minor
          key's family as the natural minor's seven), the notes added beside it with their roles, and the
          form of minor they lean towards (scales.leans)
  degrees theory.degree and theory.numeral (of a major chord) for the 12 notes above C, with each of the
          4,096 sets of notes as the scale shown (the empty one: no scale): a note of a seven-note scale
          named by its step, with as many signs as it needs (♭♭7); in a scale of another size, the note
          half an octave up ♭5 when the scale holds the perfect fourth
  letters scales.degree_name on every note, base name (a letter with ♭, none or ♯) and degree 1 to 7
  spelling  scales.spell on every seven-note scale holding its tonic (462), on each tonic named with sharps
          and with flats: a note on a scale step has the name the letter rule gives it, and where the rule
          gives none (C♭, F♭, E♯, B♯, a double accidental), another letter
  otherspelling  scales.spell on every set of notes holding its tonic that has not seven notes (1,586), the
          same way: a note of the scale has the name its degree's letter gives it (theory.degree_in's number),
          and where that needs a rare sign, another letter
  pads    pads.pitch in both layouts on the 169 pads with a and b from -6 to 6 (spec/lean/MusicSpec/Pads.lean)
  nearest pads.nearest and nearest_note in both layouts for every distance within the octave: the pad a chord
          tone goes on in a chord's shape, and a chord's root from the home note's pad
  window  the device's 61 pads (pads.WINDOW, in the order of their numbers), where each is seen with the device
          turned 60° clockwise and counter-clockwise (pads.turn, unturn), and its note under each setting
          (pads.device_pitch)
  room    pads.room on the eight settings: for the player's right, up-right and up-left as each holds the device, the
          step a pad makes and the longest line of pads (pads.line), with the setting's steps and turns
  strips  pads.strips on the eight settings: for the same three directions, the most triangles in a row
          along each (pads.strip)
  comesback  best_layout.comes_back on clocks of 12, 19, 24 and 31 notes, steps from -30 to 30
          (spec/lean/MusicSpec/Clock.lean)
  best    the four measures of a layout (pads.span, distinct, best_layout.complete, hand_variety on 12 notes) and
          best_layout.is_tonnetz on the 841 layouts with |up-right| + |up-left| <= 20, the layouts every
          statement about all layouts reduces to (spec/lean/MusicSpec/BestLayout.lean)
  symmetric  scales.SYMMETRIC and symmetric on the 5 symmetric scales: the chord, the moves of its copies and the
          notes above the home note, in order (spec/lean/MusicSpec/Symmetric.lean)
  scaletriads  theory.scale_triads on C with each of the 2,048 sets of notes that hold C as the scale: the
          triads a scale lists (third and fifth two and four degrees up, and their copies moved by the scale's
          own moves), in order (spec/lean/MusicSpec/Symmetric.lean)
  moves   moves.CATALOGUE, row by row: ids, names, groups, sentences, exact, points, the chords at the three
          levels (spec/lean/MusicSpec/Moves.lean)
  qualities  moves.tones and moves.family on the qualities the catalogue uses
  families   moves.family on the 4,096 sets of distances above a root
  moveroots  per move and level: moves.root_moves (distance, strong), point_holds on each point, the families
          of its chords, the count of strong and weak root moves
  movesfound per move and level: moves.find on its own chords (home C)
  minorforms moves.MINOR_FORMS, row by row as moves (the three moves' forms in a minor key, up from the minor home)
  shuttles   loop_shape.shuttle on the 12 distances up from the home root, from a major and a minor home chord
             (spec/lean/MusicSpec/Positions.lean)
  more       triads.S, N and H on the 24 triads (spec/lean/MusicSpec/Augmented.lean, as the seven below)
  halfsteps  triads.half_steps and path on the 784 pairs of the Cube Dance's 28 chords (triads.DANCE)
  regions    triads.region of the 4 augmented triads, region_of of the 24 triads
  ring       triads.ring: the 4 augmented triads in turn from C+ with their P and L cycles
  dance      triads.neighbours of the 28 chords
  walks      triads.walk and kept_by: the 6 orders of P, L, R from the 24 triads
  tours      triads.is_triad_tour and tour: the 5 words of triads.TOURS from the 24 triads
             (spec/lean/MusicSpec/Tours.lean: every triad once, one flip at a time, and home again)
  utt        utt.MOVES (each move's triple, tau, and its action on the 24 triads, against utt.act and the move's own
             function), utt.mul on the 9 x 9 pairs, utt.word and order on 15 words (spec/lean/MusicSpec/UTT.lean)
  mediants   triads.mediant_grade on the 576 pairs of triads
  rprime     triads.R_prime on the 24 triads (spec/lean/MusicSpec/Sharing.lean, as the one below)
  sharing    triads.sharing on the 24 triads: the 12 triads sharing a note, in order, the notes kept, the names
  pole       triads.all_half_steps, hexatonic, opposite (of each note of the triad) and faces on the 24 triads
             (spec/lean/MusicSpec/Pole.lean: H, the far side of the cycle, and the octahedron of its six notes)
  near       triads.near (each note at most a half step; at most two half steps in all) and largest_step to the 28
             chords of the Cube Dance, on the 24 triads (spec/lean/MusicSpec/Near.lean: the chords a half step away)
  octatonic  triads.dim_region_of, octatonic, square_faces, edge and far on the 24 triads
             (spec/lean/MusicSpec/Octatonic.lean, as the two below: the diminished seventh chords between the P
             and R cycles, and the square antiprism of a cycle's eight notes)
  dimring    triads.dim_region and dim_ring: the 3 diminished seventh chords in turn from C°7, region and cycle
  octa       triads.octa_steps and octa_path on the 729 pairs of the ring's 27 chords (triads.OCTA)
  movenames  triads.move_between on the 576 pairs of triads (spec/lean/MusicSpec/MoveNames.lean: the name of a
             change of chord, one of the seven moves or the two written from C)
  change     triads.flips, change_name, held, half_steps and largest_step on the 576 pairs of triads
             (spec/lean/MusicSpec/Change.lean: the three measures of the figure "Change a chord")
  fifthsteps  triads.steps_with_fifths and fifth_path on the 576 pairs of triads (spec/lean/MusicSpec/FifthSteps.lean:
             the fourth measure, P, L, R or a fifth up or down each one step, Krumhansl 1998)
  shapes     shapes.SHAPES: each shape's distances, footprint, triangles, other sides, ringed notes, twin, the chords
             of the same notes and the triads in it on C (spec/lean/MusicSpec/Shapes.lean: seventh chords and other
             shapes)
  shapechange  the notes kept, triads.steps_apart and largest_apart on the 5,625 pairs of shapes.SEVENTHS
  shapetriads  shapes.added and flip_union (L, R, P) on the 24 triads
  modesevenths  shapes.sevenths on the 7 modes
  guidetones  shapes.guide_tones on the 20 shapes on the 12 roots
  coltrane   shapes.coltrane_cycle on the 12 home notes
  upper      shapes.upper_structures over the dominant seventh on the 12 roots
  gollin     shapes.gollin_note and gollin_chord at the 8 first corners of a block from the 12 notes, and
             seventh_flips from the 24 dominant and half-diminished sevenths
  tensions   shapes.key_tensions on the 20 shapes on the 12 roots in the 7 modes on C
  blues      shapes.BLUES_FORMS with blues_bars on the 12 home notes, and blue_notes of both blues scales on the 12
             home notes over the 20 shapes on the 12 roots (spec/lean/MusicSpec/Blues.lean)
  torus      triads.torus_note on the 12 places of the torus, torus_cell of the major triad there and torus_position
             of the notes of its major and minor triad (spec/lean/MusicSpec/Torus.lean: the Tonnetz on a torus)
  octaveregions  regions.regions, groups, swaps, width and triangles: the count and the groups of the one-octave
             regions on 12 notes (steps 4 and 3, 4 and -3, 7 and 4), 7 notes (2 and 1) and 24 notes (8 and 6), every
             region of 12 notes (4, 3) and of 7 notes (2, 1) with both touchings, with its swaps, width and
             triangles; the placed regions on the device's pads (regions.placements on SEEN, with the Exquis
             layout's list, the same sets as the Tonnetz layout's: Regions.lean, tonnetz_exquis_same_regions) and
             their groups; regions.triads_inside of the block from the 12 home notes; regions.period_basis on ten
             clocks and steps, and regions.copy_of on a patch of 11 by 11 pads for six sets, one not a region (the
             pavement; spec/lean/MusicSpec/Regions.lean)
  mirror     pitch.reflect, triads.mirror_of, mirror and mirror_augmented on the 144 pairs of notes: the images of the
             12 notes, the 24 triads and the 4 augmented triads (spec/lean/MusicSpec/Mirror.lean: the mirror, the
             "negative harmony" of a key with its root and fifth)
  mirrormodes  modes.mirror_mode for the 12 mirrors of triads.MIRRORS, the 12 home notes and the 7 modes
  mirrorflips  triads.flip_mirror and mirror on the 24 triads: the two notes each of P, L, R keeps, and the
             triad's mirror through them (the flip itself)
  mirrorreadings  modes.same_home_mode and home_chord_mirror for the 12 mirrors, the 12 home notes and the 7 modes
             (spec/lean/MusicSpec/MirrorModes.lean: the mode a mirror lands on, read from the same home note and from
             the twin of the home chord)
  borrowing  modes.borrowing on the 36 chords, the 12 home notes and the 7 modes (how many steps darker or brighter)
  slides     modes.slide and mode_from: the seven chords of each mode on each home note slid 0 to 6 notes, and the
             mode read from each
  chain      modes.chain and chain_step on 12, 19, 24 and 31 notes, every generator, windows of 5 and 7 notes
             (spec/lean/MusicSpec/ModeChain.lean: one step along a chain of a generator changes one note)
  modechain  modes.changed, characteristic, characteristic_chords and relatives for the 12 home notes and the 7 modes
  mixture    modes.mixture (a loop read as one mode or a mixture) on every two of the 36 triads on C and the guide's
             loops (modes.MIXTURE_LOOPS) on the 12 home notes, each with the 7 modes preferred
  line       modes.line_position on 12 notes with the fifth and the fourth, 19 with 11, 24 with 14 (half the notes
             unreached), 31 with 18, windows from -8 to 0 (spec/lean/MusicSpec/LineOfFifths.lean)
  lineset    modes.line_low, line_place, line_windows on the 4,096 sets of notes on C: the window used, the span, the sum
             and number of positions, the modes holding the span
  linereading  modes.line_reading on the loops of the mixture table (with the roots' run and the degrees in two forms)
  pentatonic  modes.PENTATONIC_TRIADS, the five pentatonic-triad structures of the page's presets
  sectionpairs  modes.SECTION_PAIRS, the page's pairs of loops
  keynear    modes.key_move, shared_notes, lerdahl_distance, kk_correlation, shared_chords on the 24 x 24 pairs of keys
             (spec/lean/MusicSpec/KeyNear.lean: Lerdahl's and Cohn's printed tables)
  bands      pads.bands on the eight settings: the most sides of triangles in a row along each direction

The inputs are finite, so an equal table means the Python agrees with the spec on all of them and
every proved property holds for the Python too.

A loop read from a home chord (modes.reading) takes any four chords, any home note and any mode: its
table is a comparison on many inputs, not on all:

  readings  modes.reading on every loop of four of ten chords (the mode's seven and three that most
            modes lack) in each mode on C and in D Dorian: 80,000 loops

The programs on lists of chords (spec/lean/MusicSpec/ChordList.lean) take lists of any length, so
for them the tables are a comparison on many inputs, not on all:

  slots, cycle, shape   loop_shape.slots (in 4 and in 3 parts), cycle and shape on every list of 1 to 4
                        chords over the roots C E F G and 1 to 4 beats (69,904) and on 4,000 longer
                        lists drawn in Lean by a fixed rule (2 to 6 chords of 1 to 8 beats, played one
                        to three times, some starting within their first chord)
  segments, repeating   loop_shape.segments (counted from beat 0 and from beat 5) and repeating (the
                        usual periods, and 4, 2, 3) on every sequence of up to 8 beats over C, G and
                        no chord (9,841) and on 4,000 longer ones (a loop played two or three times,
                        a chord a beat longer or shorter now and then, a chord begun at the end)
  held                  loop_shape.held and shape on cycles with stretches of no chord: every list of up
                        to 4 stretches over no chord, C, F, G and 0, 1, 2, 4 beats (69,905) and 4,000
                        longer ones

  movesdrawn            moves.find on 2,000 lists of the catalogue's moves and chords drawn in Lean (some
                        chords held), each read in another key (Moves.lean)
  movesread             the same on 2,000 lists where a move's dominant is written as a chart may write it,
                        for the reading rules (C7 as B♭/C, Gm7/C, Gm7♭5/C, E°, E°7, held with its ♭9, a
                        7sus4; a minor chord held with its 9th)
  movesminor            moves.find with the key minor (every move found, and the minor forms found from the
                        minor home, `MinorFound`) on 2,000 lists that also hold the minor forms' chords, each
                        read in another key
  bassruns              moves.bass_runs (the bass lines that move by step) on 2,000 drawn lists whose basses
                        mostly step, often the same way, some chords held, each read in another key
  tendencies            moves.tendencies (the tendency tones of a chord and what the next does with them) on every
                        pair of the catalogue's qualities and 7♯5, 7♭5 and aug, over the 12 root moves, the second
                        chord's bass its root or a half step under it (9,600), each read in another key
  tendjunctions         moves.tendencies_by_junction on the 2,000 lists of movesread, each read in another key
  applied               moves.applied_by_chord (the applied chords, without and with the loop) on two chords: every
                        quality on C (a major chord on each root, for the plain triad's rule), every quality at each
                        root move, the basses of rule 2 (C/D, Cm7/F, Cm7♭5/F) (18,408), each read in another key
  appliedcharts         the same on the 2,000 lists of movesread and on 2,000 lists of applied shapes (ii-V, tritone
                        substitutes, the backdoor dominant, nested once) put before chords, each read in another key
  appliedminor          the same with the key told minor (the minor home's minor chord never an applied ii) on the
                        2,000 lists of movesminor, each read in another key
  across                moves.applied_across (a chord applied to a chord not next to it: each chord's kind and the
                        index of its target) as a line and a loop, the key major then told minor, on the lists of
                        movesread, appliedcharts and movesminor and on 2,000 lists of applied shapes and shapes
                        applied across others put before chords (8,000), each read in another key
  variations            variations.options (another progression from one you have: chords added, replaced, a loop
                        rotated) on two chords: every quality on every root, the major, m7 and 7 chords over their
                        third, then eight qualities at each root move (26,496), in a major key as a line and in a
                        minor key as a loop (Variations.lean)
  variationcharts       variations.options and apply on 2,000 drawn charts of the catalogue's moves, the minor
                        forms and chords of every quality, some over one of their notes, the key and the loop drawn
  ladder                variations.ladder (a chart jazzed up a rung at a time: sevenths, ii-Vs, tritone
                        substitutes, ninths) on the 2,000 drawn charts and every pair of major, minor and diminished
                        triads, in both keys, as a line and a loop (7,184)
  positions             loop_shape.positions (Tagg's home, outgoing, medial, incoming) on every cycle of 2 to 4
                        chords over C, E♭, F, G, A with each of the five as home (3,875; Positions.lean, where
                        more is proved by `decide` on cycles of up to five chords)

Chords have at least one beat there, but in held, where stretches of no beats are left out as the
Python leaves them out.

A proof is only as good as its statement, and `lake build` checks a proof against whatever statement
it is given. So the script also asks Lean for what the spec states (spec/lean/Statements.lean: every
theorem's statement, every definition's type and a hash of its body, every type's constructors, and
the axioms each rests on) and compares it with the committed spec/lean/statements.tsv:

  statements  no theorem, definition or type added, gone or changed without the committed list
              changing with it (a weakened theorem, or a definition changed under it, shows in the diff)
  axioms      nothing rests on more than Lean's standard three: no `sorryAx` (a proof left out, which
              the build only warns about), no axiom added by `native_decide` (the compiler trusted in
              place of the kernel), no axiom of ours

Lean (core only; the version spec/lean/lean-toolchain names, which elan fetches and runs) comes from `lake` on
PATH, else from elan's folder, else from a winget Lean install; without it the script says
so and exits 0. Tables go to out/spec/, with what Lean said the spec states (statements.out).

With the environment variable SPEC_TABLES set to such a folder, written by an earlier run on the same
spec, nothing is built or run in Lean: the tables and the statements are read from there and only the
Python is compared. scripts/mutation_test.py uses it so that its copies, run side by side, never build
the one Lean project at the same time.

Usage:
  uv run scripts/spec_test.py
  uv run scripts/spec_test.py --accept     what the spec states now becomes the committed list
  SPEC_TABLES=out/spec uv run scripts/spec_test.py     the Python against the tables of the last run, Lean not run
"""

import argparse
import contextlib
import hashlib
import io
import multiprocessing
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import search_memo  # noqa: E402
search_memo.keep()
from hearsight import best_layout, loop_shape, waiting, modes, moves, pads, pitch, regions, scales, shapes, theory, triads, utt, variations  # noqa: E402
from hearsight.harmony import FLAT_NAMES, SHARP_NAMES  # noqa: E402
from hearsight.pitch import Interval, between, pc  # noqa: E402

PROJECT = ROOT / "spec" / "lean"
BUILT = os.environ.get("SPEC_TABLES")  # a folder of tables and statements already written: Lean is not run
OUT = Path(BUILT) if BUILT else ROOT / "out" / "spec"
STATEMENTS_OUT = "statements.out"  # what Lean said the spec states, kept with the tables
STATED = PROJECT / "statements.tsv"  # committed: what the spec states (Statements.lean)
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
WINGET = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
SHOWN = 5  # differences printed per table


def find_lake():
    """The lake executable: on PATH, else elan's (its own folder, or its winget package: it runs the Lean that
    lean-toolchain names), else in a winget Lean install (whatever version that is); None if none."""
    found = shutil.which("lake")
    if found:
        return found
    hits = [p for p in (Path.home() / ".elan" / "bin" / "lake.exe", Path.home() / ".elan" / "bin" / "lake") if p.is_file()]
    if not hits and WINGET.is_dir():
        hits = sorted(WINGET.glob("Lean.Elan_*/lake.exe")) or sorted(WINGET.glob("Lean.Lean_*/lean-*/bin/lake.exe"))
    return str(hits[-1]) if hits else None


def read(name):
    """A table's rows, each a list of its tab-separated fields."""
    with open(OUT / name, encoding="utf-8") as f:
        return [line.rstrip("\n").split("\t") for line in f]


def report(table, compared, diffs, expected_rows):
    """One ok/FAIL line, then the first differences. A row missing from the Lean table counts."""
    missing = expected_rows - compared
    ok = not diffs and not missing
    print(f"{'ok  ' if ok else 'FAIL'} {table:9s} {compared} rows compared, {len(diffs)} differ"
          + (f", {missing} missing" if missing else ""))
    for d in diffs[:SHOWN]:
        print(f"     {d}")
    return not ok


def chords(roots):
    return " ".join(SHARP_NAMES[r] for r in roots)


def check_strong():
    rows, diffs = read("strong.tsv"), []
    for a, b, lean in rows:
        py = loop_shape.strong(int(a), int(b))
        if lean != str(py).lower():
            diffs.append(f"{chords([int(a), int(b)])}: Lean {lean}, Python {py}")
    return report("strong", len({(a, b) for a, b, _ in rows}), diffs, 144)


def check_roles():
    rows, diffs = read("roles.tsv"), []
    for strong_in, strong_out, lean in rows:
        py = loop_shape.ROLES[(strong_in == "true", strong_out == "true")]
        if lean != py:
            diffs.append(f"in {strong_in}, out {strong_out}: Lean {lean}, Python {py}")
    return report("roles", len({(i, o) for i, o, _ in rows}), diffs, len(loop_shape.ROLES))


def check_loops():
    rows, diffs = read("loops.tsv"), []
    for a, b, c, d, family, name, roles, anchors in rows:
        roots = [int(x) for x in (a, b, c, d)]
        sh = loop_shape.shape([(r, 1) for r in roots])
        py = (sh["kind"], sh["name"], ",".join(sh["roles"]), ",".join(map(str, sh["anchors"]))) if sh else ("none", "", "", "")
        lean = (family, name, roles, anchors)
        if lean != py:
            fields = [f for f, x, y in zip(("kind", "name", "roles", "anchors"), lean, py) if x != y]
            diffs.append(f"{chords(roots)} ({', '.join(fields)}): Lean {lean}, Python {py}")
    return report("loops", len({tuple(r[:4]) for r in rows}), diffs, 12 ** 4)


def check_orders():
    rows, diffs = read("orders.tsv"), []
    for a, b, c, d, pairings, loops, names in rows:
        roots = [pc(int(x)) for x in (a, b, c, d)]
        three = loop_shape.reorderings(roots)
        shapes = [loop_shape.shape([(r, 1) for r in loop]) for loop in three]
        py = (",".join(map(str, loop_shape.pairings(roots))), "|".join(",".join(map(str, loop)) for loop in three),
              "|".join(sh["name"] if sh else "none" for sh in shapes))
        lean = (pairings, loops, names)
        if lean != py:
            fields = [f for f, x, y in zip(("pairings", "loops", "names"), lean, py) if x != y]
            diffs.append(f"{chords(roots)} ({', '.join(fields)}): Lean {lean}, Python {py}")
    return report("orders", len({tuple(r[:4]) for r in rows}), diffs, 12 ** 4)


def triad_name(t):
    return SHARP_NAMES[t.root] + ("" if t.major else "m")


def triad_text(t):
    """A triad as the table writes it: root, major."""
    return str(t.root), str(t.major).lower()


def check_flips():
    rows, diffs = read("flips.tsv"), []
    for root, major, p_root, p_major, l_root, l_major, r_root, r_major, notes in rows:
        t = triads.Triad(pc(int(root)), major == "true")
        lean = {"P": (p_root, p_major), "L": (l_root, l_major), "R": (r_root, r_major), "notes": notes}
        py = {"P": triad_text(triads.P(t)), "L": triad_text(triads.L(t)), "R": triad_text(triads.R(t)),
              "notes": ",".join(map(str, triads.notes(t)))}
        if lean != py:
            fields = [k for k in lean if lean[k] != py[k]]
            diffs.append(f"{triad_name(t)} ({', '.join(fields)}): Lean {lean}, Python {py}")
    return report("flips", len({(r, m) for r, m, *_ in rows}), diffs, 24)


def triad_item(t):
    """A triad in a list, as the tables write it: root:maj or root:min."""
    return f"{t.root}:{'maj' if t.major else 'min'}"


def check_cycles():
    """Lean's `Op.cycle` against triads.cycle: each pair of flips from each of the 24 triads."""
    rows, diffs = read("cycles.tsv"), []
    for pair, root, major, lean in rows:
        first, second = pair.split(",")
        t = triads.Triad(pc(int(root)), major == "true")
        py = ",".join(map(triad_item, triads.cycle(first, second, t)))
        if lean != py:
            diffs.append(f"{pair} from {triad_name(t)}: Lean {lean}, Python {py}")
    return report("cycles", len(rows), diffs, 3 * 24)


def check_cycle_split():
    """Lean's `Op.cycles` against triads.cycles: how each pair of flips splits the 24 triads."""
    rows, diffs = read("cyclesplit.tsv"), []
    for pair, lean in rows:
        first, second = pair.split(",")
        py = "|".join(",".join(map(triad_item, c)) for c in triads.cycles(first, second))
        if lean != py:
            diffs.append(f"{pair}: Lean {lean}, Python {py}")
    return report("cyclesplit", len(rows), diffs, 3)


def check_kept():
    """Lean's `held` and `leaving` against triads.held and leaving on the 576 pairs of triads."""
    rows, diffs = read("kept.tsv"), []
    for a_root, a_major, b_root, b_major, held, leaving in rows:
        a = triads.Triad(pc(int(a_root)), a_major == "true")
        b = triads.Triad(pc(int(b_root)), b_major == "true")
        py = [",".join(map(str, triads.held(a, b))), ",".join(map(str, triads.leaving(a, b)))]
        if [held, leaving] != py:
            diffs.append(f"{triad_name(a)} to {triad_name(b)}: Lean {[held, leaving]}, Python {py}")
    return report("kept", len(rows), diffs, 24 * 24)


def check_modes():
    rows, diffs = read("modes.tsv"), []
    for brightness, name, notes, kinds, tritone, degree, fifths in rows:
        mode = modes.BRIGHTNESS[int(brightness)]
        # the note of the major scale the mode starts on, counted in scale steps: the way up from the home note
        # of the major scale with its notes to its own
        starts = scales.MAJOR_SCALE.index(between(modes.parent(pc(0), mode), pc(0)))
        py = (mode, ",".join(map(str, modes.steps(mode))), ",".join(kind for _, kind in modes.chords(mode)),
              ",".join(map(str, modes.tritone(mode))), str(starts), ",".join(map(str, modes.fifths(mode))))
        lean = (name, notes, kinds, tritone, degree, fifths)
        if lean != py:
            fields = [f for f, x, y in zip(("name", "notes", "chords", "tritone", "starts on", "in fifths"), lean, py) if x != y]
            diffs.append(f"mode {brightness} ({', '.join(fields)}): Lean {lean}, Python {py}")
    return report("modes", len({r[0] for r in rows}), diffs, len(modes.BRIGHTNESS))


def check_readings():
    """Lean's `reading` against modes.reading, on the loops of Tables.lean's `readingPool`."""
    rows, diffs, text = read("readings.tsv"), [], lambda x: "none" if x is None else str(x).lower()
    for brightness, home, loop, *lean in rows:
        mode, chords_ = modes.BRIGHTNESS[int(brightness)], [(pc(int(c.split(":")[0])), c.split(":")[1]) for c in loop.split()]
        r = modes.reading(chords_, pc(int(home)), mode)
        py = ["no shape", "", "", "", "", "", ""] if r is None else [
            ",".join(map(str, r["rests"])), text(r["rests_in_mode"]), text(r["home"]), text(r["way_home"]),
            str(r["outside"]), ",".join(str(modes.BRIGHTNESS.index(m)) for m in r["fits"]), text(r["pinned"])]
        if lean != py:
            fields = [f for f, x, y in zip(("rests", "in the mode", "home", "way home", "outside", "fits", "pinned"),
                                           lean, py) if x != y]
            diffs.append(f"{SHARP_NAMES[int(home)]} {mode}, {loop} ({', '.join(fields)}): Lean {lean}, Python {py}")
    return report("readings", len(rows), diffs, 8 * 10 ** 4)


def chords_of(text):
    """'0:4 7:2' -> [(0, 4), (7, 2)]"""
    return [(pc(int(r)), int(b)) for r, b in (c.split(":") for c in text.split())]


def chords_text(chord_list):
    return " ".join(f"{r}:{b}" for r, b in chord_list)


def slots_text(s):
    return "none" if s is None else "|".join(",".join(map(str, slot)) for slot in s)


def beats_of(text):
    """'0 - 7' -> [0, None, 7]: the root shown on each beat"""
    return [None if r == "-" else pc(int(r)) for r in text.split()]


def check_lists(table, answer, expected_rows):
    """A table of a program on lists: each row is an input and Lean's answers; `answer(input text)` gives
    the Python's, as the same texts."""
    rows, diffs = read(table + ".tsv"), []
    for given, *lean in rows:
        py = answer(given)
        if lean != py:
            diffs.append(f"{given or '(nothing)'}: Lean {lean}, Python {py}")
    return report(table, len(rows), diffs, expected_rows)


def answer_slots(given):
    chord_list = chords_of(given)
    return [slots_text(loop_shape.slots(chord_list)), slots_text(loop_shape.slots(chord_list, 3))]


def answer_shape(given):
    return shape_fields(loop_shape.shape(chords_of(given)))


def shape_fields(sh):
    """A shape as the tables write it: kind, name, roles, anchors, slots, closed."""
    if sh is None:
        return ["none", "", "", "", "", ""]
    return [sh["kind"], sh["name"], ",".join(sh["roles"]), ",".join(map(str, sh["anchors"])), slots_text(sh["slots"]),
            str(sh["closed"]).lower()]


def stretches_of(text):
    """'-:2 0:4' -> [(None, 2), (0, 4)]: a root, or none where no chord is shown, and its beats"""
    return [(None if r == "-" else pc(int(r)), int(b)) for r, b in (c.split(":") for c in text.split())]


def answer_held(given):
    stretches = stretches_of(given)
    return [chords_text(loop_shape.held(stretches)), *shape_fields(loop_shape.shape(stretches))]


def check_triads():
    """Lean's `triad` against pitch.triad on every set of distances above the root."""
    rows, diffs = read("triads.tsv"), []
    for tones, lean in rows:
        py = pitch.triad([Interval(int(x)) for x in tones.split(",") if x]) or "none"
        if lean != py:
            diffs.append(f"{{{tones}}}: Lean {lean}, Python {py}")
    return report("triads", len({r[0] for r in rows}), diffs, 2 ** 12)


def check_keys():
    """Lean's `keyChords` against modes.key_chords (the same chords, none twice), and harmonic minor's notes."""
    rows, diffs = read("keys.tsv"), []
    for name, lean in rows:
        if name == "harmonic minor":
            py = ",".join(map(str, scales.SCALES["harmonic minor"][0]))
            same = lean == py
        elif name in ("seven-note scales", "other scales"):
            py = ";".join(f"{n}:{','.join(map(str, iv))}" for n, (iv, _) in scales.SCALES.items()
                          if (len(iv) == len(pitch.LETTERS)) == (name == "seven-note scales"))
            same = lean == py
        else:
            chords_ = [(int(r), k) for r, k in (c.split(":") for c in lean.split())]
            own = modes.key_chords(name == "minor")
            py = " ".join(f"{r}:{k}" for r, k in sorted(own))
            same = len(chords_) == len(own) and set(chords_) == own
        if not same:
            diffs.append(f"{name}: Lean {lean}, Python {py}")
    return report("keys", len({r[0] for r in rows}), diffs, 5)


def check_shown():
    """Lean's `shown` and `leans` against scales.shown and scales.leans on C, for every scale of scales.SCALES in a
    minor and a major key: the scale shown, the notes added beside it with their roles, in order, and the form of
    minor they lean towards."""
    rows, diffs = read("shown.tsv"), []
    for name, minor, scale, added, leans in rows:
        notes, beside = scales.shown(pc(0), name, minor == "true")
        py = (",".join(map(str, notes)), ",".join(f"{p}:{role}" for p, role in beside),
              scales.leans(pc(0), beside) or "-")
        if (scale, added, leans) != py:
            diffs.append(f"{name} ({'minor' if minor == 'true' else 'major'} key): Lean {scale} | {added} | {leans}, "
                         f"Python {py[0]} | {py[1]} | {py[2]}")
    return report("shown", len({(r[0], r[1]) for r in rows}), diffs, 2 * len(scales.SCALES))


def check_degrees():
    """Lean's `degreeIn` against theory.degree and theory.numeral (of a major chord) for the 12 notes above
    C, with every set of notes as the scale (the empty set: no scale)."""
    rows, diffs = read("degrees.tsv"), []
    for scale, degrees, numerals in rows:
        notes = [pc(int(x)) for x in scale.split(",") if x]
        py = (",".join(theory.degree(pc(d), pc(0), notes) for d in range(12)),
              ",".join(theory.numeral(pc(d), "", pc(0), notes) for d in range(12)))
        if (degrees, numerals) != py:
            diffs.append(f"scale {{{scale}}}: Lean {degrees} {numerals}, Python {py[0]} {py[1]}")
    return report("degrees", len({r[0] for r in rows}), diffs, 2 ** 12)


def check_scale_triads():
    """Lean's `scaleTriads` against theory.scale_triads, on C, with every set of notes that holds C as the scale:
    the same triads in the same order."""
    rows, diffs = read("scaletriads.tsv"), []
    for scale, lean in rows:
        notes = [pc(int(x)) for x in scale.split(",")]
        py = " ".join(f"{r}:{k}" for r, k in theory.scale_triads(pc(0), notes))
        if lean != py:
            diffs.append(f"scale {{{scale}}}: Lean {lean}, Python {py}")
    return report("scaletriads", len({r[0] for r in rows}), diffs, 2 ** 11)


def check_letters():
    """Lean's `letterName` against scales.degree_name: every note, base name and degree."""
    rows, diffs = read("letters.tsv"), []
    for note, base, degree, lean in rows:
        py = scales.degree_name(pc(int(note)), base, int(degree)) or "none"
        if lean != py:
            diffs.append(f"{SHARP_NAMES[int(note)]} as the {degree} above {base}: Lean {lean}, Python {py}")
    return report("letters", len(rows), diffs, 12 * 7 * 3 * 7)


def check_spelling():
    """Lean's `spellOnStep` against scales.spell on every seven-note scale holding its tonic, on every tonic
    named with sharps and with flats: a name Lean gives is spell's; where the letter rule gives none (x),
    spell names the note on another letter."""
    rows, diffs = read("spelling.tsv"), []
    for tonic, way, scale, names in rows:
        t = pc(int(tonic))
        spelled = scales.spell([pc(t + int(d)) for d in scale.split(",")], way == "flat", SHARP_NAMES, FLAT_NAMES, t, t)
        first = scales.LETTERS.index(spelled[t][0])
        for d, (lean, py) in enumerate(zip(names.split(","), (spelled[pc(t + d)] for d in range(12)))):
            if lean == "x":
                step = theory.scale_step(pc(t + d), t, [pc(t + int(x)) for x in scale.split(",")])
                same = step is not None and py[0] != scales.LETTERS[(first + step - 1) % 7]
            else:
                same = lean in ("-", py)
            if not same:
                diffs.append(f"{SHARP_NAMES[t]} ({way}) {{{scale}}}, {d} above: Lean {lean}, Python {py}")
    return report("spelling", len(rows), diffs, 12 * 2 * 462)


def check_other_spelling():
    """Lean's `spellOnDegree` against scales.spell on every set of notes holding its tonic that has not seven
    notes, on every tonic named with sharps and with flats: a name Lean gives is spell's; where the letter
    rule gives none (x), spell names the note on another letter than its degree's."""
    rows, diffs = read("otherspelling.tsv"), []
    for tonic, way, scale, names in rows:
        t = pc(int(tonic))
        notes = [pc(t + int(d)) for d in scale.split(",")]
        spelled = scales.spell(notes, way == "flat", SHARP_NAMES, FLAT_NAMES, t, t)
        first = scales.LETTERS.index(spelled[t][0])
        for d, (lean, py) in enumerate(zip(names.split(","), (spelled[pc(t + d)] for d in range(12)))):
            if lean == "x":
                number = theory.degree_in(pc(t + d), t, notes)[1]
                same = pc(t + d) in notes and py[0] != scales.LETTERS[(first + number - 1) % 7]
            else:
                same = lean in ("-", py)
            if not same:
                diffs.append(f"{SHARP_NAMES[t]} ({way}) {{{scale}}}, {d} above: Lean {lean}, Python {py}")
    return report("otherspelling", len(rows), diffs, 12 * 2 * (2 ** 11 - 462))


def check_pads():
    """Lean's `exquisPad` and `tonnetzPad` against pads.pitch on a patch of pads."""
    rows, diffs = read("pads.tsv"), []
    for a, b, *lean in rows:
        pad = (int(a), int(b))
        py = [str(pads.pitch(layout, pad)) for layout in pads.LAYOUTS]
        if lean != py:
            diffs.append(f"pad {pad}: Lean {lean}, Python {py}")
    return report("pads", len({(a, b) for a, b, *_ in rows}), diffs, 13 * 13)


def check_nearest():
    """Lean's `nearestPad` and `nearestCopy` against pads.nearest and nearest_note, every distance in both layouts."""
    rows, diffs = read("nearest.tsv"), []
    for layout, d, *lean in rows:
        by = Interval(int(d))
        py = [",".join(map(str, pads.nearest(layout, by))), ",".join(map(str, pads.nearest_note(layout, by)))]
        if lean != py:
            diffs.append(f"{layout}, {d} up: Lean {lean}, Python {py}")
    return report("nearest", len({(layout, d) for layout, d, *_ in rows}), diffs, 2 * 12)


def check_window():
    """Lean's `window`, `turn`, `unturn` and the settings' notes against pads.WINDOW, turn, unturn and device_pitch."""
    rows, diffs = read("window.tsv"), []
    for n, *lean in rows:
        pad = pads.WINDOW[int(n)] if int(n) < len(pads.WINDOW) else None
        py = [",".join(map(str, p)) for p in (pad, pads.turn(pad), pads.unturn(pad))] + [
            str(pads.device_pitch(s, pad)) for s in pads.SETTINGS] if pad else ["none"]
        if lean != py:
            diffs.append(f"pad {n}: Lean {lean}, Python {py}")
    if len(pads.WINDOW) != len(rows):
        diffs.append(f"{len(pads.WINDOW)} pads in Python, {len(rows)} in Lean")
    return report("window", len(rows), diffs, 61)


def check_room():
    """Lean's `room` against pads.room on the eight settings, in pads.SETTINGS' order, with their steps and turns."""
    rows, diffs = read("room.tsv"), []
    for i, row in enumerate(rows):
        name = list(pads.SETTINGS)[i] if i < len(pads.SETTINGS) else None
        py = ["none"] if name is None else [*map(str, (*pads.SETTINGS[name].steps, pads.SETTINGS[name].turns)),
                                             *(f"{step}:{n}" for step, n in pads.room(name))]
        if row != py:
            diffs.append(f"setting {name}: Lean {row}, Python {py}")
    if len(rows) != len(pads.SETTINGS):
        diffs.append(f"{len(pads.SETTINGS)} settings in Python, {len(rows)} in Lean")
    return report("room", len(rows), diffs, len(pads.SETTINGS))


def check_strips():
    """Lean's `strips` against pads.strips on the eight settings, in pads.SETTINGS' order, with their steps and turns."""
    rows, diffs = read("strips.tsv"), []
    for i, row in enumerate(rows):
        name = list(pads.SETTINGS)[i] if i < len(pads.SETTINGS) else None
        py = ["none"] if name is None else [*map(str, (*pads.SETTINGS[name].steps, pads.SETTINGS[name].turns)),
                                             *(f"{step}:{n}" for step, n in pads.strips(name))]
        if row != py:
            diffs.append(f"setting {name}: Lean {row}, Python {py}")
    if len(rows) != len(pads.SETTINGS):
        diffs.append(f"{len(pads.SETTINGS)} settings in Python, {len(rows)} in Lean")
    return report("strips", len(rows), diffs, len(pads.SETTINGS))


def check_comes_back():
    """Lean's `comesBack` against best_layout.comes_back on four clock sizes and steps from -30 to 30."""
    rows, diffs = read("comesback.tsv"), []
    for n, k, lean in rows:
        py = str(best_layout.comes_back(int(k), int(n)))
        if lean != py:
            diffs.append(f"{k} on {n} notes: Lean {lean}, Python {py}")
    return report("comesback", len(rows), diffs, 4 * 61)


def wait_chord(text):
    """A chord as the waiting tables write it: place:family:seventh, `-` for no seventh."""
    place, family, seventh = text.split(":")
    return waiting.Chord(int(place), family, "" if seventh == "-" else seventh)


def wait_text(c):
    return f"{c.place}:{c.family}:{c.seventh or '-'}"


def check_wait_dep():
    """Lean's `Waiting.dep` and `ending` against waiting.dep and ending, keys on C in six modes, on 12, 19, 31 notes."""
    rows, diffs = read("waitdep.tsv"), []
    for n, g, mode, y, x, lean_dep, lean_pop, lean_end in rows:
        cl, k, cy, cx = waiting.Clock(int(n), int(g)), waiting.Key(0, mode), wait_chord(y), wait_chord(x)
        py = [waiting.dep(cy, cx, k, cl) or "-", waiting.dep(cy, cx, k, cl, True) or "-", waiting.ending(cy, cx, k, cl) or "-"]
        if [lean_dep, lean_pop, lean_end] != py:
            diffs.append(f"{y} then {x} in {mode} on {n} notes: Lean {[lean_dep, lean_pop, lean_end]}, Python {py}")
    return report("waitdep", len(rows), diffs, 3 * 6 * 120 * 75)


def check_wait_pile():
    """Lean's `Waiting.piles` and `waiting` against waiting.pile and waiting (Lean writes the piles top first)."""
    rows, diffs = read("waitpile.tsv"), []
    for n, tonic, mode, chords_in, *lean in rows:
        cl, k = waiting.CLOCKS[int(n)], waiting.Key(int(tonic), mode)
        cs = [wait_chord(t) for t in chords_in.split(" ")]
        py = []
        for pop in (False, True):
            ps = waiting.pile(cs, k, cl, pop)
            py += ["/".join(" ".join(wait_text(c) for c in reversed(p)) for p in ps),
                   ",".join(str(waiting.waiting(p, k, cl)) for p in ps)]
        if lean != py:
            diffs.append(f"{chords_in} in {tonic} {mode} on {n} notes: Lean {lean}, Python {py}")
    return report("waitpile", len(rows), diffs, 3 * 2 * 9 ** 4)


def check_wait_ring():
    """Lean's `Waiting.home` and `ring` against waiting.home (ties to C) and ring; Lean's score is in half points."""
    rows, diffs = read("waitring.tsv"), []
    for n, loop_in, *lean in rows:
        cl, loop = waiting.CLOCKS[int(n)], [wait_chord(t) for t in loop_in.split(" ")]
        py = []
        for pop in (False, True):
            k, sc = waiting.home(loop, cl, pop, 0)
            py += [",".join(r or "-" for r in waiting.ring(loop, k, cl, pop)), str(k.tonic), k.mode, str(round(2 * sc))]
        if lean != py:
            diffs.append(f"{loop_in} on {n} notes: Lean {lean}, Python {py}")
    return report("waitring", len(rows), diffs, 3 * 9 ** 3)


def check_wait_names():
    rows, diffs = read("waitnames.tsv"), []
    for p, lean in rows:
        if lean != waiting.name(int(p)):
            diffs.append(f"place {p}: Lean {lean}, Python {waiting.name(int(p))}")
    return report("waitnames", len(rows), diffs, 43)


def check_best():
    """Lean's four measures and Tonnetz test against best_layout's on the 841 layouts with |p| + |q| <= 20."""
    rows, diffs = read("best.tsv"), []
    for p, q, *lean in rows:
        steps = (int(p), int(q))
        py = [str(x) for x in best_layout.measures(steps)] + [str(best_layout.is_tonnetz(steps)).lower()]
        if lean != py:
            diffs.append(f"layout {steps}: Lean {lean}, Python {py}")
    near = {(p, q) for p in range(-20, 21) for q in range(-20, 21) if abs(p) + abs(q) <= 20}
    if {(int(p), int(q)) for p, q, *_ in rows} != near:
        diffs.append(f"{len(rows)} layouts in Lean, not the {len(near)} with |p| + |q| <= 20")
    return report("best", len(rows), diffs, len(near))


def check_symmetric():
    """Lean's symmetric scales against scales.SYMMETRIC and scales.symmetric: chord, moves and notes, in order."""
    rows, diffs = read("symmetric.tsv"), []
    for i, (name, *lean) in enumerate(rows):
        recipe = scales.SYMMETRIC.get(name)
        py = [",".join(map(str, notes)) for notes in (*recipe, scales.symmetric(name))] if recipe else ["none"]
        if lean != py or list(scales.SYMMETRIC)[i:i + 1] != [name]:
            diffs.append(f"{name}: Lean {lean}, Python {py}")
    if len(rows) != len(scales.SYMMETRIC):
        diffs.append(f"{len(scales.SYMMETRIC)} scales in Python, {len(rows)} in Lean")
    return report("symmetric", len(rows), diffs, len(scales.SYMMETRIC))


def move_chords_text(chords_):
    """A move's chords as moves.tsv writes them: root:quality:bass, `-` for no bass."""
    return " ".join(f"{c.root}:{c.quality}:{'-' if c.bass is None else c.bass}" for c in chords_)


def check_moves():
    """Lean's catalogue of chord moves against moves.CATALOGUE, row by row and in order."""
    rows, diffs = read("moves.tsv"), []
    for i, (place, *lean) in enumerate(rows):
        m = moves.CATALOGUE[i] if i < len(moves.CATALOGUE) else None
        py = ["none"] if m is None else [
            m.id, m.group, m.name, m.jp, m.say, str(m.exact).lower(), ",".join(f"{p.junction}:{p.start}:{p.end}" for p in m.points),
            *(move_chords_text(m.at(level)) for level in moves.LEVELS)]
        if place != str(i) or lean != py:
            diffs.append(f"move {place}: Lean {lean}, Python {py}")
    if len(rows) != len(moves.CATALOGUE):
        diffs.append(f"{len(moves.CATALOGUE)} moves in Python, {len(rows)} in Lean")
    return report("moves", len(rows), diffs, len(moves.CATALOGUE))


def family_text(f):
    return f or "none"


def check_qualities():
    """Lean's qualities against moves.tones and moves.family; they are the qualities the catalogue uses."""
    rows, diffs = read("qualities.tsv"), []
    for name, tones, fam in rows:
        py = [",".join(map(str, moves.tones(name))), family_text(moves.family(moves.tones(name)))]
        if [tones, fam] != py:
            diffs.append(f"{name!r}: Lean {tones} {fam}, Python {py}")
    used = {c.quality for m in moves.CATALOGUE for level in moves.LEVELS for c in m.at(level)}
    if used != {r[0] for r in rows}:
        diffs.append(f"the catalogue uses {sorted(used)}, Lean lists {sorted(r[0] for r in rows)}")
    return report("qualities", len(rows), diffs, len(used))


def check_families():
    """Lean's `family` against moves.family on every set of distances above a root."""
    rows, diffs = read("families.tsv"), []
    for tones, lean in rows:
        py = family_text(moves.family([Interval(int(x)) for x in tones.split(",") if x]))
        if lean != py:
            diffs.append(f"{{{tones}}}: Lean {lean}, Python {py}")
    return report("families", len({r[0] for r in rows}), diffs, 2 ** 12)


def check_move_roots():
    """Per move and level: Lean's root moves, points, families and strong:weak counts against moves.py's."""
    rows, diffs = read("moveroots.tsv"), []
    for move_id, level, *lean in rows:
        m = moves.BY_ID[move_id]
        rm = moves.root_moves(m, level)
        strong = sum(s for _, s in rm)
        py = [",".join(f"{d}:{str(s).lower()}" for d, s in rm), ",".join(str(moves.point_holds(m, level, p)).lower() for p in m.points),
              ",".join(family_text(moves.family(moves.tones(c.quality))) for c in m.at(level)), f"{strong}:{len(rm) - strong}"]
        if lean != py:
            diffs.append(f"{move_id} {level}: Lean {lean}, Python {py}")
    return report("moveroots", len({tuple(r[:2]) for r in rows}), diffs, len(moves.CATALOGUE) * len(moves.LEVELS))


def found_text(found):
    return " ".join(f"{f.move}:{f.start}:{f.length}" for f in found)


def check_moves_found():
    """Per move and level: the moves Lean's `find` finds in its chords against moves.find (home C)."""
    rows, diffs = read("movesfound.tsv"), []
    for move_id, level, lean in rows:
        chords_ = [(pc(c.root), c.quality, None if c.bass is None else pc(c.bass)) for c in moves.BY_ID[move_id].at(level)]
        py = found_text(moves.find(chords_, pc(0)))
        if lean != py:
            diffs.append(f"{move_id} {level}: Lean {lean}, Python {py}")
    return report("movesfound", len({tuple(r[:2]) for r in rows}), diffs, len(moves.CATALOGUE) * len(moves.LEVELS))


def check_positions():
    """Lean's `positions` against loop_shape.positions on every cycle of 2 to 4 chords over five roots, each as home."""
    rows, diffs = read("positions.tsv"), []
    for cycle, home, lean in rows:
        roots = [pc(int(r)) for r in cycle.split(",")]
        py = ",".join("+".join(ps) for ps in loop_shape.positions(roots, pc(int(home))))
        if lean != py:
            diffs.append(f"{chords(roots)} home {SHARP_NAMES[int(home)]}: Lean {lean}, Python {py}")
    return report("positions", len(rows), diffs, 5 ** 2 * 5 + 5 ** 3 * 5 + 5 ** 4 * 5)


def check_shuttles():
    """Lean's `shuttleAt` against loop_shape.shuttle on the 12 distances, from a major and a minor home chord."""
    rows, diffs = read("shuttles.tsv"), []
    for d, minor, lean in rows:
        py = loop_shape.shuttle(pc(0), pc(int(d)), minor == "true") or "none"
        if lean != py:
            diffs.append(f"{d} half steps up, minor {minor}: Lean {lean}, Python {py}")
    return report("shuttles", len(rows), diffs, 24)


def trichord_item(c):
    """A chord of the Cube Dance as the tables write it: root:maj, root:min or low:aug."""
    return f"{c.low}:aug" if isinstance(c, triads.Augmented) else triad_item(c)


def check_more():
    """Lean's S, N, H against triads.S, N, H on the 24 triads."""
    rows, diffs = read("more.tsv"), []
    for root, major, *lean in rows:
        t = triads.Triad(pc(int(root)), major == "true")
        py = [x for f in (triads.S, triads.N, triads.H) for x in triad_text(f(t))]
        if lean != py:
            diffs.append(f"{triad_name(t)}: Lean {lean}, Python {py}")
    return report("more", len(rows), diffs, 24)


def check_half_steps():
    """Lean's `halfSteps` and `dancePath` against triads.half_steps and path on the 784 pairs of the Cube Dance."""
    rows, diffs = read("halfsteps.tsv"), []
    items = {trichord_item(c): c for c in triads.DANCE}
    for a, b, steps, way in rows:
        x, y = items[a], items[b]
        py = [str(triads.half_steps(x, y)), ",".join(map(trichord_item, triads.path(x, y)))]
        if [steps, way] != py:
            diffs.append(f"{a} to {b}: Lean {[steps, way]}, Python {py}")
    return report("halfsteps", len(rows), diffs, 28 * 28)


def check_regions():
    """Lean's `region` and `regionOf` against triads.region and region_of."""
    rows, diffs = read("regions.tsv"), []
    for key, lean in rows:
        if key.isdigit():
            py = ",".join(map(triad_item, triads.region(triads.Augmented(pc(int(key))))))
        else:
            root, kind = key.split(":")
            py = str(triads.region_of(triads.Triad(pc(int(root)), kind == "maj")).low)
        if lean != py:
            diffs.append(f"{key}: Lean {lean}, Python {py}")
    return report("regions", len(rows), diffs, 4 + 24)


def check_ring():
    """Lean's `ring` against triads.ring, row by row and in order."""
    rows, diffs = read("ring.tsv"), []
    py = [[str(a.low), ",".join(map(triad_item, c))] for a, c in triads.ring()]
    diffs = [f"row {i}: Lean {r}, Python {p}" for i, (r, p) in enumerate(zip(rows, py, strict=False)) if r != p]
    if len(rows) != len(py):
        diffs.append(f"{len(py)} rows in Python, {len(rows)} in Lean")
    return report("ring", len(rows), diffs, 4)


def check_dance():
    """Lean's `neighbours` against triads.neighbours on the 28 chords, in DANCE's order."""
    rows = read("dance.tsv")
    py = [[trichord_item(c), ",".join(map(trichord_item, triads.neighbours(c)))] for c in triads.DANCE]
    diffs = [f"{p[0]}: Lean {r}, Python {p}" for r, p in zip(rows, py, strict=False) if r != p]
    if len(rows) != len(py):
        diffs.append(f"{len(py)} rows in Python, {len(rows)} in Lean")
    return report("dance", len(rows), diffs, 28)


def check_walks():
    """Lean's `Op.wordCycle` and `keptBy` against triads.walk and kept_by: the 6 orders from the 24 triads."""
    rows, diffs = read("walks.tsv"), []
    for word, root, major, kept, lean in rows:
        w = word.split(",")
        t = triads.Triad(pc(int(root)), major == "true")
        py = [str(triads.kept_by(w, t)), ",".join(map(triad_item, triads.walk(w, t)))]
        if [kept, lean] != py:
            diffs.append(f"{word} from {triad_name(t)}: Lean {[kept, lean]}, Python {py}")
    return report("walks", len(rows), diffs, 6 * 24)


def check_tours():
    """Lean's `triadTour` and `tourMet` against triads.is_triad_tour and tour: the 5 words of TOURS from the 24 triads."""
    rows, diffs = read("tours.tsv"), []
    words = [",".join(w) for w in triads.TOURS.values()]
    if sorted({r[0] for r in rows}) != sorted(words):
        diffs.append(f"the words: Lean {sorted({r[0] for r in rows})}, Python {sorted(words)}")
    for word, root, major, toured, lean in rows:
        w = word.split(",")
        t = triads.Triad(pc(int(root)), major == "true")
        py = [str(triads.is_triad_tour(w, t)).lower(), ",".join(map(triad_item, triads.tour(w, t)))]
        if [toured, lean] != py:
            diffs.append(f"{word} from {triad_name(t)}: Lean {[toured, lean]}, Python {py}")
    return report("tours", len(rows), diffs, len(triads.TOURS) * 24)


def utt_text(u):
    return f"{str(u.flip).lower()},{u.up},{u.down}"


def check_utt():
    """Lean's `UTT.moveTriples`, `act`, `mul`, `word` and `order` against hearsight/utt.py: each move's triple, tau and
    action on the 24 triads (also the move's own function in triads.py), the products two by two, the words."""
    rows, diffs, compared = read("utt.tsv"), [], 0
    names = list(utt.MOVES)
    for kind, *fields in rows:
        compared += 1
        if kind == "move":
            name, triple, tau, images = fields
            u = utt.MOVES.get(name)
            py = None if u is None else [utt_text(u), str(utt.tau(u)), ",".join(triad_item(utt.act(u, t)) for t in triads.TRIADS)]
            own = None if u is None else ",".join(triad_item(utt.MOVE_FUNCTIONS[name](t)) for t in triads.TRIADS)
            if py != [triple, tau, images] or own != images:
                diffs.append(f"move {name}: Lean {[triple, tau]}, Python {py and py[:2]}, the move itself agrees: {own == images}")
        elif kind == "product":
            a, b, triple = fields
            py = utt_text(utt.mul(utt.MOVES[a], utt.MOVES[b])) if a in utt.MOVES and b in utt.MOVES else None
            if py != triple:
                diffs.append(f"{a} then {b}: Lean {triple}, Python {py}")
        else:
            w, triple, order = fields
            u = utt.word(w.split(","))  # type: ignore[arg-type]
            if [utt_text(u), str(utt.order(u))] != [triple, order]:
                diffs.append(f"word {w}: Lean {[triple, order]}, Python {[utt_text(u), utt.order(u)]}")
    if [r[1] for r in rows if r[0] == "move"] != names:
        diffs.append(f"the moves: Lean {[r[1] for r in rows if r[0] == 'move']}, Python {names}")
    return report("utt", compared, diffs, len(names) + len(names) ** 2 + 15)


def check_mediants():
    """Lean's `mediantGrade` against triads.mediant_grade on the 576 pairs of triads."""
    rows, diffs = read("mediants.tsv"), []
    for a_root, a_major, b_root, b_major, lean in rows:
        a = triads.Triad(pc(int(a_root)), a_major == "true")
        b = triads.Triad(pc(int(b_root)), b_major == "true")
        grade = triads.mediant_grade(a, b)
        py = "none" if grade is None else str(grade)
        if lean != py:
            diffs.append(f"{triad_name(a)} to {triad_name(b)}: Lean {lean}, Python {py}")
    return report("mediants", len(rows), diffs, 24 * 24)


def check_rprime():
    """Lean's `RPrime` against triads.R_prime on the 24 triads."""
    rows, diffs = read("rprime.tsv"), []
    for root, major, *lean in rows:
        t = triads.Triad(pc(int(root)), major == "true")
        py = list(triad_text(triads.R_prime(t)))
        if lean != py:
            diffs.append(f"{triad_name(t)}: Lean {lean}, Python {py}")
    return report("rprime", len(rows), diffs, 24)


def check_sharing():
    """Lean's `sharing` against triads.sharing on the 24 triads: the twelve in order, the notes kept, the names."""
    rows, diffs = read("sharing.tsv"), []
    for root, major, lean in rows:
        t = triads.Triad(pc(int(root)), major == "true")
        py = ",".join(f"{triad_item(s.triad)}/{'.'.join(map(str, s.kept))}/{s.name}" for s in triads.sharing(t))
        if lean != py:
            diffs.append(f"{triad_name(t)}: Lean {lean}, Python {py}")
    return report("sharing", len(rows), diffs, 24)


def check_torus():
    """Lean's `Torus.noteAt`, `cell` and `pos` against triads.torus_note, torus_cell and torus_position: on the 12
    places, the note there, the major triad's square and the places of the notes of its major and minor triad."""
    rows, diffs = read("torus.tsv"), []
    place = lambda p: f"{p[0]},{p[1]}"  # noqa: E731
    for a, b, *lean in rows:
        x = triads.torus_note(int(a), int(b))
        major, minor = triads.Triad(x, True), triads.Triad(x, False)
        py = [str(x), place(triads.torus_cell(major)), " ".join(place(triads.torus_position(y)) for y in triads.notes(major)),
              " ".join(place(triads.torus_position(y)) for y in triads.notes(minor))]
        if lean != py:
            diffs.append(f"({a}, {b}): Lean {lean}, Python {py}")
    return report("torus", len(rows), diffs, 12)


def check_octave_regions():
    """Lean's `Regions.regions`, `groups`, `swaps`, `width`, `triangles`, `placements`, `triadsInside`, `periodBasis`
    and `copyOf` against regions.py: the counts and groups, every region of four cases with its swaps, width and
    triangles, the device's placed regions, the triads in the block, the periods' basis of ten clocks and steps, and
    the copy holding each pad of a patch for six sets (one not a region)."""
    rows, diffs = read("octaveregions.tsv"), []
    pad = lambda p: f"{p[0]},{p[1]}"  # noqa: E731
    found = {}

    def listed(n, steps, touching):
        if (n, steps, touching) not in found:
            found[n, steps, touching] = regions.regions(steps, touching, n)
        return found[n, steps, touching]

    expected = {"count": 7, "device": 2, "triads": 12, "basis": 10, "copies": 6}
    compared = {kind: 0 for kind in expected}
    region_rows = {}
    for kind, *fields in rows:
        if kind == "count":
            n, a, b, touching, *lean = fields
            got = listed(int(n), (int(a), int(b)), touching)
            py = [str(len(got)), str(regions.groups(got))]
        elif kind == "region":
            n, a, b, touching, *lean = fields
            region_rows.setdefault((int(n), (int(a), int(b)), touching), []).append(lean)
            continue
        elif kind == "device":
            touching, *lean = fields
            shapes = [regions.placements(cells, regions.SEEN) for cells in listed(12, (4, 3), touching)]
            placed = [cells for shape in shapes for cells in shape]
            py = [str(len(placed)), str(sum(1 for shape in shapes if shape)), str(regions.groups(placed, frozenset))]
        elif kind == "triads":
            home, *lean = fields
            py = [",".join(map(triad_item, regions.triads_inside(regions.BLOCK, pc(int(home)))))]
        elif kind == "basis":
            n, a, b, *lean = fields
            py = [pad(v) for v in regions.period_basis((int(a), int(b)), int(n))]
        elif kind == "copies":
            n, a, b, cells, *lean = fields
            got_cells = [tuple(map(int, p.split(","))) for p in cells.split()]

            def copy(p, cells=got_cells, steps=(int(a), int(b)), n=int(n)):
                try:
                    return pad(regions.copy_of(cells, steps, p, n))
                except ValueError:
                    return "-"
            py = [" ".join(copy((x - 5, y - 5)) for x in range(11) for y in range(11))]
        else:
            diffs.append(f"unknown row kind {kind}")
            continue
        compared[kind] += 1
        if lean != py:
            diffs.append(f"{kind} {fields[:-len(lean)]}: Lean {lean}, Python {py}")
    count = sum(compared.values())
    cases = [(12, (4, 3), "thirds"), (12, (4, 3), "pads"), (7, (2, 1), "thirds"), (7, (2, 1), "pads")]
    for n, steps, touching in cases:
        lean_rows, got = region_rows.get((n, steps, touching), []), listed(n, steps, touching)
        if len(lean_rows) != len(got):
            diffs.append(f"{n} notes {steps} {touching}: Lean {len(lean_rows)} regions, Python {len(got)}")
        for lean, cells in zip(lean_rows, got):
            py = [" ".join(map(pad, sorted(cells))),
                  " ".join(f"{pad(x)}>{pad(y)}" for x, y in regions.swaps(cells, steps, touching, n)),
                  str(regions.width(cells, touching)),
                  " ".join(f"{pad(p)}:{'up' if up else 'down'}" for p, up in regions.triangles(cells))]
            count += 1
            if lean != py:
                diffs.append(f"{n} notes {steps} {touching} {py[0]}: Lean {lean}, Python {py}")
    for kind, want in expected.items():
        if compared[kind] != want:
            diffs.append(f"{kind}: {compared[kind]} rows, {want} expected")
    return report("octaveregions", count, diffs, sum(expected.values()) + 747 + 3487 + 44 + 85)


def check_mirror():
    """Lean's `Clock.reflect`, `Mirror.mirrorOf`, `mirror` and `mirrorAug` against pitch.reflect, triads.mirror_of,
    mirror and mirror_augmented on the 144 pairs of notes."""
    rows, diffs = read("mirror.tsv"), []
    for a, b, *lean in rows:
        x, y = pc(int(a)), pc(int(b))
        m = triads.mirror_of(x, y)
        py = [f"{m[0]},{m[1]}", ",".join(str(pitch.reflect(x, y, pc(k))) for k in range(12)),
              ",".join(triad_item(triads.mirror(x, y, t)) for t in triads.TRIADS),
              ",".join(str(triads.mirror_augmented(x, y, c).low) for c in triads.AUGMENTED)]
        if lean != py:
            diffs.append(f"({a}, {b}): Lean {lean}, Python {py}")
    return report("mirror", len(rows), diffs, 144)


def check_mirror_modes():
    """Lean's `Mirror.mirrorMode` (proved to be where the mode's notes go) against modes.mirror_mode, which finds the
    mode by the mirrored notes, for the 12 mirrors of triads.MIRRORS and the 12 home notes."""
    rows, diffs = read("mirrormodes.tsv"), []
    py_rows = [[str(a), str(b), str(h), ",".join("{}:{}".format(*modes.mirror_mode(a, b, pc(h), name)) for name in modes.BRIGHTNESS)]
               for a, b in triads.MIRRORS for h in range(12)]
    for lean, py in zip(rows, py_rows):
        if lean != py:
            diffs.append(f"Lean {lean}, Python {py}")
    return report("mirrormodes", len(rows), diffs + (["the rows' mirrors differ in number"] if len(rows) != len(py_rows) else []), 144)


def check_mirror_flips():
    """Lean's `held` of each flip and `Mirror.mirror` through those notes against triads.flip_mirror and mirror on the
    24 triads (Lean proves the mirror is the flip: `flip_is_mirror`)."""
    rows, diffs = read("mirrorflips.tsv"), []
    for root, major, *lean in rows:
        t = triads.Triad(pc(int(root)), major == "true")
        py = [f"{a}.{b}/{triad_item(triads.mirror(a, b, t))}" for a, b in (triads.flip_mirror(f, t) for f in "PLR")]
        if lean != py:
            diffs.append(f"{triad_name(t)}: Lean {lean}, Python {py}")
    return report("mirrorflips", len(rows), diffs, 24)


def check_mirror_readings():
    """Lean's `MirrorModes.sameHomeMode` and `homeChordTwin` (proved: the seven modes once each, the twin's mode)
    against modes.same_home_mode and home_chord_mirror, for the 12 mirrors and the 12 home notes."""
    rows, diffs = read("mirrorreadings.tsv"), []
    py_rows = [[str(a), str(b), str(h), ",".join(
        f"{modes.same_home_mode(a, b, pc(h), name) or '-'}/{'{}:{}'.format(*modes.home_chord_mirror(a, b, pc(h), name))}"
        for name in modes.BRIGHTNESS)] for a, b in triads.MIRRORS for h in range(12)]
    for lean, py in zip(rows, py_rows):
        if lean != py:
            diffs.append(f"Lean {lean}, Python {py}")
    return report("mirrorreadings", len(rows), diffs + (["the rows differ in number"] if len(rows) != len(py_rows) else []), 144)


def check_borrowing():
    """Lean's `MirrorModes.borrowing` against modes.borrowing on the 36 chords, the 12 home notes and the 7 modes."""
    rows, diffs = read("borrowing.tsv"), []
    for chord, home, lean in rows:
        r, kind = chord.split(":")
        b = [modes.borrowing((pc(int(r)), kind), pc(int(home)), name) for name in modes.BRIGHTNESS]  # type: ignore[arg-type]
        py = ",".join("-" if x is None else str(x) for x in b)
        if lean != py:
            diffs.append(f"{chord} on {home}: Lean {lean}, Python {py}")
    return report("borrowing", len(rows), diffs, 36 * 12)


def check_slides():
    """Lean's `MirrorModes.slide` and `modeFrom` against modes.slide and mode_from: the seven chords of each mode on
    each home note slid 0 to 6 notes, and the mode read from each slid chord's root."""
    rows, diffs = read("slides.tsv"), []
    for home, m, k, slid, read_from in rows:
        h, name = pc(int(home)), modes.BRIGHTNESS[int(m)]
        got = modes.slide(modes.chords_on(h, name), h, name, int(k)) or []
        py = [" ".join(f"{r}:{kind}" for r, kind in got), ",".join(str(modes.mode_from(h, name, r)) for r, _ in got)]
        if [slid, read_from] != py:
            diffs.append(f"{home} {name} by {k}: Lean {[slid, read_from]}, Python {py}")
    return report("slides", len(rows), diffs, 12 * 7 * 7)


def check_chain():
    """Lean's `ModeChain.window` and `chainNote` against modes.chain and chain_step: on 12, 19, 24 and 31 notes, every
    generator, windows of 5 and 7 notes, starts 0 to 7."""
    rows, diffs = read("chain.tsv"), []
    for n, g, d, s, window, step in rows:
        args = (int(g), int(d), int(s), int(n))
        py = [",".join(map(str, modes.chain(*args))), "{},{}".format(*modes.chain_step(*args))]
        if [window, step] != py:
            diffs.append(f"clock {n}, generator {g}, {d} from {s}: Lean {[window, step]}, Python {py}")
    return report("chain", len(rows), diffs, (12 + 19 + 24 + 31) * 2 * 8)


def check_mode_chain():
    """Lean's `ModeChain.changedSteps`, `characteristic`, `characteristicChords` and `relatives` against modes.changed,
    characteristic, characteristic_chords and relatives, for the 12 home notes and the 7 modes."""
    rows, diffs = read("modechain.tsv"), []
    for home, m, ch, char, chords_, rel in rows:
        h, name = pc(int(home)), modes.BRIGHTNESS[int(m)]
        note = modes.characteristic(name)
        py = ["|".join(";".join(f"{a}>{b}" for a, b in modes.changed(name, other)) for other in modes.BRIGHTNESS),
              "-" if note is None else str(note), " ".join(f"{r}:{k}" for r, k in modes.characteristic_chords(h, name)),
              " ".join(f"{r}:{k}" for r, k in modes.relatives(h, name))]
        if [ch, char, chords_, rel] != py:
            diffs.append(f"{home} {name}: Lean {[ch, char, chords_, rel]}, Python {py}")
    return report("modechain", len(rows), diffs, 12 * 7)


def check_mixture():
    """Lean's `ModeChain.mixture` against modes.mixture: every two of the 36 triads on C and the guide's loops
    (modes.MIXTURE_LOOPS) on the 12 home notes, each with the 7 modes preferred."""
    rows, diffs = read("mixture.tsv"), []
    index = {m: str(i) for i, m in enumerate(modes.BRIGHTNESS)}
    for loop, home, prefer, *lean in rows:
        chords_ = [[pc(int(x)) for x in c.split(",")] for c in loop.split(";")]
        x = modes.mixture(chords_, pc(int(home)), modes.BRIGHTNESS[int(prefer)])
        py = [";".join(",".join(index[m] for m in h) for h in x["held"]), ",".join(map(str, x["counts"])),
              ",".join(index[m] for m in x["pure"]), index[x["mode"]],
              ",".join("-" if b is None else str(b) for b in x["borrowed"]),
              ",".join("-" if m is None else index[m] for m in x["source"])]
        if lean != py:
            diffs.append(f"{loop} on {home} preferring {prefer}: Lean {lean}, Python {py}")
    return report("mixture", len(rows), diffs, (36 * 36 + len(modes.MIXTURE_LOOPS) * 12) * 7)


def check_line():
    """Lean's `LineOfFifths.linePos` and `lineDegree` against modes.line_position and line_degree: on 12 notes (the fifth, the fourth), 19 (11), 24 (14)
    and 31 (18), windows from -8 to 0, every note."""
    rows, diffs = read("line.tsv"), []
    for n, g, low, d, k, degree in rows:
        got = modes.line_position(int(d), int(low), int(g), int(n))
        py = ["-", "-"] if got is None else [str(got), modes.line_degree(got)]
        if [k, degree] != py:
            diffs.append(f"clock {n}, generator {g}, from {low}, note {d}: Lean {[k, degree]}, Python {py}")
    return report("line", len(rows), diffs, 9 * (12 + 12 + 19 + 24 + 31))


def check_line_sets():
    """Lean's `low12`, `lineFacts` and `windowsHolding` against modes.line_low, line_place and line_windows on the
    4,096 sets of notes on C."""
    rows, diffs = read("lineset.tsv"), []
    index = {m: str(i) for i, m in enumerate(modes.BRIGHTNESS)}
    for s_, notes, *lean in rows:
        ds = [n for n in range(12) if int(s_) >> n & 1]
        ks = modes.line_place(ds)
        py = [str(modes.line_low(ds)), str(ks[0]), str(ks[-1]), str(sum(ks)), str(len(ks)),
              ",".join(index[m] for m in modes.line_windows(ks[0], ks[-1]))]
        if notes != ",".join(map(str, ds)) or lean != py:
            diffs.append(f"set {s_} ({notes}): Lean {lean}, Python {py}")
    return report("lineset", len(rows), diffs, 4096)


def check_line_reading():
    """Lean's `lineReading` against modes.line_reading on the loops of the mixture table."""
    rows, diffs = read("linereading.tsv"), []
    index = {m: str(i) for i, m in enumerate(modes.BRIGHTNESS)}
    for loop, home, prefer, *lean in rows:
        chords_ = [[pc(int(x)) for x in c.split(",")] for c in loop.split(";")]
        x = modes.line_reading(chords_, pc(int(home)), modes.BRIGHTNESS[int(prefer)])
        c = x["centre"]
        n = len(modes.line_place([int(between(pc(int(home)), y)) for ch in chords_ for y in ch], inside=modes.mode_window(x["mode"])))
        py = [str(x["low"]), ";".join(",".join("-" if k is None else str(k) for k in ch) for ch in x["chords"]),
              str(x["span"][0]), str(x["span"][1]), str(c * n), str(n), ",".join(index[m] for m in x["fits"]),
              index[x["mode"]], ",".join(f"{k}:{by}" for k, by in x["outside"]), "1" if x["supermode"] else "0",
              "-" if x["roots"] is None else f"{x['roots'][0]}:{x['roots'][1]}", ",".join(f"{a}:{b}" for a, b in x["forms"])]
        if lean != py:
            diffs.append(f"{loop} on {home} preferring {prefer}: Lean {lean}, Python {py}")
    return report("linereading", len(rows), diffs, (36 * 36 + len(modes.MIXTURE_LOOPS) * 12) * 7)


def check_pentatonic():
    """Lean's `pentatonicTriads` against modes.PENTATONIC_TRIADS."""
    rows = read("pentatonic.tsv")
    diffs = [] if [tuple(r) for r in rows] == list(modes.PENTATONIC_TRIADS) else [f"Lean {rows}, Python {modes.PENTATONIC_TRIADS}"]
    return report("pentatonic", len(rows), diffs, len(modes.PENTATONIC_TRIADS))


def check_keynear():
    """Lean's `keyMove`, `sharedNotes`, `lerdahlDistance`, `kkCorrelation`, `sharedChords` against modes.key_move,
    shared_notes, lerdahl_distance, kk_correlation and shared_chords on every pair of keys."""
    rows, diffs = read("keynear.tsv"), []
    for h, hm, t, m, *lean in rows:
        args = (pc(int(h)), hm == "true", pc(int(t)), m == "true")
        opt = lambda v: "-" if v is None else str(v)
        py = [str(modes.key_move(*args)), str(modes.shared_notes(*args)), opt(modes.lerdahl_distance(*args)),
              opt(modes.kk_correlation(*args)), " ".join(f"{r}:{k}" for r, k in modes.shared_chords(*args))]
        if lean != py:
            diffs.append(f"{h} {hm} to {t} {m}: Lean {lean}, Python {py}")
    return report("keynear", len(rows), diffs, 24 * 24)


def check_section_pairs():
    """Lean's `sectionPairs` against modes.SECTION_PAIRS."""
    rows = read("sectionpairs.tsv")
    diffs = [] if [tuple(r) for r in rows] == list(modes.SECTION_PAIRS) else [f"Lean {rows}, Python {modes.SECTION_PAIRS}"]
    return report("sectionpairs", len(rows), diffs, len(modes.SECTION_PAIRS))


def check_near():
    """Lean's `near` (both readings) and `largestStep` against triads.near and largest_step on the 24 triads."""
    rows, diffs = read("near.tsv"), []
    for root, major, *lean in rows:
        t = triads.Triad(pc(int(root)), major == "true")
        row = lambda ns: ",".join(f"{triad_item(n.triad)}/{n.name}/{n.moving}/{n.total}" for n in ns)
        py = [row(triads.near(t, 1, 3)), row(triads.near(t, 6, 2)),
              ",".join(str(triads.largest_step(t, c)) for c in triads.DANCE)]
        if lean != py:
            diffs.append(f"{triad_name(t)}: Lean {lean}, Python {py}")
    return report("near", len(rows), diffs, 24)


def check_pole():
    """Lean's `allHalfSteps`, `cycleNotes .P .L`, `opposite` and `faces` against triads.all_half_steps, hexatonic,
    opposite and faces on the 24 triads."""
    rows, diffs = read("pole.tsv"), []
    for root, major, *lean in rows:
        t = triads.Triad(pc(int(root)), major == "true")
        py = [",".join(map(triad_item, triads.all_half_steps(t))), ",".join(map(str, triads.hexatonic(t))),
              ",".join(str(triads.opposite(x, t)) for x in triads.notes(t)),
              ",".join(map(trichord_item, triads.faces(t)))]
        if lean != py:
            diffs.append(f"{triad_name(t)}: Lean {lean}, Python {py}")
    return report("pole", len(rows), diffs, 24)


def octa_item(c):
    """A chord of the ring of the P and R cycles as the tables write it: root:maj, root:min or low:dim7."""
    return f"{c.low}:dim7" if isinstance(c, triads.Diminished) else triad_item(c)


def check_octatonic():
    """Lean's `dimRegionOf`, `cycleNotes .P .R`, `octaFaces`, `edge` and `far` against triads.dim_region_of,
    octatonic, square_faces, edge and far on the 24 triads."""
    rows, diffs = read("octatonic.tsv"), []
    for root, major, *lean in rows:
        t = triads.Triad(pc(int(root)), major == "true")
        eight = triads.octatonic(t)
        py = [str(triads.dim_region_of(t).low), ",".join(map(str, eight)), ",".join(map(octa_item, triads.square_faces(t))),
              ",".join(f"{x}-{y}" for x in eight for y in eight if triads.edge(x, y, t)), triad_item(triads.far(t))]
        if lean != py:
            diffs.append(f"{triad_name(t)}: Lean {lean}, Python {py}")
    return report("octatonic", len(rows), diffs, 24)


def check_dim_ring():
    """Lean's `dimRing` and `dimRegion` against triads.dim_ring and dim_region, in the ring's order from C°7."""
    rows = read("dimring.tsv")
    py = [[str(d.low), ",".join(map(triad_item, triads.dim_region(d))), ",".join(map(triad_item, c))] for d, c in triads.dim_ring()]
    diffs = [f"Lean {r}, Python {p}" for r, p in zip(rows, py, strict=False) if r != p]
    if len(rows) != len(py):
        diffs.append(f"{len(py)} chords in Python's ring, {len(rows)} in Lean's")
    return report("dimring", len(rows), diffs, 3)


def check_octa():
    """Lean's `octaSteps` and `octaPath` against triads.octa_steps and octa_path on the 729 pairs of the 27 chords."""
    rows, diffs = read("octa.tsv"), []
    items = {octa_item(c): c for c in triads.OCTA}
    for a, b, steps, way in rows:
        x, y = items[a], items[b]
        py = [str(triads.octa_steps(x, y)), ",".join(map(octa_item, triads.octa_path(x, y)))]
        if [steps, way] != py:
            diffs.append(f"{a} to {b}: Lean {[steps, way]}, Python {py}")
    return report("octa", len(rows), diffs, 27 * 27)


def check_move_names():
    """Lean's `moveName` against triads.move_between on the 576 pairs of triads."""
    rows, diffs = read("movenames.tsv"), []
    for a_root, a_major, b_root, b_major, lean in rows:
        a = triads.Triad(pc(int(a_root)), a_major == "true")
        b = triads.Triad(pc(int(b_root)), b_major == "true")
        if lean != triads.move_between(a, b):
            diffs.append(f"{triad_name(a)} to {triad_name(b)}: Lean {lean}, Python {triads.move_between(a, b)}")
    return report("movenames", len(rows), diffs, 24 * 24)


def check_change():
    """Lean's `common`, `halfSteps`, `largestStep`, `flipSteps` and `changeName` against triads.held, half_steps,
    largest_step, flips and change_name on the 576 pairs of triads."""
    rows, diffs = read("change.tsv"), []
    for a_root, a_major, b_root, b_major, *lean in rows:
        a = triads.Triad(pc(int(a_root)), a_major == "true")
        b = triads.Triad(pc(int(b_root)), b_major == "true")
        py = [str(len(triads.held(a, b))), str(triads.half_steps(a, b)), str(triads.largest_step(a, b)),
              str(triads.flips(a, b)), triads.change_name(a, b)]
        if lean != py:
            diffs.append(f"{triad_name(a)} to {triad_name(b)}: Lean {lean}, Python {py}")
    return report("change", len(rows), diffs, 24 * 24)


def check_fifth_steps():
    """Lean's `FifthSteps.fifthSteps` and `fifthPath` against triads.steps_with_fifths and fifth_path on the 576 pairs
    of triads (a way written `name:root:major`, "," between)."""
    rows, diffs = read("fifthsteps.tsv"), []
    for a_root, a_major, b_root, b_major, *lean in rows:
        a = triads.Triad(pc(int(a_root)), a_major == "true")
        b = triads.Triad(pc(int(b_root)), b_major == "true")
        way = ",".join(f"{n}:{u.root}:{str(u.major).lower()}" for n, u in triads.fifth_path(a, b))
        py = [str(triads.steps_with_fifths(a, b)), way]
        if lean + [""] * (2 - len(lean)) != py:
            diffs.append(f"{triad_name(a)} to {triad_name(b)}: Lean {lean}, Python {py}")
    return report("fifthsteps", len(rows), diffs, 24 * 24)


def shaped_text(c):
    """A chord of a shape as the shape tables write it: root:shape."""
    return f"{c.root}:{c.shape}"


def pad_text(p):
    return f"{p[0]}:{p[1]}"


TRIAD_SHAPE = {"maj": "", "min": "m", "dim": "dim", "aug": "aug"}


def check_shapes():
    """Lean's `tonesOf`, `footprint`, `triangles`, `lines`, `ringed`, `twin`, `sameNotes` and `triadsIn` against
    shapes.tones, footprint, triangles, lines, ringed, twin, same_notes and triads_in, shape by shape in order."""
    rows, diffs = read("shapes.tsv"), []
    for i, row in enumerate(rows):
        s = shapes.SHAPES[i] if i < len(shapes.SHAPES) else None
        if s is None:
            diffs.append(f"Lean has more shapes: {row}")
            continue
        c = shapes.Chord(pc(0), s)
        py = [s, ",".join(map(str, shapes.tones(s))), ",".join(map(pad_text, shapes.footprint(s))),
              ",".join(f"{pad_text(t.at)}:{str(t.triad.major).lower()}" for t in shapes.triangles(s)),
              ",".join(f"{pad_text(p)}-{pad_text(q)}" for p, q in shapes.lines(s)),
              ",".join(map(pad_text, shapes.ringed(s))), "-" if shapes.twin(s) is None else shapes.twin(s),
              ",".join(map(shaped_text, shapes.same_notes(c))),
              ",".join(f"{r}:{TRIAD_SHAPE[k]}" for r, k in shapes.triads_in(c))]
        if row != py:
            diffs.append(f"{s or 'major'}: Lean {row}, Python {py}")
    if len(rows) != len(shapes.SHAPES):
        diffs.append(f"{len(shapes.SHAPES)} shapes in Python, {len(rows)} in Lean")
    return report("shapes", len(rows), diffs, len(shapes.SHAPES))


def check_shape_change():
    """Lean's `sevenths`, `kept`, `stepsApart` and `largestApart` against shapes.SEVENTHS, the notes kept,
    triads.steps_apart and largest_apart on the 5,625 pairs, in order."""
    rows, diffs = read("shapechange.tsv"), []
    want = [(a, b) for a in shapes.SEVENTHS for b in shapes.SEVENTHS]
    for row, (a, b) in zip(rows, want):
        xs, ys = shapes.notes(a), shapes.notes(b)
        py = [shaped_text(a), shaped_text(b), str(len([x for x in xs if x in ys])),
              str(triads.steps_apart(xs, ys)), str(triads.largest_apart(xs, ys))]
        if row != py:
            diffs.append(f"Lean {row}, Python {py}")
    return report("shapechange", min(len(rows), len(want)), diffs, len(shapes.SEVENTHS) ** 2)


def check_shape_triads():
    """Lean's `added` and the flips' unions named among `four` against shapes.added and flip_union on the 24 triads."""
    rows, diffs = read("shapetriads.tsv"), []
    for root, major, adds, *unions in rows:
        t = triads.Triad(pc(int(root)), major == "true")
        py = [",".join(f"{x}/{shaped_text(c)}" for x, c in shapes.added(t)),
              *("-" if (c := shapes.flip_union(t, f)[1]) is None else shaped_text(c) for f in ("L", "R", "P"))]
        if [adds, *unions] != py:
            diffs.append(f"{triad_name(t)}: Lean {[adds, *unions]}, Python {py}")
    return report("shapetriads", len(rows), diffs, 24)


def check_mode_sevenths():
    """Lean's `modeSevenths` against shapes.sevenths on the 7 modes, by brightness."""
    rows, diffs = read("modesevenths.tsv"), []
    for brightness, chords in rows:
        mode = modes.BRIGHTNESS[int(brightness)]
        py = ",".join(f"{d}:{s}" for d, s in shapes.sevenths(mode))
        if chords != py:
            diffs.append(f"{mode}: Lean {chords}, Python {py}")
    return report("modesevenths", len(rows), diffs, len(modes.BRIGHTNESS))


def check_guide_tones():
    """Lean's `guideTones` against shapes.guide_tones on every shape on every root."""
    rows, diffs = read("guidetones.tsv"), []
    for chord, tones in rows:
        root, shape = chord.split(":", 1)
        py = ",".join(str(int(x)) for x in shapes.guide_tones(shapes.Chord(pc(int(root)), shape)))
        if tones != py:
            diffs.append(f"{chord}: Lean {tones}, Python {py}")
    return report("guidetones", len(rows), diffs, len(shapes.SHAPES) * 12)


def check_coltrane():
    """Lean's `coltraneCycle` against shapes.coltrane_cycle on every home note."""
    rows, diffs = read("coltrane.tsv"), []
    for home, lean in rows:
        py = " ".join(f"{int(c.root)}:{c.shape}" for c in shapes.coltrane_cycle(pc(int(home))))
        if lean != py:
            diffs.append(f"{home}: Lean {lean}, Python {py}")
    return report("coltrane", len(rows), diffs, 12)


def check_upper():
    """Lean's `upperTensions` against shapes.upper_structures over the dominant seventh on every root."""
    rows, diffs = read("upper.tsv"), []
    py = {(str(r), u.label): (f"{int(u.triad.root)}:{u.triad.shape}", ",".join(str(int(x)) for x in u.tensions))
          for r in range(12) for u in shapes.upper_structures(pc(r))}
    for root, label, triad, tones in rows:
        if py.get((root, label)) != (triad, tones):
            diffs.append(f"{label} over {root}: Lean {triad} {tones}, Python {py.get((root, label))}")
    return report("upper", len(rows), diffs, 12 * len(shapes.UPPER_STRUCTURES))


def check_gollin():
    """Lean's Gollin lattice (`gollinNote`, `gollinChord`) and `seventhFlips` against shapes.gollin_note, gollin_chord
    and seventh_flips: every first corner of the block from every note, every 7 and ø7 on every root."""
    rows, diffs = read("gollin.tsv"), []
    item = lambda c: f"{int(c.root)}:{c.shape}"  # noqa: E731
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    py = {("cell", str(o), ",".join(map(str, q))): (str(int(shapes.gollin_note(q, pc(o)))),
                                                   item(shapes.gollin_chord(q, False, pc(o))), item(shapes.gollin_chord(q, True, pc(o))))
          for o in range(12) for q in corners}
    for s in shapes.GOLLIN_SHAPES:
        for r in range(12):
            c = shapes.Chord(pc(r), s)
            py[("flips", item(c))] = (",".join(f"{item(f.chord)}:{len(f.kept)}" for f in shapes.seventh_flips(c) or []),)
    seen = set()
    for row in rows:
        key = tuple(row[:3]) if row[0] == "cell" else tuple(row[:2])
        got = tuple(row[3:]) if row[0] == "cell" else (row[2] if len(row) > 2 else "",)
        seen.add(key)
        if py.get(key) != got:
            diffs.append(f"{' '.join(key)}: Lean {got}, Python {py.get(key)}")
    diffs += [f"{' '.join(k)}: not in Lean's table" for k in py if k not in seen]
    return report("gollin", len(rows), diffs, len(py))


def check_tensions():
    """Lean's `tensions` against shapes.key_tensions in the mode on C, every shape on every root in the 7 modes."""
    rows, diffs = read("tensions.tsv"), []
    for chord, brightness, tones in rows:
        root, shape = chord.split(":", 1)
        ts = shapes.key_tensions(shapes.Chord(pc(int(root)), shape), pc(0), modes.BRIGHTNESS[int(brightness)])
        py = "none" if ts is None else ",".join(f"{int(t.note)}:{'true' if t.avoid else 'false'}" for t in ts)
        if tones != py:
            diffs.append(f"{chord} in {modes.BRIGHTNESS[int(brightness)]}: Lean {tones}, Python {py}")
    return report("tensions", len(rows), diffs, len(shapes.SHAPES) * 12 * len(modes.BRIGHTNESS))


def check_blues():
    """Lean's `bluesForms`, `bluesBars` and `blueNotes` against shapes.BLUES_FORMS, blues_bars and blue_notes: every form
    on every home note, both blues scales on every home note over every shape on every root."""
    rows, diffs = read("blues.tsv"), []
    item = lambda c: f"{int(c.root)}:{c.shape}"  # noqa: E731
    py = {("form", f.name, str(t)): " | ".join(" ".join(item(c) for c in bar) for bar in shapes.blues_bars(f, pc(t)))
          for f in shapes.BLUES_FORMS for t in range(12)}
    for n in shapes.BLUES_SCALES:
        for t in range(12):
            for s in shapes.SHAPES:
                for r in range(12):
                    c = shapes.Chord(pc(r), s)
                    py[("notes", n, str(t), item(c))] = ",".join(f"{int(b.note)}:{b.role}" for b in shapes.blue_notes(c, pc(t), n))
    seen = set()
    for row in rows:
        key, got = (tuple(row[:3]), row[3]) if row[0] == "form" else (tuple(row[:4]), row[4])
        seen.add(key)
        if py.get(key) != got:
            diffs.append(f"{' '.join(key)}: Lean {got}, Python {py.get(key)}")
    diffs += [f"{' '.join(k)}: not in Lean's table" for k in py if k not in seen]
    return report("blues", len(rows), diffs, len(py))


def check_bands():
    """Lean's `Pads.bands` against pads.bands on the eight settings, in pads.SETTINGS' order."""
    rows, diffs = read("bands.tsv"), []
    for i, row in enumerate(rows):
        name = list(pads.SETTINGS)[i] if i < len(pads.SETTINGS) else None
        py = ["none"] if name is None else [*map(str, (*pads.SETTINGS[name].steps, pads.SETTINGS[name].turns)),
                                             *(f"{step}:{n}" for step, n in pads.bands(name))]
        if row != py:
            diffs.append(f"setting {name}: Lean {row}, Python {py}")
    if len(rows) != len(pads.SETTINGS):
        diffs.append(f"{len(pads.SETTINGS)} settings in Python, {len(rows)} in Lean")
    return report("bands", len(rows), diffs, len(pads.SETTINGS))


def check_minor_forms():
    """Lean's minor forms against moves.MINOR_FORMS, row by row and in order."""
    rows, diffs = read("minorforms.tsv"), []
    for i, (place, *lean) in enumerate(rows):
        m = moves.MINOR_FORMS[i] if i < len(moves.MINOR_FORMS) else None
        py = ["none"] if m is None else [
            m.id, m.group, m.name, m.jp, m.say, str(m.exact).lower(), ",".join(f"{p.junction}:{p.start}:{p.end}" for p in m.points),
            *(move_chords_text(m.at(level)) for level in moves.LEVELS)]
        if place != str(i) or lean != py:
            diffs.append(f"minor form {place}: Lean {lean}, Python {py}")
    if len(rows) != len(moves.MINOR_FORMS):
        diffs.append(f"{len(moves.MINOR_FORMS)} minor forms in Python, {len(rows)} in Lean")
    return report("minorforms", len(rows), diffs, len(moves.MINOR_FORMS))


def check_moves_minor():
    """Lean's `findKey true` and `findMinor` against moves.find with the key minor (all, and the MinorFound among
    them) on the drawn lists, each read in another key (row k with the home k mod 12)."""
    rows, diffs = read("movesminor.tsv"), []
    for k, (given, lean, lean_minor) in enumerate(rows):
        home = pc(k)
        chords_ = []
        for c in given.split():
            root, tones, bass = c.split(":")
            chords_.append((pc(home + int(root)), tuple(Interval(int(x)) for x in tones.split(",")), pc(home + int(bass))))
        found = moves.find(chords_, home, minor=True)
        py = [found_text(found), found_text([f for f in found if isinstance(f, moves.MinorFound)])]
        if [lean, lean_minor] != py:
            diffs.append(f"{given} (home {home}): Lean {lean} | {lean_minor}, Python {py[0]} | {py[1]}")
    return report("movesminor", len(rows), diffs, 2000)


def check_moves_drawn(name="movesdrawn"):
    """Lean's `find` against moves.find on the drawn lists, each read in another key (row k with the home k mod 12,
    every chord moved with it): the same moves must be found."""
    rows, diffs = read(f"{name}.tsv"), []
    for k, (given, lean) in enumerate(rows):
        home = pc(k)
        chords_ = []
        for c in given.split():
            root, tones, bass = c.split(":")
            chords_.append((pc(home + int(root)), tuple(Interval(int(x)) for x in tones.split(",")), pc(home + int(bass))))
        py = found_text(moves.find(chords_, home))
        if lean != py:
            diffs.append(f"{given} (home {home}): Lean {lean}, Python {py}")
    return report(name, len(rows), diffs, 2000)


def check_bass_runs():
    """Lean's `bassRuns` against moves.bass_runs on the drawn lists, each read in another key (row k with the home
    k mod 12, every chord moved with it): the same runs (first chord, chords, down), and each run's notes the basses
    of its chords once merged."""
    rows, diffs = read("bassruns.tsv"), []
    for k, (given, lean) in enumerate(rows):
        home = pc(k)
        chords_ = []
        for c in given.split():
            root, tones, bass = c.split(":")
            chords_.append((pc(home + int(root)), tuple(Interval(int(x)) for x in tones.split(",")), pc(home + int(bass))))
        runs = moves.bass_runs(chords_, home)
        py = " ".join(f"{r.start}:{r.length}:{str(r.down).lower()}" for r in runs)
        merged = [c for i, c in enumerate(given.split()) if i == 0 or c != given.split()[i - 1]]
        basses = [int(c.split(":")[2]) for c in merged]
        notes_ok = all(list(map(int, r.notes)) == basses[r.start:r.start + r.length] for r in runs)
        if lean != py or not notes_ok:
            diffs.append(f"{given} (home {home}): Lean {lean}, Python {py}" + ("" if notes_ok else ", notes not the basses"))
    return report("bassruns", len(rows), diffs, 2000)


def tendencies_text(found):
    """Tendency tones as the tables write them: kind:note:outcome:goes to (`-` for none), `;` between two."""
    return ";".join(f"{t.kind}:{t.note}:{t.outcome}:{'-' if t.to is None else t.to}" for t in found)


def check_tendencies():
    """Lean's `tendencies` against moves.tendencies on every pair of the qualities (the catalogue's and 7♯5, 7♭5, aug), every
    root move and two basses of the second chord, each row read in another key (row k with the home k mod 12)."""
    rows, diffs = read("tendencies.tsv"), []
    for k, (qa, d, qb, under, lean) in enumerate(rows):
        home = pc(k)
        a = moves._seen(home, (home, qa, None))
        root = pc(home + int(d))
        b = moves._seen(home, (root, qb, pc(root - int(under))))
        py = tendencies_text(moves.tendencies(a, b))
        if lean != py:
            diffs.append(f"{qa} → {qb} up {d}, bass {under} under (home {home}): Lean {lean}, Python {py}")
    qualities = len(moves.used_qualities() + ["aug", "7♯5", "7♭5"])
    return report("tendencies", len(rows), diffs, qualities * 12 * qualities * 2)


def check_tendency_junctions():
    """Lean's `tendenciesByJunction` against moves.tendencies_by_junction on the lists drawn for the reading rules, each
    read in another key (row k with the home k mod 12, every chord moved with it)."""
    rows, diffs = read("tendjunctions.tsv"), []
    for k, (given, lean) in enumerate(rows):
        home = pc(k)
        chords_ = []
        for c in given.split():
            root, tones, bass = c.split(":")
            chords_.append((pc(home + int(root)), tuple(Interval(int(x)) for x in tones.split(",")), pc(home + int(bass))))
        py = " | ".join(tendencies_text(ts) for ts in moves.tendencies_by_junction(chords_, home))
        if lean != py:
            diffs.append(f"{given} (home {home}): Lean {lean}, Python {py}")
    return report("tendjunctions", len(rows), diffs, 2000)


def applied_text(found):
    return ",".join("-" if a is None else a.kind for a in found)


def check_applied():
    """Lean's `applied` and `appliedLoop` against moves.applied_by_chord on two chords (every quality on the first root,
    a major chord on every root, every quality at each root move, the basses of rule 2), each row read in another key
    (row k with the home k mod 12, both chords moved with it)."""
    rows, diffs = read("applied.tsv"), []
    for k, (qa, ra, ba, d, qb, bb, lean, lean_loop) in enumerate(rows):
        home = pc(k)
        a_root = pc(home + int(ra))
        b_root = pc(a_root + int(d))
        cs = [(a_root, qa, pc(a_root + int(ba))), (b_root, qb, pc(b_root + int(bb)))]
        py = [applied_text(moves.applied_by_chord(cs, home)), applied_text(moves.applied_by_chord(cs, home, loop=True))]
        if [lean, lean_loop] != py:
            diffs.append(f"{qa} on {ra} bass +{ba} → {qb} up {d} bass +{bb} (home {home}): Lean {lean} / {lean_loop}, "
                         f"Python {py[0]} / {py[1]}")
    qualities = len(moves.used_qualities() + ["aug", "7♯5", "7♭5"])
    firsts = (qualities - 3) + 12 * 3 + 2 * 3  # a major chord on every root; maj, m7, m7♭5 on three basses
    return report("applied", len(rows), diffs, firsts * 12 * ((qualities - 3) + 3 * 3))


def check_applied_charts():
    """Lean's `applied` and `appliedLoop` against moves.applied_by_chord on the lists drawn for the reading rules and for
    applied chords, each read in another key (row k with the home k mod 12, every chord moved with it)."""
    rows, diffs = read("appliedcharts.tsv"), []
    for k, (given, lean, lean_loop) in enumerate(rows):
        home = pc(k)
        chords_ = []
        for c in given.split():
            root, tones, bass = c.split(":")
            chords_.append((pc(home + int(root)), tuple(Interval(int(x)) for x in tones.split(",")), pc(home + int(bass))))
        py = [applied_text(moves.applied_by_chord(chords_, home)), applied_text(moves.applied_by_chord(chords_, home, loop=True))]
        if [lean, lean_loop] != py:
            diffs.append(f"{given} (home {home}): Lean {lean} / {lean_loop}, Python {py[0]} / {py[1]}")
    return report("appliedcharts", len(rows), diffs, 4000)


def across_text(found):
    return ",".join("-" if a is None else f"{a.kind}:{a.to}" for a in found)


def check_across():
    """Lean's `appliedAcross`, `appliedAcrossLoop`, `appliedAcrossIn true` and `appliedAcrossLoopIn true` against
    moves.applied_across (as a line and a loop, the key major then minor) on the lists drawn for the reading rules, for
    applied chords, for a minor key and for chords applied across others, each read in another key (row k with the
    home k mod 12, every chord moved with it)."""
    rows, diffs = read("across.tsv"), []
    for k, (given, *lean) in enumerate(rows):
        home = pc(k)
        chords_ = []
        for c in given.split():
            root, tones, bass = c.split(":")
            chords_.append((pc(home + int(root)), tuple(Interval(int(x)) for x in tones.split(",")), pc(home + int(bass))))
        py = [across_text(moves.applied_across(chords_, home, loop, minor)) for minor in (False, True)
              for loop in (False, True)]
        if lean != py:
            diffs.append(f"{given} (home {home}): Lean {' / '.join(lean)}, Python {' / '.join(py)}")
    return report("across", len(rows), diffs, 8000)


def check_applied_minor():
    """Lean's `appliedIn true` and `appliedLoopIn true` against moves.applied_by_chord with the key told minor on the
    lists drawn for a minor key, each read in another key (row k with the home k mod 12, every chord moved with it)."""
    rows, diffs = read("appliedminor.tsv"), []
    for k, (given, lean, lean_loop) in enumerate(rows):
        home = pc(k)
        chords_ = []
        for c in given.split():
            root, tones, bass = c.split(":")
            chords_.append((pc(home + int(root)), tuple(Interval(int(x)) for x in tones.split(",")), pc(home + int(bass))))
        py = [applied_text(moves.applied_by_chord(chords_, home, minor=True)),
              applied_text(moves.applied_by_chord(chords_, home, loop=True, minor=True))]
        if [lean, lean_loop] != py:
            diffs.append(f"{given} (home {home}): Lean {lean} / {lean_loop}, Python {py[0]} / {py[1]}")
    return report("appliedminor", len(rows), diffs, 2000)


def variation_chart(text):
    """A chart as variations.tsv writes it (root:quality:bass, `-` for no bass) as moves.Chord."""
    out = []
    for c in text.split(" "):
        root, quality, bass = c.split(":")
        out.append(moves.Chord(Interval(int(root)), quality, None if bass == "-" else Interval(int(bass))))
    return out


def variation_options_text(found):
    return "; ".join(f"{o.rule}@{o.at}:{move_chords_text(o.gives)}" for o in found)


def check_variations():
    """Lean's `varOptions` against variations.options on two chords (every quality on every root, the major, m7 and 7
    chords over their third, then eight qualities at each root move), in a major key as a line and a minor key as a
    loop."""
    rows, diffs = read("variations.tsv"), []
    for given, lean, lean_minor in rows:
        chart = variation_chart(given)
        py = [variation_options_text(variations.options(chart)),
              variation_options_text(variations.options(chart, home_minor=True, loop=True))]
        if [lean, lean_minor] != py:
            diffs.append(f"{given}: Lean {lean} / {lean_minor}, Python {py[0]} / {py[1]}")
    firsts = len(moves.used_qualities() + ["aug", "7♯5", "7♭5"]) * 12 + 3 * 12
    return report("variations", len(rows), diffs, firsts * 12 * 8)


def check_ladder():
    """Lean's `ladder` against variations.ladder: each rung's chart and the places added or changed, with the key and
    the loop each row says."""
    rows, diffs = read("ladder.tsv"), []
    for given, minor, loop, lean in rows:
        rungs = variations.ladder(variation_chart(given), home_minor=minor == "true", loop=loop == "true")
        py = " | ".join(f"{move_chords_text(r.chart)}/{','.join(map(str, r.changed))}" for r in rungs)
        if lean != py:
            diffs.append(f"{given} (minor {minor}, loop {loop}): Lean {lean}, Python {py}")
    return report("ladder", len(rows), diffs, 2000 + 36 * 36 * 4)


def check_variation_charts():
    """Lean's `varOptions` and `varApply` against variations.options and apply on the drawn charts, with the key and
    the loop each row says: the same options, and each gives the same chart and changes the same places."""
    rows, diffs = read("variationcharts.tsv"), []
    for given, minor, loop, lean, lean_applied in rows:
        chart = variation_chart(given)
        found = variations.options(chart, home_minor=minor == "true", loop=loop == "true")
        applied = " | ".join(f"{move_chords_text(v.chart)}/{','.join(map(str, v.changed))}"
                             for v in (variations.apply(chart, o) for o in found))
        py = [variation_options_text(found), applied]
        if [lean, lean_applied] != py:
            diffs.append(f"{given} (minor {minor}, loop {loop}): Lean {lean} | {lean_applied}, Python {py[0]} | {py[1]}")
    return report("variationcharts", len(rows), diffs, 2000)


def segments_text(segs):
    return " ".join(f"{r}:{start}:{beats}" for r, start, beats in segs)


def answer_repeating(given):
    segs = loop_shape.segments(beats_of(given))
    return [str(loop_shape.repeating(segs)).lower(), str(loop_shape.repeating(segs, [4, 2, 3])).lower()]


def statements(lake):
    """What the spec states, from Lean: {(kind, name): [axioms, statement or type, ...]}, in the files' order.
    Kept in OUT; read from there when Lean is not run (SPEC_TABLES)."""
    if BUILT or lake is None:
        said = (OUT / STATEMENTS_OUT).read_text(encoding="utf-8")
    else:
        run = subprocess.run([lake, "env", "lean", "Statements.lean"], cwd=PROJECT, capture_output=True, text=True,
                             encoding="utf-8")
        if run.returncode:
            raise RuntimeError("FAIL Statements.lean\n" + (run.stdout + run.stderr)[-3000:])
        said = run.stdout
        (OUT / STATEMENTS_OUT).write_text(said, encoding="utf-8", newline="\n")
    return {tuple(fields[:2]): fields[2:] for fields in (line.split("\t") for line in said.splitlines() if line)}


def spec_digest(lake):
    """SHA-256 of the Lean executable path and spec/lean source files (excluding .lake/ and statements.tsv)."""
    h = hashlib.sha256(str(lake).encode("utf-8"))
    for root, dirs, fns in os.walk(PROJECT):
        dirs[:] = sorted(d for d in dirs if d != ".lake")
        for fn in sorted(fns):
            p = Path(root, fn)
            rel = p.relative_to(PROJECT).as_posix()
            if rel == STATED.name:
                continue
            h.update(rel.encode("utf-8") + b"\0" + p.read_bytes())
    return h.hexdigest()


LIST_ROWS, BEAT_ROWS = 69904 + 4000, 9841 + 4000  # every small input, then the drawn ones (spec/lean/Tables.lean)


def check_lists_slots():
    return check_lists("slots", answer_slots, LIST_ROWS)


def answer_cycle(given):
    return [chords_text(loop_shape.cycle(chords_of(given)))]


def check_lists_cycle():
    return check_lists("cycle", answer_cycle, LIST_ROWS)


def check_lists_shape():
    return check_lists("shape", answer_shape, LIST_ROWS)


def answer_segments(given):
    return [segments_text(loop_shape.segments(beats_of(given))),
            segments_text(loop_shape.segments(beats_of(given), 5))]


def check_lists_segments():
    return check_lists("segments", answer_segments, BEAT_ROWS)


def check_lists_repeating():
    return check_lists("repeating", answer_repeating, BEAT_ROWS)


def check_lists_held():
    return check_lists("held", answer_held, 1 + LIST_ROWS)


def check_moves_read():
    return check_moves_drawn("movesread")


TABLE_CHECKS = (
    "check_strong", "check_roles", "check_loops", "check_orders", "check_flips",
    "check_cycles", "check_cycle_split", "check_kept", "check_modes", "check_readings",
    "check_lists_slots", "check_lists_cycle", "check_lists_shape", "check_lists_segments",
    "check_lists_repeating", "check_lists_held",
    "check_triads", "check_keys", "check_shown", "check_degrees", "check_letters", "check_spelling",
    "check_other_spelling",
    "check_pads", "check_nearest", "check_window", "check_room", "check_strips", "check_comes_back", "check_best",
    "check_symmetric", "check_scale_triads",
    "check_moves", "check_qualities", "check_families", "check_move_roots", "check_moves_found",
    "check_moves_drawn", "check_moves_read",
    "check_minor_forms", "check_moves_minor", "check_bass_runs",
    "check_tendencies", "check_tendency_junctions",
    "check_applied", "check_applied_charts", "check_applied_minor", "check_across",
    "check_variations", "check_variation_charts", "check_ladder",
    "check_positions", "check_shuttles",
    "check_more", "check_half_steps", "check_regions", "check_ring", "check_dance", "check_walks",
    "check_tours", "check_utt",
    "check_mediants", "check_rprime", "check_sharing", "check_pole", "check_near", "check_move_names",
    "check_change", "check_fifth_steps", "check_bands",
    "check_torus", "check_octave_regions", "check_octatonic", "check_dim_ring", "check_octa",
    "check_mirror", "check_mirror_modes", "check_mirror_flips",
    "check_mirror_readings", "check_borrowing", "check_slides",
    "check_chain", "check_mode_chain", "check_mixture",
    "check_line", "check_line_sets", "check_line_reading", "check_section_pairs", "check_pentatonic", "check_keynear",
    "check_wait_dep", "check_wait_pile", "check_wait_ring", "check_wait_names",
    "check_shapes", "check_shape_change", "check_shape_triads", "check_mode_sevenths",
    "check_guide_tones", "check_tensions", "check_coltrane", "check_upper", "check_gollin", "check_blues",
)
# Heaviest tables first so workers stay balanced
HEAVY_TABLES = (
    "check_readings", "check_lists_slots", "check_lists_cycle", "check_lists_shape", "check_lists_held",
    "check_applied", "check_variation_charts", "check_variations", "check_applied_charts", "check_across",
    "check_loops", "check_orders", "check_octave_regions", "check_mixture", "check_line_reading",
    "check_degrees", "check_scale_triads", "check_lists_segments", "check_lists_repeating",
)


def _run_table(name):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        failed = globals()[name]()
    return buf.getvalue(), failed


def check_statements(now, accept):
    """Compare with the committed list (or rewrite it), and refuse any axiom but the standard three.
    Returns the number of failing checks (0, 1 or 2)."""
    theorems = sum(kind == "theorem" for kind, _ in now)
    if accept:
        STATED.write_text("".join("\t".join([*key, *rest]) + "\n" for key, rest in now.items()), encoding="utf-8", newline="\n")
    lines = STATED.read_text(encoding="utf-8").splitlines() if STATED.exists() else []
    committed = {tuple(fields[:2]): fields[2:] for fields in (line.split("\t") for line in lines if line)}
    diffs = []
    for key in dict.fromkeys([*committed, *now]):
        before, after = committed.get(key), now.get(key)
        if before != after:
            what = "new" if before is None else "gone" if after is None else \
                "axioms changed" if before[1:] == after[1:] else "body changed" if before[:2] == after[:2] else "statement changed"
            diffs.append(f"{' '.join(key)}: {what}" + ("" if what in ("new", "gone", "body changed") else
                                                      f"\n       was  {before}\n       now  {after}"))
    print(f"{'FAIL' if diffs else 'ok  '} statements {theorems} theorems, {len(now) - theorems} definitions and types: "
          + (f"{len(diffs)} differ from spec/lean/statements.tsv (--accept once each is meant)" if diffs else
             "as committed" if not accept else "written to spec/lean/statements.tsv"))
    for d in diffs[:4 * SHOWN]:
        print(f"     {d}")
    extra = {" ".join(key): sorted(set(filter(None, rest[0].split(", "))) - STANDARD_AXIOMS) for key, rest in now.items()}
    extra = {name: axioms for name, axioms in extra.items() if axioms}
    print(f"{'FAIL' if extra else 'ok  '} axioms     " + (f"{len(extra)} rest on more than Lean's standard three" if extra else
                                                        "nothing rests on more than propext, Classical.choice, Quot.sound"))
    for name, axioms in list(extra.items())[:4 * SHOWN]:
        print(f"     {name}: {', '.join(axioms)}")
    return bool(diffs) + bool(extra)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--accept", action="store_true", help="write what the spec states now to spec/lean/statements.tsv")
    ap.add_argument("--fresh", action="store_true", help="rebuild Lean tables even when spec/lean is unchanged")
    args = ap.parse_args()
    digest_file = OUT / ".spec_digest"
    cur_digest = None
    stmt_pool = None
    stmt_future = None
    if BUILT:
        lake = None
        print(f"lake build, tables and statements: as written before in {OUT} (SPEC_TABLES)")
    else:
        lake = find_lake()
        if lake is None:
            print("Lean is not installed (no lake on PATH, in elan's folder or in the winget folder): the spec is not checked")
            sys.exit(0)
        cur_digest = spec_digest(lake)
        if (not args.fresh and digest_file.exists() and digest_file.read_text(encoding="utf-8").strip() == cur_digest
                and (OUT / STATEMENTS_OUT).exists() and (OUT / "readings.tsv").exists()
                and (OUT / "variationcharts.tsv").exists()):
            lake = None
            print(f"lake build, tables and statements: cached in {OUT} (spec/lean unchanged; --fresh to rebuild)")
        else:
            t = time.perf_counter()
            build = subprocess.run([lake, "build"], cwd=PROJECT, capture_output=True, text=True, encoding="utf-8")
            if build.returncode:
                print("FAIL lake build\n" + (build.stdout + build.stderr)[-3000:])
                sys.exit(1)
            print(f"ok   lake build: every proof given checks ({time.perf_counter() - t:.1f} s)")
            exe = PROJECT / ".lake" / "build" / "bin" / ("tables.exe" if os.name == "nt" else "tables")
            t = time.perf_counter()
            subprocess.run([str(exe), str(OUT)], check=True)
            print(f"tables: {time.perf_counter() - t:.2f} s, in {OUT}")
            stmt_pool = ThreadPoolExecutor(max_workers=1)
            stmt_future = stmt_pool.submit(statements, lake)

    def _mp_context():
        return multiprocessing.get_context("forkserver" if "forkserver" in multiprocessing.get_all_start_methods() else "spawn")

    jobs = int(os.environ.get("HEARSIGHT_JOBS") or min(8, os.cpu_count() or 1))
    order = sorted(TABLE_CHECKS, key=lambda n: HEAVY_TABLES.index(n) if n in HEAVY_TABLES else len(HEAVY_TABLES))
    with ProcessPoolExecutor(max_workers=max(1, min(jobs, len(TABLE_CHECKS))),
                             mp_context=_mp_context()) as pool:
        waiting = {name: pool.submit(_run_table, name) for name in order}
        fails = 0
        for name in TABLE_CHECKS:
            out_text, failed = waiting[name].result()
            print(out_text, end="")
            fails += failed
    if stmt_future is not None:
        try:
            now_statements = stmt_future.result()
        except RuntimeError as e:
            print(e)
            sys.exit(1)
        finally:
            stmt_pool.shutdown()
        if cur_digest is not None:
            digest_file.write_text(cur_digest + "\n", encoding="utf-8")
    else:
        now_statements = statements(lake)
    stated = check_statements(now_statements, args.accept)
    print(f"\n{104 - fails}/104 tables agree, {2 - stated}/2 checks of what is stated pass")
    sys.exit(fails + stated)


if __name__ == "__main__":
    main()
