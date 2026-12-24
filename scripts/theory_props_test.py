"""Property tests of the music theory helpers: rules that must hold for every input, not hand-picked cases.

Covers hearsight/loop_shape.py, modes.py, theory.py, scales.py, moves.py, harmony.py (chord names, on_bass, extensions,
best_chord on clean notes), reference.parse_name, and the pieces the live tools and scripts share (gm.py,
audio_window.py, analysis.feed_live, midi_out.py, models/band/worker_pipe.py):

  loop shape  strong root moves: the same up and down, in every key, on the circle of fifths; weak
              moves are the thirds cycles (augmented triad, diminished 7th). Roles: as many signposts
              as destinations; what makes a loop balanced or subdued. Shape: kind unchanged by
              transposing, inverting, reading backwards, starting on another slot or chord; the
              whole shape unchanged by stretching every length or playing the loop twice; slots; a
              stretch of no chord is the chord before it; describe's numerals change its tail only, which
              says where the loop arrives or that it keeps moving.
  positions   Tagg's positions (loop_shape.positions) on every cycle of 1 to 5 chords over five roots and of 6
              over four, each root as home: one entry per chord; home exactly on the home root; the chord after
              a home chord outgoing, the one before incoming; every chord placed exactly when home is in the
              loop; the same read from another chord, in every key, with a chord held one entry longer;
              backwards, outgoing and incoming swap and a chord medial alone stays so; the line names each
              chord once, a shuttle for two chords. shuttle: the other chord as home, the same in every key.
              Four roots in another order: their 24 orders are three loops, each loop's name comes
              from the strong moves in its two pairings of neighbours, and four different roots
              fall in eight cases.
  modes       the formula's seven modes are the scale table's, with three major, three minor and one
              diminished chord; a key's chords (a minor key's two more, holding the leading tone); root
              moves counted in scale steps; a loop read from a home chord
              (hearsight/modes.py) reads the same in another key and from each of its chords, pins
              the mode exactly when it holds the tritone, and arrives on the home chord when it
              comes in strongly and leaves weakly; the counts of loops in a scale. A window along the chain of a
              generator on clocks of 5 to 31 notes changes one note a step; two modes differ in as many notes as
              steps of brightness; the characteristic note and its chords; the relative modes; a loop read as a
              mode or a mixture (modes.mixture) holds most in its mode, borrows from the nearest, reads the same
              in another key and from another chord, its counts turned round in the mirror.
  theory      degrees, numerals, `outside` and `note_role` read the same in every key; a numeral is
              lower case exactly for a chord with a minor 3rd (Am, Bdim) and no major 3rd. With every set
              of notes as the scale: a seven-note scale's notes, rising, are the degrees 1 to 7, each with
              as many signs as it lies from the major scale's note of its step; in a scale of another size
              the note half an octave up is ♭5 with the perfect 4th and ♯4 without; every other note keeps
              its plain name; the numeral is the degree in Roman figures, the same in every key. The chords
              a scale lists (scale_triads), every set holding the tonic: only triads it holds, each once,
              the same in every key, closed under the moves that keep the scale (only the octave for a
              seven-note scale); the whole-tone and diminished scales list every triad they hold.
  harmony     theory.kind follows the 3rd and 5th, and chord_kind agrees with it except where it has no say
              on the key (aug, and 5 or a bass alone: no 2nd, 3rd or 4th); on_bass keeps the notes
              and is stable; extend and extensions_of agree; every chord name reads back with
              reference.parse_name (root and bass) and with hearsight/chordname.py (its quality and
              colour tones, with or without a "?"); a note name reads back (pitch.note) and so does a
              chord model's label (chordname.read_label: root, quality, notes, bass degree);
              best_chord finds C, Am, G7... from exactly their notes.
  scales      sizes and tonics; no altered notes in major and natural minor; the spelling KeyTracker
              shows: 12 different names, each naming its own note, seven letters for seven notes. The scale
              shown (scales.shown, every scale on every tonic in a minor and a major key): with its added
              notes it holds every note chosen and adds none that was not; a minor key's family is shown as
              the natural minor's seven; the same in every key; other scales and a major key's as they are;
              an added note is the leading tone (11) or the raised 6th (9); the chords listed with it
              (modes.key_triads) are a minor key's nine with the leading tone added, the mode's seven without.
  moves     the catalogue of chord moves (hearsight/moves.py): every point holds at the three levels; every
              move is found in its own chords in all 12 keys; the families exclude one another (on every set of
              notes) and every quality has one, the same read from a chord name by chordname; on seeded lists of
              the catalogue's chords: the order of the moves found, a chord repeated finds the same moves, the
              same in every key, the junctions' labels, and the names `spelled` gives in each key find the same
              moves (`find_names`); an unreadable name breaks the chain; the three rules of reading a chart (what
              each reads on the notes, for every root; exactly where each fires; a chart with no chord held keeps
              each move to its own length; made-up charts where each must and must not fire, READING_CHARTS); the
              bass steps down found where the bass steps down and goes elsewhere, the walk over it where it goes
              on to vi, neither where the bass does not step down (STEP_CHARTS); every junction no move covers,
              and no other, says what moves (plain_by_junction, PLAIN_CHARTS and the seeded lists); bass runs
              (bass_runs): every junction of a run steps its way, runs are maximal, three chords or more, share no
              junction and hold the chords' basses, on seeded lists and lists whose basses step (in two keys), the
              run's words exactly at the junctions inside a run that no move covers, after the words without them;
              made-up charts where a run must be found and where not (BASS_CHARTS); tendency tones (tendencies):
              every point of the catalogue that starts on one resolves to its end (but Major turns minor's leading
              note, taken down), each outcome by its kind's steps written apart, the kinds of every set of
              intervals, the junctions lined up with by_junction's, the same in every key, nothing for notes not
              known, made-up charts (TENDENCY_CHARTS); applied chords (applied_by_chord): ten shapes before
              chords of five qualities, nested two deep, in 12 keys, the lists lined up with by_junction's,
              each applied to the next chord, the same in every key, the chords from any chord on read as
              alone, a final ii-V read as a loop, maj7 chords a fourth apart none, made-up charts
              (APPLIED_CHARTS), 7♭5 read, the words naming no move; read across (applied_across): the one
              pass kept, every chord between a chord and its target applied to it, the last chord left, the
              same in every key, chords in front changing nothing, five shapes in 12 keys, no chord applied to
              itself in a loop, made-up charts (ACROSS_CHARTS), the minor home ending a chain, the words; a minor key
              (minor=True): the minor forms' points hold and are their major forms', each form is found in its
              own chords in the 12 keys at the three levels, the major reading kept whole beside the minor one
              and labelled only where no minor form covers a junction, minor=False the same as no key told, made-up
              charts in minor keys and the same chords read as major, a major chart read as minor by mistake
              (MINOR_CHARTS), and the guide's minor table named by `spelled`; the
              catalogue's JSON reads back (with the progressions' bass runs and the minor forms), and
              the chord moves guide (docs/moves.html) holds exactly that JSON (its `moves-table` block).
  guide       the data written into the theory guide's pages for its playable figures is the code's (in
              docs/loops.html, the numbers on the best layout in docs/change.html): the sample
              loops the page reads again when it loads, the counts of loops of four different chords (in a
              key and over all 24 chords, any loop or each chord sharing a note with the one before) found
              here, the different loops counted by Burnside's lemma and by listing. (The loop rule itself,
              its modes and note names, are hearsight/webui/theory.js's: scripts/theory_js_test.py.)
  pads        the two pad layouts (hearsight/pads.py) on a patch of 41 x 41 pads: each note is on the mirrored
              pad (a, -b) of the other layout, the pads on the major-third diagonal stay, and the Tonnetz
              layout's note is 7 times the Exquis layout's; the same pads read as roots make loops of the
              same kind; a chord shape has one pad per chord tone, each at that tone's exact pitch, and
              gives the chord's notes from every pad; three pads that all touch are a major or minor triad
              in the Tonnetz layout and never a triad in the Exquis one.
  device      the device's 61 pads (pads.WINDOW) numbered row by row; the turn of 60° (up-right to right,
              undone by the counter-turn, six of them none, distances kept); each setting seen as held is
              its layout; each setting's range and number of different notes (the tilted Tonnetz 70
              semitones, 61 notes, pad 0 lowest and pad 60 highest, rows of 1 to 11 to 1); from the
              layouts guide's home pad (the middle one) every root and chord it draws is on the device;
              with pad 0 left on C, every key has such a pad for its home note in the tilted Tonnetz, 7
              keys in 12 on the Exquis layout.
  room        the device's straight lines (6 pads in a row, 11 along each diagonal: pads.line, against a walk pad by
              pad); each setting's room along the player's right, up-right and up-left (pads.room) as measured by
              hand, a layout's steps there its own; best_layout.comes_back on clocks of 1 to 36 notes (that many steps
              come back, no fewer do); on the Tonnetz layout three pads up-right an octave up, four up-left one down.
  cycles      the cycles of two flips (hearsight/triads.py): twice as long as their root move takes to come back
              (best_layout.comes_back), 6, 8 and 24 chords, none twice, splitting the 24 triads into 4, 3 and 1; a
              cycle's notes the augmented or half-whole diminished scale on its roots (scales.symmetric_named), all 12
              for L and R, its chords the triads inside them; six in a row of the L and R cycle from a minor chord a
              major key's six; each setting's strips (pads.strips) as typed by hand; on the Tonnetz layout every row
              of triangles (pads.zigzag, pads.pitch) is the cycle triads.along names, round and round.
  tours       every triad once and home again (hearsight/triads.py): the 124 words of 24 flips that tour from C
              (triads.tours), 62 cycles each found both ways; 8 kinds up to start and direction (tour_kinds), the same
              from every triad; the guide's five words (TOURS) the ones that repeat sooner than every 24 flips
              (repeating_tours), each touring from every triad; a tour's stretch in one major key (key_stretch).
  utt         the moves as J. Hook's triples (hearsight/utt.py): each move's triple read from what it does to every
              triad (of_move), no mirror one; the product rule the composition of the actions, associative, with
              an inverse, tau adding up, on all 288 x 288 pairs; the closure of L and R the 24 with tau = 0, the
              triples commuting with every mirror; every word that tours the 24 triads, of any length (the 124
              tours from C cut at each length that repeats), multiplies to a schritt of order 24 / length, and the
              other way round fails (P P P P P R).
  augmented   three more flips and the augmented triads between the cycles (hearsight/triads.py): S, N and H their
              chains of P, L, R, undoing themselves, keeping 1, 1, 0 notes; half steps a distance on the 28 chords,
              at most 6; each region one note of its augmented triad moved a half step, the four holding the 24
              triads; R, S, N inside a region and P, L, H out; the ring as typed; the Cube Dance's lines the moves
              of one note by a half step, the fewest lines between two chords their half steps (a walk over them,
              against triads.path); the six orders of P, L, R round one note; the mediants' grades; on the Tonnetz
              layout an augmented triad's line and region; each setting's bands (pads.bands) as typed by hand.
              The name of a change of chord (triads.move_between): the letter of the one move leading there, the
              same both ways, else the two written from C; 24 names from each chord, the same in every key.
              Changing a chord (triads.voice_leading, flips, ranked): the voices that move add up to half_steps,
              every note of the first chord once, the kept ones still; the fewest flips found again by trying every
              word of flips of up to five letters; each measure's groups nearest first, the sizes the same from
              every chord.
              Chords of any shape (hearsight/shapes.py): from a chord of every three- and four-note shape on C to
              those shapes on every root, the voices that move (triads.voices) add up to steps_apart, every note
              of each chord in a voice or kept, each voice's step its notes' distance, and largest_apart no more
              than the largest voice; steps_apart and largest_apart the same transposed and mirrored, both ways
              round; the footprints hold the shape's notes, none smaller found on twice the pads searched; a
              mirror sends each chord of a shape to a chord of its twin; the 75 chords of four notes each set of
              notes once; ranked every other one once, nearest first; the neighbours one and two half steps away
              read again from every voice moved by hand.
  best       which layout is best (hearsight/best_layout.py): the notes under the hand depend only on the steps
              round the clock and are at most 670, reached by 16 pairs; steps of 21 to 60 semitones together leave at
              most 11 semitones in a row (the spec's lemma, checked far beyond it); complete range <= different notes
              <= 61, 61 only for (±5, ±6) and (±6, ±5); over the 841 layouts of |p| + |q| <= 20 the best of both
              measures are only (670, 53), the tilted Tonnetz family, and (522, 61); the 48 Tonnetz layouts within an
              octave have every small triangle a major or minor triad; the numbers the theory guide quotes are the code's.
  layouts     the data written into docs/layouts.html for its figures (the six neighbours, times seven, each
              chord quality's notes and shape in each layout, the progressions with their
              roots, numerals, pads and the loop model's reading, the device's pads as each layout is held,
              the home pad, the settings with their ranges, their room and their strips) is the code's, and its map holds every chord
              quality once.
  study       analyse answers songs too short to show a tempo (no notes, one note, two at once, 0.1 to
              3 s) with a tempo of 50-200 bpm; global_period stays within those lags at every length.
  shared      General MIDI (hearsight/gm.py): every program in one group; a reference's families are band
              mode's named finer but for choir and voice (52-54); the keys and bass programs; a track name
              without a voice or bass word keeps the program's family (reference.family). The played
              order of a tab and of a score (reference.gp_play_order, _xml_order) ends on every sequence
              of up to 4 bars of repeat-starts, repeat-ends and endings (and 20,000 drawn of 5 and 6),
              and is the order written on a few cases. AudioWindow:
              each block steps at most once, over the hops it crossed, the window then the last samples
              at that hop, `pending` under a hop. analysis.feed_live: 320-sample blocks in order, each
              block's notes at the engine's time after it. midi_out: the times add up to the ticks given,
              a saved file reads back. models/band/worker_pipe.py: a frame's bytes, and streams of frames
              and resets read back in order up to the end frame.

How: exhaustively where the inputs are finite (12 notes, the chord qualities, the 27 scales, all
12^4 loops of four one-beat roots; the transposition checks of `outside` and `note_role` try one
key per case, cycling through the 11), with Hypothesis where they are not (loops of 2 to 6 chords of
uneven lengths; derandomized, so every run tries the same examples), and on seeded samples for the
shared pieces' block lengths, MIDI messages and frames.

Each property prints one line: ok, FAIL (with the smallest failing input) or known. Defects already
found are listed in KNOWN with the exact inputs that fail: a property failing on exactly those prints
`known`; any other failing input is a FAIL; a known input that passes again is reported so the entry
can be removed. Exit code: the number of FAIL lines.

The groups of properties (SECTIONS) run side by side in processes, one per CPU at most 8 (HEARSIGHT_JOBS sets it),
and print in the run's order; the small functions they ask a million times are answered once (scripts/search_memo.py).

Limits: this checks that the theory helpers agree with themselves and with music's symmetries, not
that they are right on music (the evaluation scripts do that). The spelling rule is a convention:
"seven letters" is only expected where a spelling without C♭, F♭, E♯, B♯ or a double accidental
exists from the tonic's own name (scales.spell keeps the simpler name otherwise).

Usage:
  uv run scripts/theory_props_test.py
  uv run scripts/theory_props_test.py --block    also writes the guides' data as the code gives it to
                                                 out/loop_rule.json, to put into docs/loops.html (its
                                                 best_layouts into docs/change.html), and
                                                 out/pad_layouts.json, to put into docs/layouts.html
"""

import contextlib
import importlib.util
import io
import itertools
import json
import os
import random
import re
import sys
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mido
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
# Hypothesis keeps a cache even without its example database: in out/, not in a .hypothesis folder
os.environ.setdefault("HYPOTHESIS_STORAGE_DIRECTORY", str(ROOT / "out" / "hypothesis"))
from hypothesis import given, settings, strategies as st  # noqa: E402
from hearsight import (analysis, best_layout, chordname, gm, harmony, loop_shape as ls, midi_out, modes, moves,  # noqa: E402
                      pads, reference, scales, schemas, shapes, theory, triads, utt, variations, waiting)
from hearsight.audio_window import AudioWindow  # noqa: E402
from hearsight.harmony import CHORDS, EXTENDED, FLAT_MAJOR, FLAT_NAMES, MATCHED, SHARP_NAMES, Chord  # noqa: E402
from hearsight.pitch import (FIFTH, FLAT_FIFTH, TRIAD_QUALITY, Interval, PitchClass, between, chord_notes,  # noqa: E402
                            interval, is_minor, note, pc, reflect, up, upward)
from hearsight.reference import parse_name  # noqa: E402
import search_memo  # noqa: E402

search_memo.keep()   # the small functions asked a million times for a few thousand inputs, answered once (search_memo.py)

# models/band/worker_pipe.py by its path (band mode's folder is not on this path): standard library and numpy only
_spec = importlib.util.spec_from_file_location("worker_pipe", ROOT / "models" / "band" / "worker_pipe.py")
worker_pipe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(worker_pipe)

# property -> (the inputs that fail today, why). Remove an entry once its defect is fixed.
KNOWN: dict[str, tuple[set, str]] = {}

# The sets of four different roots (495) by the strong moves in their three pairings, smallest first:
# the counts written in docs/loops.html (section 3, "Four chords, three loops")
FOUR_ROOT_CASES = {(0, 0, 0): 3, (0, 0, 2): 18, (0, 1, 1): 108, (0, 1, 2): 108, (1, 1, 1): 24, (0, 2, 2): 54,
                   (1, 1, 2): 144, (1, 2, 2): 36}

QUALITIES = list(CHORDS) + [q for q in EXTENDED if q not in CHORDS]
TONES = {q: harmony.chord_tones(q) for q in QUALITIES}
SAMPLED = settings(derandomize=True, deadline=None, max_examples=400, database=None)
LOOP = st.lists(st.tuples(st.integers(0, 11), st.integers(1, 8)), min_size=2, max_size=6)
# the same with the last chord lengthened to a multiple of 4 beats, so that most of them have a shape
FOUR_SLOTS = LOOP.map(lambda c: c[:-1] + [(c[-1][0], c[-1][1] + -sum(b for _, b in c) % 4)])
fails = 0


def text(chords):
    return " ".join(f"{SHARP_NAMES[r]}:{b}" for r, b in chords)


def report(name, failures, cases):
    """One line for an exhaustive property. `failures`: {input: what went wrong}, checked against KNOWN."""
    global fails
    known, why = KNOWN.get(name, (set(), ""))
    new = {k: v for k, v in failures.items() if k not in known}
    if new:
        fails += 1
        first = min(new, key=lambda k: (len(str(k)), str(k)))
        print(f"FAIL  {name}: {len(new)} of {cases} cases, e.g. {first}: {new[first]}")
    elif failures:
        print(f"known {name}: {len(failures)} of {cases} cases ({why})")
    else:
        print(f"ok    {name} ({cases} cases)")
    if set(known) - set(failures):
        print(f"      KNOWN entry can be removed (passes now): {sorted(map(str, set(known) - set(failures)))}")


def sampled(name, test):
    """One line for a Hypothesis property; its assertion message carries the shrunk counterexample."""
    global fails
    try:
        test()
    except AssertionError as e:
        fails += 1
        print(f"FAIL  {name}: {e}")
        return
    print(f"ok    {name} ({SAMPLED.max_examples} sampled loops)")


# ---------- loop shape ----------

def strong_moves():
    pairs = list(itertools.product(range(12), repeat=2))
    report("strong root moves are the same up and down",
           {(a, b): "differs" for a, b in pairs if ls.strong(a, b) != ls.strong(b, a)}, len(pairs))
    report("strong root moves are the same in every key",
           {(a, b, t): "differs" for a, b in pairs for t in range(12)
            if ls.strong(a, b) != ls.strong((a + t) % 12, (b + t) % 12)}, len(pairs) * 12)
    report("strong root moves are the same counted on the circle of fifths (x7, x5)",
           {(a, b, m): "differs" for a, b in pairs for m in (5, 7)
            if ls.strong(a, b) != ls.strong(a * m % 12, b * m % 12)}, len(pairs) * 2)
    report("weak root moves are exactly the thirds cycles (augmented triad, diminished 7th)",
           {x: "strong" if ls.strong(0, x) else "weak" for x in range(12)
            if ls.strong(0, x) == (3 * x % 12 == 0 or 4 * x % 12 == 0)}, 12)


def four_root_loops():
    """All 12^4 loops of four one-beat roots: roles, kinds, and the kind under the loop's symmetries."""
    shapes = {roots: ls.shape([(r, 1) for r in roots]) for roots in itertools.product(range(12), repeat=4)}
    with_shape = {roots: sh for roots, sh in shapes.items() if sh}
    n = len(shapes)
    report("every four-root loop of two chords or more has a shape",  # one chord all along has none
           {roots: sh for roots, sh in shapes.items() if (sh is None) != (len(set(roots)) == 1)}, n)

    counts = {roots: Counter(sh["roles"]) for roots, sh in with_shape.items()}
    patterns = {tuple(sh["roles"]) for sh in with_shape.values()}
    report(f"as many signposts as destinations (all {len(patterns)} of 16 strong/weak patterns seen)",
           {roots: dict(c) for roots, c in counts.items() if c["signpost"] != c["destination"] or len(patterns) != 16},
           len(with_shape))
    report("balanced = a connector, one destination, at most one island",
           {roots: (sh["kind"], sh["roles"]) for roots, sh in with_shape.items()
            if (sh["kind"] == "balanced") != (counts[roots]["connector"] >= 1 and counts[roots]["destination"] == 1
                                              and counts[roots]["island"] <= 1)}, len(with_shape))
    report("subdued = two islands or more",
           {roots: (sh["kind"], sh["roles"]) for roots, sh in with_shape.items()
            if (sh["kind"] == "subdued") != (counts[roots]["island"] >= 2)}, len(with_shape))

    kind = lambda sh: sh and (sh["kind"], sh["name"])  # noqa: E731
    moves = [("transposing (all 11 keys)", lambda r, t: tuple((x + t) % 12 for x in r), range(1, 12)),
             ("inverting (each move up becomes the same move down)", lambda r, _: tuple(-x % 12 for x in r), [0]),
             ("counting on the circle of fifths (x7, x5)", lambda r, m: tuple(x * m % 12 for x in r), (5, 7)),
             ("reading the loop backwards", lambda r, _: r[::-1], [0])]
    for what, f, args in moves:
        report(f"loop kind unchanged by {what}",
               {(roots, a): f"{kind(sh)} -> {kind(shapes[f(roots, a)])}" for roots, sh in shapes.items() for a in args
                if kind(shapes[f(roots, a)]) != kind(sh)}, n * len(args))

    def rotated(sh, k):  # the shape read from slot k + 1: roles and slots turn, anchors count from there
        return {**sh, "roles": sh["roles"][k:] + sh["roles"][:k], "slots": sh["slots"][k:] + sh["slots"][:k],
                "anchors": sorted((a - 1 - k) % 4 + 1 for a in sh["anchors"]),
                "closed": sh["slots"][k][0] == sh["slots"][k - 1][-1]}
    report("starting from another slot keeps the kind and moves the anchors with it",
           {(roots, k): f"{shapes[roots[k:] + roots[:k]]}" for roots, sh in with_shape.items() for k in (1, 2, 3)
            if shapes[roots[k:] + roots[:k]] != rotated(sh, k)}, len(with_shape) * 3)

    # Four chords in another order (spec/lean/MusicSpec/Orders.lean)
    def of_pairings(p, q):  # the name of a loop from the strong moves in its two pairings of neighbours
        return {4: "all connectors", 3: "Cascade", 2: "Disc" if p == q else "signpost and destination"}.get(p + q, "islands")
    used = ((0, 2), (0, 1), (1, 2))  # the pairings each of the three loops makes neighbours of
    report("a loop's name comes from the strong moves in its two pairings of neighbours",
           {(roots, i): f"{loop}: {shapes[tuple(loop)]['name']}, pairings {ls.pairings(roots)}"
            for roots in with_shape for i, loop in enumerate(ls.reorderings(roots))
            if shapes[tuple(loop)]["name"] != of_pairings(*(ls.pairings(roots)[k] for k in used[i]))}, len(with_shape) * 3)

    def readings(r):  # a loop read from each of its chords, forwards and backwards
        return [x[k:] + x[:k] for x in (tuple(r), tuple(r)[::-1]) for k in range(4)]
    report("the 24 orders of four roots are their three loops, each read from its four chords, forwards and backwards",
           {roots: "differs" for roots in shapes
            if {x for loop in ls.reorderings(roots) for x in readings(loop)} != set(itertools.permutations(roots))}, n)
    report("in any order, four roots make a loop of the kind of one of their three loops",
           {(roots, order): f"{kind(shapes[order])}" for roots in shapes for order in set(itertools.permutations(roots))
            if kind(shapes[order]) not in [kind(shapes[tuple(loop)]) for loop in ls.reorderings(roots)]}, n * 24)
    cases = Counter(tuple(sorted(ls.pairings(roots))) for roots in itertools.combinations(range(12), 4))
    report("four different roots: the strong moves of their three pairings fall in eight cases (the guide's counts)",
           {case: count for case, count in (cases - Counter(FOUR_ROOT_CASES) + (Counter(FOUR_ROOT_CASES) - cases)).items()},
           sum(cases.values()))

    twice = {}
    for roots in shapes:
        c = [(r, 1) for r in roots]
        a, b = ls.shape(ls.cycle(c)), ls.shape(ls.cycle(c * 2))
        if a != b:
            twice[roots] = f"{ls.label(a) or 'no shape'} -> {ls.label(b) or 'no shape'}"
    report("a four-root loop played twice keeps its shape", twice, n)

    bad = {}
    for roots, sh in shapes.items():
        try:
            if sh and not (ls.label(sh) and ls.describe(sh, SHARP_NAMES) and ls.describe(sh, FLAT_NAMES)):
                bad[roots] = "empty text"
        except Exception as e:  # noqa: BLE001 (any exception is the failure reported)
            bad[roots] = repr(e)
    report("describe and label give a line for every shape", bad, len(with_shape))

    # The numerals of the chords a loop arrives on change the tail only, and nothing without them
    numerals = {r: theory.NUMERALS[r] for r in range(12)}
    no_key = {r: "" for r in range(12)}
    bad = {}
    def rests(line):  # the chords named in the tail
        return line.split(" — arrives on ")[1].split(" and ") if " — arrives on " in line else []
    for roots, sh in with_shape.items():
        plain_line, named = ls.describe(sh, SHARP_NAMES), ls.describe(sh, SHARP_NAMES, numerals)
        if (ls.describe(sh, SHARP_NAMES, None) != plain_line or ls.describe(sh, SHARP_NAMES, no_key) != plain_line
                or named.split(" — ")[0] != plain_line.split(" — ")[0] or len(rests(named)) != len(rests(plain_line))
                or not all(n.startswith(p + " (") and n.endswith(")") for n, p in zip(rests(named), rests(plain_line)))):
            bad[roots] = named
    report("describe's numerals change the tail only ('arrives on Am (vi)'), and nothing without a key", bad, len(with_shape))
    bad = {roots: line for roots, sh in with_shape.items() for line in [ls.describe(sh, SHARP_NAMES)]
           if not (line.endswith(" — keeps moving") == (not sh["anchors"]) and (" — arrives on " in line) == bool(sh["anchors"]))
           or "rest" in line}
    report("describe's tail says where the loop arrives, or that it keeps moving", bad, len(with_shape))


def tagg_cycles():
    """Every cycle of 1 to 5 chords over C, E♭, F, G, A and of 6 over C, F, G, A, with each root as home."""
    five, four = (0, 3, 5, 7, 9), (0, 5, 7, 9)
    cycles = [c for n in range(1, 6) for c in itertools.product(five, repeat=n)] + list(itertools.product(four, repeat=6))
    return [(c, h) for c in cycles for h in (five if len(c) < 6 else four)]


def tagg_props():
    """Tagg's positions of a loop's chords against its home root, his shuttles, and the line (loop_shape)."""
    cases = tagg_cycles()
    pos = {(c, h): ls.positions(c, h) for c, h in cases}
    ends = {"outgoing": "incoming", "incoming": "outgoing"}

    def swapped(ps):   # outgoing and incoming swapped, medial left out
        return {ends.get(p, p) for p in ps if p != "medial"}
    checks = {
        "one entry per chord": lambda c, h, p: len(p) == len(c),
        "home exactly on the home root, alone": lambda c, h, p: all((x == h) == (ps == ("home",)) and
                                                                    (x == h or "home" not in ps) for x, ps in zip(c, p)),
        "the chord after a home chord is outgoing, the one before incoming": lambda c, h, p: all(
            (not (c[i] == h != c[(i + 1) % len(c)]) or "outgoing" in p[(i + 1) % len(c)]) and
            (not (c[(i + 1) % len(c)] == h != c[i]) or "incoming" in p[i]) for i in range(len(c))),
        "every chord placed exactly when home is in the loop": lambda c, h, p: all(p) == (h in c) and (h in c or not any(p)),
        "read from another chord, each chord keeps its positions": lambda c, h, p: all(
            ls.positions(c[k:] + c[:k], h) == p[k:] + p[:k] for k in range(len(c))),
        "the same in every key": lambda c, h, p: all(
            ls.positions([(x + t) % 12 for x in c], (h + t) % 12) == p for t in (1, 5, 11)),
        "a chord held one entry longer keeps its positions": lambda c, h, p: all(
            ls.positions(c[:i + 1] + c[i:], h) == p[:i + 1] + p[i:] for i in range(len(c))),
        "backwards, outgoing and incoming swap": lambda c, h, p: [
            {x for x in ps if x != "medial"} for ps in ls.positions(c[::-1], h)] == [swapped(ps) for ps in p[::-1]],
        "backwards, a chord medial alone stays medial alone": lambda c, h, p: [
            ps == ("medial",) for ps in ls.positions(c[::-1], h)] == [ps == ("medial",) for ps in p[::-1]],
        "positions in the order outgoing, medial, incoming, at least one away from home": lambda c, h, p: all(
            list(ps) == [x for x in ls.POSITIONS if x in ps] and (not ps or ps == ("home",) or "home" not in ps) for ps in p),
    }
    for name, test in checks.items():
        report(f"Tagg's positions: {name}", {(c, h): p for (c, h), p in pos.items() if not test(c, h, p)}, len(pos))

    names = list(SHARP_NAMES)
    bad = {}
    for (c, h), p in pos.items():
        line = ls.positions_line([PitchClass(x) for x in c], PitchClass(h), names)
        distinct = list(dict.fromkeys(c[c.index(h):] + c[:c.index(h)])) if h in c else []
        if h not in c:
            ok = line == ""
        elif len(distinct) == 2:
            ok = line.startswith(f"{names[h]} home ↔ {names[distinct[1]]}: a")
        else:
            parts = line.split(" · ")
            ok = [x.split(" ")[0] for x in parts] == [names[r] for r in distinct] and parts[0] == f"{names[h]} home" and all(
                set(part.split(" ", 1)[1].split(" and ")) == {x for i, ps in enumerate(p) if c[i] == r for x in ps}
                for part, r in zip(parts, distinct))
        if not ok:
            bad[(c, h)] = line
    report("Tagg's line: each chord once from home, with all its positions; two chords a shuttle; none without home",
           bad, len(pos))

    pairs = list(itertools.product(range(12), repeat=2))
    report("a shuttle read from the other chord: plagal and quintal, supertonic and subtonic swap; submediantal "
           "(9 up) gives mediantal; the same root none",
           {(a, b): (ls.shuttle(a, b), ls.shuttle(b, a)) for a, b in pairs
            if not ((ls.shuttle(a, b) == "plagal") == (ls.shuttle(b, a) == "quintal")
                    and (ls.shuttle(a, b) == "supertonic") == (ls.shuttle(b, a) == "subtonic")
                    and ((b - a) % 12 != 9 or ls.shuttle(b, a) == "mediantal") and (a != b or ls.shuttle(a, b) is None))},
           len(pairs))
    report("a shuttle's type is the same in every key, aeolian only from a minor home chord 8 half steps down",
           {(a, b, t, m): "differs" for a, b in pairs for t in range(12) for m in (False, True)
            if ls.shuttle(a, b, m) != ls.shuttle((a + t) % 12, (b + t) % 12, m)
            or (ls.shuttle(a, b, m) == "aeolian") != (m and (b - a) % 12 == 8)}, len(pairs) * 24)


def uneven_loops():
    """Loops of 2 to 6 chords of any lengths (Hypothesis)."""
    @SAMPLED
    @given(FOUR_SLOTS)
    def another_chord(chords):
        c = ls.cycle(chords)
        a = ls.shape(c)
        for k in range(1, len(c)):
            b = ls.shape(c[k:] + c[:k])
            assert (a and (a["kind"], a["name"])) == (b and (b["kind"], b["name"])), \
                f"{text(c)}: {ls.label(a) or 'no shape'}; from chord {k + 1}: {ls.label(b) or 'no shape'}"
    sampled("loop kind unchanged by starting from another chord (uneven lengths)", another_chord)

    @SAMPLED
    @given(FOUR_SLOTS, st.integers(2, 4))  # beats a multiple of 4: C:1 C♯:1 has no shape, C:2 C♯:2 has one
    def stretched(chords, k):
        a, b = ls.shape(chords), ls.shape([(r, n * k) for r, n in chords])
        assert a == b, f"{text(chords)}: {ls.label(a) or 'no shape'}; lengths x{k}: {ls.label(b) or 'no shape'}"
    sampled("loop shape unchanged by multiplying every length by 2, 3 or 4 (beats a multiple of 4)", stretched)

    @SAMPLED
    @given(FOUR_SLOTS, st.integers(2, 3))
    def repeated(chords, k):
        a, b = ls.shape(ls.cycle(chords)), ls.shape(ls.cycle(chords * k))
        assert a == b, (f"{text(chords)}: {a and (a['roles'], a['slots'])}; played {k} times: "
                        f"{b and (b['roles'], b['slots'])}")
    sampled("loop shape unchanged by repeating the cycle (also one that starts within a chord)", repeated)

    @SAMPLED
    @given(LOOP)
    def four_slots(chords):
        s, total = ls.slots(chords), sum(b for _, b in chords)
        assert (s is None) == (total % 4 != 0), f"{text(chords)}: {total} beats, slots {s}"
        if s is not None:
            assert len(s) == 4 and all(x for x in s), f"{text(chords)}: slots {s}"
            assert {r for x in s for r in x} <= {r for r, _ in chords}, f"{text(chords)}: slots {s}"
        sh = ls.shape(chords)
        assert not sh or ls.describe(sh, SHARP_NAMES) and ls.label(sh), f"{text(chords)}: no text for {sh}"
    sampled("slots: 4 slots of the loop's roots, none exactly when the beats don't split in 4", four_slots)

    @SAMPLED
    @given(FOUR_SLOTS, st.integers(0, 5), st.integers(1, 4))
    def no_chord(chords, at, k):
        """A stretch of no chord is the chord before it (as segments has it); at the start, the last chord's."""
        at = at % len(chords)
        lengthened = [(r, n + k * (i == at)) for i, (r, n) in enumerate(chords)]
        gap = chords[:at + 1] + [(None, k)] + chords[at + 1:]
        assert ls.shape(gap) == ls.shape(lengthened), f"{text(chords)}, {k} beats of no chord after chord {at + 1}"
        first, last = ls.shape([(None, k)] + chords), ls.shape(chords[:-1] + [(chords[-1][0], chords[-1][1] + k)])
        assert (first and (first["kind"], first["name"])) == (last and (last["kind"], last["name"])), \
            f"{text(chords)} after {k} beats of no chord: {ls.label(first) or 'no shape'}, not {ls.label(last) or 'no shape'}"
    sampled("a stretch of no chord is the chord before it, at the start the last chord (its kind)", no_chord)

    @SAMPLED
    @given(st.lists(st.tuples(st.integers(0, 11), st.integers(1, 8)), min_size=2, max_size=8), st.integers(2, 4),
           st.integers(1, 11))
    def heard_twice(chords, times, shift):
        chords = [c for i, c in enumerate(chords) if c[0] != chords[i - 1][0]]  # neighbours differ, the ends too
        if len(chords) < 2:
            return
        roots = [r for _ in range(times) for r, n in chords for _ in range(n)] + [up(chords[-1][0], 1)]  # and a chord begun
        segs = ls.segments(roots)
        assert [(r, n) for r, _, n in segs] == chords * times, f"{text(chords)} x{times}: chords heard {segs}"
        assert [start for _, start, _ in segs] == [sum(n for _, _, n in segs[:k]) for k in range(len(segs))], f"starts {segs}"
        p = ls.repeating(segs)
        assert p is not None and 2 <= p <= len(chords), f"{text(chords)} x{times}: a loop of {p} chords"
        moved = ls.repeating(ls.segments([up(r, shift) for r in roots]))
        assert moved == p, f"{text(chords)} x{times}: {p} chords, {moved} when moved up {shift}"
    sampled("a loop of 2 to 8 chords heard twice or more is found as it plays, with at most its chords, in every key",
            heard_twice)


# ---------- theory ----------

def theory_props():
    report("degrees are the same in every key",
           {(pc, t): "differs" for pc in range(12) for t in range(12)
            if theory.degree(pc, 0) != theory.degree((pc + t) % 12, t)}, 144)
    report("Roman numerals are the same in every key",
           {(r, q, t): "differs" for r in range(12) for q in QUALITIES for t in range(1, 12)
            if theory.numeral(r, q, 0) != theory.numeral((r + t) % 12, q, t)}, 12 * len(QUALITIES) * 11)
    bad = {}
    for q in QUALITIES:
        minor_third = 3 in TONES[q] and 4 not in TONES[q]
        for off, base in enumerate(theory.NUMERALS):
            if q in theory.DIMINISHED and base.startswith("♭"):   # named by the degree below, raised: ♯i°, not ♭ii°
                base = "♯" + theory.NUMERALS[off - 1]
            head = theory.numeral(off, q, 0)[:len(base)]
            if head != (base.lower() if minor_third else base):
                bad[(q, off)] = theory.numeral(off, q, 0)
    report("a numeral is lower case exactly when the chord has a minor 3rd and no major 3rd", bad,
           12 * len(QUALITIES))

    # Degrees in a scale (theory.degree_in): every set of notes as the scale, on a tonic cycling through the 12
    sets = [[p for p in range(12) if mask >> p & 1] for mask in range(2 ** 12)]
    seven = [s for s in sets if len(s) == len(scales.MAJOR_SCALE) and 0 in s]
    bad = {}
    for i, s in enumerate(seven):
        t = i % 12
        scale = [up(t, Interval(p)) for p in s]
        got = [theory.degree_in(p, t, scale)[1] for p in upward(scale, t)]
        if got != list(range(1, len(s) + 1)):
            bad[(tuple(s), t)] = got
    report("a seven-note scale's notes, rising from the tonic, are the degrees 1 to 7", bad, len(seven))
    bad = {}
    for i, s in enumerate(seven):
        t = (i * 5) % 12
        for p in s:
            signs, number = theory.degree_in(up(t, Interval(p)), t, [up(t, Interval(x)) for x in s])
            if up(up(t, scales.MAJOR_SCALE[number - 1]), interval(signs)) != up(t, Interval(p)) or abs(signs) > 5:
                bad[(tuple(s), t, p)] = (signs, number)
    report("a seven-note scale's note has as many signs as it lies from the major scale's note of its step "
           "(at most five)", bad, len(seven) * len(scales.MAJOR_SCALE))
    bad, n = {}, 0
    for mask, s in enumerate(sets):
        t = mask % 12
        scale = [up(t, Interval(p)) for p in s]
        for p in range(12):
            if len(s) == len(scales.MAJOR_SCALE) and p in s or p == FLAT_FIFTH and p in s:
                continue
            n += 1
            if theory.degree(up(t, Interval(p)), t, scale) != theory.degree(up(t, Interval(p)), t):
                bad[(tuple(s), t, p)] = theory.degree(up(t, Interval(p)), t, scale)
    report("a note outside a seven-note scale, or in a scale of another size but its half-octave note, keeps its "
           "plain name", bad, n)
    # The note half an octave up in a scale of another size: a flat 5th with the perfect 4th, a raised 4th without
    bad, n = {}, 0
    for mask, s in enumerate(sets):
        if len(s) == len(scales.MAJOR_SCALE) or FLAT_FIFTH not in s:
            continue
        n += 1
        t = (mask * 5) % 12
        scale = [up(t, Interval(p)) for p in s]
        want = ("♭5", "♭V") if theory.FOURTH in s else ("♯4", "♯IV")
        got = theory.degree(up(t, FLAT_FIFTH), t, scale), theory.numeral(up(t, FLAT_FIFTH), "", t, scale)
        if got != want:
            bad[(tuple(s), t)] = got
    report("in a scale of another size, the note half an octave up is ♭5 with the perfect 4th and ♯4 without", bad, n)
    named = {name: theory.degree(up(0, FLAT_FIFTH), 0, scales.pcs(0, name)) for name, (iv, _) in scales.SCALES.items()
             if len(iv) != len(scales.MAJOR_SCALE) and FLAT_FIFTH in iv}
    report("of the program's scales of other sizes, blues and whole-half diminished name their half-octave note ♭5, "
           "whole tone and half-whole diminished ♯4",
           {} if named == {"blues": "♭5", "whole tone": "♯4", "diminished (half-whole)": "♯4",
                           "diminished (whole-half)": "♭5"} else {"names": named}, 1)

    # The chords a scale lists (theory.scale_triads), with every set of notes holding the tonic as the scale, on a
    # tonic cycling through the 12
    def held(scale):
        """Every triad whose three notes are in the scale."""
        return {(r, k) for r in scale for k in theory.TRIAD_KINDS if all(up(r, i) in scale for i in CHORDS[TRIAD_QUALITY[k]])}

    bad_held, bad_closed, bad_moves, bad_key, n = {}, {}, {}, {}, 0
    for mask, s in enumerate(sets):
        if 0 not in s:
            continue
        n += 1
        t = (mask * 7) % 12
        scale = {up(t, Interval(p)) for p in s}
        listed, moves = theory.scale_triads(t, scale), theory.scale_moves(scale)
        if not set(listed) <= held(scale) or len(set(listed)) != len(listed):
            bad_held[tuple(s)] = listed
        if any((up(r, m), k) not in listed for r, k in listed for m in moves):
            bad_closed[tuple(s)] = (listed, moves)
        if moves != [m for m in map(Interval, range(12)) if {up(x, m) for x in scale} == scale] or \
                len(s) == len(scales.MAJOR_SCALE) and moves != [0]:
            bad_moves[tuple(s)] = moves
        on_c = theory.scale_triads(PitchClass(0), [PitchClass(p) for p in s])
        if [(up(t, Interval(r)), k) for r, k in on_c] != listed:
            bad_key[tuple(s)] = (on_c, listed)
    report("a scale lists only triads it holds, each once", bad_held, n)
    report("a scale's list is closed under the moves that keep the scale", bad_closed, n)
    report("a scale's moves are the distances that give back its notes; a seven-note scale has only the octave",
           bad_moves, n)
    report("a scale lists the same chords, in the same order, in every key", bad_key, n)
    every = {(name, t): theory.scale_triads(t, scales.pcs(t, name)) for name in
             ("whole tone", "diminished (half-whole)", "diminished (whole-half)") for t in map(PitchClass, range(12))
             if set(theory.scale_triads(t, scales.pcs(t, name))) != held(set(scales.pcs(t, name)))}
    report("the whole-tone and diminished scales list every triad they hold", every, 36)
    counts = {name: (len(theory.scale_triads(0, scales.pcs(0, name))), theory.scale_moves(scales.pcs(0, name)) != [0])
              for name in scales.SCALES}
    want = {"whole tone": (6, True), "diminished (half-whole)": (16, True), "diminished (whole-half)": (16, True)}
    odd = {name: c for name, c in counts.items() if c[1] != (name in want) or name in want and c != want[name]}
    report("of the program's scales only whole tone (6 chords) and the diminished ones (16) have a move but the octave",
           odd, len(counts))
    blues = theory.scale_triads(0, scales.pcs(0, "blues"))
    report("C blues lists Cm, C°, E♭ and E♭m",
           {} if blues == [(0, "min"), (0, "dim"), (3, "maj"), (3, "min")] else {"blues": blues}, 1)
    report("a scale with no move but the octave lists the triads two and four degrees up, by the seven-note rule "
           "on seven-note scales", {name: (theory.scale_triads(0, scales.pcs(0, name)), modes.chords_on(0, name))
                                    for name in scales.BRIGHTNESS
                                    if theory.scale_triads(0, scales.pcs(0, name)) !=
                                    sorted(modes.chords_on(0, name), key=lambda c: (c[0], theory.TRIAD_KINDS.index(c[1])))},
           len(scales.BRIGHTNESS))
    bad = {}
    for mask, s in enumerate(sets):
        t = (mask * 7) % 12
        scale = [up(t, Interval(p)) for p in s]
        for p in range(12):
            d, r = theory.degree(up(t, Interval(p)), t, scale), theory.numeral(up(t, Interval(p)), "", t, scale)
            signs = d.rstrip("1234567")
            if r != signs + theory.ROMAN[int(d[len(signs):]) - 1] or d != theory.degree(p, 0, s):
                bad[(tuple(s), t, p)] = f"{d} {r} (on C: {theory.degree(p, 0, s)})"
    report("in every scale, the numeral is the degree in Roman figures, and both are the same in every key", bad,
           len(sets) * 12)

    # outside and note_role: everything moved together by t (cycling through the 11 keys), the
    # note names moved along so that the same note keeps its name
    bad, n = {}, 0
    for name in scales.SCALES:
        scale0 = set(scales.pcs(0, name))
        for r, q, minor, nxt in itertools.product(range(12), QUALITIES, (False, True), [None, *range(12)]):
            t = 1 + n % 11
            n += 1
            moved = SHARP_NAMES[-t:] + SHARP_NAMES[:-t]
            a = theory.outside(r, q, {(r + i) % 12 for i in TONES[q]}, 0, minor, scale0, SHARP_NAMES, nxt)
            b = theory.outside((r + t) % 12, q, {(r + t + i) % 12 for i in TONES[q]}, t, minor,
                               set(scales.pcs(t, name)), moved, None if nxt is None else (nxt + t) % 12)
            if a != b:
                bad[(name, r, q, minor, nxt, t)] = f"{a!r} vs {b!r}"
    report("outside gives the same reason in every key", bad, n)
    bad, n = {}, 0
    for name in scales.SCALES:
        scale0 = set(scales.pcs(0, name))
        for pc, r, q, minor in itertools.product(range(12), range(12), QUALITIES, (False, True)):
            t = 1 + n % 11
            n += 1
            a = theory.note_role(pc, r, {(r + i) % 12 for i in TONES[q]}, 0, minor, scale0)
            b = theory.note_role((pc + t) % 12, (r + t) % 12, {(r + t + i) % 12 for i in TONES[q]}, t, minor,
                                 set(scales.pcs(t, name)))
            if a != b:
                bad[(name, pc, r, q, minor, t)] = f"{a} vs {b}"
    report("note roles are the same in every key", bad, n)


# ---------- harmony ----------

def harmony_props():
    # Two readings of a chord's kind (pitch.triad): for the numeral (theory.kind), for the key (chord_kind)
    numeral, no_say = {}, {}
    for q in QUALITIES:
        tones = set(TONES[q])
        augmented, diminished = {4, 8} <= tones and 7 not in tones, {3, 6} <= tones and 7 not in tones
        third = "min" if 3 in tones and 4 not in tones else "maj" if 4 in tones and 3 not in tones else None
        if theory.kind(q) != {"min": "dim" if diminished else "min", "maj": "aug" if augmented else "maj", None: "maj"}[third]:
            numeral[q] = f"{theory.kind(q)} with the notes {sorted(tones)}"
        if (harmony.chord_kind(q) is None) != (augmented or not tones & {2, 3, 4, 5}):
            no_say[q] = f"chord_kind {harmony.chord_kind(q)} with the notes {sorted(tones)}"
        elif harmony.chord_kind(q) not in (None, theory.kind(q)):
            no_say[q] = f"chord_kind {harmony.chord_kind(q)}, theory.kind {theory.kind(q)}"
    report("theory.kind follows the 3rd and 5th: min with a minor 3rd, dim if a ♭5 replaces the 5th; maj with a major "
           "3rd, aug if a ♯5 replaces it; maj without a 3rd", numeral, len(QUALITIES))
    report("harmony.chord_kind agrees with theory.kind, and has no say exactly on aug and on chords with no 2nd, 3rd "
           "or 4th (5, a bass alone)", no_say, len(QUALITIES))

    notes, twice = {}, {}
    for q, r, bass in itertools.product(MATCHED, range(12), range(12)):
        c = Chord(r, q, bass)
        o = harmony.on_bass(c)
        extra = o.pitch_classes - c.pitch_classes
        if not c.pitch_classes <= o.pitch_classes or extra - {(o.root + 7) % 12}:
            notes[c.name()] = f"-> {o.name()}"
        if harmony.on_bass(o) != o:
            twice[c.name()] = f"-> {o.name()} -> {harmony.on_bass(o).name()}"
    n = len(MATCHED) * 144
    report("on_bass keeps the chord's notes (it may add the new root's 5th)", notes, n)
    report("on_bass applied twice changes nothing", twice, n)

    bad = {}
    for q, rules in harmony.EXTENSION_RULES.items():
        if harmony.extend(q, set()) != q:
            bad[(q, ())] = harmony.extend(q, set())
        for needed, name in rules:
            if harmony.extend(q, needed) != name:
                bad[(q, tuple(sorted(needed)))] = f"extend gives {harmony.extend(q, needed)}, the rule {name}"
            if set(TONES[name]) != set(TONES[q]) | needed:
                bad[(q, tuple(sorted(needed)))] = f"{name} has the notes {TONES[name]}"
            if harmony.extensions_of(name) != harmony.extensions_of(q) | needed:
                bad[(q, tuple(sorted(needed)))] = f"extensions_of({name}) = {sorted(harmony.extensions_of(name))}"
    report("extend and extensions_of agree on every rule", bad, sum(map(len, harmony.EXTENSION_RULES.values())))

    shown = {spelling[r] + q: r for q in QUALITIES if q != " (bass)" for r in range(12)
             for spelling in (SHARP_NAMES, FLAT_NAMES)}
    report("every chord name reads back with its root",
           {name: parse_name(name) for name, r in shown.items()
            if parse_name(name) is None or (parse_name(name).root, parse_name(name).bass) != (r, None)}, len(shown))
    bad = {}
    for q, r, spelling in itertools.product([q for q in QUALITIES if q != " (bass)"], range(12), (SHARP_NAMES, FLAT_NAMES)):
        name = chordname.read(spelling[r] + q)
        guess = chordname.read(spelling[r] + q + "?")
        if name is None or (name.root, name.named, name.extensions) != (r, q, harmony.extensions_of(q)):
            bad[spelling[r] + q] = name and (name.root, name.named, sorted(name.extensions))
        elif guess is None or not guess.guess or (guess.root, guess.quality, guess.bass) != (name.root, name.quality, name.bass):
            bad[spelling[r] + q + "?"] = guess
    report("every chord name reads back with its quality and colour tones, a '?' changing only the guess", bad,
           2 * 12 * (len(QUALITIES) - 1))

    bad = {}
    for r, spelling in itertools.product(range(12), (SHARP_NAMES, FLAT_NAMES)):
        name = spelling[r]
        ascii_name = name.replace("♯", "#").replace("♭", "b")
        if not note(name) == note(ascii_name) == note(name.lower()) == r:
            bad[name] = (note(name), note(ascii_name), note(name.lower()))
        elif (note(name + "#"), note(name + "♯"), note(name + "b"), note(name + "♭")) != (up(r, 1), up(r, 1), up(r, 11), up(r, 11)):
            bad[name + " with one more sharp or flat"] = (note(name + "#"), note(name + "b"))
    report("a note name reads back in sharps, flats, # b and lower case; a sharp raises it a half step, a flat lowers it",
           bad, 24)
    bad = {}
    degrees = ["1", "b2", "2", "b3", "3", "4", "b5", "5", "b6", "6", "b7", "7"]  # a bass, as the rendered songs' labels write it
    for (word, ours), r in itertools.product(chordname.LABEL_QUALITY.items(), range(12)):
        for spelling in (SHARP_NAMES, FLAT_NAMES):
            root = spelling[r].replace("♯", "#").replace("♭", "b")
            label = chordname.read_label(f"{root}:{word}")
            if label is None or (label.root, label.named, label.bass_note) != (r, ours, None) \
                    or chordname.LABEL_TONES[word] != harmony.chord_tones(ours):
                bad[f"{root}:{word}"] = label
            for step, degree in enumerate(degrees):
                with_bass = chordname.read_label(f"{root}:{word}/{degree}")
                if with_bass is None or (with_bass.root, with_bass.named, with_bass.bass_note) != (r, ours, up(r, step)):
                    bad[f"{root}:{word}/{degree}"] = with_bass and with_bass.bass_note
    report("a chord model's label reads back with its root, our quality and notes, and its bass degree as a note", bad,
           len(chordname.LABEL_QUALITY) * 12 * 2 * 13)
    bad = {}
    for word, tones in chordname.LABEL_TONES.items():
        minor_third = 3 in tones and 4 not in tones
        for_key = harmony.chord_kind(chordname.LABEL_QUALITY.get(word, chordname.LABEL_BUILT_ON.get(word, "")))
        shown = chordname.LABEL_SHOWN[word]
        if (for_key in ("min", "dim")) != minor_third:
            bad[word] = f"for the key: {for_key}"
        elif (theory.kind(shown) in ("min", "dim")) != minor_third:
            bad[word] = f"kind as shown: {theory.kind(shown)}"
        else:
            suffix = theory.SUFFIX.get(shown, shown)
            for r, t in itertools.product(range(12), repeat=2):
                numeral = theory.numeral(r, shown, t)
                roman = numeral[:len(numeral) - len(suffix)]  # I, ♭VII, ii: lower case for a minor third
                if not numeral.endswith(suffix) or (roman != roman.upper()) != minor_third:
                    bad[word] = f"numeral: {numeral}"
    report("a chord model's word with a minor third is a minor or diminished chord: for the key, for its kind and numeral",
           bad, len(chordname.LABEL_TONES))
    names, n = {}, 0
    for q, r, flats in itertools.product(MATCHED, range(12), (False, True)):
        for bass in sorted({(r + i) % 12 for i in CHORDS[q]}):
            n += 1
            name = Chord(r, q, bass).name(flats)
            rc = parse_name(name)
            if rc is None or (rc.root, bass if rc.bass is None and bass == r else rc.bass) != (r, bass):
                names[name] = rc and (rc.root, rc.bass)
    report("slash chord names read back with root and bass (sharps and flats)", names, n)

    bad = {}
    for q, r in itertools.product(MATCHED, range(12)):
        profile = np.zeros(12)
        profile[[(r + i) % 12 for i in CHORDS[q]]] = 1
        _, got = harmony.best_chord(profile / profile.sum(), r)
        if got != Chord(r, q, r):
            bad[SHARP_NAMES[r] + q] = got.name()
    report("best_chord finds a chord from exactly its notes (bass on the root), in all 12 keys", bad,
           len(MATCHED) * 12)


# ---------- scales ----------

def clean_spelling(tonic_name, notes, tonic):
    """The scale on seven letters from the tonic's name, or None where that needs C♭, F♭, E♯, B♯ or
    a double accidental (spell keeps the simpler name there, by design)."""
    out = []
    for k, pc in enumerate(upward(notes, tonic)):
        out.append(scales.degree_name(pc, tonic_name, k + 1))
    return None if None in out else out


def scale_props():
    report("every scale has its size and contains its tonic",
           {(name, t): scales.pcs(t, name) for name, (iv, _) in scales.SCALES.items() for t in range(12)
            if len(scales.pcs(t, name)) != len(iv) or t not in scales.pcs(t, name)}, len(scales.SCALES) * 12)
    report("major and natural minor have no altered notes",
           {(name, t): scales.altered(t, name) for name in ("major", "minor") for t in range(12)
            if scales.altered(t, name)}, 24)

    distinct, own, letters, by_design = {}, {}, {}, []
    sevens = 0
    for name, (iv, _) in scales.SCALES.items():
        for t in range(12):
            # as KeyTracker._show spells it, with the key minor when the scale has a minor 3rd only
            notes = scales.pcs(t, name)
            minor = is_minor(iv)
            parent = scales.diatonic_parent(notes, prefer=(t + 3) % 12 if minor else t)
            sp = scales.spell(notes, parent in FLAT_MAJOR, SHARP_NAMES, FLAT_NAMES, t, parent)
            key = (name, sp[t])
            shown = " ".join(sp[pc] for pc in upward(notes, t))
            if len(set(sp)) != 12:
                distinct[key] = " ".join(sp)
            if any(note(sp[pc]) != pc for pc in range(12)):
                own[key] = " ".join(sp)
            if len(iv) == 7:
                sevens += 1
                if len({sp[pc][0] for pc in notes}) != 7:
                    if clean_spelling(sp[t], notes, t) is None:
                        by_design.append(f"{sp[t]} {name}")
                    else:
                        letters[key] = f"{shown} (clean: {' '.join(clean_spelling(sp[t], notes, t))})"
    n = len(scales.SCALES) * 12
    report("the spelling gives 12 different names", distinct, n)
    report("each spelled name names its own note", own, n)
    report("a seven-note scale is spelled on seven letters", letters, sevens)
    print(f"      by design, no clean spelling from the tonic's name: {len(by_design)} of {sevens} "
          f"(e.g. {', '.join(by_design[:3])})")

    # A scale of another size is written on the letters of its degrees (theory.degree_in's number), whatever the
    # key signature and the way the tonic is named; where that letter needs a rare sign the note is on another
    off_letter, rare, cases = {}, 0, 0
    for name, (iv, _) in scales.SCALES.items():
        if len(iv) == len(scales.LETTERS):
            continue
        for t, parent, flats in itertools.product(range(12), range(12), (False, True)):
            notes = scales.pcs(t, name)
            sp = scales.spell(notes, flats, SHARP_NAMES, FLAT_NAMES, t, parent)
            cases += 1
            for pc in notes:
                number = theory.degree_in(pc, t, notes)[1]
                letter = scales.LETTERS[(scales.LETTERS.index(sp[t][0]) + number - 1) % len(scales.LETTERS)]
                on_letter = scales.degree_name(pc, sp[t], number)
                rare += on_letter is None
                if sp[pc] != on_letter if on_letter else sp[pc][0] == letter:
                    off_letter[(name, sp[t], parent, flats, sp[pc])] = on_letter
    report("a scale of another size than seven has each note on its degree's letter, but where that needs a rare sign",
           off_letter, cases)
    print(f"      a rare sign needed: {rare} notes of {cases} scales (every tonic, key signature and tonic name)")
    shown_props()


def shown_props():
    """The scale shown for a scale chosen (scales.shown): every scale on every tonic, in a minor and a major key."""
    cases = list(itertools.product(range(12), scales.SCALES, (False, True)))
    natural = {t: set(scales.pcs(t, "minor")) for t in range(12)}
    lost, gained, seven, moved, other, roles = {}, {}, {}, {}, {}, {}
    for t, name, minor in cases:
        chosen = set(scales.pcs(t, name))
        scale, added = scales.shown(t, name, minor)
        beside = {p for p, _ in added}
        # nothing chosen is lost, nothing added that was not chosen; scale and added notes apart
        if not chosen <= set(scale) | beside or not beside <= chosen or beside & set(scale):
            lost[(t, name, minor)] = (scale, added)
        # shown with its added notes = the choice, for the sets that hold the natural minor; harmonic and melodic
        # minor show the natural minor's 7th (and 6th) too, notes they leave out
        if minor and name in scales.MINOR_FAMILY and (set(scale) | beside) != chosen | natural[t]:
            gained[(t, name)] = (scale, added)
        if minor and name in scales.MINOR_FAMILY and (len(scale) != 7 or set(scale) != natural[t]):
            seven[(t, name)] = scale
        # the same in every key: moved up from C
        on_c = scales.shown(PitchClass(0), name, minor)
        if (sorted(between(PitchClass(t), p) for p in scale), [(between(PitchClass(t), p), r) for p, r in added]) != \
                (sorted(on_c[0]), list(on_c[1])):
            moved[(t, name, minor)] = (scale, added)
        if (not minor or name not in scales.MINOR_FAMILY) and (scale != scales.pcs(t, name) or added):
            other[(t, name, minor)] = (scale, added)
        for p, role in added:
            if role != {11: "leading tone", 9: "raised 6th"}.get(between(PitchClass(t), p)):
                roles[(t, name, p)] = role
    n = len(cases)
    report("the scale shown and its added notes hold every note chosen, and only those added", lost, n)
    report("shown with its added notes, a minor key's scale is the choice and the natural minor", gained,
           12 * len(scales.MINOR_FAMILY))
    report("a minor key's family is shown as the natural minor's seven notes", seven, 12 * len(scales.MINOR_FAMILY))
    report("the scale shown reads the same in every key", moved, n)
    report("other scales, and every scale in a major key, are shown as they are, nothing added", other, n)
    report("an added note is the leading tone 11 above the tonic, the raised 6th 9 above", roles, n)
    # the chords listed with the key (modes.key_triads): a minor key shown with its leading tone lists its nine
    listed = {}
    for t, name in itertools.product(range(12), scales.MINOR_FAMILY):
        scale, added = scales.shown(PitchClass(t), name, True)
        got = modes.key_triads(PitchClass(t), scale, [p for p, _ in added])
        want = ({(up(PitchClass(t), d), k) for d, k in modes.key_chords(True)} if added
                else set(modes.chords_on(PitchClass(t), scales.MINOR)))
        if set(got) != want or len(got) != len(set(got)):
            listed[(t, name)] = got
    report("a minor key lists its nine chords with the leading tone added, the minor mode's seven without (no C+)",
           listed, 12 * len(scales.MINOR_FAMILY))
    # the form of minor the added notes lean towards (scales.leans): the one whose own added notes they are, harmonic
    # minor for the leading tone alone, melodic minor with the raised 6th; nothing for the natural minor or elsewhere
    leaning = {}
    for t, name, minor in cases:
        scale, added = scales.shown(PitchClass(t), name, minor)
        degrees = sorted(between(PitchClass(t), p) for p, _ in added)
        want = {(11,): "harmonic minor", (9, 11): "melodic minor"}.get(tuple(degrees))
        if scales.leans(PitchClass(t), added) != want or minor and name in scales.LEANS and want != name:
            leaning[(t, name, minor)] = (added, scales.leans(PitchClass(t), added))
    report("added notes lean towards harmonic minor (the leading tone), melodic minor (with the raised 6th), else none",
           leaning, n)


# ---------- modes, and loops read from a home chord ----------

# Loops of four different chords of a mode (all seven chords): how many there are, a loop read from each of
# its chords counted once, by kind; and for the 120 that start on the home chord, what the home chord does.
# The counts written in docs/loops.html (section 3, "Loops that rest in a mode").
MODE_LOOPS = {"Cascade loop": 80, "Disc loop": 40, "extreme loop (signpost and destination)": 44,
              "extreme loop (all connectors)": 22, "subdued loop": 24}
HOME_ROLES = {"connector": 48, "destination": 32, "signpost": 32, "island": 8}  # every mode but the two below
HOME_ROLES_ON_THE_TRITONE = {"connector": 24, "destination": 36, "signpost": 36, "island": 24}  # Lydian, Locrian


def mode_pool(home, mode):
    """The chords the loops of these checks are made of: the mode's seven and three from outside most modes."""
    return list(modes.chords_on(home, mode)) + [(up(home, 10), "maj"), (up(home, 8), "maj"), (up(home, 5), "min")]


def mode_props():
    names = modes.BRIGHTNESS
    report("the formula's seven modes are the scale table's, and each has the notes of a major scale",
           {(m, t): modes.steps(m) for m in names for t in range(12)
            if modes.steps(m) != scales.SCALES[m][0]
            or {up(t, d) for d in modes.steps(m)} != set(scales.pcs(modes.parent(t, m), "major"))}, len(names) * 12)
    report("a mode's chords are those of the scale table's notes, three major, three minor, one diminished",
           {m: modes.chords(m) for m in names
            if Counter(k for _, k in modes.chords(m)) != {"maj": 3, "min": 3, "dim": 1}
            or any(not {between(0, n) for n in modes.notes(c)} <= set(modes.steps(m)) for c in modes.chords_on(0, m))},
           len(names))
    report("a mode is seven notes a fifth apart, its two ends the tritone, and one step brighter raises the flat end",
           {m: modes.fifths(m) for i, m in enumerate(names)
            if set(modes.fifths(m)) != set(modes.steps(m)) or len(modes.fifths(m)) != 7
            or any(between(a, b) != FIFTH for a, b in zip(modes.fifths(m), modes.fifths(m)[1:]))
            or {modes.fifths(m)[0], modes.fifths(m)[-1]} != set(modes.tritone(m))
            or (i < 6 and set(modes.steps(m)) - set(modes.steps(names[i + 1])) != {modes.fifths(m)[0]})}, len(names))
    leading = up(0, -1)  # the leading tone, a half step under the tonic
    extra = modes.key_chords(True) - set(modes.chords("minor"))
    report("a major key's chords are its mode's seven; a minor key's, its mode's seven and exactly two holding the "
           "leading tone, the major V and the diminished vii",
           {minor: sorted(modes.key_chords(minor)) for minor in (False, True)
            if modes.key_chords(False) != set(modes.chords("major")) or not set(modes.chords("minor")) <= modes.key_chords(True)
            or len(extra) != 2 or sorted(k for _, k in extra) != ["dim", "maj"]
            or not all(leading in modes.notes(c) for c in extra)
            or {(r, k) for r, k in extra if k == "maj"} != {(FIFTH, "maj")}}, 2)
    pairs = [(m, a, b) for m in names for a in modes.steps(m) for b in modes.steps(m)]
    report("in a mode, a root move is strong when 1 or 3 scale steps apart and not the tritone",
           {(m, a, b): ls.strong(a, b) for m, a, b in pairs
            if ls.strong(a, b) != ((modes.steps(m).index(b) - modes.steps(m).index(a)) % 7 in (1, 3, 4, 6)
                                   and between(a, b) != FLAT_FIFTH)}, len(pairs))

    loops = [(m, loop) for m in names for loop in itertools.permutations(mode_pool(0, m), 4)]
    read = {(m, loop): modes.reading(loop, 0, m) for m, loop in loops}

    def moved(loop, t):
        return tuple((up(root, t), kind) for root, kind in loop)
    report("a loop reads the same in another key, the home note moved with it (each tried in one of the 11)",
           {(m, loop, t): "differs" for t, ((m, loop), r) in enumerate(read.items())
            if modes.reading(moved(loop, t % 11 + 1), t % 11 + 1, m) != r}, len(read))

    def same_loop(r):  # what does not depend on the chord the loop is read from
        return r and (sorted(r["rests"]), r["rests_in_mode"], r["home"], r["way_home"], r["outside"], r["fits"])
    report("read from another of its chords, a loop arrives on the same chords and the home chord keeps its role",
           {(m, loop, k): "differs" for (m, loop), r in read.items() for k in (1, 2, 3)
            if same_loop(read[m, loop[k:] + loop[:k]]) != same_loop(r)}, len(read) * 3)
    report("a loop of a mode's chords pins the mode exactly when its notes and the home note hold the tritone",
           {(m, loop): r["fits"] for (m, loop), r in read.items() if r["outside"] == 0
            and r["pinned"] != (set(modes.tritone(m)) <= {0} | {between(0, n) for c in loop for n in modes.notes(c)})},
           sum(r["outside"] == 0 for r in read.values()))
    report("a loop arrives on the home chord exactly when it comes home by a strong move and leaves by a weak one",
           {(m, loop): r["home"] for (m, loop), r in read.items() if loop[0] == modes.chords_on(0, m)[0]
            and (r["home"] == "destination") != (ls.strong(loop[3][0], 0) and not ls.strong(0, loop[1][0]))},
           sum(loop[0] == modes.chords_on(0, m)[0] for m, loop in loops))
    counts = guide_mode_loops()
    expected = {"loops": 210, "kinds": MODE_LOOPS, "from_home": 120, "home": {
        m: HOME_ROLES_ON_THE_TRITONE if m in ("Lydian", "Locrian") else HOME_ROLES for m in names}}
    report("the loops of a mode's seven chords: 210, by kind, and the home chord's role in the 120 from it",
           {k: counts[k] for k in expected if counts[k] != expected[k]}, len(expected))


def mode_chain_props():
    """The chain of a generator (modes.chain, chain_step) on clocks of 5 to 31 notes, the modes one note apart
    (changed, characteristic, relatives) and a loop read as one mode or a mixture (mixture), by other means."""
    import math  # noqa: PLC0415
    bad, cases = {}, 0
    for n in range(5, 32):
        for g in range(n):
            order = n // math.gcd(n, g)  # generators before the same note comes back
            for d in range(1, min(n, 12)):
                for st in range(0, n, 3):
                    cases += 1
                    a, b = modes.chain(g, d, st, n), modes.chain(g, d, st + 1, n)
                    leave, come = modes.chain_step(g, d, st, n)
                    if b != a[1:] + [(a[0] + d * g) % n] or (leave, come) != (a[0], (a[0] + d * g) % n):
                        bad[(n, g, d, st, "step")] = (a, b)
                    if order > d and (set(a) - set(b), set(b) - set(a)) != ({leave}, {come}):
                        bad[(n, g, d, st, "one note")] = (a, b)
                    if modes.chain(g, d, st + d, n) != [(x + d * g) % n for x in a]:
                        bad[(n, g, d, st, "shift")] = a
    report("chains: one step drops the first note and brings it moved by size generators, exactly one note changing "
           "when no fewer than size + 1 generators come back; size steps move every note (clocks of 5 to 31 notes)", bad, cases)
    names = modes.BRIGHTNESS
    bad = {}
    for i, m in enumerate(names):
        notes_m = set(modes.steps(m))
        if notes_m != {x % 12 for x in modes.chain(7, 7, 6 + i)}:
            bad[(m, "window")] = modes.chain(7, 7, 6 + i)
        for j, o in enumerate(names):
            ch = modes.changed(m, o)
            as_sets = len(notes_m - set(modes.steps(o)))  # Locrian and Lydian both hold the tritone, ♭5 and ♯4: 5, not 6
            if len(ch) != abs(i - j) or as_sets != abs(i - j) - ({m, o} == {"Locrian", "Lydian"}) or \
                    any(between(a, b) != (1 if j > i else 11) for a, b in ch):
                bad[(m, o, "changed")] = ch
        c = modes.characteristic(m)
        if (c is None) != (m in modes.REFERENCES):
            bad[(m, "characteristic")] = c
        if c is not None:
            ref = min(modes.REFERENCES, key=lambda r: abs(names.index(r) - i))
            toward = names[i + (1 if names.index(ref) > i else -1)]
            if c not in notes_m or c in modes.steps(ref) or set(modes.steps(m)) - set(modes.steps(toward)) != {c}:
                bad[(m, "characteristic", c)] = ref
        for h in range(12):
            own = set(modes.chords_on(PitchClass(h), m))
            cc = modes.characteristic_chords(PitchClass(h), m)
            if (c is None and cc) or (c is not None and (sorted(k for _, k in cc) != ["maj", "min"] or not set(cc) <= own)):
                bad[(m, h, "chords")] = cc
            rel = modes.relatives(PitchClass(h), m)
            if sorted(x for _, x in rel) != sorted(names) or \
                    any({up(r, d) for d in modes.steps(x)} != {up(PitchClass(h), d) for d in modes.steps(m)} for r, x in rel):
                bad[(m, h, "relatives")] = rel
    report("the modes are windows of 7 fifths; two modes differ in as many notes as steps of brightness, each a half "
           "step, the brighter higher (as sets of notes too, but Locrian and Lydian: 5); the characteristic note is the mode's, not the nearer reference's, the one note "
           "apart from the neighbour towards it, with one major and one minor chord of the mode; the relatives: the "
           "same notes, the seven modes once", bad, len(names) * (len(names) + 1) + len(names) * 12)
    rng = random.Random(83)
    pool = [shapes.notes(shapes.Chord(PitchClass(r), sh)) for r in range(12) for sh in ("", "m", "dim", "aug", "maj7", "7", "m7", "m7♭5")]
    loops = [[rng.choice(pool) for _ in range(rng.randint(1, 6))] for _ in range(1500)] + [[a, b] for a in pool[:24] for b in pool[:24]]
    bad = {}
    for k, loop in enumerate(loops):
        h, prefer = PitchClass(k % 12), names[k % 7]
        x = modes.mixture(loop, h, prefer)
        best = max(x["counts"])
        at = names.index(x["mode"])
        if x["pure"] != [m for m, c in zip(names, x["counts"], strict=True) if c == len(loop)] or x["counts"][at] != best:
            bad[(k, "pure or most")] = x
        for chord, held, b, src in zip(loop, x["held"], x["borrowed"], x["source"], strict=True):
            near = min((abs(names.index(m) - at) for m in held), default=None)
            if (b is None) != (not held) or (b is not None and (abs(b) != near or src not in held or names.index(src) - at != b)):
                bad[(k, "borrowed")] = (chord, held, b, src)
        t = (k * 5) % 12
        moved = modes.mixture([[up(n, Interval(t)) for n in c] for c in loop], up(h, Interval(t)), prefer)
        turned = modes.mixture([[reflect(h, h, n) for n in c] for c in loop], h, prefer)
        rotated = modes.mixture(loop[1:] + loop[:1], h, prefer)
        if moved != x or turned["counts"] != x["counts"][::-1] or rotated["mode"] != x["mode"] or rotated["pure"] != x["pure"]:
            bad[(k, "moved, mirrored or rotated")] = x
    report("a loop read as a mode or a mixture: the pure modes are those holding every chord, the mode read holds the "
           "most; each chord borrowed from the nearest mode holding it, by that many steps; the same in another key and "
           "from another chord; mirrored through the home note, the counts the other way round (1,500 drawn loops of 1 "
           "to 6 triads and sevenths, every two of the 24 triads)", bad, len(loops))
    # the line of fifths, by other means: a position k is the note k fifths up (or down); the modes a set fits are those
    # whose seven notes hold it (fits), which are the windows holding its span but for the tritone alone; the notes
    # outside the window of the mode read are the notes that mode lacks; a mirror through the home note turns the line
    # round, so a set's places and centre change sign (the window is chosen only for ♭II and ♯IV); a step brighter
    # raises the centre of a mode by one
    bad = {}
    for k, loop in enumerate(loops):
        h, prefer = PitchClass(k % 12), names[k % 7]
        x = modes.line_reading(loop, h, prefer)
        ds = [int(between(h, n)) for c in loop for n in c]
        ks = modes.line_place(ds)
        if any(c is None or int(up(h, Interval(7 * p % 12))) != int(n) for chord, cs in zip(loop, x["chords"], strict=True)
               for n, c in zip(chord, cs, strict=True) for p in [c or 0]):
            bad[(k, "positions")] = x["chords"]
        held = modes.fits([PitchClass(d) for d in ds], PitchClass(0))
        if (bool(held) != (x["span"][1] - x["span"][0] <= 6)) or (held != x["fits"] and set(ds) - {0} != {6}):
            bad[(k, "fits")] = (held, x["fits"], x["span"])
        own = {int(d) for d in modes.steps(x["mode"])}
        if sorted(int(7 * q % 12) for q, _ in x["outside"]) != sorted(d for d in set(ds) | {0} if d not in own):
            bad[(k, "outside")] = (x["mode"], x["outside"], x["low"])
        turned = modes.line_place([int(reflect(PitchClass(0), PitchClass(0), PitchClass(d))) for d in ds])
        if not {1, 6, 11} & set(ds) and (turned != [-q for q in reversed(ks)] or modes.line_centre(turned) != -modes.line_centre(ks)):
            bad[(k, "mirrored")] = (ks, turned)
        moved = modes.line_reading([[up(n, Interval(5)) for n in c] for c in loop], up(h, Interval(5)), prefer)
        if moved != x:
            bad[(k, "moved")] = x
    centres = [modes.line_centre(modes.line_place([int(d) for d in modes.steps(m)])) for m in names]
    if [b - a for a, b in zip(centres, centres[1:])] != [1] * 6:
        bad["centres"] = centres
    report("a loop on the line of fifths: each position is the note so many fifths from home; it fits the modes holding "
           "its notes exactly when its span is 7 or fewer (but the tritone alone); the notes outside the mode read are "
           "those it lacks; a set mirrored through the home note, its places and centre change sign (without ♭II, ♯IV and VII, "
           "♭II and ♯IV being the notes placed by the rule); the same in "
           "another key; the modes' centres one apart, Locrian to Lydian (the same loops)", bad, len(loops) + 1)


# ---------- chord moves ----------

def move_lists(n, seed):
    """Seeded lists of chords up from home (moves.Chord): one to four parts, each a move of the catalogue at a level or
    one chord of it, its first chord held twice one time in four."""
    rng = random.Random(seed)
    pool = [c for m in moves.CATALOGUE for level in moves.LEVELS for c in m.at(level)]
    out = []
    for _ in range(n):
        chords = []
        for _ in range(rng.randint(1, 4)):
            part = list(rng.choice(moves.CATALOGUE).at(rng.choice(moves.LEVELS))) if rng.random() < 0.7 else [rng.choice(pool)]
            chords += part[:1] * (rng.random() < 0.25) + part
        out.append(chords)
    return out


def chart(chords, home):
    """moves.Chord up from home -> the (root, quality, bass) notes `moves.find` takes, in the key of `home`."""
    return [(up(home, c.root), c.quality, None if c.bass is None else up(home, c.bass)) for c in chords]


def found_key(found):
    return [(f.move, f.start, f.length) for f in found]


# Made-up charts in C (plain chord names, no song) and the label of each junction the reading rules must give: where a
# rule must not fire (its old label kept, or none), and where it must
READING_CHARTS: dict[str, list[str | None]] = {
    # rule 3: a diminished chord that does not lead up a half step keeps its own reading
    "Bdim Am": [None],                    # G7/B → Am would be the false ending
    "Fdim C": [None],                     # D♭7/F → C would be the tritone substitution
    "Fm Ddim C": [None, None],            # B♭7/D → C would be the back door
    "Edim Cm": [None],                    # C7/E → Cm would be major turns minor
    "G#dim7 G#dim7/B C": [None, None],    # leads to C, a fourth up: not read as E7
    # rule 2: a slash chord whose bass is not a whole step above a major chord, or a fourth above a minor seventh
    "Bb/G C": [None],                     # G sus → C would be the resolution
    "C#m7/E Am": [None],                  # E sus → Am would be the crying turn
    "Dm/G C": ["no-third"],               # a minor triad over its fourth: the catalogue's own no-third, nothing more
    "Dsus4 Dm": [None],                   # a sus chord takes no dominant's place next to its own root
    "G7sus4 G7sus4/D": [None],            # nor after it: no third arrives, no "held, then let go"
    # rule 1: chords on one root of another family or bass are no held chord
    "G7 G/B C": [None, "resolution"],
    "Am7 Am/C Dm": [None, None],
    # rule 1: the colour change is the move: kept
    "D7 Dm7": ["major-minor"],
    "G7sus4 G7 C": ["sus-release", "resolution"],
    "F Fm6 C": ["minor-fourth", "minor-fourth"],
    "Am Am(maj7) Am7 Am6": ["cliche", "cliche", "cliche"],
    # where the rules fire
    "Fmaj7 E7(#9) E7(b9) Am7": ["two-of-us"] * 3,     # rule 1: E7 held through its colours
    "G7 G7(b9) C": ["resolution"] * 2,                # rule 1
    "Dm7 Dm7/G Cmaj7": ["two-five-one"] * 2,          # rule 2: Dm7/G is G sus
    "Gm7 Gm7/C Fmaj7": ["two-five-iv"] * 2,           # rule 2: Gm7/C is C sus, the soft two-five into IV
    "F/G C": ["no-third"],                            # rule 2 adds the resolution; the no-third names more basses
    "Dm7 Dm7b5/G C": ["two-five-one"] * 2,            # rule 2, half-diminished
    "G#dim Am": ["crying"],                           # rule 3: E7/G♯ → Am
    "G#dim G#dim7 Am": ["crying"] * 2,                # rules 3 and 1: E7 held as E7/G♯ through two colours
    "C C#dim7 Dm": ["passing-dim"] * 2,               # rule 3 adds a dominant for ii; the longer move labels
}


# Made-up charts in C for the bass steps down (I → V/7) and its longer form, the bass walks down (I → V/7 → vi): the
# label of each junction
STEP_CHARTS: dict[str, list[str | None]] = {
    "C G/B E7": ["bass-step", None],                  # the bass steps down, then goes elsewhere (to the dominant's third)
    "Cmaj7 G7/B Dm7": ["bass-step", None],            # with sevenths, then to ii
    "C G/B Am": ["bass-walks", "bass-walks"],         # it goes on to vi: the longer form labels both junctions
    "C Bdim C": ["bass-step", "resolution"],          # B° leading up to C reads as G7/B (rule 3): the bass steps down
    "C G Am": [None, "false-ending"],                 # the bass does not step down (G in root position)
    "C G/D Am": [None, "false-ending"],               # the bass climbs
    "C Bdim Am": [None, None],                        # B° going down stays B°: no dominant over B
}
# Made-up charts in C and what each junction no move covers says (plain_by_junction), None where a move covers it
PLAIN_CHARTS: dict[str, list[str | None]] = {
    "Dm7 F": ["up a 3rd: weak"],
    "Am Dm": ["up a 4th: strong"],
    "Bdim Am": ["down a step: strong"],
    "F F/G": ["the bass moves up a step"],            # F/G reads as G sus, but F → G sus is no move
    "Cm C7": ["minor turns dominant"],
    "Fmaj7 F6": ["the colour changes"],
    "G7 C Em": [None, "up a 3rd: weak"],
    "C G/B E7 Am": [None, "down a 3rd: weak", None],
    "Dm7 N.C. G7": [None, None],                      # a name not read says nothing
}
# Made-up charts in C (plain chord names, no song) and the bass runs each must have (start, chords, down), on the
# chords once merged: where a run must be found (down, up, by half steps, by whole steps, through slash chords only,
# a chord held), and where not (two chords, a leap in the middle, a change of direction, a bass played twice)
BASS_CHARTS: dict[str, list[tuple[int, int, bool]]] = {
    "C G/B Am": [(0, 3, True)],                       # down: the bass walks down's line, a run as well
    "C E7/B Am": [(0, 3, True)],                      # the same bass under other chords
    "Fmaj7 Em7 Dm7 G": [(0, 3, True)],                # down, the roots show it too
    "C Dm Em F": [(0, 4, False)],                     # up by whole steps then a half step
    "C C#dim7 Dm": [(0, 3, False)],                   # up by half steps (the passing diminished's line)
    "Am Am/G Am/F# Am/F": [(0, 4, True)],             # through slash chords only: the root stays
    "C C/B Am F/G": [(0, 4, True)],                   # C B A G, the roots C C A F: in the bass only
    "C C/B Am7/G F": [],                              # C B G F: a leap in the middle
    "C G/B C": [],                                    # the bass turns
    "C G/B G7/B Am": [],                              # a bass played twice (B), though rule 1 holds G
    "C G/B G/B Am": [(0, 3, True)],                   # a chord played twice is one chord held: the run is there
    "C G/B": [],                                      # two chords are no run
    "C G/B G Am": [],                                 # B to G is a leap
    "C Dm Em Dm C": [(0, 3, False), (2, 3, True)],    # up, then down: the turning chord ends one and begins the next
    "Dm7 N.C. Cmaj7 Bm7b5 Am": [(2, 3, True)],        # a name not read breaks a run
}
# Made-up charts in minor keys (plain chord names, no song): (the key's major home, the chart), the label of each
# junction read with the key minor, then read as major. The minor forms where they must be, and not in the same chords
# read as major; a major chart read as minor by mistake changes only where a minor form fits
MINOR_CHARTS: dict[tuple[str, str], tuple[list[str | None], list[str | None]]] = {
    # A minor (home C)
    ("C", "E7 Am7"): (["resolution"], ["crying"]),
    ("C", "E Am"): (["resolution"], ["crying"]),
    ("C", "E7(b9) Am9"): (["resolution"], ["crying"]),
    ("C", "E7 Fmaj7"): (["false-ending"], [None]),
    ("C", "E F"): (["false-ending"], [None]),
    ("C", "Bm7b5 E7 Am7"): (["two-five-one"] * 2, ["two-five-vi"] * 2),
    ("C", "Bdim E Am"): (["two-five-one"] * 2, ["two-five-vi"] * 2),
    ("C", "Am Dm7 E7 Am"): ([None, None, "resolution"], [None, None, "crying"]),
    ("C", "Am F E7 F"): ([None, None, "false-ending"], [None, None, None]),
    # a longer move from the major home: the minor home's still labels the junction it covers, the other is the major's
    ("C", "Fmaj7 E7 Am7"): (["two-of-us", "resolution"], ["two-of-us", "two-of-us"]),
    # the reading rules from the minor home: held, a slash chord as sus, a rootless dominant
    ("C", "E7 E7(b9) Am"): (["resolution"] * 2, ["crying"] * 2),
    ("C", "Bm7/E Am"): (["resolution"], ["crying"]),
    ("C", "G#dim7 Am"): (["resolution"], ["crying"]),
    ("C", "Bm7b5 E7sus4 E7 Am"): ([None, None, "resolution"], [None, None, "crying"]),  # held, then let go: on V of the major home only
    # E♭ minor (home G♭), C♯ minor (home E)
    ("Gb", "Bb7 Ebm7"): (["resolution"], ["crying"]),
    ("Gb", "Bb7 Cbmaj7"): (["false-ending"], [None]),
    ("Gb", "Fm7b5 Bb7 Ebm7"): (["two-five-one"] * 2, ["two-five-vi"] * 2),
    ("E", "D#m7b5 G#7 C#m7"): (["two-five-one"] * 2, ["two-five-vi"] * 2),
    ("E", "G#7 A"): (["false-ending"], [None]),
    # not the minor forms: V going elsewhere, a minor V, a major i
    ("C", "Em Am"): ([None], [None]),
    ("C", "E7 Dm"): ([None], [None]),
    ("C", "E7 A"): ([None], [None]),
    ("C", "E7 Gmaj7"): ([None], [None]),
    # a C major chart read as minor by mistake: G7 C and G7 Am keep their labels; E7 → Am turns the resolution,
    # E7 → F the false ending
    ("C", "Dm7 G7 Cmaj7"): (["two-five-one"] * 2, ["two-five-one"] * 2),
    ("C", "G7 Am"): (["false-ending"], ["false-ending"]),
    ("C", "C E7 Am F G7 C"): ([None, "resolution"] + ["komuro"] * 3, [None, "crying"] + ["komuro"] * 3),
    ("C", "F E7 F"): ([None, "false-ending"], [None, None]),
}


def reading_props(lists, size):
    """The three rules of reading a chart (moves.readings, held, suspended_on_bass, rootless_dominant)."""
    third, seventh, fourth, half = Interval(4), Interval(10), Interval(5), Interval(1)
    # rule 3 on the notes: a diminished triad or seventh chord is a dominant seventh, or its ♭9, a major third below
    # without its root, for every root
    bad = {}
    for r in range(12):
        low = up(PitchClass(r), Interval(8))  # a major third below
        for dim, dom in (("dim", "7"), ("dim7", "7♭9")):
            if {up(PitchClass(r), i) for i in moves.tones(dim)} != {up(low, i) for i in moves.tones(dom)} - {low}:
                bad[(r, dim)] = dom
    report("a diminished triad and seventh chord are the dominant seventh and its ♭9 a major third below, without "
           "that root (every root)", bad, 24)
    # rule 2 on the notes: the bass's fourth and seventh, not its third
    bad = {}
    for r in range(12):
        for q, step in (("", Interval(2)), ("maj7", Interval(2)), ("m7", fourth), ("m7♭5", fourth), ("m9", fourth)):
            bass = up(PitchClass(r), step)
            held_notes = {between(bass, up(PitchClass(r), i)) for i in moves.tones(q)}
            if not {fourth, seventh} <= held_notes or held_notes & {Interval(3), third}:
                bad[(r, q)] = sorted(held_notes)
    report("a major chord over the note a whole step above its root, a minor seventh or half-diminished chord over the "
           "note a fourth above, holds the fourth and the seventh of that bass and not its third (every root)", bad, 60)
    # each rule reads what it says, and no more
    seen = [moves.Seen(Interval(r), moves.family(moves.tones(q)), frozenset(moves.tones(q)), Interval(b))
            for r in range(12) for q in moves.used_qualities() + ["m", "m6", "6", "sus4"] for b in range(12)]
    bad = {}
    for s in seen:
        step = between(PitchClass(s.root), PitchClass(s.bass))
        want = (moves.Reading(s.bass, "suspended", s.bass)
                if s.family == "major" and step == 2 or s.family == "half-diminished" and step == 5
                or s.family == "minor" and seventh in s.tones and step == 5 else None)
        if moves.suspended_on_bass(s) != want:
            bad[("rule 2",) + s[:2] + (s.bass,)] = moves.suspended_on_bass(s)
        for nxt in (None, *range(12)):
            want3 = (moves.Reading(between(PitchClass(4), PitchClass(s.root)), "dominant", s.bass)
                     if s.family == "diminished" and nxt is not None and between(PitchClass(s.root), PitchClass(nxt)) == half
                     else None)
            if moves.rootless_dominant(s, None if nxt is None else Interval(nxt)) != want3:
                bad[("rule 3",) + s[:2] + (nxt,)] = moves.rootless_dominant(s, nxt)
    report("rule 2 reads a suspended chord on the bass exactly where the bass is a whole step above a major chord or a "
           "fourth above a minor seventh or half-diminished one; rule 3 a dominant a major third down exactly where a "
           "diminished chord leads up a half step", bad, len(seen) * 14)
    # rule 1: a chart where no chord shares a reading with the chord after it holds nothing: every move covers as many
    # chords as it has (merging held chords changes nothing there)
    bad, plain = {}, 0
    for k, chords in enumerate(lists):
        heard = moves.readings([moves._seen(0, c) for c in chart(chords, 0)])
        if any(set(a) & set(b) for a, b in zip(heard, heard[1:])):
            continue
        plain += 1
        found = moves.find(chart(chords, 0), 0)
        if any(f.length != size[f.move] for f in found):
            bad[k] = found_key(found)
    report("in a chart with no chord held through its colours, every move found covers as many chords as it has", bad,
           plain)
    # the made-up charts: where each rule must not fire, and where it must
    bad = {}
    for text, want in READING_CHARTS.items():
        got = [covering[0].move if covering else None for covering in moves.names_by_junction(text.split(), 0)[0]]
        if got != want:
            bad[text] = got
    report("made-up charts in C: no rule fires where it must not (the old label kept), each fires where it must",
           bad, len(READING_CHARTS))
    bad = {}
    for text, want in STEP_CHARTS.items():
        got = [covering[0].move if covering else None for covering in moves.names_by_junction(text.split(), 0)[0]]
        if got != want:
            bad[text] = got
    report("made-up charts in C: the bass steps down where it does and goes elsewhere, walks down where it goes on to "
           "vi, neither where it does not step down", bad, len(STEP_CHARTS))
    # a junction no move covers says what moves, apart from the labels: the made-up charts, then the seeded lists
    bad = {text: got for text, want in PLAIN_CHARTS.items() if (got := moves.names_plain_by_junction(text.split(), 0)) != want}
    for k, chords in enumerate(lists):
        labels, plain = moves.by_junction(chart(chords, 0), 0), moves.plain_by_junction(chart(chords, 0), 0)
        if len(plain) != len(labels) or any(bool(covering) == (words is not None) for covering, words in zip(labels, plain)):
            bad[k] = (found_key([c[0] for c in labels if c]), plain)
    report("every junction no move covers, and no other, says what moves (the root move and strong or weak; the bass, "
           "the family or the colour when the root stays): made-up charts, seeded lists", bad, len(PLAIN_CHARTS) + len(lists))


def stepping_lists(n, seed):
    """Seeded lists of chords up from home whose basses mostly step (a half or whole step up or down, often the same way
    as the step before, now and then the same note or a leap), the chords of the catalogue's qualities over that bass
    (a chord of the list repeated now and then): where bass runs are."""
    rng = random.Random(seed)
    qualities = moves.used_qualities()
    out = []
    for _ in range(n):
        bass, step, chords = rng.randrange(12), 1, []
        for i in range(rng.randint(2, 8)):
            if i:
                step = step if rng.random() < 0.5 else rng.choice((1, 2, 11, 10, 1, 11, 0, 5, 7, 3))
                bass = (bass + step) % 12
            root = (bass - rng.choice((0, 4, 7))) % 12
            chord = moves.Chord(Interval(root), rng.choice(qualities), None if root == bass else Interval(bass))
            chords += [chord] * (2 if rng.random() < 1 / 6 else 1)
        out.append(chords)
    return out


def bass_props(lists):
    """Bass runs (moves.bass_runs): what a run is, on seeded lists; where its words go; the made-up charts."""
    stepping = stepping_lists(300, 5)
    bad_steps, bad_max, bad_apart, bad_notes, bad_words, runs_n, words_n = {}, {}, {}, {}, {}, 0, 0
    for k, chords in enumerate(lists + stepping):
        for t in (0, 3):
            home = PitchClass(t)
            ch = chart(chords, home)
            seen = [s for s, _, _ in moves._merge([moves._seen(home, c) for c in ch])]
            ways = [moves.step_down(a.bass, b.bass) for a, b in zip(seen, seen[1:])]
            runs = moves.bass_runs(ch, home)
            runs_n += len(runs)
            for r in runs:
                if r.length < 3 or any(w is not r.down for w in ways[r.start:r.start + r.length - 1]):
                    bad_steps[(k, t)] = runs
                if (r.start and ways[r.start - 1] is r.down) or (r.start + r.length - 1 < len(ways)
                                                                  and ways[r.start + r.length - 1] is r.down):
                    bad_max[(k, t)] = runs
                if list(r.notes) != [s.bass for s in seen[r.start:r.start + r.length]]:
                    bad_notes[(k, t)] = runs
                # its words say its way: a run down falls, a run up rises
                if not moves.run_words(r, home).startswith("the bass line " + ("falls" if r.down else "rises")):
                    bad_notes[(k, t, "words")] = moves.run_words(r, home)
            if any(b.start < a.start + a.length - 1 for a, b in zip(runs, runs[1:])):
                bad_apart[(k, t)] = runs
            # every two junctions in a row stepping the same way are inside a run
            inside = {j for r in runs for j in range(r.start, r.start + r.length - 1)}
            if any(a is not None and a is b and not {j, j + 1} <= inside for j, (a, b) in enumerate(zip(ways, ways[1:]))):
                bad_max[(k, t, "missed")] = runs
            # the words: the run's exactly where a junction inside a run has words, after the words without runs
            plain, bare = moves.plain_by_junction(ch, home), moves.plain_by_junction(ch, home, runs=False)
            for j, (w, b) in enumerate(zip(plain, bare)):
                run = next((r for r in runs if r.start <= j < r.start + r.length - 1), None)
                want = b if b is None or run is None else f"{b}; {moves.run_words(run, home)}"
                words_n += want != b
                if w != want:
                    bad_words[(k, t, j)] = (w, want)
    n = 2 * (len(lists) + len(stepping))
    report(f"every junction of a bass run steps its way, a run has three chords or more ({runs_n} runs in seeded lists, "
           "two keys)", bad_steps, n)
    report("bass runs are maximal: the junctions just before and after do not step its way, and every two junctions in "
           "a row stepping the same way are inside one", bad_max, n)
    report("two bass runs share no junction", bad_apart, n)
    report("a run's notes are the basses of its chords, once merged, and its words say falls for a run down, rises "
           "for one up", bad_notes, n)
    report(f"a junction inside a bass run that no move covers adds the run's words after its plain words, and no other "
           f"junction changes ({words_n} gain them)", bad_words, sum(len(c) - 1 for c in lists + stepping) * 2)
    bad = {}
    for text, want in BASS_CHARTS.items():
        got = [(r.start, r.length, r.down) for r in moves.names_bass_runs(text.split(), 0)]
        if got != want:
            bad[text] = got
    report("made-up charts in C: bass runs down, up, by half and whole steps, in the bass only, over a chord held; none "
           "over two chords, a leap, a turn, a bass played twice, a name not read", bad, len(BASS_CHARTS))
    # in the words: a run is never named as the moves of the catalogue on the bass
    bad = {w: "names a move" for w in moves.RUN_WORDS
           if any(m.name.lower() in w for m in moves.CATALOGUE) or "walk" in w or "steps down" in w}
    report("a run's words are not the names of the bass walks down nor the bass steps down", bad, len(moves.RUN_WORDS))


# Made-up charts in C (plain chord names, no song) and the words of each junction's tendency tones (moves.tendency_words
# with no chord's names: C's usual names, sharps)
TENDENCY_CHARTS: dict[str, list[list[str]]] = {
    "G7 C": [["the leading note B rises to C", "the seventh F falls to E"]],
    "G7 Cmaj7": [["the leading note B rises to C", "the seventh F falls to E"]],    # resolving is tested before staying
    "G7 Cm": [["the leading note B rises to C", "the seventh F falls to D♯"]],     # a whole step to a minor third
    "Dm7 G7 Cmaj7": [["the seventh C falls to B"], ["the leading note B rises to C", "the seventh F falls to E"]],
    "G9 C": [["the leading note B rises to C", "the seventh F falls to E", "the ninth A falls to G"]],
    "E7(b9) Am": [["the leading note G♯ rises to A", "the seventh D falls to C", "the ninth F falls to E"]],
    "G13 C": [["the leading note B rises to C", "the seventh F falls to E", "the thirteenth E leaps down to C"]],
    "G13 Am": [["the leading note B rises to C", "the seventh F falls to E", "the thirteenth E stays"]],
    "G7#5 C": [["the leading note B rises to C", "the seventh F falls to E", "the raised fifth D♯ rises to E"]],
    "Caug F": [["the raised fifth G♯ rises to A"]],
    "Caug Fm": [["the raised fifth G♯ stays"]],                                     # A♭ is G♯: the same note
    "Gsus4 G": [["the fourth C falls to B"]],
    "Gsus4 Gm": [["the fourth C falls to A♯"]],
    "G7sus4 C": [["the seventh F falls to E", "the fourth C stays"]],                # the dominant's eleventh
    "Csus4 F": [["the fourth F stays"]],
    "C#dim7 Dm": [["the leading note C♯ rises to D", "the seventh A♯ falls to A"]],
    "Bdim C": [["the leading note B rises to C"]],
    "Bdim E Am": [[], []],                                                          # a ii°: its root leads nowhere
    "C7 G": [["the leading note E does not resolve", "the seventh A♯ does not resolve"]],
    "Db7 C": [["the leading note B rises to C", "the seventh F falls to E"]],         # the tritone substitution
    "Db7 Cmaj7": [["the leading note B rises to C", "the seventh F falls to E"]],
    "Bb7 C": [["the leading note D does not resolve", "the seventh G♯ falls to G"]],  # the back door: no swap
    "C F G Am": [[], [], []],                                                       # triads: no tendency tone
    "Am7 Am7 D7": [["the seventh G falls to F♯"]],                                  # a chord held is merged
    "G7 N.C. C": [[], []],                                                          # a name not read says nothing
    "C7(#11) F": [[]],                                                              # notes not known: nothing
}

# Junctions of two chords in C (root, quality, bass up from C) and their words with each note named by its chord
# (moves.chord_tendency_words): the tone by the chord before's names, the note it goes to by the chord after's
SPELLED_JUNCTIONS: list[tuple[tuple[int, str, int | None], tuple[int, str, int | None], list[str]]] = [
    ((0, "7", None), (5, "", None), ["the leading note E rises to F", "the seventh B♭ falls to A"]),
    ((7, "7", None), (0, "m7", None), ["the leading note B rises to C", "the seventh F falls to E♭"]),
    ((7, "7♭9", None), (0, "", None), ["the leading note B rises to C", "the seventh F falls to E", "the ninth A♭ falls to G"]),
    ((5, "m7", None), (10, "", None), ["the seventh E♭ falls to D"]),
    ((9, "m(maj7)", None), (9, "m7", None), ["the seventh G♯ falls to G"]),
    ((9, "m7", None), (9, "m6", None), ["the seventh G falls to F♯"]),
    ((9, "m7", None), (8, "m7", None), ["the seventh G falls to G♭"]),
    ((8, "m7", None), (7, "m7", None), ["the seventh G♭ falls to F"]),
    ((1, "dim7", None), (2, "m7", None), ["the leading note C♯ rises to D", "the seventh B♭ falls to A"]),
    ((1, "7", None), (0, "", None), ["the leading note B rises to C", "the seventh F falls to E"]),
    ((11, "dim", None), (4, "", None), []),
    ((0, "", None), (7, "", 11), []),
]


def tendency_props(lists):
    """Tendency tones (moves.tendencies): the catalogue's points, what each outcome means, the junctions, the charts."""
    # every point of the catalogue whose start the rule calls a tendency tone comes out resolved onto the point's end, but
    # where the move takes it against its tendency: Major turns minor's D7 → Dm, the leading note F♯ sinking to F
    against = {("major-minor", "sev"), ("major-minor", "col")}
    bad, n = {}, 0
    for m in moves.CATALOGUE + moves.MINOR_FORMS:
        for level in moves.LEVELS:
            seen = [moves._seen(moves.HOME, c) for c in chart(m.at(level), moves.HOME)]
            for p in m.points:
                got = [t for t in moves.tendencies(seen[p.junction], seen[p.junction + 1]) if t.note == p.start]
                n += bool(got)
                if got and any(t.outcome == "resolves" and t.to == p.end for t in got) == ((m.id, level) in against):
                    bad[(m.id, level, p)] = got
    report(f"every point of the catalogue that starts on a tendency tone resolves to the point's end ({n} of them, "
           "three levels, the minor forms with them), but Major turns minor's leading note, taken down (sevenths, colour)",
           bad, n)
    # what each outcome is, written apart from moves._expected: the steps of each kind, the notes of the two chords
    steps = {"leading note": (1,), "raised fifth": (1,), "seventh": (11, 10), "ninth": (11, 10)}
    bad, n = {}, 0
    for k, chords in enumerate(lists):
        for t in (0, 5):
            home = PitchClass(t)
            seen = [s for s, _, _ in moves._merge([moves._seen(home, c) for c in chart(chords, home)])]
            for a, b in zip(seen, seen[1:]):
                na = {(a.root + i) % 12 for i in a.tones} | {a.bass}
                nb = {(b.root + i) % 12 for i in b.tones} | {b.bass}
                for x in moves.tendencies(a, b):
                    n += 1
                    if x.kind == "fourth":
                        want = [(b.root + th) % 12 for th in (4, 3) if b.root == a.root and th in b.tones]
                    elif x.kind == "thirteenth":
                        want = [b.root] if (x.note - b.root) % 12 in (3, 4) else []
                    else:
                        want = [(x.note + d) % 12 for d in steps[x.kind]]
                    hit = [y for y in want if y in nb]
                    right = x.note in na and (
                        (x.outcome == "resolves" and hit and x.to == hit[0])
                        or (x.outcome == "stays" and not hit and x.note in nb and x.to == x.note)
                        or (x.outcome == "does not resolve" and not hit and x.note not in nb and x.to is None))
                    if not right:
                        bad[(k, t, a, b)] = x
    report(f"a tendency tone is a note of its chord; it resolves to the first note of its kind's step the next chord "
           f"holds, else stays when the next chord holds it, else does not resolve ({n} on seeded lists, two keys)", bad, n)
    # the kinds, written apart from moves.tendency_tones: on every set of intervals, before every root move and none
    bad = {}
    for mask in range(2 ** 12):
        t = {p for p in range(12) if mask >> p & 1}
        fam = moves.family([Interval(p) for p in t])
        for d in [None, *range(12)]:
            sub = fam == "dominant" and d == 11          # the tritone substitute falls a half step: the roles exchanged
            want = ([("leading note", 4)] * (fam == "dominant" and not sub and 4 in t)
                    + [("leading note", 10)] * (sub and 10 in t)
                    + [("leading note", 0)] * (fam == "diminished" and d == 1 and 0 in t)
                    + [("seventh", 4)] * (sub and 4 in t)
                    + [("seventh", i) for i in (10, 11) if i in t and not (sub and i == 10)]
                    + [("seventh", 9)] * (fam == "diminished" and 9 in t and not {10, 11} & t)
                    + [("ninth", i) for i in (1, 2) if fam == "dominant" and i in t]
                    + [("fourth", 5)] * (fam == "suspended" and 5 in t) + [("thirteenth", 9)] * (fam == "dominant" and 9 in t)
                    + [("raised fifth", 8)] * (fam in ("dominant", "augmented") and 8 in t and 7 not in t))
            got = moves.tendency_tones([Interval(p) for p in t], None if d is None else Interval(d))
            if got != want:
                bad[(tuple(sorted(t)), d)] = got
    report("the tendency tones of every set of intervals, before every root move and none, are the six kinds' (by "
           "family; a dominant falling a half step read as the tritone substitute, a diminished root leading only up a "
           "half step)", bad, 2 ** 12 * 13)
    # the tritone substitute falling a half step says what the dominant a tritone away says into the same chord, in
    # every key, into major, minor, major seventh, minor seventh and dominant seventh chords
    bad = {}
    for t in range(12):
        home = PitchClass(t)
        for q in ("", "maj7", "m", "m7", "7"):
            target = moves._seen(home, (home, q, None))
            sub = moves.tendencies(moves._seen(home, (up(home, Interval(1)), "7", None)), target)
            dom = moves.tendencies(moves._seen(home, (up(home, Interval(7)), "7", None)), target)
            if sub != dom or [x.kind for x in sub] != ["leading note", "seventh"]:
                bad[(t, q)] = (sub, dom)
    report("the tritone substitute (D♭7 → C) gives the dominant's tendency tones (G7 → C): the leading note up, the "
           "seventh down, in 12 keys into five qualities", bad, 12 * 5)
    # the junctions line up with by_junction's and plain_by_junction's; the same in every key; nothing next to a name not
    # read or whose notes are not known
    bad_line, bad_key = {}, {}
    for k, chords in enumerate(lists):
        ch = chart(chords, PitchClass(0))
        got = moves.tendencies_by_junction(ch, PitchClass(0))
        if not len(got) == len(moves.by_junction(ch, PitchClass(0))) == len(moves.plain_by_junction(ch, PitchClass(0))):
            bad_line[k] = got
        for t in (3, 8):
            if moves.tendencies_by_junction(chart(chords, PitchClass(t)), PitchClass(t)) != got:
                bad_key[(k, t)] = t
    report("the tendency tones' junctions line up with by_junction's and plain_by_junction's (held chords merged)",
           bad_line, len(lists))
    report("moving every chord and the home by the same distance gives the same tendency tones (up from home)", bad_key,
           2 * len(lists))
    unknown = moves._seen_name(PitchClass(0), "C7(#11)")
    pairs = [(unknown, moves._seen(PitchClass(0), (PitchClass(5), "", None))),
             (moves._seen(PitchClass(0), (PitchClass(7), "7", None)), unknown)]
    report("a chord whose notes are not known (a name no table holds) says nothing, before or after",
           {(str(a), str(b)): moves.tendencies(a, b) for a, b in pairs if moves.tendencies(a, b)}, 2)
    bad = {}
    for text, want in TENDENCY_CHARTS.items():
        got = [[moves.tendency_words(t, PitchClass(0)) for t in ts]
               for ts in moves.names_tendencies_by_junction(text.split(), PitchClass(0))]
        if got != want:
            bad[text] = got
    report("made-up charts in C: the leading note, the seventh (to a major and a minor third), the ninth, the thirteenth, "
           "the raised fifth, the fourth (resolved, staying), the diminished chord (leading up, and a ii° leading "
           "nowhere), the tritone substitution, unresolved ones, a chord held, a name not read", bad, len(TENDENCY_CHARTS))
    bad = {}
    for a, b, want in SPELLED_JUNCTIONS:
        ca, cb = (moves.Chord(Interval(r), q, None if x is None else Interval(x)) for r, q, x in (a, b))
        got = moves.chord_tendency_words("C", ca, cb)
        if got != want:
            bad[(a, b)] = got
    # in every key, each note of the words is one the key's names or the chord's names give it, the tone by the chord
    # before's, the note it goes to by the chord after's (moves.note_names), on the catalogue's chords
    for m in moves.CATALOGUE + moves.MINOR_FORMS:
        for level in moves.LEVELS:
            for k, name in enumerate(moves.KEYS):
                home = PitchClass(k)
                chords = [c if m in moves.CATALOGUE else moves.Chord(up(moves._note(moves.MINOR_HOME), c.root), c.quality,
                                                                     None if c.bass is None else up(moves._note(moves.MINOR_HOME), c.bass))
                          for c in m.at(level)]
                for ca, cb in zip(chords, chords[1:]):
                    na, nb = moves.note_names(name, ca), moves.note_names(name, cb)
                    usual = moves._usual(name)
                    a, b = (moves._seen(home, (up(home, c.root), c.quality, None if c.bass is None else up(home, c.bass)))
                            for c in (ca, cb))
                    for x, w in zip(moves.tendencies(a, b), moves.chord_tendency_words(name, ca, cb)):
                        tone = na.get(up(home, x.note)) or usual[up(home, x.note)]
                        if not w.startswith(f"the {x.kind} {tone} ") or (
                                x.to is not None and x.outcome == "resolves"
                                and not w.endswith(" " + (nb.get(up(home, x.to)) or usual[up(home, x.to)]))):
                            bad[(m.id, level, name, str(ca), str(cb))] = w
    report("each note of the words is named by its chord: the tendency tone by the chord before's names, the note it "
           "goes to by the chord after's (C7 → F: B♭ falls to A); the catalogue's chords in the 12 keys", bad,
           len(SPELLED_JUNCTIONS))
    # in the words: none is a move's name, and no 'guide tone' (a term of neither book read)
    bad = {w: "a move's name" for w in [*moves.TENDENCY_KINDS, *moves.TENDENCY_VERBS.values()]
           if any(m.name.lower() in w for m in moves.CATALOGUE) or "guide tone" in w}
    report("the tendency tones' words name no move and say no 'guide tone'", bad, len(moves.TENDENCY_KINDS) * 2)


# Made-up charts in C (plain chord names, no song) and each chord's applied kind (moves.names_applied_by_chord): "V" the
# applied dominant, "sub" the tritone substitute, "back" the backdoor dominant, "ii" the applied ii, None a chord left
APPLIED_CHARTS: dict[str, list[str | None]] = {
    "Cmaj7 Am7 D7 Gm7 C7 Fmaj7": [None, "ii", "V", "ii", "V", None],         # a chain, Cmaj7 and Fmaj7 left
    "Cmaj7 Am7 Ab7 Gm7 Gb7 Fmaj7": [None, "ii", "sub", "ii", "sub", None],   # the same with tritone substitutes
    "Em7 A7 Dm7 G7 C": ["ii", "V", "ii", "V", None],                         # the turnaround's chain of ii-Vs
    "Dm7 Db7 C": ["ii", "sub", None],
    "Abm7 Db7 C": ["ii", "sub", None],                                       # the substitute's own ii
    "Am7 Dm9 Db7b5 C": [None, "ii", "sub", None],                            # a partial tritone substitution, 7♭5
    "Fm7 Bb7 C": ["ii", "back", None],
    "Fm7 Bb7 Cm": ["ii", None, None],                                        # no backdoor dominant into a minor chord
    "G7 Am": [None, None],                                                   # the false ending
    "Dm7 G7": ["ii", None],                                                  # a ii-V that does not resolve
    "G7 Dm7 G7 C": [None, "ii", "V", None],                                  # the first G7 left
    "C Am Dm G C": [None, None, "ii", "V", None],                            # triads: only V of the home, and its ii
    "C F G C": [None, None, "V", None],
    "E Am": ["V", None], "D G": ["V", None], "A Dm": ["V", None],            # triads with a note outside the key
    "C F": [None, None], "Em Am": [None, None],
    "Cmaj7 Fmaj7 Bbmaj7 Ebmaj7": [None, None, None, None],                   # maj7 chords a fourth apart
    "Dm7/G C": ["V", None], "F/G C": ["V", None], "G7sus4 C": ["V", None],   # rule 2: suspended dominants
    "Am7 Dm7/G C": [None, "V", None],                                        # not the ii of Dm7/G's own Dm7
    "C/Bb F": ["V", None], "C/E F": [None, None],                            # a bass outside the key, and inside
    "Bm7b5 E7 Am": ["ii", "V", None],                                        # the minor two-five-one
    "Bdim C": ["V", None], "G#dim7 Am": ["V", None],                         # rule 3: dominants without their root
    "C7 F7 C7 G7 F7 C": ["V", None, None, None, None, None],                 # every chord dominant: one read
    "Dm7 N.C. G7 C": [None, None, "V", None],                                # a name not read is no applied chord
}
APPLIED_SHORT = {"applied dominant": "V", "tritone substitute": "sub", "backdoor dominant": "back", "applied ii": "ii"}
# Shapes put before a chord, as (distance up from the chord's root, quality), with their kinds, written apart from the
# rule; the backdoor dominant only before a major chord
APPLIED_SHAPES = [
    ([(7, "7")], ["V"]), ([(2, "m7"), (7, "7")], ["ii", "V"]), ([(2, "m7♭5"), (7, "7")], ["ii", "V"]),
    ([(7, "7sus4")], ["V"]), ([(1, "7")], ["sub"]), ([(1, "7♭5")], ["sub"]), ([(2, "m7"), (1, "7")], ["ii", "sub"]),
    ([(8, "m7"), (1, "7")], ["ii", "sub"]), ([(5, "m7"), (10, "7")], ["ii", "back"]),
    ([(4, "m7"), (9, "7"), (2, "m7"), (7, "7")], ["ii", "V", "ii", "V"]),
]


def applied_props(lists):
    """Applied chords (moves.applied_by_chord): shapes nested in 12 keys, the lists, the loop, maj7 chains, the words."""
    def kinds(found):
        return [None if a is None else APPLIED_SHORT[a.kind] for a in found]

    # every shape before a chord of five qualities, and a second shape before the first one's first chord, in 12 keys:
    # each chord applied with the kind written above, each to the chord right after it, the target alone left
    bad, n = {}, 0
    for t in range(12):
        home = PitchClass(t)
        for root in range(0, 12, 5):
            for q in ("", "maj7", "m", "m7", "7"):
                for s1, k1 in APPLIED_SHAPES:
                    if "back" in k1 and q not in ("", "maj7"):
                        continue
                    target = moves.Chord(Interval(root), q)
                    one = [moves.Chord(up(target.root, Interval(d)), sq) for d, sq in s1]
                    for s2, k2 in [([], []), *APPLIED_SHAPES]:
                        if "back" in k2:  # the first chord of a shape is never a major chord
                            continue
                        two = [moves.Chord(up(one[0].root, Interval(d)), sq) for d, sq in s2]
                        chords = two + one + [target]
                        got = moves.applied_by_chord(chart(chords, home), home)
                        n += 1
                        if kinds(got) != k2 + k1 + [None] or any(a and a.to != i + 1 for i, a in enumerate(got)):
                            bad[(t, root, q, str(s1), str(s2))] = kinds(got)
    report("ten shapes of applied chords (V7, V7sus4, ii-V, iiø-V, tritone substitutes, 7♭5, with their ii, the backdoor "
           "dominant with its ii, a chain of two ii-Vs) before chords of five qualities on three roots, a second shape "
           "nested before the first, in 12 keys: each chord applied to the next with its kind, the target alone left",
           bad, n)
    # the lists line up with by_junction's (one more: a chord per chord, held chords merged), each points to the chord
    # right after it (the first for the last, with the loop), the last left without the loop; the same in every key;
    # the chords from any chord on read as they read alone (what stands in front changes nothing after it)
    bad_line, bad_to, bad_key, bad_suffix = {}, {}, {}, {}
    cases = 0
    for k, chords in enumerate(lists):
        ch = chart(chords, PitchClass(0))
        got, looped = moves.applied_by_chord(ch, PitchClass(0)), moves.applied_by_chord(ch, PitchClass(0), loop=True)
        if not len(got) == len(looped) == len(moves.by_junction(ch, PitchClass(0))) + 1:
            bad_line[k] = got
        if got[-1] is not None or any(a and a.to != i + 1 for i, a in enumerate(got)) or any(
                a and a.to != (i + 1) % len(looped) for i, a in enumerate(looped)):
            bad_to[k] = (got, looped)
        for t in (3, 8):
            if moves.applied_by_chord(chart(chords, PitchClass(t)), PitchClass(t)) != got:
                bad_key[(k, t)] = t
        merged = [x for x, _, _ in moves._merge([moves._seen(PitchClass(0), c) for c in ch])]
        whole = moves._applied(merged, False)
        for i in range(1, len(merged)):
            cases += 1
            if [a and (a.kind, a.to) for a in moves._applied(merged[i:], False)] != \
                    [a and (a.kind, a.to - i) for a in whole[i:]]:
                bad_suffix[(k, i)] = i
    report("the applied chords line up with by_junction's junctions (a chord per chord, held chords merged)",
           bad_line, len(lists))
    report("an applied chord is applied to the chord right after it (the first, for the last chord read as a loop); "
           "without the loop the last chord is left", bad_to, len(lists))
    report("moving every chord and the home by the same distance gives the same applied chords", bad_key, 2 * len(lists))
    report("the chords from any chord on read as they read alone: chords put in front change nothing after them",
           bad_suffix, cases)
    # read as a loop, a ii-V at the end is applied to the first chord; without the loop its V is left
    bad = {}
    for t in range(12):
        home = PitchClass(t)
        for q in ("", "maj7", "m", "m7", "7"):
            chords = [moves.Chord(Interval(0), q), moves.Chord(Interval(5), "maj7"), moves.Chord(Interval(2), "m7"),
                      moves.Chord(Interval(7), "7")]
            got = moves.applied_by_chord(chart(chords, home), home, loop=True)
            plain_ = moves.applied_by_chord(chart(chords, home), home)
            first = "V" if q == "7" else None  # C7 before Fmaj7 is its applied dominant
            if kinds(got) != [first, None, "ii", "V"] or got[3].to != 0 or kinds(plain_) != [first, None, "ii", None]:
                bad[(t, q)] = (kinds(got), kinds(plain_))
    report("read as a loop, a final ii-V is applied to the first chord (I IVmaj7 ii7 V7 and four other first chords, 12 "
           "keys); without the loop its V7 is left", bad, 12 * 5)
    # a chain of maj7 chords a fourth apart, of two to six chords, from every root in 12 keys: no applied chord
    bad = {}
    for t in range(12):
        for r in range(12):
            for length in range(2, 7):
                chords = [moves.Chord(Interval((r + 5 * i) % 12), "maj7") for i in range(length)]
                for loop in (False, True):
                    got = moves.applied_by_chord(chart(chords, PitchClass(t)), PitchClass(t), loop)
                    if any(got):
                        bad[(t, r, length, loop)] = kinds(got)
    report("maj7 chords a fourth apart (Cmaj7 Fmaj7 B♭maj7 ...: I → IV), two to six, every root, 12 keys, as a loop "
           "too: no applied chord", bad, 12 * 12 * 5 * 2)
    bad = {}
    for text_, want in APPLIED_CHARTS.items():
        got = kinds(moves.names_applied_by_chord(text_.split(), PitchClass(0)))
        if got != want:
            bad[text_] = got
    report("made-up charts in C: chains of ii-Vs and their tritone substitutes, the backdoor dominant (not into a minor "
           "chord), the false ending, a ii-V that does not resolve, triads (V of the home, notes outside the key), maj7 "
           "chords a fourth apart, the reading rules, the blues' dominants, a name not read", bad, len(APPLIED_CHARTS))
    # 7♭5 as charts write it, a dominant: its notes and family
    bad = {}
    for text_ in ("E7b5", "E7(b5)", "E7♭5", "Db7b5"):
        name = chordname.read(text_)
        if name is None or moves.name_family(name) != "dominant" or moves.name_tones(name) != set(moves.tones("7♭5")) \
                or [int(i) for i in moves.tones("7♭5")] != [0, 4, 6, 10]:
            bad[text_] = None if name is None else (moves.name_family(name), moves.name_tones(name))
    report("7♭5 read from the ways charts write it: the notes 1 3 ♭5 ♭7, a dominant", bad, 4)
    # the words and the guide's line: no move's name, none of the terms the sources read do not use; the chords named
    banned = ("approach chord", "backcycling", "related ii", "skeleton", "guide tone")
    words = [*moves.APPLIED_WORDS.values(), *moves.APPLIED_MARKS.values(), moves.LEFT_WORDS]
    bad = {w: "a move's name or a term no source read uses" for w in words
           if any(m.name.lower() in w.lower() for m in moves.CATALOGUE + moves.MINOR_FORMS) or any(b in w.lower() for b in banned)}
    for k in moves.KEYS:
        chords = [moves.Chord(Interval(0), "maj7"), moves.Chord(Interval(9), "m7"), moves.Chord(Interval(2), "7"),
                  moves.Chord(Interval(7), "m7"), moves.Chord(Interval(0), "7"), moves.Chord(Interval(5), "maj7")]
        names_ = [moves.spelled(k, c) for c in chords]
        got = moves.chord_applied_words(k, chords, short=True)
        want = [None, f"ii of {names_[2]}", f"V of {names_[3]}", f"ii of {names_[4]}", f"V of {names_[5]}", None]
        if got != want or moves.chord_left_words(k, chords) != f"{moves.LEFT_WORDS}: {names_[0]} {names_[5]}":
            bad[k] = (got, moves.chord_left_words(k, chords))
    report("the applied chords' words name no move and use none of 'approach chord', 'backcycling', 'related ii', "
           "'skeleton', 'guide tone'; the guide's marks and line name the chords as spelled, in the 12 keys", bad,
           len(words) + 12)


# Made-up charts in C read across (moves.names_applied_across): each chord's kind, as APPLIED_CHARTS writes it, and the
# index of the chord it is applied to, None for a chord left
ACROSS_CHARTS: dict[str, list[tuple[str, int] | None]] = {
    "D7 Dm7 G7 C": [("V", 2), ("ii", 2), ("V", 3), None],                    # D7 the V of G7, across Dm7
    "A7 Am7 D7 Dm7 G7 C": [("V", 2), ("ii", 2), ("V", 4), ("ii", 4), ("V", 5), None],
    "G7 Dm7 G7 C": [("V", 3), ("ii", 2), ("V", 3), None],                    # the first G7 applied to C
    "Db7 Dm7 G7 C": [("sub", 3), ("ii", 2), ("V", 3), None],                 # a tritone substitute across two chords
    "Bb7 Fm7 Bb7 C": [("back", 3), ("ii", 2), ("back", 3), None],            # the backdoor dominant across its ii
    "Dm7 Am7 D7 G7 C": [("ii", 3), ("ii", 2), ("V", 3), ("V", 4), None],     # the ii of G7, across Am7 D7
    "Dm7 Am7 D7 G7sus4 C": [("ii", 3), ("ii", 2), ("V", 3), ("V", 4), None],  # measured from G7sus4's G sus
    "C D7 E7 Am": [None, None, ("V", 3), None],                              # the chain ends at Am, left
    "D7 Am G7 C": [None, None, ("V", 3), None],                              # never across a chord left (Am)
    "Cmaj7 Am7 D7 Gm7 C7 Fmaj7": [None, ("ii", 2), ("V", 3), ("ii", 4), ("V", 5), None],   # as the one pass
    "G7 Am": [None, None],                                                   # the false ending: nothing new
    "D7 G7 Am": [("V", 1), None, None],                                      # nor across the false ending
    "Fmaj7 Dm7 G7 C": [None, ("ii", 2), ("V", 3), None],                     # a maj7 chord never a dominant
    "Dm7 G7": [("ii", 1), None],
}
# The same read as a loop: a target round the end, and a chord never tried against itself
ACROSS_LOOPS: dict[str, list[tuple[str, int] | None]] = {
    "Dm7 G7 C D7": [("ii", 1), ("V", 2), None, ("V", 1)],                    # D7 the V of G7, across Dm7, round the end
    "Dm7 G7": [("ii", 1), None],                                             # G7 never tried against itself
    "Dm7 G7 Cmaj7 A7": [("ii", 1), ("V", 2), None, ("V", 0)],                # A7 the V of Dm7, the first chord
}


def across_props(lists):
    """A chord applied to a chord not next to it (moves.applied_across): it extends applied_by_chord, the chords between
    a chord and its target applied to it themselves, shapes in 12 keys, the lists, loops, a minor key, the words."""
    def kinds(found):
        return [None if a is None else (APPLIED_SHORT[a.kind], a.to) for a in found]

    rng = random.Random(53)
    shapes = [[(2, "7"), (2, "m7"), (7, "7")], [(7, "7"), (2, "m7"), (7, "7")], [(1, "7"), (2, "m7"), (7, "7")],
              [(9, "7"), (9, "m7"), (2, "7"), (2, "m7"), (7, "7")], [(2, "m7"), (9, "m7"), (2, "7"), (7, "7")]]
    shaped = []
    for _ in range(300):
        chords = []
        for _ in range(rng.randint(1, 3)):
            target = moves.Chord(Interval(rng.randrange(12)), rng.choice(("", "maj7", "m", "m7", "7")))
            chords += [moves.Chord(up(target.root, Interval(d)), q) for d, q in rng.choice(shapes)] + [target]
        shaped.append(chords)
    every = lists + shaped
    # where the one pass gives a kind, the same kind, applied to the next chord; as a line, a loop, the key major or minor
    bad, n, gained = {}, 0, 0
    for k, chords in enumerate(every):
        for t in (0, 7):
            ch = chart(chords, PitchClass(t))
            for loop in (False, True):
                for minor in (False, True):
                    one = moves.applied_by_chord(ch, PitchClass(t), loop, minor)
                    got = moves.applied_across(ch, PitchClass(t), loop, minor)
                    n += 1
                    gained += sum(a is None and b is not None for a, b in zip(one, got, strict=True))
                    if len(got) != len(one) or any(a is not None and b != (a.kind, (i + 1) % len(one))
                                                   for i, (a, b) in enumerate(zip(one, got))):
                        bad[(k, t, loop, minor)] = (kinds(one), kinds(got))
    report(f"read across, every chord the one pass applies keeps its kind, applied to the next chord ({gained} chords "
           f"gain one), on the seeded lists and 300 lists of chords applied across others, two keys, line and loop, "
           f"major and minor", bad, n)
    # as a line: every target later, the last chord left, and every chord strictly between a chord and its target
    # applied, following the targets, to that same target
    bad_between, bad_last, bad_key, bad_suffix, cases = {}, {}, {}, {}, 0
    for k, chords in enumerate(every):
        ch = chart(chords, PitchClass(0))
        for minor in (False, True):
            got = moves.applied_across(ch, PitchClass(0), minor=minor)
            if got and got[-1] is not None:
                bad_last[(k, minor)] = kinds(got)
            for i, a in enumerate(got):
                if a is None:
                    continue
                if a.to <= i:
                    bad_between[(k, minor, i)] = "a target not later"
                    continue
                for m in range(i + 1, a.to):
                    j: int | None = m
                    while j is not None and j < a.to:
                        nxt = got[j]
                        j = None if nxt is None else nxt.to
                    if j != a.to:
                        bad_between[(k, minor, i, m)] = kinds(got)
        for tr in (3, 8):
            if moves.applied_across(chart(chords, PitchClass(tr)), PitchClass(tr)) != moves.applied_across(ch, PitchClass(0)):
                bad_key[(k, tr)] = tr
        merged = [x for x, _, _ in moves._merge([moves._seen(PitchClass(0), c) for c in ch])]
        whole = moves._across(merged, False)
        for i in range(1, len(merged)):
            cases += 1
            if [a and (a.kind, a.to) for a in moves._across(merged[i:], False)] != \
                    [a and (a.kind, a.to - i) for a in whole[i:]]:
                bad_suffix[(k, i)] = i
    report("read across as a line: every target is later, and every chord strictly between a chord and its target is "
           "applied, through the chords it leads to, to that same target (major and minor)", bad_between, 2 * len(every))
    report("read across as a line, the last chord is left", bad_last, 2 * len(every))
    report("read across, moving every chord and the home by the same distance changes nothing", bad_key, 2 * len(every))
    report("read across, the chords from any chord on read as they read alone: chords in front change nothing after "
           "them", bad_suffix, cases)
    # the shapes in 12 keys before targets of five qualities: the kinds and targets written here, the target alone left
    want = [[("V", 2), ("ii", 2), ("V", 3)], [("V", 3), ("ii", 2), ("V", 3)], [("sub", 3), ("ii", 2), ("V", 3)],
            [("V", 2), ("ii", 2), ("V", 4), ("ii", 4), ("V", 5)], [("ii", 3), ("ii", 2), ("V", 3), ("V", 4)]]
    bad, n = {}, 0
    for t in range(12):
        for root in range(0, 12, 5):
            for q in ("", "maj7", "m", "m7", "7"):
                for s, (shape, k_) in enumerate(zip(shapes, want, strict=True)):
                    target = moves.Chord(Interval(root), q)
                    chords = [moves.Chord(up(target.root, Interval(d)), sq) for d, sq in shape] + [target]
                    got = moves.applied_across(chart(chords, PitchClass(t)), PitchClass(t))
                    n += 1
                    if kinds(got) != k_ + [None]:
                        bad[(t, root, q, s)] = kinds(got)
    report("five shapes of chords applied across others (II7 ii V7, V7 ii V7, ♭II7 ii V7, VI7 vi II7 ii V7, ii vi II7 "
           "V7) before chords of five qualities on three roots, in 12 keys: their kinds and targets, the target alone "
           "left", bad, n)
    bad = {}
    for k, chords in enumerate(every):
        got = moves.applied_across(chart(chords, PitchClass(0)), PitchClass(0), loop=True)
        for i, a in enumerate(got):
            if a is not None and len(got) > 1 and a.to == i:
                bad[(k, i)] = kinds(got)
    report("read across as a loop, no chord is applied to itself", bad, len(every))
    # made-up charts in C
    bad = {}
    for text_, want_ in ACROSS_CHARTS.items():
        got = kinds(moves.names_applied_across(text_.split(), PitchClass(0)))
        if got != want_:
            bad[text_] = got
    for text_, want_ in ACROSS_LOOPS.items():
        got = kinds(moves.names_applied_across(text_.split(), PitchClass(0), loop=True))
        if got != want_:
            bad[f"{text_} (loop)"] = got
    report("made-up charts in C read across: a dominant across its ii, chains of them, the first V across its own ii-V, a "
           "tritone substitute and a backdoor dominant across, a ii across a ii-V, a chain ending at a chord left, never "
           "across a chord left, the false ending, a maj7 chord, as the one pass where it reads all; as loops, a target "
           "round the end, none on itself", bad, len(ACROSS_CHARTS) + len(ACROSS_LOOPS))
    # the key told minor: in A minor (home C) the minor home's Am7 ends the chain: A7 Am7 D7 G leaves A7; in C it is
    # V of D7, across Am7; minor=False is no key told
    a7 = [moves.Chord(Interval(9), "7"), moves.Chord(Interval(9), "m7"), moves.Chord(Interval(2), "7"),
          moves.Chord(Interval(7), "")]
    bad = {}
    for t in range(12):
        ch = chart(a7, PitchClass(t))
        major, minor = moves.applied_across(ch, PitchClass(t)), moves.applied_across(ch, PitchClass(t), minor=True)
        if kinds(major) != [("V", 2), ("ii", 2), ("V", 3), None] or kinds(minor) != [None, None, ("V", 3), None] \
                or moves.applied_across(ch, PitchClass(t), minor=False) != major:
            bad[t] = (kinds(major), kinds(minor))
    report("in a minor key the minor home's minor chord is left and ends a chain (A7 Am7 D7 G in A minor leaves A7; in C "
           "major A7 is V of D7, across Am7), in 12 keys; minor=False is no key told", bad, 12)
    # the words: the chords between named after "across", in the 12 keys
    bad = {}
    for k in moves.KEYS:
        chords = [moves.Chord(Interval(2), "7"), moves.Chord(Interval(2), "m7"), moves.Chord(Interval(7), "7"),
                  moves.Chord(Interval(0), "maj7")]
        names_ = [moves.spelled(k, c) for c in chords]
        got = moves.chord_applied_words(k, chords, short=True), moves.chord_applied_words(k, chords)
        want_ = ([f"V of {names_[2]}, across {names_[1]}", f"ii of {names_[2]}", f"V of {names_[3]}", None],
                 [f"the applied dominant of {names_[2]}, across {names_[1]}", f"the ii of {names_[2]}",
                  f"the applied dominant of {names_[3]}", None])
        if got != want_ or moves.chord_left_words(k, chords) != f"{moves.LEFT_WORDS}: {names_[3]}":
            bad[k] = (got, moves.chord_left_words(k, chords))
    report("the words of a chord applied across others name its target and, after 'across', the chords between, as "
           "spelled, in the 12 keys; the line leaves the target alone", bad, 12)


def minor_home_props(lists):
    """The key told minor in the applied chords (moves.applied_by_chord(..., minor=True)): only the minor home's minor
    chord changes, and only from an applied ii to none; the three new qualities."""
    home = moves._note(moves.MINOR_HOME)
    minor_lists = [[moves.Chord(between(moves.HOME, up(home, c.root)), c.quality,
                                None if c.bass is None else between(moves.HOME, up(home, c.bass))) for c in m.at(level)]
                   for m in moves.MINOR_FORMS for level in moves.LEVELS]
    rng = random.Random(41)
    shaped = [[moves.Chord(Interval(9), rng.choice(("m", "m7", "m9", "m6", "m7♭5"))),
               moves.Chord(Interval(2), rng.choice(("7", "9", "7♭9")))] + rng.choice(lists)[:3] for _ in range(100)]
    bad, bad_same, dropped, n = {}, {}, 0, 0
    for k, chords in enumerate(lists + minor_lists + shaped):
        for t in (0, 5, 10):
            for loop in (False, True):
                ch = chart(chords, PitchClass(t))
                major = moves.applied_by_chord(ch, PitchClass(t), loop)
                minor = moves.applied_by_chord(ch, PitchClass(t), loop, minor=True)
                if moves.applied_by_chord(ch, PitchClass(t), loop, minor=False) != major:
                    bad_same[(k, t, loop)] = "minor=False differs"
                merged = [c for c, _, _ in moves._merge([moves._seen(PitchClass(t), c) for c in ch])]
                n += 1
                for a, b, c in zip(major, minor, merged, strict=True):
                    home_ii = (a is not None and a.kind == "applied ii" and c is not None
                               and c.root == moves.MINOR_HOME and c.family == "minor")
                    dropped += home_ii
                    if (b is not None) if home_ii else (b != a):
                        bad[(k, t, loop)] = ([x and x.kind for x in major], [x and x.kind for x in minor])
    report(f"with the key minor, the applied chords are the major reading's but the minor home's minor chord, never an "
           f"applied ii ({dropped} dropped), in three keys, as a line and a loop", bad, n)
    report("minor=False reads the applied chords as no key told", bad_same, n)
    # m(maj9), add11 and 11: read from a name in every key, their family and notes; one letter per note
    want = {"m(maj9)": ("minor", {0, 3, 7, 11, 2}), "add11": ("major", {0, 4, 7, 5}),
            "11": ("dominant", {0, 4, 7, 10, 2, 5})}
    bad = {}
    for (q, (fam, notes)), root in itertools.product(want.items(), range(12)):
        name = chordname.read(SHARP_NAMES[root] + q)
        got = None if name is None else (moves.name_family(name), set(moves.name_tones(name) or ()),
                                         moves.family(moves.tones(q)), len(set(moves.letter_steps(q))))
        if got != (fam, notes, fam, len(notes)):
            bad[SHARP_NAMES[root] + q] = got
    report("m(maj9), add11 and 11 read in every key: minor, major and dominant, their notes, a letter for each note",
           bad, 36)


def variation_charts():
    """Charts for the variations' properties: the catalogue's moves and the minor forms at three levels, the
    progressions, seeded charts of the catalogue's chords and of every quality on every root, some over one of their
    notes."""
    home = moves._note(moves.MINOR_HOME)
    minor_form = [[moves.Chord(between(moves.HOME, up(home, c.root)), c.quality,
                               None if c.bass is None else between(moves.HOME, up(home, c.bass))) for c in m.at(level)]
                  for m in moves.MINOR_FORMS for level in moves.LEVELS]
    rng = random.Random(59)
    pool = [c for m in moves.CATALOGUE for level in moves.LEVELS for c in m.at(level)]
    every = [moves.Chord(Interval(r), q) for r in range(12) for q in moves.QUALITY_TONES]
    drawn = []
    for _ in range(400):
        chords = []
        for _ in range(rng.randint(1, 3)):
            k = rng.random()
            if k < 0.5:
                chords += list(rng.choice(moves.CATALOGUE).at(rng.choice(moves.LEVELS)))
            elif k < 0.6:
                chords += rng.choice(minor_form)
            else:
                chords.append(rng.choice(pool if k < 0.8 else every))
        if rng.random() < 0.2:
            i = rng.randrange(len(chords))
            c = chords[i]
            chords[i] = moves.Chord(c.root, c.quality, up(c.root, rng.choice(moves.tones(c.quality))))
        drawn.append(chords)
    return ([list(m.at(level)) for m in moves.CATALOGUE for level in moves.LEVELS] + minor_form
            + [list(p.chords) for p in moves.PROGRESSIONS] + drawn)


# Half-diminished spellings chordname's generous reading (name_family, the finder's) reads as minor chords: the
# typed start reads them as m7♭5 (moves.name_quality)
GENEROUS_OTHERWISE = ("-7♭5", "mi7♭5")


def variations_props():
    """Another progression from one you have (hearsight/variations.py): what an option changes, the tie to the applied
    chords the finder reads, rotations, the words."""
    charts = variation_charts()
    flagged = [(c, minor, loop) for c in charts for minor in (False, True) for loop in (False, True)]
    bad_apply, bad_given, n = {}, {}, 0
    for k, (chords, minor, loop) in enumerate(flagged):
        for o in variations.options(chords, minor, loop):
            n += 1
            v = variations.apply(chords, o)
            fam = variations.BY_ID[o.rule].family
            new = list(v.chart)
            if fam == "adding":
                ok = (v.changed == tuple(range(o.at, o.at + len(o.gives))) and new[o.at:o.at + len(o.gives)] == list(o.gives)
                      and new[:o.at] + new[o.at + len(o.gives):] == list(chords) and len(o.gives) > 0)
            elif fam == "replacing":
                # and never equal to the chord before or after it (round the end of a loop): no chord played twice
                near = [chords[j % len(chords)] for j in (o.at - 1, o.at + 1) if loop or 0 <= j < len(chords)]
                ok = (v.changed == (o.at,) and len(new) == len(chords) and new[o.at] != chords[o.at] and len(o.gives) == 1
                      and [c for i, c in enumerate(new) if i != o.at] == [c for i, c in enumerate(chords) if i != o.at]
                      and new[o.at] not in near)
            else:
                ok = loop and 0 < o.at < len(chords) and new == list(chords[o.at:]) + list(chords[:o.at]) and not v.changed
            if not ok:
                bad_apply[(k, o.rule, o.at)] = v
            for g in o.gives:
                # every chord given has a quality with notes and a family; its bass a note of it, but the eleven
                # chord's (over V's root, a note it does not hold)
                outside = g.bass is not None and between(up(moves.HOME, g.root), up(moves.HOME, g.bass)) \
                    not in moves.tones(g.quality)
                if moves.family(moves.tones(g.quality)) is None or (
                        outside and o.rule != "eleven"):
                    bad_given[(k, o.rule, o.at)] = g
            if minor and o.rule in ("mode-mixture", "ii-for-iv") or not minor and o.rule == "v-for-flat-vii":
                bad_given[(k, o.rule, o.at)] = "offered in the wrong mode"
    report("each option gives the chart it says: the chords added in front of chord `at`, or one chord put in its "
           "place, never equal to the chord before or after it, or the loop started on it; every other chord kept, in "
           "order", bad_apply, n)
    report("each chord given has a quality with a family, its bass one of its notes (but the eleven "
           "chord's, over V's root); mode mixture and ii for IV only in a major key, V for VII only in a minor key",
           bad_given, n)
    # the tie to the finder: on a chord alone in a major key, every adding option, and every dominant substitution of
    # its V7, reads back as made, the chords left the same
    bad_one, n_one = {}, 0
    for r, q in itertools.product(range(12), moves.QUALITY_TONES):
        target = moves.Chord(Interval(r), q)
        for chords in ([target], [moves.Chord(up(Interval(r), Interval(7)), "7"), target]):
            for o in variations.options(chords):
                rb = variations.read_back(chords, o)
                if rb is None or o.at != 0:
                    continue
                n_one += 1
                if not rb.same_left:
                    bad_one[(r, q, o.rule, len(chords))] = rb
    report("on a chord of every quality on every root, alone and after its V7, in a major key: every adding option "
           "and every dominant substitution of the V7 reads back as made, and the chords left are the same",
           bad_one, n_one)
    # on every chart, as a line: an adding option leaves the chords left as they were exactly when every chord added
    # is applied and no chord in front of it changes (`left_after_insert`); no chord from the target on changes
    # (`applied_suffix`)
    bad_tie, bad_after, n_tie = {}, {}, 0
    for k, (chords, minor, loop) in enumerate(flagged):
        if loop:
            continue
        for o in variations.options(chords, minor):
            rb = variations.read_back(chords, o, minor)
            if rb is None or variations.BY_ID[o.rule].family != "adding":
                continue
            n_tie += 1
            kinds = variations._kinds(variations.apply(chords, o).chart, minor, False)
            front_same = [variations._kinds(chords, minor, False)[i] is None for i in range(o.at)] == \
                [kinds[i] is None for i in range(o.at)]
            all_applied = all(kinds[i] is not None for i in range(o.at, o.at + len(o.gives)))
            if (all_applied and not rb.changed) != (all_applied and front_same):
                bad_tie[(k, o.rule, o.at)] = rb
            if [i for i in rb.changed if i >= o.at]:
                bad_after[(k, o.rule, o.at)] = rb
    report("adding chords in front of a target leaves the chords left as they were exactly when each chord added is "
           "applied and no chord in front changes (left_after_insert), as a line", bad_tie, n_tie)
    report("adding chords in front of a target changes no chord from the target on (applied_suffix), as a line",
           bad_after, n_tie)
    # rotations: each rotation of a loop once, and an option for each; none for a line
    bad = {}
    for k, chords in enumerate(charts):
        rots = variations.rotations(chords)
        opts = [o for o in variations.options(chords, loop=True) if o.rule == "rotation"]
        if (len(rots) != len(chords) - 1 or [o.at for o in opts] != list(range(1, len(chords)))
                or [variations.apply(chords, o).chart for o in opts] != rots
                or any(o.rule == "rotation" for o in variations.options(chords))
                or any(sorted(map(str, r)) != sorted(map(str, chords)) for r in rots)):
            bad[k] = rots
    report("a loop of n chords has n - 1 rotations, each an option, each the same chords from another one; a line "
           "none", bad, len(charts))
    # the words, in the 12 keys: each names the chords as spelled, no move, none of the banned terms
    banned = ("approach chord", "backcycling", "related ii", "skeleton", "reharmonisation", "reharmonization")
    move_names = [m.name for m in moves.CATALOGUE] + [m.id for m in moves.CATALOGUE]
    bad, n = {}, 0
    for k, (chords, minor, loop) in enumerate(flagged[::3]):
        for o in variations.options(chords, minor, loop):
            key = moves.KEYS[(k + o.at) % 12]
            text = variations.words(key, chords, o, minor, loop)
            n += 1
            names = [moves.spelled(key, c) for c in (chords[o.at], *o.gives)]
            if (any(b in text.lower() for b in banned) or any(m in text for m in move_names)
                    or any(name not in text for name in names)):
                bad[(k, o.rule, o.at, key)] = text
    report("the variations' words name the chords as spelled in the 12 keys, no move, and none of 'approach chord', "
           "'backcycling', 'related ii', 'skeleton', 'reharmonisation'", bad, n)
    # the adding rules from the grammar of jazz and the two forms of the ii: no chord played twice, an adding option
    # once at its place (the rule listed first keeps it), both forms of the ii in order, the diatonic fifth in the key,
    # IV and ♭VI only before the key's V
    order = {r.id: i for i, r in enumerate(variations.RULES)}
    bad_twice, bad_once, bad_forms, bad_new, n = {}, {}, {}, {}, 0
    for k, (chords, minor, loop) in enumerate(flagged):
        opts = variations.options(chords, minor, loop)
        seen: dict = {}
        for j, o in enumerate(opts):
            if variations.BY_ID[o.rule].family != "adding":
                continue
            n += 1
            c = chords[o.at]
            before = chords[(o.at - 1) % len(chords)] if loop or o.at > 0 else None
            if before is not None and o.gives[0] == before:
                bad_twice[(k, o.rule, o.at)] = o.gives
            key = (o.at, o.gives)
            if key in seen and seen[key] != o.rule or key in seen and o.rule not in ("applied-ii", "ii-v"):
                bad_once[(k, o.rule, o.at)] = seen[key]
            seen.setdefault(key, o.rule)
            if j and order[opts[j - 1].rule] > order[o.rule]:
                bad_once[(k, "order", j)] = (opts[j - 1].rule, o.rule)
            if o.rule in ("applied-ii", "ii-v"):
                twin = [p for p in opts if p.rule == o.rule and p.at == o.at]
                ii = [p.gives[0].quality for p in twin]
                if (len(twin) != 2 or sorted(ii) != ["m7", "m7♭5"]
                        or [p.gives[1:] for p in twin][0] != [p.gives[1:] for p in twin][1]
                        or [p.gives[0].root for p in twin][0] != [p.gives[0].root for p in twin][1]):
                    bad_forms[(k, o.rule, o.at)] = twin
            if o.rule == "diatonic-fifth":
                g = o.gives[0]
                if (c.root not in variations.DIATONIC or g.root not in variations.DIATONIC
                        or g.quality not in variations.DIATONIC[g.root]
                        or variations.SCALE.index(g.root) != (variations.SCALE.index(c.root) + 4) % 7):
                    bad_new[(k, o.rule, o.at)] = g
            if o.rule in ("iv-before-v", "flat-vi-before-v") and c.root != (variations.MINOR_V if minor else variations.V):
                bad_new[(k, o.rule, o.at)] = c
    report("no adding option plays a chord twice (the first chord added is not the chord before)", bad_twice, n)
    report("an adding option's chords at a place are offered once, under the rule listed first, the options in the "
           "rules' order (the two forms of the ii kept apart)", bad_once, n)
    report("the applied ii and the ii-V come in both forms at once, m7 and ø7 on the same root, the rest the same",
           bad_forms, n)
    report("the diatonic fifth is a chord of the key four scale steps above a chord of the key; IV and ♭VI only in "
           "front of the key's V", bad_new, n)
    # the mode's form first: ø7 in front of a minor chord's dominant, m7 in front of a major one's
    bad, n = {}, 0
    for r in range(12):
        for q, first in (("", "m7"), ("m", "m7♭5"), ("7", "m7")):
            for o in variations.options([moves.Chord(Interval(r), q)]):
                if o.rule == "ii-v":
                    n += 1
                    if o.gives[0].quality != first:
                        bad[(r, q)] = o.gives
                    break
    report("the ii-V's first form is the target's mode's: m7 into a major or dominant chord, ø7 into a minor one", bad, n)
    # the leading-tone diminished chord in front of a chord alone reads back as its applied dominant
    bad, n = {}, 0
    for r, q in itertools.product(range(12), moves.QUALITY_TONES):
        chords = [moves.Chord(Interval(r), q)]
        for o in variations.options(chords):
            if o.rule == "leading-tone-before":
                n += 1
                rb = variations.read_back(chords, o)
                if rb is None or not rb.same_left:
                    bad[(r, q)] = rb
    report("the leading-tone diminished chord added in front of a chord alone reads back as its applied dominant",
           bad, n)
    # the diatonic fifth put before a dominant seventh, when it gives a minor or half-diminished chord, is its ii: on
    # every two-chord chart where it is offered (the applied ii itself being already there, played twice), the finder
    # reads it so, but on the minor key's own tonic (Am7 before D7 in A minor is i, not a ii)
    bad, n = {}, 0
    two = ("", "m", "7", "m7", "maj7", "m7♭5")
    for a, b, minor in itertools.product(itertools.product(range(12), two), itertools.product(range(12), two),
                                         (False, True)):
        chords = [moves.Chord(Interval(a[0]), a[1]), moves.Chord(Interval(b[0]), b[1])]
        for o in variations.options(chords, minor):
            if (o.rule == "diatonic-fifth" and variations._family(chords[o.at]) == "dominant"
                    and variations._family(o.gives[0]) in ("minor", "half-diminished")
                    and not (minor and o.gives[0].root == moves.MINOR_HOME)):
                n += 1
                rb = variations.read_back(chords, o, minor)
                if rb is None or not rb.reads:
                    bad[(a, b, minor)] = rb
    report("the diatonic fifth before a dominant seventh, a minor or half-diminished chord, reads back as its applied ii",
           bad, n)
    # a start typed by name: the quality read agrees with the finder's reading of the same name, and a chart named in
    # a key reads back as itself
    spellings = list(moves.NAMED_QUALITIES) + list(moves.QUALITY_SPELLINGS) + [
        p + rest for p, to in moves.QUALITY_PREFIXES for rest in ("7", "9", "", "7♭5", "(maj7)")] + [
        "M7", "M9", "M13", "7(b9)", "7(#9)", "m7b5", "Δ", "Δ7", "xyz", "7alt", "7(#11)"]
    bad_tones, bad_family, n = {}, {}, 0
    for r, q in itertools.product(("C", "F#", "Bb", "E♭"), spellings):
        name = chordname.read(f"{r}{q}")
        if name is None:
            continue
        n += 1
        got = moves.name_quality(name)
        want = moves.name_tones(name)
        if want is not None and (got is None or frozenset(moves.tones(got)) != want):
            bad_tones[f"{r}{q}"] = (got, want)
        if (got is not None and moves.family(moves.tones(got)) != moves.name_family(name)
                and name.quality.replace("b", "♭") not in GENEROUS_OTHERWISE):
            bad_family[f"{r}{q}"] = (got, moves.family(moves.tones(got)), moves.name_family(name))
    report("a quality read from a chord name (moves.name_quality) has the notes moves.name_tones reads where it reads "
           "them, each of our names read as itself", bad_tones, n)
    report("a quality read from a chord name has the family moves.name_family gives the name (the generous reading), "
           f"but the spellings chordname's generous reading takes for minor ({', '.join(GENEROUS_OTHERWISE)})",
           bad_family, n)
    bad, n = {}, 0
    for k, (chords, minor, loop) in enumerate(flagged[::4]):
        for key in range(0, 12, 5):
            n += 1
            home = moves.KEYS[key]
            text = " | ".join(moves.spelled(home, c) for c in chords)
            chart, unread = variations.typed_chart(text, PitchClass(key))
            if unread or [(c.root, frozenset(moves.tones(c.quality)), c.bass) for c in chart] != \
                    [(c.root, frozenset(moves.tones(c.quality)), c.bass) for c in chords]:
                bad[(k, key)] = (text, chart, unread)
    report("a chart named in a key and typed back in that key gives the same chords (variations.typed_chart)", bad, n)
    bad = {t: variations.typed_chart(t, PitchClass(0)) for t in ("N.C.", "H7", "Cxyz", "C/", "C7alt", "c")
           if variations.typed_chart(t, PitchClass(0)) != ([], [t])}
    bad.update({t: variations.typed_chart(t, PitchClass(0)) for t in ("", " ", ", |") if variations.typed_chart(t, PitchClass(0)) != ([], [])})
    report("a name not read is said and not guessed; an empty text gives no chord", bad, 9)
    # the qualities reached are those of a chord name: they must hold every quality a start, a table or a step writes
    reached = set(variations.qualities_reached())
    parts = {"the starts": {c.quality for s in variations.STARTS for level in moves.LEVELS for c in s.at(level)},
             "the tables": {q for t in variations.MIXTURE.values() for q in t.values()} | set(variations.MINOR_OF.values())
             | set(variations.MAJOR_OF.values()) | {q for pair in variations.DIATONIC.values() for q in pair},
             "the steps": {c.quality for chords, minor, loop in flagged for o in variations.options(chords, minor, loop)
                           for c in o.gives}}
    bad = {name: sorted(qs - reached) for name, qs in parts.items() if qs - reached or not qs}
    report("every quality a start, a table or a step writes is one of the qualities reached "
           "(variations.qualities_reached)", bad, len(parts))


def minor_props(lists):
    """A chart in a minor key (minor=True): the minor forms, the major reading kept beside them, the labels."""
    m_l = [(m, level) for m in moves.MINOR_FORMS for level in moves.LEVELS]
    bad = {(m.id, level, p): "fails" for m, level in m_l for p in m.points if not moves.point_holds(m, level, p)}
    bad.update({m.id: m.points for m in moves.MINOR_FORMS if m.points != moves.BY_ID[m.id].points})
    report("every point of the minor forms holds with triads, sevenths and colour notes, and is its major form's (the "
           "leading note rising to home's root)", bad, sum(len(m.points) for m, _ in m_l))
    report("the minor forms carry the names of moves of the catalogue (no name of our own)",
           {m.id: m.name for m in moves.MINOR_FORMS if (m.name, m.jp, m.group) != (moves.BY_ID[m.id].name,
                                                                                  moves.BY_ID[m.id].jp, moves.BY_ID[m.id].group)},
           len(moves.MINOR_FORMS))
    # each form in its own chords, written up from the major home of each of the 12 minor keys: found first, from the
    # minor home, and labelling every junction it covers; not found read as major
    bad = {}
    for m, level in m_l:
        for t in range(12):
            up_from_major = [moves.Chord(up(moves._note(moves.MINOR_HOME), c.root), c.quality,
                                         None if c.bass is None else up(moves._note(moves.MINOR_HOME), c.bass))
                             for c in m.at(level)]
            ch = chart([moves.Chord(Interval(int(c.root)), c.quality, c.bass) for c in up_from_major], PitchClass(t))
            found = moves.find(ch, PitchClass(t), minor=True)
            labels = moves.by_junction(ch, PitchClass(t), minor=True)
            ok = (found and found[0] == (m.id, 0, len(m.tri), 0, len(m.tri)) and isinstance(found[0], moves.MinorFound)
                  and all(c and c[0].move == m.id and isinstance(c[0], moves.MinorFound) for c in labels)
                  and not any(isinstance(f, moves.MinorFound) for f in moves.find(ch, PitchClass(t))))
            if not ok:
                bad[(m.id, level, t)] = found_key(found)
    report("each minor form is found in its own chords, first, in the 12 minor keys at the three levels, and labels "
           "every junction it covers; read as major it is not", bad, len(m_l) * 12)
    # on the seeded lists, in two keys: minor=False is no key told; with minor=True the major reading is all there, in
    # its order, and a junction's label is a minor form exactly where one covers it
    bad_same, bad_kept, bad_label = {}, {}, {}
    for k, chords in enumerate(lists):
        for t in (0, 3):
            ch = chart(chords, PitchClass(t))
            plain = moves.find(ch, PitchClass(t))
            if [tuple(f) for f in moves.find(ch, PitchClass(t), minor=False)] != [tuple(f) for f in plain] or \
                    moves.by_junction(ch, PitchClass(t), minor=False) != moves.by_junction(ch, PitchClass(t)) or \
                    moves.plain_by_junction(ch, PitchClass(t), minor=False) != moves.plain_by_junction(ch, PitchClass(t)):
                bad_same[(k, t)] = found_key(plain)
            found = moves.find(ch, PitchClass(t), minor=True)
            if [tuple(f) for f in found if not isinstance(f, moves.MinorFound)] != [tuple(f) for f in plain] or \
                    [f.start for f in found] != sorted(f.start for f in found):
                bad_kept[(k, t)] = found_key(found)
            for j, covering in enumerate(moves.by_junction(ch, PitchClass(t), minor=True)):
                minor_here = [f for f in found if isinstance(f, moves.MinorFound) and f.start <= j < f.start + f.length - 1]
                if bool(minor_here) != bool(covering and isinstance(covering[0], moves.MinorFound)):
                    bad_label[(k, t, j)] = found_key(covering)
    report("minor=False reads as no key told: the same moves, labels and words, on seeded lists in two keys", bad_same,
           len(lists) * 2)
    report("with the key minor the major reading is all there, in its order, the minor forms beside it by start",
           bad_kept, len(lists) * 2)
    report("with the key minor a junction is labelled by a minor form exactly where one covers it", bad_label,
           sum(len(c) - 1 for c in lists) * 2)
    # the made-up charts in minor keys, read with the key minor and as major
    bad = {}
    for (key, text), want in MINOR_CHARTS.items():
        got = tuple([covering[0].move if covering else None for covering in
                     moves.names_by_junction(text.split(), note(key), minor=minor)[0]] for minor in (True, False))
        if got != want:
            bad[(key, text)] = got
    report("made-up charts in minor keys: each minor form where it must be, not in the same chords read as major; a "
           "major chart read as minor by mistake changes only where a minor form fits", bad, len(MINOR_CHARTS))
    # the guide's table of the three moves in C major and A minor: the names `spelled` gives, with sevenths
    page = (ROOT / "docs" / "moves.html").read_text(encoding="utf-8")
    rows = re.findall(r"<tr><th>([^<]+)</th><td>([^<]+)</td><td>([^<]+)</td></tr>",
                      page.split('id="minor"')[1].split("</section>")[0])
    want_rows = []
    for m in moves.MINOR_FORMS:
        as_major = [moves.Chord(up(moves._note(moves.MINOR_HOME), c.root), c.quality, None) for c in m.sev]
        want_rows.append((m.name, " → ".join(moves.spelled("C", c) for c in moves.BY_ID[m.id].sev),
                          " → ".join(moves.spelled("C", moves.Chord(Interval(int(c.root)), c.quality)) for c in as_major)))
    report("the chord moves guide's minor table names the three moves' chords in C major and A minor as `spelled` does",
           {} if sorted(rows) == sorted(want_rows) else {"page": rows, "code": want_rows}, len(want_rows))


def moves_props():
    m_l = [(m, level) for m in moves.CATALOGUE for level in moves.LEVELS]
    report("every point of every chord move holds with triads, sevenths and colour notes",
           {(m.id, level, p): "fails" for m, level in m_l for p in m.points if not moves.point_holds(m, level, p)},
           sum(len(m.points) for m, _ in m_l))
    report("every move is found in its own chords from the first, in all 12 keys, at the three levels",
           {(m.id, level, t): found_key(moves.find(chart(m.at(level), t), t)) for m, level in m_l for t in range(12)
            if (m.id, 0, len(m.tri)) not in found_key(moves.find(chart(m.at(level), t), t))}, len(m_l) * 12)
    # family: seven tests that exclude one another, written apart from moves.family's order of tests
    tests = {"dominant": lambda t: 4 in t and 10 in t,
             "augmented": lambda t: 4 in t and 10 not in t and 8 in t and 7 not in t,
             "major": lambda t: 4 in t and 10 not in t and not (8 in t and 7 not in t),
             "minor": lambda t: 4 not in t and 3 in t and 7 in t,
             "half-diminished": lambda t: 4 not in t and 3 in t and 7 not in t and 6 in t and 10 in t,
             "diminished": lambda t: 4 not in t and 3 in t and 7 not in t and 6 in t and 10 not in t,
             "suspended": lambda t: 4 not in t and 3 not in t and 7 in t}
    sets = [{p for p in range(12) if mask >> p & 1} for mask in range(2 ** 12)]
    bad = {}
    for s in sets:
        hits = [name for name, test in tests.items() if test(s)]
        if len(hits) > 1 or moves.family([Interval(p) for p in s]) != (hits[0] if hits else None):
            bad[tuple(sorted(s))] = (hits, moves.family([Interval(p) for p in s]))
    report("the families exclude one another and moves.family names the one a set of notes meets", bad, len(sets))
    known = [q for q in QUALITIES if q != " (bass)"] + list(moves.QUALITY_TONES)
    report("every chord quality has a family", {q: "none" for q in known if moves.family(moves.tones(q)) is None},
           len(known))
    # the two ways in: a chord name read by chordname, and the notes of its quality
    bad = {}
    for q, root, bass in itertools.product(known, range(12), (None, 4)):
        text = SHARP_NAMES[root] + q + ("" if bass is None else "/" + FLAT_NAMES[(root + bass) % 12])
        name = chordname.read(text)
        got = (moves.name_family(name), moves.name_tones(name)) if name else None
        if got != (moves.family(moves.tones(q)), frozenset(moves.tones(q))):
            bad[text] = got
    report("a chord name's family (chordname's reading) and notes are those of its quality", bad, len(known) * 24)
    # spellings charts use: a capital M before a number is 'maj', a colour in brackets; a capital M alone is not read so
    spelt = {"M7": "maj7", "M9": "maj9", "7(#9)": "7♯9", "7#9": "7♯9", "7(b9)": "7♭9", "m(maj7)": "m(maj7)"}
    bad = {}
    for (written, q), root in itertools.product(spelt.items(), range(12)):
        name = chordname.read(SHARP_NAMES[root] + written)
        got = moves.name_tones(name) if name else None
        if got != frozenset(moves.tones(q)):
            bad[SHARP_NAMES[root] + written] = got
    for text in ("CM", "CMaj7", "C7(#11)"):
        name = chordname.read(text)
        if name is None or moves.name_tones(name) is not None:
            bad[text] = "notes given for a quality no table holds"
    report("a chord name's notes under the spellings charts use (M7, M9, 7(#9)), none where no table holds them", bad,
           len(spelt) * 12 + 3)
    # The one rule of writing a chord: what Moves writes in a major key is what every other tab writes (names_in, from
    # the key's names as the pages hold them), for every shape on every degree
    bad, n = {}, 0
    for t, home in enumerate(moves.KEYS):
        tonic = PitchClass(t)
        key = scales.spell((), tonic in FLAT_MAJOR and home != "F♯", SHARP_NAMES, FLAT_NAMES, tonic, tonic)  # F♯: G♭ elsewhere
        for d, q in itertools.product(range(12), shapes.SHAPES):
            n += 1
            c, m = shapes.Chord(up(tonic, Interval(d)), q), moves.Chord(Interval(d), q)
            own = shapes.names_in(c, tonic, "major", key)
            if {p: own[p] for p in shapes.notes(c)} != moves.note_names(home, m) or shapes.key_chord(c, tonic, "major").numeral != moves.numeral(m):
                bad[(home, d, q)] = (own, moves.note_names(home, m), shapes.key_chord(c, tonic, "major").numeral, moves.numeral(m))
    report("a chord's notes and numeral are written the same on every tab: Moves' (moves.note_names, numeral) and the "
           "others' (shapes.names_in, key_chord)", bad, n)
    wrong = {(q, d): got for q, d, want in (("dim7", 1, "C♯"), ("dim", 3, "D♯"), ("m7♭5", 3, "E♭"), ("7", 1, "D♭"), ("7", 6, "F♯"))
             if (got := shapes.names_in(shapes.Chord(PitchClass(d), q), PitchClass(0), "major",
                                        scales.spell((), False, SHARP_NAMES, FLAT_NAMES, PitchClass(0), PitchClass(0)))[d]) != want}
    in_scale = shapes.names_in(shapes.Chord(PitchClass(3), "dim7"), PitchClass(0), "minor", list(FLAT_NAMES))[3]
    report("a diminished chord outside the scale is the degree below raised (C♯°7, D♯° in C), one on the scale keeps its "
           "degree (E♭°7 in C minor), as does a half-diminished one", wrong if in_scale == "E♭" else {**wrong, "E♭°7": in_scale}, 6)
    sharp_nine = moves.note_names("C", moves.Chord(Interval(0), "7♯9"))
    report("the raised ninth is written on the ninth's letter (C7♯9: D♯ beside E, five letters for five notes)",
           {} if sharp_nine.get(PitchClass(3)) == "D♯" and len(set(moves.letter_steps("7♯9"))) == 5 else {"C7♯9": sharp_nine}, 1)

    lists = move_lists(300, 1)
    bad_order, bad_held, bad_key, bad_junction = {}, {}, {}, {}
    order = {m.id: i for i, m in enumerate(moves.CATALOGUE)}
    size = {m.id: len(m.tri) for m in moves.CATALOGUE}  # a move's own number of chords (it may cover more: rule 1)
    for k, chords in enumerate(lists):
        found = moves.find(chart(chords, 0), 0)
        if found_key(found) != sorted(found_key(found), key=lambda f: (f[1], -size[f[0]], order[f[0]])):
            bad_order[k] = found_key(found)
        i = k % len(chords)
        held = moves.find(chart(chords[:i + 1] + chords[i:], 0), 0)
        if found_key(held) != found_key(found) or any(h.end - h.first != f.end - f.first + (h.first <= i < h.end)
                                                      for f, h in zip(found, held)):
            bad_held[k] = (found_key(found), found_key(held))
        for t in range(1, 12):
            if found_key(moves.find(chart(chords, t), t)) != found_key(found):
                bad_key[(k, t)] = found_key(moves.find(chart(chords, t), t))
        labels = moves.by_junction(chart(chords, 0), 0)
        for j, covering in enumerate(labels):
            want = [f for f in found if f.start <= j < f.start + f.length - 1]
            if sorted(covering) != sorted(want) or covering and size[covering[0].move] != max(size[f.move] for f in want):
                bad_junction[(k, j)] = found_key(covering)
    report("moves are found by start, longest first, then in catalogue order", bad_order, len(lists))
    report("a chord played twice in a row finds the same moves (held chords count once; the indices given back widen)",
           bad_held, len(lists))
    report("moving every chord and the home by the same distance finds the same moves", bad_key, len(lists) * 11)
    report("each junction lists the moves that cover it, longest first", bad_junction, sum(len(c) - 1 for c in lists))
    labels = [[f.move for f in covering] for covering in moves.names_by_junction(["F/G", "C", "F", "C"], 0)[0]]
    bad = {} if labels[0] == ["no-third", "resolution", "amen"] and labels[2] == ["amen"] else {"F/G C F C": labels}
    report("of two moves as long, the one that names more basses labels the junction (F/G → C: no third, before the "
           "resolution, F/G read as G sus, and the amen; F → C: amen)", bad, 2)
    third, own = moves.Chord(Interval(4), "7", Interval(8)), moves.Chord(Interval(5), "", Interval(7))
    got = [moves.spelled("C", third), moves.numeral(third), moves.spelled("C", own), moves.numeral(own),
           moves.spelled("A♭", third)]
    want = ["E7/G♯", "III7/♯5", "F/G", "IV/5", "C7/E"]
    report("a bass is written as the chord's note when it is one (E7/G♯, III7/♯5), else on its own degree (F/G, IV/5)",
           {} if got == want else {"got": got}, len(want))
    # chord names as charts write them: the names `spelled` gives in each of the 12 keys find what the notes find
    bad = {}
    for k, chords in enumerate(lists):
        key = moves.KEYS[k % 12]
        names = [moves.spelled(key, c) for c in chords]
        got = moves.find_names(names, note(key))
        if found_key(got[0]) != found_key(moves.find(chart(chords, note(key)), note(key))) or got[1]:
            bad[(key, " ".join(names))] = got
    report("the names of the chords, read back, find the moves their notes find (in the 12 major keys)", bad, len(lists))
    names = ["Dm7", "G7", "N.C.", "G7", "Cmaj7"]
    got = moves.find_names(names, note("C"))
    report("a name that cannot be read is reported and breaks the chain there",
           {} if (found_key(got[0]), got[1]) == ([("resolution", 3, 2)], [2]) else {" ".join(names): got}, 1)
    reading_props(lists, size)
    bass_props(lists)
    tendency_props(lists)
    applied_props(lists)
    across_props(lists)
    minor_props(lists)
    minor_home_props(lists)
    variations_props()

    def reads_back(key, c):
        name = chordname.read(moves.spelled(key, c))
        bass = None if c.bass is None else up(note(key), c.bass)
        return name is not None and (name.root, name.bass) == (up(note(key), c.root), bass)

    report("every chord of every move, named in each of the 12 major keys, reads back as its root and bass",
           {(m.id, level, key): [moves.spelled(key, c) for c in m.at(level)] for m, level in m_l for key in moves.KEYS
            if not all(reads_back(key, c) for c in m.at(level))}, len(m_l) * 12)
    # the catalogue as JSON reads back as the catalogue
    data = json.loads(moves.as_json())

    def chord(c):
        return moves.Chord(Interval(c[0]), c[1], None if c[2] is None else Interval(c[2]))

    back = tuple(moves.Move(d["id"], d["name"], d["jp"], d["group"], d["say"],
                            *(tuple(map(chord, d[level])) for level in moves.LEVELS),
                            tuple(moves.Point(*p) for p in d["points"]), d["exact"]) for d in data["moves"])
    def home_chart(chords):
        return [(up(moves.HOME, c.root), c.quality, None if c.bass is None else up(moves.HOME, c.bass)) for c in chords]

    qualities = {c.quality for m, level in m_l for c in m.at(level)} | {c.quality for p in moves.PROGRESSIONS for c in p.chords}
    qualities |= set(variations.qualities_reached())   # a step's or a typed start's: every quality with a family
    parts = {
        "moves": back == moves.CATALOGUE, "groups": [g["name"] for g in data["groups"]] == list(moves.GROUPS),
        "strong": data["strong"] == sorted(ls.STRONG), "keys": [k["name"] for k in data["keys"]] == list(moves.KEYS),
        "qualities": data["qualities"] == {q: {"tones": [[i, s] for i, s in zip(moves.tones(q), moves.letter_steps(q))],
                                               "suffix": theory.SUFFIX.get(q, q), "lower": theory.kind(q) in ("min", "dim"),
                                               "family": moves.family(moves.tones(q))} for q in sorted(qualities)},
        "degrees": data["degrees"] == [list(theory.degree_in(PitchClass(d), PitchClass(0))) for d in range(12)],
        "root words": data["root_words"] == [moves.root_words(Interval(d)) for d in range(12)],
        "progressions": [tuple(map(chord, p["chords"])) for p in data["progressions"]] == [p.chords for p in moves.PROGRESSIONS],
        "labels": [p["junctions"] for p in data["progressions"]]
        == [[f[0].move if f else None for f in moves.by_junction(home_chart(p.chords), moves.HOME)] for p in moves.PROGRESSIONS],
        "plain": [p["plain"] for p in data["progressions"]]
        == [moves.plain_by_junction(home_chart(p.chords), moves.HOME, runs=False) for p in moves.PROGRESSIONS],
        "runs": [p["runs"] for p in data["progressions"]]
        == [[[r.start, r.length, r.down, [int(d) for d in r.notes]] for r in moves.bass_runs(home_chart(p.chords), moves.HOME)]
            for p in moves.PROGRESSIONS],
        "run words": data["run_words"] == list(moves.RUN_WORDS),
        "tendencies": all(d["tendencies"][level] == [[[t.kind, int(t.note), t.outcome, None if t.to is None else int(t.to)]
                                                      for t in moves.tendencies(*pair)] for pair in zip(seen, seen[1:])]
                          for d, m in zip(data["moves"] + data["minor_forms"], moves.CATALOGUE + moves.MINOR_FORMS)
                          for level in moves.LEVELS
                          for seen in [[moves._seen(moves.HOME, c) for c in home_chart(m.at(level))]])
        and [p["tendencies"] for p in data["progressions"]]
        == [[[[t.kind, int(t.note), t.outcome, None if t.to is None else int(t.to)] for t in ts]
             for ts in moves.tendencies_by_junction(home_chart(p.chords), moves.HOME)] for p in moves.PROGRESSIONS],
        "tendency verbs": data["tendency_verbs"] == moves.TENDENCY_VERBS,
        "applied": [p["applied"] for p in data["progressions"]]
        == [[None if a is None else [a.kind, a.to] for a in moves.applied_across(home_chart(p.chords), moves.HOME)]
            for p in moves.PROGRESSIONS]
        and [p["left"] for p in data["progressions"]]
        == [moves.left_chords(moves.applied_across(home_chart(p.chords), moves.HOME)) for p in moves.PROGRESSIONS]
        and data["applied_words"] == moves.APPLIED_WORDS and data["applied_marks"] == moves.APPLIED_MARKS
        and data["left_words"] == moves.LEFT_WORDS and data["across_word"] == moves.ACROSS_WORD,
        "minor forms": tuple(moves.Move(d["id"], d["name"], d["jp"], d["group"], d["say"],
                                        *(tuple(map(chord, d[level])) for level in moves.LEVELS),
                                        tuple(moves.Point(*p) for p in d["points"]), d["exact"])
                             for d in data["minor_forms"]) == moves.MINOR_FORMS,
        "minor home": data["minor_home"] == moves.MINOR_HOME,
    }
    report("the catalogue's JSON reads back as the catalogue, with the groups, the strong moves, the keys, every quality "
           "used or typed (intervals, letters, suffix, case, family), the degrees, the root moves in words, the progressions' "
           "junction labels, plain junctions and bass runs, the runs' words, the tendency tones of every junction (moves, "
           "minor forms, progressions) and their verbs, the progressions' applied chords and chords left with "
           "their words, the minor forms and the minor home",
           {k: "differs" for k, ok in parts.items() if not ok}, len(parts))
    # the guide page's copy of it (docs/moves.html), read by its script to draw every move
    page = (ROOT / "docs" / "moves.html").read_text(encoding="utf-8")
    found = re.search(r'<script type="application/json" id="moves-table">(.*?)</script>', page, re.S)
    report("the chord moves guide's table (docs/moves.html, moves-table) is moves.as_json()",
           {} if found and found.group(1).strip() == moves.as_json() else
           {"moves-table": "differs: refresh it with `uv run scripts/guide_page_test.py --write-block`"}, 1)


# ---------- the theory guide ----------

def guide_mode_loops():
    """The counts the guide gives for the loops of four different chords of a mode's seven chords: the loops
    there are (read from each chord, counted once) and their kinds, and for the loops that start on the home
    chord, their number and the home chord's role, by mode. The loops are the same in every mode: only the
    chord called home changes."""
    own = modes.chords_on(0, "major")
    once = {min(p[k:] + p[:k] for k in range(4)) for p in itertools.permutations(own, 4)}
    home = {}
    for mode in modes.BRIGHTNESS:
        chords = modes.chords_on(0, mode)
        home[mode] = dict(Counter(modes.reading((chords[0],) + rest, 0, mode)["home"]
                                  for rest in itertools.permutations(chords[1:], 3)))
    return {"loops": len(once), "kinds": dict(Counter(map(loop_kind, once))),
            "from_home": sum(home["major"].values()), "home": home}


def guide_samples():
    """Loops read from a home chord, written into the guide so that its own reading of them can be checked
    when the page loads: six loops in each mode on D, with chords from outside the mode in half of them."""
    out = []
    for mode in modes.BRIGHTNESS:
        pool = mode_pool(2, mode)
        for picks in ((1, 2, 3), (3, 6, 4), (2, 4, 7), (7, 5, 8), (6, 1, 9), (8, 9, 2)):
            loop = [pool[0]] + [pool[i] for i in picks]
            out.append({"mode": mode, "home": 2, "loop": [list(c) for c in loop], "reading": modes.reading(loop, 2, mode)})
    return out


def triad(chord):
    """The three notes of a major or minor chord, written (root, minor)."""
    root, minor = chord
    return set(chord_notes(root, "m" if minor else ""))


def joined(loop):
    """Each chord shares a note with the one before, and the first with the last: a voice can stay in place
    at every change."""
    return all(triad(a) & triad(b) for a, b in zip(loop, loop[1:] + loop[:1]))


def disguised(loop, t, k):
    """The same loop `t` half steps up, read from its chord `k` + 1."""
    return tuple((up(root, t), minor) for root, minor in loop[k:] + loop[:k])


def different(loops):
    """One loop of each class, two loops being in one class when a disguise turns one into the other."""
    seen, firsts = set(), []
    for loop in loops:
        if loop not in seen:
            firsts.append(loop)
            seen.update(disguised(loop, t, k) for t in range(12) for k in range(4))
    return firsts


def loop_kind(loop):
    return ls.label(ls.shape([(root, 1) for root, _ in loop]))


def guide_home_loops(home, rule=lambda loop: True):
    """The loops of four different chords of a major key that pass `rule`, the first chord on the scale note
    `home` (0: the key's home chord; 9: the home chord of the minor key with the same notes). The chord on
    the 7th note, diminished, is left out, as in the guide."""
    chords = [(r, up(r, 4) not in scales.MAJOR_SCALE) for r in list(scales.MAJOR_SCALE)[:6]]
    first = next(c for c in chords if c[0] == home)
    return [loop for rest in itertools.permutations([c for c in chords if c != first], 3)
            if rule(loop := (first,) + rest)]


def guide_counts(rule):
    """How many loops of four different chords pass `rule`: from the home chord of a key with the key's chords
    (by kind, and the different ones), and with all 24 major and minor chords (from one home chord, written out
    in every key, the different ones in all and by kind, and those that hold a major chord, which can start on a
    major home chord). "Different": the same loop in another key or read from another of its chords counted
    once, the classes listed. `unchanged` is what Burnside's lemma needs to count them without listing: the
    number of (loop, disguise) pairs, the disguise not "none", where the disguise gives the loop back. Such a
    disguise starts later in the loop, and its key is then the one that puts the first root back."""
    in_key = guide_home_loops(0, rule)
    chords = [(root, minor) for root in range(12) for minor in (False, True)]
    loops = [loop for loop in itertools.permutations(chords, 4) if rule(loop)]
    firsts = different(loops)
    return {"key": len(in_key), "key_kinds": dict(Counter(map(loop_kind, in_key))),
            "key_different": len(different(in_key)),
            "from_home": sum(loop[0] == chords[0] for loop in loops), "written_out": len(loops),
            "unchanged": sum(disguised(loop, between(loop[k][0], loop[0][0]), k) == loop
                             for loop in loops for k in (1, 2, 3)),
            "different": len(firsts), "kinds": dict(Counter(map(loop_kind, firsts))),
            "different_from_home": sum(any(not minor for _, minor in loop) for loop in firsts)}


BEST_SPANS = ["hand_most_avg", "complete_best", "complete_next", "chromatic_avg", "near", "residues", "far",
              "far_complete", "fourths_span", "fourths_two_pads"]


def best_text(best, key):
    """A number the guide quotes about the best layout, as the page's script writes it from the block."""
    rows = {r["name"]: r for r in best["rows"]}
    return str({"hand_most_avg": f"{best['hand_most'] / best['pads']:.2f}", "chromatic_avg": f"{rows['chromatic']['hand'] / best['pads']:.2f}",
                "fourths_span": rows["tonnetz_fourths"]["span"],
                "fourths_two_pads": best["pads"] - rows["tonnetz_fourths"]["distinct"]}.get(key, best.get(key)))


# The pages of the guides; three hold a part of the data their figures read (the block `loop-rule`): loops.html the
# counts of loops from the home chord, keys.html the loops of a mode's chords and the sample loops ("Loops in a mode"),
# change.html the numbers on the best layout (section 4, "On the Exquis")
THEORY_PAGES = ("start.html", "notes.html", "chords.html", "loops.html", "keys.html", "change.html", "shapes.html",
                "otherkeys.html", "blues.html", "jazz.html", "chains.html")
RULE_BLOCK = re.compile(r'<script type="application/json" id="loop-rule">(.*?)</script>', re.S)


def guide_tables():
    """The theory guide's pages hold the counts and sample loops their playable figures read, as JSON (the loop rule
    itself is hearsight/webui/theory.js's, checked by scripts/theory_js_test.py), each part on one page. Together the
    blocks must give what the code gives, no part on two pages."""
    pages = {name: (ROOT / "docs" / name).read_text(encoding="utf-8") for name in THEORY_PAGES}
    blocks = {name: json.loads(found.group(1)) for name, page in pages.items() if (found := RULE_BLOCK.search(page))}
    table = {k: v for block in blocks.values() for k, v in block.items()}
    report("each part of the theory guide's data is on one page", {k: "on two pages" for k in table
                                                                    if sum(k in b for b in blocks.values()) > 1}, len(table))
    counts = {"any": guide_counts(lambda loop: True), "joined": guide_counts(joined)}
    code = {"home_loops": counts["any"]["key_kinds"], "counts": counts, "mode_loops": guide_mode_loops(),
            "samples": guide_samples(), "best_layouts": best_summary()}
    if "--block" in sys.argv:  # the block as the code gives it, to paste into the page (what agrees keeps its order)
        merged = {**table, **{k: v for k, v in code.items() if table.get(k) != v}}
        (ROOT / "out" / "loop_rule.json").write_text(json.dumps(merged, ensure_ascii=False, separators=(",", ":")),
                                                      encoding="utf-8")
    report("the guide's counts of loops, sample readings and numbers on the best layout are the code's", {k: str(table.get(k))[:80] for k in code if table.get(k) != code[k]},
           len(code))
    minor = {}
    for name, rule in (("any", lambda loop: True), ("joined", joined)):
        in_key = Counter(map(loop_kind, guide_home_loops(9, rule)))
        if in_key != counts[name]["key_kinds"]:
            minor[name] = dict(in_key)
    report("a minor key has the same counts of loops from its home chord", minor, len(counts))
    # Burnside's lemma: the different loops are the average, over the 12 keys x 4 chords to start on, of the
    # number of loops a disguise leaves unchanged ("none" leaves them all)
    report("Burnside's lemma counts as many different loops as listing them",
           {name: f"({c['written_out']} + {c['unchanged']}) / 48 against {c['different']} listed"
            for name, c in counts.items() if c["written_out"] + c["unchanged"] != 12 * 4 * c["different"]}, len(counts))
    prose = "\n".join(RULE_BLOCK.sub("", page) for page in pages.values())
    best = code["best_layouts"]
    shown = dict(re.findall(r'<span data-best="(\w+)">([^<]*)</span>', prose))
    report("the guide's numbers on the best layout (its data-best spans) are the code's",
           {k: v for k, v in shown.items() if v != best_text(best, k)} | {k: "no span" for k in BEST_SPANS if k not in shown},
           len(BEST_SPANS))
    quoted = {f"{c[k]:,}" for c in counts.values()
              for k in ("from_home", "written_out", "different", "different_from_home")}
    report("the guide's text gives the counts of loops over all 24 chords",
           {n: "not in the text" for n in quoted if n not in prose}, len(quoted))


# ---------- the pads, and the layouts guide ----------

PATCH = [(a, b) for a in range(-20, 21) for b in range(-20, 21)]
PAD_QUALITIES = [q for q in QUALITIES if q != " (bass)"]


def moved_by(pad, step):
    return pad[0] + step[0], pad[1] + step[1]


def pad_props():
    report("the note on (a, b) in one layout is on (a, -b) in the other, and the major-third diagonal stays",
           {(p, h): "differs" for p in PATCH for h in (0, 5)
            if pads.note("tonnetz", h, pads.mirror(p)) != pads.note("exquis", h, p)
            or pads.note("exquis", h, pads.mirror(p)) != pads.note("tonnetz", h, p) or pads.mirror(pads.mirror(p)) != p
            or (p[1] == 0) != (pads.mirror(p) == p)}, len(PATCH) * 2)
    report("pad for pad, the Tonnetz layout's distance from the starting pad is 7 times the Exquis layout's",
           {(p, h): "differs" for p in PATCH for h in range(12)
            if between(h, pads.note("tonnetz", h, p)) != pads.circle_of_fifths(between(h, pads.note("exquis", h, p)))},
           len(PATCH) * 12)
    report("times seven swaps the half step and the fifth, keeps the major third, turns the minor third round, "
           "and undoes itself",
           {d: pads.circle_of_fifths(Interval(d)) for d in range(12)
            if pads.circle_of_fifths(pads.circle_of_fifths(Interval(d))) != d
            or pads.circle_of_fifths(Interval(d)) != {1: 7, 7: 1, 4: 4, 3: 9}.get(d, pads.circle_of_fifths(Interval(d)))}, 12)
    loops = list(itertools.combinations(PATCH[::97], 4))
    report("the same four pads read as roots make a loop of the same kind in both layouts",
           {loop: "differs" for loop in loops
            if ls.label(ls.shape([(pads.note("exquis", 0, p), 1) for p in loop]))
            != ls.label(ls.shape([(pads.note("tonnetz", 0, p), 1) for p in loop]))}, len(loops))
    bad = {}
    for layout in pads.LAYOUTS:
        for q in PAD_QUALITIES:
            shape = pads.shape(layout, q)
            if len(set(shape)) != len(TONES[q]) or shape[0] != (0, 0) or [pads.pitch(layout, s) for s in shape] != list(TONES[q]):
                bad[(layout, q)] = shape
            for root in PATCH[::37]:
                for h in (0, 7):
                    at = [pads.note(layout, h, moved_by(root, s)) for s in shape]
                    if at != chord_notes(pads.note(layout, h, root), q):
                        bad[(layout, q, root, h)] = at
    report("a chord's shape has one pad per chord tone, each at that tone's pitch, and gives the chord from every pad",
           bad, len(pads.LAYOUTS) * len(PAD_QUALITIES))
    up_triangle, down_triangle = ((0, 0), (1, 0), (1, -1)), ((0, 0), (1, -1), (0, -1))
    touching = {frozenset([(0, 0), u, v]) for u in pads.NEIGHBOURS for v in pads.NEIGHBOURS
                if (v[0] - u[0], v[1] - u[1]) in pads.NEIGHBOURS}
    triangles = {frozenset(moved_by(q, s) for s in tri) for tri in (up_triangle, down_triangle)
                 for q in [(0, 0), *pads.NEIGHBOURS]}
    bad = {}
    if not touching <= triangles:
        bad["touching"] = sorted(map(sorted, touching - triangles))
    for p in PATCH[::11]:
        for tri, kind in ((up_triangle, ""), (down_triangle, "m")):
            ordered = sorted(tri, key=lambda s: pads.pitch("tonnetz", s))  # root, third, fifth
            notes = [pads.note("tonnetz", 0, moved_by(p, s)) for s in ordered]
            if notes != chord_notes(notes[0], kind):
                bad[("tonnetz", p, kind)] = notes
            held = {pads.note("exquis", 0, moved_by(p, s)) for s in tri}
            if any(held <= set(chord_notes(r, q)) for r in range(12) for q in ("", "m", "dim", "aug")):
                bad[("exquis", p, kind)] = sorted(held)
    report("three pads that touch are a triangle: a major or minor triad in the Tonnetz layout, no triad in the "
           "Exquis one", bad, len(PATCH[::11]) * 2)


# The layouts guide's groups of chord qualities
PAD_GROUPS = [("Triads", ["", "m", "dim", "aug"]),
              ("Sevenths and sixths", ["7", "maj7", "m7", "m7♭5", "dim7", "6", "m6"]),
              ("Suspended and power chords", ["sus2", "sus4", "5"]),
              ("Extended chords", ["add9", "madd9", "6/9", "9", "13", "maj9", "maj13", "maj7♯11", "maj9♯11", "m9", "m11"])]
# Typical progressions the layouts guide draws: (name, mode, [(the root's distance above the home note, quality,
# beats)]). Generic names only.
PROGRESSIONS = [
    ("The four-chord loop", "major", [(0, "", 1), (7, "", 1), (9, "m", 1), (5, "", 1)]),
    ("The fifties loop", "major", [(0, "", 1), (9, "m", 1), (5, "", 1), (7, "", 1)]),
    ("ii V I, the I held", "major", [(2, "m7", 1), (7, "7", 1), (0, "maj7", 2)]),
    ("I IV V, the I held", "major", [(0, "", 2), (5, "", 1), (7, "", 1)]),
    ("The four-chord loop from vi", "major", [(9, "m", 1), (5, "", 1), (0, "", 1), (7, "", 1)]),
    ("The minor loop down to V", "minor", [(0, "m", 1), (10, "", 1), (8, "", 1), (7, "", 1)]),
    ("The minor loop by thirds", "minor", [(0, "m", 1), (8, "", 1), (3, "", 1), (10, "", 1)]),
    ("The Dorian vamp", "Dorian", [(0, "m", 2), (5, "", 2)]),
    ("Round the circle of fifths", "major", [(9, "m", 1), (2, "m", 1), (7, "", 1), (0, "", 1)]),
]


# Each setting's range over the device's pads and its number of different notes, as the user found them on the device
SETTING_RANGES = {"exquis": (40, 41), "tonnetz": (70, 61), "tonnetz_straight": (40, 41), "tonnetz_counter": (70, 57),
                  "exquis_tilted": (40, 37), "tonnetz_fourths": (50, 51), "chromatic": (60, 61),
                  "exquis_counter": (30, 29)}


# Each setting's room along the player's right, up-right and up-left (the step a pad makes, the longest line of pads),
# as measured by hand on the device's pads before the code had it
SETTING_ROOM = {"exquis": [(1, 6), (4, 11), (3, 11)], "tonnetz": [(7, 11), (4, 11), (-3, 6)],
                "tonnetz_straight": [(7, 6), (4, 11), (-3, 11)], "tonnetz_counter": [(7, 11), (4, 6), (-3, 11)],
                "exquis_tilted": [(1, 11), (4, 11), (3, 6)], "tonnetz_fourths": [(5, 11), (-4, 11), (-9, 6)],
                "chromatic": [(1, 6), (6, 11), (5, 11)], "exquis_counter": [(1, 11), (4, 6), (3, 11)]}


def room_props():
    def longest_run(step):  # walked pad by pad from each pad of the device, stopping at the edge
        best = 0
        for a, b in pads.WINDOW:
            k = 0
            while pads.on_device((a + k * step[0], b + k * step[1])):
                k += 1
            best = max(best, k)
        return best
    report("the device's straight lines: 6 pads in a row, 11 along each diagonal, the same as walked pad by pad",
           {d: pads.line(d) for d in pads.NEIGHBOURS
            if pads.line(d) != longest_run(d) or pads.line(d) != (6 if d[0] + d[1] == 0 else 11)}, len(pads.NEIGHBOURS))
    report("each setting's room along right, up-right and up-left; a layout's steps there are the layout's own",
           {s: pads.room(s) for s, st_ in pads.SETTINGS.items() if pads.room(s) != SETTING_ROOM[s]
            or (st_.layout is not None and [x for x, _ in pads.room(s)] != [pads.pitch(st_.layout, d) for d in pads.FORWARD])},
           len(pads.SETTINGS))
    bad = {}
    for size in range(1, 37):
        for k in range(-40, 41):
            m = best_layout.comes_back(k, size)
            if m < 1 or (m * k) % size or any((j * k) % size == 0 for j in range(1, m)):
                bad[(k, size)] = m
    report("steps of k bring the same note back after comes_back of them, and not before, on clocks of 1 to 36 notes",
           bad | ({} if [best_layout.comes_back(k) for k in (7, 5, 1, 4, 3, -3, 6)] == [12, 12, 12, 3, 4, 4, 2]
                  else {"12 notes": "not 12, 12, 12, 3, 4, 4, 2"}), 36 * 81)
    report("on the Tonnetz layout three pads up-right are an octave up, four up-left an octave down; from E, G♯ one "
           "pad up-right (+4) and on pad (-2, 4) (-20)",
           {p: "differs" for p in PATCH if pads.pitch("tonnetz", moved_by(p, (3, 0))) != pads.pitch("tonnetz", p) + 12
            or pads.pitch("tonnetz", moved_by(p, (0, 4))) != pads.pitch("tonnetz", p) - 12}
           | ({} if (pads.pitch("tonnetz", (1, 0)), pads.pitch("tonnetz", (-2, 4))) == (4, -20) else {"example": "differs"}),
           len(PATCH))


# Each setting's strips along the player's right, up-right and up-left (the step a pad makes, the most triangles in a
# row of pads that way, between two lines side by side), typed by hand: 9 along the short lines, 17 along the long ones
SETTING_STRIPS = {"exquis": [(1, 9), (4, 17), (3, 17)], "tonnetz": [(7, 17), (4, 17), (-3, 9)],
                  "tonnetz_straight": [(7, 9), (4, 17), (-3, 17)], "tonnetz_counter": [(7, 17), (4, 9), (-3, 17)],
                  "exquis_tilted": [(1, 17), (4, 17), (3, 9)], "tonnetz_fourths": [(5, 17), (-4, 17), (-9, 9)],
                  "chromatic": [(1, 9), (6, 17), (5, 17)], "exquis_counter": [(1, 17), (4, 9), (3, 17)]}
# The scale each cycle's notes make on the root of any of its chords (None: every note)
CYCLE_SCALES = {("P", "L"): "augmented", ("P", "R"): "diminished (half-whole)", ("L", "R"): None}


def cycle_props():
    pairs = list(triads.PAIRS)
    bad = {}
    for x, y in pairs:
        length = 2 * best_layout.comes_back(int(triads.moved_by(x, y)))
        split = triads.cycles(x, y)
        for t in triads.TRIADS:
            c = triads.cycle(x, y, t)
            walked = [t]
            for k in range(len(c)):
                walked.append(triads.FLIPS[(x, y)[k % 2]](walked[-1]))
            if len(c) != length or len(set(c)) != len(c) or walked[:-1] != c or walked[-1] != t:
                bad[(x, y, t)] = c
        if [len(c) for c in split] != [length] * (len(triads.TRIADS) // length) or \
                sorted(t for c in split for t in c) != sorted(triads.TRIADS):
            bad[(x, y)] = [len(c) for c in split]
    report("two flips alternated come back after twice the steps their root move takes (comes_back): P and L 6 "
           "chords, P and R 8, L and R 24, none twice, and the 24 triads split into 4, 3 and 1 such cycles",
           bad | ({} if [len(triads.cycle(x, y, triads.TRIADS[0])) for x, y in pairs] == [6, 8, 24] else {"lengths": "not 6, 8, 24"}),
           len(pairs) * (len(triads.TRIADS) + 1))
    bad = {}
    for x, y in pairs:
        for c in triads.cycles(x, y):
            used = {n for t in c for n in triads.notes(t)}
            roots = {t.root for t in c}
            named = {r: scales.symmetric_named(r, used) for r in range(12)}
            want = CYCLE_SCALES[(x, y)]
            inside = [t for t in triads.TRIADS if set(triads.notes(t)) <= used]
            if (want is None and (len(used) != 12 or any(named.values()))) \
                    or (want is not None and {r for r, n in named.items() if n == want} != roots) \
                    or sorted(inside) != sorted(c):
                bad[(x, y, c[0])] = sorted(used)
    report("a cycle's notes are the augmented scale (P and L) or the half-whole diminished one (P and R) on the root of "
           "each of its chords and no other note, all 12 for L and R; its chords are the triads inside them",
           bad, sum(len(triads.cycles(x, y)) for x, y in pairs))
    bad = {}
    for r in range(12):
        for start in (triads.Triad(PitchClass(r), False), triads.Triad(PitchClass(r), True)):
            six = set(triads.cycle("R", "L", start)[:6])
            home = up(PitchClass(r), 10 if not start.major else 0)
            key = {triads.Triad(root, kind == "maj") for root, kind in modes.chords_on(home, "major") if kind != "dim"}
            if (six == key) != (not start.major):
                bad[start] = sorted(six)
    report("in the L and R cycle, six chords in a row from a minor chord (R first) are the major and minor chords of "
           "the major key a whole step down (Dm F Am C Em G: C major); from a major chord they are not a key", bad, 24)
    bad = {}
    for s_, st_ in pads.SETTINGS.items():
        if pads.strips(s_) != SETTING_STRIPS[s_] or [x for x, _ in pads.strips(s_)] != [x for x, _ in pads.room(s_)]:
            bad[s_] = pads.strips(s_)
    report("each setting's strips: the most triangles in a row along right, up-right and up-left, as typed by hand, "
           "along the steps of its room", bad, len(pads.SETTINGS))
    bad = {}
    for d in pads.NEIGHBOURS:
        for e in (pads.turn(d), pads.unturn(d)):
            def triad_at(k):
                corners = [pads.zigzag((0, 0), d, e, j) for j in (k, k + 1, k + 2)]
                held = {pc(pads.pitch("tonnetz", q)) for q in corners}
                return next((t for t in triads.TRIADS if set(triads.notes(t)) == held), None)
            row = [triad_at(k) for k in range(2 * len(triads.TRIADS) + 2)]
            pair = triads.along(pads.pitch("tonnetz", d))
            first = next((f for f in "PLR" if row[0] and triads.FLIPS[f](row[0]) == row[1]), None)
            second = next((f for f in "PLR" if row[1] and triads.FLIPS[f](row[1]) == row[2]), None)
            c = triads.cycle(first, second, row[0]) if first and second else []
            if None in row or pair is None or {first, second} != set(pair) or \
                    any(row[k] != c[k % len(c)] for k in range(len(row))):
                bad[(d, e)] = row[:4]
    report("on the Tonnetz layout every row of triangles along a line of pads is a cycle of two flips, the one along "
           "the line's step (triads.along: a fifth L and R, a major third P and L, a minor third P and R), round and round",
           bad, 2 * len(pads.NEIGHBOURS))



def utt_props():
    """The moves as Hook's triples (hearsight/utt.py): of_move, act, mul, inv, tau, RIEMANN, the tours' words."""
    bad = {}
    for name, f in utt.MOVE_FUNCTIONS.items():
        if utt.of_move(f) != utt.MOVES[name] or any(utt.act(utt.MOVES[name], t) != f(t) for t in triads.TRIADS):
            bad[name] = utt.of_move(f)
    notes12 = [PitchClass(k) for k in range(12)]
    for a in notes12:
        for b in notes12:
            if utt.of_move(lambda t, a=a, b=b: triads.mirror(a, b, t)) is not None:
                bad[("mirror", a, b)] = "uniform"
    report("each move's triple (utt.MOVES) is what it does to every triad (of_move, act); no mirror is uniform", bad,
           len(utt.MOVES) + 144)
    bad = {}
    probe = [triads.TRIADS[0], triads.TRIADS[1], triads.TRIADS[17]]
    for u in utt.ALL:
        if utt.mul(u, utt.inv(u)) != utt.ONE or utt.mul(utt.inv(u), u) != utt.ONE or utt.mul(utt.ONE, u) != u:
            bad[u] = "inverse"
        for v in utt.ALL:
            uv = utt.mul(u, v)
            if any(utt.act(uv, t) != utt.act(v, utt.act(u, t)) for t in probe) or utt.tau(uv) != (utt.tau(u) + utt.tau(v)) % 12:
                bad[(u, v)] = uv
    rng = random.Random(0)
    for _ in range(2000):
        u, v, w = (rng.choice(utt.ALL) for _ in range(3))
        if utt.mul(utt.mul(u, v), w) != utt.mul(u, utt.mul(v, w)):
            bad[(u, v, w)] = "not associative"
    report("the product rule (utt.mul) is the composition of the actions on all 288 x 288 pairs (a uniform move is "
           "fixed by C and Cm), tau adds up, each triple has an inverse (utt.inv), 2000 triples associate", bad, 288 * 288 + 2288)
    bad = {}
    group, edge = {utt.ONE}, [utt.ONE]
    while edge:
        edge = [x for x in {utt.mul(u, utt.MOVES[f]) for u in edge for f in "LR"} if x not in group]
        group |= set(edge)
    if group != set(utt.RIEMANN) or len(group) != 24:
        bad["L and R"] = len(group)
    for u in utt.ALL:
        if utt.commutes_with_mirrors(u) != (utt.tau(u) == 0):
            bad[u] = utt.commutes_with_mirrors(u)
    report("L and R make the 24 triples with tau = 0 (utt.RIEMANN), and those are the ones commuting with every mirror",
           bad, 1 + len(utt.ALL))
    bad, n = {}, 0
    for w in triads.tours(triads.TRIADS[0]):
        for k in range(1, len(w) + 1):
            if len(w) % k or w[:k] * (len(w) // k) != w:
                continue
            n += 1
            u = utt.word(w[:k])  # type: ignore[arg-type]
            if not utt.is_schritt(u) or utt.order(u) * k != len(triads.TRIADS):
                bad[w[:k]] = (u, utt.order(u))
    ppppr = utt.word("PPPPPR")  # type: ignore[arg-type]
    if not (utt.is_schritt(ppppr) and utt.order(ppppr) * 6 == 24) or triads.is_triad_tour(list("PPPPPR"), triads.TRIADS[0]):  # type: ignore[arg-type]
        bad["PPPPPR"] = "the converse example"
    report("every word that tours the 24 triads, of any length (the 124 tours from C cut where they repeat), multiplies "
           "to a schritt of order 24 / length; not the other way round (P P P P P R)", bad, n + 1)


def tour_props():
    """The tours of the 24 triads (triads.met, is_tour, tours, tour_kinds, repeating_tours, TOURS, key_stretch)."""
    start = triads.TRIADS[0]
    found = triads.tours(start)
    bad = {}
    for w in found:
        walked = triads.met(lambda f, t: triads.FLIPS[f](t), list(w), start)
        if len(w) != len(triads.TRIADS) or not triads.is_triad_tour(list(w), start) or sorted(walked) != sorted(triads.TRIADS):
            bad[w] = walked[:4]
    cycles = {frozenset(frozenset((a, b)) for a, b in zip(ts, ts[1:] + ts[:1]))
              for ts in (triads.tour(list(w), start) for w in found)}
    if len(found) != 124 or len(cycles) != 62 or len(set(found)) != len(found):
        bad["count"] = (len(found), len(cycles))
    # every word of 24 flips that tours from C is found: each found word read backwards from C, P, L, R undone, is
    # found too (the same cycle the other way round), and a word one flip changed is not a tour
    for w in found[:20]:
        back = "".join(reversed(w))
        if back not in found:
            bad[("back", w)] = back
    report("every tour of the 24 triads from C by P, L, R (triads.tours): 124 words of 24 flips, each a tour "
           "(is_triad_tour), 62 cycles each found both ways round", bad, len(found) + 21)
    bad = {}
    kinds = triads.tour_kinds()
    for k in kinds:
        others = [w for w in found if triads.least_turn(w) == k]
        if not others:
            bad[k] = "no tour"
    for t in triads.TRIADS:
        if sorted({triads.least_turn(w) for w in triads.tours(t)}) != kinds:
            bad[t] = "other kinds"
    report("the tours up to where they start and which way round (triads.tour_kinds): 8, the same from every triad",
           bad | ({} if len(kinds) == 8 else {"count": len(kinds)}), len(kinds) + len(triads.TRIADS))
    bad = {}
    turns = {"".join(w): triads.least_turn("".join(w)) for w in triads.TOURS.values()}
    if sorted(min(w[i:] + w[:i] for i in range(len(w))) for w in turns) != sorted(triads.repeating_tours()):
        bad["words"] = (sorted(turns), triads.repeating_tours())
    for name, w in triads.TOURS.items():
        if name != "".join(w) or not all(triads.is_triad_tour(w, t) for t in triads.TRIADS):
            bad[name] = w
        if not {f for f in w} >= ({"P", "L", "R"} if name != "LR" else {"L", "R"}):
            bad[(name, "flips")] = w
    report("the guide's five tours (triads.TOURS) are the tours whose word repeats sooner than every 24 flips "
           "(repeating_tours, one each), each from every triad; L R the only one without P",
           bad, len(triads.TOURS) + 1)
    bad = {}
    n = 0
    for w in triads.TOURS.values():
        for t in triads.TRIADS[::5]:
            cs = [*triads.tour(w, t), t]
            for e in range(len(cs)):
                n += 1
                got = triads.key_stretch(cs, e)
                fits = [k for k in range(12) if all(set(triads.notes(c)) <= {up(PitchClass(k), d) for d in scales.MAJOR_SCALE}
                                                    for c in cs[max(0, e - 2):e + 1])]
                if got is None:
                    if e >= 2 and fits:
                        bad[(w, t, e)] = "none, where three fit"
                    continue
                first, key = got
                span = cs[first:e + 1]
                scale = {up(key, d) for d in scales.MAJOR_SCALE}
                before = cs[first - 1:e + 1] if first else None
                if len(span) < 3 or any(not set(triads.notes(c)) <= scale for c in span) or \
                        (before and any(all(set(triads.notes(c)) <= {up(PitchClass(k), d) for d in scales.MAJOR_SCALE}
                                            for c in before) for k in range(12))):
                    bad[(w, t, e)] = got
    report("a tour's stretch in one major key (triads.key_stretch): at least three chords, all in the key's scale, "
           "as far back as one key holds them; none only where the last three share no key", bad, n)

# Each setting's bands along the player's right, up-right and up-left (the step a pad makes, the most sides in a row
# with both their triangles on the device), typed by hand: 5 along a row of the device, 8 along each diagonal
SETTING_BANDS = {"exquis": [(1, 5), (4, 8), (3, 8)], "tonnetz": [(7, 8), (4, 8), (-3, 5)],
                 "tonnetz_straight": [(7, 5), (4, 8), (-3, 8)], "tonnetz_counter": [(7, 8), (4, 5), (-3, 8)],
                 "exquis_tilted": [(1, 8), (4, 8), (3, 5)], "tonnetz_fourths": [(5, 8), (-4, 8), (-9, 5)],
                 "chromatic": [(1, 5), (6, 8), (5, 8)], "exquis_counter": [(1, 8), (4, 5), (3, 8)]}
# The ring of the augmented triads (low notes) and the P and L cycle after each, typed from the textbook's description
RING = [(0, "C Cm G♯ G♯m E Em"), (3, "D♯ D♯m B Bm G Gm"), (2, "D Dm A♯ A♯m F♯ F♯m"), (1, "C♯ C♯m A Am F Fm")]


def aug_props():
    """S, N, H; the half steps between two chords; the augmented triads, their regions, the ring and the Cube Dance;
    the walks of three flips; the grades of mediants; an augmented triad's region on the Tonnetz pads."""
    named = {SHARP_NAMES[t.root] + ("" if t.major else "m"): t for t in triads.TRIADS}
    C = named["C"]
    # S, N, H: their chains, each undoes itself, the notes kept and the half steps moved
    bad = {}
    for t in triads.TRIADS:
        for f, kept, moved in (("S", 1, 2), ("N", 1, 2), ("H", 0, 3)):
            u = triads.MORE[f](t)
            if u != triads.run(triads.CHAINS[f], t) or u != triads.run(triads.CHAINS[f][::-1], t) or \
                    triads.MORE[f](u) != t or len(triads.held(t, u)) != kept or triads.half_steps(t, u) != moved:
                bad[(f, t)] = u
        if [triads.half_steps(t, triads.FLIPS[f](t)) for f in "PLR"] != [1, 1, 2]:
            bad[("PLR", t)] = "half steps"
    if [triads.MORE[f](C) for f in "SNH"] != [named["C♯m"], named["Fm"], named["G♯m"]]:
        bad["from C"] = [triads.MORE[f](C) for f in "SNH"]
    report("S, N and H are their chains of three flips (either way round), undo themselves, keep 1, 1 and 0 notes and "
           "move 2, 2 and 3 half steps (P and L 1, R 2); from C: C♯m, Fm, A♭m", bad, 24 * 4 + 1)
    # The half steps: a distance on the 28 chords, at most 6 between triads, from C as counted by hand
    dance = triads.DANCE
    d = {(a, b): triads.half_steps(a, b) for a in dance for b in dance}
    bad = {}
    for a in dance:
        for b in dance:
            if d[a, b] != d[b, a] or (d[a, b] == 0) != (a == b):
                bad[(a, b)] = d[a, b]
            for c in dance:
                if d[a, c] > d[a, b] + d[b, c]:
                    bad[(a, b, c)] = "triangle"
    counts = Counter(d[C, t] for t in triads.TRIADS)
    far = [t for t in triads.TRIADS if d[C, t] == 6]
    if max(d[a, b] for a in triads.TRIADS for b in triads.TRIADS) != 6 or far != [named["D"], named["F♯"], named["A♯"]] \
            or counts != Counter({0: 1, 1: 2, 2: 5, 3: 7, 4: 3, 5: 3, 6: 3}):
        bad["from C"] = (far, counts)
    report("half steps: symmetric, zero only from a chord to itself, never shorter through a third chord, on the 28 "
           "chords; at most 6 between triads, from C to D, F♯ and B♭; from C 1, 2, 5, 7, 3, 3, 3 triads at 0 to 6",
           bad, len(dance) ** 3 + 1)
    # The regions: one note of the augmented triad lowered gives its major triads, one raised its minor triads
    bad = {}
    seen = []
    for a in triads.AUGMENTED:
        notes = triads.chord_of(a)
        made = []
        for i in range(3):
            for step in (-1, 1):
                moved = {up(x, Interval(step)) if j == i else x for j, x in enumerate(notes)}
                made += [t for t in triads.TRIADS if set(triads.notes(t)) == moved and t.major == (step < 0)]
        if sorted(made) != sorted(triads.region(a)) or len(made) != 6 or \
                {t.root for t in made if t.major} != set(notes) or \
                {t.root for t in made if not t.major} != {up(x, Interval(1)) for x in notes}:
            bad[a] = triads.region(a)
        seen += triads.region(a)
    if sorted(seen) != sorted(triads.TRIADS) or any(t not in triads.region(triads.region_of(t)) for t in triads.TRIADS):
        bad["split"] = len(seen)
    report("an augmented triad's region: one note lowered a half step gives its 3 major triads (on its notes), one "
           "raised its 3 minor triads (a half step above them); the 4 regions hold each of the 24 triads once",
           bad, len(triads.AUGMENTED) + 1)
    bad = {}
    for t in triads.TRIADS:
        a = triads.region_of(t)
        for f in "RSN":
            u = (triads.FLIPS.get(f) or triads.MORE[f])(t)
            if triads.region_of(u) != a or triads.half_steps(t, a) + triads.half_steps(a, u) != triads.half_steps(t, u):
                bad[(f, t)] = u
        for f in "PLH":
            u = (triads.FLIPS.get(f) or triads.MORE[f])(t)
            if triads.region_of(u) == a:
                bad[(f, t)] = u
    report("R, S and N stay in a region, through its augmented triad (one half step in, one out); P, L and H leave it",
           bad, 24 * 6)
    # The ring and the Cube Dance: the ring as typed; lines between chords that keep two notes and move one a half
    # step (or, from an augmented triad, its region); the fewest lines between two chords is their half steps
    got = [(a.low, " ".join(SHARP_NAMES[t.root] + ("" if t.major else "m") for t in c)) for a, c in triads.ring()]
    bad = {} if got == RING else {"ring": got}
    def line(a, b):
        x, y = triads.chord_of(a), triads.chord_of(b)
        shared = [n for n in x if n in y]
        rest = [(p, q) for p in x for q in y if p not in shared and q not in shared]
        return len(shared) == 2 and len(rest) == 1 and min(between(*rest[0]), between(*rest[0][::-1])) == 1
    lines = {(a, b) for a in dance for b in dance if line(a, b)}
    for a in dance:
        if sorted(b for b in dance if (a, b) in lines) != sorted(triads.neighbours(a)) or \
                len(triads.neighbours(a)) != (6 if isinstance(a, triads.Augmented) else 3):
            bad[a] = triads.neighbours(a)
    if len(lines) != 2 * 48:
        bad["lines"] = len(lines) // 2
    for a in dance:
        far_ = {a: 0}
        layer = [a]
        while layer:
            nxt_layer = []
            for c in layer:
                for b in dance:
                    if (c, b) in lines and b not in far_:
                        far_[b] = far_[c] + 1
                        nxt_layer.append(b)
            layer = nxt_layer
        for b in dance:
            p = triads.path(a, b)
            if far_.get(b) != d[a, b] or len(p) != d[a, b] + 1 or p[0] != a or p[-1] != b or \
                    any((x, y) not in lines for x, y in zip(p, p[1:], strict=False)):
                bad[(a, b)] = (far_.get(b), p)
    report("the ring C+, E♭+, D+, D♭+ with its P and L cycles as typed; the Cube Dance's lines are the moves of one note "
           "by a half step, 3 from a triad, 6 from an augmented triad, 48 in all; the fewest lines between two chords "
           "is their half steps, and triads.path walks that many", bad, len(dance) ** 2 + len(dance) + 2)
    # The walks of three flips: six triads holding one note, the note the first two flips keep
    bad = {}
    for w in itertools.permutations("PLR"):
        for t in triads.TRIADS:
            walked = triads.walk(w, t)
            x = triads.kept_by(w, t)
            if len(walked) != 6 or len(set(walked)) != 6 or sorted(walked) != sorted(triads.holding(x)) or \
                    x not in triads.held(t, triads.FLIPS[w[0]](t)):
                bad[(w, t)] = walked
    if [triads.kept_by(w, C) for w in ("PLR", "RLP", "PRL", "LRP", "LPR", "RPL")] != [0, 0, 7, 7, 4, 4]:
        bad["from C"] = "kept"
    report("every order of P, L, R walks the 6 triads holding the note its first two flips keep (from C: P L R and "
           "R L P round C, P R L and L R P round G, L P R and R P L round E)", bad, 6 * 24 + 1)
    # Mediants: from C as the textbook's grades say, and 2, 4, 2 from every chord
    want = {"Em": 1, "Am": 1, "E": 2, "G♯": 2, "D♯": 2, "A": 2, "G♯m": 3, "D♯m": 3}
    bad = {n: triads.mediant_grade(C, t) for n, t in named.items() if triads.mediant_grade(C, t) != want.get(n)}
    for t in triads.TRIADS:
        grades = Counter(triads.mediant_grade(t, u) for u in triads.TRIADS)
        if [grades[g] for g in (1, 2, 3)] != [2, 4, 2]:
            bad[t] = grades
    report("mediants of C: grade 1 Em and Am, grade 2 E, A♭, E♭, A, grade 3 A♭m and E♭m; every chord 2, 4, 2",
           bad, 24 + 24)
    # On the pads: an augmented triad's line and region on the Tonnetz layout, and the bands on the device
    bad = {}
    for a in range(-6, 7):
        for b in range(-6, 7):
            line_ = {pc(pads.pitch("tonnetz", (a + k, b))) for k in range(3)}
            aug = triads.augmented(pc(pads.pitch("tonnetz", (a, b))))
            chords = [next((t for t in triads.TRIADS if set(triads.notes(t)) == {pc(pads.pitch("tonnetz", q)) for q in tri}), None)
                      for tri in pads.region_triangles((a, b))]
            nxt = triads.augmented(pc(pads.pitch("tonnetz", (a, b - 1))))
            third_on = triads.augmented(up(pc(pads.pitch("tonnetz", (a, b))), Interval(3)))
            if line_ != set(triads.chord_of(aug)) or sorted(c for c in chords if c) != sorted(triads.region(aug)) or \
                    [c.major for c in chords if c] != [True, False] * 3 or \
                    nxt != third_on:
                bad[(a, b)] = chords
    for s_ in pads.SETTINGS:
        if pads.bands(s_) != SETTING_BANDS[s_] or [x for x, _ in pads.bands(s_)] != [x for x, _ in pads.room(s_)]:
            bad[s_] = pads.bands(s_)
    whole = {s_: [n // 3 for step, n in pads.bands(s_) if step == 4] for s_, st_ in pads.SETTINGS.items() if st_.layout == "tonnetz"}
    if whole != {"tonnetz": [2], "tonnetz_straight": [2], "tonnetz_counter": [1]}:
        bad["whole regions"] = whole
    report("on the Tonnetz layout three pads up-right are an augmented triad, the six triangles on them its region "
           "(up major, down minor), the next line a minor third along the next of the ring; each setting's bands as "
           "typed by hand: 2, 2 and 1 whole regions along the major thirds of the tilted, straight and counter-tilted "
           "Tonnetz", bad, 13 * 13 + len(pads.SETTINGS) + 1)

def sharing_props():
    """R′ and the 12 triads that share a note with a triad (triads.R_prime, sharing)."""
    named = {SHARP_NAMES[t.root] + ("" if t.major else "m"): t for t in triads.TRIADS}
    C = named["C"]
    bad = {}
    for t in triads.TRIADS:
        u = triads.R_prime(t)
        kept = triads.held(t, u)
        if triads.R_prime(u) != t or u.major == t.major or kept != [triads.notes(t)[2 if t.major else 0]] or \
                u != triads.run(triads.R_PRIME_CHAIN, t) or u != triads.run(triads.R_PRIME_CHAIN[::-1], t) or \
                triads.half_steps(t, u) != 4:
            bad[t] = (u, kept)
        # S and N stay in the region of the augmented triad, R′ leaves it
        if triads.region_of(triads.S(t)) != triads.region_of(t) or triads.region_of(triads.N(t)) != triads.region_of(t) \
                or triads.region_of(u) == triads.region_of(t):
            bad[("region", t)] = triads.region_of(u)
    if triads.R_prime(C) != named["Gm"] or triads.R_PRIME_CHAIN != ("L", "R", "P"):
        bad["from C"] = triads.R_prime(C)
    report("R′ undoes itself, changes the kind, keeps one note (the fifth of a major triad, the root of a minor one), is "
           "L R P and P R L, moves 4 half steps and leaves the augmented triad's region that S and N stay in; C to Gm",
           bad, 2 * 24 + 1)
    bad = {}
    words = ["".join(w) for w in triads.TWO_FLIPS]
    for t in triads.TRIADS:
        got = triads.sharing(t)
        brute = sorted(u for u in triads.TRIADS if u != t and triads.held(t, u))
        two = [s for s in got if len(s.kept) == 2]
        if sorted(s.triad for s in got) != brute or len(got) != 12 or len(two) != 3 or \
                any(len(s.kept) != 1 for s in got[3:]) or [s.name for s in two] != ["P", "L", "R"]:
            bad[t] = [s.name for s in got]
            continue
        for s in got:
            u = s.triad
            back = {x.triad: x for x in triads.sharing(u)}
            word = list(s.name) if s.name in words else None
            if s.kept != triads.held(t, u) or t not in back or back[t].kept != triads.held(u, t) or \
                    (s.name in triads.FLIPS and triads.FLIPS[s.name](t) != u) or \
                    (s.name in triads.CORNERS and triads.CORNERS[s.name](t) != u) or \
                    (word is not None and (triads.run(word, t) != u or u.major != t.major)) or \
                    (len(s.kept) == 1 and (s.name in triads.CORNERS) == (u.major == t.major)):
                bad[(t, s.name)] = u
        # each corner: one of the other kind (N, S or R′) and two of the same kind
        for note in triads.notes(t):
            at = [s for s in got if s.kept == [note]]
            if len(at) != 3 or at[0].name not in triads.CORNERS or any(s.triad.major != t.major for s in at[1:]):
                bad[(t, note)] = [s.name for s in at]
        if sorted(s.name for s in got) != sorted(["P", "L", "R", *triads.CORNERS, *words]):
            bad[(t, "names")] = [s.name for s in got]
        strong = [s.name for s in got if ls.strong(t.root, s.triad.root)]
        if len(strong) != 5:
            bad[(t, "strong")] = strong
    want = "Cm P, Em L, Am R, Fm N, F RL, G♯ PL, C♯m S, E LP, A RP, Gm R′, D♯ PR, G LR"
    got_c = ", ".join(SHARP_NAMES[s.triad.root] + ("" if s.triad.major else "m") + " " + s.name for s in triads.sharing(C))
    if got_c != want:
        bad["from C"] = got_c
    report("sharing: exactly the 12 triads with a note in common (by brute force), 3 keeping two notes (P, L, R) and 3 "
           "at each corner keeping one (N, S or R′ of the other kind first, two words of two flips of the same kind), "
           "each name once and true, the same notes kept both ways, 5 strong root moves among them; from C as typed",
           bad, 24 * 13 + 1)


def pole_props():
    """H, the far side of the cycle: the triads every note reaches by a half step, the six notes of a P and L cycle and
    their octahedron (triads.all_half_steps, hexatonic, faces, joined, opposite)."""
    dist = lambda x, y: min(int(between(x, y)), int(between(y, x)))  # noqa: E731
    bad = {}
    for t in triads.TRIADS:
        got = triads.all_half_steps(t)
        brute = [u for u in triads.TRIADS if not triads.held(t, u) and triads.half_steps(t, u) == 3]
        shifted = {triads.Triad(up(t.root, Interval(1)), t.major), triads.Triad(up(t.root, Interval(11)), t.major)}
        if got != brute or len(got) != 3 or set(got) != shifted | {triads.H(t)} or \
                [u for u in got if u.major != t.major] != [triads.H(t)]:
            bad[t] = got
    report("all_half_steps: three triads from each, a half step up, a half step down and H, the only one of the other "
           "kind; exactly those with no note in common 3 half steps away", bad, 24)
    bad = {}
    for t in triads.TRIADS:
        six, h = triads.hexatonic(t), triads.H(t)
        own = triads.notes(t)
        if triads.held(t, h) or sorted(own + triads.notes(h)) != six or h not in triads.cycle("P", "L", t):
            bad[(t, "leftover")] = six
        fs = triads.faces(t)
        tri = [f for f in fs if isinstance(f, triads.Triad)]
        if len(fs) != 8 or sorted(tri) != sorted(triads.cycle("P", "L", t)) or len(fs) - len(tri) != 2:
            bad[(t, "faces")] = fs
            continue
        for x in six:
            o = triads.opposite(x, t)
            if [y for y in six if triads.joined(x, y, t)] != [y for y in six if y not in (x, o)] or \
                    [y for y in six if dist(x, y) == 1] != [o] or triads.opposite(o, t) != x:
                bad[(t, x)] = o
        # H takes each note to its opposite: from major the root and the third down, the fifth up; from minor the
        # root down, the third and the fifth up
        steps = [-1, -1, 1] if t.major else [-1, 1, 1]
        if [triads.opposite(x, t) for x in own] != [up(x, Interval(d)) for x, d in zip(own, steps, strict=True)] or \
                sorted(triads.opposite(x, t) for x in own) != sorted(triads.notes(h)):
            bad[(t, "through the centre")] = [triads.opposite(x, t) for x in own]
        for f in fs:
            notes_f = triads.chord_of(f)
            if any((x in notes_f) == (triads.opposite(x, t) in notes_f) for x in own):
                bad[(t, f, "one of each pair")] = notes_f
            far = [g for g in fs if sorted(triads.chord_of(g)) == sorted(triads.opposite(x, t) for x in notes_f)]
            if len(far) != 1 or set(triads.chord_of(far[0])) & set(notes_f) or \
                    isinstance(far[0], triads.Augmented) != isinstance(f, triads.Augmented) or \
                    (f == t and far[0] != h):
                bad[(t, f, "opposite face")] = far
            for g in fs:
                if triads.half_steps(f, g) + len(set(notes_f) & set(triads.chord_of(g))) != 3:
                    bad[(t, f, g)] = triads.half_steps(f, g)
        pl, lp = triads.cycle("P", "L", t), triads.cycle("L", "P", t)
        if pl[3] != h or lp[3] != h or [triads.half_steps(t, u) for u in pl] != [0, 1, 2, 3, 2, 1]:
            bad[(t, "far chord")] = pl
    C = triads.Triad(PitchClass(0), True)
    named = lambda c: SHARP_NAMES[c.low] + "+" if isinstance(c, triads.Augmented) else \
        SHARP_NAMES[c.root] + ("" if c.major else "m")  # noqa: E731
    if " ".join(map(named, triads.faces(C))) != "C Cm E Em G♯ G♯m C+ D♯+" or \
            [triads.opposite(x, C) for x in triads.notes(C)] != [11, 3, 8]:
        bad["from C"] = [named(f) for f in triads.faces(C)]
    report("the octahedron of a P and L cycle: a triad and its H share no note and hold its six notes; 8 faces, the "
           "cycle's six triads and two augmented triads, each holding one note of each opposite pair; each note joined "
           "to four, its opposite the one note a half step away; H takes each note to its opposite (major: root and "
           "third down, fifth up; minor: root down, third and fifth up), each face to the disjoint opposite face; two "
           "faces 3 half steps apart less the notes they share; H's chord the far chord of the cycle; from C as typed",
           bad, 24 * (6 + 8 * 9 + 3) + 1)


def near_props():
    """The chords a half step away (triads.largest_step, near), read again here by moving the notes: each note of a
    triad up or down by at most k half steps, each to a different note, and the triads the three land on."""
    dist = lambda x, y: min(int(between(x, y)), int(between(y, x)))  # noqa: E731
    bad = {}

    def reached(t, k):
        found = {}
        for steps in itertools.product(range(-k, k + 1), repeat=3):
            moved = [up(x, Interval(d)) for x, d in zip(triads.notes(t), steps, strict=True)]
            for u in triads.TRIADS:
                if len(set(moved)) == 3 and sorted(moved) == sorted(triads.notes(u)):
                    found.setdefault(u, min(found.get(u, 99), sum(map(abs, steps))))
        return found

    for t in triads.TRIADS:
        one, two = reached(t, 1), reached(t, 2)
        for u in triads.TRIADS:
            want = 0 if u == t else 1 if u in one else 2 if u in two else 3
            if triads.largest_step(t, u) != want:
                bad[(t, u, "largest")] = triads.largest_step(t, u)
        each = triads.near(t, 1, 3)
        if sorted(n.triad for n in each) != sorted(u for u in one if u != t) or \
                [n.moving for n in each] != [1, 1, 2, 2, 2, 2, 3, 3, 3] or \
                any(n.moving != sum(1 for x in triads.notes(t) if x not in triads.notes(n.triad)) or
                    n.total != n.moving or triads.NEAR[n.name](t) != n.triad for n in each) or \
                [n.name for n in each] != ["P", "L", "S", "N", "PL", "LP", "H", "+½", "−½"]:
            bad[(t, "each")] = [n.name for n in each]
        # The two notes that move of S, N, PL and LP go through t's augmented triad: one note to it, one away
        aug = set(triads.chord_of(triads.region_of(t)))
        for n in each:
            if n.moving == 2 and len(aug & (set(triads.notes(t)) | set(triads.notes(n.triad)))) != 3:
                bad[(t, n.name, "region")] = n.triad
        # At most two half steps in all, every note moved by at most 2 and the half steps added up
        brute = sorted(u for u, k in two.items() if u != t and k <= 2)
        total = triads.near(t, 6, 2)
        if sorted(n.triad for n in total) != brute or [n.name for n in total] != ["P", "L", "R", "S", "N", "PL", "LP"] or \
                any(triads.NEAR[n.name](t) != n.triad for n in total):
            bad[(t, "total")] = [n.name for n in total]
    C = triads.Triad(PitchClass(0), True)
    named = lambda c: SHARP_NAMES[c.root] + ("" if c.major else "m")  # noqa: E731
    if " ".join(named(n.triad) for n in triads.near(C, 1, 3)) != "Cm Em C♯m Fm G♯ E G♯m C♯ B" or \
            " ".join(named(n.triad) for n in triads.near(C, 6, 2)) != "Cm Em Am C♯m Fm G♯ E" or \
            dist(PitchClass(0), PitchClass(11)) != 1:
        bad["from C"] = [named(n.triad) for n in triads.near(C, 1, 3)]
    report("near and largest_step, read by moving each note at most one or two half steps: the note that moves most "
           "to each of the 24; nine a half step a note away (P, L; S, N, PL, LP through the augmented triad; H, up, "
           "down), as many notes moving as half steps in all; seven two half steps away in all (P, L, R, S, N, PL, LP); "
           "every name true; from C as typed", bad, 24 * 24 + 24 * 2 + 1)


def move_name_props():
    """The name of a change of chord (triads.move_between): the letter of the move that leads there, else the two
    written from C; read again here from the root's move and the kinds, by note names."""
    bad = {}
    for a in triads.TRIADS:
        names = [triads.move_between(a, b) for b in triads.TRIADS]
        if len(set(names)) != 24:
            bad[(a, "distinct")] = names
        for b, name in zip(triads.TRIADS, names, strict=True):
            leading = [k for k, f in triads.NAMED.items() if f(a) == b]
            mark = lambda t: "" if t.major else "m"  # noqa: E731
            want = leading[0] if leading else f"C{mark(a)} {FLAT_NAMES[between(a.root, b.root)]}{mark(b)}"
            back = triads.move_between(b, a)
            if len(leading) > 1 or name != want or (leading and back != name) or \
                    any(triads.move_between(triads.Triad(up(a.root, Interval(k)), a.major),
                                            triads.Triad(up(b.root, Interval(k)), b.major)) != name for k in (1, 5, 7)):
                bad[(a, b)] = name
    C = triads.Triad(PitchClass(0), True)
    if [triads.move_between(C, triads.Triad(PitchClass(r), False)) for r in range(12)] != \
            ["P", "S", "C Dm", "C E♭m", "L", "N", "C G♭m", "R′", "H", "R", "C B♭m", "C Bm"]:
        bad["from C"] = [triads.move_between(C, triads.Triad(PitchClass(r), False)) for r in range(12)]
    report("move_between: one of the seven moves P L R S N H R′ (at most one leads there, and the same letter names "
           "the way back), else the two written from C; 24 different names from each chord, the same in every key; "
           "from C to the 12 minor chords as typed", bad, 24 * 24 + 1)


def change_props():
    """Changing a chord (triads.voice_leading, flips, steps_with_fifths, fifth_path, fifth_path_names, ranked), read
    again here by other means."""
    bad = {}
    words = [w for n in range(6) for w in itertools.product("PLR", repeat=n)]
    # steps with fifths: P, L, R, and a fifth up or down written here as moving the root 7 or 5 half steps (the
    # 12-note fifth and fourth, Krumhansl 1998, p. 266), every word of up to four of them
    by = {"P": triads.P, "L": triads.L, "R": triads.R,
          "D": lambda t: triads.Triad(up(t.root, Interval(7)), t.major), "D⁻¹": lambda t: triads.Triad(up(t.root, Interval(5)), t.major)}
    reach = {}
    for n in range(5):
        for w in itertools.product(by, repeat=n):
            for a in triads.TRIADS:
                t = a
                for x in w:
                    t = by[x](t)
                reach.setdefault((a, t), n)
    for a in triads.TRIADS:
        for b in triads.TRIADS:
            moves = triads.voice_leading(a, b)
            if sum(m.steps for m in moves) != triads.half_steps(a, b) or \
                    sorted([m.start for m in moves] + triads.held(a, b)) != sorted(triads.notes(a)) or \
                    sorted([m.to for m in moves] + triads.held(a, b)) != sorted(triads.notes(b)) or \
                    any(up(m.start, interval(m.steps if m.up else -m.steps)) != m.to for m in moves):
                bad[(a, b, "voices")] = moves
            fewest = min(len(w) for w in words if triads.run(w, a) == b)
            if triads.flips(a, b) != fewest:
                bad[(a, b, "flips")] = (triads.flips(a, b), fewest)
            way, t = triads.fifth_path(a, b), a
            for name, u in way:
                if by[name](t) != u:
                    bad[(a, b, "fifth path")] = way
                t = u
            names = triads.fifth_path_names(a, b)
            want = [n if n in "PLR" else ("V" if n == "D" else "IV") if a_major else ("v" if n == "D" else "iv")
                    for (n, _), a_major in zip(way, [x.major for x in [a] + [u for _, u in way][:-1]])]
            if triads.steps_with_fifths(a, b) != reach.get((a, b)) or len(way) != reach.get((a, b)) or t != b or names != want or \
                    not reach[(a, b)] <= triads.flips(a, b) <= 2 * reach[(a, b)]:
                bad[(a, b, "with fifths")] = (triads.steps_with_fifths(a, b), reach.get((a, b)), way, names)
        for m in triads.MEASURES:
            groups = triads.ranked(a, m)
            ds = [triads.distance(g[0], m) for g in groups]
            if ds != sorted(set(ds)) or any(triads.distance(c, m) != d for g, d in zip(groups, ds) for c in g) or \
                    sorted(c.triad for g in groups for c in g) != sorted(t for t in triads.TRIADS if t != a):
                bad[(a, m)] = ds
        sizes = [[len(g) for g in triads.ranked(a, m)] for m in triads.MEASURES]
        if sizes != [[3, 9, 11], [9, 12, 2], [3, 6, 8, 5, 1], [5, 10, 7, 1]]:
            bad[(a, "sizes")] = sizes
        # the half steps grouped by the note that moves most: the nearest group the nine of near(a, 1, 3), every group
        # in order of the half steps in all
        halves = triads.ranked(a, "half_steps")
        if {c.triad for c in halves[0]} != {n.triad for n in triads.near(a, 1, 3)} or \
                any([c.half_steps for c in g] != sorted(c.half_steps for c in g) for g in halves):
            bad[(a, "half-step groups")] = [[(c.triad, c.half_steps) for c in g] for g in halves]
    report("voice_leading adds up to half_steps, each note once, the kept ones still; flips the shortest of every word "
           "of up to five flips; steps_with_fifths the shortest of every word of up to four of P, L, R and a fifth up or "
           "down, between the flips and half of them, fifth_path that long, each move the one it names, ending there, "
           "its names V and IV (v and iv from a minor chord) for the fifths; ranked in groups nearest first, every other chord once, the sizes the same from "
           "every chord, the half steps' nearest group the nine a half step a note away, each group by the half steps in all",
           bad, 24 * 24 * 2 + 24 * 5)


def shape_props():
    """Chords of any shape (hearsight/shapes.py, triads.voices, steps_apart, largest_apart), read again by other means."""
    bad = {}
    small = [*shapes.THREE, *shapes.FOUR]
    others = [shapes.Chord(PitchClass(r), s) for s in small for r in range(12)]
    for s in small:
        a = shapes.Chord(PitchClass(0), s)
        xs = shapes.notes(a)
        for b in others:
            ys = shapes.notes(b)
            vs, apart, most = triads.voices(xs, ys), triads.steps_apart(xs, ys), triads.largest_apart(xs, ys)
            kept = [x for x in xs if x in ys]
            if sum(v.steps for v in vs) != apart or set(xs) != {v.start for v in vs} | set(kept) or \
                    set(ys) != {v.to for v in vs} | set(kept) or \
                    any(up(v.start, interval(v.steps if v.up else -v.steps)) != v.to for v in vs) or \
                    most > max([v.steps for v in vs], default=0) or most > apart:
                bad[(a, b, "voices")] = (vs, apart, most)
            for k in (5, 7):
                for f in (lambda x: up(x, Interval(k)), lambda x: reflect(PitchClass(k), PitchClass(0), x)):
                    fx, fy = [f(x) for x in xs], [f(y) for y in ys]
                    if (triads.steps_apart(fx, fy), triads.largest_apart(fx, fy)) != (apart, most):
                        bad[(a, b, k, "moved")] = (fx, fy)
            if (triads.steps_apart(ys, xs), triads.largest_apart(ys, xs)) != (apart, most):
                bad[(a, b, "back")] = apart
    # footprints: the shape's notes, and none smaller on twice the pads searched
    for s in shapes.SHAPES:
        fp = shapes.footprint(s)
        if [pads.note(shapes.LAYOUT, PitchClass(0), p) for p in fp] != shapes.notes(shapes.Chord(PitchClass(0), s)) or \
                fp[0] != (0, 0):
            bad[(s, "footprint")] = fp
        wide = [(x, y) for x in range(-6, 7) for y in range(-7, 8)]
        places = [[p for p in wide if pads.note(shapes.LAYOUT, PitchClass(0), p) == d]
                  for d in shapes.notes(shapes.Chord(PitchClass(0), s))[1:]]
        if len(fp) <= 5 and min(shapes.spread([(0, 0), *rest]) for rest in itertools.product(*places)) != shapes.spread(fp):
            bad[(s, "smallest")] = fp
        t = shapes.twin(s)
        for r in range(12):
            for q in range(12):
                image = shapes.mirror(shapes.Chord(PitchClass(r), s), PitchClass(q), PitchClass(0))
                if t is not None and not any(set(image) == set(shapes.notes(shapes.Chord(PitchClass(k), t))) for k in range(12)):
                    bad[(s, r, q, "twin")] = image
    sets = [frozenset(shapes.notes(c)) for c in shapes.SEVENTHS]
    if len(set(sets)) != len(sets) or set(sets) != {frozenset(shapes.notes(shapes.Chord(PitchClass(r), s)))
                                                     for s in shapes.FOUR for r in range(12)}:
        bad["sevenths"] = len(sets)
    for c in shapes.SEVENTHS:
        groups = shapes.ranked(c, "half_steps")
        ds = [g[0].largest for g in groups]
        if ds != sorted(set(ds)) or sorted(map(shapes.SEVENTHS.index, (x.chord for g in groups for x in g))) != \
                [k for k, d in enumerate(shapes.SEVENTHS) if d != c]:
            bad[(c, "ranked")] = ds
        # one and two voices a half step each, every other voice kept: moved by hand
        xs = shapes.notes(c)
        for moving in (1, 2):
            found = set()
            for idx in itertools.combinations(range(len(xs)), moving):
                for signs in itertools.product((1, -1), repeat=moving):
                    moved = list(xs)
                    for i, sgn in zip(idx, signs):
                        moved[i] = up(moved[i], interval(sgn))
                    if len(set(moved)) == len(xs) and set(moved) != set(xs):
                        found |= {d for d, ds_ in zip(shapes.SEVENTHS, sets) if ds_ == frozenset(moved)}
            if set(shapes.neighbours(c, moving)) != found:
                bad[(c, moving, "neighbours")] = (shapes.neighbours(c, moving), found)
    report("shapes: voices add up to steps_apart, every note in a voice or kept; steps_apart and largest_apart the "
           "same transposed, mirrored and both ways; footprints the shape's notes and smallest; a mirror gives the twin; "
           "the 75 chords of four notes; ranked; the neighbours by one and two half steps moved by hand",
           bad, len(small) * len(others) + len(shapes.SHAPES) + 2 * len(shapes.SEVENTHS))


def device_props():
    box = [(a, b) for a in range(-3, 14) for b in range(-8, 9)]
    rows = [a + b for a, b in pads.WINDOW]
    report("the device's window: 61 pads, every pad of the device once, numbered row by row from the bottom, left "
           "to right", {"window": len(pads.WINDOW)} if sorted(pads.WINDOW) != sorted(p for p in box if pads.on_device(p))
           or len(pads.WINDOW) != 61 or rows != sorted(rows) or pads.WINDOW[0] != (0, 0) or pads.WINDOW[60] != (10, 0)
           or any(r1 == r2 and a1 - b1 >= a2 - b2 for (a1, b1), (a2, b2), r1, r2
                  in zip(pads.WINDOW, pads.WINDOW[1:], rows, rows[1:])) else {}, 1)
    report("the turn: up-right to right, up-left to up-right; undone by the counter-turn; six are none; distances kept",
           {p: "differs" for p in PATCH if pads.unturn(pads.turn(p)) != p or pads.turn(pads.unturn(p)) != p
            or pads.held(p, 6) != p or pads.held(p, -1) != pads.unturn(p)
            or pads.distance(pads.turn(p)) != pads.distance(p)
            or pads.turn(moved_by(p, (1, 0))) != moved_by(pads.turn(p), (1, -1))
            or pads.turn(moved_by(p, (0, 1))) != moved_by(pads.turn(p), (1, 0))}, len(PATCH))
    report("each setting, seen with the device held as it says, is the layout it is for, on every pad",
           {(s, p): "differs" for s, st_ in pads.SETTINGS.items() for p in PATCH
            if st_.layout is not None and pads.device_pitch(s, p) != pads.pitch(st_.layout, pads.held(p, st_.turns))},
           sum(st_.layout is not None for st_ in pads.SETTINGS.values()) * len(PATCH))
    report("the 4th-across Tonnetz, held turned, is the Tonnetz layout with every direction reversed (as pitch classes)",
           {p: "differs" for p in PATCH
            if (pads.device_pitch("tonnetz_fourths", p)
                + pads.pitch("tonnetz", pads.held(p, pads.SETTINGS["tonnetz_fourths"].turns))) % 12},
           len(PATCH))
    report("each setting's range over the window and its number of different notes",
           {s: (pads.span(s), pads.distinct(s)) for s in pads.SETTINGS
            if (pads.span(s), pads.distinct(s)) != SETTING_RANGES[s]}
           | ({"kept": "not the two layouts"} if sorted(s for s, st_ in pads.SETTINGS.items() if st_.kept)
              != ["exquis", "tonnetz"] or any(pads.SETTINGS[layout].layout != layout for layout in pads.LAYOUTS)
              else {}), len(pads.SETTINGS))
    notes = pads.window_notes("tonnetz")
    seen = board("tonnetz")
    long_row = [notes[n] for n, p in sorted(enumerate(seen), key=lambda np_: np_[1][0] - np_[1][1]) if sum(p) == 0]
    widths = [sum(1 for p in seen if sum(p) == r) for r in range(-5, 6)]
    report("the tilted Tonnetz, held turned: pad 0 the lowest note, pad 60 the highest, 70 up, each note on one pad; "
           "rows of 1 to 11 to 1, the long one pad 0 to pad 60 by fifths",
           {} if (notes[0], notes[60]) == (min(notes), max(notes)) == (0, 70) and len(set(notes)) == 61
           and widths == [1, 3, 5, 7, 9, 11, 9, 7, 5, 3, 1] and long_row == list(range(0, 71, 7))
           else {"tonnetz": (notes[0], notes[60], widths, long_row)}, 1)


# ---------- which layout is best (hearsight/best_layout.py) ----------

NEAR = [(p, q) for p in range(-20, 21) for q in range(-20, 21) if abs(p) + abs(q) <= 20]  # the 841 the spec computes
GUIDE_LAYOUTS = ["exquis", "tonnetz", "tonnetz_fourths", "chromatic", "tonnetz_counter"]  # the guide's table, in order
_best: dict = {}


def best_data():
    """The measures of the 841 layouts with |p| + |q| <= 20 and the notes under the hand of the 144 pairs of steps
    round the clock, once."""
    if not _best:
        _best["hand"] = {(r, s): best_layout.hand_variety((r, s)) for r in range(12) for s in range(12)}
        _best["near"] = {l: (pads.distinct(l), best_layout.complete(l)) for l in NEAR}
    return _best


def best_summary():
    """What the theory guide says about the best layout, as the code gives it (the block's `best_layouts`)."""
    data = best_data()
    hand, near = data["hand"], data["near"]
    most = max(hand.values())
    with_most = sorted({near[l][1] for l in NEAR if hand[l[0] % 12, l[1] % 12] == most}, reverse=True)
    rows = [{"name": s, "steps": list(pads.SETTINGS[s].steps), "span": pads.span(s), "distinct": pads.distinct(s),
             "complete": best_layout.complete(s), "hand": best_layout.hand_variety(s)} for s in GUIDE_LAYOUTS]
    longest = max(c for _, c in near.values())
    return {"rows": rows, "pads": len(pads.WINDOW), "hand_most": most, "complete_best": with_most[0],
            "complete_next": with_most[1], "complete_longest": longest,
            "hand_longest": max(hand[l[0] % 12, l[1] % 12] for l in NEAR if near[l][1] == longest),
            "near": len(NEAR), "residues": len(hand), "far": 20, "far_complete": 11}


def pareto(points):
    """The points no other beats on both measures."""
    return sorted({x for x in points if not any(y[0] >= x[0] and y[1] >= x[1] and y != x for y in points)})


def best_props():
    data = best_data()
    hand, near = data["hand"], data["near"]
    report("the notes under the hand only depend on the steps round the clock (the 841 layouts of |p| + |q| <= 20)",
           {l: "differs" for l in NEAR if best_layout.hand_variety(l) != hand[l[0] % 12, l[1] % 12]}, len(NEAR))
    most = sorted(k for k, v in hand.items() if v == max(hand.values()))
    report("at most 670 notes under the hand, reached by 16 pairs of steps round the clock",
           {} if max(hand.values()) == 670 and len(most) == 16 else {"most": (max(hand.values()), most)}, len(hand))
    far = [(p, q) for p in range(-60, 61) for q in range(-60, 61) if 20 < abs(p) + abs(q) <= 60]
    longest = {l: best_layout.complete(l) for l in far}
    report("steps of more than 20 semitones together (up to 60): at most 11 semitones in a row, 11 reached",
           {l: c for l, c in longest.items() if c > 11} | ({} if max(longest.values()) == 11 else {"max": max(longest.values())}),
           len(far))
    report("complete range <= different notes <= 61; 61 exactly for (±5, ±6) and (±6, ±5)",
           {l: near[l] for l in NEAR if not near[l][1] <= near[l][0] <= 61
            or (near[l][1] == 61) != (sorted(map(abs, l)) == [5, 6])}, len(NEAR))
    points = {(hand[l[0] % 12, l[1] % 12], near[l][1]) for l in NEAR}
    best = sorted(l for l in NEAR if (hand[l[0] % 12, l[1] % 12], near[l][1]) == (670, 53))
    report("the best of both: only (670 under the hand, 53 complete) and (522, 61); 53 by the tilted Tonnetz, the same "
           "with its thirds swapped and both upside down, then 51 by the 4th-across family",
           {} if pareto(points) == [(522, 61), (670, 53)] and best == [(-7, -4), (-4, -7), (4, 7), (7, 4)]
           and sorted(l for l in NEAR if (hand[l[0] % 12, l[1] % 12], near[l][1]) == (670, 51))
           == [(-5, 4), (-4, 5), (4, -5), (5, -4)] else {"front": pareto(points), "best": best}, len(NEAR))
    within = [(p, q) for p in range(-12, 13) for q in range(-12, 13)]
    tonnetz = [l for l in within if best_layout.is_tonnetz(l)]
    triads = {}
    for l in tonnetz:  # every small triangle a major or a minor triad
        for tri in (((0, 0), (1, 0), (1, -1)), ((0, 0), (1, -1), (0, -1))):
            held = {pads.device_pitch(l, t) % 12 for t in tri}
            if not any(held == set(chord_notes(r, q)) for r in range(12) for q in ("", "m")):
                triads[l] = sorted(held)
    report("the 48 Tonnetz layouts within an octave have every small triangle a major or a minor triad; the "
           "4th-across Tonnetz is one", triads | ({} if len(tonnetz) == 48 and (5, -4) in tonnetz and (7, 4) in tonnetz
                                                 and not best_layout.is_tonnetz((4, 3)) else {"count": len(tonnetz)}),
           len(within))

def used_pads(layout):
    """The pads the layouts guide draws from the home note's pad, as the player sees them: every progression's roots
    and chord shapes, and the same four pads of `same_pads`."""
    used = {(0, 0)}
    for _, _, chords in PROGRESSIONS:
        for d, q, _ in chords:
            root = pads.nearest_note(layout, Interval(d))
            used |= {moved_by(root, s) for s in pads.shape(layout, q)}
    return used | {pads.nearest_note("exquis", Interval(d)) for d, _, _ in PROGRESSIONS[0][2]}


GUIDE_HOME = 30  # the layouts guide puts the home note on the middle pad


def board(layout):
    """The device's pads, pad 0 to pad 60, where the player sees them as the layout's setting holds the device."""
    return [pads.held(p, pads.SETTINGS[layout].turns) for p in pads.WINDOW]


def home_pads(layout, tonic, pad0):
    """The pads (numbers) holding `tonic` when pad 0 holds `pad0` from which every pad the layouts guide draws
    (`used_pads`) is on the device."""
    seen = board(layout)
    return [n for n, p in enumerate(seen) if pads.note(layout, pad0, p) == tonic
            and all(moved_by(p, u) in seen for u in used_pads(layout))]


def home_props():
    report("from the middle pad, every root and chord the layouts guide draws is on the device, in both layouts",
           {layout: "off the device" for layout in pads.LAYOUTS
            if GUIDE_HOME not in home_pads(layout, pads.note(layout, 0, board(layout)[GUIDE_HOME]), 0)},
           len(pads.LAYOUTS))
    keys = {layout: sum(1 for t in range(12) if home_pads(layout, t, 0)) for layout in pads.LAYOUTS}
    report("with pad 0 left on C, every key has a pad for its home note from which all the guide draws is on the "
           "device in the tilted Tonnetz, 7 keys in 12 on the Exquis layout",
           {} if keys == {"exquis": 7, "tonnetz": 12} else keys, len(pads.LAYOUTS) * 12)


def progression_data(name, mode, chords):
    """One progression as the layouts guide draws it: its chords and numerals, in each layout the pad of each root
    from the home note's pad and the chord's shape, and the loop model's reading (a beat a chord, or as held)."""
    roots = [Interval(d) for d, _, _ in chords]
    numerals = [theory.numeral(d, q, 0) for d, q, _ in chords]
    sh = ls.shape([(d, beats) for d, _, beats in chords])
    index = {r: roots.index(r) for r in roots}
    return {"name": name, "mode": mode, "chords": [[d, q, beats] for d, q, beats in chords], "numerals": numerals,
            "pads": {layout: {"roots": [pads.nearest_note(layout, r) for r in roots],
                              "shapes": [pads.shape(layout, q) for _, q, _ in chords]} for layout in pads.LAYOUTS},
            "loop": {"label": ls.label(sh), "kind": sh["kind"], "roles": sh["roles"], "anchors": sh["anchors"],
                     "slots": [[index[r] for r in slot] for slot in sh["slots"]],
                     "moves": [ls.strong(sh["slots"][i][-1], sh["slots"][(i + 1) % 4][0]) for i in range(4)],
                     "line": ls.describe(sh, {r: numerals[i] for r, i in index.items()})}}


def strip_cell(step, triangles):
    """A cell of the layouts guide's strips: the step, the most triangles in a row along it, and the cycle of two flips
    that row walks on the Tonnetz layout (triads.along: its flips and its length; None for a step that walks none)."""
    pair = triads.along(step)
    return {"step": step, "triangles": triangles, "flips": list(pair) if pair else None,
            "length": len(triads.cycle(*pair, triads.TRIADS[0])) if pair else None}


def band_cell(step, sides):
    """A cell of the layouts guide's bands: the step, the most sides in a row along it with both triangles on the
    device, and along the major thirds (the row of triangles that walks P and L, triads.along) the whole regions they
    hold, three sides each (two triangles a side); None along the other lines."""
    per_region = len(triads.region(triads.AUGMENTED[0])) // 2
    return {"step": step, "sides": sides, "regions": sides // per_region if triads.along(step) == ("P", "L") else None}


def layouts_block():
    """The data docs/layouts.html draws from, as the code gives it (tuples as lists, as JSON reads them back)."""
    same = [pads.nearest_note("exquis", Interval(d)) for d, _, _ in PROGRESSIONS[0][2]]
    same_roots = {layout: [pads.note(layout, 0, p) for p in same] for layout in pads.LAYOUTS}
    block = {"neighbours": pads.NEIGHBOURS, "times7": [pads.circle_of_fifths(Interval(d)) for d in range(12)],
             "groups": [{"name": group, "qualities": [{"q": q, "tones": TONES[q], **{
                 layout: shapes.drawn(layout, q) for layout in pads.LAYOUTS},
                 "heard": [pads.pitch(pads.LAYOUTS[0], p) for p in shapes.drawn(pads.LAYOUTS[0], q)]} for q in qualities]}
                 for group, qualities in PAD_GROUPS],
             "progressions": [progression_data(*p) for p in PROGRESSIONS],
             "same_pads": {"pads": same, "roots": same_roots,
                           "labels": {layout: ls.label(ls.shape([(r, 1) for r in roots])) for layout, roots in same_roots.items()}},
             "window": pads.WINDOW,
             "boards": {layout: board(layout) for layout in pads.LAYOUTS}, "home": GUIDE_HOME,
             "settings": [{"name": s, "steps": st_.steps, "turns": st_.turns, "layout": st_.layout, "kept": st_.kept,
                           "span": pads.span(s), "distinct": pads.distinct(s), "complete": best_layout.complete(s),
                           "hand": best_layout.hand_variety(s),
                           "room": [{"step": step, "pads": n, "back": best_layout.comes_back(step)} for step, n in pads.room(s)],
                           "strips": [strip_cell(step, n) for step, n in pads.strips(s)],
                           "bands": [band_cell(step, n) for step, n in pads.bands(s)]}
                          for s, st_ in pads.SETTINGS.items()]}
    return json.loads(json.dumps(block, ensure_ascii=False))


def layouts_guide():
    """docs/layouts.html holds its data as JSON (the block `pad-layouts`), read by its script: it must be the code's."""
    page = (ROOT / "docs" / "layouts.html").read_text(encoding="utf-8")
    found = re.search(r'<script type="application/json" id="pad-layouts">(.*?)</script>', page, re.S)
    table = json.loads(found.group(1)) if found else {}
    code = layouts_block()
    if "--block" in sys.argv:  # the block as the code gives it, to paste into the page
        (ROOT / "out" / "pad_layouts.json").write_text(json.dumps(code, ensure_ascii=False, separators=(",", ":")),
                                                        encoding="utf-8")
    report("the layouts guide's neighbours, times seven, chord shapes and progressions are the code's",
           {k: str(table.get(k))[:80] for k in code if table.get(k) != code[k]}, len(code))
    grouped = [q for _, qs in PAD_GROUPS for q in qs]
    report("the layouts guide's map holds every chord quality once (a bass note alone is no chord)",
           {q: grouped.count(q) for q in set(PAD_QUALITIES) | set(grouped) if grouped.count(q) != (q in PAD_QUALITIES)},
           len(PAD_QUALITIES))


def study_props():
    """study.analyse on songs too short to show a tempo (it used to raise under about 2.4 s), and
    global_period's answer at every length of onset train, silent or not."""
    from collections import namedtuple
    from hearsight import study
    note = namedtuple("note", "onset offset pitch velocity track family")  # as reference.Note
    songs = {"no notes": [], "one note": [note(0.0, 0.4, 69, 10, "lead", "voice")],
             "two notes at once": [note(0.0, 0.5, 60, 80, "piano", "keys"), note(0.0, 0.5, 64, 80, "piano", "keys")],
             "a note of 0.1 s": [note(0.0, 0.1, 48, 80, "bass", "bass")]}
    for seconds in (1, 2, 3):  # eighths at 120 bpm, roots of C F G C
        songs[f"{seconds} s of eighths"] = [note(t / 4, t / 4 + 0.3, 48 + (0, 5, 7, 0)[t // 4 % 4], 80, "bass", "bass")
                                           for t in range(4 * seconds)]
    bad = {}
    for name, notes in songs.items():
        try:
            res = study.analyse(notes)
            if not 50 <= res.bpm <= 200 or len(res.chords) != len(res.beats):
                bad[name] = f"{res.bpm:.1f} bpm, {len(res.beats)} beats, {len(res.chords)} chords"
        except Exception as e:  # noqa: BLE001 (any exception is the failure reported)
            bad[name] = repr(e)
    report("analyse gives 50-200 bpm and a chord per beat on songs of 0 to 3 s", bad, len(songs))
    rng = np.random.default_rng(0)
    fast, slow = study.FPS * 60 / 200, study.FPS * 60 / 50
    bad = {}
    for n in range(401):
        for kind, x in (("silent", np.zeros(n)), ("onsets", rng.random(n) ** 8)):
            try:
                lag = study.global_period(x)
                if not fast <= lag <= slow:
                    bad[(n, kind)] = f"{lag:.2f} frames"
            except Exception as e:  # noqa: BLE001
                bad[(n, kind)] = repr(e)
    report("global_period stays within the 50-200 bpm lags at every length (0 to 4 s)", bad, 2 * 401)


# ---------- shared pieces ----------

def gm_props():
    """General MIDI families (hearsight/gm.py) and a reference's track families (reference.family)."""
    groups = {p: [g for g in gm.GROUPS if p in gm.programs(g)] for p in range(128)}
    report("every General MIDI program 0-127 is in exactly one group, the one group() names",
           {p: gs for p, gs in groups.items() if gs != [gm.group(p)]}, 128)
    voice = range(52, 55)  # choir aahs, voice oohs, synth voice: General MIDI's, not the module's table
    coarser: dict[str, set[str]] = {}
    for p in range(128):
        if p not in voice:
            coarser.setdefault(gm.reference_family(p), set()).add(gm.band_family(p))
    report("a reference's families are band mode's named finer, but for choir and voice (52-54): voice, and strings "
           "in band mode",
           {p: (gm.reference_family(p), gm.band_family(p)) for p in range(128)
            if ((gm.reference_family(p), gm.band_family(p)) != ("voice", "strings") if p in voice
                else gm.reference_family(p) == "voice" or len(coarser[gm.reference_family(p)]) > 1)}, 128)
    report("band mode's keys and bass programs are its keys and bass families (bass also a reference's)",
           {p: gm.band_family(p) for p in range(128)
            if (p in gm.KEY_PROGRAMS) != (gm.band_family(p) == "keys")
            or not (p in gm.BASS_PROGRAMS) == (gm.band_family(p) == "bass") == (gm.reference_family(p) == "bass")}, 128)
    names = ("", "Strings", "Pad 2")  # no voice or bass word
    report("a track named without a voice or bass word keeps its program's family (no program: piano)",
           {(p, name): reference.family(p, name) for p in [None, *range(128)] for name in names
            if reference.family(p, name) != ("piano" if p is None else gm.reference_family(p))}, 129 * len(names))


class Endless(Exception):
    """A played order that went on past its step limit."""


class CountedHeader:
    """A Guitar Pro bar's header whose repeat-start is read at most `limit[0]` times in all: gp_play_order
    reads it once a step, so an order that never ends raises Endless instead of hanging."""
    def __init__(self, bar, limit):
        self.bar, self.limit = bar, limit
        self.repeatAlternative, self.repeatClose = bar[1], bar[2]

    @property
    def isRepeatOpen(self):
        self.limit[0] -= 1
        if self.limit[0] < 0:
            raise Endless
        return self.bar[0]


class CountedMarks(dict):
    """A MusicXML measure's marks whose "forward" is looked up at most `limit[0]` times in all (once a step)."""
    def __init__(self, marks, limit):
        super().__init__(marks)
        self.limit = limit

    def __contains__(self, key):
        if key == "forward":
            self.limit[0] -= 1
            if self.limit[0] < 0:
                raise Endless
        return super().__contains__(key)


def played_orders(bars):
    """{reader: played order or "endless"} for bars written as (repeat-start, ending, repeat-end): the ending 0
    (none), 1 or 2 (the pass it is played on), the repeat-end 0 (none) or the repeats asked (a bar played
    1 + that many times). Guitar Pro's reader, and MusicXML's with and without repeats after a jump."""
    steps = 50 * (len(bars) + 1)  # far more than any order of these bars needs
    out = {}
    limit = [steps]
    try:
        out["gp"] = reference.gp_play_order([CountedHeader(b, limit) for b in bars])
    except Endless:
        out["gp"] = "endless"
    for after in (False, True):
        limit = [steps]
        marks = [{**({"forward": 2} if start else {}), **({"ending": {ending}} if ending else {}),
                  **({"backward": close + 1} if close else {})} for start, ending, close in bars]
        try:
            order = reference._xml_order([(4.0, [], CountedMarks(m, limit), (4, 4)) for m in marks], after)
            out[f"xml{' after jump' if after else ''}"] = "endless" if len(order) >= 5000 else order
        except Endless:
            out[f"xml{' after jump' if after else ''}"] = "endless"
    return out


def repeat_props():
    """The played order of a tab (reference.gp_play_order) and of a MusicXML score (reference._xml_order) on
    made-up bars with repeat-starts, repeat-ends of 1 or 2 repeats and endings: it ends, and is the order
    written on a few cases."""
    kinds = list(itertools.product((False, True), (0, 1, 2), (0, 1, 2)))  # 18 kinds of bar
    every = [bars for n in range(5) for bars in itertools.product(kinds, repeat=n)]
    rng = random.Random(0)
    drawn = [tuple(rng.choice(kinds) for _ in range(n)) for n in (5, 6) for _ in range(10000)]
    bad = {}
    for bars in every + drawn:
        orders = played_orders(bars)
        if "endless" in orders.values():
            bad[bars] = orders
    report("a tab's and a score's played order ends: every sequence of up to 4 bars of repeat-starts, repeat-ends "
           "(1 or 2 repeats) and endings, and 20,000 drawn of 5 and 6", bad, len(every) + len(drawn))
    plain_, start, end1, end2 = (False, 0, 0), (True, 0, 0), (False, 0, 1), (False, 0, 2)
    written = {  # (bars, the order played)
        "one repeat": ([start, plain_, end1, plain_], [0, 1, 2, 0, 1, 2, 3]),
        "a repeat-end of 2 repeats, no start": ([plain_, end2, plain_], [0, 1, 0, 1, 0, 1, 2]),
        "two repeats with their starts": ([start, end1, start, end1], [0, 1, 0, 1, 2, 3, 2, 3]),
        "two repeat-ends with no start between": ([plain_, end1, plain_, end1], [0, 1, 0, 1, 2, 3, 2, 3]),
        "a start, then two repeat-ends": ([plain_, start, end1, plain_, end1], [0, 1, 2, 1, 2, 3, 4, 3, 4]),
        "endings": ([start, plain_, (False, 1, 1), (False, 2, 0), plain_], [0, 1, 2, 0, 1, 3, 4]),
    }
    bad = {}
    for name, (bars, want) in written.items():
        orders = played_orders(bars)
        if any(order != want for order in orders.values()):
            bad[name] = f"wanted {want}, got {orders}"
    report("a tab's and a score's played order on written cases (" + "; ".join(written) + ")", bad, len(written))


def window_props():
    """AudioWindow (hearsight/audio_window.py) on seeded (size, hop) and block lengths: each block steps at most
    once, over the hops it crossed, with the window then ending at that hop."""
    rng = random.Random(0)
    bad, cases = {}, 2000
    for case in range(cases):
        size = rng.randint(1, 40)
        hop = rng.randint(1, size)  # a window holds a hop at least
        lengths = [rng.randint(0, 4 * hop + 2) for _ in range(rng.randint(1, 12))]
        stream = np.arange(1, sum(lengths) + 1, dtype=np.float32)  # sample k is k + 1: the window's zeros stand out
        w, done = AudioWindow(size, hop), 0

        def last(n):  # the last `size` samples of the stream's first n, after the window's silence
            return np.concatenate([np.zeros(size, np.float32), stream[:n]])[-size:]
        for n in lengths:
            steps = [(hops, w.received, np.array_equal(w.audio, last(w.received))) for hops in w.slide(stream[done:done + n])]
            crossed, done = (done + n) // hop - done // hop, done + n
            want = [(crossed, done // hop * hop, True)] if crossed else []
            if steps != want or (w.received, w.pending) != (done, done % hop) or not np.array_equal(w.audio, last(done)):
                bad[case] = f"size {size}, hop {hop}, blocks {lengths}: block of {n} stepped {steps}, wanted {want}"
                break
    report("AudioWindow steps once a block over the hops it crossed, its window the last samples at that hop", bad, cases)


class LiveEngine:
    """Stands in for a live note model: its notes are the lengths of the blocks it got, its time half the samples."""
    def __init__(self):
        self.blocks: list = []

    def push(self, block):
        self.blocks.append(block)
        return [len(block)]

    @property
    def committed_time(self):
        return sum(map(len, self.blocks)) / 2


class Recorder:
    """Stands in for the Analyzer: what it was given; its changes are the time given."""
    def __init__(self):
        self.given: list = []

    def update(self, events, now):
        self.given.append((events, now))
        return [now]


def borrowed_dominant_props():
    """schemas.borrowed_pull, which reads a chord's third, against the rule as it was written down before it was tried on
    songs: a major chord with any note outside the key goes a fifth down to a major or minor chord of the key."""
    scale = {int(up(moves.HOME, d)) for d in moves.MAJOR_SCALE}
    triad = lambda r, q: {int(up(moves.HOME, Interval((r + d) % 12))) for d in ((0, 4, 7) if q == "" else (0, 3, 7))}  # noqa: E731
    bad, found = {}, []
    for r, q, t, k in itertools.product(range(12), ("", "m"), range(12), ("", "m")):
        want = q == "" and not triad(r, q) <= scale and t == (r + 5) % 12 and triad(t, k) <= scale
        got = schemas.borrowed_pull(moves.Chord(Interval(r), q), moves.Chord(Interval(t), k))
        if (got is not None) != want or want and (got != ((r + 4) % 12, t) or (got[1] - got[0]) % 12 != 1):
            bad[r, q, t, k] = f"{got}, expected {'a pull' if want else None}"
        found += [(r, t, k)] if want else []
    if found != [(2, 7, ""), (4, 9, "m"), (9, 2, "m"), (11, 4, "m")]:
        bad["the key's"] = found
    report("a borrowed dominant (a major chord with a note outside the key, a fifth above a chord of the key) is one whose "
           "third is outside, a half step under the next root: in C, D to G, E to Am, A to Dm, B to Em", bad, 12 * 2 * 12 * 2)


def phrase_props():
    """schemas.phrase_step against the triads of C written out: E A to D F, D F to G, minor or major as the key has them, and
    no other pair of the 24 triads; a seventh changes nothing, a chord with no third is no step."""
    named = {(4, "m"): 0, (9, "m"): 0, (2, "m"): 1, (5, ""): 1, (7, ""): 2}
    chord, bad = (lambda r, q: moves.Chord(Interval(r), q)), {}
    for a, b in itertools.product(itertools.product(range(12), ("", "m")), repeat=2):
        want = {(0, 1): "away", (1, 2): "ready"}.get((named.get(a), named.get(b)))
        for more in ("", "7"):
            if (got := schemas.phrase_step(chord(a[0], a[1] + more), chord(b[0], b[1] + more))) != want:
                bad[a, b, more] = f"{got}, expected {want}"
    for q in ("5", "sus4", "dim", "aug"):
        if schemas.phrase_step(chord(5, q), chord(7, "")) and q != "aug":
            bad[q] = "a step"
    report("a phrase's steps in C are Em or Am to Dm or F, and Dm or F to G, of all pairs of triads (schemas.phrase_step)", bad, 2 * 24 * 24 + 4)


def climb_props():
    """waiting.climb, which reads two chords on the chain of fifths, against the notes of the piano: the chord before holds
    the note a half step under the next root, as the third of a major chord with no major seventh or the root of a
    diminished one; and that note is named by the letter just under the root's."""
    w, bad, n = waiting, {}, 0
    triad = {"maj": (0, 4, 7), "min": (0, 3, 7), "dim": (0, 3, 6)}
    scale = {"major": (0, 2, 4, 5, 7, 9, 11), "minor": (0, 2, 3, 5, 7, 8, 10)}
    kinds = [(f, s) for f, ss in w.FAMILY_SEVENTHS.items() for s in ss]
    for tonic, mode in itertools.product(range(-5, 7), ("major", "minor")):
        key, home = w.Key(tonic, mode), tonic * 7 % 12
        for (p, (f, s)), q, g in itertools.product(itertools.product(range(12), kinds), range(-5, 7), ("maj", "min", "dim")):
            y, x, n = w.Chord(p - 5, f, s), w.Chord(q, g), n + 1
            root, to = y.place * 7 % 12, q * 7 % 12
            under = (to - 1) % 12
            holds = f == "maj" and s != "maj7" and (root + 4) % 12 == under or f == "dim" and root == under
            got = w.climb(y, x, key, w.CLOCKS[12])
            want = (under, to, (under - home) % 12 not in scale[mode], to == home) if holds else None
            if (got and (got.note * 7 % 12, got.root * 7 % 12, got.outside, got.home)) != want:
                bad[tonic, mode, y, x] = f"{got}, expected {want}"
            elif got and "CDEFGAB".index(w.name(got.root)[0]) != ("CDEFGAB".index(w.name(got.note)[0]) + 1) % 7:
                bad[tonic, mode, y, x] = f"{w.name(got.note)} to {w.name(got.root)}: not two letters in a row"
    # a degree is its note's spelling read in a major scale's numbers: on the piano, that number's note and the signs
    major, wrong = (0, 2, 4, 5, 7, 9, 11), {}
    for tonic, above in itertools.product(range(-6, 7), range(-10, 13)):
        d, note, home = w.degree(above), w.name(tonic + above), w.name(tonic)
        number, signs = int(d[-1]), d.count("♯") - d.count("♭")
        if (major[number - 1] + signs - above * 7) % 12 or ("CDEFGAB".index(note[0]) - "CDEFGAB".index(home[0])) % 7 != number - 1:
            wrong[home, note] = d
    report("a note's degree (waiting.degree) counts the letters up from the home note's and is that note on the piano, in 13 keys", wrong, 13 * 23)
    report("a dominant's reason (waiting.climb) is the note a half step under the next root, the third of a major chord or the "
           "root of a diminished one, on the letter before, outside the key or not, home or not, on the piano's notes", bad, n)


def feed_live_props():
    """analysis.feed_live on every recording of 0 to 1000 samples, with stand-ins for the engine and the Analyzer."""
    bad = {}
    for n in range(1001):
        audio = np.arange(n, dtype=np.float32)
        engine, an = LiveEngine(), Recorder()
        got = list(analysis.feed_live(engine, an, audio))
        sizes = [len(b) for b in engine.blocks]
        times = list(itertools.accumulate(sizes, initial=0))[1:]
        want = [([size], t / 2, [t / 2]) for size, t in zip(sizes, times)]
        if (sizes != [analysis.BLOCK] * (n // analysis.BLOCK) + [n % analysis.BLOCK] * (n % analysis.BLOCK > 0)
                or not np.array_equal(np.concatenate([np.zeros(0, np.float32), *engine.blocks]), audio)
                or [(list(e), t, c) for e, t, c in got] != want or an.given != [(e, t) for e, t, _ in want]):
            bad[n] = f"blocks {sizes}, yielded {got[:3]}"
    report("feed_live hands the recording over in blocks of 320 samples, in order, each block's notes to the analyzer "
           "at the time the engine has after it", bad, 1001)


def midi_props():
    """hearsight/midi_out.py on seeded messages: midi_track's times add up to the ticks given; a saved file reads back."""
    rng = random.Random(0)
    bad, saved, cases = {}, {}, 500
    (ROOT / "out").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / "out") as tmp:
        for case in range(cases):
            ticks = sorted(rng.randrange(0, 5000) for _ in range(rng.randint(0, 12)))
            timed = [(t, mido.Message("note_on", note=rng.randrange(128), velocity=rng.randrange(128), time=rng.randrange(9)))
                     for t in ticks]
            given = [m.copy() for _, m in timed]
            head = [mido.MetaMessage("set_tempo", tempo=rng.randrange(300000, 900000))] * rng.randint(0, 1)
            track = midi_out.midi_track(timed, head)
            body = track[len(head):]
            if (track[:len(head)] != head or list(itertools.accumulate(m.time for m in body)) != ticks
                    or [m.copy(time=0) for m in body] != [m.copy(time=0) for _, m in timed]
                    or [m for _, m in timed] != given):
                bad[case] = f"ticks {ticks} -> times {[m.time for m in body]}"
            if case % 10 == 0:  # a file now and then: 50
                path, per_beat = Path(tmp) / f"{case}.mid", rng.choice((96, 480, 960))
                midi_out.save_midi(path, [track, track[:3]], per_beat)
                back = mido.MidiFile(path)
                if back.ticks_per_beat != per_beat or [list(t) for t in back.tracks] != [
                        list(track) + [mido.MetaMessage("end_of_track")], list(track[:3]) + [mido.MetaMessage("end_of_track")]]:
                    saved[case] = f"{per_beat} ticks a beat, {len(track)} messages: read back {back.ticks_per_beat}, {back.tracks}"
    report("midi_track's times add up to the ticks given, after the head, the messages given unchanged", bad, cases)
    report("save_midi reads back as the tracks and ticks a beat given", saved, cases // 10)


def pipe_props():
    """models/band/worker_pipe.py: a frame as the docstring says, and seeded streams of frames read back."""
    rng = np.random.default_rng(0)
    bad = {}
    for n in range(1, 1001):
        x = rng.standard_normal(n).astype(np.float32)
        b = worker_pipe.frame(x)
        if b[:4] != n.to_bytes(4, "little") or b[4:] != x.astype("<f4").tobytes():
            bad[n] = f"head {b[:4].hex()}"
    report("a frame is its length in samples (4 bytes, little-endian), then the samples as float32", bad, 1000)
    bad, cases = {}, 300
    for case in range(cases):
        parts = [None if rng.random() < 0.2 else rng.standard_normal(int(rng.integers(1, 700))).astype(np.float32)
                 for _ in range(int(rng.integers(0, 10)))]
        data = b"".join((worker_pipe.RESET).to_bytes(4, "little") if p is None else worker_pipe.frame(p) for p in parts)
        stream = io.BytesIO(data + (0).to_bytes(4, "little") + b"after")
        back = []
        while (b := worker_pipe.read_frame(stream)) is not None:
            back.append(b)
        if (len(back) != len(parts) or any((b != "reset") if p is None else (isinstance(b, str) or not np.array_equal(b, p))
                                           for p, b in zip(parts, back)) or stream.read() != b"after"):
            bad[case] = f"{[None if p is None else len(p) for p in parts]} read back as {[b if isinstance(b, str) else len(b) for b in back]}"
    report("frames and resets read back in order, up to the end frame", bad, cases)


# The run, in order: a heading (text) or a group of properties (a function of this module). The groups share
# nothing (each reads the code and the pages, and prints), so `main` runs them side by side in processes
SECTIONS = (
    "Loop shape",
    strong_moves,
    four_root_loops,
    uneven_loops,
    "Home, and the way out and back (Tagg's positions and shuttles)",
    tagg_props,
    "Theory: degrees, numerals, outside notes",
    theory_props,
    "Harmony: chord names and kinds",
    harmony_props,
    "Scales and spelling",
    scale_props,
    "Modes, and loops read from a home chord",
    mode_props,
    mode_chain_props,
    "Chord moves (hearsight/moves.py)",
    moves_props,
    borrowed_dominant_props,
    phrase_props,
    climb_props,
    "The guides (docs/start.html and the other tabs)",
    guide_tables,
    "Pads: the two layouts and chord shapes, and the layouts guide (docs/layouts.html)",
    pad_props,
    device_props,
    room_props,
    cycle_props,
    tour_props,
    utt_props,
    aug_props,
    sharing_props,
    pole_props,
    near_props,
    move_name_props,
    change_props,
    shape_props,
    best_props,
    home_props,
    layouts_guide,
    "Study: very short songs",
    study_props,
    "Shared pieces: General MIDI families, repeats in tabs and scores, the audio window, feeding a recording as live, "
    "MIDI files, the worker pipe",
    gm_props,
    repeat_props,
    window_props,
    feed_live_props,
    midi_props,
    pipe_props,
)
# The longest groups, longest first
LONG = ["moves_props", "shape_props", "tour_props", "repeat_props", "theory_props", "four_root_loops", "tagg_props", "guide_tables"]


def section(name):
    """Run one group of properties in this process -> (what it printed, its failing properties)."""
    global fails
    fails = 0
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        globals()[name]()
    return out.getvalue(), fails


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    jobs = int(os.environ.get("HEARSIGHT_JOBS") or min(8, os.cpu_count() or 1))
    groups = [s.__name__ for s in SECTIONS if callable(s)]
    with ProcessPoolExecutor(max(1, min(jobs, len(groups)))) as pool:
        # the longest first, so that they start at once; each read in the run's order below
        waiting = {g: pool.submit(section, g) for g in sorted(groups, key=lambda g: LONG.index(g) if g in LONG else len(LONG))}
        total = 0
        for i, s in enumerate(SECTIONS):
            if callable(s):
                said, failed = waiting[s.__name__].result()
                print(said, end="")
                total += failed
            else:
                print(("\n" if i else "") + s)
    print(f"\n{total} failing properties")
    sys.exit(total)


if __name__ == "__main__":
    main()
