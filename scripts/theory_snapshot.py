"""Snapshot of what the music-theory helpers return, to prove that a refactor changes nothing.

A before/after check for work that should not change behaviour (adding types, moving tables, merging
copies): every helper is called on a fixed, deterministic set of inputs, with no audio, no model and no
GPU, and what it returns is compared with what it returned before, case by case. Identical means
identical behaviour on these inputs. It pins behaviour, right or wrong: it says nothing about accuracy
on music (scripts/chord_test.py, key_eval.py and the scorecard do that), and a change it reports may be
a fix, to be decided case by case.

What it returned before is committed as digests (scripts/theory_snapshot.digests.json: per function, the
number of cases and a hash of them), so any checkout can run `--check`, and a commit that changes
behaviour shows as a change of that file. The cases themselves are too large to commit (3 MB): a check
that agrees keeps them in out/, and a later check that differs prints the cases from there. `--accept`
makes the current behaviour the committed one, once each difference is explained.

Covered (exhaustive where the inputs are finite, a seeded random.Random(0) sample where not; the output
says how many cases each function got):
  theory      degree, kind, numeral (every root, quality, tonic; degree and numeral also with every scale
              on every tonic as the scale shown), degree_in (those scales and made-up sets: seven notes
              needing two or more signs, seven without the tonic, six, eight), scale_step, scale_triads and
              scale_moves (those scales and sets, and sets a move keeps), outside (every root, quality, tonic,
              with the major, natural minor and minor + leading tone scales, next chord unknown or a
              few roots), note_role (every note over every chord, in every key and those scales)
  loop_shape  strong (144), and slots, cycle, shape, label, describe on all 12^4 one-beat four-root loops,
              seeded loops of 2 to 6 chords of 1 to 8 beats (some repeated, for cycle) and edge cases;
              describe with numerals on the seeded loops; held and shape on seeded cycles with stretches
              of no chord; pairings and reorderings on all 12^4 lists of four roots;
              segments and repeating (the loop while it plays) on seeded loops played one to four times;
              positions and positions_line (Tagg) on every cycle of 1 to 4 chords over five roots with each as
              home and on seeded longer ones, shuttle on every pair of roots, major and minor home
  scales      pcs, altered, cost, own_scale, shown (every scale on every tonic, in a minor and a major key),
              diatonic_parent (every note set, every preferred tonic), named (every note set on C and on G),
              major_on, spell, degree_name (exhaustive), score, denoise, choose (seeded note shares), symmetric
              (the five symmetric scales), symmetric_named (a third of the note sets, on three tonics) and stacked
              (some chords and moves);
              pitch.is_minor (every set of intervals), pitch.upward (every note set from every root) and
              pitch.reflect (every three notes)
  harmony     Chord.pitch_classes, Chord.name (sharps, flats, a spelled list), on_bass (every chord),
              Key.flats, Key.name, chord_kind, chord_tones, extend, extensions_of (every quality),
              pitch.tones_of (every quality), pitch.chord_notes (every root and quality) and pitch.triad
              (every set of intervals),
              chord_score, best_chord (seeded profiles); BeatChordTracker and KeyTracker driven beat by
              beat on synthetic progressions (chord tones plus noise, bass-only and silent beats, one
              modulation), recording after each beat the chord, the key and what is shown with it (the
              scale chosen, the scale shown and its added notes), and at the end the page's key event;
              NoteStore fed seeded note-on/note-off events in time order (chords struck on and just
              before the beat, held and early-released notes, off-beat notes, quiet velocities, a low
              phantom an octave below a struck bass, notes older than keep_s, with keep_s 12, 3 and 1 s),
              recording each beat's span, struck_low at beat times, a part-beat span and the notes kept
  offchord    OffChordNotes driven on synthetic progressions: set_key, set_chord (with refinements and
              bass-only chords), note_on/note_off (skipped families too), heard and event every 0.25 s,
              with the key's usual scale shown, and with Locrian, altered, Locrian dominant and Lydian
  triads      P, L, R and notes on all 24 chords; run (some words), cycle (every pair of flips, a flip twice
              too, from every chord), cycles, held and leaving (every pair of chords), moved_by, along (-14 to 14);
              S, N, H, R_prime, sharing, region_of (every chord), chord_of and neighbours (the 28 chords of the Cube Dance),
              augmented and holding (every note), half_steps (every pair of the 28), path (every third pair),
              region (the 4 augmented triads), ring, walk (the six orders of P, L, R and three other words) and
              kept_by (the six orders) from every chord, mediant_grade (every pair of chords); the tours: tour_moves,
              tour and is_triad_tour (the guide's five words and four that do not tour, from every chord), met and
              is_tour (some of those, from every 7th chord, and lists too short), tours (from every 11th chord),
              tour_kinds, repeating_tours, least_turn, major_keys and key_stretch (on the tours, from every 5th
              chord); all_half_steps,
              hexatonic, faces (every chord), joined (every pair of notes, from every 5th chord), opposite (each
              of the six notes of the cycle, from every chord); torus_position (every note), torus_note (a from -3
              to 3, b from -4 to 4), torus_cell (every chord); largest_step (every pair of the 28), near (four
              settings of each note's most and the half steps in all, from every chord); octa_notes and
              octa_neighbours (the 27 chords of the ring of P and R cycles), diminished (every note), dim_region
              (the 3 diminished seventh chords), dim_region_of, octatonic, square_faces and far (every chord),
              dim_ring, octa_steps (every pair of the 27), octa_path (every third pair), edge (every pair of notes,
              from every 5th chord); MIRRORS, mirror_of (every pair of notes), mirror and mirror_augmented (every
              pair of notes, every chord), home_mirror, flip_mirror (every chord, each flip); move_between (every
              pair of chords); flips, voice_leading, change_name, change_label, steps_with_fifths, fifth_path and
              fifth_path_names (every pair of chords), fifth_up and fifth_down (every chord), FIFTH_MOVES, changes (every chord),
              the triples of hearsight/utt.py (plus and minus on every two distances, act of each move on every chord,
              mul of every two moves and of a spread of the 288, inv, tau, order and is_schritt of all 288, power,
              of_move of each move and mirror, word of the tours' and other words, commutes_with_mirrors of a fifth of
              the 288, MOVES, RIEMANN),
              MEASURES, distance (every change from every 5th chord, each measure), ranked (every chord, each
              measure); step (every pair of notes), pairings, steps_apart, largest_apart and voices (from a chord of
              every three- and four-note shape on C to every 7th chord of those shapes, and seeded lists of 2 to 6
              notes)
  shapes      chords of any shape (hearsight/shapes.py): tones, notes, name, same_notes, triads_in (every chord of
              every shape), named (every set of 3 and 4 notes holding C), built (every set of 2 to 4 notes holding C, from
              each of its notes), grid_steps, spread, footprint, triangles, lines, ringed, turned and twin (every
              shape), drawn (every named quality, both layouts), mirror and mirror_chord (every shape on 3 roots, every
              mirror), added and flip_union (every triad, each flip), canonical, changes and neighbours (every chord
              of four notes), change (every 5th pair of them), distance and ranked (every 3rd chord, each measure),
              sevenths, key_chord and key_sevenths (every mode on 3 home notes), progression and steps (every
              preset on 3 home notes); modes.borrowing_notes (the four-note chords on C, D and F♯ in every mode)
  regions     the one-octave regions of the pads (hearsight/regions.py): TOUCH, BLOCK, SEEN; note_at (a patch of pads
              in both layouts, on 7 and on 24 notes), connected and is_region (made-up sets: none, one pad, a repeated
              pad or note, two pieces, too few, the block, a row), regions (on 7 notes and on 12 by thirds whole, on
              12 by pads as every 7th region and the count, steps that miss notes, clocks of 3 and 1), same_in_both
              (thirds), groups (each list, none, two apart, the placed ones), and on every 3rd region of the small
              lists and every 41st of the 3,487: at_corner (moved), swaps (and inside the device's pads, placed; and on 3
              notes with steps 0 and 1, where pads that touch can hold one note),
              swap (each swap of some), placements (on the device's pads and on a patch), width, triangles,
              triads_inside (on C and G), copy_of (a patch of pads, for some regions and the made-up sets) and
              period_basis (twelve clocks and steps)
  moves       the chord moves (hearsight/moves.py): tones, letter_steps and family (every quality, every set of
              intervals), notes, bass_note, numeral, spelled and note_names (every chord of the catalogue, in the
              12 major keys for the names), root_moves, root_words, point_holds, common, leads, fits, find,
              by_junction, find_names and name_family (seeded lists of the catalogue's chords and chart names),
              used_qualities and as_json; the reading rules suspended_on_bass and rootless_dominant (every quality
              used and a few more on three roots over every bass, before every next root), readings and held (seeded
              lists of the catalogue's chords and four chart lines); the words of a junction no move covers,
              plain_move (pairs of those chords), plain_by_junction and names_plain_by_junction (the seeded lists
              and chart names above); a minor key: MINOR_FORMS, their root_moves and point_holds, and find,
              by_junction, plain_by_junction, find_names, names_by_junction, names_plain_by_junction told the key
              is minor (the seeded lists and names above, and lists holding the minor forms' chords), each move
              found marked when read from the minor home; bass runs: step_down (every pair of basses), bass_runs,
              names_bass_runs, run_words and plain_by_junction with and without them (the seeded lists and names
              above, and lists whose basses step); tendency tones: tendency_tones (every set of intervals,
              before every root move and none), tendencies (pairs of the chords of the reading rules, and of names
              whose notes are not known), tendencies_by_junction, names_tendencies_by_junction and tendency_words (the
              seeded lists and names above, those holding the minor forms' chords and those whose basses step),
              chord_tendency_words (every pair of the catalogue's chords in three keys, the moves' junctions in 12);
              applied chords: applied_by_chord and names_applied_by_chord without and with the loop (the seeded
              lists and names above, and lists of applied shapes before the catalogue's chords, nested now and
              then), left_chords, applied_words and applied_mark (every kind), chord_applied_words (long and short)
              and chord_left_words (the moves and the minor forms in the 12 keys, the progressions, the shapes);
              the key told minor: applied_by_chord (with and without the loop), names_applied_by_chord and
              _home_left (every kind on chords of five qualities on three roots); a chord applied to a chord not
              next to it: applied_across (line and loop, major and minor) and names_applied_across on the lists
              above and lists of shapes applied across others, left_chords on them, _between, applied_words and
              applied_mark with the chords between, chord_applied_words and chord_left_words on those lists
  variations  another progression from one you have (hearsight/variations.py): RULES; options (each chart in a
              major and a minor key, as a line and as a loop), apply, words and read_back on every option, and
              rotations, on the catalogue's moves and the minor forms at three levels, the progressions and 300
              seeded charts of the catalogue's chords and of every quality on every root, some over one of
              their notes; the ladder (ladder on the same and four loops of triads, key_seventh, ninth_of)
  chord_prior harte_degree, read_harte (Harte labels: shorthands, degree lists, omissions, a bass, odd ones),
              kind_of (every set of intervals), numeral (every root, kind, tonic), name and unname, motion
              (every pair of roots), roots_making; a ChordPrior counted from seeded made-up songs (loops of
              numerals, chords that stay, no-chord gaps, pauses): share, frequency, next and likeliest on every
              numeral and context of one or two, to_json and from_json read back, an empty one; a
              LoopMotionPrior from the shapes of seeded loops: next_change, out_of_slot, to_json, from_json
  pads        pitch, note, mirror and distance on the pads with a and b from -9 to 9 in both layouts,
              circle_of_fifths (every distance), nearest and nearest_note (distances beyond the octave
              too), shape (every quality, a bass note alone and an unknown one); on_device, turn and unturn on
              the same pads, held turned -7 to 7 times, device_pitch, window_notes, span and distinct in every
              setting (span and distinct on other steps too), steps_of; the settings pinned first by name, and
              each setting added since in "pads.later settings" with every function above that takes one;
              line (the six directions, longer steps, no step) and room (every setting); zigzag (two starts,
              every direction and side), strip (the six directions, longer steps, no step) and strips (every setting);
              region_triangles (every fourth pad), band (as strip) and bands (every setting)
  best        best_layout: steps_away, nearby (on and off the device), complete, under_hand and hand_variety (on 12
              and 24 notes), measures, leg and is_tonnetz on every setting and steps from -9 to 9; comes_back on
              steps from -26 to 26 on clocks of 12, 19, 24 and 31 notes
  modes       the seven modes, their chords and tritone, the chords of a major and a minor key, the chords
              listed with every scale shown (key_triads), the
              modes that fit each set of notes, mirror_mode, same_home_mode and home_chord_mirror (every pair of
              notes, three home notes, every mode), mode_from, borrowing (every chord), slide (three loops, one
              borrowed, slides -8 to 8), and every loop of four chords of a mode read from its
              home chord; chain (generators of 12, 19, 24, 31 notes) and chain_step, brighter, changed,
              characteristic, characteristic_chords, relatives, and mixture (the guide's loops and made-up ones on
              three home notes, preferring each mode), MIXTURE_LOOPS; the line of fifths: line_position (four
              clocks), line_degree (-15 to 15), line_low, line_place and line_centre (every set of up to three
              notes, the modes), mode_window, line_windows, line_outside, line_reading (the same loops),
              SECTION_PAIRS
  cadential   key_chords and minimal_sets (every mode, every tonic), holding and is_cadential (every set of C major's
              seven triads, and those sets with a chord from outside, on C, G and A in major and minor), triad_of (every
              quality on two roots), and the tracker (follow, major_or_minor) on seeded progressions in a key with chords
              from outside and chords with no triad, strict, tolerant and majority, with and without min_weight
  schemas     SCHEMAS with their chords, _read (each numeral of theirs), third_family (every quality), _agree (two families
              on two roots), _from_major_home, dressed (every quality after eight), next_in_schemas on made-up charts in
              both kinds of key, with every style, each alone and two; NEXT_COUNTS, _once, _back, word_of, _target,
              count_next on made-up songs, next_chords on the same charts, every style and each alone; borrowed_pull on every
              two of 25 chords
  keypath     tag, borrowed_from (every triad in the seven modes on C, G and A), meant, heard and heard_label (chord
              names and labels), repeated, read (with and without repeats), votes, candidates, and follow (live, two lags,
              with and without hold, with and without rethink) on seeded progressions in four modes, one with a change of key
  chordname   read with both readings of the quality (the same names as reference.parse_name, more
              spellings from chord sheets, each with and without a bass and a "?"); read_label (the
              chord models' labels: every quality word, with and without a bass degree, odd ones) and
              the label tables; pitch.note (every letter in both cases with sharps and flats, and
              what is not a note name)
  reference   parse_name (every root spelling x quality spellings x slash bass, and odd inputs),
              _xml_chord (MusicXML <harmony> elements built in memory), key_from_chords (seeded), family,
              TempoMap and beat_grid (seeded tempo and meter changes), chord_fit, _template, gp_play_order and
              _xml_order (also on every sequence of up to 3 bars of repeat-starts, repeat-ends and endings);
              on files written to a temporary folder: read_musicxml (repeats, endings, a segno, a coda),
              read_midi, read_chart, read_order and load with the chart and with the sheet's chord order
              (place_chart, place_order) on four of the study songs below saved as MIDI with a chords.json
              (the chart starting some bars in, the sheet written with a capo), and without one
  chordfile   every reader on chords.json files written to a temporary folder (all source kinds, a
              song with no file, a form that can't be laid out)
  study       seeded synthetic songs as note lists (bass, block chords, guitar, melody over C Am F G and
              the like in several keys, tempos and 2, 3 or 4 beats a bar; chords struck early, held
              chords, a leading tone, a verse/chorus form with one-off sections, silent bars, uneven
              timing; walking, pedal, fifths and riff basses, a left hand with no bass track), a tiny
              song and a single note: onset_train (summarised), global_period, track_beats,
              beat_profiles (also on odd beat lists), template_scores, label_chords (with and without
              bar positions), find_bars, local_loops, pc_time, colour, voicing, bass_line; analyse
              (tracked, on the exact grid, with a given key) and on its Study: loop, chord_name,
              bar_chart, sections (with names too), bass_role, carriers, with the types of the values
  rhythm      BarTracker (4-beat then 3-beat bars with cues mostly on beat 1; no cue), LoopTracker (loops
              of 6 and 16 beats, one loop then another, silence, beats that never repeat), BeatTracker with
              other settings than the default
  analysis    same_harmony, is_refinement (pairs of chords); the Analyzer fed made-up pieces as note
              events in 20 ms blocks, as the live tool feeds it (five pieces: 4/4, a waltz, a ten-beat
              loop, long chords, two-beat chords; block chords, arpeggio, broken left hand, sparse, off
              the grid; with and without guesses within the beat; the tempo found or given), recording
              after each beat the chord, tempo, bar, loop and key shown and the loop's shape, each chord
              change reported, and the summary at the end; also a piece after a one-beat pickup (bars on
              odd beats)
  band        models/band/live.py, loaded with a stand-in for its model runner: parse, built_on,
              same_triad, richer, find_loop and loop_agreement (seeded roots per beat), label_notes (every
              label), Meter (seeded downbeat flags), BeatGrid (seeded beats, some at half or double tempo, with and without a
              set tempo); the Display fed five made-up pieces as main() feeds it (the chord model's
              labels with one in 12 wrong, the tracker's beats with flags missed and beats dropped, a
              silence, notes adding 9ths) under four settings, recording what it prints, what it sends
              to the page, and its decisions, bars, key, loop and shape at the end; the loop and its shape
              from chords shown with beats of no chord in each cycle
  gm          group (every program, and -1 and 128), programs (each group, some together, none, unknown
              names), reference_family and band_family (every program), the tables; their callers:
              reference.family on every program and None with six track names, and band mode's family
              (models/band/notes.py) on every program, None, -1 and 128, drums or not
  audio       AudioWindow, four (size, hop) pairs fed seeded blocks (empty, one sample, under a hop, a
              hop, several hops, then seeded lengths; restarted halfway), recording each step it yields
              (hops, received, pending, the window) and the state after each block; analysis.feed_live with
              a stand-in note engine (made-up block chords, committed 0.1 s behind what it got) and the
              Analyzer on 0, 1, 319, 320, 321, 4000 samples and 10 s, recording each block the engine got
              and what is yielded (its notes, the time, the chord changes)
  exquis_lights messages (the Exquis lights through the PC: from the notes lit to the notes wanted; edge cases and
              seeded pairs of note sets)
  midi_out    midi_track (no messages, a note, a chord on one tick, seeded messages, ticks out of order;
              with and without a head) and save_midi (files written to a temporary folder, as a hash of
              their bytes; no tracks, several, other ticks a beat)
  worker pipe models/band/worker_pipe.py: frame (float32, lists, float64, ints, no samples), read_frame
              (frames and resets, the end and trailing bytes, a short head, a frame cut short), send
              (what it prints); WorkerClient with a stand-in process (subprocess.Popen replaced): started
              (ready, failing, silent), what its reader hands on and take() gives, reset, stop, play
  ymt3 habits models/band/ymt3_habits.py: held_again (times either side of HELD_S, every kind of program, energy
              ratios either side of FALL, and whether the ratio is asked for), pitch_rise on made-up tones (held and
              fading, struck again, after silence or another pitch, the octave, silence; at the start, the end, inside)
  placement   a placed score against the recording's log (hearsight/placement.py): stroke_pins (seeded made-up piano
              parts on a drifting map, the log late, jittered, missing and mishearing notes, with strays; several
              spans and smoothings; counts that differ, no log), bar_pins (seeded bass strokes, some above middle C),
              log_offsets (two windows, a span), shift_fits and best_shift (seeded counts against their chroma moved,
              on 12 and 24 steps; made-up fits); on files written to a temporary folder: logged, midi_onsets and
              track_strokes (tempo changes, drums, a note_on of velocity 0, a track that isn't there)
Not covered: anything reading audio (the models' notes and labels are replaced by made-up ones, cleaner
than a model's), Guitar Pro and MuseScore files (read_gp, musicxml_for), band mode's main() and its
StreamingBand's work with the models, piano_engine.record_graph (it needs the GPU), WorkerClient's push
(soxr: band mode's environment) and sync (it waits on the clock), the scripts' own helpers, and the
live pages' JavaScript.

Values are stored as plain JSON (ints, strings, lists, dicts; dataclasses as their field dict, sets as
sorted lists, numpy values as Python numbers, floats rounded to 12 decimals; a call that raises stores
the exception's type), so a NewType int or a Literal str stores the same. Compare snapshots made with the
same numpy: float sums can move in the last digits between versions.

Usage:
  uv run scripts/theory_snapshot.py --check               against the committed digests (also the default)
  uv run scripts/theory_snapshot.py --accept              the current behaviour becomes the committed digests
  uv run scripts/theory_snapshot.py --write [FILE]        a snapshot file (default out/theory_snapshot.json.gz)
  uv run scripts/theory_snapshot.py --check FILE          against a snapshot file
      exit code of a check: the number of functions that differ
  The parts run side by side, one process each (the Analyzer's runs cut in 6); SNAPSHOT_WORKERS=N caps the
  processes, and SNAPSHOT_FIRST_DIFFERENCE=1 makes --check stop at the first part that differs (both are
  for scripts/mutation_test.py, which runs several checks at once and only asks whether this one passes).
"""

import argparse
import collections
import contextlib
import dataclasses
import gzip
import hashlib
import importlib.util
import io
import itertools
import json
import math
import multiprocessing
import os
import random
from fractions import Fraction
import subprocess
import sys
import tempfile
import threading
import time
import types
import xml.etree.ElementTree as ET
from pathlib import Path

import mido
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import search_memo  # noqa: E402

search_memo.keep()
from hearsight import (analysis, best_layout, cadential, keypath, waiting, chord_prior, harmony_tree, chordfile, chordname, exquis_lights, gm, harmony, loop_shape, midi_out,  # noqa: E402
                      modes, moves, placement, schemas,
                      offchord, pads, pitch, reference, regions, rhythm, scale_network, scales, shapes, songs, study, theory, triads, utt,
                      variations)
from hearsight.audio_window import AudioWindow  # noqa: E402
from hearsight.webui import events  # noqa: E402
from hearsight.harmony import FLAT_NAMES, SHARP_NAMES, BeatChordTracker, Chord, Key, KeyTracker  # noqa: E402

DEFAULT = ROOT / "out" / "theory_snapshot.json.gz"
DIGESTS = Path(__file__).with_suffix(".digests.json")  # committed: the number of cases and their hash, per function
ACCEPTED = ROOT / "out" / "theory_snapshot.accepted.json.gz"  # the cases behind the digests, kept to show differences
SHOW = 3  # differing cases printed per function

QUALITIES = [q for q in harmony.CHORDS if q != " (bass)"] + list(harmony.EXTENDED)  # basic, then extended
ALL_QUALITIES = sorted(set(harmony.CHORDS) | set(harmony.EXTENDED) | set(theory.SUFFIX) | {"aug7", "xyz"})
KEY_SCALES = [(False, "major"), (True, "minor"), (True, "minor + leading tone")]


# ---------- plain values ----------

def plain(x):
    """`x` as plain JSON data, the same for equal values in any process."""
    if x is None:
        return x
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, str):
        return str.__str__(x)  # a str subclass (Enum, Literal alias) stores its value
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, (float, np.floating)):
        return round(float(x), 12) + 0.0  # + 0.0: no -0.0
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return {f.name: plain(getattr(x, f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, dict):
        if all(isinstance(k, str) for k in x):
            return {str.__str__(k): plain(v) for k, v in x.items()}
        return sorted(([plain(k), plain(v)] for k, v in x.items()), key=canonical)
    if isinstance(x, (set, frozenset)):
        return sorted((plain(v) for v in x), key=canonical)
    if isinstance(x, np.ndarray):
        return plain(x.tolist())
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    raise TypeError(f"no plain form for {type(x).__name__}")


def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def call(f, *args):
    """f's result as plain data, or the type of the exception it raises."""
    try:
        return plain(f(*args))
    except Exception as e:  # noqa: BLE001: a raise is behaviour too
        return {"!raises": type(e).__name__}


def table(inputs, f):
    """[[input, output]] with f(*input) for each input tuple."""
    return [[plain(args), call(f, *args)] for args in inputs]


def key_names(tonic, minor):
    return FLAT_NAMES if Key(tonic, minor).flats else SHARP_NAMES


# ---------- theory ----------

def snap_theory():
    out = {"theory.degree": table(itertools.product(range(12), range(12)), theory.degree),
           "theory.kind": table([(q,) for q in ALL_QUALITIES], theory.kind),
           "theory.numeral": table(itertools.product(range(12), ALL_QUALITIES, range(12)), theory.numeral)}
    # with the scale shown: every scale on every tonic (its pitch classes), and a scale that leaves out the tonic
    shown = [(t, name) for t in range(12) for name in scales.SCALES]
    out["theory.scale_step"] = table([(pc, t, scales.pcs(t, name)) for pc in range(12) for t, name in shown]
                                     + [(pc, 0, [1, 2, 4, 6, 7, 9, 11]) for pc in range(12)], theory.scale_step)
    out["theory.degree scale"] = table([(pc, t, scales.pcs(t, name)) for pc in range(12) for t, name in shown],
                                       theory.degree)
    out["theory.numeral scale"] = table([(r, q, t, scales.pcs(t, name)) for r in range(12) for q in ALL_QUALITIES
                                         for t, name in shown], theory.numeral)
    out["theory.chord_degree"] = table([(r, q, t, scales.pcs(t, name)) for r in range(12) for q in ("", "dim", "dim7", "m7♭5")
                                        for t, name in shown], theory.chord_degree)
    # degree_in, and degree written out, on every scale shown and on made-up sets: seven notes crowded low
    # (a 7th step 9 up, ♭♭7) or high (a 2nd step 6 up, ♯♯♯♯2), seven without the tonic, six, eight
    made_up = [[0, 1, 2, 3, 4, 5, 9], [0, 6, 7, 8, 9, 10, 11], [1, 2, 4, 6, 7, 9, 11], [0, 1, 2, 3, 4, 5],
               [0, 2, 3, 4, 6, 8, 10, 11]]
    out["theory.degree_in"] = table([(pc, t, scales.pcs(t, name)) for pc in range(12) for t, name in shown]
                                    + [(pc, t, [(x + t) % 12 for x in s]) for pc in range(12) for t in (0, 5)
                                       for s in made_up], theory.degree_in)
    out["theory.degree made-up"] = table([(pc, t, [(x + t) % 12 for x in s]) for pc in range(12) for t in (0, 5)
                                          for s in made_up], theory.degree)
    # the chords a scale lists and the moves that keep it: every scale shown, the made-up sets above, and sets a move
    # keeps (the augmented scale, a tritone pair, two diminished sevenths' worth with a note missing, none at all)
    kept = [[0, 3, 4, 7, 8, 11], [0, 6], [0, 1, 6, 7], [0, 3, 6, 9], [0, 3, 6], [], [0, 2, 4, 6, 8, 10, 11]]
    sets = [(t, scales.pcs(t, name)) for t, name in shown] + [(t, [(x + t) % 12 for x in s]) for t in (0, 5)
                                                               for s in made_up + kept]
    out["theory.scale_triads"] = table(sets, theory.scale_triads)
    out["theory.scale_moves"] = table([(s,) for _, s in sets], theory.scale_moves)

    def outside(root, quality, tonic, scale_name, next_root):
        minor = scale_name != "major"
        tones = {(root + i) % 12 for i in harmony.chord_tones(quality)}
        return theory.outside(root, quality, tones, tonic, minor, set(scales.pcs(tonic, scale_name)),
                              key_names(tonic, minor), next_root)

    cases = [(r, q, t, s, n) for r, q, t, (_, s) in itertools.product(range(12), QUALITIES, range(12), KEY_SCALES)
             for n in dict.fromkeys([None, (r + 5) % 12, (r + 1) % 12, t])]
    out["theory.outside"] = table(cases, outside)

    def note_role(pc, root, quality, tonic, scale_name):
        tones = {(root + i) % 12 for i in harmony.chord_tones(quality)}
        return theory.note_role(pc, root, tones, tonic, scale_name != "major", set(scales.pcs(tonic, scale_name)))

    out["theory.note_role"] = table(((pc, r, q, t, s) for pc, r, q, t, (_, s)
                                     in itertools.product(range(12), range(12), QUALITIES, range(12), KEY_SCALES)),
                                    note_role)
    return out


# ---------- loop_shape ----------

def loops():
    """All one-beat four-root loops, then seeded loops [(root, beats)] (some repeated) and edge cases."""
    out = [[(r, 1) for r in roots] for roots in itertools.product(range(12), repeat=4)]
    rng = random.Random(0)
    for _ in range(4000):
        loop = [(rng.randrange(12), rng.randint(1, 8)) for _ in range(rng.randint(2, 6))]
        out.append(loop * rng.choice((1, 1, 2, 3)))
    out += [[], [(0, 4)], [(None, 4), (0, 4), (7, 4)], [(0, 0), (7, 4), (5, 4)], [(0, 4), (0, 4)],
            [(0, 2), (7, -2), (5, 4)], [(0, 3), (7, 3), (5, 3), (9, 3)], [(0, 1)] * 16]
    return out


def snap_loop_shape():
    names = {r: SHARP_NAMES[r] + "m" * (r % 3 == 0) for r in range(12)}  # a dict root -> chord name
    out = {"loop_shape.strong": table(itertools.product(range(12), range(12)), loop_shape.strong)}
    all_loops = loops()
    shapes = [loop_shape.shape(c) for c in all_loops]
    out["loop_shape.slots"] = [[plain(c), call(loop_shape.slots, c)] for c in all_loops]
    out["loop_shape.slots n=3"] = [[plain(c), call(loop_shape.slots, c, 3)] for c in all_loops[20736:]]
    out["loop_shape.cycle"] = [[plain(c), call(loop_shape.cycle, c)] for c in all_loops]
    out["loop_shape.shape"] = [[plain(c), plain(s)] for c, s in zip(all_loops, shapes)]
    out["loop_shape.label"] = [[plain(c), call(loop_shape.label, s)] for c, s in zip(all_loops, shapes)]
    out["loop_shape.describe"] = [[plain(c), call(loop_shape.describe, s, SHARP_NAMES)]
                                  for c, s in zip(all_loops, shapes)]
    out["loop_shape.describe names"] = [[plain(c), call(loop_shape.describe, s, names)]
                                        for c, s in zip(all_loops[20736:], shapes[20736:])]
    # the numerals of the chords it arrives on: every root's, then some roots' only (no key: an empty text)
    numerals = {r: theory.NUMERALS[r].lower() if r % 3 == 0 else theory.NUMERALS[r] for r in range(12)}
    some = {r: numerals[r] if r % 4 else "" for r in range(12)}
    out["loop_shape.describe numerals"] = [[plain([c, which]), call(loop_shape.describe, s, names, given)]
                                           for c, s in zip(all_loops[20736:], shapes[20736:])
                                           for which, given in (("all", numerals), ("some", some))]
    # a cycle with stretches of no chord (root None) and chords of no beats: held, then shape
    rng = random.Random(2)
    gaps = [[(None if rng.random() < 0.25 else rng.randrange(12), rng.randint(0, 8)) for _ in range(rng.randint(1, 6))]
            for _ in range(600)]
    gaps += [[], [(None, 4)], [(None, 2), (0, 2)], [(None, 2), (0, 2), (7, 2), (0, 2)], [(0, 4), (None, 4), (7, 8)],
             [(0, 0), (None, 4), (7, 4)], [(None, 4), (0, 4), (None, 4), (7, 4)]]
    out["loop_shape.held"] = [[plain(c), call(loop_shape.held, c)] for c in gaps]
    out["loop_shape.shape no chord"] = [[plain(c), call(loop_shape.shape, c)] for c in gaps]
    four_roots = list(itertools.product(range(12), repeat=4))
    out["loop_shape.pairings"] = [[plain(r), call(loop_shape.pairings, r)] for r in four_roots]
    out["loop_shape.reorderings"] = [[plain(r), call(loop_shape.reorderings, r)] for r in four_roots]

    # The loop while it plays: the root shown on each beat of a loop played one to four times, some chords a
    # beat or two longer or shorter, some beats with no chord, a chord begun at the end
    rng = random.Random(1)
    heard = []
    for _ in range(600):
        loop = [(rng.randrange(12), rng.randint(1, 8)) for _ in range(rng.randint(1, 9))]
        roots = [r for _ in range(rng.randint(1, 4)) for r, n in loop for _ in range(max(n + rng.choice((0, 0, 0, 1, -1, 2)), 1))]
        heard.append([None if rng.random() < 0.05 else r for r in roots] + [rng.randrange(12)] * rng.randint(0, 3))
    heard += [[], [None], [0], [0, 0, 7, 7], [None, None, 0, 7, 0, 7, 0]]
    out["loop_shape.segments"] = [[plain([r, first]), call(loop_shape.segments, r, first)] for r in heard for first in (0, 5)]
    out["loop_shape.repeating"] = [[plain(r), [call(loop_shape.repeating, loop_shape.segments(r)),
                                               call(loop_shape.repeating, loop_shape.segments(r), [4, 2, 3])]] for r in heard]
    # Tagg's positions: every cycle of 1 to 4 chords over five roots, each as home, then seeded longer ones
    tagg = [(list(c), h) for n in range(1, 5) for c in itertools.product((0, 3, 5, 7, 9), repeat=n) for h in (0, 3, 5, 7, 9)]
    for _ in range(600):
        c = [rng.randrange(12) for _ in range(rng.randint(5, 9))]
        tagg.append((c, rng.choice(c) if rng.random() < 0.9 else rng.randrange(12)))
    tagg += [([], 0), (["C", "F", "G", "G"], "C"), ([0.5, 1.5, 0.5], 0.5)]   # no chord; roots of any kind
    out["loop_shape.positions"] = table(tagg, loop_shape.positions)
    out["loop_shape.positions_line"] = [[plain([c, h, minor]), call(loop_shape.positions_line, c, h, SHARP_NAMES, minor)]
                                        for c, h in tagg[:-2] for minor in (False, True)]
    out["loop_shape.shuttle"] = table(itertools.product(range(12), range(12), (False, True)), loop_shape.shuttle)
    return out


# ---------- scales ----------

def shares(n, seed):
    """Seeded note shares (12, summing to 1): a scale's notes with uneven weights, noise on the others,
    sometimes a note of the scale left out or a note outside it added; a few fully random ones."""
    rng = random.Random(seed)
    names = list(scales.SCALES)
    out = []
    for i in range(n):
        if i % 10 == 9:
            w = [rng.random() for _ in range(12)]
        else:
            tonic, name = rng.randrange(12), rng.choice(names)
            w = [rng.uniform(0, 0.03) for _ in range(12)]
            for pc in scales.pcs(tonic, name):
                w[pc] = rng.uniform(0.2, 1.5) if rng.random() > 0.1 else 0.0
            if rng.random() < 0.3:
                w[rng.randrange(12)] += rng.uniform(0.05, 0.6)
        total = sum(w)
        out.append(np.array([v / total for v in w]))
    return out


def snap_scale_network():
    sn = scale_network
    places = [(p,) for p in sn.PLACES]
    held = [(sn.notes(p), at) for p in sn.PLACES[::7] for at in range(12)] + [(frozenset({0, 1, 2, 3, 4, 5, 6}), 0)]
    return {"scale_network.notes": table(places, sn.notes), "scale_network.home": table(places, sn.home),
            "scale_network.mode_steps": table(itertools.product(sn.FAMILIES, range(7)), sn.mode_steps),
            "scale_network.mode_name": table(places, sn.mode_name),
            "scale_network.brightness": table(itertools.product(sn.FAMILIES, range(7)), sn.brightness),
            "scale_network.brighter": table([(f,) for f in sn.FAMILIES], sn.brighter),
            "scale_network.place_of": table(held, sn.place_of),
            "scale_network.degree_move": table(itertools.product(sn.PLACES, (1, -1, 3)), sn.degree_move),
            "scale_network.transpose": table(itertools.product(sn.PLACES, (7, 5, 1)), sn.transpose),
            "scale_network.one_note": table(places, sn.one_note),
            "scale_network.home_chord": table(places, sn.home_chord),
            "scale_network.notes_changed": table(itertools.product(sn.PLACES[::5], sn.PLACES[::11]), sn.notes_changed)}


def snap_scales():
    names = list(scales.SCALES)
    out = {"scales.pcs": table(itertools.product(range(12), names), scales.pcs),
           "scales.altered": table(itertools.product(range(12), names), scales.altered),
           "scales.cost": table(itertools.product(names, (False, True)), scales.cost),
           "scales.own_scale": table([(False,), (True,)], scales.own_scale),
           # every scale on every tonic in a minor and a major key: the family's shown as the natural minor
           "scales.shown": table(itertools.product(range(12), names, (False, True)), scales.shown)}
    # the form of minor the added notes lean towards, on every scale shown, and on added notes no form adds (the
    # raised 6th alone, the 7th and the leading tone in the wrong order, a ♭2); the words for them, with and without
    shown = [(t, scales.shown(t, n, m)[1]) for t in range(12) for n in names for m in (False, True)]
    others = [(9, [(6, "raised 6th")]), (9, [(8, "leading tone"), (6, "raised 6th")]), (9, [(10, "chromatic")])]
    out["scales.leans"] = table(shown + others, scales.leans)
    out["scales.added_words"] = table([(a, f) for _, a in shown + others for f in (None, *scales.LEANS)],
                                     scales.added_words)
    subsets = [[pc for pc in range(12) if mask >> pc & 1] for mask in range(4096)]
    out["scales.diatonic_parent"] = table(itertools.product(subsets, range(12)), scales.diatonic_parent)
    out["scales.major_on"] = table([(p,) for p in range(12)], scales.major_on)
    out["pitch.is_minor"] = table([(s,) for s in subsets], pitch.is_minor)
    out["pitch.upward"] = table(itertools.product(subsets, range(12)), pitch.upward)
    out["pitch.reflect"] = table(itertools.product(range(12), range(12), range(12)), pitch.reflect)
    # the name of every set of notes as a scale, on two tonics (with and without the tonic among them)
    out["scales.named"] = table(itertools.product((0, 7), subsets), scales.named)

    def spell(tonic, name, parent, flats):
        return scales.spell(scales.pcs(tonic, name), flats, SHARP_NAMES, FLAT_NAMES, tonic, parent)

    out["scales.spell"] = table(itertools.product(range(12), names, range(12), (False, True)), spell)
    bases = [letter + acc for letter in scales.LETTERS for acc in ("", "♭", "♯")]
    out["scales.root_names"] = table([(r, q, t, scales.pcs(t, m), FLAT_NAMES if t in (1, 3, 5, 8, 10) else SHARP_NAMES)
                                      for r in range(12) for q in ("", "dim7", "m7♭5") for t in range(12) for m in ("major", "minor")],
                                     scales.root_names)
    out["scales.degree_name"] = table(itertools.product(range(12), bases, range(1, 8)), scales.degree_name)

    rng = random.Random(0)
    sample = shares(300, 0)
    out["scales.denoise"] = [[plain(s), call(scales.denoise, s)] for s in sample]
    score = []
    for s in sample[:150]:
        tonic, heard_s = rng.randrange(12), rng.choice((0.0, 20.0, 90.0))
        for name, minor in itertools.product(names, (False, True)):
            score.append([plain([s, tonic, name, heard_s, minor]), call(scales.score, s, tonic, name, heard_s, minor)])
    out["scales.score"] = score
    choose = []
    for s in shares(600, 1):
        for minor in (False, True):
            tonic, heard_s = rng.randrange(12), rng.choice((0.0, 5.0, 30.0, 60.0, 200.0))
            choose.append([plain([s, tonic, minor, heard_s]), call(scales.choose, s.tolist(), tonic, minor, heard_s)])
    out["scales.choose"] = choose
    out["scales.symmetric"] = table([(n,) for n in scales.SYMMETRIC], scales.symmetric)
    out["scales.symmetric_named"] = table(itertools.product((0, 3, 7), [[n for n in range(12) if mask >> n & 1]
                                                                       for mask in range(0, 1 << 12, 3)]),
                                          scales.symmetric_named)
    chords = [scales.AUGMENTED_TRIAD, scales.DIMINISHED_SEVENTH, pitch.CHORDS[""], ()]
    moves = [(), (0,), (0, 11), (0, 1, 2), (5, 5), tuple(range(12))]
    out["scales.stacked"] = table(itertools.product(chords, moves), scales.stacked)
    return out


# ---------- harmony ----------

def profiles(n, seed):
    """Seeded normalized profiles with a bass: a chord's tones with uneven weights and some noise, every
    fifth one random; the bass the root, another chord tone, any note or none."""
    rng = random.Random(seed)
    out = []
    for i in range(n):
        if i % 5 == 4:
            w = np.array([rng.random() ** 2 for _ in range(12)])
            bass = rng.choice([None, rng.randrange(12)])
        else:
            root, quality = rng.randrange(12), rng.choice(harmony.MATCHED)
            tones = [(root + iv) % 12 for iv in harmony.CHORDS[quality]]
            w = np.zeros(12)
            for pc in tones:
                w[pc] = rng.uniform(0.3, 1.5)
            for _ in range(rng.randint(0, 4)):
                w[rng.randrange(12)] += rng.uniform(0, 0.4)
            bass = rng.choice([root, root, rng.choice(tones), rng.randrange(12), None])
        out.append((w / w.sum(), bass))
    return out


def chord_quality(text):
    """('A', 'm') -> (9, 'm'): a root in sharps or flats and a quality of harmony.CHORDS."""
    n = 2 if text[1:2] in ("♯", "♭") else 1
    return (SHARP_NAMES + FLAT_NAMES).index(text[:n]) % 12, text[n:]


PROGRESSIONS = ["C Am F G", "Am F C G", "C G Am F", "Dm7 G7 Cmaj7 C", "Am Dm E7 Am", "C B♭ F C", "E F G F",
                "Cm A♭ E♭ B♭"]


def beats(progression, shift, bars, rng):
    """One synthetic beat sequence: [(profile, bass, any_struck, upper_struck, at_start)], 4 beats a chord.
    Most beats have the chord's tones (bass on the root or another tone) and some noise; a few have only
    the bass, a strong passing note, or silence."""
    chords = [chord_quality(c) for c in progression.split()]
    out = []
    for bar in range(bars):
        root, quality = chords[bar % len(chords)]
        root = (root + shift) % 12
        tones = [(root + iv) % 12 for iv in harmony.CHORDS[quality]]
        for b in range(4):
            p, kind = np.zeros(12), rng.random()
            bass = root if rng.random() < 0.85 else rng.choice(tones)
            if kind < 0.04:
                out.append((p, None, False, False, b == 0))
                continue
            if kind < 0.12:
                p[bass] = rng.uniform(0.4, 1.2)
                out.append((p, bass, True, False, b == 0))
                continue
            for pc in tones:
                p[pc] += rng.uniform(0.4, 1.2)
            p[bass] += rng.uniform(0.2, 0.6)
            for _ in range(rng.randint(0, 3)):
                p[rng.randrange(12)] += rng.uniform(0, 0.25)
            if kind > 0.92:
                p[rng.randrange(12)] += rng.uniform(0.6, 1.2)
            out.append((p, bass, True, True, b == 0))
    return out


def tracker_runs():
    """[(label, beats)]: each progression in three keys, and one that modulates up a whole step."""
    rng = random.Random(0)
    runs = [(f"{p} +{shift}", beats(p, shift, 20, rng)) for p in PROGRESSIONS for shift in (0, 3, 7)]
    runs.append(("C Am F G +0 then +2", beats("C Am F G", 0, 24, rng) + beats("C Am F G", 2, 24, rng)))
    return runs


def drive_trackers(run):
    chords, keys = BeatChordTracker(), KeyTracker()
    out = []
    for i, (profile, bass, struck, upper, at_start) in enumerate(run):
        t = 0.5 * i
        changed = chords.on_beat(profile, bass, struck, upper, at_start)
        keys.add_beat(profile, chords.chord, t)
        out.append(plain({"changed": changed, "chord": chords.chord,
                          "chord_name": chords.chord.name(names=keys.names) if chords.chord else None,
                          "key": keys.key, "estimate": keys.estimate, "changes": keys.changes,
                          "tonality": keys.tonality(), "scale": keys.scale, "altered": keys.altered,
                          "added": keys.added, "leans": keys.leans, "choice": keys.choice,
                          "choice_minor": keys.choice_minor,
                          "names": keys.names, "scale_text": keys.scale_text(), "home": keys.home(),
                          "notes_heard": keys.notes_heard()}))
    out.append(plain(events.key_event(keys, 0.5 * len(run))))   # the page's key event at the end
    return out


def snap_harmony():
    basic = list(harmony.CHORDS)
    out = {"harmony.Chord.pitch_classes": table(itertools.product(range(12), basic),
                                                lambda r, q: Chord(r, q, r).pitch_classes)}
    spelled = scales.spell(scales.pcs(7, "minor + leading tone"), True, SHARP_NAMES, FLAT_NAMES, 7, 10)
    out["harmony.Chord.name"] = table(
        itertools.product(range(12), basic, range(12), ("sharps", "flats", "spelled")),
        lambda r, q, b, how: Chord(r, q, b).name(flats=how == "flats", names=spelled if how == "spelled" else None))
    out["harmony.on_bass"] = table(itertools.product(range(12), basic, range(12)),
                                   lambda r, q, b: harmony.on_bass(Chord(r, q, b)))
    keys = list(itertools.product(range(12), (False, True)))
    out["harmony.Key.flats"] = table(keys, lambda t, m: Key(t, m).flats)
    out["harmony.Key.name"] = table(keys, lambda t, m: Key(t, m).name())
    out["harmony.chord_kind"] = table([(q,) for q in ALL_QUALITIES], harmony.chord_kind)
    out["harmony.chord_tones"] = table([(q,) for q in ALL_QUALITIES], harmony.chord_tones)
    out["pitch.tones_of"] = table([(q,) for q in ALL_QUALITIES], pitch.tones_of)
    out["pitch.chord_notes"] = table(itertools.product(range(12), ALL_QUALITIES), pitch.chord_notes)
    out["pitch.triad"] = table([([i for i in range(12) if mask >> i & 1],) for mask in range(4096)], pitch.triad)
    out["harmony.extensions_of"] = table([(q,) for q in ALL_QUALITIES], harmony.extensions_of)
    heard = [[iv for k, iv in enumerate(harmony.EXTENSION_INTERVALS) if mask >> k & 1] for mask in range(16)]
    out["harmony.extend"] = table(itertools.product(ALL_QUALITIES, heard), harmony.extend)

    rng = random.Random(0)
    sample = profiles(400, 0)
    score = []
    for p, bass in sample[:100]:
        for r, q in itertools.product(range(12), harmony.MATCHED):
            b = bass if rng.random() < 0.7 else rng.randrange(12)
            score.append([plain([p, r, q, b]), call(harmony.chord_score, p, r, q, b)])
    out["harmony.chord_score"] = score
    out["harmony.best_chord"] = [[plain([p, bass]), call(harmony.best_chord, p, bass)] for p, bass in sample]
    out["harmony.trackers"] = [[[label, i], state] for label, run in tracker_runs()
                               for i, state in enumerate(drive_trackers(run))]
    out["harmony.NoteStore"] = [[[label, i], state] for label, keep_s, beat_s, seed in NOTE_STORE_RUNS
                                for i, state in enumerate(drive_note_store(keep_s, beat_s, seed))]
    return out


Event = collections.namedtuple("Event", "kind pitch velocity time")  # as live_piano.NoteEvent
NOTE_STORE_RUNS = [("keep 12 s, beat 0.5 s", 12.0, 0.5, 0), ("keep 12 s, beat 0.43 s", 12.0, 0.43, 1),
                   ("keep 12 s, beat 0.7 s", 12.0, 0.7, 2), ("keep 3 s, beat 0.5 s", 3.0, 0.5, 3),
                   ("keep 1 s, beat 0.6 s", 1.0, 0.6, 4)]


def note_events(beat_s, n_beats, rng):
    """Seeded note-on/note-off events over `n_beats` beats, in time order: a chord struck near each beat
    (sometimes a little before it), notes held for several beats or never released, notes released early,
    off-beat notes, a quieter phantom an octave below a struck bass note, quiet velocities (below 20),
    re-strikes of a held pitch, releases of notes never struck, and silent stretches."""
    events = []
    for i in range(n_beats):
        t = beat_s * i
        if i % 17 in (15, 16):
            continue  # a silent stretch: only held notes ring on
        root = rng.randrange(12)
        quality = rng.choice(harmony.MATCHED)
        bass = 36 + root + 12 * rng.randint(0, 1)
        struck = [bass] + [60 + (root + iv) % 12 for iv in harmony.CHORDS[quality]][:rng.randint(1, 4)]
        if rng.random() < 0.25:
            struck = struck[1:]  # no bass note this beat
        for p in struck:
            on = t + rng.uniform(-0.1, 0.06)
            events.append(Event("on", p, rng.choice((rng.randint(1, 19), rng.randint(20, 127))), on))
            length = rng.choice((0.05, 0.2, beat_s * 0.9, beat_s * 2.5, beat_s * 6, None))
            if length is not None:
                events.append(Event("off", p, 0, on + length))
        if struck and struck[0] < 60 and rng.random() < 0.3:  # phantom an octave below, quieter
            on = t + rng.uniform(-0.02, 0.02)
            events.append(Event("on", struck[0] - 12, rng.randint(5, 60), on))
            events.append(Event("off", struck[0] - 12, 0, on + rng.uniform(0.1, 1.0)))
        for _ in range(rng.randint(0, 3)):  # off-beat notes: passing notes, melody eighths, low ones too
            on = t + beat_s * rng.uniform(0.2, 0.95)
            p = rng.choice((rng.randint(40, 54), rng.randint(55, 84)))
            events.append(Event("on", p, rng.randint(10, 127), on))
            if rng.random() < 0.8:
                events.append(Event("off", p, 0, on + rng.uniform(0.02, 1.5)))
        if rng.random() < 0.1:
            events.append(Event("off", rng.randint(30, 90), 0, t + rng.uniform(0, beat_s)))  # never struck
    return sorted(events, key=lambda e: (e.time, e.kind != "off", e.pitch))


def drive_note_store(keep_s, beat_s, seed):
    """NoteStore fed in time order as the live engine does (events arriving a little after they happen,
    `now` up to a beat ahead), recording per beat span(previous beat, beat), struck_low at the previous
    beat (default and wider windows), a span of the beat heard so far, and how many notes are kept."""
    rng = random.Random(seed)
    n_beats = 70
    events = note_events(beat_s, n_beats, rng)
    store = harmony.NoteStore(keep_s)
    out, k = [], 0
    for i in range(1, n_beats + 1):
        t0, t1 = beat_s * (i - 1), beat_s * i
        now = t1 + rng.uniform(0.0, 0.15)
        first = k
        while k < len(events) and events[k].time <= now:
            k += 1
        store.add(events[first:k], now)
        out.append(plain({"now": now, "span": store.span(t0, t1), "struck_low": store.struck_low(t0),
                          "struck_low t1": store.struck_low(t1), "struck_low wide": store.struck_low(t0, 0.25),
                          "partial": store.span(t1, now) if now - t1 > 0.05 else None, "kept": len(store.notes)}))
    return out


# ---------- offchord ----------

def drive_offchord(progression, shift, rng, scale_name=None):
    """OffChordNotes through one progression, 2 s a chord: chord tones on every beat, extra notes from
    several families (voice and drums are skipped by the class), a refinement or a bass-only chord now
    and then, no key for the first chord. Records heard() and event() every 0.25 s. The scale shown is
    the key's usual one, or `scale_name` on the first chord's root."""
    oc = offchord.OffChordNotes()
    chords = [chord_quality(c) for c in progression.split()] * 2
    tonic, minor = (chords[0][0] + shift) % 12, chords[0][1] in ("m", "m7")
    scale = scales.pcs(tonic, scale_name or ("minor + leading tone" if minor else "major"))
    out, key = [], 0
    for i, (root, quality) in enumerate(chords):
        root, t0 = (root + shift) % 12, 2.0 * i
        extra = rng.sample(range(12), 3)  # the notes added over this chord: some come back, and count
        if i == 1:
            oc.set_key(tonic, scale, key_names(tonic, minor))
        if rng.random() < 0.1:
            oc.set_chord(SHARP_NAMES[root], root, " (bass)", [root], t0)
        else:
            pcs = [(root + iv) % 12 for iv in harmony.CHORDS[quality]]
            oc.set_chord(SHARP_NAMES[root] + quality, root, quality, pcs, t0)
            if rng.random() < 0.2:  # refined a beat later (G -> G7), keeps its start
                pcs7 = sorted(set(pcs) | {(root + 10) % 12})
                oc.set_chord(SHARP_NAMES[root] + quality + "7", root, quality + "7", pcs7, t0 + 0.5, refines=True)
        for step in range(8):
            now = t0 + 0.25 * step
            if step % 2 == 0:
                for iv in harmony.CHORDS[quality]:
                    key += 1
                    oc.note_on(key, 60 + (root + iv) % 12, now, offset=now + 0.4)
            if rng.random() < 0.5:
                key += 1
                family = rng.choice(("keys", "keys", "guitar", "bass", "voice", "drums"))
                pitch = 12 * rng.randint(4, 6) + rng.choice(extra)
                oc.note_on(key, pitch, now + rng.uniform(-0.1, 0.1), family=family)
                if rng.random() < 0.7:
                    oc.note_off(key, now + rng.uniform(0.1, 1.0))
            heard = call(oc.heard, now) if oc.chord is not None else None
            out.append(plain({"now": now, "heard": heard, "event": call(oc.event, now)}))
    return out


def snap_offchord():
    rng = random.Random(0)
    out = {"offchord.OffChordNotes": [[[f"{p} +{shift}", i], state] for p in PROGRESSIONS for shift in (0, 5)
                                      for i, state in enumerate(drive_offchord(p, shift, rng))]}
    # scales that name the note half an octave above the tonic, and a chord on it, otherwise: ♭5 and ♭V in the
    # first three, ♯4 and ♯IV in Lydian
    rng = random.Random(1)
    out["offchord.OffChordNotes other scales"] = [
        [[f"{p} {name}", i], state] for p in ("C Am F G", "Cm G♭ D♭ Cm", "C F♯ G C")
        for name in ("Locrian", "altered", "Locrian dominant", "Lydian") for i, state in enumerate(drive_offchord(p, 0, rng, name))]
    return out


# ---------- reference ----------

PARSE_QUALITIES = ["", "m", "min", "-", "M", "maj", "Maj", "Δ", "7", "maj7", "M7", "Δ7", "ma7", "m7", "min7", "-7",
                   "mM7", "mmaj7", "m(maj7)", "6", "m6", "69", "6/9", "m69", "9", "maj9", "m9", "11", "maj11", "m11",
                   "13", "maj13", "m13", "dim", "°", "o", "dim7", "°7", "o7", "m7b5", "m7♭5", "m7-5", "ø", "ø7",
                   "min7b5", "aug", "+", "aug7", "+7", "7#5", "sus", "sus2", "sus4", "7sus4", "9sus4", "2", "4",
                   "5", "add9", "add2", "madd9", "m(add9)", "7b9", "7#9", "7(#11)", "maj7#11", "13b9", "alt"]
# Spellings chord sheets use, read by chordname.read only (reference.parse_name's cases stay as they were)
MORE_QUALITIES = ["7sus2", "sus2sus4", "7add6", "7sus4(9)", "7sus4(9)add6", "m7add4", "madd4", "add4", "add4,9", "add11",
                  "m7b5(11)", "maj7add4", "dim6", "6add9", "maj9#11", "maj13", "6/9"]


def snap_reference():
    roots = [letter + acc for letter in "ABCDEFG" for acc in ("", "#", "b", "♯", "♭")]
    names = [r + q + b for r in roots for q in PARSE_QUALITIES for b in ("", "/E", "/Bb", "/F♯")]
    odd = ["N.C.", "N", "NC", "", " ", "X", "C6/9", "H7", "c", "Cb", "B#", "E#m", "Fb", "C##", "Cbb", "C/", "C/H",
           "C/E/G", " Am7 ", "Am7?", "A m", "Am7/G#", "C(add9)", "Csus4/G", "G7/B", "Bbmaj7/D", "Dbm(maj7)", "x"]
    out = {"reference.parse_name": table([(n,) for n in names + odd], reference.parse_name)}

    def parts(name):
        c = chordname.read(name)
        return c and [c, c.text, c.kind, c.seventh, c.named, c.scored_kind, c.extensions]

    more = [r + q + b + g for r in ("C", "F#", "Bb", "E♭") for q in PARSE_QUALITIES + MORE_QUALITIES
            for b in ("", "/G") for g in ("", "?")]
    out["chordname.read"] = table([(n,) for n in names + odd + more + ["C6/9/E", "C/9", "C?", "C??", "C (bass)"]], parts)

    marks = [m * n for m in ("#", "b", "♯", "♭") for n in range(1, 4)] + ["", "#b", "♯♭", "b#b"]
    out["pitch.note"] = table([(letter + m,) for letter in "ABCDEFGabcdefg" for m in marks]
                              + [(n,) for n in ("", " ", "H", "h", "C#m", "Am", "C major", " C", "C ", "N", "X", "none", "1")],
                              pitch.note)

    def label_parts(label):
        c = chordname.read_label(label)
        return c and [c, c.named, c.bass_note]

    words = sorted(set(chordname.LABEL_SHOWN) | {"sus4(b7)", "maj(9)", "maj6(9)", "min(9)", "9", "min9", "maj7(#11)", "5", ""})
    basses = ["", "/1", "/b2", "/2", "/b3", "/3", "/4", "/b5", "/#4", "/5", "/b6", "/6", "/b7", "/7", "/9", "/#11", "/b13",
              "/x", "/"]
    labels = [f"{r}:{w}{b}" for r in ("C", "F#", "Bb", "Cb", "E##") for w in words for b in basses]
    labels += [r + b for r in ("C", "F#", "Bb") for b in basses] + ["N", "X", "", "C:", "c:min", "H:maj", "C#m", ":maj", "C:maj:7"]
    out["chordname.read_label"] = table([(label,) for label in labels], label_parts)
    out["chordname label tables"] = [[name, plain(getattr(chordname, name))]
                                     for name in ("LABEL_QUALITY", "LABEL_SHOWN", "LABEL_TONES", "LABEL_BUILT_ON", "DEGREE_STEPS")]

    def harmony_xml(step, alter, kind, text=None, bass=None, degrees=()):
        h = ET.Element("harmony")
        if step is not None:
            root = ET.SubElement(h, "root")
            ET.SubElement(root, "root-step").text = step
            if alter:
                ET.SubElement(root, "root-alter").text = str(alter)
        if kind is not None:
            k = ET.SubElement(h, "kind", {"text": text} if text is not None else {})
            k.text = kind
        for value, alt, typ in degrees:
            d = ET.SubElement(h, "degree")
            ET.SubElement(d, "degree-value").text = value
            ET.SubElement(d, "degree-alter").text = alt
            ET.SubElement(d, "degree-type").text = typ
        if bass is not None:
            b = ET.SubElement(h, "bass")
            ET.SubElement(b, "bass-step").text = bass[0]
            if bass[1]:
                ET.SubElement(b, "bass-alter").text = bass[1]
        return h

    rng = random.Random(0)
    xml_cases = [harmony_xml(s, a, k) for k in list(reference.XML_KINDS) + ["none", "other", " major "]
                 for s in "CDEFGAB" for a in (-1, 0, 1)]
    xml_cases += [harmony_xml("C", 0, "other", text=t) for t in ("m7#5", "", "7alt")]
    xml_cases += [harmony_xml(None, 0, "major"), harmony_xml("C", 0, None), harmony_xml("D", "-1.0", "minor")]
    for _ in range(200):
        degrees = [(rng.choice(("9", "11", "13", "5")), rng.choice(("0", "-1", "1", "")),
                    rng.choice(("add", "alter", "subtract"))) for _ in range(rng.randint(0, 2))]
        bass = (rng.choice("CDEFGAB"), rng.choice(("", "0", "1", "-1"))) if rng.random() < 0.6 else None
        kind = rng.choice(list(reference.XML_KINDS))
        xml_cases.append(harmony_xml(rng.choice("CDEFGAB"), rng.choice((-1, 0, 1)), kind, bass=bass, degrees=degrees))
    out["reference._xml_chord"] = [[ET.tostring(h, encoding="unicode"), call(reference._xml_chord, h)]
                                   for h in xml_cases]

    kinds = [("maj", ""), ("min", ""), ("maj", "7"), ("min", "7"), ("dim", ""), ("dim", "m7♭5"), ("aug", ""),
             ("sus", ""), ("5", "")]
    key_cases = []
    for i in range(500):
        t, spans = 0.0, []
        for _ in range(rng.randint(0, 8)):
            root, (kind, seventh) = rng.randrange(12), rng.choice(kinds)
            length = rng.choice((1.0, 2.0, 2.5, 4.0))
            spans.append((t, t + length, reference.RefChord(root, kind, seventh, f"{root}{kind}{seventh}")))
            t += length
        sig = None if i % 3 else rng.randint(-6, 6)
        key_cases.append([plain([spans, sig]), call(reference.key_from_chords, spans, sig)])
    out["reference.key_from_chords"] = key_cases
    return out


# ---------- chordfile ----------

CHORDS_JSON = {
    "format": 1,
    "form": ["intro", "verse", "chorus", "verse", "chorus"],
    "sources": [
        {"id": "community", "url": "", "validated": False, "sections": [
            {"name": "intro", "bpm": 100, "beats_per_bar": 4, "keys": [{"tonic": "A", "scale": "minor", "beat": 1}],
             "chords": [{"name": "Am", "beats": 4, "beat": 1}, {"name": "F", "beats": 4, "beat": 5}]},
            {"name": "verse", "bpm": 100, "beats_per_bar": 4,
             "keys": [{"tonic": "A", "scale": "minor", "beat": 1}, {"tonic": "C", "scale": "major", "beat": 9}],
             "chords": [{"name": "Am", "beats": 2, "beat": 1}, {"name": "Dm7", "beats": 2, "beat": 3},
                        {"name": "E7/G#", "beats": 4, "beat": 5}, {"name": "C", "beats": 8, "beat": 9}]},
            {"name": "chorus", "bpm": 100, "beats_per_bar": 4, "chords": [
                {"name": "F", "beats": 4, "beat": 1}, {"name": "G", "beats": 4, "beat": 5},
                {"name": "Cmaj7?", "beats": 4, "beat": 9}, {"name": "N", "beats": 4, "beat": 13}]}]},
        {"id": "heard", "sections": [{"name": "outro", "chords": [{"name": "Am", "beats": 8, "beat": 1}]}]},
        {"id": "chart", "bpm": 100, "beats_per_bar": 4, "bar_times": [0.5, 2.9, 5.3, 7.7], "validated": True,
         "sections": [{"name": "song", "chords": [
             {"name": "Am", "bar": 1, "beats": 4}, {"name": "F", "bar": 2, "at": 0, "beats": 2},
             {"name": "G", "bar": 2, "at": 2, "beats": 2}, {"name": "X", "bar": 3, "beats": 4},
             {"name": "C6/9", "bar": 4, "at": 1.5, "beats": 2.5}]}]},
        {"id": "sheet", "capo": 2, "sections": [
            {"name": "Verse 1", "chords": [{"name": "Am"}, {"name": "F"}, {"name": "C"}, {"name": "G"}]},
            {"name": "Chorus", "chords": [{"name": "F"}, {"name": "G"}, {"name": "Am"}]}]},
        {"id": "typed", "raw": "verse: Am F C G"},
        {"id": "placed", "chords": [{"bar": 1, "at": 0, "beats": 4, "name": "Am"},
                                    {"bar": 2, "at": 0, "beats": 2, "name": "F", "guess": True},
                                    {"bar": 2, "at": 2, "beats": 2, "name": "G", "guess": False}],
         "edits": []},
    ],
}
# Only a heard source, and a form naming a section that has no chords in beats
HEARD_ONLY = {"format": 1, "form": ["verse", "bridge"], "sources": [
    {"id": "heard", "sections": [
        {"name": "verse", "keys": [{"tonic": "E", "scale": "Phrygian dominant", "beat": 1}],
         "chords": [{"name": "E", "beats": 8, "beat": 1}, {"name": "F", "beats": 8, "beat": 9}]},
        {"name": "bridge", "chords": []}]}]}


def snap_chordfile(scratch):
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        folders = {"full": Path(tmp) / "full", "heard_only": Path(tmp) / "heard_only", "none": Path(tmp) / "none"}
        for name, data in (("full", CHORDS_JSON), ("heard_only", HEARD_ONLY)):
            folders[name].mkdir()
            (folders[name] / chordfile.FILE).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        folders["none"].mkdir()
        files = {"full/chords.json": folders["full"] / chordfile.FILE, "full": folders["full"],
                 "none": folders["none"]}
        out = {}
        for fn in (chordfile.load, chordfile.sections, chordfile.keys, chordfile.has_chart, chordfile.order,
                   chordfile.timeline, chordfile.placed):
            out[f"chordfile.{fn.__name__}"] = [[label, call(fn, f)] for label, f in folders.items()]
        out["chordfile.placed guesses"] = [[label, call(chordfile.placed, f, True)] for label, f in folders.items()]
        for fn in (chordfile.chart, chordfile.bar_times):
            out[f"chordfile.{fn.__name__}"] = [[label, call(fn, f)] for label, f in files.items()]
        data = chordfile.load(folders["full"])
        out["chordfile.source"] = [[i, call(chordfile.source, data, i)]
                                   for i in ("community", "heard", "chart", "sheet", "typed", "placed", "other")]
        return out


# ---------- study ----------

StudyNote = collections.namedtuple("StudyNote", "onset offset pitch velocity track family")  # as reference.Note
# A synthetic song: sections of (progression, bars, bass style), the key shift, tempo, beats per bar, the
# parts played and the oddities (chords struck half a beat early, silent bars, timing jitter in seconds)
STUDY_SONGS = [
    {"name": "pop 4/4", "sections": [("C Am F G", 8, "roots")], "shift": 0, "bpm": 100, "per_bar": 4,
     "parts": ("bass", "piano", "guitar arpeggio", "voice"), "sync": True, "jitter": 0.01, "silent": ()},
    {"name": "minor 3/4", "sections": [("Am Dm E7 Am", 8, "fifths")], "shift": 2, "bpm": 90, "per_bar": 3,
     "parts": ("bass", "piano", "synth lead"), "sync": False, "jitter": 0.005, "silent": ()},
    {"name": "form", "sections": [("Fmaj7 G", 4, "roots"), ("C Am F G", 8, "walking"), ("F G C C", 8, "roots"),
                                  ("C Am F G", 8, "walking"), ("F G C C", 8, "roots"), ("Dm7 E7", 8, "riff"),
                                  ("B♭ F", 8, "roots"), ("F G C C", 8, "roots"), ("C", 2, "roots")],
     "shift": 7, "bpm": 120, "per_bar": 4, "parts": ("bass", "piano", "guitar dyads", "voice"), "sync": True,
     "jitter": 0.02, "silent": (39,)},
    {"name": "two-beat bars", "sections": [("C G Am F", 24, "pedal")], "shift": 9, "bpm": 140, "per_bar": 2,
     "parts": ("left hand", "piano add9"), "sync": False, "jitter": 0.0, "silent": tuple(range(8, 16))},
    {"name": "riff", "sections": [("Am F C G", 8, "riff"), ("Am7 Dm7 G7 Cmaj7", 8, "riff")], "shift": 4, "bpm": 76,
     "per_bar": 4, "parts": ("bass", "guitar dyads", "synth lead", "piano"), "sync": True, "jitter": 0.015,
     "silent": (5,)},
]
WALK = (0, 2, 4, 5)  # a walking bass's steps above the root, then a half step below the next chord's root


def study_song(song, rng):
    """Notes of one synthetic song (StudyNote, in no particular order) and its exact grid (beat times, beat
    in bar, beats per bar)."""
    beat, per_bar, tonic = 60 / song["bpm"], song["per_bar"], song["shift"]
    bars = [(c, style) for prog, n, style in song["sections"] for c in itertools.islice(itertools.cycle(prog.split()), n)]
    notes = []

    def add(t, length, pitch, velocity, track, family):
        t = max(t + rng.gauss(0, song["jitter"]), 0.0) if song["jitter"] else t
        notes.append(StudyNote(round(t, 4), round(t + length, 4), pitch, velocity, track, family))

    for i, (name, style) in enumerate(bars):
        t0 = 0.5 + i * per_bar * beat
        if i in song["silent"]:
            continue
        root, quality = chord_quality(name)
        root = (root + tonic) % 12
        tones = [(root + iv) % 12 for iv in harmony.CHORDS[quality]]
        nxt = (chord_quality(bars[(i + 1) % len(bars)][0])[0] + tonic) % 12
        early = song["sync"] and i % 2 == 1 and i + 1 < len(bars)  # the next chord struck half a beat early
        for part in song["parts"]:
            vel = rng.randint(50, 110)
            if part in ("bass", "left hand"):
                fam, track = ("bass", "bass") if part == "bass" else ("keys", "piano left")
                low = 36 + root
                for b in range(per_bar):
                    if style == "pedal":
                        if b == 0:
                            add(t0, per_bar * beat * 0.95, 36 + tonic, vel, track, fam)
                        continue
                    if style == "roots":
                        p = low + (12 if b % 2 and rng.random() < 0.4 else 0)
                    elif style == "fifths":
                        p = low + (7 if b % 2 else 0)
                    elif style == "walking":
                        p = low + WALK[b % 4] if b < per_bar - 1 else 36 + (nxt + 11) % 12
                    else:  # riff: chord tones and passing notes on eighths
                        for h in range(2):
                            p = low + rng.choice((0, 0, 3 if quality.startswith("m") else 4, 7, 2, 5, 10))
                            add(t0 + (b + 0.5 * h) * beat, 0.45 * beat, p, vel, track, fam)
                        continue
                    add(t0 + b * beat, 0.9 * beat, p, vel, track, fam)
            elif part.startswith("piano"):
                chord_notes = [60 + pc for pc in tones]
                if part == "piano add9":
                    chord_notes.append(62 + root)
                if quality == "" and rng.random() < 0.3:  # a 7th or a major 7th over a triad
                    chord_notes.append(60 + (root + (10 if rng.random() < 0.5 else 11)) % 12)
                hits = [0] if per_bar < 4 else [0, 2]
                for b in hits:
                    length = (per_bar - b) * beat * 0.9 if b or per_bar < 4 else 2 * beat * 0.9
                    if early and b == hits[-1]:
                        length = (per_bar - b - 0.5) * beat
                    for p in chord_notes:
                        add(t0 + b * beat, length, p, vel, "piano", "keys")
                if early:
                    for iv in harmony.CHORDS[chord_quality(bars[i + 1][0])[1]]:
                        add(t0 + (per_bar - 0.5) * beat, 0.5 * beat, 60 + (nxt + iv) % 12, vel, "piano", "keys")
            elif part == "guitar arpeggio":
                for e in range(2 * per_bar):
                    add(t0 + 0.5 * e * beat, 0.5 * beat, 52 + (tones[e % len(tones)] - 4) % 12, vel, "guitar", "guitar")
            elif part == "guitar dyads":
                for b in range(per_bar):
                    for p in (55 + (tones[0] - 7) % 12, 55 + (tones[1] - 7) % 12):
                        add(t0 + (b + 0.5) * beat, 0.4 * beat, p, vel, "guitar", "guitar")
            else:  # a melody: chord tones on the beat, scale notes between (a leading tone in the minor key)
                fam = "voice" if part == "voice" else "synth lead"
                scale = scales.pcs((tonic + 9) % 12, "minor + leading tone") if "minor" in song["name"] \
                    else scales.pcs(tonic, "major")
                for e in range(2 * per_bar):
                    if rng.random() < 0.2:
                        continue
                    pc = tones[rng.randrange(len(tones))] if e % 2 == 0 else rng.choice(list(scale))
                    add(t0 + 0.5 * e * beat, 0.45 * beat, 72 + pc, vel, "lead", fam)
    n_beats = len(bars) * per_bar
    grid = (np.array([0.5 + k * beat for k in range(n_beats)]), np.array([k % per_bar for k in range(n_beats)]),
            [per_bar] * n_beats)
    return notes, grid


def summary(x):
    """A long float array as its length, dtype, sum, a hash of its values and a few sampled values.

    Everything but the length and dtype is taken from the values rounded to 9 decimals, not from their bytes:
    the last bits differ between machines, and a change of behaviour moves the values far more than 1e-9.
    study.onset_train's convolution, run by numpy with AVX-512 (cloud containers) or without (a usual PC),
    differs by up to 1.3e-15 on one value in ten; the nearest of its values to a 9-decimal rounding edge is
    1.3e-13 away. The sum is math.fsum of the rounded values, exact and so the same in any order: numpy's own
    sum adds in an order that depends on the SIMD width, and its 16th digit (the 12th decimal of 5691.77)
    differed between the two. Seen by running the check with NPY_DISABLE_CPU_FEATURES="AVX512_SPR AVX512_ICL
    X86_V4", which turns AVX-512 off."""
    x = np.asarray(x)
    step = max(len(x) // 8, 1)
    rounded = np.round(x.astype(np.float64), 9) + 0.0  # + 0.0: no -0.0
    return {"len": len(x), "dtype": str(x.dtype), "sum": plain(math.fsum(rounded.tolist())),
            "sha": hashlib.sha256(rounded.tobytes()).hexdigest()[:16], "sample": plain(rounded[::step][:9])}


def kinds(x):
    """The Python and numpy types in a value: what plain() hides (a numpy float and a float store the same)."""
    if isinstance(x, dict):
        return {str(k): kinds(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [type(x).__name__, sorted({canonical(kinds(v)) for v in x})]
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return {f.name: kinds(getattr(x, f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, np.ndarray):
        return f"ndarray {x.dtype} {x.ndim}d"
    return type(x).__name__


def study_cases():
    """[(label, notes, grid or None)]: the synthetic songs, a tiny one (three notes) and a single note."""
    rng = random.Random(0)
    out = [(song["name"], *study_song(song, rng)) for song in STUDY_SONGS]
    out.append(("tiny", [StudyNote(0.2, 0.9, 60, 80, "piano", "keys"), StudyNote(0.2, 0.9, 64, 80, "piano", "keys"),
                         StudyNote(0.7, 1.5, 43, 30, "bass", "bass")], None))
    out.append(("one note", [StudyNote(0.0, 0.4, 69, 10, "lead", "voice")], None))
    return out


def snap_study():
    out = collections.defaultdict(list)

    def rec(name, label, value):
        out[f"study.{name}"].append([label, value])

    for label, notes, grid in study_cases():
        notes = sorted(notes, key=lambda n: n.onset)  # as analyse() does
        end = max(n.offset for n in notes) + 1.0
        x = study.onset_train(notes, end)
        rec("onset_train", label, summary(x))
        try:
            period = study.global_period(x)
        except Exception as e:  # noqa: BLE001: a song shorter than two of the slowest beats raises
            rec("global_period", label, {"!raises": type(e).__name__})
            period = None
        beat_sets = [("grid", grid[0])] if grid is not None else []
        if period is not None:
            rec("global_period", label, [plain(period), kinds(period), call(study.global_period, x, 60, 180, 90),
                                         call(study.global_period, x, 40, 300, 150)])
            tracked = study.track_beats(x, period)
            rec("track_beats", label, [plain(tracked), kinds(tracked), call(study.track_beats, x, period, 30.0),
                                       call(study.track_beats, x, period * 2),
                                       call(study.track_beats, x[:int(round(2 * period))], period)])  # no full period
            beat_sets.insert(0, ("tracked", tracked))
        for which, beat_times in beat_sets:
            lab = f"{label}, {which} beats"
            prof, basses = study.beat_profiles(notes, beat_times)
            rec("beat_profiles", lab, [plain(prof), plain(basses), kinds(prof), kinds(basses)])
            energy = prof.sum(axis=1)
            for k in [k for k in range(len(prof)) if energy[k] > 0][:4]:
                rec("template_scores", f"{lab} {k}", call(study.template_scores, prof[k] / energy[k], basses[k]))
            rec("template_scores", f"{lab} no bass", call(study.template_scores, prof[0] / max(energy[0], 1e-9), None))
            chords = study.label_chords(prof, basses)
            rec("label_chords", lab, plain(chords))
            for per in (4, 3, 2):
                pos = (np.arange(len(beat_times)) - 1) % per
                rec("label_chords", f"{lab}, bar positions {per}", call(study.label_chords, prof, basses, pos, per))
            found = study.find_bars(chords, basses, x, beat_times)
            rec("find_bars", lab, [plain(found), kinds(found)])
            roots = [c.root if c else None for c in chords]
            rec("local_loops", lab, [call(study.local_loops, roots), call(study.local_loops, roots, 8)])
        for t0, t1 in [(0.0, 2.0), (1.5, 5.25), (3.0, 3.0), (end - 3, end + 1)]:
            rec("pc_time", f"{label} {t0}-{t1}", call(study.pc_time, notes, t0, t1))
            rec("voicing", f"{label} {t0}-{t1}", call(study.voicing, notes, t0, t1))
            for chord in (Chord(0, "", 0), Chord(1, "", 1), Chord(2, "", 2), Chord(7, "", 7), Chord(9, "m", 9),
                          Chord(4, "m", 4), Chord(7, "7", 11), Chord(2, "m7", 2), Chord(5, "maj7", 5)):
                rec("colour", f"{label} {t0}-{t1} {chord.root}{chord.quality}", call(study.colour, notes, t0, t1, chord))
        rec("bass_line", label, call(study.bass_line, notes))
        # beat lists a tracker does not make: a single beat, a beat repeated (an empty beat), beats out of order
        for odd in ([1.0], [0.5, 1.0, 1.0, 1.5, 2.0], [0.5, 1.5, 1.0, 2.0]):
            rec("beat_profiles", f"{label}, beats {odd}", call(study.beat_profiles, notes, np.array(odd)))

        givens = [("", None, None)] + ([(", grid", grid, None)] if grid is not None else [])
        if label in ("pop 4/4", "minor 3/4"):
            givens += [(", key C", None, Key(0, False)), (", grid, key F♯m", grid, Key(6, True))]
        for suffix, given_grid, key in givens:
            lab = label + suffix
            try:
                res = study.analyse(notes, grid=given_grid, key=key)
            except Exception as e:  # noqa: BLE001: a raise is behaviour too
                rec("analyse", lab, {"!raises": type(e).__name__})
                continue
            rec("analyse", lab, [plain(res), kinds(res), call(lambda: res.loop),
                                 [call(res.chord_name, c) for c in [*res.chords, None]]])
            bars = study.bar_chart(res, notes)
            rec("bar_chart", lab, [plain(bars), kinds(bars)])
            secs = study.sections(bars)
            rec("sections", lab, [plain(secs), kinds(secs), call(study.sections, bars, 0.9),
                                  call(study.sections, bars, 0.3)])
            named = {0: "intro", 4: "verse", 12: "chorus"} if len(bars) > 12 else {0: "verse"}
            rec("sections named", lab, call(study.sections, bars, 0.6, named))
            rec("sections named", f"{lab}, a name past the end",
                call(study.sections, bars, 0.6, {0: "verse", len(bars) + 2: "coda"}))
            for s in secs:
                role = study.bass_role(notes, res, bars, s["bar"], s["bars"])
                rec("bass_role", f"{lab} bar {s['bar']}", [plain(role), kinds(role)])
            for first, count in ((0, len(bars)), (len(bars) - 1, 4), (0, 1)):
                rec("bass_role", f"{lab} bars {first}+{count}", call(study.bass_role, notes, res, bars, first, count))
            rows = study.carriers(notes, res, bars)
            rec("carriers", lab, [plain(rows), kinds(rows)])
    return dict(out)


# ---------- triads ----------

def snap_triads():
    chords = [(triads.Triad(root, major),) for root in range(12) for major in (True, False)]
    out = {f"triads.{f.__name__}": table(chords, f) for f in (triads.P, triads.L, triads.R, triads.notes)}
    pairs = list(itertools.product("PLR", repeat=2))  # the three of PAIRS, their reverses and a flip twice
    out["triads.run"] = table(itertools.product([(), ("P",), ("L", "R"), ("R", "L", "P"), ("P", "L") * 3, ("L", "R") * 12],
                                                [c for c, in chords[::5]]), triads.run)
    out["triads.cycle"] = table([(x, y, c) for x, y in pairs for c, in chords], triads.cycle)
    out["triads.cycles"] = table(pairs, triads.cycles)
    out["triads.held"] = table([(a, b) for a, in chords for b, in chords], triads.held)
    out["triads.leaving"] = table([(a, b) for a, in chords for b, in chords], triads.leaving)
    out["triads.moved_by"] = table(pairs, triads.moved_by)
    out["triads.along"] = table([(k,) for k in range(-14, 15)], triads.along)
    # three more flips, the half steps and the Cube Dance, on every input but the paths (every 3rd pair)
    dance = [(c,) for c in triads.DANCE]
    both = [(a, b) for a, in dance for b, in dance]
    out |= {f"triads.{f.__name__}": table(chords, f) for f in (triads.S, triads.N, triads.H, triads.R_prime)}
    out["triads.sharing"] = table(chords, triads.sharing)
    out["triads.chord_of"] = table(dance, triads.chord_of)
    out["triads.augmented"] = table([(pitch.PitchClass(k),) for k in range(12)], triads.augmented)
    out["triads.half_steps"] = table(both, triads.half_steps)
    out["triads.region"] = table([(a,) for a in triads.AUGMENTED], triads.region)
    out["triads.region_of"] = table(chords, triads.region_of)
    out["triads.neighbours"] = table(dance, triads.neighbours)
    out["triads.ring"] = table([()], triads.ring)
    out["triads.path"] = table(both[::3], triads.path)
    orders = [tuple(w) for w in itertools.permutations("PLR")] + [("P", "L"), ("R",), ("P", "L", "P", "R")]
    out["triads.walk"] = table([(w, c) for w in orders for c, in chords], triads.walk)
    out["triads.kept_by"] = table([(w, c) for w in orders[:6] for c, in chords], triads.kept_by)
    out["triads.holding"] = table([(pitch.PitchClass(k),) for k in range(12)], triads.holding)
    # tours: every triad once, one flip at a time, and home again
    words = [tuple(w) for w in triads.TOURS.values()] + [("P", "L"), ("L", "R", "P"), ("R", "L", "P", "L"), ("P", "R", "L", "R", "L")]
    out["triads.tour_moves"] = table([(w,) for w in words], triads.tour_moves)
    out["triads.tour"] = table([(w, c) for w in words for c, in chords], triads.tour)
    out["triads.is_triad_tour"] = table([(w, c) for w in words for c, in chords], triads.is_triad_tour)
    # met and is_tour on the graph of P, L, R (their step, a function, left out of the recorded input)
    flip = lambda f, t: triads.FLIPS[f](t)  # noqa: E731
    out["triads.met"] = [[plain(a), call(triads.met, flip, *a)] for a in ((w, c) for w in words[:3] for c, in chords[::7])]
    out["triads.is_tour"] = [[plain(a), call(triads.is_tour, flip, *a)] for a in
                             [(triads.TRIADS, triads.tour_moves(w), c) for w in words for c, in chords[::7]] +
                             [(triads.TRIADS[:k], ("L", "R") * (k // 2), triads.TRIADS[0]) for k in (2, 4, 24)]]
    out["triads.tours"] = table([(c,) for c, in chords[::11]], triads.tours)
    out["triads.tour_kinds"] = table([()], triads.tour_kinds)
    out["triads.repeating_tours"] = table([()], triads.repeating_tours)
    out["triads.least_turn"] = table([("".join(w),) for w in words] + [("RL",), ("PLRPLR",)], triads.least_turn)
    lists = [[*triads.tour(w, c), c] for w in words[:5] for c, in chords[::5]]
    out["triads.major_keys"] = table([(cs[i:i + k],) for cs in lists for i in range(0, 24, 3) for k in (1, 3, 5)], triads.major_keys)
    out["triads.key_stretch"] = table([(cs, e) for cs in lists for e in range(len(cs))], triads.key_stretch)
    out["triads.mediant_grade"] = table([(a, b) for a, in chords for b, in chords], triads.mediant_grade)
    # H, the far side of the cycle: the octahedron of a P and L cycle
    out |= {f"triads.{f.__name__}": table(chords, f) for f in (triads.all_half_steps, triads.hexatonic, triads.faces)}
    notes12 = [pitch.PitchClass(k) for k in range(12)]
    out["triads.joined"] = table([(x, y, c) for c, in chords[::5] for x in notes12 for y in notes12], triads.joined)
    out["triads.opposite"] = table([(x, c) for c, in chords for x in triads.hexatonic(c)], triads.opposite)
    # the Tonnetz on a torus
    out["triads.torus_position"] = table([(x,) for x in notes12], triads.torus_position)
    out["triads.torus_note"] = table([(a, b) for a in range(-3, 4) for b in range(-4, 5)], triads.torus_note)
    out["triads.torus_cell"] = table(chords, triads.torus_cell)
    # the chords a half step away
    out["triads.largest_step"] = table(both, triads.largest_step)
    out["triads.near"] = table([(c, e, k) for c, in chords for e, k in ((1, 3), (6, 2), (2, 4), (1, 1))], triads.near)
    # the diminished seventh chords between the P and R cycles: the ring and the square antiprism
    octa = [(c,) for c in triads.OCTA]
    out["triads.octa_notes"] = table(octa, triads.octa_notes)
    out["triads.octa_neighbours"] = table(octa, triads.octa_neighbours)
    out["triads.diminished"] = table([(x,) for x in notes12], triads.diminished)
    out["triads.dim_region"] = table([(d,) for d in triads.DIMINISHED], triads.dim_region)
    out["triads.dim_region_of"] = table(chords, triads.dim_region_of)
    out["triads.dim_ring"] = table([()], triads.dim_ring)
    pairs27 = [(a, b) for a, in octa for b, in octa]
    out["triads.octa_steps"] = table(pairs27, triads.octa_steps)
    out["triads.octa_path"] = table(pairs27[::3], triads.octa_path)
    out |= {f"triads.{f.__name__}": table(chords, f) for f in (triads.octatonic, triads.square_faces, triads.far)}
    out["triads.edge"] = table([(x, y, c) for c, in chords[::5] for x in notes12 for y in notes12], triads.edge)
    # the mirror
    pairs12 = [(x, y) for x in notes12 for y in notes12]
    out["triads.MIRRORS"] = [[[], plain(triads.MIRRORS)]]
    out["triads.mirror_of"] = table(pairs12, triads.mirror_of)
    out["triads.mirror"] = table([(x, y, c) for x, y in pairs12 for c, in chords], triads.mirror)
    out["triads.mirror_augmented"] = table([(x, y, a) for x, y in pairs12 for a in triads.AUGMENTED], triads.mirror_augmented)
    out["triads.home_mirror"] = table(chords, triads.home_mirror)
    out["triads.flip_mirror"] = table([(f, c) for f in "PLR" for c, in chords], triads.flip_mirror)
    # the name of a change of chord
    out["triads.move_between"] = table([(a, b) for a, in chords for b, in chords], triads.move_between)
    # changing a chord: the 23 others by four measures
    out |= {f"triads.{f.__name__}": table([(a, b) for a, in chords for b, in chords], f)
            for f in (triads.flips, triads.voice_leading, triads.change_name, triads.change_label,
                      triads.steps_with_fifths, triads.fifth_path, triads.fifth_path_names)}
    out |= {f"triads.{f.__name__}": table(chords, f) for f in (triads.fifth_up, triads.fifth_down)}
    out["triads.FIFTH_MOVES"] = [[[], plain(list(triads.FIFTH_MOVES))]]
    # the moves as J. Hook's triples (hearsight/utt.py)
    us = list(utt.MOVES.values())
    ints = [pitch.Interval(k) for k in range(12)]
    out["utt.plus"] = table([(a, b) for a in ints for b in ints], utt.plus)
    out["utt.minus"] = table([(a,) for a in ints], utt.minus)
    out["utt.act"] = table([(u, c) for u in us for c, in chords], utt.act)
    out["utt.mul"] = table([(u, v) for u in us for v in us] + [(u, v) for u in utt.ALL[::17] for v in utt.ALL[::13]], utt.mul)
    out |= {f"utt.{f.__name__}": table([(u,) for u in utt.ALL], f) for f in (utt.inv, utt.tau, utt.order, utt.is_schritt)}
    out["utt.power"] = table([(u, k) for u in us for k in (0, 1, 2, 3, 5, 12, 24)], utt.power)
    out["utt.of_move"] = [[[name], call(utt.of_move, f)] for name, f in utt.MOVE_FUNCTIONS.items()] + \
        [[["mirror", a, b], call(utt.of_move, lambda t, a=a, b=b: triads.mirror(a, b, t))] for a, b in triads.MIRRORS]
    uwords = [tuple(w) for w in triads.TOURS.values()] + [tuple(w) for w in ("LPR", "RLP", "PLP", "LRP", "RLRLRLR", "PPPPPR", "")]
    out["utt.word"] = table([(w,) for w in uwords], utt.word)
    out["utt.commutes_with_mirrors"] = table([(u,) for u in utt.ALL[::5]], utt.commutes_with_mirrors)
    out["utt.MOVES"] = [[[], plain(utt.MOVES)]]
    out["utt.RIEMANN"] = [[[], plain(utt.RIEMANN)]]
    out["triads.changes"] = table(chords, triads.changes)
    out["triads.MEASURES"] = [[[], plain(triads.MEASURES)]]
    out["triads.distance"] = table([(c, m) for a, in chords[::5] for c in triads.changes(a) for m in triads.MEASURES], triads.distance)
    out["triads.ranked"] = table([(c, m) for c, in chords for m in triads.MEASURES], triads.ranked)
    return out


def snap_shapes():
    rng = random.Random(0)
    notes12 = [pitch.PitchClass(k) for k in range(12)]
    every = [(c,) for c in shapes.ALL]
    small = [*shapes.THREE, *shapes.FOUR]
    froms = [shapes.notes(shapes.Chord(notes12[0], s)) for s in small]
    tos = [shapes.notes(shapes.Chord(r, s)) for s in small for r in notes12[::7]]
    drawn = [[notes12[k] for k in rng.sample(range(12), rng.randint(2, 6))] for _ in range(60)]
    pairs = [(a, b) for a in froms for b in tos] + list(zip(drawn[::2], drawn[1::2]))
    out = {"triads.step": table([(x, y) for x in notes12 for y in notes12], triads.step),
           "triads.pairings": table(pairs[::11], triads.pairings)}
    out |= {f"triads.{f.__name__}": table(pairs, f) for f in (triads.steps_apart, triads.largest_apart, triads.voices)}
    one = [(s,) for s in shapes.SHAPES]
    out |= {f"shapes.{f.__name__}": table(one, f) for f in (shapes.tones, shapes.footprint, shapes.triangles, shapes.lines,
                                                           shapes.ringed, shapes.turned, shapes.twin)}
    out |= {f"shapes.{f.__name__}": table(every, f) for f in (shapes.notes, shapes.name, shapes.same_notes, shapes.triads_in)}
    out["shapes.named"] = table([([notes12[0], *(notes12[k] for k in ks)],) for n in (2, 3)
                                 for ks in itertools.combinations(range(1, 12), n)], shapes.named)
    out["shapes.built"] = table([(notes12[t], [notes12[0], *(notes12[k] for k in ks)]) for n in (1, 2, 3)
                                 for ks in itertools.combinations(range(1, 12), n) for t in (0, *ks)], shapes.built)
    out["shapes.drawn"] = table([(layout, q) for layout in pads.LAYOUTS for q in moves.NAMED_QUALITIES], shapes.drawn)
    out["shapes.grid_steps"] = table([((a, b), (c, d)) for a in (-1, 0, 2) for b in (-2, 0, 1) for c in (-1, 1) for d in (-3, 0, 2)],
                                     shapes.grid_steps)
    out["shapes.spread"] = table([(shapes.footprint(s),) for s in shapes.SHAPES], shapes.spread)
    roots3 = [shapes.Chord(r, s) for s in shapes.SHAPES for r in notes12[::5]]
    out |= {f"shapes.{f.__name__}": table([(c, notes12[0], q) for c in roots3 for q in notes12], f)
            for f in (shapes.mirror, shapes.mirror_chord)}
    tri = [(triads.Triad(r, m),) for r in notes12 for m in (True, False)]
    out["shapes.added"] = table(tri, shapes.added)
    out["shapes.flip_union"] = table([(t, f) for t, in tri for f in "PLR"], shapes.flip_union)
    four = [(c,) for c in shapes.SEVENTHS]
    out |= {f"shapes.{f.__name__}": table(four, f) for f in (shapes.canonical, shapes.changes)}
    out["shapes.neighbours"] = table([(c, k) for c, in four for k in (1, 2)], shapes.neighbours)
    out["shapes.change"] = table([(a, b) for a, in four for b, in four][::5], shapes.change)
    out["shapes.distance"] = table([(x, m) for c, in four[::9] for x in shapes.changes(c) for m in shapes.MEASURES], shapes.distance)
    out["shapes.ranked"] = table([(c, m) for c, in four[::3] for m in shapes.MEASURES], shapes.ranked)
    homes = [notes12[0], notes12[2], notes12[6]]
    out["shapes.sevenths"] = table([(m,) for m in modes.BRIGHTNESS], shapes.sevenths)
    out["shapes.key_sevenths"] = table([(h, m) for h in homes for m in modes.BRIGHTNESS], shapes.key_sevenths)
    out["shapes.key_chord"] = table([(c, h, m) for c, in four[::4] for h in homes for m in ("major", "minor")], shapes.key_chord)
    out["shapes.names_in"] = table([(shapes.Chord(r, q), h, m, FLAT_NAMES) for r in notes12 for q in shapes.SHAPES for h in homes[:2]
                                    for m in ("major", "minor")], shapes.names_in)   # moves.chord_names with the mode's scale
    out["moves.tone_names"] = table([(r, q, names) for r in notes12 for q in shapes.SHAPES for names in (FLAT_NAMES, SHARP_NAMES)], moves.tone_names)
    out |= {f"shapes.{f.__name__}": table([(p, h) for p in shapes.PROGRESSIONS + shapes.FORMS for h in homes], f)
            for f in (shapes.progression, shapes.steps, shapes.guide_steps)}
    out["shapes.guide_tones"] = table([(c,) for c, in four], shapes.guide_tones)
    out["shapes.coltrane_cycle"] = table([(h,) for h in notes12], shapes.coltrane_cycle)
    out["shapes.upper_structures"] = table([(h,) for h in notes12], shapes.upper_structures)
    out["shapes.seventh_flips"] = table([(c,) for c in shapes.ALL], shapes.seventh_flips)
    box = [(i, j, k) for i in range(-1, 3) for j in range(-1, 3) for k in range(-1, 3)]
    out["shapes.gollin_note"] = table([(q, h) for q in box for h in notes12], shapes.gollin_note)
    out["shapes.gollin_chord"] = table([(q, down, h) for q in box for down in (False, True) for h in notes12], shapes.gollin_chord)
    out["shapes.key_tensions"] = table([(c, h, m) for c, in four for h in homes for m in modes.BRIGHTNESS], shapes.key_tensions)
    out["shapes.blues_bars"] = table([(f, h) for f in shapes.BLUES_FORMS for h in homes], shapes.blues_bars)
    out["shapes.blues_scale"] = table([(h, n) for h in notes12 for n in shapes.BLUES_SCALES], shapes.blues_scale)
    out["shapes.blue_notes"] = table([(c, h, n) for c in shapes.ALL[::3] for h in homes for n in shapes.BLUES_SCALES], shapes.blue_notes)
    out["modes.borrowing_notes"] = table([(shapes.notes(c), h, m) for c, in four for h in homes for m in modes.BRIGHTNESS],
                                         modes.borrowing_notes)
    return out


# ---------- one-octave regions ----------

def snap_regions():
    tonnetz, exquis, seven = pads.STEPS["tonnetz"], pads.STEPS["exquis"], (2, 1)
    small = [(seven, t, 7) for t in regions.TOUCH] + [(tonnetz, "thirds", 12)]
    found = {case: regions.regions(*case) for case in small}
    big = regions.regions(tonnetz, "pads")  # the 3,487: the one call of the larger enumeration (2 s)
    every = [(cells, steps, t, n) for (steps, t, n), listed in found.items() for cells in listed]
    sample = every[::3] + [(cells, tonnetz, "pads", 12) for cells in big[::41]]
    block, row = sorted(regions.BLOCK), [(a, 0) for a in range(7)]
    made_up = [[], [(0, 0)], [(0, 0), (1, 1)], [(0, 0), (1, -1)], [(0, 0), (0, 0), (1, 0)], block, block[:-1] + [(3, 0)],
               block[:-1] + [(5, 3)], block[:-1], row, row[:6] + [(0, 1)], [(a, -a) for a in range(12)]]
    out = {"regions.constants": [[[], plain([regions.TOUCH, regions.BLOCK, regions.SEEN, regions.CLOCK])]],
           "regions.note_at": table([(steps, (a, b), n) for steps, n in ((tonnetz, 12), (exquis, 12), (seven, 7), ((8, 6), 24))
                                     for a in range(-6, 7) for b in range(-6, 7)], regions.note_at),
           "regions.connected": table([(c, t) for c in made_up for t in regions.TOUCH], regions.connected),
           "regions.is_region": table([(c, steps, t, n) for c in made_up for t in regions.TOUCH
                                       for steps, n in ((tonnetz, 12), (exquis, 12), (seven, 7))], regions.is_region),
           "regions.at_corner": table([(c,) for c in made_up] + [([(a - 4, b + 9) for a, b in c],) for c, *_ in sample[::5]],
                                      regions.at_corner),
           "regions.regions": table(small + [(steps, t, n) for steps, n in (((2, 4), 6), ((0, 1), 3), ((1, 0), 1))
                                             for t in regions.TOUCH], regions.regions),
           "regions.regions on 12 by pads (count, first, last)": [[[], plain([len(big), big[0], big[-1]])]],
           "regions.regions on 12 by pads": [[[k], plain(cells)] for k, cells in enumerate(big[::7])],
           "regions.same_in_both": table([("thirds",)], regions.same_in_both)}
    # on 3 notes with steps 0 and 1, pads side by side hold one note: a pad that comes must touch the rest, not only the
    # pad that leaves (with the pads' steps two pads that touch never hold one note)
    same = [(c, (0, 1), t, 3) for t in regions.TOUCH for c in regions.regions((0, 1), t, 3)]
    out["regions.swaps"] = table(sample + same + [(c, tonnetz, t, 12) for c in made_up for t in regions.TOUCH], regions.swaps)
    on_device = [(placed, tonnetz, t, 12, regions.SEEN) for cells, _, t, n in sample[::2] if n == 12
                 for placed in regions.placements(cells, regions.SEEN)[:1]]
    out["regions.swaps inside"] = table(on_device, regions.swaps)
    out["regions.swap"] = table([(cells, p, q) for cells, steps, t, n in sample[::8] for p, q in regions.swaps(cells, steps, t, n)],
                                regions.swap)
    # the lists themselves are stored above: here only what they are, and the groups
    placed = [p for cells in found[(tonnetz, "thirds", 12)] for p in regions.placements(cells, regions.SEEN)]
    cases = [*((f"{n} notes by {t}", listed, regions.at_corner) for (_, t, n), listed in found.items()),
             ("12 notes by pads", big, regions.at_corner), ("none", [], regions.at_corner),
             ("the block and a row of 7", [regions.BLOCK, frozenset(row)], regions.at_corner),
             ("thirds placed on the device's pads", placed, frozenset)]
    out["regions.groups"] = [[[name, f.__name__], [len(listed), call(regions.groups, listed, f)]] for name, listed, f in cases]
    patch = [(a, b) for a in range(-2, 4) for b in range(-2, 4)]
    out["regions.placements"] = table([(cells, regions.SEEN) for cells, *_ in sample[::6]]
                                      + [(cells, patch) for cells, *_ in sample[::7]] + [(block, block), (block, [])], regions.placements)
    out["regions.width"] = table([(c, t) for c, _, t, _ in sample] + [(c, t) for c in made_up[1:] for t in regions.TOUCH], regions.width)
    out["regions.triangles"] = table([(c,) for c, *_ in sample] + [(c,) for c in made_up], regions.triangles)
    out["regions.triads_inside"] = table([(c, pitch.PitchClass(home)) for c, steps, t, n in sample if n == 12 for home in (0, 7)],
                                         regions.triads_inside)
    # the pavement: the copy holding each pad of a patch, for some regions and the made-up sets (a set without the
    # note raises); the periods' basis of the clocks above and a few more
    around = [(a, b) for a in range(-4, 5) for b in range(-4, 5)]
    out["regions.copy_of"] = table([(c, steps, p, n) for c, steps, _, n in sample[::9] for p in around[::2]]
                                   + [(c, tonnetz, p, 12) for c in made_up for p in around[::5]]
                                   + [(block, exquis, p, 12) for p in around], regions.copy_of)
    out["regions.period_basis"] = table([(steps, n) for steps, n in ((tonnetz, 12), (exquis, 12), ((7, 4), 12), (seven, 7), ((8, 6), 24),
                                                                    ((5, 3), 19), ((2, 4), 6), ((0, 1), 3), ((1, 0), 1), ((-5, 7), 12),
                                                                    ((0, 0), 5), ((6, 9), 18))], regions.period_basis)
    return out


# ---------- chord moves ----------

CHART_NAMES = ["C7(b9)", "C7(#9)", "Ebm7/Ab", "Db(9)", "Bbm7b5/Eb", "Ebsus4", "DbM7", "Am(maj7)", "Am6", "C/E", "G7sus4",
               "F#dim7", "Bdim", "Caug", "C5", "C6/9", "N.C.", "X", "Dm7", "G13", "Cmaj9", "c", "H7", "E7b9"]


def snap_moves():
    rng = random.Random(0)
    m_l = [(m, level) for m in moves.CATALOGUE for level in moves.LEVELS]
    chords = [c for m, level in m_l for c in m.at(level)]
    known = QUALITIES + list(moves.QUALITY_TONES) + ["xyz", " (bass)"]
    out = {"moves.tones": table([(q,) for q in known], moves.tones),
           "moves.family": table([([p for p in range(12) if mask >> p & 1],) for mask in range(2 ** 12)], moves.family),
           "moves.major_home": table(itertools.product(range(12), (False, True)), moves.major_home),
           "moves.notes": table(itertools.product((0, 5, 10), chords), moves.notes),
           "moves.bass_note": table(itertools.product((0, 7), chords), moves.bass_note),
           "moves.numeral": table([(c,) for c in chords], moves.numeral),
           "moves.spelled": table(itertools.product(moves.KEYS, chords), moves.spelled),
           "moves.root_moves": table(m_l, moves.root_moves),
           "moves.point_holds": table([(m, level, p) for m, level in m_l for p in m.points]
                                      + [(m, level, moves.Point(j, s, e)) for m, level in m_l[::7] for j in (0, 1, 5)
                                         for s, e in ((0, 11), (4, 5), (7, 9))], moves.point_holds),
           "moves.common": table([(rng.choice(chords), rng.choice(chords)) for _ in range(300)], moves.common),
           "moves.leads": table([(rng.choice(chords), rng.choice(chords), rng.randrange(12)) for _ in range(300)],
                                moves.leads),
           "moves.as_json": [[[], moves.as_json()]],
           "moves.letter_steps": table([(q,) for q in known], moves.letter_steps),
           "moves.note_names": table(itertools.product(moves.KEYS, chords), moves.note_names),
           "moves.root_words": table([(d,) for d in range(12)], moves.root_words),
           "moves.used_qualities": [[[], moves.used_qualities()]]}
    # fits: each position of each move, with the chords of the catalogue and some bass notes
    out["moves.fits"] = table([(m, k, c.root, moves.tones(c.quality), bass) for m in moves.CATALOGUE[::3]
                               for k in range(len(m.tri)) for c in chords[::5] for bass in (None, c.root, 11)], moves.fits)

    def chart(chord_list, home):
        return [(pitch.up(home, c.root), c.quality, None if c.bass is None else pitch.up(home, c.bass)) for c in chord_list]

    # the reading rules: every quality used and a few more on three roots over every bass, then before every next root
    qs, rr = moves.used_qualities() + ["m", "6", "sus4", "m(maj7)"], random.Random(17)  # its own draws: the others keep theirs
    seen = [moves._seen(0, (r, q, b)) for r in (0, 4, 11) for q in qs for b in range(12)]
    out["moves.suspended_on_bass"] = table([(s,) for s in seen], moves.suspended_on_bass)
    out["moves.rootless_dominant"] = table([(s, n) for s in seen[::4] for n in (None, *range(12))], moves.rootless_dominant)
    reading_charts = [[moves._seen(0, c) for c in chart(chord_list, 0)] for chord_list in (
        [rr.choice(chords) for _ in range(rr.randint(1, 6))] for _ in range(200))]
    reading_charts += [[moves._seen_name(0, n) for n in names] for names in (
        ["Fmaj7", "E7(#9)", "E7(b9)", "Am7"], ["G#dim", "G#dim7", "Am"], ["Dm7", "Dm7/G", "C"], ["Edim", "N.C.", "F"])]
    out["moves.readings"] = table([(c,) for c in reading_charts], moves.readings)
    heard = [moves.readings(c) for c in reading_charts]
    out["moves.held"] = table([(r, h[i + 1:]) for h in heard for i in range(len(h)) for r in h[i]], moves.held)

    lists = []
    for _ in range(400):  # parts of moves at random levels, single chords, a chord held, now and then a made-up chord
        chord_list = []
        for _ in range(rng.randint(1, 5)):
            part = list(rng.choice(moves.CATALOGUE).at(rng.choice(moves.LEVELS))) if rng.random() < 0.6 else \
                [rng.choice(chords)] if rng.random() < 0.7 else [moves.Chord(rng.randrange(12), rng.choice(QUALITIES[:-1]))]
            chord_list += part[:1] * (rng.random() < 0.3) + part
        lists.append((chord_list, rng.randrange(12)))
    out["moves.find"] = table([(chart(c, home), home) for c, home in lists], moves.find)
    out["moves.find tones"] = table([([(r, list(moves.tones(q)), b) for r, q, b in chart(c, home)], home) for c, home in lists[:100]],
                                    moves.find)
    out["moves.by_junction"] = table([(chart(c, home), home) for c, home in lists], moves.by_junction)
    names = [([moves.spelled(moves.KEYS[home], ch) for ch in c], home) for c, home in lists]
    names += [([rng.choice(CHART_NAMES) for _ in range(rng.randint(1, 8))], rng.randrange(12)) for _ in range(200)]
    out["moves.find_names"] = table(names, moves.find_names)
    out["moves.names_by_junction"] = table(names, moves.names_by_junction)

    def from_name(text):
        name = chordname.read(text)
        return None if name is None else [moves.name_family(name), moves.name_tones(name)]

    out["moves.name_family"] = table([(n,) for n in CHART_NAMES + [SHARP_NAMES[r] + q for r in (0, 10) for q in known]
                                      + ["CM7", "A#M9", "C7(#9)", "CM", "CMaj7"]],  # spellings charts use
                                     from_name)
    # a junction no move covers: the words for pairs of the chords read above, then on the seeded lists and names
    out["moves.plain_move"] = table([(a, b) for a in seen[::9] for b in seen[::11]], moves.plain_move)
    out["moves.plain_by_junction"] = table([(chart(c, home), home) for c, home in lists], moves.plain_by_junction)
    out["moves.names_plain_by_junction"] = table(names, moves.names_plain_by_junction)

    # a minor key: the minor forms, then the finder told the key is minor on the seeded lists and names above and on
    # lists that hold the minor forms' chords (their own draws: the others keep theirs); each move found is marked when
    # it was read from the minor home (MinorFound)
    def marked(found):
        return [[f, isinstance(f, moves.MinorFound)] for f in found]

    minor_l = [(m, level) for m in moves.MINOR_FORMS for level in moves.LEVELS]
    out["moves.MINOR_FORMS"] = [[[], [plain(m) for m in moves.MINOR_FORMS]]]
    out["moves.root_moves minor"] = table(minor_l, moves.root_moves)
    out["moves.point_holds minor"] = table([(m, level, p) for m, level in minor_l for p in m.points], moves.point_holds)
    mr = random.Random(23)
    minor_home = pitch.up(moves.HOME, moves.MINOR_HOME)
    def from_major_home(cs):  # a minor form's chords, up from the major home
        return [moves.Chord(pitch.between(moves.HOME, pitch.up(minor_home, c.root)), c.quality,
                            None if c.bass is None else pitch.between(moves.HOME, pitch.up(minor_home, c.bass))) for c in cs]

    minor_chords = [c for m, level in minor_l for c in from_major_home(m.at(level))]
    minor_lists = []
    for _ in range(200):  # parts of the minor forms and of the catalogue's moves, single chords
        chord_list = []
        for _ in range(mr.randint(1, 4)):
            pick = mr.random()
            chord_list += from_major_home(mr.choice(moves.MINOR_FORMS).at(mr.choice(moves.LEVELS))) if pick < 0.4 else \
                list(mr.choice(moves.CATALOGUE).at(mr.choice(moves.LEVELS))) if pick < 0.8 else [mr.choice(minor_chords)]
        minor_lists.append((chord_list, mr.randrange(12)))
    keyed = [(chart(c, home), home) for c, home in lists + minor_lists]
    out["moves.find minor"] = table(keyed, lambda c, h: marked(moves.find(c, h, True)))
    out["moves.by_junction minor"] = table(keyed, lambda c, h: [marked(cov) for cov in moves.by_junction(c, h, True)])
    out["moves.plain_by_junction minor"] = table(keyed, lambda c, h: moves.plain_by_junction(c, h, True))
    minor_names = names + [([moves.spelled(moves.KEYS[home], ch) for ch in c], home) for c, home in minor_lists]
    out["moves.find_names minor"] = table(minor_names, lambda n, h: (lambda r: [marked(r[0]), r[1]])(moves.find_names(n, h, True)))
    out["moves.names_by_junction minor"] = table(
        minor_names, lambda n, h: (lambda r: [[marked(cov) for cov in r[0]], r[1]])(moves.names_by_junction(n, h, True)))
    out["moves.names_plain_by_junction minor"] = table(minor_names, lambda n, h: moves.names_plain_by_junction(n, h, True))

    # bass runs (their own draws: the others keep theirs): the way of every pair of basses; the runs, their words and
    # the plain words with and without them on the seeded lists and names above and on lists whose basses step
    br = random.Random(29)
    stepping = []
    for _ in range(200):
        bass, step, chord_list = br.randrange(12), 1, []
        for i in range(br.randint(2, 8)):
            if i:
                step = step if br.random() < 0.5 else br.choice((1, 2, 11, 10, 0, 5))
                bass = (bass + step) % 12
            root = (bass - br.choice((0, 4, 7))) % 12
            chord_list += [moves.Chord(root, br.choice(qs[:-4]), None if root == bass else bass)] * br.choice((1, 1, 1, 2))
        stepping.append((chord_list, br.randrange(12)))
    bass_keyed = [(chart(c, home), home) for c, home in lists + stepping]
    out["moves.step_down"] = table(itertools.product(range(12), range(12)), moves.step_down)
    out["moves.bass_runs"] = table(bass_keyed, moves.bass_runs)
    out["moves.names_bass_runs"] = table(names + [([moves.spelled(moves.KEYS[home], ch) for ch in c], home)
                                                  for c, home in stepping], moves.names_bass_runs)
    out["moves.run_words"] = table([(r, home) for c, home in bass_keyed for r in moves.bass_runs(c, home)], moves.run_words)
    out["moves.plain_by_junction stepping"] = table(bass_keyed[len(lists):], moves.plain_by_junction)
    out["moves.plain_by_junction no runs"] = table(bass_keyed, lambda c, h: moves.plain_by_junction(c, h, runs=False))

    # tendency tones (no draws of their own): every set of intervals, then pairs of the chords read for the reading rules
    # (with chords whose notes are not known), the seeded lists, names and lists whose basses step above, and the words
    masks = [[pitch.Interval(p) for p in range(12) if mask >> p & 1] for mask in range(2 ** 12)]
    out["moves.tendency_tones"] = table([(m, d) for m in masks for d in [None, *(pitch.Interval(i) for i in range(12))]],
                                        moves.tendency_tones)
    unknown = [moves._seen_name(0, n) for n in ("C7(#11)", "Gmaj7#11", "Fadd11")]
    pairs = [(a, b) for a in seen[::5] for b in seen[::7]] + [(a, b) for a in unknown + seen[:3] for b in unknown + seen[:3]]
    out["moves.tendencies"] = table(pairs, moves.tendencies)
    out["moves.tendencies_by_junction"] = table(bass_keyed + keyed[len(lists):], moves.tendencies_by_junction)
    out["moves.names_tendencies_by_junction"] = table(minor_names, moves.names_tendencies_by_junction)
    out["moves.tendency_words"] = table([(t, home) for c, home in bass_keyed + keyed[len(lists):]
                                         for ts in moves.tendencies_by_junction(c, home) for t in ts], moves.tendency_words)
    # each note named by its chord: every pair of the catalogue's chords (the minor forms' from the major home) in three
    # keys, and each junction of the moves in the 12
    every = sorted({c for m in moves.CATALOGUE + moves.MINOR_FORMS for level in moves.LEVELS
                    for c in (m.at(level) if m in moves.CATALOGUE else
                              [moves.Chord(pitch.up(moves._note(moves.MINOR_HOME), c.root), c.quality, None if c.bass is None
                                           else pitch.up(moves._note(moves.MINOR_HOME), c.bass)) for c in m.at(level)])},
                   key=str)
    junctions = [(k, a, b) for m in moves.CATALOGUE for level in moves.LEVELS for k in moves.KEYS
                 for a, b in zip(m.at(level), m.at(level)[1:])]
    out["moves.chord_tendency_words"] = table([(k, a, b) for k in ("C", "E♭", "F♯") for a in every for b in every]
                                              + junctions, moves.chord_tendency_words)

    # applied chords (their own draws: the others keep theirs): the seeded lists, those holding the minor forms' chords,
    # those whose basses step, and lists of applied chords (ii-V, tritone substitutes, the backdoor dominant, nested)
    # before chords of the catalogue, without and with the loop; names; the words of every kind; the guide's words on
    # the catalogue's moves in the 12 keys and on the progressions
    ar = random.Random(31)
    shapes = [[(7, "7")], [(2, "m7"), (7, "7")], [(2, "m7♭5"), (7, "7")], [(1, "7")], [(2, "m7"), (1, "7")],
              [(8, "m7"), (1, "7")], [(5, "m7"), (10, "7")], [(4, "m7"), (9, "7"), (2, "m7"), (7, "7")],
              [(1, "7♭5")], [(7, "")], [(2, "m"), (7, "")]]
    shaped = []
    for _ in range(200):
        chord_list = []
        for _ in range(ar.randint(1, 3)):
            target = ar.choice(chords)
            front = [moves.Chord(pitch.up(target.root, pitch.Interval(d)), q) for d, q in ar.choice(shapes)]
            if ar.random() < 0.4:
                first = front[0]
                front = [moves.Chord(pitch.up(first.root, pitch.Interval(d)), q) for d, q in ar.choice(shapes)] + front
            chord_list += front + [target]
        shaped.append((chord_list, ar.randrange(12)))
    applied_keyed = bass_keyed + keyed[len(lists):] + [(chart(c, home), home) for c, home in shaped]
    out["moves.applied_by_chord"] = table(applied_keyed, moves.applied_by_chord)
    out["moves.applied_by_chord loop"] = table(applied_keyed, lambda c, h: moves.applied_by_chord(c, h, loop=True))
    applied_names = minor_names + [([moves.spelled(moves.KEYS[home], ch) for ch in c], home) for c, home in shaped]
    out["moves.names_applied_by_chord"] = table(applied_names, moves.names_applied_by_chord)
    out["moves.names_applied_by_chord loop"] = table(applied_names,
                                                     lambda n, h: moves.names_applied_by_chord(n, h, loop=True))
    # the key told minor: the minor home's minor chord never an applied ii
    out["moves.applied_by_chord minor"] = table(applied_keyed, lambda c, h: moves.applied_by_chord(c, h, minor=True))
    out["moves.applied_by_chord minor loop"] = table(applied_keyed,
                                                     lambda c, h: moves.applied_by_chord(c, h, loop=True, minor=True))
    out["moves.names_applied_by_chord minor"] = table(applied_names,
                                                      lambda n, h: moves.names_applied_by_chord(n, h, minor=True))
    out["moves._home_left"] = table([(moves.Seen(pitch.Interval(r), moves.family(moves.tones(q)), frozenset(moves.tones(q)),
                                                 pitch.Interval(r)), k, minor)
                                     for r in (0, 2, 9) for q in ("m", "m7", "m7♭5", "", "7")
                                     for k in (*moves.APPLIED_KINDS, None) for minor in (False, True)], moves._home_left)
    out["moves.left_chords"] = table([(moves.applied_by_chord(c, h, loop),) for c, h in applied_keyed
                                      for loop in (False, True)], moves.left_chords)
    out["moves.applied_words"] = table([(k, t) for k in moves.APPLIED_KINDS for t in ("F", "C7", "B♭maj7", "F♯m")],
                                       moves.applied_words)
    out["moves.applied_mark"] = table([(k, t) for k in moves.APPLIED_KINDS for t in ("F", "C7", "B♭maj7", "F♯m")],
                                      moves.applied_mark)
    guide_charts = [(k, list(m.at(level))) for m in moves.CATALOGUE + moves.MINOR_FORMS for level in moves.LEVELS
                    for k in moves.KEYS] + [(k, list(p.chords)) for p in moves.PROGRESSIONS for k in moves.KEYS]
    guide_charts += [(k, c) for c, _ in shaped[:40] for k in ("C", "E♭", "F♯")]
    out["moves.chord_applied_words"] = table([(k, c, loop, short) for k, c in guide_charts for loop in (False, True)
                                              for short in (False, True)], moves.chord_applied_words)
    out["moves.chord_left_words"] = table([(k, c, loop) for k, c in guide_charts for loop in (False, True)],
                                          moves.chord_left_words)

    # a chord applied to a chord not next to it (their own draws): the lists above, and lists of shapes where a chord
    # is applied across others (D7 Dm7 G7, G7 Dm7 G7, D♭7 Dm7 G7, B♭7 Fm7 B♭7, Dm7 Am7 D7 G7, A7 Am7 D7 Dm7 G7) mixed
    # with the applied shapes, before chords of the catalogue, nested now and then; line and loop, major and minor; the
    # names; the words with the chords between, on those lists and the guide's charts
    xr = random.Random(37)
    across_shapes = shapes + [[(2, "7"), (2, "m7"), (7, "7")], [(7, "7"), (2, "m7"), (7, "7")],
                              [(1, "7"), (2, "m7"), (7, "7")], [(10, "7"), (5, "m7"), (10, "7")],
                              [(2, "m7"), (9, "m7"), (2, "7"), (7, "7")],
                              [(9, "7"), (9, "m7"), (2, "7"), (2, "m7"), (7, "7")]]
    across = []
    for _ in range(200):
        chord_list = []
        for _ in range(xr.randint(1, 3)):
            target = xr.choice(chords)
            front = [moves.Chord(pitch.up(target.root, pitch.Interval(d)), q) for d, q in xr.choice(across_shapes)]
            if xr.random() < 0.4:
                first = front[0]
                front = [moves.Chord(pitch.up(first.root, pitch.Interval(d)), q)
                         for d, q in xr.choice(across_shapes)] + front
            chord_list += front + [target]
        across.append((chord_list, xr.randrange(12)))
    across_keyed = applied_keyed + [(chart(c, home), home) for c, home in across]
    for name, flags in (("", {}), (" loop", {"loop": True}), (" minor", {"minor": True}),
                        (" minor loop", {"loop": True, "minor": True})):
        out["moves.applied_across" + name] = table(across_keyed, lambda c, h, f=flags: moves.applied_across(c, h, **f))
    across_names = applied_names + [([moves.spelled(moves.KEYS[home], ch) for ch in c], home) for c, home in across]
    out["moves.names_applied_across"] = table(across_names, moves.names_applied_across)
    out["moves.names_applied_across loop"] = table(across_names, lambda n, h: moves.names_applied_across(n, h, loop=True))
    out["moves.names_applied_across minor"] = table(across_names,
                                                    lambda n, h: moves.names_applied_across(n, h, minor=True))
    out["moves.left_chords across"] = table([(moves.applied_across(c, h, loop),) for c, h in across_keyed
                                             for loop in (False, True)], moves.left_chords)
    out["moves._between"] = table([(i, to, n) for n in range(1, 7) for i in range(n) for to in range(n)], moves._between)
    between_names = [[], ["Dm7"], ["Am7", "D7"], ["Dm7", "G7", "E♭maj7"]]
    out["moves.applied_words across"] = table([(k, t_, b_) for k in moves.APPLIED_KINDS for t_ in ("F", "C7", "F♯m")
                                               for b_ in between_names], moves.applied_words)
    out["moves.applied_mark across"] = table([(k, t_, b_) for k in moves.APPLIED_KINDS for t_ in ("F", "C7", "F♯m")
                                              for b_ in between_names], moves.applied_mark)
    across_charts = [(k, c) for c, _ in across[:40] for k in ("C", "E♭", "F♯")]
    out["moves.chord_applied_words across"] = table([(k, c, loop, short) for k, c in across_charts
                                                     for loop in (False, True) for short in (False, True)],
                                                    moves.chord_applied_words)
    out["moves.chord_left_words across"] = table([(k, c, loop) for k, c in across_charts for loop in (False, True)],
                                                 moves.chord_left_words)
    return out


# ---------- chord prior ----------

def prior_songs(rng, n):
    """Made-up songs for the chord prior: [(chords [(start, end, numeral or None)], minor)], from a few loops of
    numerals (with a chord that stays, a no-chord gap, a pause of more than a second) and some random chords."""
    loops = [[(0, "maj"), (5, "maj"), (7, "maj"), (0, "maj")], [(0, "maj"), (9, "min"), (5, "maj"), (7, "maj")],
             [(0, "min"), (8, "maj"), (10, "maj"), (0, "min")], [(0, "min"), (5, "min"), (7, "maj"), (3, "other")]]
    out = []
    for k in range(n):
        loop = loops[rng.randrange(len(loops))]
        t, chords = 0.0, []
        for _ in range(rng.randrange(1, 12)):
            r = rng.random()
            num = loop[len(chords) % len(loop)] if r < 0.7 else None if r < 0.8 else (rng.randrange(12), rng.choice(chord_prior.KINDS))
            d = rng.choice([0.5, 1.0, 2.0, 4.0])
            chords.append((t, t + d, None if num is None else (pitch.Interval(num[0]), num[1])))
            t += d + (1.5 if rng.random() < 0.1 else 0.0)
        out.append((chords, loop[0][1] == "min"))
    return out


def snap_chord_prior():
    out = {}
    degrees = ["1", "b3", "3", "#5", "bb7", "b7", "7", "9", "#11", "b13", "13", "2", "4", "6", "8", "x", "", "##4"]
    out["chord_prior.harte_degree"] = table([(d,) for d in degrees], chord_prior.harte_degree)
    labels = ["C", "C:maj", "C:min", "Db:min7", "F#:7", "Bb:maj(*3)", "E:(1,b3,5)", "E:(1,b3,5)/b3", "A:sus4(b7)",
              "G:5", "G:1", "D:hdim7", "A:min(*b3,*5)", "C:maj6(9)", "Cb:aug", "E#:dim7", "B:13", "F:min11/5",
              "C:(1)", "C:", "C:(*3)", "N", "X", "", "H:maj", "C:foo", "C:maj(x)", "C:min/b7", "Ab:minmaj7", "D:6"]
    out["chord_prior.read_harte"] = table([(x,) for x in labels], chord_prior.read_harte)
    sets = [([pitch.Interval(i) for i in range(12) if mask >> i & 1],) for mask in range(1 << 12)]
    out["chord_prior.kind_of"] = table(sets, chord_prior.kind_of)
    out["chord_prior.numeral"] = table([(pitch.PitchClass(r), k, pitch.PitchClass(t)) for r in range(12)
                                        for k in chord_prior.KINDS for t in range(12)], chord_prior.numeral)
    nums = [(pitch.Interval(d), k) for d in range(12) for k in chord_prior.KINDS]
    out["chord_prior.name"] = table([(n,) for n in nums], chord_prior.name)
    out["chord_prior.unname"] = table([(x,) for x in ["0:maj", "7:min", "11:other", "3:dim", "x:maj", "5"]], chord_prior.unname)
    out["chord_prior.motion"] = table([(pitch.PitchClass(a), pitch.PitchClass(b)) for a in range(12) for b in range(12)],
                                      chord_prior.motion)
    out["chord_prior.roots_making"] = table([(m,) for m in chord_prior.MOTIONS], chord_prior.roots_making)
    rng = random.Random(0)
    prior = chord_prior.ChordPrior(0.5)
    for chords, minor in prior_songs(rng, 60):
        prior.add(chords, minor)
    seen = prior.numerals
    contexts = [[]] + [[a] for a in seen] + [[a, b] for a in seen[:12] for b in seen if a != b]
    out["chord_prior.ChordPrior.numerals"] = plain(seen)
    out["chord_prior.ChordPrior.mean_length"] = [plain(prior.mean_length)]
    out["chord_prior.ChordPrior.share"] = table([(m, n) for m in (False, True) for n in nums], prior.share)
    out["chord_prior.ChordPrior.frequency"] = table([(m, n) for m in (False, True) for n in nums], prior.frequency)
    out["chord_prior.ChordPrior.next"] = table([(m, c) for m in (False, True) for c in contexts], prior.next)
    out["chord_prior.ChordPrior.likeliest"] = table([(m, c, k) for m in (False, True) for c in contexts[:20] for k in (1, 3)],
                                                    prior.likeliest)
    out["chord_prior.ChordPrior.to_json"] = [plain(prior.to_json())]
    back = chord_prior.ChordPrior.from_json(json.loads(json.dumps(prior.to_json())))
    out["chord_prior.ChordPrior.from_json"] = [[plain(c), call(back.next, m, c)] for m in (False, True) for c in contexts[:30]]
    empty = chord_prior.ChordPrior()
    out["chord_prior.ChordPrior empty"] = [call(empty.share, False, nums[0]), call(empty.next, True, nums[:2]),
                                           plain(empty.mean_length), plain(empty.numerals)]
    loops = chord_prior.LoopMotionPrior(0.5)
    shapes = []
    for _ in range(300):
        n = rng.randrange(2, 6)
        cyc = [(pitch.PitchClass(rng.randrange(12)), rng.choice([1, 2, 4])) for _ in range(n)]
        sh = loop_shape.shape(cyc)
        if sh:
            loops.add(sh)
            shapes.append(plain(cyc))
    out["chord_prior.LoopMotionPrior.add"] = [len(shapes), shapes[:40]]
    out["chord_prior.LoopMotionPrior.next_change"] = table([(m,) for m in (None, *chord_prior.MOTIONS)], loops.next_change)
    out["chord_prior.LoopMotionPrior.out_of_slot"] = table([(s, m) for s in range(1, 5) for m in chord_prior.MOTIONS],
                                                           loops.out_of_slot)
    out["chord_prior.LoopMotionPrior.to_json"] = [plain(loops.to_json())]
    lb = chord_prior.LoopMotionPrior.from_json(json.loads(json.dumps(loops.to_json())))
    out["chord_prior.LoopMotionPrior.from_json"] = [call(lb.next_change, m) for m in (None, *chord_prior.MOTIONS)] + \
        [call(lb.out_of_slot, s, m) for s in range(1, 5) for m in chord_prior.MOTIONS]
    return out


# ---------- pads ----------

def snap_pads():
    """The two pad layouts on a patch of pads around the starting one, the nearest pads, and every quality's
    shape (a bass note alone and an unknown quality too)."""
    patch = [(a, b) for a in range(-9, 10) for b in range(-9, 10)]
    return {"pads.pitch": table(itertools.product(pads.LAYOUTS, patch), pads.pitch),
            "pads.note": table(itertools.product(pads.LAYOUTS, (0, 5, 11), patch[::5]), pads.note),
            "pads.mirror": table([(p,) for p in patch], pads.mirror),
            "pads.circle_of_fifths": table([(pitch.Interval(d),) for d in range(12)], pads.circle_of_fifths),
            "pads.distance": table([(p,) for p in patch], pads.distance),
            "pads.nearest": table(itertools.product(pads.LAYOUTS, map(pitch.Interval, range(-14, 30))),
                                  pads.nearest),
            "pads.nearest_note": table(itertools.product(pads.LAYOUTS, map(pitch.Interval, range(-3, 15))),
                                       pads.nearest_note),
            "pads.shape": table(itertools.product(pads.LAYOUTS, ALL_QUALITIES + [" (bass)"]), pads.shape),
            "pads.on_device": table([(p,) for p in patch], pads.on_device),
            "pads.turn": table([(p,) for p in patch], pads.turn),
            "pads.unturn": table([(p,) for p in patch], pads.unturn),
            "pads.held": table(itertools.product(patch[::7], range(-7, 8)), pads.held),
            "pads.device_pitch": table(itertools.product(PINNED_SETTINGS, patch[::3]), pads.device_pitch),
            "pads.window_notes": table([(s,) for s in PINNED_SETTINGS], pads.window_notes),
            "pads.span": table([(s,) for s in [*PINNED_SETTINGS, *STEPS[::7]]], pads.span),
            "pads.distinct": table([(s,) for s in [*PINNED_SETTINGS, *STEPS[::7]]], pads.distinct),
            "pads.steps_of": table([(s,) for s in [*PINNED_SETTINGS, (3, -2)]], pads.steps_of),
            "pads.line": table([(d,) for d in [*pads.NEIGHBOURS, (1, 1), (2, -1), (1, -2), (2, 0), (3, -3), (0, 0)]],
                               pads.line),
            "pads.room": table([(s,) for s in pads.SETTINGS], pads.room),
            "pads.zigzag": table(itertools.product([(0, 0), (2, -1)], pads.NEIGHBOURS, [(1, 0), (0, 1), (-1, 1)], range(0, 7, 3)),
                                 pads.zigzag),
            "pads.strip": table([(d,) for d in [*pads.NEIGHBOURS, (1, 1), (2, -1), (2, 0), (0, 0)]], pads.strip),
            "pads.strips": table([(s,) for s in pads.SETTINGS], pads.strips),
            "pads.region_triangles": table([(p,) for p in patch[::4]], pads.region_triangles),
            "pads.band": table([(d,) for d in [*pads.NEIGHBOURS, (1, 1), (2, -1), (2, 0), (0, 0)]], pads.band),
            "pads.bands": table([(s,) for s in pads.SETTINGS], pads.bands)}


def snap_exquis_lights():
    """The messages from the notes lit to the notes wanted: none, the same, all 128 on and off, and seeded pairs
    sharing some notes."""
    rng = random.Random(0)
    pairs = [((), ()), ((60,), (60,)), ((), tuple(range(128))), (tuple(range(128)), ()), ((60, 64, 67), (60, 65, 69)),
             ((67, 60, 64), (64, 60, 67))]
    for _ in range(300):
        lit = rng.sample(range(128), rng.randint(0, 12))
        pairs.append((tuple(lit), tuple(rng.sample(lit, rng.randint(0, len(lit))) + rng.sample(range(128), rng.randint(0, 8)))))
    return {"exquis_lights.messages": table(pairs, exquis_lights.messages)}


STEPS = [(p, q) for p in range(-9, 10) for q in range(-9, 10)]  # layouts: steps up-right and up-left
# The settings as the digests first pinned them. A setting added later gets an entry of its own ("pads.later settings"),
# so that its cases join no digest pinned before it
PINNED_SETTINGS = ("exquis", "tonnetz", "tonnetz_straight", "tonnetz_counter", "exquis_tilted", "tonnetz_fourths",
                   "chromatic")


def snap_best():
    """Which layout is best: the four measures on layouts with steps from -9 to 9 (the hand on 12 and on 24 notes,
    for some), the reach of the hand from pads on and off the device, the Tonnetz test."""
    window = list(pads.WINDOW)
    return {"best_layout.steps_away": table([(d,) for d in STEPS[::3]], best_layout.steps_away),
            "best_layout.nearby": table([(p,) for p in window + [(-1, 0), (11, 0), (5, -6)]], best_layout.nearby),
            "best_layout.complete": table([(s,) for s in [*PINNED_SETTINGS, *STEPS, (21, 0), (40, 1)]],
                                          best_layout.complete),
            "best_layout.under_hand": table(itertools.product(["tonnetz", "chromatic", (2, 9)], window[::4], (12, 24)),
                                            best_layout.under_hand),
            "best_layout.hand_variety": table([(s, n) for s in [*PINNED_SETTINGS, *STEPS[::4]] for n in (12, 24)],
                                              best_layout.hand_variety),
            "best_layout.measures": table([(s,) for s in [*PINNED_SETTINGS, *STEPS[::11]]], best_layout.measures),
            "best_layout.leg": table([(x,) for x in range(-14, 27)], best_layout.leg),
            "best_layout.comes_back": table(itertools.product(range(-26, 27), (12, 19, 24, 31)), best_layout.comes_back),
            "best_layout.is_tonnetz": table([(s,) for s in [*PINNED_SETTINGS, *STEPS]], best_layout.is_tonnetz),
            "pads.later settings": later_settings()}


def snap_harmony_tree():
    """Harmony trees (harmony_tree.py) on made-up sequences: strengths of made-up lengths, the three cheapest trees (as
    brackets, cost and rules) in two keys, on 12, 19 and 31 notes, with the default costs, no rhythm and the rhythm
    alone, some chords unread."""
    w, ht = waiting, harmony_tree
    pool = [w.Chord(p, f, v) for p in (-4, -2, -1, 0, 1, 2, 3, 5)
            for f, v in (("maj", ""), ("maj", "7"), ("min", "m7"), ("dim", "ø7"))] + [None]
    rng = random.Random(5)
    seqs = [[rng.choice(pool) for _ in range(rng.randint(1, 9))] for _ in range(24)]
    lengths = [[Fraction(rng.choice([2, 4, 4, 8, 6])) for _ in s] for s in seqs]

    def read(cs, beats, key, cl, costs):
        strong = ht.strengths(beats, Fraction(4))
        names = [f"c{i}" for i in range(len(cs))]
        return [strong] + [[t.text(names), round(t.cost, 9), [p.why for p in t.parts()]]
                           for t in ht.trees(cs, strong, key, cl, False, costs)]
    every = [ht.Costs(), ht.Costs(rhythm=0.0), ht.Costs(unexplained=1.0)]
    return {
        "harmony_tree.strength": table([(Fraction(o), Fraction(b)) for o in (0, 2, 3, 4, 8, 12, 16, 32, 64, 128, 6) for b in (3, 4)],
                                       ht.strength),
        "harmony_tree.trees": table([(cs, bs, k, cl, co) for cs, bs in zip(seqs, lengths, strict=True)
                                     for k in (w.Key(0, "major"), w.Key(3, "minor")) for cl in w.CLOCKS.values()
                                     for co in every[:: 1 if cl.n == 12 else 3]], read),
    }


def snap_schemas():
    """The stock progressions (schemas.py) and the chord they play next, on made-up charts."""
    s, qs = schemas, list(moves.NAMED_QUALITIES)
    chord = lambda r, q: moves.Chord(pitch.Interval(r), q)  # noqa: E731
    rng = random.Random(71)
    pool = [chord(r, q) for r, q in ((0, ""), (0, "maj7"), (0, "5"), (0, "7"), (9, "m"), (9, "m7"), (5, ""), (5, "maj7"), (5, "7"), (5, "m"),
                                     (7, ""), (7, "7"), (7, "sus4"), (2, "m"), (2, "m7"), (2, ""), (4, "m"), (4, "7"), (10, ""), (3, ""),
                                     (8, ""), (11, "m7♭5"), (6, "dim"), (9, "7"), (10, "5"))]
    charts = [[]] + [[c] for c in pool] + [[rng.choice(pool) for _ in range(rng.randint(2, 6))] for _ in range(150)]
    fams = ("maj", "min", "dim", "open")
    return {
        "schemas.SCHEMAS": [[[], plain([(tuple(x), x.chords) for x in s.SCHEMAS])]],
        "schemas._read": table([(w,) for w in dict.fromkeys(w for x in s.SCHEMAS for w in x.numerals.split())] + [("vii°",), ("♭II5",)], s._read),
        "schemas.NEXT_COUNTS": [[[], plain(s.NEXT_COUNTS)]],
        "schemas._once": table([([(c.root, s.third_family(c.quality)) for c in ch for _ in range(k)],) for ch in charts[:40] for k in (1, 2)], s._once),
        "schemas._back": table([(ch, (pitch.Interval(r), f)) for ch in charts[30:60] for r in (0, 5, 9) for f in fams], s._back),
        "schemas.word_of": table([((pitch.Interval(r), f),) for r in range(12) for f in fams], s.word_of),
        "schemas._by_root": table([(s.next_in_schemas(ch, minor), ch[-1].root) for ch in charts[1:60] for minor in (False, True)], s._by_root),
        "schemas._target": table([(c,) for c in pool], s._target),
        "schemas.count_next": table([({f"song {k}": [(rng.random() < 0.3, [(pitch.Interval(rng.choice((0, 0, 5, 7, 9, 10))), rng.choice(fams[:2]))
                                                                           for _ in range(rng.randint(0, 9))]) for _ in range(rng.randint(1, 3))]
                                       for k in range(n)},) for n in (0, 9, 25, 60)]
                                    # 200 songs from I: 3 to ♭VI (under one in ONE_IN), 4 to ♭III, the rest to IV
                                    + [({f"song {k}": [(False, [(pitch.Interval(0), "maj"), (pitch.Interval(8 if k < 3 else 3 if k < 7 else 5), "maj")])]
                                         for k in range(200)},)], s.count_next),
        "schemas.next_chords": table([(c, minor, st) for c in charts for minor in (False, True) for st in (None, *s.STYLES)], s.next_chords),
        "schemas.borrowed_pull": table([(a, b) for a in pool for b in pool], s.borrowed_pull),
        "schemas.phrase_step": table([(a, b) for a in pool for b in pool], s.phrase_step),
        "schemas.third_family": table([(q,) for q in qs], s.third_family),
        "schemas._agree": table([((pitch.Interval(a), f), (pitch.Interval(0), h)) for a in (0, 5) for f in fams for h in fams], s._agree),
        "schemas._from_major_home": table([(x, i) for x in s.SCHEMAS for i in range(6)], s._from_major_home),
        "schemas.dressed": table([(c, a, q) for c in pool for a in (None, chord(9, "m"), chord(5, "")) for q in
                                  ("", "m", "5", "7", "maj7", "m7", "sus4", "6")], s.dressed),
        "schemas.next_in_schemas": table([(c, minor, st) for c in charts for minor in (False, True)
                                          for st in ((), *((x,) for x in s.STYLES), ("rock", "soul"))], s.next_in_schemas),
    }


def snap_waiting():
    """Chords left waiting (waiting.py) on made-up chords: the rules on pairs of a pool of chords in two keys, the piles
    and the next chords after made-up progressions, loops' rings and homes, endings, names and spellings, on 12, 19 and
    31 notes, without and with the pop steps."""
    w = waiting
    pool = [w.Chord(p, f, v) for p in (-6, -5, -4, -2, -1, 0, 1, 2, 3, 4, 5, 7)
            for f, v in (("maj", ""), ("maj", "7"), ("maj", "maj7"), ("min", "m7"), ("dim", ""), ("dim", "°7"))]
    keys = [w.Key(0, "major"), w.Key(3, "minor"), w.Key(-2, "dorian")]
    clocks = list(w.CLOCKS.values())
    rng = random.Random(11)
    progs = [[rng.choice(pool) for _ in range(rng.randint(1, 6))] for _ in range(40)]
    return {
        "waiting.dep": table([(y, x, k, cl, pop) for y in pool[::5] for x in pool[::3] for k in keys for cl in clocks
                              for pop in (False, True)], w.dep),
        "waiting.climb": table([(y, x, k, cl) for y in pool[::5] for x in pool[::3] for k in keys for cl in clocks]
                               + [(w.Chord(p + 1, "maj", "7"), w.Chord(p, "min"), k, cl) for p in range(-4, 5) for k in keys for cl in clocks], w.climb),
        "waiting.in_mode": table([(c, k, cl) for c in pool for k in keys for cl in clocks], w.in_mode),
        "waiting.pile": table([(p, k, cl, pop) for p in progs[:20] for k in keys[:2] for cl in clocks for pop in (False, True)], w.pile),
        "waiting.waiting": table([(p, k, cl) for p in progs for k in keys for cl in clocks], w.waiting),
        "waiting.ring": table([(p, k, cl, pop) for p in progs[::2] for k in keys for cl in clocks for pop in (False, True)], w.ring),
        "waiting.home": table([(p, cl, pop, 0) for p in progs[::2] for cl in clocks for pop in (False, True)], w.home),
        "waiting.ending": table([(a, b, k, cl) for a in pool[::4] for b in pool[::4] for k in keys[:2] for cl in clocks], w.ending),
        "waiting.candidates": table([(w.Key(t, m), cl) for t in (-3, 0, 2) for m in w.MODES for cl in clocks], w.candidates),
        "waiting.next_chords": table([(w.pile(p, keys[0], cl)[-1], keys[0], cl, pop) for p in progs[:15] for cl in clocks
                                      for pop in (False, True)], w.next_chords),
        "waiting.way_home": table([(w.pile(p, keys[1], cl)[-1], keys[1], cl) for p in progs[15:30] for cl in clocks], w.way_home),
        "waiting.name": table([(p,) for p in range(-22, 23)], w.name),
        "waiting.degree": table([(p,) for p in range(-22, 23)], w.degree),
        "waiting.place_of_name": table([(w.name(p),) for p in range(-22, 23)], w.place_of_name),
        "waiting.chord_of": table([(r, list(ts)) for r in ("C", "F♯", "B♭") for ts in ((0, 4, 7), (0, 4, 7, 10), (0, 4, 7, 11),
                                   (0, 3, 7, 10), (0, 3, 6), (0, 3, 6, 10), (0, 3, 6, 9), (0, 5, 7), (0, 4, 8), (0, 3, 7, 11))], w.chord_of),
        "waiting.semitones": table([(p, cl) for p in range(-12, 13) for cl in clocks], w.semitones),
        "waiting.place_of": table([(x,) for x in range(-13, 14)], w.place_of),
        # The three jazz moves: every root above a °7, a 7 or a maj7 before a chord of the same kind or a triad, then
        # made-up chains of each (♯iv°7 I, dominants down by half steps, maj7s down by major thirds) piled
        "waiting.dep jazz": table([(w.Chord(p, f, v), w.Chord(0, f2, v2), keys[0], cl, False) for p in range(-8, 9)
                                   for f, v in (("dim", "°7"), ("maj", "7"), ("maj", "maj7"))
                                   for f2, v2 in (("maj", ""), (f, v)) for cl in clocks], w.dep),
        "waiting.pile jazz": table([(cs, keys[0], cl, False) for cs in (
            [w.Chord(-1, "maj", "7"), w.Chord(6, "dim", "°7"), w.Chord(0, "maj", "7")],
            [w.Chord(-2, "maj", "7"), w.Chord(3, "maj", "7"), w.Chord(-4, "maj", "7"), w.Chord(1, "maj", "7")],
            [w.Chord(0, "maj", "maj7"), w.Chord(-4, "maj", "maj7"), w.Chord(4, "maj", "maj7"), w.Chord(0, "maj", "maj7")])
            for cl in clocks], w.pile),
    }


def later_settings():
    """The settings added after the digests were first pinned (the counter-tilted Exquis): every function above that
    takes a setting, on each."""
    later = [s for s in pads.SETTINGS if s not in PINNED_SETTINGS]
    patch = [(a, b) for a in range(-9, 10) for b in range(-9, 10)][::3]
    calls = [("device_pitch", pads.device_pitch, (p,)) for p in patch] + [
        (f.__name__, f, ()) for f in (pads.window_notes, pads.span, pads.distinct, pads.steps_of, best_layout.complete,
                                      best_layout.measures, best_layout.is_tonnetz)] + [
        ("hand_variety", best_layout.hand_variety, (n,)) for n in (12, 24)]
    return [[plain([s, name, *args]), call(f, s, *args)] for s in later for name, f, args in calls]


# ---------- cadential sets ----------

def snap_cadential():
    """The cadential-set reading of the key (cadential.py) on made-up chords: see the docstring's list."""
    c_major = list(modes.chords_on(0, modes.MAJOR))
    sets = [list(s) for n in range(len(c_major) + 1) for s in itertools.combinations(c_major, n)]
    sets += [s + [(1, "maj")] for s in sets[::5]] + [s + [(4, "maj")] for s in sets[::7]]
    rng = random.Random(0)
    runs = []
    for tonic in (0, 7, 9, 3):
        own = list(modes.chords_on(tonic, modes.MAJOR))
        for _ in range(4):
            seq = []
            for i in range(40):
                r = rng.random()
                chord = (rng.choice(own) if r < 0.8 else None if r < 0.88 else (rng.randrange(12), rng.choice(("maj", "min", "dim"))))
                seq.append((float(i), chord, float(rng.choice((1, 1, 2, 4)))))
            runs.append(seq)

    def drive(seq, tolerance, min_weight):
        first_t, first, last, tracker = cadential.follow(seq, tolerance=tolerance, min_weight=min_weight)
        steps = []
        t = cadential.CadentialTracker(tolerance=tolerance, min_weight=min_weight)
        for _, chord, w in seq:
            r = t.add(chord, w)
            steps.append([r.candidates, r.settled])
        return [first_t, first, last, None if last is None else cadential.major_or_minor(tracker, last), steps]

    return {"cadential.key_chords": table(itertools.product(range(12), modes.BRIGHTNESS), lambda t, m: sorted(cadential.key_chords(t, m))),
            "cadential.minimal_sets": table([(m,) for m in modes.BRIGHTNESS], lambda m: [sorted(s) for s in cadential.minimal_sets(m)]),
            "cadential.holding": table(itertools.product(sets, (modes.MAJOR, modes.MINOR)), cadential.holding),
            "cadential.is_cadential": table(itertools.product(sets, (0, 7, 9), (modes.MAJOR, modes.MINOR)), cadential.is_cadential),
            "cadential.triad_of": table(itertools.product((0, 11), [*harmony.CHORDS, *harmony.EXTENDED, "xyz"]), cadential.triad_of),
            "cadential.follow": table(itertools.product(runs, (0.0, 0.1, None), (0.0, 2.0)), drive)}


# ---------- key path ----------

def snap_keypath():
    """The key path (keypath.py) on made-up chords: see the docstring's list."""
    triads = [(r, k) for r in range(12) for k in ("maj", "min", "dim")]
    places = [keypath.Place(t, m) for t in (0, 7, 9) for m in modes.BRIGHTNESS]
    rng = random.Random(0)
    runs = []
    for tonic, mode in ((0, "major"), (9, "minor"), (2, "Dorian"), (7, "Mixolydian")):
        own = list(modes.chords_on(tonic, mode))
        seq = []
        for i in range(36):
            if i == 18 and tonic == 0:
                own = list(modes.chords_on(7, "major"))  # a change of key half way
            r = rng.random()
            root, kind = rng.choice(own) if r < 0.8 else (rng.randrange(12), rng.choice(("maj", "min", "dim")))
            seq.append(keypath.Heard((root, kind), frozenset(modes.notes((root, kind))), float(rng.choice((1, 2, 4)))))
        runs.append(seq)
    for text in ("C F G C C F G C C F G C C Em G C D G Em C G Am D G G C D G Em G D G", "C Bb F C C Bb F C",
                 "Am F C G Am F C E Am", "C F G C Ab Bb Ab Bb C F G C"):  # a change with pivots, a mode, borrowed runs
        runs.append([keypath.heard(n, 4.0) for n in text.split()])

    def reading(r):
        return [[k.name() if k else None for k in r.keys], r.tags]

    def heard(h):
        return None if h is None else [h.triad, sorted(h.notes), h.beats]
    names = ["C", "Am7", "Bbmaj7/D", "C#m7b5", "Gsus4", "E7#9", "F6", "Ddim7", "Eaug", "N.C.", "xyz"]
    labels = ["C#:min7", "G:maj/3", "F", "B:hdim7", "D:sus4(b7)", "E:7(#9)", "A:maj6", "N", "Bb:min(9)"]
    return {"keypath.tag": table(itertools.product(triads, places), lambda c, p: keypath.tag(keypath.Heard(c, frozenset(modes.notes(c))), p)),
            "keypath.borrowed_from": table(itertools.product(triads, places), keypath.borrowed_from),
            "keypath.meant": table(itertools.product(triads, places[:7]), keypath.meant),
            "keypath.heard": table([(n,) for n in names], lambda n: heard(keypath.heard(n))),
            "keypath.heard_label": table([(n,) for n in labels], lambda n: heard(keypath.heard_label(n))),
            "keypath.read": table([(r,) for r in runs], lambda r: reading(keypath.read(r))),
            "keypath.read repeats": table([(r,) for r in runs], lambda r: reading(keypath.read(r, keypath.Costs(repeats=1.0)))),
            "keypath.votes arrival_gate": table(itertools.product([[dataclasses.replace(h, sure=s, strength=2) for h, s in zip(r, itertools.cycle((1.0, 0.3, 0.6)))] for r in runs], places[:7]), lambda r, p: sorted((k.name(), round(v, 6)) for k, v in keypath.votes(r, p, keypath.Costs(arrival=1.0, cycle=1.0, arrival_gate=0.5)).items())),
            "keypath.read third_unsure": table([(r,) for r in runs], lambda r: reading(keypath.read(r, keypath.Costs(third_unsure=0.25)))),
            "keypath.follow third_unsure": table([(r,) for r in runs], lambda r: reading(keypath.follow(r, 8.0, keypath.Costs(third_unsure=0.25)))),
            "keypath.read harmonic": table([(r,) for r in runs], lambda r: reading(keypath.read(r, keypath.Costs(harmonic=1.0)))),
            "keypath.follow harmonic": table([(r,) for r in runs], lambda r: reading(keypath.follow(r, 8.0, keypath.Costs(harmonic=1.0)))),
            "keypath.harmonic keys": table([(t, m) for t in range(12) for m in keypath.HARMONIC], lambda t, m: [
                list(keypath.degree_triads(keypath.Place(pitch.PitchClass(t), m))), keypath.parent(keypath.Place(pitch.PitchClass(t), m)),
                [keypath.tag(keypath.Heard(c, frozenset(modes.notes(c))), keypath.Place(pitch.PitchClass(t), m)) for c in triads]]),
            "keypath.votes leading": table(itertools.product(runs, places[:7]), lambda r, p: sorted((k.name(), round(v, 6)) for k, v in keypath.votes(r, p, keypath.Costs(leading=1.0)).items())),
            "keypath.repeated": table([(r, i) for r in runs[-4:] for i in range(len(r))], keypath.repeated),
            "keypath.follow": table(itertools.product(runs, (8.0, 16.0), (0.0, 8.0)), lambda r, lag, hold: reading(keypath.follow(r, lag, None, hold))),
            "keypath.follow rethink": table(itertools.product(runs, (2.0, 8.0)), lambda r, m: reading(keypath.follow(r, 8.0, None, 0.0, m))),
            "keypath.candidates": table([(r,) for r in runs], lambda r: [[st.first, st.last, [[h.name(), round(v, 6), t] for h, v, t in st.homes]]
                                                                         for st in keypath.candidates(r, [keypath.KEYS.index(k) for k in keypath.read(r).keys if k is not None])]),
            "keypath.votes": table(itertools.product(runs, places[:7]), lambda r, p: sorted((k.name(), round(v, 6)) for k, v in keypath.votes(r, p, keypath.Costs()).items())),
            "keypath.votes resolve": table(itertools.product(runs, places[:7]), lambda r, p: sorted((k.name(), round(v, 6)) for k, v in keypath.votes(r, p, keypath.Costs(resolve=0.2)).items())),
            "keypath.votes ending": table(itertools.product(runs, places[:7]), lambda r, p: sorted((k.name(), round(v, 6)) for k, v in keypath.votes(r, p, keypath.Costs(ending=2.0)).items())),
            "keypath.votes cycle": table(itertools.product(runs, places[:7]), lambda r, p: [sorted((k.name(), round(v, 6)) for k, v in keypath.votes(r, p, keypath.Costs(cycle=1.0, cycle_bar=b, cycle_norm=n, ending=2.0, ending_open=1.0)).items()) for b, n in ((0.0, 0.0), (2.0, 0.0), (0.0, 1.0))]),
            "keypath.votes melody": table(itertools.product(runs, places[:7]), lambda r, p: sorted(
                (k.name(), round(v, 6)) for k, v in keypath.votes([dataclasses.replace(h, tune=((h.triad[0] if h.triad else p.tonic, 1.0),)) for h in r],
                                                                   p, keypath.Costs(melody=0.5)).items())),
            "keypath.resolve_score": table(itertools.product(runs, places), lambda r, p: keypath.resolve_score(keypath.as_loop(r), p))}


# ---------- modes ----------

def snap_modes():
    """The seven modes, their chords, and loops read from a home chord: every loop of four chords of a mode
    on A♭ (with two chords from outside it in Locrian, Dorian and Lydian), then lists that are not four
    chords."""
    names, home = modes.BRIGHTNESS, 8
    out = {"modes.step": table(itertools.product(range(-2, 16), range(7), (12, 24, 19)), modes.step),
           "modes.steps": table([(m,) for m in names], modes.steps),
           "modes.chords": table([(m,) for m in names], modes.chords),
           "modes.chords_on": table(itertools.product(range(12), names), modes.chords_on),
           "modes.tritone": table([(m,) for m in names], modes.tritone),
           "modes.fifths": table([(m,) for m in names], modes.fifths),
           "modes.parent": table(itertools.product(range(12), names), modes.parent),
           "modes.notes": table([((r, k),) for r in range(12) for k in modes.TRIADS], modes.notes),
           "modes.key_chords": table([(False,), (True,)], modes.key_chords),
           "modes.mirror_mode": table([(a, b, h, m) for a in range(12) for b in range(12) for h in (0, 2, 9) for m in names],
                                      modes.mirror_mode),
           "modes.mode_from": table(itertools.product((0, 2, 9), names, range(12)), modes.mode_from),
           "modes.same_home_mode": table([(a, b, h, m) for a in range(12) for b in range(12) for h in (0, 2, 9) for m in names],
                                         modes.same_home_mode),
           "modes.home_chord_mirror": table([(a, b, h, m) for a in range(12) for b in range(12) for h in (0, 2, 9) for m in names],
                                            modes.home_chord_mirror),
           "modes.borrowing": table([((r, k), h, m) for r in range(12) for k in modes.TRIADS for h in (0, 2, 9) for m in names],
                                    modes.borrowing),
           "modes.slide": table([(loop, h, m, by) for h in (0, 2, 9) for m in names for by in range(-8, 9)
                                 for loop in (modes.chords_on(h, m)[:4], [modes.chords_on(h, m)[k] for k in (0, 4, 1, 3)],
                                              [((h + 7) % 12, "min"), (h, "maj")])], modes.slide),
           "modes.chain": table([(g, d, st, n) for n in (12, 19, 24, 31) for g in (1, 5, 7, 11, 14, 18) for d in (1, 5, 7)
                                 for st in (0, 3, 11, 40)], modes.chain),
           "modes.chain_step": table([(g, d, st, n) for n in (12, 19, 31) for g in (5, 7, 11) for d in (5, 7) for st in range(9)],
                                     modes.chain_step),
           "modes.brighter": table(itertools.product(names, range(-7, 8)), modes.brighter),
           "modes.changed": table(itertools.product(names, names), modes.changed),
           "modes.characteristic": table([(m,) for m in names], modes.characteristic),
           "modes.characteristic_chords": table(itertools.product((0, 2, 9), names), modes.characteristic_chords),
           "modes.relatives": table(itertools.product((0, 2, 9), names), modes.relatives)}
    # a loop read as a mode or a mixture: the guide's loops and made-up ones (no chord, a chord no mode holds, an
    # augmented triad, a lone note, the tritone alone, sevenths and ninths), on three home notes, preferring each mode
    made = [[], [[4, 8, 11]], [[0, 4, 8]], [[0]], [[6]], [[0, 6]], [[0, 4, 7], [0, 3, 7]], [[2, 5, 9, 0], [7, 11, 2, 5, 9]],
            [[0, 4, 7], [8, 0, 3], [10, 2, 5], [5, 8, 0], [1, 5, 8]], [[9, 0, 4], [9, 0, 4], [2, 5, 9]]]
    loops = [[[(x + d0) % 12 for x in shapes.tones(sh)] for d0, sh in cs] for _, cs in modes.MIXTURE_LOOPS] + made
    out["modes.mixture"] = table([([[(x + h) % 12 for x in c] for c in loop], h, m) for loop in loops for h in (0, 2, 9)
                                  for m in names], modes.mixture)
    out["modes.MIXTURE_LOOPS"] = table([()], lambda: modes.MIXTURE_LOOPS)
    # the line of fifths: positions on four clocks (the fifth of 24 reaching half the notes), the window, the places and
    # the centre of every set of up to three notes and of the modes, the windows and notes outside, the loops as above
    sets = [list(c) for k in range(4) for c in itertools.combinations(range(12), k)] + [list(modes.steps(m)) for m in names]
    out["modes.line_position"] = table([(d, low, g, n) for n, g in ((12, 7), (12, 5), (19, 11), (24, 14), (31, 18))
                                        for low in (-9, -6, -5, -4, 0) for d in range(n)], modes.line_position)
    out["modes.line_degree"] = table([(k,) for k in range(-15, 16)], modes.line_degree)
    out["modes.line_low"] = table([(ds,) for ds in sets], modes.line_low)
    out["modes.line_place"] = table([(ds,) for ds in sets], modes.line_place)
    out["modes.line_centre"] = table([(modes.line_place(ds),) for ds in sets], lambda ks: str(modes.line_centre(ks)))
    out["modes.mode_window"] = table([(m,) for m in names], modes.mode_window)
    out["modes.line_windows"] = table(itertools.product(range(-7, 3), range(-2, 8)), modes.line_windows)
    out["modes.line_outside"] = table([(modes.line_place(ds), m) for ds in sets[::7] for m in names], modes.line_outside)
    out["modes.line_reading"] = table([([[(x + h) % 12 for x in c] for c in loop], h, m) for loop in loops if loop
                                       for h in (0, 2, 9) for m in names],
                                      lambda loop, h, m: {**modes.line_reading(loop, h, m),
                                                          "centre": str(modes.line_reading(loop, h, m)["centre"])})
    out["modes.SECTION_PAIRS"] = table([()], lambda: (modes.SECTION_PAIRS, modes.SUPERMODE, modes.LINE_LOWS, modes.LINE_LOW))
    out["modes.PENTATONIC_TRIADS"] = table([()], lambda: modes.PENTATONIC_TRIADS)
    # the roots' run: none, two, a run, a gap, a repeat, a chord with no place, a chord with no note
    out["modes.root_run"] = table([([],), ([[0, 4, 1]],), ([[0], [1]],), ([[0], [1], [-1]],), ([[0], [-4], [-2]],),
                                   ([[0], [1], [1], [2]],), ([[None, 1], [0], [1], [2]],), ([[], [0], [1], [2]],),
                                   ([[3], [-3], [0], [-1], [1], [2], [-2]],)], modes.root_run)
    out["modes.two_forms"] = table([(ks,) for ks in ([], [0, 7], [-3, 4, -2, 5], [0, 6], [-6, 1, 8], list(range(-5, 7)))],
                                   modes.two_forms)
    # how near another key is: the printed tables, and each measure from C major and A minor (and from E♭ major and
    # F♯ minor) to every key
    out["modes.LERDAHL_REGIONS"] = table([()], lambda: (modes.LERDAHL_REGIONS, modes.KK_QUOTED, modes.COHN_LERDAHL))
    homes = [(0, False), (9, True), (3, False), (6, True)]
    pairs = [(h, hm, t, m) for h, hm in homes for t in range(12) for m in (False, True)]
    out["modes.key_scale"] = table([(t, m) for t in range(12) for m in (False, True)], modes.key_scale)
    out["modes.key_parent"] = table([(t, m) for t in range(12) for m in (False, True)], modes.key_parent)
    for f in (modes.key_move, modes.shared_notes, modes.lerdahl_distance, modes.kk_correlation, modes.shared_chords):
        out[f"modes.{f.__name__}"] = table(pairs, f)
    # the chords listed with each scale shown (scales.shown) on every tonic, in a minor and a major key, and with an
    # added note that is not the leading tone or with the leading tone in the scale itself
    shown = [(t, *scales.shown(t, n, m)) for t in range(12) for n in scales.SCALES for m in (False, True)]
    out["modes.key_triads"] = table([(t, s, [p for p, _ in a]) for t, s, a in shown]
                                    + [(9, scales.pcs(9, "minor"), [6]), (9, scales.pcs(9, "harmonic minor"), [8])],
                                    modes.key_triads)
    heard =[[n for n in range(12) if bits >> n & 1] for bits in range(4096)]
    out["modes.fits"] = table([(h, 0) for h in heard] + [(h, 7) for h in heard[::5]], modes.fits)
    loops = []
    for mode in names:
        guests = [((home + 1) % 12, "maj"), (home, "maj")] if mode in ("Locrian", "Dorian", "Lydian") else []
        loops += [(list(loop), home, mode) for loop in itertools.product([*modes.chords_on(home, mode), *guests], repeat=4)]
    loops += [([], 0, "major"), ([(0, "maj"), (7, "maj")], 0, "major"), ([(0, "maj")] * 4, 0, "Dorian"),
              ([(0, "maj"), (5, "maj"), (7, "maj"), (9, "min"), (2, "min")], 0, "major")]
    out["modes.reading"] = table(loops, modes.reading)
    return out


# ---------- rhythm and analysis: notes arriving as they do live ----------

# A made-up piece: ([(bass note, the chord's notes, beats)], tempo, repeats)
LIVE_PIECES = {
    "pop": ([(0, (0, 4, 7), 4), (11, (7, 11, 2), 4), (9, (9, 0, 4), 4), (5, (5, 9, 0), 4)], 120, 3),
    "waltz": ([(9, (9, 0, 4), 3), (2, (2, 5, 9), 3), (4, (4, 8, 11, 2), 3), (9, (9, 0, 4), 3)], 100, 3),
    "ten beats": ([(0, (0, 4, 7), 2), (1, (1, 5, 8), 2), (3, (3, 7, 10), 3), (3, (8, 0, 3), 3)], 124, 4),
    "long chords": ([(9, (9, 0, 4), 8), (5, (5, 9, 0), 8), (0, (0, 4, 7), 8), (4, (4, 8, 11), 8)], 140, 2),
    "two-beat chords": ([(3, (3, 7, 10), 2), (2, (10, 2, 5), 2), (0, (0, 3, 7), 2), (8, (8, 0, 3), 2)], 76, 4),
}
LIVE_STYLES = ("block", "arp", "broken", "sparse", "rubato")
LIVE_STEP = 0.02  # the live tools hand notes over in 20 ms blocks


def live_notes(piece, bpm, repeats, style, rng):
    """[(onset, offset, pitch, velocity)] of a piece played in one style: block chords on every beat, an
    arpeggio three notes to a beat over a held bass, a broken left hand under held chords, a sparse bass
    with one chord per change, or block chords off the grid by up to 0.12 s with uneven velocities."""
    beat = 60 / bpm
    out, t, k = [], 0.5, 0
    for _ in range(repeats):
        for bass_pc, upper, length in piece:
            bass = 36 + bass_pc
            ups = sorted(52 + (p - 52) % 12 for p in upper)
            for j in range(length):
                b0 = t + j * beat
                accent = 95 if (k + j) % 4 == 0 else 75
                if style == "block":
                    out += [(b0, b0 + 0.9 * beat, p, accent) for p in [bass] + ups]
                elif style == "arp":
                    if j == 0:
                        out.append((b0, t + length * beat - 0.05, bass, accent))
                    pattern = ups + ups[-2:0:-1]
                    for h in range(3):
                        e0 = b0 + h * beat / 3
                        out.append((e0, e0 + 0.3 * beat, pattern[(3 * j + h) % len(pattern)], 70))
                elif style == "broken":
                    left = [bass, bass + 7, bass + 12, bass + 7]
                    for h in range(2):
                        e0 = b0 + h * beat / 2
                        out.append((e0, e0 + 0.45 * beat, left[(2 * j + h) % 4], accent - 10))
                    if j % 2 == 0:
                        out += [(b0, b0 + 1.8 * beat, p + 12, 72) for p in ups]
                elif style == "rubato":
                    late = rng.uniform(-0.12, 0.12)
                    out += [(b0 + late, b0 + late + 0.8 * beat, p, rng.randint(50, 110)) for p in [bass] + ups]
                else:  # sparse
                    out += [(b0, b0 + 0.8 * beat, bass, accent), (b0, b0 + 0.8 * beat, bass + 12, accent - 10)]
                    if j == 0:
                        out += [(b0, t + length * beat - 0.05, p, 70) for p in ups]
            t += length * beat
            k += length
    return out


def live_events(notes):
    events = [Event("on", p, v, on) for on, _, p, v in notes] + [Event("off", p, 0, off) for _, off, p, _ in notes]
    return sorted(events, key=lambda e: (e.time, e.kind == "on", e.pitch))


def live_runs():
    """[(label, notes, guesses shown within the beat, the beat in seconds when it is given)]: every piece
    in every style, and two with the tempo given."""
    rng = random.Random(7)
    runs = [(f"{name}, {style}", live_notes(piece, bpm, repeats, style, rng), style in ("block", "arp", "rubato"), None)
            for name, (piece, bpm, repeats) in LIVE_PIECES.items() for style in LIVE_STYLES]
    for name, style, guesses in (("pop", "block", True), ("waltz", "arp", False)):
        piece, bpm, repeats = LIVE_PIECES[name]
        runs.append((f"{name}, {style}, tempo given", live_notes(piece, bpm, repeats, style, rng), guesses, 60 / bpm))
    # A pickup: one beat of G before the loop, so that bars start on an odd beat (beat 1 is the second beat
    # heard); with two-beat chords, half of the chords then start in the middle of a bar
    for name in ("pop", "two-beat chords"):
        piece, bpm, repeats = LIVE_PIECES[name]
        pickup = live_notes([(7, (7, 11, 2), 1)], bpm, 1, "block", rng)
        loop = [(on + 60 / bpm, off + 60 / bpm, p, v) for on, off, p, v in live_notes(piece, bpm, repeats + 1, "block", rng)]
        runs.append((f"{name} after a one-beat pickup, block", pickup + loop, True, None))
    return runs


def drive_beats(notes, tracker):
    """A BeatTracker fed the notes' onsets in 20 ms blocks: each beat it emits, with the grid it is on."""
    events = [e for e in live_events(notes) if e.kind == "on"]
    out, i = [], 0
    for step in range(1, int((max(n[1] for n in notes) + 1.0) / LIVE_STEP) + 1):
        now = LIVE_STEP * step
        while i < len(events) and events[i].time <= now:
            tracker.add_onset(events[i].time, events[i].pitch, events[i].velocity)
            i += 1
        for t in tracker.update(now):
            out.append(plain({"now": now, "beat": t, "bpm": tracker.bpm, "confidence": tracker.confidence,
                              "anchor": tracker.anchor, "count": tracker.count}))
    return out


def snap_rhythm():
    out = collections.defaultdict(list)
    # The beat, with a shorter window and other tempo limits than the default, on the block and arpeggio
    # runs (the default tracker runs inside the Analyzer below, on every run)
    for label, notes, _, fixed in live_runs():
        if "block" in label or "arp" in label:
            tracker = rhythm.BeatTracker(4.0, 60, 180, 100)
            tracker.fixed = fixed
            out["rhythm.BeatTracker"] += [[[label, i], row] for i, row in enumerate(drive_beats(notes, tracker))]
    out["rhythm.BeatTracker"].append(["no onsets", [call(rhythm.BeatTracker().update, 3.0), plain(rhythm.BeatTracker().bpm)]])

    # The bar: 4 beats with beat 1 on index 1, then 3 beats, chord changes and bass notes mostly on beat 1;
    # then beats with no cue at all
    rng = random.Random(3)
    for label, n in (("4 then 3", 150), ("no cue", 20)):
        bars = rhythm.BarTracker()
        for k in range(n):
            if label == "no cue":
                bars.add_beat(k, False, 0.0)
            else:
                first = (k - 1) % 4 == 0 if k < 80 else (k - 80) % 3 == 0
                bars.add_beat(k, first or rng.random() < 0.1, rng.random() * (2 if first else 0.5))
            out["rhythm.BarTracker"].append([[label, k], plain({"bar": bars.bar, "candidate": bars._candidate,
                                                               "held": bars._candidate_n, "means": bars.means})])

    # The loop: two-beat chords in a cycle of 6 beats, four-beat chords in a cycle of 16, one loop then
    # another, beats with nothing in them, and beats that never repeat
    chords = [(0, 4, 7), (7, 11, 2), (9, 0, 4), (5, 9, 0), (2, 5, 9), (4, 7, 11)]

    def beat_of(k, held, length):
        tones = chords[(k // held) % (length // held)]
        return [1.0 if pc in tones else 0.0 for pc in range(12)], tones[0]

    kinds_of_loop = {"6 beats": lambda k: beat_of(k, 2, 6), "16 beats": lambda k: beat_of(k, 4, 16),
                     "8 then 12 beats": lambda k: beat_of(k, 2, 8) if k < 40 else beat_of(k, 4, 12),
                     "silence": lambda k: ([0.0] * 12, None),
                     "no loop": lambda k: ([rng.random() for _ in range(12)], rng.randrange(12))}
    for label, beat in kinds_of_loop.items():
        loop = rhythm.LoopTracker()
        for k in range(90):
            loop.add_beat(*beat(k))
            out["rhythm.LoopTracker"].append([[label, k], plain({
                "length": loop.length, "start": loop.start, "position": loop.position(k), "bar": loop.bar_length(),
                "candidate": loop._candidate, "kept": len(loop.features)})])
    return dict(out)


def drive_analyzer(notes, guesses, fixed):
    """The Analyzer fed the notes in 20 ms blocks, as scripts/live_piano.py feeds it -> (what it shows
    after each beat, each chord change it reports, its summary at the end, the loop's shape after each beat)."""
    an = analysis.Analyzer(provisional=guesses)
    an.beats.fixed = fixed
    events = live_events(notes)
    beat_rows, changes, shapes, i = [], [], [], 0
    for step in range(1, int((max(n[1] for n in notes) + 1.0) / LIVE_STEP) + 1):
        now = LIVE_STEP * step
        first, shown = i, len(an.timeline)
        while i < len(events) and events[i].time <= now:
            i += 1
        for change in an.update(events[first:i], now):
            changes.append(plain({"now": now, "change": change, "name": an.chord_name(change.chord)}))
        for index, start, chord in an.timeline[shown:]:
            beat_rows.append(plain({
                "beat": index, "start": start, "chord": an.chord_name(chord), "loop_info": call(an.loop_info),
                "position": call(an.display_position, index), "loop_length": an.loop_length, "bar": call(an.bar_length),
                "steady": an.steady, "bpm": an.beats.bpm, "confidence": an.beats.confidence, "anchor": an.beats.anchor,
                "bars": an.bars.bar, "loop": [an.loop.length, an.loop.start, an.loop.position(index)],
                "origin": call(an.loop_origin), "key": an.key.key, "guess": an.guess}))
            shapes.append(call(an.loop_shape))
    end = plain({"tempo": call(an.tempo), "loop_summary": call(an.loop_summary), "segments": call(an._segments),
                 "loop_cache": getattr(an, "_loop_cache", None), "key": an.key.key, "scale": an.key.scale,
                 "beats": an.beats.count, "last_change": an.last_change})
    return beat_rows, changes, end, shapes


ANALYZER_SLICES = 6  # the Analyzer's runs (about 20 s in all) go in this many parts, side by side


def snap_analyzer_runs(k):
    """The Analyzer on the made-up pieces of live_runs(), the k-th of ANALYZER_SLICES runs in a row: the slices'
    cases put end to end in order are the cases of every run."""
    runs = live_runs()
    size = -(-len(runs) // ANALYZER_SLICES)
    out = {"analysis.Analyzer beats": [], "analysis.Analyzer changes": [], "analysis.Analyzer end": [],
           "analysis.Analyzer.loop_shape": []}
    for label, notes, guesses, fixed in runs[k * size:(k + 1) * size]:
        beat_rows, changes, end, shapes = drive_analyzer(notes, guesses, fixed)
        out["analysis.Analyzer beats"] += [[[label, i], row] for i, row in enumerate(beat_rows)]
        out["analysis.Analyzer changes"] += [[[label, i], row] for i, row in enumerate(changes)]
        out["analysis.Analyzer end"].append([label, end])
        out["analysis.Analyzer.loop_shape"] += [[[label, i], shape] for i, shape in enumerate(shapes)]
    return out


def snap_analysis():
    chords = [None] + [Chord(r, q, b) for r in (0, 4, 9) for q in harmony.CHORDS for b in (r, (r + 7) % 12)]
    out = {"analysis.same_harmony": table(itertools.product(chords, chords), analysis.same_harmony),
           "analysis.is_refinement": table(itertools.product(chords, chords), analysis.is_refinement)}

    # Beat 1 of a loop among its chords' first beats, for each bar the bar tracker can have found (the made-up
    # pieces above seldom put a bar on an odd beat with a chord starting in its middle)
    rng, an, rows = random.Random(11), analysis.Analyzer(), []
    for bar in (None, (4, 0), (4, 1), (4, 2), (4, 3), (3, 0), (3, 1), (3, 2)):
        an.bars.bar = bar
        for _ in range(40):
            starts = sorted(rng.sample(range(40), rng.randint(1, 6)))
            preferred = [s for s in starts if rng.random() < 0.4]
            rows.append([plain([bar, starts, preferred]), call(an._bar_start, starts, preferred)])
    out["analysis.Analyzer._bar_start"] = rows
    return out


# ---------- band mode: what it shows, from made-up chord labels and beats ----------

BAND_ROOTS = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
BAND_WORDS = ["min", "maj", "dim", "aug", "min6", "maj6", "min7", "minmaj7", "maj7", "7", "dim7", "hdim7", "sus2", "sus4"]
BAND_LABELS = [f"{r}:{w}" for r in BAND_ROOTS for w in BAND_WORDS] + ["N"]  # what the chord model can say
BAND_FPS = 22050 / 2048  # its labels a second
# A made-up piece: ([(label, beats)], tempo, beats in a bar, repeats)
BAND_PIECES = {
    "pop": ([("C:maj", 4), ("G:maj", 4), ("A:min", 4), ("F:maj", 4)], 120, 4, 6),
    "minor with a falling line": ([("A:min", 4), ("A:minmaj7", 4), ("A:min7", 4), ("D:7", 4)], 100, 4, 6),
    "waltz": ([("D:min7", 3), ("G:7", 3), ("C:maj7", 3), ("A:7", 3)], 140, 3, 8),
    "two-beat chords": ([("E:sus4", 2), ("E:maj", 2), ("A:maj", 2), ("B:7", 2), ("C#:min", 4), ("A:maj6", 4)], 92, 4, 6),
    "three chords, the tonic last": ([("F:maj", 4), ("G:maj", 4), ("C:maj", 8)], 110, 4, 6),
}
# How the display is set for a run: (name, Display options, guesses within the beat?, notes that add extensions?)
BAND_SETTINGS = [("default", {}, True, False), ("no guesses", {"provisional": False}, False, False),
                 ("no change at half bar, a chord held one beat", {"half_bar": False, "hold_beats": 1}, True, False),
                 ("with notes", {"extensions": True}, True, True)]


def band_live():
    """models/band/live.py, loaded with stand-ins for what only its main() uses: the model runner (run.py
    needs band mode's own environment and its models), librosa and torch. What is checked here is what
    live.py does with the models' answers."""
    stand_ins = {name: types.ModuleType(name) for name in ("run", "librosa", "torch")}
    stand_ins["run"].BEAT_FPS, stand_ins["run"].Beats, stand_ins["run"].Chords = 50, object, object
    real = {name: sys.modules.get(name) for name in stand_ins}
    sys.modules.update(stand_ins)
    try:
        spec = importlib.util.spec_from_file_location("band_live", ROOT / "models" / "band" / "live.py")
        live = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(live)
    finally:  # the stand-ins are live.py's alone
        for name, module in real.items():
            if module is None:
                del sys.modules[name]
            else:
                sys.modules[name] = module
    return live


class Page:
    """Stands in for the live page's server: keeps the events published."""
    def __init__(self):
        self.events = []

    def publish(self, event):
        self.events.append(event)


def drive_band(live, piece, bpm, per_bar, repeats, options, guesses, with_notes, rng, attrs=None):
    """One made-up piece through band mode's display, as main() feeds it: every 0.09 s the chord model's
    labels heard so far (one in 12 wrong, a change sometimes a label late), the beat tracker's beats 0.3 s
    behind (a downbeat flag missed or added now and then, a beat dropped or doubled), a guess between
    beats, notes a 9th above some chords, and three seconds of silence after the second repeat.
    `attrs`: the display's settings live.py's options set after it is made (no_chord, predict).
    -> what was printed, what was sent to the page, and what the display holds at the end."""
    beat = 60 / bpm
    chords = [label for _ in range(repeats) for label, n in piece for _ in range(n)]
    pause_at = 1.0 + 2 * sum(n for _, n in piece) * beat  # the silence starts here: the loop is lost, then found again
    def time_of(k):
        return 1.0 + k * beat + (3.0 if 1.0 + k * beat >= pause_at else 0.0)
    end = time_of(len(chords)) + 1.0
    truth = {}  # label index per model frame
    for g in range(int(end * BAND_FPS)):
        t = g / BAND_FPS
        k = next((k for k in range(len(chords) - 1, -1, -1) if time_of(k) <= t - (0.09 if rng.random() < 0.2 else 0.0)), None)
        label = "N" if k is None or pause_at <= t < pause_at + 3.0 or t >= time_of(len(chords)) else chords[k]
        truth[g] = BAND_LABELS.index(label) if rng.random() > 1 / 12 else rng.randrange(len(BAND_LABELS))
    tracker = []  # (time, downbeat flag) as the beat tracker gives them
    for k in range(len(chords)):
        t, down, luck = time_of(k) + rng.uniform(-0.02, 0.02), k % per_bar == 0, rng.random()
        if luck < 0.03:
            continue  # a beat missed
        tracker.append((t, down if luck > 0.1 else not down))
        if luck > 0.97:
            tracker.append((t + beat / 2, False))  # a half beat
    band = object.__new__(live.StreamingBand)  # its label bookkeeping, without the models
    band.chords, band.labels = types.SimpleNamespace(labels=BAND_LABELS, fps=BAND_FPS), {}
    page = Page()
    display = live.Display(band, web=page, **options)
    for key, value in (attrs or {}).items():
        setattr(display, key, value)
    printed = io.StringIO()
    prev, now, given, note_id = None, 0.0, 0, 0
    with contextlib.redirect_stdout(printed):
        while now < end:
            now += 0.09
            band.labels.update({g: v for g, v in truth.items() if g not in band.labels and (g + 1) / BAND_FPS <= now - 0.09})
            new = []
            while given < len(tracker) and tracker[given][0] <= now - 0.3:
                new += display.grid.push(*tracker[given], now=now)
                given += 1
            for t, down in new + display.grid.tick(now):
                display.on_beat(t, down, prev, now=now)
                if with_notes and prev is not None and rng.random() < 0.5 and live.parse(band.vote(prev, t)):
                    root = live.parse(band.vote(prev, t))[0]  # a 9th over the chord, from a chord instrument
                    note_id += 1
                    display.add_note({"id": note_id, "onset": prev, "offset": prev + 2 * beat, "pitch": 62 + root,
                                      "family": rng.choice(("keys", "guitar", "voice"))}, now)
                prev = t
            if guesses:
                display.on_step(prev, now, frames=2)
            if pause_at + 1.0 <= now < pause_at + 3.0:
                display.silence(pause_at, now)
            if with_notes:
                display.update_extensions(now, prev)
                display.publish_harmony(now)
        display.summary()
    end_state = {"decisions": display.decisions, "beats": display.beat_log, "keys": display.key_log,
                 "loop": display.loop_text(), "shape": display.loop_shape(), "key": display.key.tonality(),
                 "tempo": display.grid.period(), "meter": [display.meter.length, display.meter.phase]}
    if attrs:  # the chords the predictions read
        end_state["history"] = display.history
    return printed.getvalue().replace("\r", "\n").split("\n"), page.events, end_state


def snap_band():
    live = band_live()
    out = collections.defaultdict(list)
    labels = BAND_LABELS + ["X", "C", "C:7sus4", "C:maj/3", "Bb:min7/b3", "A/b3"]
    out["band.parse"] = table([(label,) for label in labels], live.parse)
    out["band.built_on"] = table([(w,) for w in BAND_WORDS + ["7sus4", "sus4(b7)", "maj9", ""]], live.built_on)
    pairs = [(a, b) for a in labels[::7] + ["A:min", "A:minmaj7", "A:maj"] for b in labels[::11] + ["A:min", "A:minmaj7", "A:maj"]]
    out["band.Display.same_triad"] = table(pairs, live.Display.same_triad)
    out["band.Display.richer"] = table(pairs, live.Display.richer)

    rng = random.Random(5)
    for _ in range(300):  # the root shown on each beat: a loop of 1 to 9 chords played 1 to 4 times, some beats with no chord
        loop = [(rng.randrange(12), rng.randint(1, 8)) for _ in range(rng.randint(1, 9))]
        roots = [None if rng.random() < 0.05 else r for _ in range(rng.randint(1, 4)) for r, n in loop for _ in range(n)]
        roots += [rng.randrange(12)] * rng.randint(0, 3)
        tonic = rng.choice([None, *{r for r in roots if r is not None}])
        out["band.find_loop"].append([plain([roots, tonic]), call(live.find_loop, roots, tonic)])
        out["band.loop_agreement"].append([plain([roots, len(loop)]), [call(live.loop_agreement, roots, n) for n in (4, 8, len(loop))]])
    for i in range(40):  # downbeat flags: bars of 3 or 4 beats from some beat on, flags missed and added
        meter, per, phase, rows = live.Meter(), rng.choice((3, 4)), rng.randrange(4), []
        for k in range(64):
            flag = (k - phase) % per == 0
            rows.append(plain(meter.add(flag if rng.random() > 0.15 else not flag)))
        out["band.Meter"].append([[i, per, phase], rows])
    for i in range(40):  # the tracker's beats at a tempo, some at half or double it, with and without a set tempo
        grid, period, t, rows = live.BeatGrid(), rng.uniform(0.35, 0.9), 0.0, []
        grid.fixed = rng.choice((None, None, period, period * 1.03))
        for k in range(80):
            t += period * rng.choice((1, 1, 1, 1, 1, 0.5, 2)) + rng.uniform(-0.02, 0.02)
            rows.append(plain([grid.push(t, k % 4 == 0, now=t + 0.3), grid.tick(t + 0.35), grid.period()]))
        out["band.BeatGrid"].append([[i, period, grid.fixed], rows])

    # The loop and its shape from the chords shown on the beats of four cycles, with beats where no chord is shown
    # (N) at the same place in each: the chord before them still sounds, also before the cycle's first chord
    band = object.__new__(live.StreamingBand)
    band.chords, band.labels = types.SimpleNamespace(labels=BAND_LABELS, fps=BAND_FPS), {}
    for shown in (["C:maj"] * 2 + ["G:maj"] * 2 + ["A:min"] * 2 + ["N"] * 2, ["N"] * 2 + ["C:maj"] * 2 + ["G:maj"] * 2 + ["F:maj"] * 2,
                  ["C:maj"] * 4 + ["N"] * 4 + ["G:maj"] * 8, ["A:min7"] * 3 + ["N"] + ["D:7"] * 4 + ["G:maj7"] * 8):
        display = live.Display(band)
        display.shown_beats, display.beat_count, display.loop_found = shown * 4, len(shown) * 4, (len(shown), 0)
        out["band.Display.loop_shape"].append([shown, [display.loop_text(), display.loop_shape()]])

    for name, (piece, bpm, per_bar, repeats) in BAND_PIECES.items():
        for setting, options, guesses, with_notes in BAND_SETTINGS:
            printed, events, end_state = drive_band(live, piece, bpm, per_bar, repeats, options, guesses, with_notes, rng)
            label = f"{name}, {setting}"
            out["band.Display printed"] += [[[label, i], line] for i, line in enumerate(printed)]
            out["band.Display page events"] += [[[label, i], plain(event)] for i, event in enumerate(events)]
            out["band.Display end"].append([label, plain(end_state)])
    # A piece with two beats the chord model calls no chord while the band plays (N in the piece): shown as N.C.,
    # or the chord held, with the predictions on (the held beats go in their history as no chord)
    gap = [("C:maj", 4), ("N", 2), ("G:maj", 2), ("A:min", 4), ("F:maj", 4)]
    for mode in ("show", "hold"):
        printed, events, end_state = drive_band(live, gap, 120, 4, 6, {}, True, False, random.Random(7),
                                                attrs={"no_chord": mode, "predict": 16, "predict_agree": 2})
        label = f"a gap of no chord, {mode}"
        out["band.Display printed"] += [[[label, i], line] for i, line in enumerate(printed)]
        out["band.Display end"].append([label, plain(end_state)])
    return dict(out)


# ---------- band mode from the models' probabilities: made-up probabilities and downbeat logits ----------

BEAT = (1.0, 1.5)  # the beat the vote cases decide: BTC frames 10 to 16


def band_with_probs(live, frames, logits=()):
    """Band mode's model side without the models: BTC frames {frame: {label: probability}} (kept likeliest first,
    the likeliest as the frame's label) and Beat This!'s downbeat logits {beat frame: logit}."""
    band = object.__new__(live.StreamingBand)
    band.chords = types.SimpleNamespace(labels=BAND_LABELS, fps=BAND_FPS)
    band.labels, band.probs, band.down_logits = {}, {}, dict(logits)
    for g, given in frames.items():
        order = sorted(given, key=lambda x: (-given[x], x))
        band.labels[g] = BAND_LABELS.index(order[0])
        band.probs[g] = (np.array([BAND_LABELS.index(x) for x in order], np.intp),
                         np.array([given[x] for x in order], np.float32))
    return band


def beat_display(live, beat, shown=None, moves=(), predicted=False, probs=True, key=None):
    """A display with probabilities whose beat BEAT has these probabilities on each of its frames, the chord
    `shown`, the last roots shown `moves`, the history's chords (predicted(), with predict) and the key (tonic,
    scale name)."""
    t0, t1 = BEAT
    band = band_with_probs(live, {g: beat for g in range(int(t0 * BAND_FPS), int(t1 * BAND_FPS) + 1)} if beat else {})
    display = live.Display(band, probs=probs)
    display.shown, display.root_moves = shown, list(moves)
    if predicted is not False:
        display.predict, display.predicted = 16, lambda: predicted
    if key:
        display.key.key, display.key.choice = Key(key[0], key[1] != "major"), key
    return display


def random_beat(rng):
    """3 to 8 labels with made-up probabilities, summing to under 1 (BTC's other labels share the rest)."""
    chosen = rng.sample(BAND_LABELS, rng.randint(3, 8))
    weights = [rng.random() ** 2 for _ in chosen]
    total = sum(weights) / rng.uniform(0.7, 0.98)
    return {x: round(w / total, 4) for x, w in zip(chosen, weights)}


def snap_band_probs():
    live = band_live()
    rng = random.Random(29)
    out = collections.defaultdict(list)
    out["band.root_motion"] = table(itertools.product(range(12), range(12)), live.root_motion)
    out["band.loop_pull"] = table(itertools.product((None, "held", *live.CHANGES), (0.25, 0.5, 1.0)), live.loop_pull)
    out["band.LOOP_PULL"] = [[last, plain(pull)] for last, pull in live.LOOP_PULL.items()]
    out["band.label_notes"] = table([(label,) for label in BAND_LABELS], live.label_notes)
    for _ in range(30):  # some labels tied
        p = np.array([rng.choice((0.0, 0.05, 0.1, rng.random())) for _ in range(20)], np.float32)
        out["band.top_labels"].append([plain(p), call(live.top_labels, p)])

    # The Meter on downbeat probabilities: sure, hesitant, and Beat This! flagging beat 3 too
    def downbeats(per, phase, n, sure, rng):
        rows = []
        for k in range(n):
            on = (k - phase) % per == 0
            p = rng.uniform(*sure) if on else rng.uniform(0.0, 1 - sure[1])
            if rng.random() < 0.08:
                p = 1 - p  # the model wrong now and then
            rows.append((p > 0.5 if rng.random() > 0.1 else p <= 0.5, p))
        return rows
    named = {"4/4, sure": downbeats(4, 1, 48, (0.85, 0.99), rng), "3/4, sure": downbeats(3, 0, 48, (0.85, 0.99), rng),
             "3/4, hesitant": downbeats(3, 2, 48, (0.5, 0.8), rng),
             "4/4 then 3/4": downbeats(4, 0, 32, (0.8, 0.99), rng) + downbeats(3, 1, 40, (0.8, 0.99), rng),
             "3/4 then 4/4": downbeats(3, 0, 32, (0.8, 0.99), rng) + downbeats(4, 2, 40, (0.8, 0.99), rng),
             "4/4, beat 3 at 0.6": [(k % 2 == 0, 0.95 if k % 4 == 0 else 0.6 if k % 4 == 2 else 0.05) for k in range(40)],
             "no flags, probabilities under a half": [(False, 0.45 if k % 4 == 1 else 0.1) for k in range(24)],
             # a beat added: the flags a beat early for a bar, then back (the display's min_bar: no bar of one beat)
             "4/4, flags a beat early for one bar, then back":
                 [(on, 0.95 if on else 0.05) for on in (k in {0, 4, 8, 12, 13, 17} or (k >= 20 and k % 4 == 0)
                                                        for k in range(48))],
             "4/4 with a 2-beat bar": [(on, 0.95 if on else 0.05) for on in (k in {0, 4, 8, 12, 16} or (k >= 18 and k % 4 == 2)
                                                                             for k in range(48))]}
    for i in range(30):
        per = rng.choice((3, 4))
        named[f"random {i}"] = downbeats(per, rng.randrange(per), 64, (rng.uniform(0.5, 0.9), 0.99), rng)
    for name, beats in named.items():
        for setting, meter in (("display", live.Meter(decay=0.8, margin=0.5, probs=True, min_bar=2)),
                               ("default", live.Meter(probs=True)),
                               ("display, the first beat as beat 1",
                                live.Meter(decay=0.8, margin=0.5, probs=True, min_bar=2, first_is_one=True))):
            rows = [plain(meter.add(flag, p)) for flag, p in beats]
            out["band.Meter probabilities"].append([[name, setting], plain([beats, rows, meter.length, meter.phase])])

    # The beat's probabilities and the downbeat probability, read from frames and logits as received
    frames = {g: random_beat(rng) for g in range(0, 120) if rng.random() < 0.9}
    band = band_with_probs(live, frames, {g: rng.uniform(-8, 6) for g in range(0, 600) if rng.random() < 0.3})
    for g in rng.sample(sorted(band.probs), 5):
        del band.probs[g]  # labels without probabilities (kept off): no beat probabilities there
    for _ in range(150):
        t0 = rng.uniform(-0.5, 11.5)
        t1 = t0 + rng.choice((0.0, 0.2, 0.5, 0.8))
        got = band.beat_probs(t0, t1)
        out["band.StreamingBand.beat_probs"].append(
            [plain([t0, t1]), None if got is None else {BAND_LABELS[j]: plain(v) for j, v in enumerate(got) if v}])
    out["band.StreamingBand.down_prob"] = table([(rng.uniform(-0.5, 12.5),) for _ in range(150)], band.down_prob)

    # The vote: grouped by triad, the loop's pull, the unsure beats from the history
    tie = {"E:min": 0.42, "C:maj": 0.4, "G:maj": 0.18}
    unsure = {"C:maj": 0.5, "F:maj7": 0.27, "F:maj": 0.13, "A:min": 0.1}
    held = {"Eb:maj": 0.45, "C:min": 0.22, "C:min7": 0.2, "G:maj": 0.13}  # i -> bIII: Cm7 holds all of Eb
    votes = {
        "a chord's labels together outweigh another's": ({"A:min": 0.35, "C:maj7": 0.3, "C:maj": 0.25, "E:min": 0.1}, {}),
        "the same without probabilities: the frames' label": ({"A:min": 0.35, "C:maj7": 0.3, "C:maj": 0.25}, {"probs": False}),
        "a clear winner": ({"A:min": 0.6, "C:maj": 0.3}, {}),
        "near tie, nothing shown": (tie, {}),
        "near tie, N shown": (tie, {"shown": "N"}),
        "near tie, G shown after D: the 4th up wins": (tie, {"shown": "G:maj", "moves": (2, 7)}),
        "near tie, G shown after E: the 4th up wins": (tie, {"shown": "G:maj", "moves": (4, 7)}),
        "near tie, E shown: its own root not pulled": (tie, {"shown": "E:min", "moves": (0, 4)}),
        "Cm7 shown after F: Eb, whose notes it holds, not pulled": (held, {"shown": "C:min7", "moves": (5, 0)}),
        "Cm shown after F: Eb (Bb not in Cm) pulled": (held, {"shown": "C:min", "moves": (5, 0)}),
        "unsure, the history's F": (unsure, {"predicted": ("C:maj", "F:maj", "G:maj")}),
        "unsure, the history's F, no predict": (unsure, {}),
        "unsure, the history agrees": (unsure, {"predicted": ("G:maj", "C:maj", "C:maj")}),
        "unsure, the history says nothing": (unsure, {"predicted": None}),
        "unsure, the history's no chord": (unsure, {"predicted": ("C:maj", "N", "N")}),
        "unsure, the history's chord not heard": (unsure, {"predicted": ("C:maj", "D:min", "G:maj")}),
        "sure, the history's F": ({"C:maj": 0.6, "F:maj7": 0.25, "F:maj": 0.15}, {"predicted": ("C:maj", "F:maj", "G:maj")}),
        "no frames": ({}, {})}
    for name, (beat, options) in votes.items():
        out["band.Display.vote"].append([name, plain([beat, options]), call(beat_display(live, beat, **options).vote, *BEAT)])
    for i in range(300):
        beat, options = random_beat(rng), {}
        if rng.random() < 0.8:
            options["shown"] = rng.choice(BAND_LABELS)
            options["moves"] = rng.sample(range(12), rng.choice((0, 1, 2, 2)))
        if rng.random() < 0.5:
            options["predicted"] = tuple(rng.choice([*beat, *BAND_LABELS]) for _ in range(3)) if rng.random() < 0.9 else None
        out["band.Display.vote"].append([f"random {i}", plain([beat, options]),
                                         call(beat_display(live, beat, **options).vote, *BEAT)])

    # How sure BTC is of a new chord with its 7ths and 6ths (--sure-change); its own seed, the cases above unmoved
    sure = {"C with its 7ths": ("C:maj", {"C:maj": 0.5, "C:7": 0.2, "C:maj7": 0.15, "C:min": 0.1}),
            "Cm apart from C": ("C:min", {"C:maj": 0.5, "C:min": 0.3, "C:min7": 0.1}),
            "a label not heard": ("D:maj", {"C:maj": 0.9}),
            "no chord": ("N", {"N": 0.9}),
            "no frames": ("C:maj", {})}
    for name, (label, beat) in sure.items():
        out["band.Display.sure_new"].append([name, plain([label, beat]), call(beat_display(live, beat).sure_new, label, *BEAT)])
    sure_rng = random.Random(31)
    for i in range(100):
        beat = random_beat(sure_rng)
        label = sure_rng.choice([*beat, *BAND_LABELS])
        out["band.Display.sure_new"].append([f"random {i}", plain([label, beat]),
                                             call(beat_display(live, beat, probs=sure_rng.random() < 0.9).sure_new, label, *BEAT)])

    # Minor or major from the probabilities
    c_major, a_minor = (0, "major"), (9, "minor")
    minors = {
        "A in C major, its minor labels at 0.37 of the major's": ("A:maj", {"A:maj": 0.6, "A:min7": 0.12, "A:min": 0.1}, c_major),
        "A in C major, at 0.125": ("A:maj", {"A:maj": 0.8, "A:min": 0.1}, c_major),
        "A7 in C major, at 0.5": ("A:7", {"A:7": 0.5, "A:min": 0.25}, c_major),
        "A in C major, no minor label": ("A:maj", {"A:maj": 0.8, "E:maj": 0.1}, c_major),
        "E in A minor: its V stays major": ("E:maj", {"E:maj": 0.5, "E:min": 0.4}, a_minor),
        "E in C major, at 0.8": ("E:maj", {"E:maj": 0.5, "E:min": 0.4}, c_major),
        "D in A minor, at 0.75": ("D:maj", {"D:maj": 0.4, "D:min": 0.3}, a_minor),
        "G in A minor: its bVII stays major": ("G:maj", {"G:maj": 0.5, "G:min": 0.4}, a_minor),
        "F in A minor: its bVI stays major": ("F:maj", {"F:maj": 0.5, "F:min7": 0.4}, a_minor),
        "C in A minor: its bIII stays major": ("C:maj", {"C:maj": 0.5, "C:min": 0.4}, a_minor),
        "A in A minor, at 0.8: its tonic turned": ("A:maj", {"A:maj": 0.5, "A:min": 0.4}, a_minor),
        "Bb in A minor, at 0.8: its bII turned": ("Bb:maj", {"Bb:maj": 0.5, "Bb:min": 0.4}, a_minor),
        "G in A Dorian: its bVII stays major": ("G:maj", {"G:maj": 0.5, "G:min": 0.4}, (9, "Dorian")),
        "G in C major, at 0.8: turned": ("G:maj", {"G:maj": 0.5, "G:min": 0.4}, c_major),
        "Bb in C major, at 0.8: turned (a major key)": ("Bb:maj", {"Bb:maj": 0.5, "Bb:min": 0.4}, c_major),
        "Am stays": ("A:min", {"A:min": 0.5, "A:maj": 0.4}, c_major),
        "Asus4 stays": ("A:sus4", {"A:sus4": 0.5, "A:min": 0.4}, c_major),
        "no chord": ("N", {"N": 0.9}, c_major),
        "no key yet": ("A:maj", {"A:maj": 0.6, "A:min": 0.3}, None),
        "no frames": ("A:maj", {}, c_major)}
    for name, (label, beat, key) in minors.items():
        display = beat_display(live, beat, key=key)
        out["band.Display.minor_from_probs"].append([name, plain([label, beat, key]), call(display.minor_from_probs, label, *BEAT)])
        out["band.Display.minor_in_key"].append([name, [call(display.minor_in_key, label, *BEAT),
                                                        call(beat_display(live, beat, key=key, probs=False).minor_in_key, label, *BEAT)]])
    scales_shown = [(t, s) for t in range(12) for s in ("major", "minor", "Dorian", "harmonic minor")]
    for i in range(200):
        beat = random_beat(rng)
        root = rng.choice(BAND_ROOTS)
        for word in ("maj", "min", "min7", "maj7"):
            if rng.random() < 0.6:
                beat[f"{root}:{word}"] = round(rng.uniform(0.0, 0.5), 4)
        label, key = rng.choice([x for x in beat if x != "N"] or ["C:maj"]), rng.choice(scales_shown + [None])
        out["band.Display.minor_from_probs"].append([f"random {i}", plain([label, beat, key]),
                                                     call(beat_display(live, beat, key=key).minor_from_probs, label, *BEAT)])

    # A beat BTC calls no chord while a chord is shown: shown as N.C., or the chord held (and the history told N)
    nones = {
        "N, G shown": ("N", "G:maj"),
        "N, Am7 shown": ("N", "A:min7"),
        "N, nothing shown yet": ("N", None),
        "N, N.C. shown (after silence)": ("N", "N"),
        "a chord: unchanged": ("C:maj", "G:maj"),
        "the shown chord again": ("G:maj", "G:maj")}
    for name, (label, shown) in nones.items():
        for mode in ("show", "hold"):
            display = beat_display(live, {}, shown=shown)
            display.no_chord = mode
            out["band.Display.through_none"].append([[name, mode], call(display.through_none, label), display.held_none])
            out["band.Display.guessable"].append([[name, mode], call(display.guessable, label)])
    return dict(out)


# ---------- reference: the readers and the placing, on files made here ----------

MIDI_PROGRAMS = {"keys": 0, "bass": 33, "guitar": 25, "voice": 52, "synth lead": 81}  # General MIDI, by family
# A score with repeats, two endings, a segno, a coda, a change of meter and chords within a bar
SCORE_XML = """<score-partwise><part id="P1">
<measure><attributes><divisions>2</divisions><key><fifths>-2</fifths></key><time><beats>4</beats><beat-type>4</beat-type></time></attributes>
<harmony><root><root-step>B</root-step><root-alter>-1</root-alter></root><kind>major</kind></harmony><note><duration>8</duration></note></measure>
<measure><barline><repeat direction="forward"/></barline><direction><sound segno="s1"/></direction>
<harmony><root><root-step>G</root-step></root><kind>minor-seventh</kind></harmony><note><duration>4</duration></note>
<harmony><offset>1</offset><root><root-step>E</root-step><root-alter>-1</root-alter></root><kind>dominant</kind><bass><bass-step>G</bass-step></bass></harmony>
<note><duration>4</duration></note><backup><duration>8</duration></backup><forward><duration>8</duration></forward></measure>
<measure><barline><ending number="1" type="start"/></barline><harmony><root><root-step>F</root-step></root><kind>suspended-fourth</kind></harmony>
<note><duration>8</duration></note><barline><repeat direction="backward" times="2"/></barline></measure>
<measure><barline><ending number="2" type="start"/></barline><direction><sound tocoda="c1"/></direction>
<harmony><root><root-step>C</root-step></root><kind text="m9">minor-ninth</kind><degree><degree-value>11</degree-value><degree-alter>1</degree-alter><degree-type>add</degree-type></degree></harmony>
<note><duration>6</duration></note></measure>
<measure><attributes><time><beats>3</beats><beat-type>4</beat-type></time></attributes><direction><sound dalsegno="s1"/></direction>
<harmony><root><root-step>D</root-step></root><kind>none</kind></harmony><note><duration>6</duration></note></measure>
<measure><direction><sound coda="c1"/></direction><harmony><root><root-step>A</root-step></root><kind>half-diminished</kind></harmony>
<note><duration>6</duration></note></measure>
</part></score-partwise>"""
Header = collections.namedtuple("Header", "isRepeatOpen repeatAlternative repeatClose")  # as a Guitar Pro bar's header
REPEAT_BARS = list(itertools.product((False, True), (0, 1, 2), (0, 1, 2)))  # (repeat-start, ending 0/1/2, repeats 0/1/2)


class Endless(Exception):
    """A played order that went on past its step limit (stored as this exception, instead of hanging)."""


class StepHeader:
    """A Guitar Pro bar's header whose repeat-start is read at most `limit[0]` times in all (once a step)."""
    def __init__(self, bar, limit):
        self.open, self.limit = bar[0], limit
        self.repeatAlternative, self.repeatClose = bar[1], bar[2]

    @property
    def isRepeatOpen(self):
        self.limit[0] -= 1
        if self.limit[0] < 0:
            raise Endless
        return self.open


class StepMarks(dict):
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


def gp_order(bars):
    """gp_play_order on bars written as (repeat-start, ending: the pass it is played on or 0, repeats or 0)."""
    limit = [50 * (len(bars) + 1)]
    return reference.gp_play_order([StepHeader(b, limit) for b in bars])


def xml_order(bars, after_jump):
    """_xml_order on the same bars as MusicXML measures."""
    limit = [50 * (len(bars) + 1)]
    marks = [{**({"forward": 2} if start else {}), **({"ending": {ending}} if ending else {}),
              **({"backward": close + 1} if close else {})} for start, ending, close in bars]
    return reference._xml_order([(4.0, [], StepMarks(m, limit), (4, 4)) for m in marks], after_jump)


def midi_track(name, timed):
    """A MIDI track from [(tick, order at the same tick, message)]."""
    track, last = mido.MidiTrack([mido.MetaMessage("track_name", name=name, time=0)]), 0
    for tick, _, message in sorted(timed, key=lambda e: e[:2]):
        track.append(message.copy(time=tick - last))
        last = tick
    return track


def write_midi(path, notes, bpm, per_bar, markers):
    """A made-up song's notes as a notation program exports them: a track with the tempo, the meter and
    the section marks [(bar, name)], a track per part with its name and General MIDI program, and drums
    on channel 10 on every beat. Bar 1 starts at 0.5 s in the notes, at tick 0 in the file."""
    tpq, beat = 480, 60 / bpm

    def tick(t):
        return max(int(round((t - 0.5) / beat * tpq)), 0)

    mid = mido.MidiFile(ticks_per_beat=tpq)
    meta = [(0, 0, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm))),
            (0, 1, mido.MetaMessage("time_signature", numerator=per_bar, denominator=4))]
    meta += [(bar * per_bar * tpq, 2, mido.MetaMessage("marker", text=name)) for bar, name in markers]
    mid.tracks.append(midi_track("", meta))
    for k, (name, fam) in enumerate(sorted({(n.track, n.family) for n in notes})):
        channel = k if k < 9 else k + 1
        timed = [(0, 0, mido.Message("program_change", channel=channel, program=MIDI_PROGRAMS[fam]))]
        for n in notes:
            if (n.track, n.family) == (name, fam):
                on = tick(n.onset)
                timed.append((on, 2, mido.Message("note_on", channel=channel, note=n.pitch, velocity=n.velocity)))
                timed.append((max(tick(n.offset), on + 1), 1, mido.Message("note_off", channel=channel, note=n.pitch)))
        mid.tracks.append(midi_track("lead voice" if fam == "voice" else name, timed))
    drums = []
    for t in range(0, max(tick(n.offset) for n in notes), tpq):
        hit = 36 if (t // tpq) % per_bar == 0 else 42
        drums += [(t, 2, mido.Message("note_on", channel=9, note=hit, velocity=90)),
                  (t + 60, 1, mido.Message("note_off", channel=9, note=hit))]
    mid.tracks.append(midi_track("drums", drums))
    mid.save(path)


def song_chords(song, lead_bars, capo):
    """The chords.json of a made-up song: a chart source (a chord a bar, numbered from the bar after
    `lead_bars`, one bar unknown and one chord given as a guess) and a sheet source (each section's
    chords in order, written `capo` half steps lower)."""
    def name(chord, down=0):
        root, quality = chord_quality(chord)
        return SHARP_NAMES[(root + song["shift"] - down) % 12] + quality

    bars = [c for prog, n, _ in song["sections"] for c in itertools.islice(itertools.cycle(prog.split()), n)]
    chart = [{"name": "X" if i == 5 else name(c) + "?" * (i == 3), "bar": i + 1 - lead_bars, "beats": song["per_bar"]}
             for i, c in enumerate(bars) if i >= lead_bars]
    sheet = [{"name": f"part {k + 1}", "chords": [{"name": name(c, capo)} for c in prog.split()]}
             for k, (prog, _, _) in enumerate(song["sections"])]
    return {"format": 1, "sources": [
        {"id": "chart", "bpm": song["bpm"], "beats_per_bar": song["per_bar"], "sections": [{"name": "song", "chords": chart}]},
        {"id": "sheet", "capo": capo, "sections": sheet}]}


def reference_summary(ref):
    """A Reference without its thousands of notes: their number, the first ones and the sums of their times."""
    return plain({"song": ref.song, "notes": len(ref.notes), "first": ref.notes[:12], "tracks": ref.tracks,
                  "onsets": math.fsum(n.onset for n in ref.notes), "offsets": math.fsum(n.offset for n in ref.notes),
                  "drums": [len(ref.drums), ref.drums[:6]], "beats": ref.beats, "beat_in_bar": ref.beat_in_bar,
                  "beats_per_bar": ref.beats_per_bar, "bpm": ref.bpm, "chords": ref.chords, "source": ref.chord_source,
                  "fit": ref.chord_fit, "markers": ref.markers, "key_signature": ref.key_signature, "key": ref.key,
                  "meter": ref.meter_source, "downbeats": len(ref.downbeats),
                  "chord_at": [ref.chord_at(t) for t in (0.0, 3.3, 9.1, 1e6)], "bass": sum(n.family == "bass" for n in ref.notes)})


def snap_reference_files(scratch):
    names = ["", "Piano", "Lead Vocals", "Voix", "E-Bass", "Contrebasse", "Choir Aahs", "Guitar 2", "track 3"]
    out = {"reference.family": table(itertools.product([None, *range(0, 128, 4)], names), reference.family)}

    rng = random.Random(1)
    tempo_rows, grid_rows = [], []
    for i in range(80):  # tempo and meter changes at seeded ticks, half of them with nothing written at tick 0
        tempos = sorted({rng.randrange(1, 20000) if k or i % 2 else 0: rng.randrange(300000, 900000)
                         for k in range(rng.randint(1, 4))}.items())
        tpq = rng.choice((96, 480, 960))
        tmap = reference.TempoMap(tempos, tpq)
        for tick in [0, 1, tempos[0][0], tempos[-1][0]] + [rng.uniform(-100, 30000) for _ in range(8)]:
            tempo_rows.append([plain([tempos, tpq, tick]), [call(tmap, tick), call(tmap.bpm, tick)]])
        sigs = sorted({rng.randrange(1, 20000) if k or i % 3 else 0: (rng.choice((2, 3, 4, 5, 6, 7, 9, 12)), rng.choice((4, 8)))
                       for k in range(rng.randint(0, 3))}.items())
        end = rng.randrange(1, 30000)
        grid_rows.append([plain([tempos, tpq, sigs, end]), call(reference.beat_grid, tmap, list(sigs), end)])
    out["reference.TempoMap"], out["reference.beat_grid"] = tempo_rows, grid_rows

    chord_names = ["C", "Am", "F#dim", "Bbaug", "Dsus4", "E5", "G7", "Ebm7b5", "A/C#", "Cmaj7", "Dm6", "Cm(maj7)",
                   "G7sus4", "Fdim7"]
    fits = []
    for i in range(300):
        notes = [reference.Note(t := rng.uniform(0, 10), t + rng.uniform(0.1, 2), rng.randrange(20, 100), 80, "x",
                                rng.choice(("piano", "bass", "voice"))) for _ in range(rng.randrange(0, 15))]
        name, t0 = rng.choice(chord_names), rng.uniform(0, 8)
        fits.append([plain([i, name, t0]), call(reference.chord_fit, notes, t0, t0 + 2, reference.parse_name(name))])
    out["reference.chord_fit"] = fits
    out["reference._template"] = table(itertools.product(chord_names, range(12)),
                                       lambda name, shift: reference._template(reference.parse_name(name), shift))
    tabs = [[], [(False, 0, 0)] * 4, [(True, 0, 0), (False, 0, 0), (False, 0, 1), (False, 0, 0)],
            [(False, 0, 0), (True, 0, 0), (False, 1, 1), (False, 2, 0), (False, 0, 0)],
            [(True, 0, 0), (False, 0, 2), (True, 0, 0), (False, 3, 2), (False, 4, 0)]]
    out["reference.gp_play_order"] = table([(t,) for t in tabs],
                                           lambda headers: reference.gp_play_order([Header(*h) for h in headers]))
    # Every sequence of up to 3 bars of repeat-starts, repeat-ends and endings, and 500 drawn of 4 to 6
    bars = [b for n in range(4) for b in itertools.product(REPEAT_BARS, repeat=n)]
    drawn = random.Random(2)  # its own: the cases after this one keep their draws
    bars += [tuple(drawn.choice(REPEAT_BARS) for _ in range(drawn.randint(4, 6))) for _ in range(500)]
    out["reference.gp_play_order (made-up bars)"] = table([(b,) for b in bars], gp_order)
    out["reference._xml_order"] = table(itertools.product(bars, (False, True)), xml_order)

    made = {label: notes for label, notes, _ in study_cases()}
    setups = {"pop 4/4": (0, 0), "minor 3/4": (2, 2), "form": (0, 0), "riff": (1, 5)}  # bars before the chart, capo
    midi_rows, load_rows, chart_rows = [], [], []
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        root = Path(tmp).resolve()
        score = root / "score.musicxml"
        score.write_text(SCORE_XML, encoding="utf-8")
        out["reference.read_musicxml"] = [[again, call(reference.read_musicxml, score, again)] for again in (False, True)]
        kept, songs.SONGS = songs.SONGS, root  # reference.load looks for its songs here
        try:
            for k, song in enumerate(STUDY_SONGS):
                if song["name"] not in setups:
                    continue
                lead_bars, capo = setups[song["name"]]
                for with_chords in (True, False):
                    folder = root / f"song{k}{'' if with_chords else '_notes_only'}"
                    folder.mkdir()
                    write_midi(folder / "reference.mid", made[song["name"]], song["bpm"], song["per_bar"],
                               [(0, "A"), (0, "Intro"), (4, "Verse")])
                    if with_chords:
                        (folder / chordfile.FILE).write_text(
                            json.dumps(song_chords(song, lead_bars, capo), ensure_ascii=False), encoding="utf-8")
                    label = song["name"] + ("" if with_chords else ", no chords file")
                    for chords in ("sheet", "web"):
                        load_rows.append([f"{label}, {chords}",
                                          call(lambda: reference_summary(reference.load(folder.name, chords)))])
                    if not with_chords:
                        continue
                    notes, drums, tmap, sigs, last, markers = reference.read_midi(folder / "reference.mid")
                    midi_rows.append([label, plain({"notes": len(notes), "first": notes[:12], "drums": [len(drums), drums[:6]],
                                                    "seconds": [tmap(t) for t in (0, 480, last)], "sigs": sigs, "last": last,
                                                    "markers": markers})])
                    chart_rows.append([label, [call(reference.read_chart, folder), call(reference.read_order, folder)]])
        finally:
            songs.SONGS = kept
    out["reference.read_midi"], out["reference.load"], out["reference.chart and order"] = midi_rows, load_rows, chart_rows
    return out


# ---------- shared pieces: General MIDI families, the audio window, MIDI files, the worker pipe ----------

def band_modules():
    """models/band's worker_pipe.py and notes.py, nothing started: worker_pipe and feeder registered by their bare
    names, as band mode imports them (notes.py imports the pipe, WorkerClient the feeder), notes.py on its own."""
    def load(name, as_name):
        spec = importlib.util.spec_from_file_location(as_name, ROOT / "models" / "band" / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    for name in ("feeder", "worker_pipe"):
        if name not in sys.modules:
            sys.modules[name] = load(name, name)
    return sys.modules["worker_pipe"], load("notes", "band_notes")


def snap_gm():
    _, notes = band_modules()
    groups = [(), *[(g,) for g in gm.GROUPS], ("piano", "organ"), ("bass", "bass"), ("Piano",), ("strings", "nothing"),
              gm.GROUPS]
    names = ["", "Strings", "Choir Aahs", "Bass Guitar", "Lead Vocals", "Pad 2"]
    return {"gm.group": table([(p,) for p in [-1, *range(128), 128]], gm.group),
            "gm.programs": table(groups, gm.programs),
            "gm.reference_family": table([(p,) for p in range(128)], gm.reference_family),
            "gm.band_family": table([(p,) for p in range(128)], gm.band_family),
            "gm tables": [[name, plain(value)] for name, value in (("GROUPS", gm.GROUPS), ("VOICE_PROGRAMS", list(gm.VOICE_PROGRAMS)),
                                                                   ("KEY_PROGRAMS", gm.KEY_PROGRAMS), ("BASS_PROGRAMS", gm.BASS_PROGRAMS))],
            # the callers: a reference's track (no program: piano), band mode's notes (drums, and its singing voice)
            "reference.family, every program": table(itertools.product([None, *range(128)], names), reference.family),
            "band.notes.family": table(itertools.product([None, -1, *range(128), 128], (False, True)), notes.family)}


WINDOWS = [(8, 3), (12, 4), (6, 6), (1600, 320)]  # (size, hop) of an AudioWindow, in samples


def drive_window(size, hop, rng):
    """An AudioWindow fed seeded blocks (empty, one sample, under a hop, a hop, several hops, then seeded lengths),
    restarted halfway: per block its length, each step it yields (hops, received, pending, the window), and the
    state after it."""
    w = AudioWindow(size, hop)
    rows = []
    lengths = [0, 1, hop - 1, hop, 3 * hop, 3 * hop + 1, 1, 2 * hop - 1, 0] + [int(rng.integers(0, 4 * hop)) for _ in range(20)]
    for k, n in enumerate(lengths):
        if k == 14:
            w.restart()
            rows.append(["restart", [w.received, w.pending, summary(w.audio)]])
        steps = [[hops, w.received, w.pending, summary(w.audio)] for hops in w.slide(rng.standard_normal(n).astype(np.float32))]
        rows.append([n, steps, [w.received, w.pending, summary(w.audio)]])
    return rows


class Engine:
    """Stands in for a live note model (analysis.NoteEngine): what it was given, block by block; its notes are
    made-up events, each returned once the stream time it commits (`delay` behind what it received) reaches it."""
    def __init__(self, events, sr=16000, delay=0.1):
        self.events, self.sr, self.delay = events, sr, delay
        self.received, self.given, self.blocks = 0, 0, []

    def push(self, block):
        self.received += len(block)
        self.blocks.append([len(block), str(block.dtype), hashlib.sha256(block.tobytes()).hexdigest()[:12]])
        first = self.given
        while self.given < len(self.events) and self.events[self.given].time <= self.committed_time:
            self.given += 1
        return self.events[first:self.given]

    @property
    def committed_time(self):
        return max(0.0, self.received / self.sr - self.delay)


def snap_audio():
    out = collections.defaultdict(list)
    rng = np.random.default_rng(19)
    for size, hop in WINDOWS:
        out["audio_window.AudioWindow"] += [[[size, hop, k], row] for k, row in enumerate(drive_window(size, hop, rng))]

    # feed_live: a recording of 0 samples to 10 s, the engine's notes those of a made-up piece in block chords
    piece, bpm, repeats = LIVE_PIECES["pop"]
    events = live_events(live_notes(piece, bpm, repeats, "block", random.Random(23)))
    for n in (0, 1, 319, 320, 321, 4000, 160000):
        engine, an = Engine(events), analysis.Analyzer()
        rows = [{"events": [plain(e) for e in got], "now": now,
                 "changes": [plain({"change": c, "name": an.chord_name(c.chord)}) for c in changes]}
                for got, now, changes in analysis.feed_live(engine, an, rng.standard_normal(n).astype(np.float32))]
        out["analysis.feed_live"] += [[[n, i], [block, plain(row)]] for i, (block, row) in enumerate(zip(engine.blocks, rows))]
        out["analysis.feed_live"].append([[n, "end"], [len(rows), len(engine.blocks), engine.received]])
    return dict(out)


def midi_cases():
    """[(label, [(tick, message)])]: no messages, a note, a chord on one tick, seeded messages, ticks out of order."""
    rng = random.Random(29)
    seeded = []
    for _ in range(30):
        tick, kind = rng.randrange(0, 20000), rng.random()
        if kind < 0.6:
            seeded.append((tick, mido.Message("note_on", channel=rng.randrange(16), note=rng.randrange(128), velocity=rng.randrange(128))))
        elif kind < 0.8:
            seeded.append((tick, mido.Message("control_change", control=64, value=rng.choice((0, 127)))))
        elif kind < 0.9:
            seeded.append((tick, mido.Message("pitchwheel", pitch=rng.randrange(-8192, 8192))))
        else:
            seeded.append((tick, mido.MetaMessage("marker", text=f"part {tick}")))
    chord = [(0, mido.Message("note_on", note=p, velocity=90)) for p in (60, 64, 67)]
    chord += [(960, mido.Message("note_off", note=p)) for p in (60, 64, 67)]
    return [("none", []), ("a note", [(0, mido.Message("note_on", note=60, velocity=64)), (480, mido.Message("note_off", note=60))]),
            ("a chord", chord), ("seeded", sorted(seeded, key=lambda e: e[0])),
            ("out of order", [(480, mido.Message("note_on", note=62, velocity=50)), (0, mido.Message("note_off", note=62))])]


def snap_midi_out(scratch):
    heads = {"no head": [], "tempo and program": [mido.MetaMessage("set_tempo", tempo=500000), mido.Message("program_change", program=33)]}
    out = {"midi_out.midi_track": [], "midi_out.save_midi": []}
    tracks = {}
    for (label, timed), (head_label, head) in itertools.product(midi_cases(), heads.items()):
        track = midi_out.midi_track(timed, head)
        tracks[label, head_label] = track
        out["midi_out.midi_track"].append([[label, head_label], {
            "track": [str(m) for m in track], "head as given": [a is b for a, b in zip(track, head)],
            "given times": [m.time for _, m in timed]}])  # the messages given keep their own times
    files = [("no tracks", [], None), ("a note", [tracks["a note", "tempo and program"]], None),
             ("three tracks", [tracks["a chord", "no head"], tracks["seeded", "tempo and program"], tracks["none", "no head"]], None),
             ("960 a beat", [tracks["a chord", "tempo and program"]], 960), ("96 a beat", [tracks["seeded", "no head"]], 96),
             ("out of order", [tracks["out of order", "no head"]], None)]
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        for k, (label, chosen, ticks) in enumerate(files):
            path = Path(tmp) / f"{k}.mid"

            def save():  # the default ticks a beat when none is given
                midi_out.save_midi(path, chosen, *(() if ticks is None else (ticks,)))
                data = path.read_bytes()
                return [len(data), hashlib.sha256(data).hexdigest()[:16]]
            out["midi_out.save_midi"].append([[label, ticks], call(save)])
    return out


class Pipe:
    """Stands in for a worker's stdin: keeps the bytes written."""
    def __init__(self):
        self.data, self.closed = bytearray(), False

    def write(self, data):
        self.data += data

    def flush(self):
        pass

    def close(self):
        self.closed = True


class Process:
    """Stands in for a worker process: its stdout says `lines` (JSON objects), its stdin is a Pipe."""
    def __init__(self, lines):
        self.stdout = io.BytesIO(b"".join(json.dumps(m).encode() + b"\n" for m in lines))
        self.stdin, self.waited = Pipe(), []

    def poll(self):
        return None

    def wait(self, timeout=None):
        self.waited.append(timeout)
        return 0

    def kill(self):
        self.waited.append("killed")


WORKER_MESSAGES = [{"at": 0.5, "notes": [60, 64]}, {"error": "a decode failed ♭"}, {"at": 0.75, "notes": []},
                   {"at": 0.6, "notes": [67]}, {"at": 1.5, "chords": [[1.0, "A:min7"]], "key": None}]


def snap_worker_pipe():
    pipe, _ = band_modules()
    rng = np.random.default_rng(31)
    out = {}
    inputs = [(f"{n} samples", rng.standard_normal(n).astype(np.float32)) for n in (0, 1, 2, 319, 320, 321, 4000)]
    inputs += [("a list", [0.5, -1.25, 3.0]), ("float64", np.arange(3, dtype=np.float64) / 3), ("ints", [1, 2, 3])]
    out["band.worker_pipe.frame"] = [[label, call(lambda: [len(b := pipe.frame(x)), b[:8].hex(), hashlib.sha256(b).hexdigest()[:16]])]
                                     for label, x in inputs]

    parts = []
    for k in range(40):  # frames of 1 to 900 samples, one in five a reset
        parts.append(length_head(pipe.RESET) if rng.random() < 0.2 else pipe.frame(rng.standard_normal(int(rng.integers(1, 900))).astype(np.float32)))
    head5 = length_head(5)
    streams = {"frames, the end, trailing bytes": b"".join(parts) + length_head(0) + b"tail",
               "frames, then a short head": b"".join(parts) + b"\x01\x00", "empty": b"", "one byte": b"\x05",
               "a reset only": length_head(pipe.RESET), "a frame cut short": head5 + np.ones(3, "<f4").tobytes(),
               "a frame cut inside a sample": head5 + b"\x00" * 10}
    rows = []
    for label, data in streams.items():
        stream, got = io.BytesIO(data), []
        while True:
            try:
                f = pipe.read_frame(stream)
            except Exception as e:  # noqa: BLE001: a raise is behaviour too
                got.append({"!raises": type(e).__name__})
                break
            if f is None:
                break
            got.append(f if isinstance(f, str) else [len(f), str(f.dtype), hashlib.sha256(f.tobytes()).hexdigest()[:12]])
        rows.append([label, [got, stream.read().hex()]])
    out["band.worker_pipe.read_frame"] = rows

    def sent(obj):
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            result = call(pipe.send, obj)
        return [text.getvalue(), result]
    objects = [("ready", {"ready": True}), ("numbers", {"decode": 0.123, "wait": 0.25, "at": 1.5}), ("an error", {"error": "x\ny ♭"}),
               ("nested", {"chords": [[1.0, "A:min7"]], "key": None}), ("not a number", {"at": float("nan")}),
               ("a set", {"notes": {60}})]
    out["band.worker_pipe.send"] = [[label, sent(obj)] for label, obj in objects]
    out["band.worker_pipe.WorkerClient"] = worker_client(pipe)
    return out


def length_head(n):
    """A frame's 4-byte length as the worker reads it (little-endian): 0 ends the stream, RESET starts over."""
    return int(n).to_bytes(4, "little")


def worker_client(pipe):
    """WorkerClient with a stand-in for its process (subprocess.Popen replaced, then put back): started (ready,
    failing, silent), what its reader hands on and take() gives, reset and stop (the bytes the worker gets), and
    play. Not push (soxr: band mode's environment) or sync (it waits on the clock)."""
    class Collector(pipe.WorkerClient):
        def on_message(self, msg):
            self.outbox.put({**msg, "ready": msg["at"]})

    rows, launched, real = [], [], subprocess.Popen

    def popen(cmd, **options):
        launched.append([list(cmd), sorted(options)])
        return Process(lines)

    for label, lines in (("ready", [{"ready": True}, *WORKER_MESSAGES]), ("fails", [{"error": "no model"}]), ("silent", [])):
        launched.clear()
        errors = io.StringIO()
        subprocess.Popen = popen
        try:
            with contextlib.redirect_stderr(errors):
                client = Collector(["worker", "--hop", "0.25"], "Model", "tag", 16000, 0.5, 0.1, 30.0, 5.0)
                client.reader.join()
        except RuntimeError as e:
            rows.append([label, {"raises": str(e), "launched": launched}])
            continue
        finally:
            subprocess.Popen = real
        taken = [client.take(until) for until in (0.4, 0.6, None)]
        client.reset()
        client.stop()
        proc = client.proc
        rows.append([label, plain({"launched": launched, "printed": errors.getvalue(), "taken": taken, "held": client.held,
                                   "stdin": bytes(proc.stdin.data).hex(), "closed": proc.stdin.closed, "waited": proc.waited,
                                   "due": client.due, "timing": client.timing})])

    for n, tail_s in ((700, 0.25), (0, 0.0), (320, 0.0)):  # play: whole frames as fast as the worker reads them, then the end
        client = object.__new__(Collector)
        client.proc, client.sr = Process([]), 1000
        client.reader = threading.Thread(target=lambda: None)
        client.reader.start()
        client.play(np.linspace(-1, 1, n, dtype=np.float32), tail_s)
        data = bytes(client.proc.stdin.data)
        rows.append([["play", n, tail_s], [len(data), hashlib.sha256(data).hexdigest()[:16], client.proc.stdin.closed,
                                           client.proc.waited]])
    return rows



def snap_ymt3_habits():
    """models/band/ymt3_habits.py: held_again on made-up times, programs and energy ratios (and whether it asks for
    the ratio), pitch_rise on made-up tones, the constants."""
    spec = importlib.util.spec_from_file_location("ymt3_habits", ROOT / "models" / "band" / "ymt3_habits.py")
    habits = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(habits)
    rows = []
    for onset in (10.0, 10.2):
        for heard in (None, 9.0, 9.74, 9.75, 9.76, 9.95, 10.0, 10.3):
            for program in (0, 16, 24, 33, 40, 48, 80, 88, 95, 96, 100, 128):
                for ratio in (0.0, 0.5, 1.0, 1.0001, 3.0):
                    asked = []
                    got = call(habits.held_again, onset, heard, program, lambda r=ratio: asked.append(r) or r)
                    rows.append([[onset, heard, program, ratio], [got, bool(asked)]])
    sr, at = 16000, 8000
    t = np.arange(2 * at) / sr
    tone = lambda pitch: np.sin(2 * np.pi * 440.0 * 2 ** ((pitch - 69) / 12) * t)
    fade = np.exp(-3 * t)
    struck = np.where(t >= at / sr, np.exp(-3 * (t - at / sr)), 0.3 * fade)
    signals = {"held, fading": tone(57) * fade, "struck again": tone(57) * struck, "silence before": tone(57) * (t >= at / sr),
               "another pitch before": np.where(t < at / sr, tone(60), tone(57)), "the octave held, fading": tone(69) * fade,
               "silence": 0 * t}
    rises = []
    for label, audio in signals.items():
        for pitch in (45, 57, 69, 108):
            for where in (0, 100, at, len(t) - 800, len(t)):
                rises.append([[label, pitch, where], call(lambda: float(f"{habits.pitch_rise(audio, sr, where, pitch):.6g}"))])
    constants = [[name, plain(getattr(habits, name))] for name in ("HELD_S", "FALL", "RISE_S", "GAP_S", "SUSTAINED")]
    return {"band.ymt3_habits.held_again": rows, "band.ymt3_habits.pitch_rise": rises, "band.ymt3_habits constants": constants}

# ---------- variations ----------

def snap_variations():
    """variations: RULES; options, apply, rotations, words and read_back on the catalogue's moves and the minor forms
    at the three levels, the progressions, and seeded charts of the catalogue's chords and of every quality on every
    root (some over one of their notes), each in a major and a minor key, as a line and as a loop; `_played_twice` on the
    first catalogue chords in each family; the guide's starts, as data, and the qualities they reach; the ladder on the
    same charts and four loops of triads, key_seventh and ninth_of on every quality on every root."""
    rng = random.Random(53)
    home = moves._note(moves.MINOR_HOME)
    minor_form = [[moves.Chord(pitch.between(moves.HOME, pitch.up(home, c.root)), c.quality,
                               None if c.bass is None else pitch.between(moves.HOME, pitch.up(home, c.bass)))
                   for c in m.at(level)] for m in moves.MINOR_FORMS for level in moves.LEVELS]
    pool = [c for m in moves.CATALOGUE for level in moves.LEVELS for c in m.at(level)]
    every = [moves.Chord(pitch.Interval(r), q) for r in range(12) for q in moves.QUALITY_TONES]
    drawn = []
    for _ in range(300):
        chart = []
        for _ in range(rng.randint(1, 5)):
            c = rng.choice(pool if rng.random() < 0.6 else every)
            if rng.random() < 0.2:
                c = moves.Chord(c.root, c.quality, pitch.up(c.root, rng.choice(moves.tones(c.quality))))
            chart.append(c)
        drawn.append(chart)
    charts = ([list(m.at(level)) for m in moves.CATALOGUE for level in moves.LEVELS] + minor_form
              + [list(p.chords) for p in moves.PROGRESSIONS] + drawn)
    flagged = [(c, minor, loop) for c in charts for minor in (False, True) for loop in (False, True)]
    found = [(c, o, minor, loop) for c, minor, loop in flagged for o in variations.options(c, minor, loop)]
    return {"variations.RULES": [[[], plain(variations.RULES)]],
            "variations.options": table(flagged, variations.options),
            "variations.apply": table([(c, o) for c, o, _, _ in found], variations.apply),
            "variations.rotations": table([(c,) for c in charts], variations.rotations),
            "variations.words": table([(k, c, o, minor, loop) for (c, o, minor, loop), k in
                                       zip(found, itertools.cycle(("C", "E♭", "F♯", "A")))], variations.words),
            "variations.read_back": table(found, variations.read_back),
            "variations.form_words": table(found, variations.form_words),
            "variations._played_twice": table([(fam, (a,), b, c) for fam in ("adding", "replacing", "rotating")
                                               for a, b, c in itertools.product(pool[:8], [None, *pool[:8]], [None, *pool[:8]])],
                                              variations._played_twice),
            "variations.diatonic_fifth": table([(pitch.Interval(r),) for r in range(12)], variations.diatonic_fifth),
            "variations._degree_chord": table([(r, s) for r in variations.SCALE for s in (False, True)],
                                              variations._degree_chord),
            "variations._seventh": table([(c,) for c in every], variations._seventh),
            "variations._other": table([(rule, c, b, a, minor) for rule in ("applied-ii", "ii-v", "applied-v7")
                                        for c in every[::3] for b, a in ((None, None), (pool[0], pool[1]))
                                        for minor in (False, True)], variations._other),
            "variations._forms": table([(rule, c, None, None, minor) for rule in variations.RULE_IDS[:9]
                                        for c in every[::5] for minor in (False, True)], variations._forms),
            "variations.ladder": table(flagged + [([moves.Chord(pitch.Interval(r), q) for r, q in rq], minor, loop)
                                                  for rq in (((0, ""), (9, "m"), (5, ""), (7, "")), ((2, "m"), (7, ""), (0, "")),
                                                             ((9, "m"), (2, "m"), (4, "")), ((11, "dim"), (4, ""), (9, "m")))
                                                  for minor in (False, True) for loop in (False, True)], variations.ladder),
            "variations.key_seventh": table([(c, a) for c in every for a in (None, every[(int(c.root) * 7 + 5) % len(every)],
                                                                          moves.Chord(pitch.up(c.root, pitch.Interval(5)), ""))],
                                            variations.key_seventh),
            "variations.ninth_of": table([(c,) for c in every], variations.ninth_of),
            "variations._first_only": table([(o,) for o in
                                             ([variations.Option(r, 0, g) for r, g in
                                               (("applied-v7", (pool[0],)), ("diatonic-fifth", (pool[0],)),
                                                ("plagal", (pool[1],)), ("tritone", (pool[0],)),
                                                ("leading-tone-before", (pool[1],)))],
                                              [variations.Option("ii-v", 1, (pool[2], pool[3])),
                                               variations.Option("applied-ii", 1, (pool[2], pool[3]))])],
                                            variations._first_only),
            "moves.name_quality": table([(n,) for n in (chordname.read(r + q) for r in ("C", "F#", "Bb") for q in
                                         (*moves.NAMED_QUALITIES, *moves.QUALITY_SPELLINGS, "Maj7", "Ma9", "min7", "mi9",
                                          "-7", "-(maj7)", "M7", "M13", "7(b9)", "m7b5", "Δ", "xyz", "7alt", "7(#11)",
                                          "+5", "M"))
                                         if n is not None], moves.name_quality),
            "variations.typed_chart": table([(t, pitch.PitchClass(h)) for t in
                                             ("Cmaj7 Fmaj7", "CMaj7 => FMaj7", "Am, Dm | E7 -> Am", "Dm7→G7→Cmaj7",
                                              "Bb/D E7(b9) F#m7b5", "C N.C. G", "Cxyz", "H7", "C/", "", " , | ",
                                              "C-7 Dø7 G°7 C+ Csus CΔ") for h in (0, 3, 9)], variations.typed_chart),
            "variations.STARTS": [[[], plain(variations.STARTS)]],
            "variations.starts_data": [[[], plain(variations.starts_data())]],
            "variations.qualities_reached": [[[], plain(variations.qualities_reached())]]}


# ---------- placement ----------

def placed_part(rng, strokes, gap):
    """A made-up piano part -> (score onsets, placed onsets, logged onsets): strokes of one to three notes `gap` s
    apart; the placement is the score on a drifting map; the log hears most notes 30 ms late with jitter (40 ms
    later from 40 s on), misses some, hears a few a semitone off, and adds strays."""
    ref, placed, log = [], [], []
    for k in range(strokes):
        s = round(k * gap, 4)
        t = 1.0 + s * 1.05 + 0.03 * math.sin(s / 3)
        for p in rng.sample(range(36, 85), rng.randint(1, 3)):
            ref.append((s, p))
            placed.append((round(t, 4), p))
            if rng.random() < 0.8:
                late = 0.03 + (0.04 if t > 40 else 0.0) + rng.gauss(0, 0.01)
                log.append((round(t + late, 4), p + (rng.choice((-1, 1)) if rng.random() < 0.1 else 0)))
    log += [(round(rng.uniform(0, 1.05 * strokes * gap), 4), rng.randint(36, 84)) for _ in range(strokes // 5)]
    return sorted(ref), sorted(placed), sorted(log)


def placement_files(folder):
    """A capture.json and a MIDI with a tempo track (two changes), a piano, a left hand and drums, written to
    `folder` -> (capture path, MIDI path)."""
    capture = folder / "capture.json"
    events = [{"kind": "on", "time": 0, "pitch": 60}, {"kind": "off", "time": 0.5, "pitch": 60},
              {"kind": "on", "time": 1.25, "pitch": "43"}, {"kind": "on", "time": 2.0, "pitch": 67}]
    capture.write_text(json.dumps({"events": events}), encoding="utf-8")
    mid = mido.MidiFile(ticks_per_beat=480)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=500000, time=0),
                                      mido.MetaMessage("set_tempo", tempo=400000, time=960),
                                      mido.MetaMessage("set_tempo", tempo=600000, time=960)]))
    for name, ch, notes in (("Piano", 0, [(0, 72), (0, 76), (480, 79), (1440, 72), (2400, 74), (3000, 77)]),
                            ("LH", 1, [(0, 48), (0, 36), (960, 43), (1920, 41), (2880, 38), (2880, 50)]),
                            ("Drums", 9, [(0, 36), (480, 38), (960, 36)])):
        msgs, at = [mido.MetaMessage("track_name", name=name, time=0)], 0
        for tick, p, v in sorted([(tick, p, 80) for tick, p in notes] + [(tick + 120, p, 0) for tick, p in notes]):
            msgs.append(mido.Message("note_on", channel=ch, note=p, velocity=v, time=tick - at))   # velocity 0: its end
            at = tick
        mid.tracks.append(mido.MidiTrack(msgs))
    path = folder / "part.mid"
    mid.save(path)
    return capture, path


def snap_placement(scratch):
    """placement: the pins, the offsets and the key fit on seeded made-up parts; the readers on files written to a
    temporary folder."""
    rng = random.Random(61)
    parts = [placed_part(rng, n, gap) for n, gap in ((40, 0.5), (120, 0.25), (8, 2.0), (1, 1.0))]
    spans = [[(0.0, 1e9)], [(5.0, 20.0), (30.0, 45.0)], [], [(50.0, 60.0)]]
    out = {"placement.stroke_pins": table([(r, p, lg, sp, "why ♭", half) for r, p, lg in parts for sp in spans for half in (0, 1, 2)]
                                          + [(parts[0][0][:-1], parts[0][1], parts[0][2], spans[0], "w", 2),
                                             (parts[0][0], parts[0][1], [], spans[0], "w", 2)], placement.stroke_pins)}
    basses = []
    for n in (12, 30):
        ref = [(round(k * 2.0, 4), rng.randint(30, 64)) for k in range(n)]
        placed = [(round(0.5 + s * 1.02, 4), p) for s, p in ref]
        log = sorted((round(t + rng.gauss(0.02, 0.05), 4), p + rng.choice((0, 0, 0, 12, -12, 1))) for t, p in placed if rng.random() < 0.85)
        basses.append((ref, placed, log))
    out["placement.bar_pins"] = table([(r, p, lg, sp, "bar") for r, p, lg in basses for sp in spans[:3]]
                                      + [(basses[0][0], basses[0][1][:-1], basses[0][2], spans[0], "w")], placement.bar_pins)
    out["placement.log_offsets"] = table([(p, lg, w, a, b) for _, p, lg in parts[:3] for w in (2.0, 5.0)
                                          for a, b in ((0.0, math.inf), (10.0, 30.0))] + [([], [], 5.0, 0.0, math.inf)],
                                         placement.log_offsets)
    fits = []
    for size in (12, 24):
        for _ in range(4):
            counts = [rng.randint(0, 40) for _ in range(size)]
            k = rng.randrange(size)
            fits.append((counts, [c * 0.01 + rng.uniform(0, 0.1) for c in counts[-k:] + counts[:-k]]))
    out["placement.shift_fits"] = table(fits, placement.shift_fits)
    made_up = [[0.9] + [0.1] * 11, [0.1] * 6 + [0.9] + [0.1] * 5, [0.1] * 7 + [0.9] + [0.1] * 4, [0.5, 0.7, 0.7, 0.2],
               [0.3] * 24]
    out["placement.best_shift"] = table([(f,) for f in made_up] + [(placement.shift_fits(c, h),) for c, h in fits], placement.best_shift)
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        capture, path = placement_files(Path(tmp))
        out["placement.logged"] = [[["capture.json"], call(placement.logged, capture)]]
        out["placement.midi_onsets"] = [[["part.mid"], call(placement.midi_onsets, path)]] + [[["part.mid", d], call(placement.midi_onsets, path, d)] for d in (None, 1)]
        out["placement.track_strokes"] = [[[name], call(placement.track_strokes, path, name)] for name in ("LH", "Piano", "Drums", "nope")]
    return out


# ---------- write and check ----------

# The parts of the snapshot, by function name; those that write files take the folder to write them in
PARTS = ("snap_theory", "snap_loop_shape", "snap_triads", "snap_shapes", "snap_regions", "snap_moves", "snap_variations", "snap_chord_prior", "snap_pads", "snap_exquis_lights", "snap_best", "snap_waiting", "snap_schemas", "snap_harmony_tree", "snap_cadential", "snap_keypath", "snap_modes", "snap_scales", "snap_scale_network", "snap_harmony", "snap_offchord",
         "snap_reference", "snap_study", "snap_rhythm", "snap_analysis", "snap_band", "snap_band_probs", "snap_chordfile",
         "snap_reference_files", "snap_gm", "snap_audio", "snap_midi_out", "snap_worker_pipe", "snap_ymt3_habits", "snap_placement",
         *(f"snap_analyzer_runs:{k}" for k in range(ANALYZER_SLICES)))
# Heavy parts first when every part runs to the end, so workers balance cleanly instead of leaving a slow tail
HEAVY = ("snap_variations", "snap_moves", *(f"snap_analyzer_runs:{k}" for k in range(ANALYZER_SLICES)),
         "snap_harmony", "snap_rhythm", "snap_band", "snap_regions", "snap_shapes", "snap_loop_shape", "snap_theory")
HEAVY_FIRST = tuple(sorted(range(len(PARTS)), key=lambda i: HEAVY.index(PARTS[i]) if PARTS[i] in HEAVY else len(HEAVY)))
WRITES_FILES = ("snap_chordfile", "snap_reference_files", "snap_midi_out", "snap_placement")
# Processes for the parts: up to CPU count (or SNAPSHOT_WORKERS; scripts/mutation_test.py runs several checks side by side
# and asks for fewer). With SNAPSHOT_FIRST_DIFFERENCE set, --check stops at the first part that differs and says no more.
WORKERS = int(os.environ.get("SNAPSHOT_WORKERS") or 0) or None


def _run_raw(name, scratch):
    name, _, k = name.partition(":")
    return globals()[name](scratch) if name in WRITES_FILES else globals()[name](int(k)) if k else globals()[name]()


def run_part(name, scratch):
    """One part's cases, in a process of its own; "name:k" is the k-th slice of a part cut in slices."""
    cases = _run_raw(name, scratch)
    return json.loads(canonical(cases))  # tuples as lists, keys as JSON has them: the same as read back


def run_numbered(job):
    k, name, scratch = job
    return k, run_part(name, scratch)


def run_digest(job):
    """One part's digests in its worker process, avoiding 1M-case IPC pickling on clean --check runs."""
    k, name, scratch = job
    cases = _run_raw(name, scratch)
    if ":" in name:
        return k, None, cases
    return k, digests(cases), None


def _pool_size(count):
    return max(1, min(count, WORKERS or os.cpu_count() or 1))


def snapshot(scratch, committed=None, indices=None):
    """{function: cases}. With `committed` digests, None as soon as a whole part's functions differ from them,
    the parts still running stopped and those not started never run (SNAPSHOT_FIRST_DIFFERENCE: only whether
    the check passes is wanted). The short parts come first in PARTS, so that this is soon."""
    todo = range(len(PARTS)) if indices is None else list(indices)
    order = todo if committed is not None or indices is not None else HEAVY_FIRST
    done = {}
    # the parts share nothing (each seeds its own random numbers); leaving the block stops the processes
    with multiprocessing.Pool(_pool_size(len(order))) as pool:
        for k, cases in pool.imap_unordered(run_numbered, [(k, PARTS[k], scratch) for k in order]):
            done[k] = cases
            if committed is not None and ":" not in PARTS[k] and any(
                    committed.get(name) != value for name, value in digests(cases).items()):
                return None
    out = {}
    for k in todo:  # in the order of PARTS
        for name, rows in done[k].items():
            out[name] = out[name] + rows if name in out else rows  # a part in slices: its cases end to end
    return out


def snapshot_digests(scratch, committed=None):
    """({function: [n, sha16]}, {function: part_index}) or (None, None) on early exit (committed given)."""
    order = range(len(PARTS)) if committed is not None else HEAVY_FIRST
    part_digests, slice_rows, part_of = {}, {}, {}
    with multiprocessing.Pool(_pool_size(len(PARTS))) as pool:
        for k, d, rows in pool.imap_unordered(run_digest, [(k, PARTS[k], scratch) for k in order]):
            if rows is not None:
                slice_rows[k] = rows
            else:
                part_digests.update(d)
                for fn in d:
                    part_of[fn] = k
                if committed is not None and any(committed.get(fn) != val for fn, val in d.items()):
                    return None, None
    stitched = {}
    for k in sorted(slice_rows):
        base = PARTS[k].partition(":")[0]
        for fn, rows in slice_rows[k].items():
            stitched[fn] = stitched[fn] + rows if fn in stitched else rows
            part_of[fn] = base
    slice_digests = digests(stitched)
    if committed is not None and any(committed.get(fn) != val for fn, val in slice_digests.items()):
        return None, None
    return {**part_digests, **slice_digests}, part_of


def digest(snap):
    return hashlib.sha256(canonical(snap).encode("utf-8")).hexdigest()


def counts(snap):
    width = max(map(len, snap))
    for name in sorted(snap):
        print(f"  {name:<{width}}  {len(snap[name]):>7} cases")


def short(x, limit=300):
    text = canonical(x)
    return text if len(text) <= limit else text[:limit] + "…"


def check(before, after):
    """Print per function 'same' or the cases that differ; returns the number of functions that differ."""
    bad = 0
    width = max(map(len, set(before) | set(after)))
    for name in sorted(set(before) | set(after)):
        if name not in before or name not in after:
            print(f"  {name:<{width}}  only {'after' if name in after else 'before'}")
            bad += 1
            continue
        old, new = before[name], after[name]
        old_by, new_by = {canonical(o[0]): o for o in old}, {canonical(n[0]): n for n in new}
        if [o[0] for o in old] != [n[0] for n in new] and len(old_by) == len(old) and len(new_by) == len(new):
            # Cases were added or taken out (a new quality in a table): each input is compared with itself
            common = [k for k in old_by if k in new_by]
            diff = [(old_by[k], new_by[k]) for k in common if old_by[k] != new_by[k]]
            bad += 1
            print(f"  {name:<{width}}  {len(new_by) - len(common)} new cases, {len(old_by) - len(common)} gone, "
                  f"{len(diff)} of the {len(common)} others differ")
        else:
            diff = [(o, n) for o, n in zip(old, new) if o != n]
            if len(old) != len(new):
                print(f"  {name:<{width}}  {len(old)} cases before, {len(new)} after")
            elif not diff:
                print(f"  {name:<{width}}  same ({len(old)} cases)")
                continue
            bad += 1
            print(f"  {name:<{width}}  {len(diff)} of {min(len(old), len(new))} cases differ")
        for o, n in diff[:SHOW]:
            if o[0] != n[0]:
                print(f"      input changed: {short(o[0])} -> {short(n[0])}")
            else:
                print(f"      input   {short(o[0])}\n      before  {short(o[1])}\n      after   {short(n[1])}")
    return bad


def digests(snap):
    """{function: [number of cases, hash of the cases]}: small enough to commit."""
    return {name: [len(cases), hashlib.sha256(canonical(cases).encode("utf-8")).hexdigest()[:16]]
            for name, cases in sorted(snap.items())}


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def write(snap, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as f:
        f.write(canonical(snap).encode("utf-8"))


def check_digests(snap):
    """Compare with the committed digests; where they differ, show the cases if the snapshot behind them
    was kept here (out/, written by the last check that agreed). Returns the number of functions that differ."""
    committed = json.loads(DIGESTS.read_text(encoding="utf-8"))
    now = digests(snap)
    differ = sorted(name for name in set(committed) | set(now) if committed.get(name) != now.get(name))
    if not differ:
        if not ACCEPTED.exists() or ACCEPTED.stat().st_mtime < DIGESTS.stat().st_mtime:
            write(snap, ACCEPTED)
        return 0
    kept = read(ACCEPTED) if ACCEPTED.exists() else None
    if kept is not None and digests(kept) == committed:
        check({name: kept[name] for name in differ if name in kept}, {name: snap[name] for name in differ if name in snap})
    else:
        width = max(map(len, differ))
        for name in differ:
            before, after = committed.get(name), now.get(name)
            print(f"  {name:<{width}}  " + ("new" if before is None else "gone" if after is None else
                                             f"differs ({before[0]} cases before, {after[0]} now)"))
        print(f"The cases behind the committed digests are not in {ACCEPTED.relative_to(ROOT)}: to see which cases "
              "differ, run --check once on the unchanged code (it keeps them), then again on the change.")
    return len(differ)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", type=Path, metavar="FILE", nargs="?", const=DIGESTS,
                      help="compare the current code with the committed digests, or with a snapshot file")
    mode.add_argument("--accept", action="store_true", help="make the current behaviour the committed digests")
    mode.add_argument("--write", type=Path, metavar="FILE", nargs="?", const=DEFAULT, help=f"write a snapshot (default {DEFAULT})")
    args = ap.parse_args()
    start = time.perf_counter()
    (ROOT / "out").mkdir(exist_ok=True)
    if args.write:
        snap = snapshot(args.write.parent)
        write(snap, args.write)
        counts(snap)
        print(f"{sum(map(len, snap.values()))} cases in {len(snap)} functions -> {args.write} "
              f"({args.write.stat().st_size / 1e6:.1f} MB, {time.perf_counter() - start:.1f} s)")
        print(f"sha256 {digest(snap)}")
        return
    first = os.environ.get("SNAPSHOT_FIRST_DIFFERENCE") and args.check in (None, DIGESTS) and not args.accept
    if args.check in (None, DIGESTS) and not args.accept and not args.write:
        if not DIGESTS.exists():
            sys.exit(f"no {DIGESTS.relative_to(ROOT)}: write it with --accept")
        committed = json.loads(DIGESTS.read_text(encoding="utf-8"))
        if first:
            now, _ = snapshot_digests(ROOT / "out", committed)
            if now is None:
                sys.exit("a function differs from the committed digests (SNAPSHOT_FIRST_DIFFERENCE: stopped there)")
            total = f"{sum(v[0] for v in now.values())} cases in {len(now)} functions, {time.perf_counter() - start:.1f} s"
            print(f"same as the committed digests ({total})")
            sys.exit(0)
        need_accepted = (not os.environ.get("CI")) and (
            not ACCEPTED.exists() or ACCEPTED.stat().st_mtime < DIGESTS.stat().st_mtime)
        if not need_accepted:
            now, part_of = snapshot_digests(ROOT / "out")
            total = f"{sum(v[0] for v in now.values())} cases in {len(now)} functions, {time.perf_counter() - start:.1f} s"
            differ = sorted(name for name in set(committed) | set(now) if committed.get(name) != now.get(name))
            if not differ:
                print(f"same as the committed digests ({total})")
                sys.exit(0)
            kept = read(ACCEPTED) if ACCEPTED.exists() else None
            if kept is not None and digests(kept) == committed:
                bad_parts = []
                for name in differ:
                    ref = part_of.get(name)
                    if isinstance(ref, int):
                        bad_parts.append(ref)
                    elif isinstance(ref, str):
                        bad_parts.extend(i for i, p in enumerate(PARTS) if p.partition(":")[0] == ref)
                need_idx = sorted(set(bad_parts)) if len(differ) == sum(fn in part_of for fn in differ) else None
                partial = snapshot(ROOT / "out", indices=need_idx)
                check({name: kept[name] for name in differ if name in kept},
                      {name: partial[name] for name in differ if name in partial})
            else:
                width = max(map(len, differ))
                for name in differ:
                    before, after = committed.get(name), now.get(name)
                    print(f"  {name:<{width}}  " + ("new" if before is None else "gone" if after is None else
                                                     f"differs ({before[0]} cases before, {after[0]} now)"))
                print(f"The cases behind the committed digests are not in {ACCEPTED.relative_to(ROOT)}: to see which cases "
                      "differ, run --check once on the unchanged code (it keeps them), then again on the change.")
            print(f"{len(differ)} function(s) differ ({total})")
            sys.exit(len(differ))
    snap = snapshot(ROOT / "out", json.loads(DIGESTS.read_text(encoding="utf-8")) if first else None)
    if snap is None:
        sys.exit("a function differs from the committed digests (SNAPSHOT_FIRST_DIFFERENCE: stopped there)")
    total = f"{sum(map(len, snap.values()))} cases in {len(snap)} functions, {time.perf_counter() - start:.1f} s"
    if args.accept:
        old = json.loads(DIGESTS.read_text(encoding="utf-8")) if DIGESTS.exists() else {}
        new = digests(snap)
        for name in sorted(set(old) | set(new)):
            if old.get(name) != new.get(name):
                print(f"  {name}: " + ("new" if name not in old else "gone" if name not in new else "changed"))
        rows = ",\n".join(f"{json.dumps(name)}: {json.dumps(value)}" for name, value in new.items())  # a line a function
        DIGESTS.write_text("{\n" + rows + "\n}\n", encoding="utf-8", newline="\n")
        write(snap, ACCEPTED)
        print(f"accepted: {total} -> {DIGESTS.relative_to(ROOT)}")
        return
    if args.check in (None, DIGESTS):
        if not DIGESTS.exists():
            sys.exit(f"no {DIGESTS.relative_to(ROOT)}: write it with --accept")
        bad = check_digests(snap)
        print(f"same as the committed digests ({total})" if bad == 0 else f"{bad} function(s) differ ({total})")
        sys.exit(bad)
    before = read(args.check)
    bad = check(before, snap)
    print(f"sha256 {digest(before)} in {args.check}")
    print(f"sha256 {digest(snap)} now ({time.perf_counter() - start:.1f} s)")
    print("same everywhere" if bad == 0 else f"{bad} function(s) differ")
    sys.exit(bad)


if __name__ == "__main__":
    main()
