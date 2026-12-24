"""The browser's music theory (hearsight/webui/theory.js) against the Python in hearsight/ and the Lean spec's tables.

theory.js is the one copy of the music theory the pages run: the live page, its on-screen Exquis and the three
guides. Its facts are a line of tables written from the Python (`--write` puts the line back as the code gives it);
its functions are ports of the Python's. This runs the file in Node, without a browser, and compares:
(theory.js and util.js are ES modules: Node loads them by require, synchronously, as they have no top-level await)

  tables      the TABLES line with what the code gives (note names, degrees, numerals, the major scale, the four
              triads, the flips and the chains S, N, H and R′ are, the moves that keep one note (N, S, R′), the strong moves and their names, the 16 loop patterns, the seven modes, the note
              names of the 84 keys, the symmetric scales, the two pad layouts and their turns)
  clock       up and between on clocks of 12 and 24 notes, every note and the distances -2n..2n, against `%`
  names       noteName on MIDI 0-127, with sharps and with flats; chordNotes and chordName of the 48 triads
  flips       P, L and R of the 24 major and minor triads (triads.py; the spec's flips.tsv)
  cycles      cycle from each of the 24 triads with each pair of flips, cycles, and held and leaving on the 576
              pairs of triads (triads.py; cycles.tsv, cyclesplit.tsv, kept.tsv)
  dance       S, N, H and R′ of the 24 triads, the 12 triads sharing a note with each (triads.sharing), the three
              every note reaches by a half step, the six notes of the P and L cycle, the octahedron's faces, edges
              and opposite notes (triads.all_half_steps, hexatonic, faces, joined, opposite), half steps and a
              shortest way on the 784 pairs of the Cube Dance, the regions, the ring, the neighbours, and the walk of
              each order of P, L, R (triads.py; more.tsv, rprime.tsv, sharing.tsv, pole.tsv, halfsteps.tsv, regions.tsv, ring.tsv, dance.tsv, walks.tsv);
              the tours: the guide's five words and seven that do not tour (one meets all 24 from C but does
              not come home), from the 24 triads, and the stretches of each tour inside one major key (triads.tour_moves, is_triad_tour, tour, key_stretch, major_keys;
              tours.tsv);
              the Tonnetz on a torus: the note at each of the 12 places, its square and its triads' places
              (triads.torus_note, torus_cell, torus_position; torus.tsv)
              each order of P, L, R, the chords a half step away (triads.near, largest_step) (triads.py; more.tsv, rprime.tsv, sharing.tsv, pole.tsv, near.tsv, halfsteps.tsv, regions.tsv, ring.tsv, dance.tsv, walks.tsv)
  mirror      the mirror: reflect, mirrorOf, mirror and mirrorAugmented on the 144 pairs of notes, mirrorMode for the
              12 MIRRORS on the 12 home notes, flipMirror and homeMirror on the 24 triads (pitch.reflect,
              triads.mirror_of, mirror, mirror_augmented, flip_mirror, home_mirror, modes.mirror_mode; mirror.tsv,
              mirrormodes.tsv, mirrorflips.tsv); modeFrom, sameHomeMode, homeChordMirror, borrowing and slide
              (modes.mode_from, same_home_mode, home_chord_mirror, borrowing, slide; mirrorreadings.tsv,
              borrowing.tsv, slides.tsv)
  keys        keys and modes: chain and chainStep on 12, 19, 24 and 31 notes, brighter, changed, characteristic,
              characteristicChords and relatives on the 7 modes and 12 home notes, mixture on every two of the 36
              triads and the guide's loops (modes.chain, chain_step, brighter, changed, characteristic,
              characteristic_chords, relatives, mixture, MIXTURE_LOOPS; chain.tsv, modechain.tsv, mixture.tsv); the line
              of fifths: linePosition on 12, 19, 24 and 31 notes, lineLow, linePlace and lineWindows on the 4,096 sets
              on C, lineReading on the same loops as mixture, lineCentre, modeWindow, SUPERMODE, SECTION_PAIRS
              (modes.line_*; line.tsv, lineset.tsv, linereading.tsv)
  change      changing a chord: flipSteps, stepsWithFifths, fifthPath, fifthPathNames, changeName, changeLabel,
              moveBetween, voiceLeading on the 576 pairs of triads, changes and ranked under each of the four measures
              from the 24 triads (triads.flips, steps_with_fifths, fifth_path, fifth_path_names, change_name,
              change_label, move_between, voice_leading, changes, ranked; change.tsv, fifthsteps.tsv, movenames.tsv)
  shapes of chords  chords of any shape (hearsight/shapes.py): each shape's distances, footprint, triangles, sides,
              ringed notes, twin, same notes and triads inside; every chord's names and notes; the mirrors; the 75
              chords of four notes, the 5,625 changes between them, the 74 others from each, ranked and the
              neighbours; the notes added to each triad and its flips' unions; the sevenths of the 7 modes on the 12
              home notes with numerals and borrowing; the Jazz tab's progressions and their guide tones; every chord's tensions and avoid notes in the 7 modes; step, pairings, steps_apart,
              largest_apart and voices from each three- and four-note shape (shapes.tsv, shapechange.tsv,
              shapetriads.tsv, modesevenths.tsv)
  towers      the diminished seventh chords between the P and R cycles: each triad's chord, the eight notes of its P
              and R cycle and its ten faces, the regions and the ring, the lines and the fewest between every pair of
              the 27 (triads.dim_region, dim_ring, octa_neighbours, octa_steps, octatonic, square_faces; octatonic.tsv,
              dimring.tsv, octa.tsv)
  strong      the 144 root moves (loop_shape.strong; strong.tsv)
  shapes      every loop of four one-beat roots, 12^4 (loop_shape.shape and label; loops.tsv), and the strong moves
              in their three pairings and the three loops they make (rootPairings, reorderings: loop_shape.pairings,
              reorderings; orders.tsv)
  positions   Tagg's positions and the line on every cycle of 1 to 5 chords over C, E♭, F, G, A with each as home
              (A as a minor home chord), and shuttle on the 144 root pairs, from a major and a minor home chord
              (loop_shape.positions, positions_line, shuttle; positions.tsv, shuttles.tsv)
  modes       the seven modes' notes, chords, tritone and row of fifths (modes.py; modes.tsv), their chords on
              each home note (chords_on), and the modes that fit each of the 4096 sets of notes on two home notes
  readings    modes.reading on every loop of four of ten chords of each mode (the mode's seven and three from
              outside) on D, and on the spec's own pool (readings.tsv, 80 000 loops)
  degrees     theory.degree and numeral (the four kinds of triad) of the 12 notes with each of the 4096 sets of
              notes as the scale, on C and on G (degrees.tsv)
  scaletriads theory.scale_triads with each of the 4096 sets of notes as the scale, on C and on G (scaletriads.tsv)
  keychords   keyChords, the chords listed with a key shown, on every scale of scales.SCALES shown in a minor and a
              major key on the 12 tonics (scales.shown, modes.key_triads); a minor key shown with its leading tone
              lists the spec's nine (keys.tsv, `keyChords true`)
  addedwords  addedWords, the words after the notes added beside a minor key, with the form they lean towards
              (scales.leans) and without (scales.added_words), on every scale of the 12 tonics
  keys        the 84 keys the guides hand the on-screen Exquis: tonic, scale, the 12 names, the label
  scalenames  scaleName, the name of each of the 4096 sets of notes as a scale on C and on G (scales.named), and
              symmetricName, the symmetric scale each makes (scales.symmetric_named)
  keysread    keyOfScale, the key the on-screen Exquis shows for a scale read from the keyboard ("key from my
              Exquis"), on the same sets on C, G and A♭ (where the major and minor keys spell apart): a mode as key gives it, another named scale spelled as the minor or major
              key by its third, a set with no name by its degrees (a rule of the page: key_read here states it)
  network     scaleNetwork (scale_network.py): on the 336 places, the notes, home, mode's name, brightness, chord on
              home, the one-note moves with the notes each changes, the degree moves and the moves by a fifth up and down
              and a half step; each family's modes from dark to bright
  pads        padNote on a patch of 13 x 13 pads in both layouts (pads.pitch; pads.tsv)
  octaves     the one-octave regions of the pads (hearsight/regions.py): REGION_TOUCH, REGION_BLOCK, SEEN_PADS and
              REGION_COUNTS (the lengths of regions.regions on 12 notes with the Tonnetz layout's steps); every
              region (regions) on 12 notes with the Tonnetz layout's steps and on 7 with steps 2 and 1, touching by
              thirds and by pads; on every 97th of the 12 notes' (every 5th of the 7's) and the block: isRegion in both
              layouts, padsConnected, regionSwaps and regionSwap after each, regionWidth, padTriangles, atCorner,
              shapeKey and noteAt of a moved copy, regionSwaps on the device's pads after placing (regions.placements);
              isRegion and padsConnected on sets that are not regions; padCopy (regions.copy_of) on a patch of 11 x 11
              pads for all those sets, periodBasis on ten clocks and steps; regionSwaps, regionWidth and padTriangles on
              every region of the spec's table (octaveregions.tsv)
  variations  another progression from one (variations.py): the rules in order; the options, the chart each gives
              and their words on the catalogue and the minor forms at three levels, the progressions, the guide's
              starts and 2,000 drawn charts (seed 61), each as the Python reads it; chains of four steps from the
              guide's starts at three levels in the 12 keys, with the words; the spec's variations.tsv and
              variationcharts.tsv
  schemas     the stock progressions' next chord (schemas.next_in_schemas) on the same charts, with every style and
              with each alone
  songs next  songsNext, where songs go next with the songs counted (schemas.next_chords), on the same charts and styles
  applied     the applied chords (moves.py): held chords merged, the one pass (applied_by_chord) and the reading
              across (applied_across), as a line and a loop, the key major and minor, and the chords left, on
              the variations' charts, the charts the chains reach, 34 typed charts and drawn ones with applied
              shapes and held chords; the words, marks and line in the 12 keys (chord_applied_words,
              chord_left_words; with the key minor, the words of applied_across); the chords between; the
              spec's applied.tsv, appliedcharts.tsv, appliedminor.tsv and across.tsv
  util       util.js beside it: Util.esc on text holding & < > " ' and on null, undefined and a number (html.escape,
              ' as &#39;)

The spec's tables are those spec_test.py writes (out/spec, or the folder SPEC_TABLES names); without them only the
Python is compared, and the line says so. Needs Node (says so and passes without it).

Limits: theory.js holds the tables of 12 notes to the octave; only up and between are run on another clock.
What the pages do with it (their own names, voicings, drawings) is checked by page_test.py and guide_page_test.py.

Usage:
  uv run scripts/theory_js_test.py [-v]     every comparison, one line each ("n/m as expected")
  uv run scripts/theory_js_test.py --write  the TABLES line of theory_tables.js from the code, then the checks
"""

import argparse
import html
import functools
import itertools
import json
import multiprocessing
import os
import random
from fractions import Fraction
import re
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from hearsight import harmony_tree, loop_shape as ls, modes, pads, pitch, regions, scale_network, scales, schemas, shapes, theory, triads, variations, waiting  # noqa: E402
from hearsight import moves as chord_moves  # noqa: E402  (tables() has a local `moves`)
from hearsight.harmony import FLAT_MAJOR  # noqa: E402
from hearsight.chordname import read  # noqa: E402
from hearsight.pitch import (FIFTH, FLAT_FIFTH, FLAT_NAMES, SHARP_NAMES, TRIAD_QUALITY, Interval, PitchClass, between,  # noqa: E402
                            chord_notes, pc, up)
import search_memo  # noqa: E402

search_memo.keep()   # the ring's and the fifths' searches, asked for every pair of chords, found once (search_memo.py)

THEORY = ROOT / "hearsight" / "webui" / "theory.js"
THEORY_CORE = ROOT / "hearsight" / "webui" / "theory_tables.js"
UTIL = ROOT / "hearsight" / "webui" / "util.js"
ESCAPED = ["a & b", "<b>", 'say "hi"', "it's", "plain", "♭ ♯ ° · →", "", None, 7]
TABLES_LINE = re.compile(r"^export const TABLES = .*;$", re.M)
BUILT = os.environ.get("SPEC_TABLES")
SPEC = Path(BUILT) if BUILT else ROOT / "out" / "spec"
SHOWN = 5  # differences printed per comparison
KINDS = theory.TRIAD_KINDS
NOTES = range(12)  # the pitch classes of the tables (12 notes to the octave)


def guide_names():
    """The 12 note names the pages show in each mode, {"major": [one list per tonic], "minor": [...], ...}: the app's
    spelling (`scales.spell` on the key signature of the major key with the same notes). No scale notes are given, so
    the half step above the tonic is written as the ♭2, the root of the chord ♭II."""
    def names(tonic, mode):
        parent = modes.parent(tonic, mode)
        return scales.spell((), parent in FLAT_MAJOR, SHARP_NAMES, FLAT_NAMES, tonic, parent)
    return {mode: [names(PitchClass(t), mode) for t in NOTES] for mode in modes.BRIGHTNESS}


def shape_row(sh):
    return {"kind": sh["kind"], "name": sh["name"], "label": ls.label(sh), "roles": sh["roles"]}


# A word of 24 flips that meets each of the 24 triads once from C, its last flip not leading home: not a tour
NOT_HOME = "LPLPLRLPLPLRLPLPLRLPLPLP"


def tables():
    """What theory.js holds, as the code gives it."""
    patterns = {}
    for roots in itertools.product(NOTES, repeat=4):
        sh = ls.shape([(r, 1) for r in roots])
        if sh:
            moves = "".join("01"[ls.strong(roots[i], roots[(i + 1) % 4])] for i in range(4))
            patterns.setdefault(moves, shape_row(sh))
    flip = {True: "maj", False: "min"}
    flips = {}
    for major in (True, False):
        t = triads.Triad(PitchClass(0), major)
        flips[flip[major]] = {name: [int(f(t).root), flip[f(t).major]] for name, f in (("P", triads.P), ("L", triads.L), ("R", triads.R))}
    return {
        "clock": len(SHARP_NAMES), "sharps": SHARP_NAMES, "degrees": theory.DEGREES, "numerals": theory.NUMERALS,
        "roman": list(theory.ROMAN), "major": list(scales.MAJOR_SCALE), "fourth": int(theory.FOURTH),
        "flatFifth": int(FLAT_FIFTH), "fifth": int(FIFTH), "fifthMoves": list(triads.FIFTH_MOVES),
        "triads": {k: [int(d) for d in chord_notes(PitchClass(0), TRIAD_QUALITY[k])] for k in KINDS},
        "quality": {k: TRIAD_QUALITY[k] for k in KINDS}, "suffix": {k: theory.SUFFIX[TRIAD_QUALITY[k]] for k in KINDS},
        "flips": flips, "chains": {k: list(v) for k, v in triads.CHAINS.items()},
        "tours": {name: list(w) for name, w in triads.TOURS.items()},
        "primeChain": list(triads.R_PRIME_CHAIN), "corners": list(triads.CORNERS),
        "flats": FLAT_NAMES, "named": list(triads.NAMED), "strong": sorted(int(d) for d in ls.STRONG), "moves": [ls.MOVES[d] for d in sorted(ls.MOVES)],
        "shapes": dict(sorted(patterns.items())),
        "shuttles": [ls.SHUTTLES.get(Interval(d)) for d in NOTES], "aeolian": int(ls.AEOLIAN),
        "modes": [{"name": m, "steps": [int(d) for d in modes.steps(m)], "kinds": [k for _, k in modes.chords(m)],
                   "tritone": [int(d) for d in modes.tritone(m)], "fifths": [int(d) for d in modes.fifths(m)]}
                  for m in modes.BRIGHTNESS],
        "raisedSeventh": [[int(d), k] for d, k in modes.RAISED_SEVENTH],
        "leanWords": scales.LEAN_WORDS,
        "names": guide_names(),
        "scales": {name: [int(d) for d in intervals] for name, (intervals, _) in scales.SCALES.items()},
        "symmetric": {name: [int(d) for d in scales.symmetric(name)] for name in scales.SYMMETRIC},
        "scaleNetwork": {"families": {f: [int(d) for d in s] for f, s in scale_network.FAMILIES.items()},
                         "modeNames": {f: list(n) for f, n in scale_network.MODE_NAMES.items()},
                         "sevenths": {",".join(map(str, t)): q for t, q in scale_network.SEVENTHS.items()}},
        "pads": {layout: {"ur": pads.STEPS[layout][0], "ul": pads.STEPS[layout][1], "turns": pads.SETTINGS[layout].turns}
                 for layout in pads.LAYOUTS},
        "diminished": list(theory.DIMINISHED),
        "qualities": {q: {"tones": [int(i) for i in chord_moves.tones(q)], "letters": list(chord_moves.letter_steps(q)), "family": chord_moves.family(chord_moves.tones(q))}
                      for q in every_quality()},
        "variations": variation_tables(),
        "applied": applied_tables(),
        "waiting": waiting_tables(),
        "schemas": schema_tables(),
        "harmonyTree": {"rhythm": list(harmony_tree.RHYTHM), "strongest": harmony_tree.STRONGEST,
                        "costs": {"rule": harmony_tree.Costs.rule, "unexplained": harmony_tree.Costs.unexplained,
                                  "rhythm": harmony_tree.Costs.rhythm}},
        "shapeTables": shape_tables(),
        "modeTables": {"references": list(modes.REFERENCES),
                       "mixtureLoops": [{"name": n, "chords": [[d, sh] for d, sh in cs]} for n, cs in modes.MIXTURE_LOOPS],
                       "lineLows": list(modes.LINE_LOWS), "lineLow": modes.LINE_LOW,
                       "sectionPairs": [list(p) for p in modes.SECTION_PAIRS],
                       "pentatonicTriads": [list(p) for p in modes.PENTATONIC_TRIADS],
                       "lerdahlRegions": [list(r) for r in modes.LERDAHL_REGIONS],
                       "kkQuoted": [list(q) for q in modes.KK_QUOTED], "cohnLerdahl": [list(q) for q in modes.COHN_LERDAHL]},
    }


def waiting_tables():
    """What the port of waiting.py needs: its places, families, sevenths, modes, the pop steps and the three clocks."""
    w = waiting
    return {"places": w.PLACES, "familyPlaces": {k: list(v) for k, v in w.FAMILY_PLACES.items()},
            "seventhPlace": w.SEVENTH_PLACE, "modes": w.MODES, "tonicFamily": w.TONIC_FAMILY,
            "popSteps": [[a, b, n] for (a, b), n in w.POP_STEPS.items()], "cadential": list(w.CADENTIAL),
            "clocks": {str(n): [c.n, c.g] for n, c in w.CLOCKS.items()}, "letters": w.LETTERS,
            "familySevenths": {k: list(v) for k, v in w.FAMILY_SEVENTHS.items()},
            "quality": {f"{f}:{v}": q for (f, v), q in w.QUALITY.items()},
            "twelveTriads": {k: list(v) for k, v in w.TWELVE_TRIADS.items()}}


def schema_tables():
    """What the port of schemas.py needs: the stock progressions with their chords, the styles, and the degrees a
    chord's family is read by (minor and major third, flat and perfect fifth)."""
    return {"styles": list(schemas.STYLES), "countedIn": {s or "": name for s, name in schemas.COUNTED_IN.items()}, "share": schemas.SHARE, "phrase": [list(k) for k in schemas.PHRASE],
            "degrees": [int(pitch.MINOR_THIRD), int(pitch.MAJOR_THIRD), int(FLAT_FIFTH), int(FIFTH)],
            "list": [{**s._asdict(), "styles": list(s.styles), "chords": [[int(d), q] for d, q in s.chords]} for s in schemas.SCHEMAS]}


def shape_tables():
    """What the port of hearsight/shapes.py needs: the groups the guide shows (GROUPS), how a shape is written after
    the root and in words (SHOWN, WORDS), its numeral's suffix and kind (theory.SUFFIX and kind), the pads searched for
    a footprint (REACH), the Jazz tab's progressions and forms (PROGRESSIONS, FORMS), upper structures
    (UPPER_STRUCTURES), Gollin's lattice (GOLLIN_AXES, GOLLIN_SHAPES) and the Blues tab's twelve-bar forms and scales
    (BLUES_FORMS, BLUES_SCALES). The shapes' distances are TABLES.qualities."""
    every = shapes.SHAPES
    return {
        "groups": {g: list(ss) for g, ss in shapes.GROUPS.items()}, "shown": dict(shapes.SHOWN), "words": dict(shapes.WORDS),
        "suffix": {s: theory.SUFFIX.get(s, s) for s in every}, "kind": {s: theory.kind(s) for s in every},
        "reach": shapes.REACH,
        "progressions": [{"name": p.name, "chords": [[int(d), s] for d, s in p.chords]} for p in shapes.PROGRESSIONS],
        "forms": [{"name": p.name, "chords": [[int(d), s] for d, s in p.chords]} for p in shapes.FORMS],
        "upper": [[label, int(d), s] for label, d, s in shapes.UPPER_STRUCTURES],
        "gollin": {"axes": [int(d) for d in shapes.GOLLIN_AXES], "shapes": list(shapes.GOLLIN_SHAPES)},
        "blues": {"forms": [{"name": f.name, "bars": [[[int(d), s] for d, s in bar] for bar in f.bars]} for f in shapes.BLUES_FORMS],
                  "scales": list(shapes.BLUES_SCALES)},
    }


def applied_tables():
    """What the port of the applied chords of moves.py needs: the kinds in the order they are tested (APPLIED_KINDS),
    their words long and short (APPLIED_WORDS, APPLIED_MARKS), the words of the line of the chords left and of the
    chords between (LEFT_WORDS, ACROSS_WORD); the distances the reading rules and the tests read (a half step up and
    down, a whole step, a major third, a fourth, a fifth, the minor and major sevenths), the home's root and the minor
    home (ROOT, MINOR_HOME). The major scale a plain triad is measured against is TABLES.major (scales.MAJOR_SCALE)."""
    cm = chord_moves
    return {
        "kinds": list(cm.APPLIED_KINDS), "words": dict(cm.APPLIED_WORDS), "marks": dict(cm.APPLIED_MARKS),
        "left": cm.LEFT_WORDS, "across": cm.ACROSS_WORD,
        "steps": {"halfUp": int(cm.HALF_STEPS[0]), "halfDown": int(cm.HALF_STEPS[1]), "wholeStep": int(cm.WHOLE_STEP),
                  "majorThird": int(pitch.MAJOR_THIRD), "fourth": int(cm.FOURTH), "fifth": int(cm.FIFTH),
                  "minorSeventh": int(cm.MINOR_SEVENTH), "majorSeventh": int(cm.MAJOR_SEVENTH)},
        "homeRoot": int(cm.ROOT), "minorHome": int(cm.MINOR_HOME),
    }


def every_quality():
    """Every quality moves.tones knows (pitch.py's chords, EXTENDED and moves.QUALITY_TONES), in that order."""
    return list(dict.fromkeys([*pitch.CHORDS, *pitch.EXTENDED, *chord_moves.QUALITY_TONES]))


# Spellings of a quality as charts write them, beside our own names (moves.NAMED_QUALITIES)
CHART_SPELLINGS = ("M7", "Maj7", "maj", "Δ", "Δ7", "-", "-7", "min", "min7", "mi7", "Ma7", "m7b5", "m7-5", "ø", "ø7",
                   "°", "°7", "o", "o7", "dim", "dim7", "aug", "+", "+7", "aug7", "7+", "sus", "sus2", "sus4", "7sus",
                   "7sus4", "7(b9)", "7(#9)", "7(#5)", "7b5", "7-5", "m(maj7)", "mM7", "-maj7", "mmaj7", "6(9)", "69",
                   "add2", "m(add9)", "M9", "M13", "2", "4", "5", "7alt", "7(#11)", "xyz", "maj7(#11)")
# Texts that must not be read, or read with a quality our tables do not hold
NOT_NAMES = ("N.C.", "NC", "H7", "Cxyz", "C/", "", " ", "c", "cmaj7", "C/H", "C7/", "Cm/9", "X", "C##", "C7alt",
             "C(add13)", "/C", "C//E")


def typed_names() -> list[str]:
    """Chord names for the reader: every quality and chart spelling on the 12 roots, sharp and flat (♯ ♭ and # b),
    with and without a bass; the names that must not be read."""
    roots = [r for i in range(12) for r in dict.fromkeys([SHARP_NAMES[i], FLAT_NAMES[i]])]
    roots += [r.replace("♯", "#").replace("♭", "b") for r in roots if len(r) > 1] + ["Cb", "Fb", "E#", "B#"]
    qualities = list(chord_moves.NAMED_QUALITIES) + list(CHART_SPELLINGS)
    names = [f"{r}{q}" for r in roots for q in qualities]
    names += [f"{r}{q}/{b}" for i, r in enumerate(roots) for q in qualities[::7] for b in roots[i % 5::9]]
    return names + list(NOT_NAMES) + [" Cmaj7 ", "G7?", "Bb/D", "E7(b9)", "CΔ", "F#m7b5", "Dø7", "G°7", "C-7", "CMaj7"]


# Progressions typed by name and the major home they are placed in
TYPED_CHARTS = (("CMaj7 => FMaj7", 0), ("Cmaj7 Fmaj7", 0), ("Am, Dm, E7", 0), ("Am | Dm | E", 7),
                ("Dm7 -> G7 -> Cmaj7", 2), ("Dm7→G7→Cmaj7", 10), ("Bb/D  E7(b9),F#m7b5", 0), ("", 0), ("  ", 5),
                ("C N.C. G", 0), ("Cxyz G7", 3), ("H7", 0), ("C/ G", 0), ("C-7 F7 BbΔ", 0), ("Dø7 G7b9 Cm", 3),
                ("G°7 Ab", 0), ("C|G||Am,,F", 0), ("Am=>F=>C=>G", 9))


def variation_tables():
    """What the port of variations.py needs: the rules (RULES), their distances and degrees, the tables of qualities
    (MIXTURE, MINOR_OF, MAJOR_OF), the key's chords (DIATONIC, in the scale's order) and a diatonic fifth in scale steps,
    the words (WHAT, BEFORE_V, OTHER_FORM), the ladder's rungs and ninths (RUNG_IDS, NINTH_OF) and the
    progressions it starts from (STARTS); for a start typed by name, the letters' notes (pitch.NATURAL), the qualities
    a name can have and the spellings read (moves.NAMED_QUALITIES, QUALITY_SPELLINGS, QUALITY_PREFIXES)."""
    v = variations
    return {
        "rules": [r._asdict() for r in v.RULES],
        "steps": {"wholeStep": int(v.WHOLE_STEP), "majorThird": int(v.MAJOR_THIRD), "fourth": int(v.FOURTH),
                  "tritone": int(v.TRITONE), "fifth": int(v.FIFTH), "minorSeventh": int(v.MINOR_SEVENTH),
                  "majorSeventh": int(v.MAJOR_SEVENTH)},
        "degrees": {"home": int(v.HOME_ROOT), "ii": int(v.II), "iv": int(v.IV), "v": int(v.V), "flatVi": int(v.FLAT_VI),
                    "vi": int(v.VI), "flatVii": int(v.FLAT_VII), "minorIv": int(v.MINOR_IV), "minorV": int(v.MINOR_V),
                    "minorVi": int(v.MINOR_VI), "minorVii": int(v.MINOR_VII), "minorHome": int(v.MINOR_HOME)},
        "diatonic": [[int(r), t, s] for r, (t, s) in v.DIATONIC.items()], "scaleFifth": v.SCALE_FIFTH,
        "beforeV": {k: list(n) for k, n in v.BEFORE_V.items()}, "otherForm": dict(v.OTHER_FORM),
        "letters": {letter: int(n) for letter, n in pitch.NATURAL.items()}, "named": list(chord_moves.NAMED_QUALITIES),
        "spellings": dict(chord_moves.QUALITY_SPELLINGS), "prefixes": [list(p) for p in chord_moves.QUALITY_PREFIXES],
        "mixture": {str(int(d)): dict(t) for d, t in v.MIXTURE.items()},
        "minorOf": dict(v.MINOR_OF), "majorOf": dict(v.MAJOR_OF), "what": dict(v.WHAT),
        "rungs": list(v.RUNG_IDS), "ninthOf": dict(v.NINTH_OF), "starts": v.starts_data(),
    }


def tables_line(want=None):
    return "export const TABLES = " + json.dumps(tables() if want is None else want, ensure_ascii=False, separators=(",", ":")) + ";"


# Runs theory.js on the inputs sent on stdin and answers each batch as lines of text, in the spec tables' formats
DRIVER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { nextCounts, path, util, escaped, scales, readings, clocks, shown, words, loops, varied, regionCases } = JSON.parse(input);
  const T = require(path), out = {};
  out.esc = escaped.map((x) => require(util).esc(x === null ? undefined : x)).concat([require(util).esc(null)]);
  const R = [...Array(T.N).keys()], KINDS = T.KINDS;
  out.tables = T.TABLES;
  out.clock = clocks.map((n) => { const row = [];
    for (let a = 0; a < n; a++) for (let d = -2 * n; d <= 2 * n; d++) row.push(T.up(a, d, n) + "," + T.between(d, a, n));
    return row.join(" "); });
  out.clockDefault = R.flatMap((a) => [-30, -12, -1, 0, 5, 11, 12, 29].map((d) => T.up(a, d) + "," + T.between(d, a))).join(" ");
  out.names = [...Array(128).keys()].map((m) => T.noteName(m) + " " + T.noteName(m, T.NAMES.major[5]) + " " + T.pc(m) + " " + T.octave(m));
  out.chords = R.flatMap((r) => KINDS.map((k) => T.chordNotes(r, k).join(",") + " " + T.chordName(T.SHARPS, r, k)));
  const flipText = ([r, k]) => r + "\t" + (k === "maj");
  out.flips = R.flatMap((r) => ["maj", "min"].map((k) => ["P", "L", "R"].map((f) => flipText(T.flip(r, k, f))).join("\t")
    + "\t" + T.chordNotes(r, k).join(",")));
  const item = ([r, k]) => r + ":" + k;
  const pairs = [["P", "L"], ["P", "R"], ["L", "R"]], triads = R.flatMap((r) => [[r, "maj"], [r, "min"]]);
  out.cycles = pairs.flatMap(([x, y]) => triads.map(([r, k]) => T.cycle(x, y, r, k).map(item).join(",")));
  out.cycleSplit = pairs.map(([x, y]) => T.cycles(x, y).map((c) => c.map(item).join(",")).join("|"));
  out.more = triads.map(([r, k]) => ["S", "N", "H"].map((f) => item(T.more(r, k, f))).join(","));
  out.rPrime = triads.map(([r, k]) => item(T.rPrime(r, k)));
  out.sharing = triads.map(([r, k]) => T.sharing(r, k).map((s) => item(s.chord) + "/" + s.kept.join(".") + "/" + s.name).join(","));
  out.pole = triads.map(([r, k]) => [T.allHalfSteps(r, k).map(item).join(","), T.hexatonic(r, k).join(","),
    T.chordNotes(r, k).map((x) => T.opposite(x, r, k)).join(","), T.faces(r, k).map(item).join(","),
    T.hexatonic(r, k).flatMap((x) => T.hexatonic(r, k).filter((y) => T.joined(x, y, r, k)).map((y) => x + "-" + y)).join(",")].join("\t"));
  out.torus = [0, 1, 2, 3].flatMap((b) => [0, 1, 2].map((a) => {
    const x = T.torusNote(a, b), place = (p) => p.join(","), at = (k) => T.chordNotes(x, k).map((y) => place(T.torusPosition(y))).join(" ");
    return [a, b, x, place(T.torusCell(x)), at("maj"), at("min")].join("\t");
  }));
  const nearRow = (ns) => ns.map((n) => item(n.chord) + "/" + n.name + "/" + n.moving + "/" + n.total).join(",");
  out.near = triads.map(([r, k]) => [nearRow(T.near(r, k, 1, 3)), nearRow(T.near(r, k, 6, 2)),
    T.DANCE.map((c) => T.largestStep([r, k], c)).join(",")].join("\t"));
  out.mirror = R.flatMap((a) => R.map((b) => [a, b, T.mirrorOf(a, b).join(","), R.map((x) => T.reflect(a, b, x)).join(","),
    triads.map(([r, k]) => item(T.mirror(a, b, r, k))).join(","), T.AUGMENTED.map(([low]) => T.mirrorAugmented(a, b, low)[0]).join(",")].join("\t")));
  out.mirrorModes = T.MIRRORS.flatMap(([a, b]) => R.map((h) => [a, b, h, T.MODES.map((m) => T.mirrorMode(a, b, h, m.name).join(":")).join(",")].join("\t")));
  out.mirrorFlips = triads.map(([r, k]) => ["P", "L", "R"].map((f) => { const [a, b] = T.flipMirror(f, r, k); return a + "." + b + "/" + item(T.mirror(a, b, r, k)); }).join("\t")
    + "\t" + T.homeMirror(r, k).join(","));
  out.mirrorReadings = T.MIRRORS.flatMap(([a, b]) => R.map((h) => [a, b, h, T.MODES.map((m) =>
    (T.sameHomeMode(a, b, h, m.name) || "-") + "/" + T.homeChordMirror(a, b, h, m.name).join(":")).join(",")].join("\t")));
  out.borrowing = R.flatMap((r) => ["maj", "min", "dim"]).map((k, i) => [Math.floor(i / 3), k]).flatMap((c) => R.map((h) =>
    [c[0] + ":" + c[1], h, T.MODES.map((m) => { const x = T.borrowing(c, h, m.name); return x === null ? "-" : String(x); }).join(",")].join("\t")));
  out.slides = R.flatMap((h) => T.MODES.flatMap((m, b) => [-7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7].map((k) => {
    const s = T.slide(T.modeChords(h, m.name), h, m.name, k);
    return [h, b, k, s.map(([r, x]) => r + ":" + x).join(" "), s.map(([r]) => T.modeFrom(h, m.name, r)).join(",")].join("\t");
  })));
  out.slideOff = [T.slide([[0, "maj"], [7, "min"]], 0, "major", 1), T.modeFrom(0, "major", 1)].map((x) => JSON.stringify(x)).join("\t");
  out.chain = [12, 19, 24, 31].flatMap((n) => [...Array(n).keys()].flatMap((g) => [5, 7].flatMap((d) => [...Array(8).keys()].map((s) =>
    [n, g, d, s, T.chain(g, d, s, n).join(","), T.chainStep(g, d, s, n).join(",")].join("\t")))));
  out.modeChain = R.flatMap((h) => T.MODES.map((m, b) => [h, b, T.MODES.map((o) => T.changed(m.name, o.name).map(([x, y]) => x + ">" + y).join(";")).join("|"),
    T.characteristic(m.name) ?? "-", T.characteristicChords(h, m.name).map(([r, k]) => r + ":" + k).join(" "),
    T.relatives(h, m.name).map(([r, x]) => r + ":" + x).join(" ")].join("\t")));
  out.brighter = T.MODES.map((m) => [-7, -1, 0, 1, 3, 7].map((k) => T.brighter(m.name, k) ?? "-").join(",")).join("\t");
  const mixRow = (loop, h, p) => { const x = T.mixture(loop, h, T.MODES[p].name), at = (n) => T.MODES.findIndex((m) => m.name === n);
    return [loop.map((c) => c.join(",")).join(";"), h, p, x.held.map((l) => l.map(at).join(",")).join(";"), x.counts.join(","),
      x.pure.map(at).join(","), at(x.mode), x.borrowed.map((b) => (b === null ? "-" : String(b))).join(","),
      x.source.map((m) => (m === null ? "-" : String(at(m)))).join(",")].join("\t"); };
  const all36 = R.flatMap((r) => ["maj", "min", "dim"].map((k) => T.chordNotes(r, k)));
  out.mixture = [...all36.flatMap((a) => all36.flatMap((b) => T.MODES.map((_, p) => mixRow([a, b], 0, p)))),
    ...T.MIXTURE_LOOPS.flatMap((l) => R.flatMap((h) => T.MODES.map((_, p) => mixRow(l.chords.map(([d, sh]) => T.shapeNotes([T.up(h, d), sh])), h, p))))];
  const LINE_CLOCKS = [[12, 7], [12, 5], [19, 11], [24, 14], [31, 18]];
  out.line = LINE_CLOCKS.flatMap(([n, g]) => [...Array(9).keys()].flatMap((j) => [...Array(n).keys()].map((d) =>
    [n, g, j - 8, d, T.linePosition(d, j - 8, g, n) ?? "-", (k => (k === null ? "-" : T.lineDegree(k)))(T.linePosition(d, j - 8, g, n))].join("\t"))));
  const at7 = (n) => T.MODES.findIndex((m) => m.name === n);
  out.lineSet = [...Array(4096).keys()].map((s) => { const ds = R.filter((d) => (s >> d) & 1), ks = T.linePlace(ds);
    return [s, ds.join(","), T.lineLow(ds), ks[0], ks[ks.length - 1], ks.reduce((a, b) => a + b, 0), ks.length,
      T.lineWindows(ks[0], ks[ks.length - 1]).map(at7).join(",")].join("\t"); });
  const lineRow = (loop, h, p) => { const x = T.lineReading(loop, h, T.MODES[p].name),
    ks = T.linePlace(loop.flat().map((y) => T.between(h, y)), T.LINE_LOWS, T.LINE_LOW, 7, 12, T.modeWindow(x.mode));
    return [loop.map((c) => c.join(",")).join(";"), h, p, x.low, x.chords.map((c) => c.map((k) => k ?? "-").join(",")).join(";"),
      x.span[0], x.span[1], ks.reduce((a, b) => a + b, 0), ks.length, x.fits.map(at7).join(","), at7(x.mode),
      x.outside.map(([k, by]) => k + ":" + by).join(","), x.supermode ? 1 : 0, x.roots ? x.roots.join(":") : "-",
      x.forms.map(([a, b]) => a + ":" + b).join(",")].join("\t"); };
  out.lineReading = [...all36.flatMap((a) => all36.flatMap((b) => T.MODES.map((_, p) => lineRow([a, b], 0, p)))),
    ...T.MIXTURE_LOOPS.flatMap((l) => R.flatMap((h) => T.MODES.map((_, p) => lineRow(l.chords.map(([d, sh]) => T.shapeNotes([T.up(h, d), sh])), h, p))))];
  out.lineCentres = T.MIXTURE_LOOPS.map((l) => T.lineReading(l.chords.map(([d, sh]) => T.shapeNotes([d, sh])), 0, "major").centre.join("/"));
  out.lineConsts = JSON.stringify([T.SUPERMODE, T.MODES.map((m) => T.modeWindow(m.name)), T.SECTION_PAIRS, T.PENTATONIC_TRIADS]);
  const opt = (v) => (v === null ? "-" : String(v)), keys24 = R.flatMap((t) => [false, true].map((m) => [t, m]));
  out.keyNear = keys24.flatMap(([h, hm]) => keys24.map(([t, m]) => [h, hm, t, m, T.keyMove(h, hm, t, m), T.sharedNotes(h, hm, t, m),
    opt(T.lerdahlDistance(h, hm, t, m)), opt(T.kkCorrelation(h, hm, t, m)), T.sharedChords(h, hm, t, m).map(([r, k]) => r + ":" + k).join(" ")].join("\t")));
  const vl = (ms) => ms.map((m) => m.from + ">" + m.to + "/" + m.steps + (m.up ? "u" : "d")).join(",");
  out.change = triads.flatMap((a) => triads.map((b) => [a[0], a[1] === "maj", b[0], b[1] === "maj", T.held(a, b).length,
    T.halfSteps(a, b), T.largestStep(a, b), T.flipSteps(a, b), T.changeName(a, b)].join("\t")));
  out.changeMoves = triads.flatMap((a) => triads.map((b) => T.moveBetween(a, b) + "\t" + vl(T.voiceLeading(a, b))));
  out.changeLabel = triads.flatMap((a) => triads.map((b) => T.changeLabel(a, b)));
  out.fifthSteps = triads.flatMap((a) => triads.map((b) => [a[0], a[1] === "maj", b[0], b[1] === "maj", T.stepsWithFifths(a, b),
    T.fifthPath(a, b).map(([n, u]) => `${n}:${u[0]}:${u[1] === "maj"}`).join(",")].join("\t")));
  out.fifthNames = triads.flatMap((a) => triads.map((b) => T.fifthPathNames(a, b).join(",")));
  const changeText = (c) => [item(c.chord), c.kept.join("."), c.halfSteps, c.largest, c.flips, c.withFifths, c.name, vl(c.moves), c.counted].join("/");
  out.changes = triads.map(([r, k]) => T.changes(r, k).map(changeText).join(","));
  out.ranked = T.MEASURES.flatMap((m) => triads.map(([r, k]) => T.ranked(r, k, m).map((g) => g.map((c) => item(c.chord)).join(",")).join("|")));
  // chords of any shape (shapes.py)
  const sh = (c) => c[0] + ":" + c[1], pad = (p) => p[0] + ":" + p[1];
  const vs = (ms) => ms.map((m) => `${m.from}>${m.to}/${m.steps}${m.up ? "u" : "d"}`).join(",");
  out.shapeRows = T.SHAPES.map((s) => [s, T.shapeTones(s).join(","), T.footprint(s).map(pad).join(","),
    T.shapeTriangles(s).map((t) => pad(t.at) + ":" + (t.triad[1] === "maj")).join(","),
    T.shapeLines(s).map(([p, q]) => pad(p) + "-" + pad(q)).join(","), T.ringed(s).map(pad).join(","), T.twin(s) ?? "-",
    T.sameNotes([0, s]).map(sh).join(","), T.triadsIn([0, s]).map((t) => t[0] + ":" + T.TABLES.quality[t[1]]).join(",")].join("\t"));
  out.shapeAll = T.ALL_SHAPED.map((c) => [T.shapeName(c), T.shapeName(c, T.TABLES.flats), T.shapeNotes(c).join(","),
    T.sameNotes(c).map(sh).join(","), T.triadsIn(c).map(item).join(","), T.turned(c[1]).join(",")].join("\t"));
  out.shapeMirror = T.ALL_SHAPED.filter((c) => c[0] % 5 === 0).flatMap((c) => R.map((q) =>
    T.shapeMirror(c, 0, q).join(",") + "\t" + ((x) => (x ? sh(x) : "-"))(T.mirrorChord(c, 0, q))));
  // every set of up to six notes holding C, named from each of its notes (shapes.built)
  out.built = [];
  for (let m = 0; m < 1 << 11; m++) {
    const xs = [0, ...[...Array(11).keys()].filter((i) => m & (1 << i)).map((i) => i + 1)];
    if (xs.length > 6) continue;
    for (const t of xs) { const b = T.builtChord(t, xs); out.built.push(xs.join(",") + "\t" + t + "\t" + (b ? sh(b.chord) + "/" + (b.bass ?? "-") : "-")); }
  }
  out.sevenths = T.SEVENTHS.map(sh).join(",");
  out.shapeChange = T.SEVENTHS.flatMap((a) => T.SEVENTHS.map((b) => { const x = T.shapeChange(a, b);
    return [sh(a), sh(b), x.kept.length, x.halfSteps, x.largest].join("\t"); }));
  out.shapeChanges = T.SEVENTHS.map((c) => T.shapeChanges(c).map((x) => [sh(x.chord), x.kept.join("."), x.halfSteps, x.largest, vs(x.moves)].join("/")).join(" "));
  out.shapeRanked = T.SHAPE_MEASURES.flatMap((m) => T.SEVENTHS.map((c) => T.shapeRanked(c, m).map((g) => g.map((x) => sh(x.chord)).join(",")).join("|")));
  out.neighbours = T.SEVENTHS.map((c) => [1, 2].map((k) => T.neighbours(c, k).map(sh).join(",")).join("\t"));
  out.canonical = T.ALL_SHAPED.filter((c) => T.FOUR.includes(c[1])).map((c) => sh(T.canonical(c)));
  out.shapeTriads = triads.map((t) => [T.added(t).map(([x, c]) => x + "/" + sh(c)).join(","),
    ...["L", "R", "P"].map((f) => { const [both, c] = T.flipUnion(t, f); return both.join(",") + "=" + (c ? sh(c) : "-"); })].join("\t"));
  out.modeSevenths = T.MODES.map((m) => T.sevenths(m.name).map(([d, s]) => d + ":" + s).join(","));
  out.keySevenths = R.flatMap((h) => T.MODES.map((m) => T.keySevenths(h, m.name).map((k) => sh(k.chord) + "/" + k.numeral + "/" + k.borrowed).join(",")));
  out.keyChord = T.SEVENTHS.flatMap((c) => [0, 2, 6].flatMap((h) => T.MODES.map((m) => { const k = T.keyChord(c, h, m.name); return k.numeral + "/" + k.borrowed; })));
  out.namesIn = Object.keys(T.TABLES.qualities).sort().flatMap((q) => [0, 1, 4, 6, 9].flatMap((h) => T.MODES.map((m) => R.map((r) => T.namesIn([r, q], h, m.name, T.NAMES[m.name][h]).join(" ")).join("|"))));
  out.progressions = [...T.PROGRESSIONS, ...T.FORMS].flatMap((p) => R.map((h) => T.progression(p, h).map(sh).join(",") + "\t" +
    T.progressionSteps(p, h).map((x) => [sh(x.chord), x.kept.join("."), x.halfSteps, x.largest, vs(x.moves)].join("/")).join(" ")));
  out.guideTones = T.ALL_SHAPED.map((c) => T.guideTones(c).join(","));
  out.guideSteps = [...T.PROGRESSIONS, ...T.FORMS].flatMap((p) => R.map((h) => T.guideSteps(p, h).map(vs).join(" ")));
  out.tensionNames = JSON.stringify(T.TENSION_NAMES);
  out.tensions = T.ALL_SHAPED.flatMap((c) => [0, 2, 6].flatMap((h) => T.MODES.map((m) => {
    const ts = T.keyTensions(c, h, m.name); return ts === null ? "none" : ts.map((t) => t.note + ":" + t.name + (t.avoid ? "!" : "")).join(","); })));
  out.upper = R.flatMap((r) => T.upperStructures(r).map((u) => [u.label, sh(u.triad), u.tensions.join(","), u.names.join(",")].join("/")));
  out.bluesBars = T.BLUES_FORMS.flatMap((f) => R.map((h) => T.bluesBars(f, h).map((bar) => bar.map(sh).join(" ")).join(" | ")));
  out.blueNotes = T.BLUES_SCALES.flatMap((n) => [0, 2, 6].flatMap((h) => T.ALL_SHAPED.map((c) =>
    T.blueNotes(c, h, n).map((b) => b.note + ":" + b.name + ":" + b.role).join(","))));
  const box = [-1, 0, 1, 2].flatMap((i) => [-1, 0, 1, 2].flatMap((j) => [-1, 0, 1, 2].map((k) => [i, j, k])));
  out.gollin = R.flatMap((o) => box.map((q) => [T.gollinNote(q, o), sh(T.gollinChord(q, false, o)), sh(T.gollinChord(q, true, o))].join("/")));
  out.seventhFlips = T.ALL_SHAPED.map((c) => { const fs = T.seventhFlips(c); return fs === null ? "none" : fs.map((f) => sh(f.chord) + ":" + f.kept.join(".") + ":" + vs(f.moves)).join(","); });
  const small = [...T.SHAPE_GROUPS["three notes"], ...T.FOUR];
  out.voices = small.flatMap((a) => T.ALL_SHAPED.filter((c) => c[0] % 5 === 0).map((b) => { const xs = T.shapeNotes([0, a]), ys = T.shapeNotes(b);
    return [T.stepsApart(xs, ys), T.largestApart(xs, ys), vs(T.voices(xs, ys)), T.pairings(xs, ys).length].join("\t"); }));
  const eightOf = ([r, k]) => T.octatonic(r, k);
  out.octatonic = triads.map(([r, k]) => [String(T.dimRegionOf([r, k])[0]), eightOf([r, k]).join(","),
    T.squareFaces(r, k).map(item).join(","),
    eightOf([r, k]).flatMap((x) => eightOf([r, k]).filter((y) => T.edge(x, y, r, k)).map((y) => x + "-" + y)).join(","),
    item(T.far(r, k))].join("\t"));
  out.dimRing = T.dimRing().map(([d, c]) => [d[0], T.dimRegion(d[0]).map(item).join(","), c.map(item).join(",")].join("\t"));
  out.octa = T.OCTA.flatMap((a) => T.OCTA.map((b) => T.octaSteps(a, b) + "\t" + T.octaPath(a, b).map(item).join(",")));
  out.octaOrder = T.OCTA.map(item).join(",");
  out.halfSteps = T.DANCE.flatMap((a) => T.DANCE.map((b) => T.halfSteps(a, b) + "\t" + T.dancePath(a, b).map(item).join(",")));
  out.regions = T.AUGMENTED.map(([low]) => T.region(low).map(item).join(",")).concat(triads.map((t) => String(T.regionOf(t)[0])));
  out.ring = T.ring().map(([a, c]) => a[0] + "\t" + c.map(item).join(","));
  out.dance = T.DANCE.map((c) => item(c) + "\t" + T.danceNeighbours(c).map(item).join(","));
  const orders = [["P", "L", "R"], ["P", "R", "L"], ["L", "P", "R"], ["L", "R", "P"], ["R", "P", "L"], ["R", "L", "P"]];
  out.walks = orders.flatMap((w) => triads.map(([r, k]) => T.walk(w, r, k).map(item).join(",")));
  const tourWords = [...Object.values(T.TOURS), ["P", "L"], ["P", "R"], ["P", "L", "R"], ["L", "R", "L"], ["R", "L", "P", "L"], ["P", "R", "L", "R", "L"],
    // meets all 24 from C but its last flip does not lead home
    "LPLPLRLPLPLRLPLPLRLPLPLP".split("")];
  out.tours = tourWords.flatMap((w) => triads.map(([r, k]) => [w.join(""), T.tourMoves(w).join(""), String(T.isTriadTour(w, r, k)),
    T.tour(w, r, k).map(item).join(",")].join("\t")));
  out.tourNames = Object.entries(T.TOURS).map(([n, w]) => n + ":" + w.join(""));
  out.keyStretches = Object.values(T.TOURS).flatMap((w) => triads.flatMap(([r, k]) => {
    const cs = [...T.tour(w, r, k), [r, k]];
    return cs.map((_, e) => { const s0 = T.keyStretch(cs, e); return (s0 ? s0.join(":") : "none") + "\t" + T.majorKeys(cs.slice(Math.max(0, e - 2), e + 1)).join(","); });
  }));
  out.danceOrder = T.DANCE.map(item).join(",");
  out.kept = triads.flatMap((a) => triads.map((b) => T.held(a, b).join(",") + "\t" + T.leaving(a, b).join(",")));
  out.symmetricNames = [0, 7].flatMap((t) => scales.map((s0) => T.symmetricName(t, s0.map((x) => T.up(x, t))) ?? "none"));
  out.strong = R.flatMap((a) => R.map((b) => String(T.strong(a, b))));
  out.shapes = [];
  out.orders = [];
  for (const a of R) for (const b of R) for (const c of R) for (const d of R) {
    out.orders.push(T.rootPairings([a, b, c, d]).join(",") + "\t" + T.reorderings([a, b, c, d]).map((l) => l.join(",")).join("|"));
    const sh = T.shape([a, b, c, d]);
    out.shapes.push(sh ? [sh.kind, sh.name, sh.roles.join(","), sh.roles.flatMap((x, i) => (x === "destination" ? [i + 1] : [])).join(","), sh.label].join("\t")
      : "none\t\t\t\t");
  }
  out.positions = loops.map(([c, h]) => T.positions(c, h).map((ps) => ps.join("+")).join(","));
  out.lines = loops.map(([c, h, m]) => T.positionsLine(c, h, T.SHARPS, m));
  out.shuttles = R.flatMap((h) => R.flatMap((o) => [false, true].map((m) => T.shuttle(h, o, m) ?? "none")));
  out.modes = T.MODES.map((m) => [m.name, m.steps.join(","), m.kinds.join(","), m.tritone.join(","), m.fifths.join(",")].join("\t"));
  out.modeChords = R.flatMap((h) => T.MODES.map((m) => T.modeChords(h, m.name).map(([r, k]) => r + ":" + k).join(" ")));
  out.fits = [0, 2].flatMap((h) => scales.map((s) => T.fits(s.map((x) => T.up(x, h)), h).join(",")));
  const text = (x) => (x === null ? "none" : String(x));
  out.readings = readings.map(([b, home, loop]) => {
    const r = T.reading(loop, home, T.MODES[b].name);
    return r === null ? "no shape\t\t\t\t\t\t" : [r.rests.join(","), text(r.rests_in_mode), text(r.home), text(r.way_home),
      r.outside, r.fits.map((m) => T.MODES.findIndex((x) => x.name === m)).join(","), text(r.pinned)].join("\t");
  });
  out.degrees = [0, 7].flatMap((t) => scales.map((s0) => { const s = s0.map((x) => T.up(x, t));
    return [R.map((d) => T.degree(T.up(t, d), t, s)).join(","), ...KINDS.map((k) => R.map((d) => T.numeral(T.up(t, d), k, t, s)).join(","))].join("\t"); }));
  out.scaleTriads = [0, 7].flatMap((t) => scales.map((s0) => T.scaleTriads(t, s0.map((x) => T.up(x, t)))
    .map(([r, k]) => T.between(t, r) + ":" + k).join(" ")));
  out.keyChords = shown.map(([t, s, added]) => T.keyChords(t, s, added).map(([r, k]) => r + ":" + k).join(" "));
  out.addedWords = words.map(([added, leans]) => T.addedWords(added, leans));
  out.keys = T.MODES.flatMap((m) => R.map((t) => JSON.stringify(T.key(t, m.name))));
  out.scaleNames = [0, 7].flatMap((t) => scales.map((s0) => T.scaleName(t, s0.map((x) => T.up(x, t))) ?? "none"));
  out.keysRead = [0, 7, 8].flatMap((t) => scales.map((s0) => JSON.stringify(T.keyOfScale(t, s0.map((x) => T.up(x, t))))));
  // the scale network (scale_network.py): every place, its notes, home, name, brightness, chord and moves
  const SNW = T.scaleNetwork, placeText = (p) => p.family + ":" + p.tonic + ":" + p.degree;
  out.network = SNW.FAMILIES.flatMap((f) => R.flatMap((t) => [0, 1, 2, 3, 4, 5, 6].map((d) => {
    const p = { family: f, tonic: t, degree: d }, c = SNW.homeChord(p);
    return [placeText(p), SNW.notes(p).join(","), SNW.home(p), SNW.modeName(p), SNW.brightness(f, d), c.tones.join(",") + ":" + (c.quality ?? "none"),
      SNW.oneNote(p).map((m) => m.from + ">" + m.to + "=" + placeText(m.place) + "/" + SNW.notesChanged(p, m.place)).join(" "),
      [1, -1].map((b) => placeText(SNW.degreeMove(p, b))).join(" "), [7, 5, 1].map((b) => placeText(SNW.transpose(p, b))).join(" ")].join("\t");
  })));
  out.networkOrder = SNW.FAMILIES.map((f) => SNW.brighter(f).join(","));
  out.pads = [];
  for (let a = -6; a <= 6; a++) for (let b = -6; b <= 6; b++) out.pads.push(a + "\t" + b + "\t" + T.padNote("exquis", a, b) + "\t" + T.padNote("tonnetz", a, b));
  // one-octave regions (regions.py): the tables, every region of the clocks sent, the functions on the regions sent
  // (each with a copy placed on the device's pads, or null), on sets that are not regions
  const padsText = (cells) => cells.map((p) => p.join(",")).join(" ");
  const swapsText = (found) => found.map(([p, q]) => p.join(",") + ">" + q.join(",")).join(" ");
  out.regionTables = [JSON.stringify(T.REGION_TOUCH), padsText(T.REGION_BLOCK), padsText(T.SEEN_PADS), JSON.stringify(T.REGION_COUNTS)];
  out.regionLists = regionCases.lists.map(([steps, touching, n]) => T.regions(steps, touching, n).map(padsText));
  out.regionRows = regionCases.regions.map(([cells, placed, steps, touching, n, moved]) => {
    const found = T.regionSwaps(cells, steps, touching, n);
    return [T.isRegion(cells, steps, touching, n), T.isRegion(cells, [4, 3], touching, n), T.padsConnected(cells, touching),
      swapsText(found), found.map(([p, q]) => padsText(T.regionSwap(cells, p, q))).join(" | "), T.regionWidth(cells, touching),
      T.padTriangles(cells).map((t) => t.at.join(",") + ":" + t.up + ":" + padsText(t.pads)).join(" "),
      padsText(T.atCorner(moved)), T.shapeKey(moved), moved.map((p) => T.noteAt(steps, p, n)).join(","),
      placed ? swapsText(T.regionSwaps(placed, steps, touching, n, T.SEEN_PADS)) : "-"].join("\t");
  });
  // the spec's regions (octaveregions.tsv, when written): each region's pads, swaps, width and triangles as Lean writes them
  out.specRegions = regionCases.spec.map(([cells, steps, touching, n]) => [padsText([...cells].sort((p, q) => p[0] - q[0] || p[1] - q[1])),
    swapsText(T.regionSwaps(cells, steps, touching, n)), String(T.regionWidth(cells, touching)),
    T.padTriangles(cells).map((t) => t.at.join(",") + ":" + (t.up ? "up" : "down")).join(" ")].join("\t"));
  out.notRegions = regionCases.others.map(([cells, steps, touching, n]) => T.isRegion(cells, steps, touching, n) + "\t"
    + T.padsConnected(cells, touching));
  // the pavement: the copy of each region (and of each set that is not one) holding each pad of a patch, and the
  // periods' basis of each clock sent
  const patch = (cells) => [...Array(11).keys()].flatMap((a) => [...Array(11).keys()].map((b) => [a - 5 + cells.length % 3, b - 5]));
  out.regionCopies = [...regionCases.regions.map(([cells, , steps, , n]) => [cells, steps, n]), ...regionCases.others.map(([cells, steps, , n]) => [cells, steps, n])]
    .map(([cells, steps, n]) => patch(cells).map((p) => { const c = T.padCopy(cells, steps, p, n); return c ? c.join(",") : "-"; }).join(" "));
  out.periodBases = regionCases.bases.map(([steps, n]) => padsText(T.periodBasis(steps, n)));
  // another progression from one (variations.py): options and the chart each gives on every chart, its rotations;
  // chains of steps, the option of each step picked by its index, with the words in a key (names sent: moves.spelled)
  const chordText = (c) => c[0] + ":" + c[1] + ":" + (c[2] === null ? "-" : c[2]);
  const optionsText = (os) => os.map((o) => `${o.rule}@${o.at}:${o.gives.map(chordText).join(" ")}`).join("; ");
  out.varied = varied.charts.map(([chart, minor, loop]) => {
    const os = T.variationOptions(chart, minor, loop);
    return [optionsText(os), os.map((o) => { const v = T.variationApply(chart, o);
      return v.chart.map(chordText).join(" ") + "/" + v.changed.join(","); }).join(" | "),
      T.rotations(chart).map((r) => r.map(chordText).join(" ")).join(" | ")];
  });
  out.ladder = varied.charts.map(([chart, minor, loop]) => T.jazzLadder(chart, minor, loop)
    .map((r) => r.id + ":" + r.chart.map(chordText).join(" ") + "/" + r.changed.join(",")).join(" | "));
  out.schemas = varied.charts.map(([chart, minor]) => [[], ...T.STYLES.map((s) => [s])].map((styles) =>
    T.schemaNext(chart, minor, styles).map((x) => `${chordText(x.chord)}/${x.run}/${x.schemas.join(",")}`).join(" ")));
  out.follows = varied.charts.map(([chart, minor]) => ["", ...T.STYLES].map((style) => T.songsNext(chart, minor, style, nextCounts)
    .map((x) => `${chordText(x.chord)}/${x.songs}/${x.among}/${x.after}/${x.schemas.join(",")}`).join(" ")));
  const pullChords = [...Array(12).keys()].flatMap((r) => ["", "m", "7", "maj7", "m7", "dim", "aug", "5", "sus4"].map((q) => [r, q, null]));
  out.pulls = pullChords.map((a) => pullChords.flatMap((b) => { const p = T.borrowedPull(a, b); return p ? [`${chordText(b)}:${p}`] : []; }).join(" "));
  out.phrase = pullChords.map((a) => pullChords.flatMap((b) => { const s = T.phraseStep(a, b); return s ? [`${chordText(b)}:${s}`] : []; }).join(" "));
  out.chains = varied.chains.map(({ key, chart, minor, loop, picks }) => {
    const name = (c) => varied.names[key][chordText(c)];
    let now = chart;
    return picks.map((k) => {
      const os = T.variationOptions(now, minor, loop), o = os[k % os.length];
      const step = [optionsText(os), os.map((x) => T.variationWords(name, now, x, minor, loop)).join(" | ")];
      now = T.variationApply(now, o).chart;
      return step;
    });
  });
  out.rules = T.VARIATION_RULES.map((r) => r.id);
  out.chordNames = varied.typed.map((t) => { const n = T.readChordName(t);
    return n === null ? null : [n.root, n.quality, n.bass, T.nameQuality(n.quality)]; });
  out.typed = varied.typedCharts.map(([t, home]) => { const got = T.typedChart(t, home);
    return [got.chart.map(chordText).join(" "), got.unread.join(" | ")]; });
  process.stdout.write(JSON.stringify(out));
});
"""


def tagg_loops():
    """Every cycle of 1 to 5 chords over C, E♭, F, G, A, with each of the five as home: (roots, home)."""
    roots = (0, 3, 5, 7, 9)
    return [(c, h) for n in range(1, 6) for c in itertools.product(roots, repeat=n) for h in roots]


def _mp_context():
    return multiprocessing.get_context("forkserver" if "forkserver" in multiprocessing.get_all_start_methods() else "spawn")


def _want_shapes():
    """Python expected outputs for shape_checks, computed in a worker process."""
    sh = lambda c: f"{c.root}:{c.shape}"  # noqa: E731
    pad = lambda p: f"{p[0]}:{p[1]}"  # noqa: E731
    item = lambda t: f"{t.root}:{'maj' if t.major else 'min'}"  # noqa: E731
    vl = lambda ms: ",".join(f"{m.start}>{m.to}/{m.steps}{'u' if m.up else 'd'}" for m in ms)  # noqa: E731
    quality = {"maj": "", "min": "m", "dim": "dim", "aug": "aug"}
    shape_rows = ["\t".join([s, ",".join(map(str, shapes.tones(s))), ",".join(map(pad, shapes.footprint(s))),
                             ",".join(f"{pad(t.at)}:{str(t.triad.major).lower()}" for t in shapes.triangles(s)),
                             ",".join(f"{pad(p)}-{pad(q)}" for p, q in shapes.lines(s)), ",".join(map(pad, shapes.ringed(s))),
                             "-" if shapes.twin(s) is None else str(shapes.twin(s)), ",".join(map(sh, shapes.same_notes(shapes.Chord(pitch.PitchClass(0), s)))),
                             ",".join(f"{r}:{quality[k]}" for r, k in shapes.triads_in(shapes.Chord(pitch.PitchClass(0), s)))])
                  for s in shapes.SHAPES]
    titem = lambda r, k: item(triads.Triad(r, k == "maj")) if k in ("maj", "min") else f"{r}:{k}"  # noqa: E731
    shape_all = ["\t".join([shapes.name(c), shapes.name(c, FLAT_NAMES), ",".join(map(str, shapes.notes(c))),
                            ",".join(map(sh, shapes.same_notes(c))), ",".join(titem(r, k) for r, k in shapes.triads_in(c)),
                            ",".join(map(str, shapes.turned(c.shape)))]) for c in shapes.ALL]
    shape_mirror = [",".join(map(str, shapes.mirror(c, pitch.PitchClass(0), q))) + "\t"
                    + ((lambda x: "-" if x is None else sh(x))(shapes.mirror_chord(c, pitch.PitchClass(0), q)))
                    for c in shapes.ALL if c.root % 5 == 0 for q in NOTES]
    py_built = []
    for m in range(1 << 11):
        xs = [0, *(i + 1 for i in range(11) if m & (1 << i))]
        if len(xs) > 6:
            continue
        for t in xs:
            b = shapes.built(pitch.PitchClass(t), [pitch.PitchClass(x) for x in xs])
            py_built.append(f"{','.join(map(str, xs))}\t{t}\t" + ("-" if b is None else f"{sh(b.chord)}/{'-' if b.bass is None else b.bass}"))
    sevenths = [",".join(map(sh, shapes.SEVENTHS))]
    py_change = [f"{sh(a)}\t{sh(b)}\t{len(shapes.change(a, b).kept)}\t{triads.steps_apart(shapes.notes(a), shapes.notes(b))}\t"
                 f"{triads.largest_apart(shapes.notes(a), shapes.notes(b))}" for a in shapes.SEVENTHS for b in shapes.SEVENTHS]
    shape_changes = [" ".join("/".join([sh(x.chord), ".".join(map(str, x.kept)), str(x.half_steps), str(x.largest),
                                        vl(x.moves)]) for x in shapes.changes(c)) for c in shapes.SEVENTHS]
    shape_ranked = ["|".join(",".join(sh(x.chord) for x in g) for g in shapes.ranked(c, m)) for m in shapes.MEASURES for c in shapes.SEVENTHS]
    neighbours = ["\t".join(",".join(map(sh, shapes.neighbours(c, k))) for k in (1, 2)) for c in shapes.SEVENTHS]
    canonical = [sh(shapes.canonical(c)) for c in shapes.ALL if c.shape in shapes.FOUR]
    py_triads = ["\t".join([",".join(f"{x}/{sh(c)}" for x, c in shapes.added(t)),
                            *(",".join(map(str, both)) + "=" + ("-" if c is None else sh(c))
                              for both, c in (shapes.flip_union(t, f) for f in "LRP"))]) for t in triads.TRIADS]
    mode_sevenths = [",".join(f"{d}:{s}" for d, s in shapes.sevenths(n)) for n in modes.BRIGHTNESS]
    kc = lambda k: f"{sh(k.chord)}/{k.numeral}/{'null' if k.borrowed is None else k.borrowed}"  # noqa: E731
    key_sevenths = [",".join(map(kc, shapes.key_sevenths(h, n))) for h in NOTES for n in modes.BRIGHTNESS]
    key_chord = [kc(shapes.key_chord(c, pitch.PitchClass(h), n)).split("/", 1)[1] for c in shapes.SEVENTHS for h in (0, 2, 6)
                 for n in modes.BRIGHTNESS]
    spelled_as = guide_names()
    names_in = ["|".join(" ".join(shapes.names_in(shapes.Chord(r, q), pitch.PitchClass(h), n, spelled_as[n][h])) for r in NOTES)
                for q in sorted(every_quality()) for h in (0, 1, 4, 6, 9) for n in modes.BRIGHTNESS]
    progressions = [",".join(map(sh, shapes.progression(p, h))) + "\t" + " ".join(
        "/".join([sh(x.chord), ".".join(map(str, x.kept)), str(x.half_steps), str(x.largest), vl(x.moves)])
        for x in shapes.steps(p, h)) for p in shapes.PROGRESSIONS + shapes.FORMS for h in NOTES]
    guide_tones = [",".join(map(str, shapes.guide_tones(c))) for c in shapes.ALL]
    guide_steps = [" ".join(vl(ms) for ms in shapes.guide_steps(p, h)) for p in shapes.PROGRESSIONS + shapes.FORMS for h in NOTES]
    tension_names = [json.dumps({str(k): v for k, v in shapes.TENSION_NAMES.items()}, ensure_ascii=False, separators=(",", ":"))]
    tn = lambda ts: "none" if ts is None else ",".join(f"{t.note}:{t.name}{'!' if t.avoid else ''}" for t in ts)  # noqa: E731
    tensions = [tn(shapes.key_tensions(c, pitch.PitchClass(h), n)) for c in shapes.ALL for h in (0, 2, 6) for n in modes.BRIGHTNESS]
    upper = ["/".join([u.label, sh(u.triad), ",".join(str(int(x)) for x in u.tensions), ",".join(u.names)])
             for h in NOTES for u in shapes.upper_structures(pitch.PitchClass(h))]
    blues_bars = [" | ".join(" ".join(map(sh, bar)) for bar in shapes.blues_bars(f, pitch.PitchClass(h)))
                  for f in shapes.BLUES_FORMS for h in NOTES]
    blue_notes = [",".join(f"{int(b.note)}:{b.name}:{b.role}" for b in shapes.blue_notes(c, pitch.PitchClass(h), n))
                  for n in shapes.BLUES_SCALES for h in (0, 2, 6) for c in shapes.ALL]
    box = [(i, j, k) for i in range(-1, 3) for j in range(-1, 3) for k in range(-1, 3)]
    gollin = [f"{int(shapes.gollin_note(q, pitch.PitchClass(o)))}/{sh(shapes.gollin_chord(q, False, pitch.PitchClass(o)))}/"
              f"{sh(shapes.gollin_chord(q, True, pitch.PitchClass(o)))}" for o in NOTES for q in box]
    fl = lambda fs: "none" if fs is None else ",".join(f"{sh(f.chord)}:{'.'.join(str(int(x)) for x in f.kept)}:{vl(f.moves)}" for f in fs)  # noqa: E731
    seventh_flips = [fl(shapes.seventh_flips(c)) for c in shapes.ALL]
    small = [*shapes.THREE, *shapes.FOUR]
    py_voices = []
    for a in small:
        xs = shapes.notes(shapes.Chord(pitch.PitchClass(0), a))
        for b in shapes.ALL:
            if b.root % 5 == 0:
                ys = shapes.notes(b)
                py_voices.append(f"{triads.steps_apart(xs, ys)}\t{triads.largest_apart(xs, ys)}\t{vl(triads.voices(xs, ys))}\t"
                                 f"{len(triads.pairings(xs, ys))}")
    return {
        "shapeRows": shape_rows, "shapeAll": shape_all, "shapeMirror": shape_mirror, "built": py_built,
        "sevenths": sevenths, "shapeChange": py_change, "shapeChanges": shape_changes, "shapeRanked": shape_ranked,
        "neighbours": neighbours, "canonical": canonical, "shapeTriads": py_triads, "modeSevenths": mode_sevenths,
        "keySevenths": key_sevenths, "keyChord": key_chord, "namesIn": names_in, "progressions": progressions, "voices": py_voices,
        "guideTones": guide_tones, "guideSteps": guide_steps, "tensionNames": tension_names, "tensions": tensions,
        "upper": upper, "bluesBars": blues_bars, "blueNotes": blue_notes, "gollin": gollin, "seventhFlips": seventh_flips,
    }


def shape_checks(report, got, want):
    """Chords of any shape: theory.js's port of hearsight/shapes.py and triads.voices, steps_apart, largest_apart against
    the Python and Shapes.lean's tables."""
    report("each shape's distances, footprint on the Tonnetz, triangles, other sides, ringed notes, mirror twin, the "
           "chords of the same notes and the triads in it on C (shapes.tones, footprint, triangles, lines, ringed, twin, "
           "same_notes, triads_in)", got["shapeRows"], want["shapeRows"])
    lean = spec_rows("shapes.tsv")
    if lean is not None:
        report("the shapes (shapes.tsv)", got["shapeRows"], ["\t".join(row) for row in lean])
    report("every chord of every shape: its names, notes, the chords of the same notes, the triads in it, the shape "
           "turned over (shapes.name, notes, same_notes, triads_in, turned)", got["shapeAll"], want["shapeAll"])
    report("each shape on every 5th root in the 12 mirrors through C, its notes and its twin's chord (shapes.mirror, "
           "mirror_chord)", got["shapeMirror"], want["shapeMirror"])
    report("every set of up to six notes holding C, named from each of its notes (shapes.built)", got["built"], want["built"])
    report("the 75 chords of four notes, each set of notes once (shapes.SEVENTHS)", [got["sevenths"]], want["sevenths"])
    report("the notes kept, the half steps and the voice that moves most between the 5,625 pairs of chords of four notes "
           "(shapes.change, triads.steps_apart, largest_apart)", got["shapeChange"], want["shapeChange"])
    lean = spec_rows("shapechange.tsv")
    if lean is not None:
        report("changing a chord of four notes (shapechange.tsv)", got["shapeChange"], ["\t".join(row) for row in lean])
    report("the 74 others seen from each chord of four notes, with the voices that move (shapes.changes, triads.voices)",
           got["shapeChanges"], want["shapeChanges"])
    report("the 74 others grouped nearest first under each measure (shapes.ranked)", got["shapeRanked"], want["shapeRanked"])
    report("the chords one and two half steps away, one voice each (shapes.neighbours)", got["neighbours"], want["neighbours"])
    report("the chord of four notes holding each four-note chord's notes (shapes.canonical)", got["canonical"], want["canonical"])
    report("the notes added to each triad that make a chord of four notes, and its flips' unions (shapes.added, "
           "flip_union)", got["shapeTriads"], want["shapeTriads"])
    lean = spec_rows("shapetriads.tsv")
    if lean is not None:
        report("triads inside sevenths (shapetriads.tsv)", [
            "\t".join([g.split("\t")[0], *(u.split("=")[1] for u in g.split("\t")[1:])]) for g in got["shapeTriads"]],
            ["\t".join(row[2:]) for row in lean])
    report("the sevenths of the 7 modes (shapes.sevenths)", got["modeSevenths"], want["modeSevenths"])
    lean = spec_rows("modesevenths.tsv")
    if lean is not None:
        report("the sevenths of the modes (modesevenths.tsv)", got["modeSevenths"], [row[1] for row in lean])
    report("the sevenths of the 7 modes on the 12 home notes, their numerals and borrowing (shapes.key_sevenths)",
           got["keySevenths"], want["keySevenths"])
    report("the 75 chords of four notes read in the 7 modes on C, D and F♯: numeral and borrowing (shapes.key_chord, "
           "modes.borrowing_notes)", got["keyChord"], want["keyChord"])
    report("each quality on the 12 roots in the 7 modes on C, D♭, E, F♯ and A: the 12 notes as the chord writes them "
           "(shapes.names_in, moves.chord_names)", got["namesIn"], want["namesIn"])
    report("the progressions and forms of the Jazz tab on the 12 home notes, each move's notes kept, half steps and voices "
           "(shapes.progression, steps)", got["progressions"], want["progressions"])
    report("every chord's guide tones, its third and seventh (shapes.guide_tones)", got["guideTones"], want["guideTones"])
    report("the guide tones' voices through the Jazz tab's progressions on the 12 home notes (shapes.guide_steps)",
           got["guideSteps"], want["guideSteps"])
    report("the names of the tensions above a root (shapes.TENSION_NAMES)", [got["tensionNames"]], want["tensionNames"])
    report("every chord's tensions and avoid notes in the 7 modes on C, D and F♯ (shapes.key_tensions)", got["tensions"],
           want["tensions"])
    report("the nine upper structures over the dominant seventh on the 12 roots (shapes.upper_structures)", got["upper"],
           want["upper"])
    report("the Blues tab's twelve-bar forms on the 12 home notes (shapes.blues_bars)", got["bluesBars"], want["bluesBars"])
    report("both blues scales on C, D and F♯ over every chord, each note's name and role (shapes.blue_notes)", got["blueNotes"],
           want["blueNotes"])
    report("Gollin's lattice: the note and the two tetrahedra at 64 points from the 12 notes (shapes.gollin_note, gollin_chord)",
           got["gollin"], want["gollin"])
    report("the 7 and ø7 sharing three, then two notes with every chord (shapes.seventh_flips)", got["seventhFlips"],
           want["seventhFlips"])
    report("from each three- and four-note shape on C to every shape on every 5th root: the half steps, the voice that "
           "moves most, the voices and the pairings (triads.steps_apart, largest_apart, voices, pairings)", got["voices"], want["voices"])


# The clocks whose one-octave regions are listed whole: the Tonnetz layout's steps on 12 notes, steps 2 and 1 on 7
REGION_LISTS = [[list(pads.STEPS["tonnetz"]), "thirds", 12], [list(pads.STEPS["tonnetz"]), "pads", 12],
                [[2, 1], "thirds", 7], [[2, 1], "pads", 7]]
listed_regions = functools.cache(regions.regions)  # the 3,487 take 2 s: listed once for the cases and the check
# The clocks and steps whose periods' basis is compared (regions.period_basis): the three layouts on 12 notes, 7, 19
# and 24 notes, steps that reach a third of the notes, one note
REGION_BASES = [[[4, -3], 12], [[4, 3], 12], [[7, 4], 12], [[2, 1], 7], [[5, 3], 19], [[8, 6], 24], [[2, 4], 6], [[0, 1], 3],
                [[1, 0], 1], [[-5, 7], 12]]


def regions_sent():
    """The inputs of the regions' comparisons: the clocks listed whole (REGION_LISTS); every 97th region on 12 notes and
    every 5th on 7, the block among them, each with its first placement on the device's pads (none on 7 notes) and a
    copy moved off the corner; sets that are not regions (a repeated note, two pieces, too few pads, none) beside two
    that are."""
    sent = []
    for steps, touching, n in REGION_LISTS:
        found = listed_regions(tuple(steps), touching, n)
        for cells in [*found[:: 97 if n == 12 else 5], *([regions.BLOCK] if n == 12 else [])]:
            placed = regions.placements(cells, regions.SEEN)[:1] if n == 12 else []
            sent.append([sorted(cells), sorted(placed[0]) if placed else None, steps, touching, n,
                         sorted((a - 5, b + 3) for a, b in cells)])
    tonnetz, block = list(pads.STEPS["tonnetz"]), sorted(regions.BLOCK)
    repeated = block[:-1] + [(3, 0)]  # the block's corner 2,3 (B from C) given for 3,0, a C again beside 2,0
    apart = block[:-1] + [(5, 3)]  # the same B, on a pad that touches none: every note once, two pieces
    others = [[c, tonnetz, t, 12] for c in (block, repeated, apart, block[:-1], block[:1], []) for t in ("thirds", "pads")]
    row = [(a, 0) for a in range(7)]  # on 7 notes with steps 2 and 1, seven pads in a row hold every note
    others += [[row, [2, 1], "thirds", 7], [row[:6] + [(8, 0)], [2, 1], "pads", 7], [row[:6] + [(0, 1)], [2, 1], "pads", 7]]
    spec = [[[[int(x) for x in p.split(",")] for p in row[5].split()], [int(row[2]), int(row[3])], row[4], int(row[1])]
            for row in spec_rows("octaveregions.tsv") or [] if row[0] == "region"]
    return {"lists": REGION_LISTS, "regions": sent, "others": [[[list(p) for p in c], *rest] for c, *rest in others],
            "spec": spec, "bases": REGION_BASES}


def _want_regions(sent):
    """Python expected outputs for region_checks, computed in a worker process."""
    pads_text = lambda cells: " ".join(f"{a},{b}" for a, b in sorted(cells))  # noqa: E731
    swaps_text = lambda found: " ".join(f"{p[0]},{p[1]}>{q[0]},{q[1]}" for p, q in found)  # noqa: E731
    touch = json.dumps({t: [list(p) for p in ps] for t, ps in regions.TOUCH.items()}, separators=(",", ":"))
    counts = json.dumps({t: len(listed_regions(pads.STEPS["tonnetz"], t, 12)) for t in ("thirds", "pads")}, separators=(",", ":"))
    region_tables = [touch, pads_text(regions.BLOCK), " ".join(f"{a},{b}" for a, b in map(pads.turn, pads.WINDOW)), counts]
    listed_lists = [[pads_text(c) for c in listed_regions(tuple(steps), touching, n)] for steps, touching, n in sent["lists"]]
    want_rows = []
    for cells, placed, steps, touching, n, moved in sent["regions"]:
        steps_t, cells_t = tuple(steps), [tuple(p) for p in cells]
        found = regions.swaps(cells_t, steps_t, touching, n)
        want_rows.append("\t".join(map(str, [
            str(regions.is_region(cells_t, steps_t, touching, n)).lower(),
            str(regions.is_region(cells_t, pads.STEPS["exquis"], touching, n)).lower(),
            str(regions.connected(cells_t, touching)).lower(), swaps_text(found),
            " | ".join(pads_text(regions.swap(cells_t, p, q)) for p, q in found), regions.width(cells_t, touching),
            " ".join(f"{a},{b}:{str(up).lower()}:{a},{b} {a + 1},{b - 1} {a + 1 if up else a},{b if up else b - 1}"
                     for (a, b), up in regions.triangles(cells_t)),
            pads_text(regions.at_corner(map(tuple, moved))), pads_text(regions.at_corner(map(tuple, moved))),
            ",".join(str(regions.note_at(steps_t, tuple(p), n)) for p in moved),
            swaps_text(regions.swaps([tuple(p) for p in placed], steps_t, touching, n, regions.SEEN)) if placed else "-"])))
    others = sent["others"]
    want_not = [f"{str(regions.is_region([tuple(p) for p in c], tuple(s), t, n)).lower()}\t"
                f"{str(regions.connected([tuple(p) for p in c], t)).lower()}" for c, s, t, n in others]
    patch = lambda cells: [(a - 5 + len(cells) % 3, b - 5) for a in range(11) for b in range(11)]  # noqa: E731

    def copies(cells, steps, n):
        cells_t = [tuple(p) for p in cells]
        out = []
        for p in patch(cells_t):
            try:
                out.append("{},{}".format(*regions.copy_of(cells_t, tuple(steps), p, n)))
            except ValueError:
                out.append("-")
        return " ".join(out)
    sets = [(c, s, n) for c, _, s, _, n, _ in sent["regions"]] + [(c, s, n) for c, s, _, n in others]
    want_copies = [copies(*x) for x in sets]
    want_bases = [" ".join(f"{a},{b}" for a, b in regions.period_basis(tuple(s), n)) for s, n in sent["bases"]]
    return {
        "regionTables": region_tables, "listedLists": listed_lists, "regionRows": want_rows,
        "notRegions": want_not, "regionCopies": want_copies, "periodBases": want_bases,
    }


def region_checks(report, got, sent, want):
    """The one-octave regions: theory.js's port of hearsight/regions.py against the Python, on the cases sent."""
    pads_text = lambda cells: " ".join(f"{a},{b}" for a, b in sorted(cells))  # noqa: E731
    report("the touching pads, the block, the device's pads as seen, in the order of pads.WINDOW turned, and the counts "
           "on 12 notes (regions.TOUCH, BLOCK, SEEN; REGION_COUNTS: the lengths of regions.regions)", got["regionTables"],
           want["regionTables"])
    for (steps, touching, n), listed, expected in zip(sent["lists"], got["regionLists"], want["listedLists"], strict=True):
        report(f"every one-octave region with steps {steps} on {n} notes, touching by {touching} (regions.regions)",
               listed, expected)
    report(f"on {len(want['regionRows'])} regions: isRegion (in both layouts), padsConnected, regionSwaps, regionSwap after each, "
           "regionWidth, padTriangles, atCorner and shapeKey of a moved copy, noteAt, regionSwaps on the device's pads "
           "after placing (regions.is_region, connected, swaps, swap, width, triangles, at_corner, note_at, placements)",
           got["regionRows"], want["regionRows"], lambda i: f"{sent['regions'][i][3]}, {pads_text(sent['regions'][i][0])}")
    others = sent["others"]
    report("the block and a row of 7, and sets that are not regions: a repeated note, two pieces, too few pads, none "
           "(regions.is_region, connected)", got["notRegions"], want["notRegions"],
           lambda i: pads_text(others[i][0]))
    sets = [(c, s, n) for c, _, s, _, n, _ in sent["regions"]] + [(c, s, n) for c, s, _, n in others]
    report(f"the copy holding each of 121 pads, for {len(sets)} sets, regions or not (regions.copy_of: padCopy)",
           got["regionCopies"], want["regionCopies"], lambda i: pads_text(sets[i][0]))
    report("the periods' basis on clocks of 1 to 24 notes (regions.period_basis: periodBasis)", got["periodBases"],
           want["periodBases"], lambda i: str(sent["bases"][i]))
    lean = spec_rows("octaveregions.tsv")
    if lean is not None:
        report("every region on 12 notes (steps 4 and 3) and on 7 (2 and 1), both touchings: its swaps, width and "
               "triangles (octaveregions.tsv)", got["specRegions"], ["\t".join(row[5:]) for row in lean if row[0] == "region"])


def spec_rows(name):
    """A spec table's rows (lists of fields), or None when spec_test.py has not written it."""
    path = SPEC / name
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n").split("\t") for line in f]


def added_cases():
    """[added notes with their roles, the form they lean towards] for every scale of scales.SCALES shown in a minor
    key on the 12 tonics (scales.shown, scales.leans), and the roles alone with no form, each once."""
    cases = []
    for name in scales.SCALES:
        for t in NOTES:
            _, added = scales.shown(PitchClass(t), name, True)
            for form in {scales.leans(PitchClass(t), added), None}:
                case = [[[int(p), role] for p, role in added], form]
                if case not in cases:
                    cases.append(case)
    return cases


def shown_keys():
    """[tonic, the scale shown, the added notes] for every scale of scales.SCALES on the 12 tonics, in a minor
    and a major key (scales.shown), each once."""
    keys = []
    for name in scales.SCALES:
        for t in NOTES:
            for minor in (True, False):
                scale, added = scales.shown(PitchClass(t), name, minor)
                key = [t, [int(p) for p in scale], [int(p) for p, _ in added]]
                if key not in keys:
                    keys.append(key)
    return keys


def key_read(tonic, notes, names):
    """The key the on-screen Exquis shows for a scale read from the keyboard (theory.js keyOfScale, a rule of the page
    with no Python function of its own): the tonic among the notes, upward from it; a mode's key as `key` gives it;
    another scale of scales.SCALES spelled as the minor or the major key on its tonic (by its third) and named; a set
    with no name the same, its degrees as its name."""
    steps = sorted({between(tonic, p) for p in notes} | {0})
    name = scales.named(tonic, notes)
    spelling = name if name in modes.BRIGHTNESS else "minor" if 3 in steps and 4 not in steps else "major"
    spelled = names[spelling][tonic]
    label = f"{spelled[tonic]} {name}" if name else f"{spelled[tonic]} ({' '.join(theory.DEGREES[d] for d in steps)})"
    return {"tonic": int(tonic), "scale": [int(up(tonic, d)) for d in steps], "names": spelled, "label": label}


def all_scales():
    """The 4096 sets of notes, each ascending, by bit pattern (the empty set first)."""
    return [[n for n in NOTES if mask >> n & 1] for mask in range(1 << len(NOTES))]


def mode_pool(home, mode):
    """The chords of the readings compared: the mode's seven and three from outside most modes."""
    return list(modes.chords_on(home, mode)) + [(up(home, 10), "maj"), (up(home, 8), "maj"), (up(home, 5), "min")]


def reading_text(r):
    text = lambda x: "none" if x is None else str(x).lower()  # noqa: E731
    if r is None:
        return "no shape\t\t\t\t\t\t"
    return "\t".join([",".join(map(str, r["rests"])), text(r["rests_in_mode"]), text(r["home"]), text(r["way_home"]),
                      str(r["outside"]), ",".join(str(modes.BRIGHTNESS.index(m)) for m in r["fits"]), text(r["pinned"])])


def chord_text(c):
    return f"{c.root}:{c.quality}:{'-' if c.bass is None else c.bass}"


def chart_text(chart):
    return " ".join(map(chord_text, chart))


def options_text(found):
    return "; ".join(f"{o.rule}@{o.at}:{chart_text(o.gives)}" for o in found)


def as_data(chart):
    return [[int(c.root), c.quality, None if c.bass is None else int(c.bass)] for c in chart]


def from_minor_home(chart):
    """A minor form's chords (up from the minor home) written up from the major home."""
    home = chord_moves.MINOR_HOME
    return [chord_moves.Chord(up(home, c.root), c.quality, None if c.bass is None else up(home, c.bass)) for c in chart]


def variation_cases():
    """The charts the port of variations.py is compared on, with the key and the loop: the catalogue's moves at the
    three levels (a major key) and the minor forms (a minor key), each as a line and as a loop; the made-up
    progressions (a major key, both); the guide's starts (as they are flagged); 2,000 charts drawn (seed 61) from the
    catalogue's chords, the minor forms', the progressions' and chords of every quality on every root, some over one
    of their notes, each in a major key as a line and a minor key as a loop."""
    cm = chord_moves
    levels = cm.LEVELS
    cases = [(list(m.at(lv)), False, loop) for m in cm.CATALOGUE for lv in levels for loop in (False, True)]
    cases += [(from_minor_home(m.at(lv)), True, loop) for m in cm.MINOR_FORMS for lv in levels for loop in (False, True)]
    cases += [(list(p.chords), False, loop) for p in cm.PROGRESSIONS for loop in (False, True)]
    cases += [(list(st.at(lv)), st.minor, st.loop) for st in variations.STARTS for lv in levels]
    rng = random.Random(61)
    pool = [c for m in cm.CATALOGUE for lv in levels for c in m.at(lv)]
    pool += [c for m in cm.MINOR_FORMS for lv in levels for c in from_minor_home(m.at(lv))]
    pool += [c for p in cm.PROGRESSIONS for c in p.chords]
    every = [cm.Chord(Interval(r), q) for r in NOTES for q in every_quality()]
    for _ in range(2000):
        chart = [rng.choice(pool if rng.random() < 0.6 else every) for _ in range(rng.randint(1, 6))]
        if rng.random() < 0.2:
            i = rng.randrange(len(chart))
            c = chart[i]
            chart[i] = cm.Chord(c.root, c.quality, up(c.root, rng.choice(cm.tones(c.quality))))
        cases += [(chart, False, False), (chart, True, True)]
    return cases


def variation_chains():
    """Chains of four steps in a row from each start of the guide at the three levels, in each of the 12 keys: the
    option of each step picked by a seeded index (seed 67), the same in every key. Each: (key, start chart, minor, loop,
    picks)."""
    rng = random.Random(67)
    chains = []
    for st in variations.STARTS:
        for lv in chord_moves.LEVELS:
            picks = [rng.randrange(1000) for _ in range(4)]
            chains += [(k, list(st.at(lv)), st.minor, st.loop, picks) for k in NOTES]
    return chains


def chain_steps(key, chart, minor, loop, picks, reached=None):
    """What the Python gives on a chain: at each step the options and their words in the key, then the step taken;
    each chart the steps give is added to `reached` when it is given."""
    home = chord_moves.KEYS[key]
    out, now, named = [], list(chart), set()
    for k in picks:
        found = variations.options(now, minor, loop)
        out.append([options_text(found), " | ".join(variations.words(home, now, o, minor, loop) for o in found)])
        named |= {c for o in found for c in [*now, *o.gives]}
        now = list(variations.apply(now, found[k % len(found)]).chart)
        if reached is not None:
            reached.append(now)
    return out, named


class Report:
    def __init__(self, verbose):
        self.verbose, self.failed, self.lines = verbose, 0, []

    def __call__(self, name, got, want, where=None):
        """One comparison: lists of the same length, item by item (`where` names each item)."""
        diffs = [i for i in range(max(len(got), len(want))) if i >= len(got) or i >= len(want) or got[i] != want[i]]
        ok = not diffs
        self.failed += not ok
        print(f"{'' if ok else 'FAIL '}{name}: {len(want) - len(diffs)}/{len(want)} as expected")
        for i in diffs[: None if self.verbose else SHOWN]:
            label = where(i) if where and i < len(want) else i
            print(f"     {label}: theory.js {got[i] if i < len(got) else 'nothing'!r}, expected {want[i] if i < len(want) else 'nothing'!r}")


def spec_chart(text):
    """A chart as the spec's variation tables write it (root:quality:bass, `-` for no bass), as data for the port."""
    out = []
    for c in text.split(" "):
        root, quality, bass = c.split(":")
        out.append([int(root), quality, None if bass == "-" else int(bass)])
    return out


# The port's options (and the chart each gives) on the charts sent: {path, rows: [[chart, minor, loop]], applied}
OPTIONS_DRIVER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { path, rows, applied } = JSON.parse(input);
  const T = require(path);
  const chordText = (c) => c[0] + ":" + c[1] + ":" + (c[2] === null ? "-" : c[2]);
  const optionsText = (os) => os.map((o) => `${o.rule}@${o.at}:${o.gives.map(chordText).join(" ")}`).join("; ");
  process.stdout.write(JSON.stringify(rows.map(([chart, minor, loop]) => {
    const os = T.variationOptions(chart, minor, loop);
    if (!applied) return optionsText(os);
    return [optionsText(os), os.map((o) => { const v = T.variationApply(chart, o);
      return v.chart.map(chordText).join(" ") + "/" + v.changed.join(","); }).join(" | ")];
  })));
});
"""


def js_options(node, rows, applied=False):
    done = subprocess.run([node, "-e", OPTIONS_DRIVER], input=json.dumps({"path": str(THEORY), "rows": rows, "applied": applied},
                          ensure_ascii=False), capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        print(f"FAIL the port of variations.py in Node (code {done.returncode}): {done.stderr.strip()[-800:]}")
        return []
    return json.loads(done.stdout)


# The port of the applied chords (moves.py) on the charts sent: {path, rows: [[chart, loop, minor]], words: [{chart,
# loop, minor, names}], kinds}: for each row the one pass, the reading across (kind:to, `-` for none), the chords left
# and the held chords merged (first-end); for each words case, the words, the marks and the line of the chords left
# with each chord named by `names` (moves.spelled in a key); for each kind its words and mark, without and with chords
# between
APPLIED_DRIVER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { path, rows, words, kinds } = JSON.parse(input);
  const T = require(path);
  const chordText = (c) => c[0] + ":" + c[1] + ":" + (c[2] === null ? "-" : c[2]);
  const text = (found) => found.map((a) => (a === null ? "-" : a.kind + ":" + a.to)).join(",");
  process.stdout.write(JSON.stringify({
    rows: rows.map(([chart, loop, minor]) => { const across = T.appliedAcross(chart, loop, minor);
      return [text(T.appliedByChord(chart, loop, minor)), text(across), T.leftChords(across).join(","),
        T.merge(chart).map(([a, b]) => a + "-" + b).join(",")]; }),
    words: words.map(({ chart, loop, minor, names }) => { const name = (c) => names[chordText(c)];
      return [T.chordAppliedWords(name, chart, loop, minor), T.chordAppliedWords(name, chart, loop, minor, true),
        T.chordLeftWords(name, chart, loop, minor)]; }),
    kinds: kinds.map(([kind, target, over]) => [T.appliedWords(kind, target, over), T.appliedMark(kind, target, over)]),
    between: [1, 2, 3, 5].flatMap((n) => [...Array(n).keys()].flatMap((i) => [...Array(n).keys()].map((to) => T.chordsBetween(i, to, n).join(",")))),
  }));
});
"""


def applied_text(found):
    return ",".join("-" if a is None else f"{a.kind}:{a.to}" for a in found)


def applied_drawn(rng, count):
    """Charts drawn to hold applied chords (seed given): from a last chord of any quality on any root, chords put in
    front of the first one by one: its V7, V triad or sus, the tritone substitute, the backdoor dominant, its ii (m7 or
    ø7), the diminished chord a half step under it, F/G or Dm7/G over its fifth, the same chord again (held), or any
    chord (which may break a chain)."""
    cm = chord_moves
    every = [cm.Chord(Interval(r), q) for r in NOTES for q in every_quality()]
    out = []
    for _ in range(count):
        chart = [rng.choice(every)]
        for _ in range(rng.randint(1, 6)):
            r = chart[0].root
            five = up(r, cm.FIFTH)
            chart.insert(0, rng.choice([
                cm.Chord(five, rng.choice(["7", "9", "7♭9", "13"])), cm.Chord(five, rng.choice(["", "6", "maj7", "7sus4", "sus4"])),
                cm.Chord(up(r, cm.HALF_STEPS[0]), "7"), cm.Chord(up(r, Interval(10)), "7"),
                cm.Chord(up(r, cm.WHOLE_STEP), rng.choice(["m7", "m7♭5", "m", "dim"])),
                cm.Chord(up(r, cm.HALF_STEPS[1]), rng.choice(["dim", "dim7"])),
                cm.Chord(up(five, Interval(10)), rng.choice(["", "maj7"]), five), cm.Chord(up(five, Interval(7)), "m7", five),
                chart[0], rng.choice(every)]))
        out.append(chart)
    return out


# Charts written by hand for the rules one at a time (in C): held chords, the reading rules 2 and 3, a plain triad
# outside the key or V going to I, each kind, a chord read across, the minor home before IV
APPLIED_BY_HAND = ("C C/E F", "C7 C7 F C7/E F", "F/G C", "Dm7/G C", "Dm/G C", "Dm7♭5/G Cm", "E° Fm", "E°7 E° Fm",
                   "E° E°7 Fm", "C♯° Dm", "E° Dm", "D G C", "G C", "G Cmaj7", "G Am", "A Dm", "D7 G", "D♭7 C", "B♭7 C",
                   "G7 Am", "Dm7 D♭7 Cmaj7", "Dm7 G7", "Dm7♭5 G7 Cm", "Dm7 G Cmaj7", "Dm Gsus4 C", "Am7 D7 G",
                   "D7 Dm7 G7 Cmaj7", "G7 Dm7 G7 C", "D7 Am G7 C", "D♭7 Dm7 G7 C", "A7 Dm7 G7 Cmaj7 A7",
                   "Cmaj7 Am7 D7 Gm7 C7 Fmaj7", "Cmaj7 Fmaj7", "C G/B Am")


def applied_cases(var_cases, chains):
    """The charts the port of the applied chords is compared on, each once: those written by hand (APPLIED_BY_HAND),
    those the variations are compared on (the catalogue's moves and the minor forms at three levels, the progressions,
    the guide's starts, 2,000 drawn), the charts the chains of steps reach, and 2,000 drawn to hold applied chords (seed
    71)."""
    hand = [[chord_moves.Chord(c[0], c[1], c[2]) for c in variations.typed_chart(t, PitchClass(0))[0]] for t in APPLIED_BY_HAND]
    seen, out = set(), []
    for chart in hand + [c for c, _, _ in var_cases] + chains + applied_drawn(random.Random(71), 2000):
        key = chart_text(chart)
        if key not in seen:
            seen.add(key)
            out.append(list(chart))
    return out


def applied_words_want(k, chart, loop, minor):
    """The words, the marks and the line of the chords left of a chart (up from the major home) in key k: with the key
    major moves.chord_applied_words and chord_left_words; told minor, the same words built from moves.applied_across
    with `minor` (the Python's words take a major key only)."""
    cm = chord_moves
    name = cm.KEYS[k]
    if not minor:
        return [cm.chord_applied_words(name, chart, loop), cm.chord_applied_words(name, chart, loop, short=True),
                cm.chord_left_words(name, chart, loop)]
    home = PitchClass(k)
    merged = cm._merged_chords(name, chart)
    found = cm.applied_across(cm._chart_of(chart, home), home, loop, minor)
    def named(say):
        return [None if a is None else say(a.kind, cm.spelled(name, merged[a.to]),
                                           [cm.spelled(name, merged[j]) for j in cm._between(i, a.to, len(found))])
                for i, a in enumerate(found)]
    left = cm.left_chords(found)
    line = None if len(left) == len(found) else f"{cm.LEFT_WORDS}: {' '.join(cm.spelled(name, merged[i]) for i in left)}"
    return [named(cm.applied_words), named(cm.applied_mark), line]


def chart_of_tones(text, by_tones):
    """A chart as the spec's applied tables write it (root:intervals:bass, up from the home) as data, each set of
    intervals named by the quality of TABLES.qualities that has them."""
    out = []
    for c in text.split():
        root, tones, bass = c.split(":")
        out.append([int(root), by_tones[frozenset(int(x) for x in tones.split(","))], int(bass)])
    return out


# The port of waiting.py on the cases sent: {path, pairs: [[y, x, key, clock, pop]], piles: [[chords, key, clock, pop]],
# loops: [[loop, clock, pop]], names: [place], twelve: [semitones]}
WAITING_DRIVER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { path, pairs, piles, loops, names, twelve, nexts, spelled, qualities, pitches } = JSON.parse(input);
  const T = require(path);
  const ch = (c) => ({ place: c[0], family: c[1], seventh: c[2] }), ky = (k) => ({ tonic: k[0], mode: k[1] });
  const txt = (p) => p.map((c) => c.place + c.family + c.seventh).join(" ");
  const climbText = (c) => (c ? [c.note, c.root, +c.outside, +c.home].join(",") : "-");
  process.stdout.write(JSON.stringify({
    pairs: pairs.map(([y, x, k, cl, pop]) => [T.waitDep(ch(y), ch(x), ky(k), cl, pop) ?? "-", T.waitEnding(ch(y), ch(x), ky(k), cl) ?? "-", climbText(T.waitClimb(ch(y), ch(x), ky(k), cl))]),
    piles: piles.map(([cs, k, cl, pop]) => T.waitPile(cs.map(ch), ky(k), cl, pop).map((p) => txt(p) + "/" + T.waitCount(p, ky(k), cl)).join(" | ")),
    loops: loops.map(([lp, cl, pop]) => { const [k, sc] = T.waitHome(lp.map(ch), cl, pop, 0);
      return [k.tonic + " " + k.mode + " " + sc, T.waitRing(lp.map(ch), k, cl, pop).map((w) => w ?? "-").join(",")]; }),
    names: names.map(T.placeName), twelve: twelve.map(T.placeOf), spelled: spelled.map(T.placeOfName), degrees: names.map(T.placeDegree),
    qualities: qualities.map(([r, ts]) => { const c = T.waitChordOf(r, ts); return c ? txt([c]) + ">" + T.waitQuality(c) : "-"; }),
    pitches: pitches.map(([p, cl]) => T.clockSemitones(p, cl).toFixed(9)),
    nexts: nexts.map(([cs, k, cl, pop]) => { const p = T.waitPile(cs.map(ch), ky(k), cl, pop).at(-1), got = T.nextChords(p, ky(k), cl, pop);
      return [txt(T.waitCandidates(ky(k), cl)), ...["resolve", "prolong", "tension", "home"].map((g) => got[g].map((it) => txt(it.chords) + "/" + it.why + "/" + it.waits).join(" | "))]; }),
  }));
});
"""


def climb_text(c: waiting.Climb | None) -> str:
    return "-" if c is None else f"{c.note},{c.root},{int(c.outside)},{int(c.home)}"


def check_waiting(node, report):
    """waiting.py and its port in theory.js on drawn chords, progressions and loops, on 12, 19 and 31 notes."""
    w = waiting
    rng = random.Random(7)
    kinds = [("maj", ""), ("maj", "7"), ("maj", "maj7"), ("min", ""), ("min", "m7"), ("dim", ""), ("dim", "ø7"), ("dim", "°7")]
    draw = lambda: (rng.randint(-7, 7), *rng.choice(kinds))  # noqa: E731
    keys = [(0, m) for m in w.MODES] + [(-3, "major"), (3, "minor"), (6, "dorian")]
    clocks = [[c.n, c.g] for c in w.CLOCKS.values()]
    C = lambda t: w.Chord(t[0], t[1], t[2])  # noqa: E731
    K = lambda k: w.Key(k[0], k[1])  # noqa: E731
    Cl = lambda c: w.Clock(c[0], c[1])  # noqa: E731
    pairs = [[draw(), draw(), rng.choice(keys), cl, pop] for cl in clocks for pop in (False, True) for _ in range(1500)]
    piles = [[[draw() for _ in range(rng.randint(1, 10))], rng.choice(keys), cl, rng.random() < 0.5] for cl in clocks for _ in range(300)]
    loops = [[[draw() for _ in range(rng.randint(2, 6))], cl, rng.random() < 0.5] for cl in clocks for _ in range(60)]
    names, twelve = list(range(-21, 22)), list(range(12))
    spelled = [w.name(p) for p in names]
    qualities = [[r, [int(i) for i in chord_moves.tones(q)]] for q in every_quality() for r in ("C", "F♯", "B♭", "E", "D♭", "G", "A♯", "C♭", "E♯")]
    pitches = [[p, cl] for p in range(-20, 21) for cl in clocks]
    nexts = [[[draw() for _ in range(rng.randint(1, 5))], rng.choice(keys), cl, rng.random() < 0.5] for cl in clocks for _ in range(40)]
    done = subprocess.run([node, "-e", WAITING_DRIVER], input=json.dumps({"path": str(THEORY), "pairs": pairs, "piles": piles,
                          "loops": loops, "names": names, "twelve": twelve,
                          "nexts": nexts, "spelled": spelled, "qualities": qualities, "pitches": pitches}, ensure_ascii=False),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        print(f"FAIL the port of waiting.py in Node (code {done.returncode}): {done.stderr.strip()[-800:]}")
        report.failed += 1
        return
    got = json.loads(done.stdout)
    txt = lambda p: " ".join(f"{c.place}{c.family}{c.seventh}" for c in p)  # noqa: E731
    report("waitDep, waitEnding and waitClimb on 9,000 drawn pairs of chords, keys in six modes, on 12, 19 and 31 notes (waiting.dep, ending, climb)",
           got["pairs"], [[w.dep(C(y), C(x), K(k), Cl(cl), pop) or "-", w.ending(C(y), C(x), K(k), Cl(cl)) or "-",
                   climb_text(w.climb(C(y), C(x), K(k), Cl(cl)))]
                          for y, x, k, cl, pop in pairs])
    report("waitPile and waitCount on 900 drawn progressions (waiting.pile, waiting)", got["piles"],
           [" | ".join(f"{txt(p)}/{w.waiting(p, K(k), Cl(cl))}" for p in w.pile([C(c) for c in cs], K(k), Cl(cl), pop))
            for cs, k, cl, pop in piles])
    want_loops = []
    for lp, cl, pop in loops:
        k, sc = w.home([C(c) for c in lp], Cl(cl), pop, 0)
        want_loops.append([f"{k.tonic} {k.mode} {sc:g}", ",".join(r or "-" for r in w.ring([C(c) for c in lp], k, Cl(cl), pop))])
    report("waitHome and waitRing on 180 drawn loops (waiting.home, ring)",
           got["loops"], want_loops)
    report("placeName, placeOf, placeOfName and placeDegree (waiting.name, place_of, place_of_name, degree)", [got["names"], got["twelve"], got["spelled"], got["degrees"]],
           [[w.name(p) for p in names], [w.place_of(s) for s in twelve], names, [w.degree(p) for p in names]])
    report("waitChordOf and waitQuality on every quality of the tables on 9 roots (waiting.chord_of, QUALITY)", got["qualities"],
           [(lambda c: f"{txt([c])}>{w.QUALITY[(c.family, c.seventh)]}" if c else "-")(w.chord_of(r, ts)) for r, ts in qualities])
    report("clockSemitones (waiting.semitones)", got["pitches"], [f"{w.semitones(p, Cl(cl)):.9f}" for p, cl in pitches])
    want_next = []
    for cs, k, cl, pop in nexts:
        p = w.pile([C(c) for c in cs], K(k), Cl(cl), pop)[-1]
        nx = w.next_chords(p, K(k), Cl(cl), pop)
        want_next.append([txt(w.candidates(K(k), Cl(cl)))] + [" | ".join(f"{txt(ch)}/{why}/{n}" for ch, why, n in nx[g])
                                                              for g in ("resolve", "prolong", "tension", "home")])
    report("waitCandidates and nextChords (resolve, prolong, tension, wayHome) after 120 drawn progressions (waiting.candidates, next_chords)",
           got["nexts"], want_next)


# The port of harmony_tree.py on the cases sent: {path, cases: [[chords (null: unread), beats, bar, key, clock, pop, costs]]}
TREE_DRIVER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { path, cases } = JSON.parse(input);
  const T = require(path);
  const ch = (c) => (c ? { place: c[0], family: c[1], seventh: c[2] } : null);
  process.stdout.write(JSON.stringify(cases.map(([cs, beats, bar, k, cl, pop, costs]) => {
    const strong = T.treeStrengths(beats, bar), names = cs.map((c, i) => "c" + i);
    const ts = T.harmonyTrees(cs.map(ch), strong, { tonic: k[0], mode: k[1] }, cl, pop, costs ?? undefined);
    return [strong.join(","), ...ts.map((t) => T.treeText(t, names) + " " + t.cost.toFixed(9) + " "
      + T.treeParts(t).map((p) => p.why ?? "-").join(","))];
  })));
});
"""


def check_tree(node, report):
    """harmony_tree.py and its port in theory.js on drawn sequences (some chords unread), lengths and costs, on 12,
    19 and 31 notes."""
    w, ht = waiting, harmony_tree
    rng = random.Random(11)
    kinds = [("maj", ""), ("maj", "7"), ("maj", "maj7"), ("min", ""), ("min", "m7"), ("dim", ""), ("dim", "ø7"), ("dim", "°7")]
    draw = lambda: None if rng.random() < 0.08 else (rng.randint(-7, 7), *rng.choice(kinds))  # noqa: E731
    keys = [(0, m) for m in w.MODES] + [(-3, "major"), (3, "minor")]
    clocks = [[c.n, c.g] for c in w.CLOCKS.values()]
    costs = [None, [1.0, 6.0, 0.0], [0.5, 3.0, 2.0], [1.0, 1.0, 1.0]]
    cases = [[[draw() for _ in range(rng.randint(1, 12))], [], rng.choice([3, 4]), rng.choice(keys), cl, rng.random() < 0.3,
              rng.choice(costs)] for cl in clocks for _ in range(150)]
    for c in cases:
        c[1] = [rng.choice([1, 2, 4, 8, 6]) for _ in c[0]]
    sent = [[cs, beats, bar, k, cl, pop, None if co is None else dict(zip(("rule", "unexplained", "rhythm"), co))]
            for cs, beats, bar, k, cl, pop, co in cases]
    done = subprocess.run([node, "-e", TREE_DRIVER], input=json.dumps({"path": str(THEORY), "cases": sent}, ensure_ascii=False),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        print(f"FAIL the port of harmony_tree.py in Node (code {done.returncode}): {done.stderr.strip()[-800:]}")
        report.failed += 1
        return
    want = []
    for cs, beats, bar, k, cl, pop, co in cases:
        strong = ht.strengths([Fraction(b) for b in beats], Fraction(bar))
        chords = [None if c is None else w.Chord(c[0], c[1], c[2]) for c in cs]
        names = [f"c{i}" for i in range(len(cs))]
        got = ht.trees(chords, strong, w.Key(k[0], k[1]), w.Clock(cl[0], cl[1]), pop, ht.Costs() if co is None else ht.Costs(*co))
        want.append([",".join(map(str, strong))] + [f"{t.text(names)} {t.cost:.9f} " + ",".join(p.why or "-" for p in t.parts())
                                                    for t in got])
    report("treeStrengths and harmonyTrees (the 3 cheapest, their costs and rules) on 450 drawn sequences, on 12, 19 and 31 "
           "notes (harmony_tree.strengths, trees)", json.loads(done.stdout), want)


def check_applied(node, report, var_cases, chain_charts):
    """The port of the applied chords against moves.py and the spec's tables (applied.tsv, appliedcharts.tsv,
    appliedminor.tsv, across.tsv)."""
    cm = chord_moves
    charts = applied_cases(var_cases, chain_charts)
    settings = [(loop, minor) for minor in (False, True) for loop in (False, True)]
    rows = [[as_data(c), loop, minor] for c in charts for loop, minor in settings]
    words = []
    for i, c in enumerate(charts):
        k = i % len(NOTES)
        loop, minor = settings[i % len(settings)]
        words.append((k, c, loop, minor))
    kinds = [[kind, target, over] for kind in cm.APPLIED_KINDS for target in ("F", "C7", "B♭m7♭5")
             for over in ([], ["Dm7"], ["Dm7", "G7"])]
    # the spec's tables, each row as a chart up from the home
    by_tones = {frozenset(int(i) for i in cm.tones(q)): q for q in every_quality()}
    spec = {}
    lean = spec_rows("applied.tsv")
    if lean is not None:
        spec["applied.tsv"] = (lean, [[[[int(ra), qa, (int(ra) + int(ba)) % 12],
                                    [(int(ra) + int(d)) % 12, qb, (int(ra) + int(d) + int(bb)) % 12]], loop, False]
                                  for qa, ra, ba, d, qb, bb, *_ in lean for loop in (False, True)])
    for name, minor in (("appliedcharts.tsv", False), ("appliedminor.tsv", True)):
        lean = spec_rows(name)
        if lean is not None:
            spec[name] = (lean, [[chart_of_tones(row[0], by_tones), loop, minor] for row in lean for loop in (False, True)])
    lean = spec_rows("across.tsv")
    if lean is not None:
        spec["across.tsv"] = (lean, [[chart_of_tones(row[0], by_tones), loop, minor] for row in lean
                                     for minor in (False, True) for loop in (False, True)])
    all_rows = rows + [r for _, rs in spec.values() for r in rs]
    request = {"path": str(THEORY), "rows": all_rows, "kinds": kinds,
               "words": [{"chart": as_data(c), "loop": loop, "minor": minor,
                          "names": {chord_text(x): cm.spelled(cm.KEYS[k], x) for x in c}} for k, c, loop, minor in words]}
    done = subprocess.run([node, "-e", APPLIED_DRIVER], input=json.dumps(request, ensure_ascii=False), capture_output=True,
                          text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        print(f"FAIL the port of the applied chords in Node (code {done.returncode}): {done.stderr.strip()[-800:]}")
        report.failed += 1
        return
    got = json.loads(done.stdout)
    want = []
    for c, loop, minor in ((c, loop, minor) for c in charts for loop, minor in settings):
        chart = cm._chart_of(c)
        across = cm.applied_across(chart, cm.HOME, loop, minor)
        spans = cm._merge([cm._seen(cm.HOME, x) for x in chart])
        want.append([applied_text(cm.applied_by_chord(chart, cm.HOME, loop, minor)), applied_text(across),
                     ",".join(map(str, cm.left_chords(across))), ",".join(f"{a}-{b}" for _, a, b in spans)])
    where = lambda i: f"{chart_text(charts[i // 4])} (loop {settings[i % 4][0]}, minor {settings[i % 4][1]})"  # noqa: E731
    report(f"the applied chords on {len(charts)} charts, each as a line and a loop, the key major and minor ({len(rows)}): "
           "the catalogue, the minor forms, the progressions, the guide's starts, 2,000 drawn for the variations, the "
           "charts the chains reach, 2,000 drawn with applied chords: the one pass, the reading across, the chords left, "
           "the held chords merged (moves.applied_by_chord, applied_across, left_chords, _merge)",
           got["rows"][:len(rows)], want, where)
    report(f"the applied chords' words, marks and line of the chords left on the same {len(words)} charts, each in one "
           "of the 12 keys, as a line or a loop, the key major or minor (moves.chord_applied_words, chord_left_words; "
           "told minor, applied_words and applied_mark on applied_across)", got["words"],
           [applied_words_want(k, c, loop, minor) for k, c, loop, minor in words],
           lambda i: f"{cm.KEYS[words[i][0]]}, {chart_text(words[i][1])} (loop {words[i][2]}, minor {words[i][3]})")
    report("each kind's words and mark, with no chord between, one and two (moves.applied_words, applied_mark)",
           got["kinds"], [[cm.applied_words(kind, t, over), cm.applied_mark(kind, t, over)] for kind, t, over in kinds])
    report("the chords between a chord and its target among 1, 2, 3 and 5 chords (moves._between)", got["between"],
           [",".join(map(str, cm._between(i, to, n))) for n in (1, 2, 3, 5) for i in range(n) for to in range(n)])
    at = len(rows)
    for name, (lean, rs) in spec.items():
        part = got["rows"][at:at + len(rs)]
        at += len(rs)
        if name == "across.tsv":
            report(f"the reading across, as a line and a loop, the key major and minor (across.tsv, {len(lean)} rows)",
                   [[part[4 * i + j][1] for j in range(4)] for i in range(len(lean))], [row[1:5] for row in lean],
                   lambda i: lean[i][0])
            continue
        # the one pass's tables write the kinds only (the target is always the next chord)
        def kinds_only(text):
            return ",".join(x.split(":")[0] for x in text.split(","))
        first = 6 if name == "applied.tsv" else 1
        report(f"the one pass{' on two chords' if name == 'applied.tsv' else ''}, as a line and a loop"
               f"{', the key minor' if 'minor' in name else ''} ({name}, {len(lean)} rows)",
               [[kinds_only(part[2 * i][0]), kinds_only(part[2 * i + 1][0])] for i in range(len(lean))],
               [row[first:first + 2] for row in lean], lambda i: " ".join(lean[i][:first]))


def _run_driver(node, script, payload, label):
    done = subprocess.run([node, "-e", script], input=json.dumps(payload, ensure_ascii=False), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    return done.returncode, done.stdout, done.stderr, label


def _want_loops_orders():
    roots = list(itertools.product(NOTES, repeat=4))
    want_shapes = []
    for four in roots:
        sh = ls.shape([(r, 1) for r in four])
        want_shapes.append("\t".join([sh["kind"], sh["name"], ",".join(sh["roles"]), ",".join(map(str, sh["anchors"])), ls.label(sh)])
                           if sh else "none\t\t\t\t")
    want_orders = [",".join(map(str, ls.pairings(list(four)))) + "\t" + "|".join(",".join(map(str, o)) for o in ls.reorderings(list(four)))
                   for four in roots]
    return roots, want_shapes, want_orders


def _want_readings(pool):
    return [reading_text(modes.reading(loop, PitchClass(h), modes.BRIGHTNESS[b])) for b, h, loop in pool]


def _want_degrees_scales(scales_, names):
    want_deg = []
    for t in (0, 7):
        for s in scales_:
            notes = [up(PitchClass(x), t) for x in s]
            tonic = PitchClass(t)
            want_deg.append("\t".join([",".join(theory.degree(up(tonic, d), tonic, notes) for d in NOTES),
                                       *(",".join(theory.numeral(up(tonic, d), TRIAD_QUALITY[k], tonic, notes) for d in NOTES) for k in KINDS)]))
    want_st = [" ".join(f"{between(PitchClass(t), r)}:{k}" for r, k in theory.scale_triads(PitchClass(t), [up(PitchClass(x), t) for x in s]))
               for t in (0, 7) for s in scales_]
    want_sn = [scales.named(PitchClass(t), [up(PitchClass(x), t) for x in s]) or "none" for t in (0, 7) for s in scales_]
    want_sym = [scales.symmetric_named(PitchClass(t), [up(PitchClass(x), t) for x in s]) or "none" for t in (0, 7) for s in scales_]
    read_on = (0, 7, 8)
    want_kr = [key_read(PitchClass(t), [up(PitchClass(x), t) for x in s], names) for t in read_on for s in scales_]
    return want_deg, want_st, want_sn, want_sym, want_kr


def _want_mixture_lines():
    index = {m: i for i, m in enumerate(modes.BRIGHTNESS)}

    def mix_row(loop, h, p):
        x = modes.mixture(loop, PitchClass(h), modes.BRIGHTNESS[p])
        return "\t".join([";".join(",".join(map(str, c)) for c in loop), str(h), str(p),
                          ";".join(",".join(str(index[m]) for m in hd) for hd in x["held"]), ",".join(map(str, x["counts"])),
                          ",".join(str(index[m]) for m in x["pure"]), str(index[x["mode"]]),
                          ",".join("-" if b is None else str(b) for b in x["borrowed"]),
                          ",".join("-" if m is None else str(index[m]) for m in x["source"])])

    def line_row(loop, h, p):
        x = modes.line_reading(loop, PitchClass(h), modes.BRIGHTNESS[p])
        ks = modes.line_place([int(between(PitchClass(h), y)) for c in loop for y in c], inside=modes.mode_window(x["mode"]))
        return "\t".join(map(str, (";".join(",".join(map(str, c)) for c in loop), h, p, x["low"],
                                   ";".join(",".join("-" if k is None else str(k) for k in c) for c in x["chords"]),
                                   x["span"][0], x["span"][1], sum(ks), len(ks), ",".join(str(index[m]) for m in x["fits"]),
                                   index[x["mode"]], ",".join(f"{k}:{by}" for k, by in x["outside"]), int(x["supermode"]),
                                   "-" if x["roots"] is None else f"{x['roots'][0]}:{x['roots'][1]}",
                                   ",".join(f"{a}:{b}" for a, b in x["forms"]))))

    all36 = [chord_notes(PitchClass(r), TRIAD_QUALITY[k]) for r in NOTES for k in ("maj", "min", "dim")]
    py_mixture = [mix_row([a, b], 0, p) for a in all36 for b in all36 for p in range(7)]
    py_mixture += [mix_row([shapes.notes(shapes.Chord(up(PitchClass(h), Interval(d)), sh)) for d, sh in cs], h, p)
                   for _, cs in modes.MIXTURE_LOOPS for h in NOTES for p in range(7)]
    py_line_reading = [line_row([a, b], 0, p) for a in all36 for b in all36 for p in range(7)]
    py_line_reading += [line_row([shapes.notes(shapes.Chord(up(PitchClass(h), Interval(d)), sh)) for d, sh in cs], h, p)
                        for _, cs in modes.MIXTURE_LOOPS for h in NOTES for p in range(7)]
    return py_mixture, py_line_reading


def _want_varied(var_cases):
    want = []
    for chart, minor, loop in var_cases:
        found = variations.options(chart, minor, loop)
        applied = " | ".join(f"{chart_text(v.chart)}/{','.join(map(str, v.changed))}"
                             for v in (variations.apply(chart, o) for o in found))
        want.append([options_text(found), applied, " | ".join(chart_text(r) for r in variations.rotations(chart))])
    return want


def _want_applied(charts, settings, words, kinds):
    cm = chord_moves
    want_rows = []
    for c in charts:
        chart = cm._chart_of(c)
        spans = cm._merge([cm._seen(cm.HOME, x) for x in chart])
        merged_str = ",".join(f"{a}-{b}" for _, a, b in spans)
        for loop, minor in settings:
            across = cm.applied_across(chart, cm.HOME, loop, minor)
            want_rows.append([applied_text(cm.applied_by_chord(chart, cm.HOME, loop, minor)), applied_text(across),
                              ",".join(map(str, cm.left_chords(across))), merged_str])
    want_words = [applied_words_want(k, c, loop, minor) for k, c, loop, minor in words]
    want_kinds = [[cm.applied_words(kind, t, over), cm.applied_mark(kind, t, over)] for kind, t, over in kinds]
    return want_rows, want_words, want_kinds


def _waiting_inputs():
    w = waiting
    rng = random.Random(7)
    kinds = [("maj", ""), ("maj", "7"), ("maj", "maj7"), ("min", ""), ("min", "m7"), ("dim", ""), ("dim", "ø7"), ("dim", "°7")]
    draw = lambda: (rng.randint(-7, 7), *rng.choice(kinds))  # noqa: E731
    keys = [(0, m) for m in w.MODES] + [(-3, "major"), (3, "minor"), (6, "dorian")]
    clocks = [[c.n, c.g] for c in w.CLOCKS.values()]
    pairs = [[draw(), draw(), rng.choice(keys), cl, pop] for cl in clocks for pop in (False, True) for _ in range(1500)]
    piles = [[[draw() for _ in range(rng.randint(1, 10))], rng.choice(keys), cl, rng.random() < 0.5] for cl in clocks for _ in range(300)]
    loops = [[[draw() for _ in range(rng.randint(2, 6))], cl, rng.random() < 0.5] for cl in clocks for _ in range(60)]
    names, twelve = list(range(-21, 22)), list(range(12))
    spelled = [w.name(p) for p in names]
    qualities = [[r, [int(i) for i in chord_moves.tones(q)]] for q in every_quality() for r in ("C", "F♯", "B♭", "E", "D♭", "G", "A♯", "C♭", "E♯")]
    pitches = [[p, cl] for p in range(-20, 21) for cl in clocks]
    nexts = [[[draw() for _ in range(rng.randint(1, 5))], rng.choice(keys), cl, rng.random() < 0.5] for cl in clocks for _ in range(40)]
    return {"pairs": pairs, "piles": piles, "loops": loops, "names": names, "twelve": twelve,
            "nexts": nexts, "spelled": spelled, "qualities": qualities, "pitches": pitches}


def _want_waiting(inp):
    w = waiting
    C = lambda t: w.Chord(t[0], t[1], t[2])  # noqa: E731
    K = lambda k: w.Key(k[0], k[1])  # noqa: E731
    Cl = lambda c: w.Clock(c[0], c[1])  # noqa: E731
    txt = lambda p: " ".join(f"{c.place}{c.family}{c.seventh}" for c in p)  # noqa: E731
    want_pairs = [[w.dep(C(y), C(x), K(k), Cl(cl), pop) or "-", w.ending(C(y), C(x), K(k), Cl(cl)) or "-",
                   climb_text(w.climb(C(y), C(x), K(k), Cl(cl)))]
                  for y, x, k, cl, pop in inp["pairs"]]
    want_piles = [" | ".join(f"{txt(p)}/{w.waiting(p, K(k), Cl(cl))}" for p in w.pile([C(c) for c in cs], K(k), Cl(cl), pop))
                  for cs, k, cl, pop in inp["piles"]]
    want_loops = []
    for lp, cl, pop in inp["loops"]:
        k, sc = w.home([C(c) for c in lp], Cl(cl), pop, 0)
        want_loops.append([f"{k.tonic} {k.mode} {sc:g}", ",".join(r or "-" for r in w.ring([C(c) for c in lp], k, Cl(cl), pop))])
    want_qualities = [(lambda c: f"{txt([c])}>{w.QUALITY[(c.family, c.seventh)]}" if c else "-")(w.chord_of(r, ts))
                      for r, ts in inp["qualities"]]
    want_pitches = [f"{w.semitones(p, Cl(cl)):.9f}" for p, cl in inp["pitches"]]
    want_next = []
    for cs, k, cl, pop in inp["nexts"]:
        p = w.pile([C(c) for c in cs], K(k), Cl(cl), pop)[-1]
        nx = w.next_chords(p, K(k), Cl(cl), pop)
        want_next.append([txt(w.candidates(K(k), Cl(cl)))] + [" | ".join(f"{txt(ch)}/{why}/{n}" for ch, why, n in nx[g])
                                                              for g in ("resolve", "prolong", "tension", "home")])
    return want_pairs, want_piles, want_loops, want_qualities, want_pitches, want_next


def _report_waiting(report, got, inp, want):
    w = waiting
    want_pairs, want_piles, want_loops, want_qualities, want_pitches, want_next = want
    names, twelve = inp["names"], inp["twelve"]
    report("waitDep, waitEnding and waitClimb on 9,000 drawn pairs of chords, keys in six modes, on 12, 19 and 31 notes (waiting.dep, ending, climb)",
           got["pairs"], want_pairs)
    report("waitPile and waitCount on 900 drawn progressions (waiting.pile, waiting)", got["piles"], want_piles)
    report("waitHome and waitRing on 180 drawn loops (waiting.home, ring)", got["loops"], want_loops)
    report("placeName, placeOf, placeOfName and placeDegree (waiting.name, place_of, place_of_name, degree)", [got["names"], got["twelve"], got["spelled"], got["degrees"]],
           [[w.name(p) for p in names], [w.place_of(s) for s in twelve], names, [w.degree(p) for p in names]])
    report("waitChordOf and waitQuality on every quality of the tables on 9 roots (waiting.chord_of, QUALITY)", got["qualities"], want_qualities)
    report("clockSemitones (waiting.semitones)", got["pitches"], want_pitches)
    report("waitCandidates and nextChords (resolve, prolong, tension, wayHome) after 120 drawn progressions (waiting.candidates, next_chords)",
           got["nexts"], want_next)


def _applied_inputs(var_cases, chain_charts):
    cm = chord_moves
    charts = applied_cases(var_cases, chain_charts)
    settings = [(loop, minor) for minor in (False, True) for loop in (False, True)]
    rows = [[as_data(c), loop, minor] for c in charts for loop, minor in settings]
    words = []
    for i, c in enumerate(charts):
        k = i % len(NOTES)
        loop, minor = settings[i % len(settings)]
        words.append((k, c, loop, minor))
    kinds = [[kind, target, over] for kind in cm.APPLIED_KINDS for target in ("F", "C7", "B♭m7♭5")
             for over in ([], ["Dm7"], ["Dm7", "G7"])]
    by_tones = {frozenset(int(i) for i in cm.tones(q)): q for q in every_quality()}
    spec = {}
    lean = spec_rows("applied.tsv")
    if lean is not None:
        spec["applied.tsv"] = (lean, [[[[int(ra), qa, (int(ra) + int(ba)) % 12],
                                    [(int(ra) + int(d)) % 12, qb, (int(ra) + int(d) + int(bb)) % 12]], loop, False]
                                  for qa, ra, ba, d, qb, bb, *_ in lean for loop in (False, True)])
    for name, minor in (("appliedcharts.tsv", False), ("appliedminor.tsv", True)):
        lean = spec_rows(name)
        if lean is not None:
            spec[name] = (lean, [[chart_of_tones(row[0], by_tones), loop, minor] for row in lean for loop in (False, True)])
    lean = spec_rows("across.tsv")
    if lean is not None:
        spec["across.tsv"] = (lean, [[chart_of_tones(row[0], by_tones), loop, minor] for row in lean
                                     for minor in (False, True) for loop in (False, True)])
    all_rows = rows + [r for _, rs in spec.values() for r in rs]
    request = {"path": str(THEORY), "rows": all_rows, "kinds": kinds,
               "words": [{"chart": as_data(c), "loop": loop, "minor": minor,
                          "names": {chord_text(x): cm.spelled(cm.KEYS[k], x) for x in c}} for k, c, loop, minor in words]}
    return charts, settings, rows, words, kinds, spec, request


def _report_applied(report, got, meta, want):
    cm = chord_moves
    charts, settings, rows, words, _, spec, _ = meta
    want_rows, want_words, want_kinds = want
    where = lambda i: f"{chart_text(charts[i // 4])} (loop {settings[i % 4][0]}, minor {settings[i % 4][1]})"  # noqa: E731
    report(f"the applied chords on {len(charts)} charts, each as a line and a loop, the key major and minor ({len(rows)}): "
           "the catalogue, the minor forms, the progressions, the guide's starts, 2,000 drawn for the variations, the "
           "charts the chains reach, 2,000 drawn with applied chords: the one pass, the reading across, the chords left, "
           "the held chords merged (moves.applied_by_chord, applied_across, left_chords, _merge)",
           got["rows"][:len(rows)], want_rows, where)
    report(f"the applied chords' words, marks and line of the chords left on the same {len(words)} charts, each in one "
           "of the 12 keys, as a line or a loop, the key major or minor (moves.chord_applied_words, chord_left_words; "
           "told minor, applied_words and applied_mark on applied_across)", got["words"], want_words,
           lambda i: f"{cm.KEYS[words[i][0]]}, {chart_text(words[i][1])} (loop {words[i][2]}, minor {words[i][3]})")
    report("each kind's words and mark, with no chord between, one and two (moves.applied_words, applied_mark)",
           got["kinds"], want_kinds)
    report("the chords between a chord and its target among 1, 2, 3 and 5 chords (moves._between)", got["between"],
           [",".join(map(str, cm._between(i, to, n))) for n in (1, 2, 3, 5) for i in range(n) for to in range(n)])
    at = len(rows)
    for name, (lean, rs) in spec.items():
        part = got["rows"][at:at + len(rs)]
        at += len(rs)
        if name == "across.tsv":
            report(f"the reading across, as a line and a loop, the key major and minor (across.tsv, {len(lean)} rows)",
                   [[part[4 * i + j][1] for j in range(4)] for i in range(len(lean))], [row[1:5] for row in lean],
                   lambda i: lean[i][0])
            continue
        def kinds_only(text):
            return ",".join(x.split(":")[0] for x in text.split(","))
        first = 6 if name == "applied.tsv" else 1
        report(f"the one pass{' on two chords' if name == 'applied.tsv' else ''}, as a line and a loop"
               f"{', the key minor' if 'minor' in name else ''} ({name}, {len(lean)} rows)",
               [[kinds_only(part[2 * i][0]), kinds_only(part[2 * i + 1][0])] for i in range(len(lean))],
               [row[first:first + 2] for row in lean], lambda i: " ".join(lean[i][:first]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("-v", "--verbose", action="store_true", help="every difference")
    ap.add_argument("--write", action="store_true", help="write the TABLES line of theory_tables.js from the code first")
    args = ap.parse_args()
    source = THEORY_CORE.read_text(encoding="utf-8")
    want_tables = tables()
    line = tables_line(want_tables)
    if args.write:
        if not TABLES_LINE.search(source):
            sys.exit(f"{THEORY_CORE}: no line `export const TABLES = ...;`")
        source = TABLES_LINE.sub(lambda _: line, source, count=1)
        THEORY_CORE.write_text(source, encoding="utf-8", newline="\n")
        print(f"wrote the TABLES line of {THEORY_CORE.relative_to(ROOT)}")
    node = shutil.which("node")
    if not node:
        print("Node is not installed (no node on PATH): theory.js is not checked")
        return
    report = Report(args.verbose)
    found = TABLES_LINE.search(source)
    report("the TABLES line is the code's (`--write` puts it back)", [found.group(0) if found else ""], [line])

    scales_ = all_scales()
    spec_readings = spec_rows("readings.tsv")
    pool = [(b, 2, loop) for b, mode in enumerate(modes.BRIGHTNESS) for loop in itertools.product(mode_pool(PitchClass(2), mode), repeat=4)]
    spec_pool = [(int(b), int(home), [(int(c.split(":")[0]), c.split(":")[1]) for c in loop.split()])
                 for b, home, loop, *_ in spec_readings or []]
    request = {"path": str(THEORY), "util": str(UTIL), "escaped": ESCAPED, "scales": scales_, "clocks": [12, 24],
               "readings": [[b, h, [list(c) for c in loop]] for b, h, loop in pool + spec_pool], "shown": shown_keys(), "words": added_cases(),
               "loops": [[list(c), h, h == 9] for c, h in tagg_loops()]}
    counts_js = (ROOT / "docs" / "next_counts.js").read_text(encoding="utf-8")
    request["nextCounts"] = json.loads(counts_js[counts_js.index("var NEXT_COUNTS = ") + len("var NEXT_COUNTS = "):].strip().rstrip(";"))
    region_cases = regions_sent()
    request["regionCases"] = region_cases
    var_cases, chains = variation_cases(), variation_chains()
    chain_want, names, reached = [], {}, []
    for key, chart, minor, loop, picks in chains:
        steps, named = chain_steps(key, chart, minor, loop, picks, reached)
        chain_want.append(steps)
        names.setdefault(key, {}).update({chord_text(c): chord_moves.spelled(chord_moves.KEYS[key], c) for c in named})
    request["varied"] = {"charts": [[as_data(c), minor, loop] for c, minor, loop in var_cases],
                         "chains": [{"key": key, "chart": as_data(chart), "minor": minor, "loop": loop, "picks": picks}
                                    for key, chart, minor, loop, picks in chains],
                         "names": names, "typed": typed_names(), "typedCharts": TYPED_CHARTS}

    names_guide = guide_names()
    waiting_inp = _waiting_inputs()
    applied_meta = _applied_inputs(var_cases, reached)
    lean_var = spec_rows("variations.tsv")
    lean_vc = spec_rows("variationcharts.tsv")

    jobs = int(os.environ.get("HEARSIGHT_JOBS") or min(8, os.cpu_count() or 1))
    py_pool = ProcessPoolExecutor(max_workers=max(1, min(9, jobs)), mp_context=_mp_context())
    py_shapes_f = py_pool.submit(_want_shapes)
    py_regions_f = py_pool.submit(_want_regions, region_cases)
    py_readings_f = py_pool.submit(_want_readings, pool)
    py_mix_f = py_pool.submit(_want_mixture_lines)
    py_deg_f = py_pool.submit(_want_degrees_scales, scales_, names_guide)
    py_loops_f = py_pool.submit(_want_loops_orders)
    py_var_f = py_pool.submit(_want_varied, var_cases)
    py_app_f = py_pool.submit(_want_applied, applied_meta[0], applied_meta[1], applied_meta[3], applied_meta[4])
    py_wait_f = py_pool.submit(_want_waiting, waiting_inp)

    node_pool = ThreadPoolExecutor(max_workers=5)
    driver_f = node_pool.submit(_run_driver, node, DRIVER, request, "theory.js")
    applied_f = node_pool.submit(_run_driver, node, APPLIED_DRIVER, applied_meta[6], "the port of the applied chords")
    waiting_f = node_pool.submit(_run_driver, node, WAITING_DRIVER, {"path": str(THEORY), **waiting_inp}, "the port of waiting.py")
    var_spec_f = (node_pool.submit(_run_driver, node, OPTIONS_DRIVER, {
        "path": str(THEORY), "applied": False,
        "rows": [[spec_chart(given), False, False] for given, *_ in lean_var] + [[spec_chart(given), True, True] for given, *_ in lean_var],
    }, "the port of variations.py") if lean_var is not None else None)
    vc_spec_f = (node_pool.submit(_run_driver, node, OPTIONS_DRIVER, {
        "path": str(THEORY), "applied": True,
        "rows": [[spec_chart(given), minor == "true", loop == "true"] for given, minor, loop, *_ in lean_vc],
    }, "the port of variations.py") if lean_vc is not None else None)

    rc, stdout, stderr, label = driver_f.result()
    if rc:
        node_pool.shutdown(wait=False)
        py_pool.shutdown(wait=False)
        print(f"FAIL {label} in Node (code {rc}): {stderr.strip()[-800:]}")
        sys.exit(1)
    got = json.loads(stdout)
    report("TABLES as Node reads them", [got["tables"].get(k) for k in want_tables], list(want_tables.values()),
           lambda i: list(want_tables)[i])

    # notes and distances
    for n, row in zip((12, 24), got["clock"], strict=True):
        want = " ".join(f"{(a + d) % n},{(a - d) % n}" for a in range(n) for d in range(-2 * n, 2 * n + 1))
        report(f"up and between on a clock of {n}", [row], [want])
    report("up and between with no clock given are pitch.up and between",
           [got["clockDefault"]], [" ".join(f"{up(PitchClass(a), d)},{between(PitchClass(d % 12), PitchClass(a))}"
                                           for a in NOTES for d in (-30, -12, -1, 0, 5, 11, 12, 29))])
    f_major = guide_names()["major"][5]
    report("noteName, pc and octave of MIDI 0-127, with sharps and in F major", got["names"],
           [f"{SHARP_NAMES[m % 12]}{m // 12 - 1} {f_major[m % 12]}{m // 12 - 1} {pc(m)} {m // 12 - 1}" for m in range(128)])
    report("chordNotes and chordName of the 48 triads", got["chords"],
           [f"{','.join(map(str, chord_notes(PitchClass(r), TRIAD_QUALITY[k])))} {SHARP_NAMES[r]}{TRIAD_QUALITY[k]}"
            for r in NOTES for k in KINDS])

    # flips
    def triad_text(t):
        return f"{t.root}\t{str(t.major).lower()}"
    want = [f"{triad_text(triads.P(t))}\t{triad_text(triads.L(t))}\t{triad_text(triads.R(t))}\t{','.join(map(str, triads.notes(t)))}"
            for r in NOTES for t in (triads.Triad(PitchClass(r), True), triads.Triad(PitchClass(r), False))]
    report("P, L and R of the 24 triads (triads.py)", got["flips"], want)
    lean = spec_rows("flips.tsv")
    if lean is not None:
        report("P, L and R of the 24 triads (flips.tsv)", got["flips"], ["\t".join(row[2:]) for row in lean])

    # cycles of two flips, and the notes two chords keep
    pairs = list(triads.PAIRS)
    item = lambda t: f"{t.root}:{'maj' if t.major else 'min'}"  # noqa: E731
    want = [",".join(map(item, triads.cycle(x, y, t))) for x, y in pairs for t in triads.TRIADS]
    report("the cycle of each pair of flips from the 24 triads (triads.cycle)", got["cycles"], want)
    lean = spec_rows("cycles.tsv")
    if lean is not None:
        report("the cycle of each pair of flips from the 24 triads (cycles.tsv)", got["cycles"], [row[3] for row in lean])
    want = ["|".join(",".join(map(item, c)) for c in triads.cycles(x, y)) for x, y in pairs]
    report("the cycles that hold the 24 triads, for each pair (triads.cycles)", got["cycleSplit"], want)
    lean = spec_rows("cyclesplit.tsv")
    if lean is not None:
        report("the cycles that hold the 24 triads, for each pair (cyclesplit.tsv)", got["cycleSplit"], [row[1] for row in lean])
    want = [f"{','.join(map(str, triads.held(a, b)))}\t{','.join(map(str, triads.leaving(a, b)))}"
            for a in triads.TRIADS for b in triads.TRIADS]
    report("the notes kept and moving between the 576 pairs of triads (triads.held, leaving)", got["kept"], want)
    lean = spec_rows("kept.tsv")
    if lean is not None:
        report("the notes kept and moving between the 576 pairs of triads (kept.tsv)", got["kept"], ["\t".join(row[4:]) for row in lean])

    # three more flips, half steps, the augmented triads and the Cube Dance
    def chord_item(c):
        return f"{c.low}:aug" if isinstance(c, triads.Augmented) else item(c)
    report("S, N and H of the 24 triads (triads.MORE)", got["more"],
           [",".join(item(triads.MORE[f](t)) for f in ("S", "N", "H")) for t in triads.TRIADS])
    lean = spec_rows("more.tsv")
    if lean is not None:
        report("S, N and H of the 24 triads (more.tsv)", got["more"],
               [",".join(f"{row[i]}:{'maj' if row[i + 1] == 'true' else 'min'}" for i in (2, 4, 6)) for row in lean])
    report("R′ of the 24 triads (triads.R_prime)", got["rPrime"], [item(triads.R_prime(t)) for t in triads.TRIADS])
    lean = spec_rows("rprime.tsv")
    if lean is not None:
        report("R′ of the 24 triads (rprime.tsv)", got["rPrime"],
               [f"{row[2]}:{'maj' if row[3] == 'true' else 'min'}" for row in lean])
    report("the 12 triads sharing a note with each of the 24, the notes kept and the short names (triads.sharing)",
           got["sharing"], [",".join(f"{item(s.triad)}/{'.'.join(map(str, s.kept))}/{s.name}" for s in triads.sharing(t))
                            for t in triads.TRIADS])
    lean = spec_rows("sharing.tsv")
    if lean is not None:
        report("the 12 triads sharing a note with each of the 24 (sharing.tsv)", got["sharing"], [row[2] for row in lean])
    report("the triads every note reaches by a half step, the cycle's six notes, the opposites, the octahedron's faces "
           "and its edges, for the 24 triads (triads.all_half_steps, hexatonic, opposite, faces, joined)", got["pole"],
           ["\t".join([",".join(map(item, triads.all_half_steps(t))), ",".join(map(str, triads.hexatonic(t))),
                       ",".join(str(triads.opposite(x, t)) for x in triads.notes(t)), ",".join(map(chord_item, triads.faces(t))),
                       ",".join(f"{x}-{y}" for x in triads.hexatonic(t) for y in triads.hexatonic(t) if triads.joined(x, y, t))])
            for t in triads.TRIADS])
    lean = spec_rows("pole.tsv")
    if lean is not None:
        report("the triads every note reaches by a half step, the six notes, the opposites and the faces (pole.tsv)",
               [p.rsplit("\t", 1)[0] for p in got["pole"]], ["\t".join(row[2:]) for row in lean])
    place = lambda p: f"{p[0]},{p[1]}"  # noqa: E731
    report("the Tonnetz on a torus: the note at each of the 12 places, the major triad's square, the places of the "
           "notes of its major and minor triad (triads.torus_note, torus_cell, torus_position)", got["torus"],
           ["\t".join([str(a), str(b), str(x := triads.torus_note(a, b)), place(triads.torus_cell(triads.Triad(x, True))),
                       *(" ".join(place(triads.torus_position(y)) for y in triads.notes(triads.Triad(x, m))) for m in (True, False))])
            for b in range(4) for a in range(3)])
    lean = spec_rows("torus.tsv")
    if lean is not None:
        report("the Tonnetz on a torus (torus.tsv)", got["torus"], ["\t".join(row) for row in lean])
    py_mirror = [f"{a}\t{b}\t{','.join(map(str, triads.mirror_of(a, b)))}\t{','.join(str(pitch.reflect(a, b, x)) for x in NOTES)}\t"
                 f"{','.join(item(triads.mirror(a, b, t)) for t in triads.TRIADS)}\t"
                 f"{','.join(str(triads.mirror_augmented(a, b, c).low) for c in triads.AUGMENTED)}" for a in NOTES for b in NOTES]
    report("the mirror swapping each pair of notes: its pair of MIRRORS, the images of the notes, the 24 triads and the 4 "
           "augmented triads (pitch.reflect, triads.mirror_of, mirror, mirror_augmented)", got["mirror"], py_mirror)
    lean = spec_rows("mirror.tsv")
    if lean is not None:
        report("the mirror (mirror.tsv)", got["mirror"], ["\t".join(row) for row in lean])
    py_modes = [f"{a}\t{b}\t{h}\t" + ",".join("{}:{}".format(*modes.mirror_mode(a, b, h, m)) for m in modes.BRIGHTNESS)
                for a, b in triads.MIRRORS for h in NOTES]
    report("where each of the 12 mirrors sends the 7 modes on the 12 home notes (modes.mirror_mode)", got["mirrorModes"], py_modes)
    lean = spec_rows("mirrormodes.tsv")
    if lean is not None:
        report("the modes in the mirror (mirrormodes.tsv)", got["mirrorModes"], ["\t".join(row) for row in lean])
    report("the mirror each flip is at the 24 triads, the triad's mirror through it, the home chord's mirror (triads.flip_mirror, "
           "mirror, home_mirror)", got["mirrorFlips"],
           ["\t".join([*(f"{a}.{b}/{item(triads.mirror(a, b, t))}" for a, b in (triads.flip_mirror(f, t) for f in "PLR")),
                       ",".join(map(str, triads.home_mirror(t)))]) for t in triads.TRIADS])
    lean = spec_rows("mirrorflips.tsv")
    if lean is not None:
        report("the flips as mirrors (mirrorflips.tsv)", [g.rsplit("\t", 1)[0] for g in got["mirrorFlips"]], ["\t".join(row[2:]) for row in lean])
    py_readings = [f"{a}\t{b}\t{h}\t" + ",".join(f"{modes.same_home_mode(a, b, h, m) or '-'}/" + "{}:{}".format(*modes.home_chord_mirror(a, b, h, m))
                                              for m in modes.BRIGHTNESS) for a, b in triads.MIRRORS for h in NOTES]
    report("the mode each of the 12 mirrors lands on, from the same home note and from the twin of the home chord, for the "
           "7 modes on the 12 home notes (modes.same_home_mode, home_chord_mirror)", got["mirrorReadings"], py_readings)
    lean = spec_rows("mirrorreadings.tsv")
    if lean is not None:
        report("the modes a mirror lands on (mirrorreadings.tsv)", got["mirrorReadings"], ["\t".join(row) for row in lean])
    py_borrowing = [f"{r}:{k}\t{h}\t" + ",".join("-" if (x := modes.borrowing((r, k), h, m)) is None else str(x) for m in modes.BRIGHTNESS)
                    for r in NOTES for k in ("maj", "min", "dim") for h in NOTES]
    report("how many steps darker or brighter each of the 36 chords is in the 7 modes on the 12 home notes (modes.borrowing)",
           got["borrowing"], py_borrowing)
    lean = spec_rows("borrowing.tsv")
    if lean is not None:
        report("borrowed chords (borrowing.tsv)", got["borrowing"], ["\t".join(row) for row in lean])
    py_slides = []
    for h in NOTES:
        for b, m in enumerate(modes.BRIGHTNESS):
            for k in range(-7, 8):
                slid = modes.slide(modes.chords_on(h, m), h, m, k) or []
                py_slides.append(f"{h}\t{b}\t{k}\t" + " ".join(f"{r}:{x}" for r, x in slid) + "\t"
                                 + ",".join(str(modes.mode_from(h, m, r)) for r, _ in slid))
    report("the seven chords of each mode on each home note slid -7 to 7 notes, and the mode read from each (modes.slide, "
           "mode_from)", got["slides"], py_slides)
    lean = spec_rows("slides.tsv")
    if lean is not None:
        report("slides along the scale (slides.tsv)", [g for g in got["slides"] if 0 <= int(g.split("\t")[2]) <= 6],
               ["\t".join(row) for row in lean])
    report("a borrowed chord does not slide, a note off the scale reads in no mode (modes.slide, mode_from)", [got["slideOff"]],
           ["\t".join(json.dumps(x) for x in (modes.slide([(0, "maj"), (7, "min")], 0, "major", 1), modes.mode_from(0, "major", 1)))])
    py_chain = [f"{n}\t{g}\t{d}\t{s_}\t" + ",".join(map(str, modes.chain(g, d, s_, n))) + "\t{},{}".format(*modes.chain_step(g, d, s_, n))
                for n in (12, 19, 24, 31) for g in range(n) for d in (5, 7) for s_ in range(8)]
    report("windows along the chain of every generator on 12, 19, 24 and 31 notes, and one step along (modes.chain, "
           "chain_step)", got["chain"], py_chain)
    lean = spec_rows("chain.tsv")
    if lean is not None:
        report("windows along a chain (chain.tsv)", got["chain"], ["\t".join(row) for row in lean])
    py_mode_chain = ["\t".join([str(h), str(b), "|".join(";".join(f"{x}>{y}" for x, y in modes.changed(m, o)) for o in modes.BRIGHTNESS),
                                "-" if (c := modes.characteristic(m)) is None else str(c),
                                " ".join(f"{r}:{k}" for r, k in modes.characteristic_chords(PitchClass(h), m)),
                                " ".join(f"{r}:{k}" for r, k in modes.relatives(PitchClass(h), m))])
                     for h in NOTES for b, m in enumerate(modes.BRIGHTNESS)]
    report("the notes two modes differ by, the characteristic note and its chords, the relative modes, for the 7 modes on "
           "the 12 home notes (modes.changed, characteristic, characteristic_chords, relatives)", got["modeChain"], py_mode_chain)
    lean = spec_rows("modechain.tsv")
    if lean is not None:
        report("the modes one note apart (modechain.tsv)", got["modeChain"], ["\t".join(row) for row in lean])
    report("the mode -7, -1, 0, 1, 3 and 7 steps brighter (modes.brighter)", [got["brighter"]],
           ["\t".join(",".join(modes.brighter(m, k) or "-" for k in (-7, -1, 0, 1, 3, 7)) for m in modes.BRIGHTNESS)])
    index = {m: i for i, m in enumerate(modes.BRIGHTNESS)}

    py_mixture, py_line_reading = py_mix_f.result()
    report("loops read as one mode or a mixture: every two of the 36 triads on C, the guide's loops on the 12 home notes, "
           "each preferring the 7 modes (modes.mixture)", got["mixture"], py_mixture)
    lean = spec_rows("mixture.tsv")
    if lean is not None:
        report("a loop as a mode or a mixture (mixture.tsv)", got["mixture"], ["\t".join(row) for row in lean])
    line_clocks = ((12, 7), (12, 5), (19, 11), (24, 14), (31, 18))
    py_line = ["\t".join(map(str, (n, g, low, d, *(("-", "-") if (k := modes.line_position(d, low, g, n)) is None
                                                    else (k, modes.line_degree(k))))))
               for n, g in line_clocks for low in range(-8, 1) for d in range(n)]
    report("positions on the line of fifths, fourths and other generators on 12, 19, 24 and 31 notes, and the degree there "
           "(modes.line_position, line_degree)",
           got["line"], py_line)
    lean = spec_rows("line.tsv")
    if lean is not None:
        report("positions on the line (line.tsv)", got["line"], ["\t".join(row) for row in lean])
    index = {m: i for i, m in enumerate(modes.BRIGHTNESS)}
    py_line_set = []
    for s_ in range(4096):
        ds = [d for d in NOTES if s_ >> d & 1]
        ks = modes.line_place(ds)
        py_line_set.append("\t".join(map(str, (s_, ",".join(map(str, ds)), modes.line_low(ds), ks[0], ks[-1], sum(ks), len(ks),
                                                ",".join(str(index[m]) for m in modes.line_windows(ks[0], ks[-1]))))))
    report("the 4,096 sets of notes on C on the line: the window, the span, the sum and number of positions, the modes "
           "holding the span (modes.line_low, line_place, line_windows)", got["lineSet"], py_line_set)
    lean = spec_rows("lineset.tsv")
    if lean is not None:
        report("sets on the line (lineset.tsv)", got["lineSet"], ["\t".join(row) for row in lean])

    report("loops on the line of fifths: every two of the 36 triads on C, the guide's loops on the 12 home notes, each "
           "preferring the 7 modes (modes.line_reading)", got["lineReading"], py_line_reading)
    lean = spec_rows("linereading.tsv")
    if lean is not None:
        report("a loop on the line (linereading.tsv)", got["lineReading"], ["\t".join(row) for row in lean])
    centres = [modes.line_reading([shapes.notes(shapes.Chord(PitchClass(d), sh)) for d, sh in cs], PitchClass(0), "major")["centre"]
               for _, cs in modes.MIXTURE_LOOPS]
    report("the guide's loops' centres of gravity on C (modes.line_centre)", got["lineCentres"],
           [f"{c.numerator}/{c.denominator}" for c in centres])
    report("major and minor together, the modes' windows, the page's pairs of loops, the pentatonic-triad structures "
           "(modes.SUPERMODE, mode_window, SECTION_PAIRS, PENTATONIC_TRIADS)", [got["lineConsts"]],
           [json.dumps([list(modes.SUPERMODE), [list(modes.mode_window(m)) for m in modes.BRIGHTNESS],
                        [list(p) for p in modes.SECTION_PAIRS], [list(p) for p in modes.PENTATONIC_TRIADS]],
                       ensure_ascii=False, separators=(",", ":"))])
    keys24 = [(PitchClass(t), m) for t in NOTES for m in (False, True)]
    opt = lambda v: "-" if v is None else str(v)
    report("how near another key is, for the 24 x 24 pairs of keys: the window's move on the line, the notes shared, "
           "Lerdahl's printed distance, the correlation Cohn quotes, the pivot chords (modes.key_move, shared_notes, "
           "lerdahl_distance, kk_correlation, shared_chords)", got["keyNear"],
           ["\t".join([str(int(h)), str(hm).lower(), str(int(t)), str(m).lower(), str(modes.key_move(h, hm, t, m)),
                       str(modes.shared_notes(h, hm, t, m)), opt(modes.lerdahl_distance(h, hm, t, m)),
                       opt(modes.kk_correlation(h, hm, t, m)),
                       " ".join(f"{int(r)}:{k}" for r, k in modes.shared_chords(h, hm, t, m))]) for h, hm in keys24 for t, m in keys24])
    lean = spec_rows("keynear.tsv")
    if lean is not None:
        report("how near another key is (keynear.tsv)", got["keyNear"], ["\t".join(row) for row in lean])
    near_row = lambda ns: ",".join(f"{item(n.triad)}/{n.name}/{n.moving}/{n.total}" for n in ns)
    report("the triads each note reaches by at most a half step, those at most two half steps away in all, and the note "
           "that moves most to each chord of the Cube Dance, for the 24 triads (triads.near, largest_step)", got["near"],
           ["\t".join([near_row(triads.near(t, 1, 3)), near_row(triads.near(t, 6, 2)),
                       ",".join(str(triads.largest_step(t, c)) for c in triads.DANCE)]) for t in triads.TRIADS])
    lean = spec_rows("near.tsv")
    if lean is not None:
        report("the chords a half step away and the note that moves most (near.tsv)", got["near"], ["\t".join(row[2:]) for row in lean])
    vl = lambda ms: ",".join(f"{m.start}>{m.to}/{m.steps}{'u' if m.up else 'd'}" for m in ms)  # noqa: E731
    py_change = [f"{a.root}\t{str(a.major).lower()}\t{b.root}\t{str(b.major).lower()}\t{len(triads.held(a, b))}\t{triads.half_steps(a, b)}\t"
                 f"{triads.largest_step(a, b)}\t{triads.flips(a, b)}\t{triads.change_name(a, b)}" for a in triads.TRIADS for b in triads.TRIADS]
    report("the notes kept, the half steps, the largest voice, the fewest flips and the short name of the change between "
           "every pair of triads (triads.held, half_steps, largest_step, flips, change_name)", got["change"], py_change)
    lean = spec_rows("change.tsv")
    if lean is not None:
        report("changing a chord (change.tsv)", got["change"], ["\t".join(row) for row in lean])
    py_fifths = [f"{a.root}\t{str(a.major).lower()}\t{b.root}\t{str(b.major).lower()}\t{triads.steps_with_fifths(a, b)}\t"
                 + ",".join(f"{n}:{u.root}:{str(u.major).lower()}" for n, u in triads.fifth_path(a, b))
                 for a in triads.TRIADS for b in triads.TRIADS]
    report("the fewest steps of P, L, R or a fifth and one shortest way, between every pair of triads "
           "(triads.steps_with_fifths, fifth_path)", got["fifthSteps"], py_fifths)
    lean = spec_rows("fifthsteps.tsv")
    if lean is not None:
        report("steps with fifths (fifthsteps.tsv)", got["fifthSteps"], ["\t".join(row + [""] * (6 - len(row))) for row in lean])
    report("the names the guide shows for a shortest way with fifths (triads.fifth_path_names)", got["fifthNames"],
           [",".join(triads.fifth_path_names(a, b)) for a in triads.TRIADS for b in triads.TRIADS])
    report("the name the guide shows for each change: the short name, else a mediant's numeral from the first chord "
           "(triads.change_label)", got["changeLabel"], [triads.change_label(a, b) for a in triads.TRIADS for b in triads.TRIADS])
    report("the name of each change and the voices that move (triads.move_between, voice_leading)", got["changeMoves"],
           [f"{triads.move_between(a, b)}\t{vl(triads.voice_leading(a, b))}" for a in triads.TRIADS for b in triads.TRIADS])
    lean = spec_rows("movenames.tsv")
    if lean is not None:
        report("the name of a change of chord (movenames.tsv)", [g.split("\t")[0] for g in got["changeMoves"]], [row[4] for row in lean])
    change_text = lambda c: "/".join([item(c.triad), ".".join(map(str, c.kept)), str(c.half_steps), str(c.largest), str(c.flips),  # noqa: E731
                                      str(c.with_fifths), c.name, vl(c.moves), c.counted])
    report("the 23 others seen from each triad (triads.changes)", got["changes"],
           [",".join(change_text(c) for c in triads.changes(t)) for t in triads.TRIADS])
    report("the 23 others grouped nearest first under each measure (triads.ranked)", got["ranked"],
           ["|".join(",".join(item(c.triad) for c in g) for g in triads.ranked(t, m)) for m in triads.MEASURES for t in triads.TRIADS])
    shape_checks(report, got, py_shapes_f.result())

    def octa_item(c):
        return f"{c.low}:dim7" if isinstance(c, triads.Diminished) else item(c)
    report("each triad's diminished seventh chord, the eight notes of its P and R cycle, the square antiprism's faces "
           "and edges, the far chord (triads.dim_region_of, octatonic, square_faces, edge, far)", got["octatonic"],
           ["\t".join([str(triads.dim_region_of(t).low), ",".join(map(str, triads.octatonic(t))),
                       ",".join(map(octa_item, triads.square_faces(t))),
                       ",".join(f"{x}-{y}" for x in triads.octatonic(t) for y in triads.octatonic(t) if triads.edge(x, y, t)),
                       item(triads.far(t))]) for t in triads.TRIADS])
    lean = spec_rows("octatonic.tsv")
    if lean is not None:
        report("the diminished seventh chords, eight notes, faces, edges and far chords (octatonic.tsv)", got["octatonic"],
               ["\t".join(row[2:]) for row in lean])
    report("the ring of P and R cycles joined by the diminished seventh chords, with their regions (triads.dim_ring, "
           "dim_region)", got["dimRing"],
           [f"{d.low}\t{','.join(map(item, triads.dim_region(d)))}\t{','.join(map(item, c))}" for d, c in triads.dim_ring()])
    lean = spec_rows("dimring.tsv")
    if lean is not None:
        report("the ring of P and R cycles (dimring.tsv)", got["dimRing"], ["\t".join(row) for row in lean])
    report("the ring's 27 chords in order (triads.OCTA)", [got["octaOrder"]], [",".join(map(octa_item, triads.OCTA))])
    report("lines and a shortest way between the 729 pairs of the ring (triads.octa_steps, octa_path)", got["octa"],
           [f"{triads.octa_steps(a, b)}\t{','.join(map(octa_item, triads.octa_path(a, b)))}" for a in triads.OCTA for b in triads.OCTA])
    lean = spec_rows("octa.tsv")
    if lean is not None:
        report("lines and a shortest way between the 729 pairs (octa.tsv)", got["octa"], ["\t".join(row[2:]) for row in lean])
    report("the Cube Dance's 28 chords in order (triads.DANCE)", [got["danceOrder"]], [",".join(map(chord_item, triads.DANCE))])
    report("half steps and a shortest way between the 784 pairs of the Cube Dance (triads.half_steps, path)", got["halfSteps"],
           [f"{triads.half_steps(a, b)}\t{','.join(map(chord_item, triads.path(a, b)))}" for a in triads.DANCE for b in triads.DANCE])
    lean = spec_rows("halfsteps.tsv")
    if lean is not None:
        report("half steps and a shortest way between the 784 pairs (halfsteps.tsv)", got["halfSteps"], ["\t".join(row[2:]) for row in lean])
    report("the regions of the 4 augmented triads, the augmented triad of each triad (triads.region, region_of)", got["regions"],
           [",".join(map(item, triads.region(a))) for a in triads.AUGMENTED] + [str(triads.region_of(t).low) for t in triads.TRIADS])
    lean = spec_rows("regions.tsv")
    if lean is not None:
        report("the regions and each triad's augmented triad (regions.tsv)", got["regions"], [row[1] for row in lean])
    report("the ring of P and L cycles joined by the augmented triads (triads.ring)", got["ring"],
           [f"{a.low}\t{','.join(map(item, c))}" for a, c in triads.ring()])
    lean = spec_rows("ring.tsv")
    if lean is not None:
        report("the ring (ring.tsv)", got["ring"], ["\t".join(row) for row in lean])
    report("the neighbours of the 28 chords (triads.neighbours)", got["dance"],
           [f"{chord_item(c)}\t{','.join(map(chord_item, triads.neighbours(c)))}" for c in triads.DANCE])
    lean = spec_rows("dance.tsv")
    if lean is not None:
        report("the neighbours of the 28 chords (dance.tsv)", got["dance"], ["\t".join(row) for row in lean])
    words = [list(w) for w in triads.TOURS.values()] + [list(w) for w in ("PL", "PR", "PLR", "LRL", "RLPL", "PRLRL", NOT_HOME)]
    report("the tours of the guide's words and of words that do not tour, from the 24 triads (triads.tour_moves, "
           "is_triad_tour, tour)", got["tours"],
           ["\t".join(["".join(w), "".join(triads.tour_moves(w)), str(triads.is_triad_tour(w, t)).lower(),
                       ",".join(map(item, triads.tour(w, t)))]) for w in words for t in triads.TRIADS])
    report("the guide's tours by name (triads.TOURS)", got["tourNames"], [f"{n}:{''.join(w)}" for n, w in triads.TOURS.items()])
    want = []
    for w in triads.TOURS.values():
        for t in triads.TRIADS:
            cs = [*triads.tour(w, t), t]
            for e in range(len(cs)):
                stretch = triads.key_stretch(cs, e)
                want.append(("none" if stretch is None else f"{stretch[0]}:{int(stretch[1])}") + "\t"
                            + ",".join(str(int(k)) for k in triads.major_keys(cs[max(0, e - 2):e + 1])))
    report("the stretches of each tour inside one major key, at each chord (triads.key_stretch, major_keys)", got["keyStretches"], want)
    lean = spec_rows("tours.tsv")
    if lean is not None:
        report("the guide's tours from the 24 triads (tours.tsv)", got["tours"][:len(lean)],
               ["\t".join([row[0].replace(",", ""), "".join(triads.tour_moves(row[0].split(","))), row[3], row[4]]) for row in lean])
    orders = [list(w) for w in ("PLR", "PRL", "LPR", "LRP", "RPL", "RLP")]
    report("the walk of each order of P, L, R from the 24 triads (triads.walk)", got["walks"],
           [",".join(map(item, triads.walk(w, t))) for w in orders for t in triads.TRIADS])
    lean = spec_rows("walks.tsv")
    if lean is not None:
        report("the walk of each order of P, L, R from the 24 triads (walks.tsv)", got["walks"], [row[4] for row in lean])

    # loops
    report("strong root moves (loop_shape.strong)", got["strong"], [str(ls.strong(a, b)).lower() for a in NOTES for b in NOTES])
    lean = spec_rows("strong.tsv")
    if lean is not None:
        report("strong root moves (strong.tsv)", got["strong"], [row[2] for row in lean])
    roots, want_shapes, want_orders = py_loops_f.result()
    report("the shape of every loop of four roots (loop_shape.shape, label)", got["shapes"], want_shapes,
           lambda i: " ".join(SHARP_NAMES[r] for r in roots[i]))
    lean = spec_rows("loops.tsv")
    if lean is not None:
        report("the shape of every loop of four roots (loops.tsv)", [s.rsplit("\t", 1)[0] for s in got["shapes"]],
               ["\t".join(row[4:]) for row in lean], lambda i: " ".join(lean[i][:4]))

    report("the pairings and the three loops of every four roots (loop_shape.pairings, reorderings)", got["orders"],
           want_orders, lambda i: " ".join(SHARP_NAMES[r] for r in roots[i]))
    lean = spec_rows("orders.tsv")
    if lean is not None:
        report("the pairings and the three loops of every four roots (orders.tsv)", got["orders"],
               [row[4] + "\t" + row[5] for row in lean], lambda i: " ".join(lean[i][:4]))

    # Tagg's positions and shuttles
    loops = tagg_loops()
    where = lambda i: f"{' '.join(SHARP_NAMES[r] for r in loops[i][0])} home {SHARP_NAMES[loops[i][1]]}"  # noqa: E731
    report("Tagg's positions on every cycle of 1 to 5 chords over five roots, each as home (loop_shape.positions)",
           got["positions"], [",".join("+".join(ps) for ps in ls.positions(c, h)) for c, h in loops], where)
    report("the line of each (loop_shape.positions_line)", got["lines"],
           [ls.positions_line([PitchClass(r) for r in c], PitchClass(h), SHARP_NAMES, h == 9) for c, h in loops], where)
    lean = spec_rows("positions.tsv")
    if lean is not None:
        at = {(tuple(c), h): i for i, (c, h) in enumerate(loops)}
        report("Tagg's positions on every cycle of 2 to 4 chords (positions.tsv)",
               [got["positions"][at[(tuple(int(r) for r in row[0].split(",")), int(row[1]))]] for row in lean],
               [row[2] for row in lean], lambda i: f"{lean[i][0]} home {lean[i][1]}")
    report("the shuttle of each pair of roots, from a major and a minor home chord (loop_shape.shuttle)", got["shuttles"],
           [ls.shuttle(PitchClass(h), PitchClass(o), m) or "none" for h in NOTES for o in NOTES for m in (False, True)])
    lean = spec_rows("shuttles.tsv")
    if lean is not None:
        by = {(int(d), m == "true"): t for d, m, t in lean}
        report("the shuttle of each pair of roots (shuttles.tsv)", got["shuttles"],
               [by[((o - h) % 12, m)] for h in NOTES for o in NOTES for m in (False, True)])

    # modes
    want = ["\t".join([m, ",".join(map(str, modes.steps(m))), ",".join(k for _, k in modes.chords(m)),
                       ",".join(map(str, modes.tritone(m))), ",".join(map(str, modes.fifths(m)))]) for m in modes.BRIGHTNESS]
    report("the seven modes (modes.py)", got["modes"], want)
    lean = spec_rows("modes.tsv")
    if lean is not None:
        report("the seven modes (modes.tsv)", got["modes"], ["\t".join(row[1:5] + row[6:7]) for row in lean])
    report("the chords of each mode on each home note (modes.chords_on)", got["modeChords"],
           [" ".join(f"{r}:{k}" for r, k in modes.chords_on(PitchClass(h), m)) for h in NOTES for m in modes.BRIGHTNESS])
    report("the modes that fit each set of notes, on C and D (modes.fits)", got["fits"],
           [",".join(modes.fits([up(PitchClass(x), h) for x in s], PitchClass(h))) for h in (0, 2) for s in scales_])
    report("readings of the loops of ten chords of each mode on D (modes.reading)", got["readings"][:len(pool)],
           py_readings_f.result(), lambda i: f"{modes.BRIGHTNESS[pool[i][0]]}, {pool[i][2]}")
    if spec_readings is not None:
        report("readings of the spec's pool (readings.tsv)", got["readings"][len(pool):],
               ["\t".join(row[3:]) for row in spec_readings], lambda i: " ".join(spec_readings[i][:3]))

    # degrees, numerals, the triads of a scale
    want_deg, want_st, want_sn, want_sym, want_kr = py_deg_f.result()
    where = lambda i: f"{SHARP_NAMES[(0, 7)[i // len(scales_)]]}, scale {scales_[i % len(scales_)]}"  # noqa: E731
    report("degree and the numerals of the four triads, 4096 scales on C and G (theory.py)", got["degrees"], want_deg, where)
    lean = spec_rows("degrees.tsv")
    if lean is not None:
        by_scale = {row[0]: "\t".join(row[1:]) for row in lean}
        report("degree and numeral of a major chord, 4096 scales on C (degrees.tsv)",
               ["\t".join(row.split("\t")[:2]) for row in got["degrees"][:len(scales_)]],
               [by_scale.get(",".join(map(str, s)), "missing") for s in scales_], where)
    report("the triads of 4096 scales on C and G (theory.scale_triads)", got["scaleTriads"], want_st, where)
    lean = spec_rows("scaletriads.tsv")
    if lean is not None:
        by_scale = {row[0]: row[1] for row in lean}
        held = [i for i, s in enumerate(scales_) if 0 in s]
        report("the triads of the 2048 scales holding C (scaletriads.tsv)", [got["scaleTriads"][i] for i in held],
               [by_scale.get(",".join(map(str, scales_[i])), "missing") for i in held], lambda j: scales_[held[j]])

    # keys and pads
    names = names_guide
    shown = shown_keys()
    report("the chords listed with each scale shown, in a minor and a major key, on the 12 tonics (modes.key_triads)",
           got["keyChords"], [" ".join(f"{r}:{k}" for r, k in modes.key_triads(PitchClass(t), s, added)) for t, s, added in shown],
           lambda i: f"{SHARP_NAMES[shown[i][0]]}, scale {shown[i][1]}, added {shown[i][2]}")
    lean = spec_rows("keys.tsv")
    if lean is not None:   # a minor key shown with its leading tone lists the spec's `keyChords true`, on every tonic
        minor = next(row[1] for row in lean if row[0] == "minor")
        lead = [i for i, (t, s, added) in enumerate(shown) if s == scales.pcs(PitchClass(t), "minor") and added]
        def above_tonic(i):   # the chords listed, roots as distances above the tonic, sorted
            t = PitchClass(shown[i][0])
            return " ".join(sorted(f"{between(t, PitchClass(int(r)))}:{k}" for r, k in
                                   (c.split(":") for c in got["keyChords"][i].split())))
        report("the chords listed with a minor key shown with its leading tone (keys.tsv, keyChords true)",
               [above_tonic(i) for i in lead], [" ".join(sorted(minor.split()))] * len(lead),
               lambda j: f"{SHARP_NAMES[shown[lead[j]][0]]}, added {shown[lead[j]][2]}")
    words = added_cases()
    report("the words for the notes added beside a minor key, with the form they lean towards or none "
           "(scales.added_words)", got["addedWords"],
           [scales.added_words([(PitchClass(p), role) for p, role in added], form) for added, form in words],
           lambda i: f"added {words[i][0]}, leaning {words[i][1]}")
    report("the 84 keys handed to the on-screen Exquis", [json.loads(k) for k in got["keys"]],
           [{"tonic": t, "scale": [int(up(PitchClass(t), d)) for d in modes.steps(m)], "names": names[m][t],
             "label": f"{names[m][t][t]} {m}"} for m in modes.BRIGHTNESS for t in NOTES])
    report("the name of each set of notes as a scale, 4096 on C and G (scales.named)", got["scaleNames"], want_sn, where)
    report("the symmetric scale each set of notes makes, 4096 on C and G (scales.symmetric_named)", got["symmetricNames"], want_sym, where)
    # on A♭ too, where the major and the minor key spell apart (G♯ minor): the spelling taken by the third shows
    read_on = (0, 7, 8)
    report("the key read from the keyboard's scale display, 4096 scales on C, G and A♭ (keyOfScale)",
           [json.loads(k) for k in got["keysRead"]], want_kr,
           lambda i: f"{SHARP_NAMES[read_on[i // len(scales_)]]}, scale {scales_[i % len(scales_)]}")
    sn = scale_network

    def place_text(p):
        return f"{p.family}:{p.tonic}:{p.degree}"

    def chord_text_(p):
        tones, q = sn.home_chord(p)
        return ",".join(map(str, tones)) + ":" + (q or "none")
    want = ["\t".join([place_text(p), ",".join(str(up(p.tonic, d)) for d in sn.FAMILIES[p.family]), str(sn.home(p)),
                       sn.mode_name(p), str(sn.brightness(p.family, p.degree)), chord_text_(p),
                       " ".join(f"{x}>{y}={place_text(q)}/{sn.notes_changed(p, q)}" for x, y, q in sn.one_note(p)),
                       " ".join(place_text(sn.degree_move(p, b)) for b in (1, -1)),
                       " ".join(place_text(sn.transpose(p, Interval(b))) for b in (7, 5, 1))]) for p in sn.PLACES]
    report("the 336 places of the scale network: notes, home, name, brightness, chord and moves (scale_network.py)",
           got["network"], want)
    report("the four families' modes from dark to bright (scale_network.brighter)", got["networkOrder"],
           [",".join(map(str, sn.brighter(f))) for f in sn.FAMILIES])
    want = [f"{a}\t{b}\t{pads.pitch('exquis', (a, b))}\t{pads.pitch('tonnetz', (a, b))}" for a in range(-6, 7) for b in range(-6, 7)]
    report("the note of a pad in both layouts (pads.pitch)", got["pads"], want)
    lean = spec_rows("pads.tsv")
    if lean is not None:
        report("the note of a pad in both layouts (pads.tsv)", got["pads"], ["\t".join(row) for row in lean])
    region_checks(report, got, region_cases, py_regions_f.result())
    # another progression from one (variations.py)
    report("the rules in order (variations.RULES)", got["rules"], [r.id for r in variations.RULES])
    where = lambda i: f"{chart_text(var_cases[i][0])} (minor {var_cases[i][1]}, loop {var_cases[i][2]})"  # noqa: E731
    report(f"options, the chart each gives and the rotations on {len(var_cases)} charts: the catalogue, the minor forms, "
           "the progressions, the guide's starts, 2,000 drawn (variations.options, apply, rotations)", got["varied"], py_var_f.result(), where)
    want_ladder = [" | ".join(f"{r.id}:{chart_text(r.chart)}/{','.join(map(str, r.changed))}"
                              for r in variations.ladder(chart, minor, loop)) for chart, minor, loop in var_cases]
    report(f"the ladder (sevenths, ii-Vs, tritone substitutes, ninths) on the same {len(var_cases)} charts "
           "(variations.ladder)", got["ladder"], want_ladder, where)
    want_next = [[" ".join(f"{chart_text([x.chord])}/{x.run}/{','.join(map(str, x.schemas))}" for x in schemas.next_in_schemas(chart, minor, styles))
                  for styles in [(), *((s,) for s in schemas.STYLES)]] for chart, minor, _ in var_cases]
    report(f"what the stock progressions play next on the same {len(var_cases)} charts, every style and each alone "
           "(schemas.next_in_schemas)", got["schemas"], want_next, where)
    want_counts = json.loads(json.dumps(schemas.NEXT_COUNTS))
    report("the songs counted, docs/next_counts.js against hearsight/next_data.py (scripts/next_count.py --write)",
           [request["nextCounts"].get(k) for k in want_counts], list(want_counts.values()), lambda i: list(want_counts)[i])
    want_follows = [[" ".join(f"{chart_text([x.chord])}/{x.songs}/{x.among}/{x.after}/{','.join(map(str, x.schemas))}" for x in schemas.next_chords(chart, minor, style))
                     for style in (None, *schemas.STYLES)] for chart, minor, _ in var_cases]
    report(f"where songs go next on the same {len(var_cases)} charts, counted, every style and each alone "
           "(schemas.next_chords)", got["follows"], want_follows, where)
    pull_chords = [chord_moves.Chord(Interval(r), q) for r in range(12) for q in ("", "m", "7", "maj7", "m7", "dim", "aug", "5", "sus4")]
    want_pulls = [" ".join(f"{chart_text([b])}:{int(p[0])},{int(p[1])}" for b in pull_chords if (p := schemas.borrowed_pull(a, b))) for a in pull_chords]
    report("the borrowed dominants among 108 chords, every pair (schemas.borrowed_pull)", got["pulls"], want_pulls,
           lambda i: chart_text([pull_chords[i]]))
    want_phrase = [" ".join(f"{chart_text([b])}:{s}" for b in pull_chords if (s := schemas.phrase_step(a, b))) for a in pull_chords]
    report("the steps of a phrase among 108 chords, every pair (schemas.phrase_step)", got["phrase"], want_phrase,
           lambda i: chart_text([pull_chords[i]]))
    report(f"chains of four steps from the guide's starts at three levels in the 12 keys ({len(chains)}): the options "
           "and their words at each step (variations.options, words)", got["chains"], chain_want,
           lambda i: f"{chord_moves.KEYS[chains[i][0]]}, {chart_text(chains[i][1])}")
    if var_spec_f is not None:
        rc, out_v, err_v, lbl_v = var_spec_f.result()
        if rc:
            print(f"FAIL {lbl_v} in Node (code {rc}): {err_v.strip()[-800:]}")
            lean_got = []
        else:
            lean_got = json.loads(out_v)
        report("options on two chords, a major key as a line and a minor key as a loop (variations.tsv)", lean_got,
               [row[1] for row in lean_var] + [row[2] for row in lean_var], lambda i: lean_var[i % len(lean_var)][0])
    if vc_spec_f is not None:
        rc, out_vc, err_vc, lbl_vc = vc_spec_f.result()
        if rc:
            print(f"FAIL {lbl_vc} in Node (code {rc}): {err_vc.strip()[-800:]}")
            lean_got = []
        else:
            lean_got = json.loads(out_vc)
        report("options and the chart each gives on 2,000 drawn charts (variationcharts.tsv)", lean_got,
               [[row[3], row[4]] for row in lean_vc], lambda i: lean_vc[i][0])
    # a start typed by name: chordname.read (root, quality as written, bass) and moves.name_quality
    typed = typed_names()
    want_names = []
    for text in typed:
        n = read(text)
        want_names.append(None if n is None else [int(n.root), n.quality, None if n.bass is None else int(n.bass),
                                                  chord_moves.name_quality(n)])
    report(f"chord names read, {len(typed)}: every quality and chart spelling on the 12 roots, sharp and flat, with and "
           "without a bass; names not read (chordname.read, moves.name_quality)", got["chordNames"], want_names,
           lambda i: typed[i])
    want_typed = []
    for text, home in TYPED_CHARTS:
        chart, unread = variations.typed_chart(text, PitchClass(home))
        want_typed.append([chart_text(chart), " | ".join(unread)])
    report(f"progressions typed by name, {len(TYPED_CHARTS)}: the separators, the key, names not read "
           "(variations.typed_chart)", got["typed"], want_typed, lambda i: TYPED_CHARTS[i][0])
    rc_a, out_a, err_a, lbl_a = applied_f.result()
    if rc_a:
        print(f"FAIL {lbl_a} in Node (code {rc_a}): {err_a.strip()[-800:]}")
        report.failed += 1
    else:
        _report_applied(report, json.loads(out_a), applied_meta, py_app_f.result())
    rc_w, out_w, err_w, lbl_w = waiting_f.result()
    if rc_w:
        print(f"FAIL {lbl_w} in Node (code {rc_w}): {err_w.strip()[-800:]}")
        report.failed += 1
    else:
        _report_waiting(report, json.loads(out_w), waiting_inp, py_wait_f.result())
    check_tree(node, report)
    node_pool.shutdown()
    py_pool.shutdown()
    report("Util.esc: text made safe in HTML and its quoted attributes (html.escape), null and undefined empty",
           got["esc"], [html.escape(x).replace("&#x27;", "&#39;") if isinstance(x, str) else "" if x is None else str(x) for x in ESCAPED] + [""])
    if not SPEC.exists():
        print(f"(no spec tables in {SPEC}: run scripts/spec_test.py to compare with them too)")
    sys.exit(report.failed)


if __name__ == "__main__":
    main()
