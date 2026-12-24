"""Check the sketchpad (docs/sketch.html) against the Python, outside the browser.

The page keeps no music theory of its own: its script `sketchMusic` (the `sketch-music` block, which needs no
document) reads every rule from hearsight/webui/theory.js. This script runs that function in Node on made-up loops
(seeded: every quality of the tables, slash chords, lengths of a quarter of a bar to four bars, the 12 tonics major and minor,
2 to 14 chords, each chord selected in turn on some) and checks what comes back against hearsight/, one line per kind:

  lattice      the drawing's lattice for the 12 tonics: each point's note is pads.pitch on the Tonnetz layout up
               from the tonic (a = (c + r) / 2 steps up-right, b = (r - c) / 2 up-left), each triangle a major
               triad pointing up or a minor one pointing down, its three corners its notes (triads.notes)
  path         each chord of each loop drawn where it is: a major or minor triad on a triangle holding its notes,
               the copy whose root sounds from the IV under home up to the III above it, so in one place whatever the
               loop (in C, G and B♭ under C, not an octave lower); another chord as dots holding exactly its notes
               (moves.notes), its root in that octave, none under it nor more than a ninth above the root; the
               selected chord's three neighbours P, L, R (triads.P, L, R) on triangles beside it (sharing an edge)
  junctions    each move, and the one back from the last chord to the first: the root move's name and strong or
               weak (loop_shape.MOVES, strong), the move's short name (triads.change_label: P, L, R, S, N, H, R′, ±½
               or a mediant's numeral) between two major or minor triads and none otherwise, the notes both chords
               hold and the voices that move (triads.voices, of chords of any size), named in the key
  readings     the chords' names (shapes.name, the bass after a slash) and numerals (shapes.key_chord in the key's
               mode for a shape of shapes.SHAPES; else the triad's numeral, theory.numeral, then the quality); for
               four chords of one length the shape (loop_shape.shape, label, roles), else none; the modes that hold
               all the notes (modes.fits); the reading in the key's mode (modes.reading) for four triads; the
               pairings (loop_shape.pairings) for four chords. Tagg's line is theory_pages.js's loopLines, checked
               by scripts/guide_page_test.py
  suggestions  from the selected chord: its three flips (triads.P, L, R) in its place, the key's other chords
               (modes.key_triads: a minor key's nine), the two other orders of four chords (loop_shape.reorderings,
               each with loop_shape's label) and the steps of another progression (variations.options at the chord,
               on the loop up from the major home, the minor key told so), each giving variations.apply's chart and
               the right chord selected after it; lengths kept, an added chord one bar
  inside       the guide tones of each chord (shapes.guide_tones; every note of a chord shapes.SHAPES does not list) and
               the voices to the next (triads.voices), played with the root low under them; the notes the key adds to
               the chosen chord (shapes.key_tensions, the avoid notes last), the chord each makes on the same root,
               and the chord played with it on top
  tries        what to try by intention: the ladder's rungs (variations.ladder on the loop up from the major home,
               those that change nothing left out), the lengths of the chords two-fives add; every suggestion above
               under one intention, but a repeat and one that equals the chord beside it; darker, brighter, swap and
               surprise by how far modes.borrowing_notes finds the new chord borrowed against the old; what settles
               or opens a tension after the chord, as waiting.next_chords gives it; no change twice, none the loop
               itself, the part to hear inside it; Where songs go next, with every style and each alone, against
               schemas.next_chords on the chords up to the chosen one (the chord the loop goes to, its first after its last, left out)
  sections     the loops offered for another section: the choruses of modes.SECTION_PAIRS, the way into the relative
               key and the two keys a fifth away through one of modes.shared_chords; the forms of shapes.BLUES_FORMS
  text         the line of a sketch read back gives the same key and chords (every loop above); typed lines with
               names not read, a key, lengths, separators
  edits        selecting, lengths, moving, removing (down to none), adding (never over 24), replacing (its
               length kept), a whole loop, every chord taken out
  empty        an empty sketch in each key: the key's triads to begin with (modes.key_triads, a minor key's with its raised
               seventh), those outside it that the stock progressions on such a home play (schemas.SCHEMAS), in the most
               of them first, the example loops, and after each first chord alone what schemas.next_chords gives
  keeping      the kept list on a stand-in storage: kept, listed by name, marked heard and noted, kept again
               (heard taken back), deleted; a storage that throws, none, and one holding something else give an
               empty list and refuse to keep, never an error
  waits        what waits (waiting.py, through theory.js): each chord read on the chain from its name in the key
               (waiting.chord_of), the ring in the key of the bar, the home and its ring (waiting.home, ring), the
               piles read once (pile, waiting), the ending, what could come after the chosen chord (next_chords), on
               12, 19 and 31 notes (the page shows 12), without and with the pop steps; a chord not read is named and
               the others read without it
               the reason a dominant goes there, the note that climbs a half step into the next chord (waiting.climb), named
               and in words, on the ring's steps and on what could come after
  colours      colour your loop: the minor iv after IV and the applied dominants from outside the key, one at a time, each whole
               loop, its words and place (variations.options, waiting.climb), and the loop to start from
  joins        how each section leads to the next: the notes the keys share, darker or brighter, the same degrees, the chords both
               play and the two chords at the join (modes.shared_notes, line_place and line_centre, waiting.climb), on 600 pairs
  song counts  scripts/sketch_songs.py on three made-up songs: a song that goes on to the first chord of what is written,
               which the page names (`there`) and does not offer, counts as offered, and nothing else changes
  own theory   the page's scripts hold no table or rule of their own (no "% 12", no triad's notes, no flips
               written out), read Theory's functions and use the guides' shared parts (theory_pages.js's key, home
               outline and loop lines, GuideSound.strike, GuideExquis.show), no sound or keyboard of their own

What is not checked here: the drawing as it looks, and the sound (looked at in a browser). The page's presses in
happy-dom (a tap plays its one chord, the grid fixed, the chord sounding lit, the home chord outlined, the Chords
menu's arpeggios, the pads following them) are scripts/guide_page_test.py's kind "taps", with the other guides; its
top block, bar, tokens and shared sound that script's other kinds.

Node is needed: without it the script says so and passes. About 2 s.

Usage:
  uv run scripts/sketch_page_test.py [-v]
      exit code: the number of kinds that fail
"""

import argparse
import functools
import json
import math
import random
import re
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from hearsight import loop_shape, modes, moves, pads, schemas, shapes, theory, triads, variations, waiting  # noqa: E402
from hearsight.pitch import PitchClass, between, up  # noqa: E402
import sketch_songs  # noqa: E402
from theory_js_test import guide_names  # noqa: E402

PAGE = ROOT / "docs" / "sketch.html"
MUSIC_FILE = ROOT / "docs" / "sketch_music.js"
PAGE_SCRIPT = re.compile(r"<script>\n// -{10,} the page\n(.*?)</script>", re.S)

# Runs the page's sketchMusic on the cases sent ({code, theory, cases, texts}); what each function gives
RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { code, theory, cases, texts } = JSON.parse(input);
  const T = await import(require("node:url").pathToFileURL(theory).href);
  const make = (t) => new Function(code + "\nreturn sketchMusic;")()(t);
  const S = make(T);
  const t0 = Date.now();
  const lattices = [...Array(T.N).keys()].map((t) => {
    const L = S.lattice(t);
    return { points: L.points.map((p) => [p.c, p.r, p.pc, p.at]), tris: L.tris.map((x) => [x.kind, x.root, x.notes, x.mid, x.pts, x.inner]) };
  });
  const row = (x) => [x.root, x.q, x.bass, x.bars];
  const run = (S, c) => {
    const st = { ...S.unserial(c), sel: c.sel };
    const placed = S.place(st);
    const r = S.readings(st);
    return {
      key: r.key, line: S.line(st), back: S.parse(S.line(st)),
      path: placed.path, drawn: S.drawnMidis(st), neighbours: S.neighbours(st, placed, st.sel),
      junctions: S.junctions(st).map((j) => ({ ...j, words: S.noteWords(r.key, j) })),
      readings: { ...r, key: undefined },
      suggestions: S.suggestions(st).map((g) => ({ id: g.id, items: g.items.map((i) => ({ label: i.label, words: i.words,
        chords: i.chords.map((x) => [x.root, x.q, x.bass, x.bars]), sel: i.sel })) })),
      ear: S.earTips(st),
      line2: S.guideLine(st), guideMidis: S.guideMidis(st.chords), colours: S.colours(st).map((x) => ({ ...x, chord: x.chord && row(x.chord),
        played: S.withNote(st.chords[st.sel], x.note) })), plain: S.midisOf(st.chords[st.sel]),
      ladder: S.ladder(st).map((r) => ({ ...r, chords: r.chords.map(row) })),
      tries: S.tries(st).map((g) => ({ id: g.id, items: g.items.map((i) => ({ ...i, chords: i.chords.map(row) })) })),
      styled: ["", ...T.STYLES].map((s) => S.tries(st, false, s).find((g) => g.id === "songs")).map((g) => ({ there: g.there, pull: g.pull || null,
        items: g.items.map((i) => ({ label: i.label, sel: i.sel, chords: i.chords.map(row), schemas: i.schemas.map((x) => x.name),
          counted: [i.songs, i.among, i.played, i.degrees], numerals: i.numerals, pull: i.pull || null })) })),
      colourLoop: S.colourLoop(st).map((x) => ({ ...x, chords: x.chords.map(row) })), startLoop: (S.startLoop(st) || []).map(row),
      sections: S.otherSections(st).map((x) => ({ ...x, chords: x.chords.map(row) })), forms: S.forms(st).map((f) => ({ ...f, chords: f.chords.map(row) })),
      names: S.keyOf(st).names, waitKey: S.waitKey(st), waitChords: st.chords.map((c) => S.waitChord(S.keyOf(st), c)),
      waits: S.CLOCKS.map((n) => [false, true].map((pop) => {
        const w = S.waits(st, n, pop);
        return { ...w, next: w.next && Object.fromEntries(Object.entries(w.next).map(([k, its]) => [k, its.map((i) => ({ ...i, chords: i.chords.map((x) => [x.root, x.q]) }))])) };
      })),
    };
  };
  // each loop then the next one, and then the next one's chords on its own home note
  const joined = cases.map((c, i) => { const next = cases[(i + 1) % cases.length], a = S.unserial(c);
    return [next, { ...next, tonic: c.tonic }].map((x) => { const b = S.unserial(x); return { ...S.joins(a, b), names: S.keyOf(b).names }; }); });
  // an empty sketch on each key: what to begin with, and what the rest of the logic makes of no chord and of one
  const none = [false, true].flatMap((minor) => [...Array(T.N).keys()].map((tonic) => {
    const e = S.edits.clear(S.start(tonic, minor)), first = S.firstChords(e);
    return { tonic, minor, chords: e.chords, sel: e.sel, own: first.own.map(row), others: first.others.map(row),
      examples: S.examples(e).map((x) => ({ ...x, chords: x.chords.map(row) })), kept: S.serial(S.unserial(S.serial(e))), again: S.edits.clear(e),
      path: S.place(e).path, drawn: S.drawnMidis(e), near: S.neighbours(e, S.place(e), 0),
      next: first.own.map((c) => { const one = S.edits.insert(e, 0, c), songs = S.tries(one).find((g) => g.id === "songs");
        return [songs.items.map((i) => i.chords.map(row)), songs.there]; }) };
  }));
  const placedC = ["C B♭ F", "B♭ F C"].map((l) => S.drawnMidis(S.edits.chords(S.start(), S.parse(l).chords)));
  const out = { none, placedC, lattices, joined, cases: cases.map((c) => run(S, c)), texts: texts.map((t) => S.parse(t)), START: S.START,
    start: S.serial(S.start()), LOOP: S.LOOP, MAX: S.MAX, LENGTHS: S.LENGTHS };
  // edits, on the start
  const st = S.start(), E = S.edits, ser = (s) => (s ? [S.serial(s).chords, s.sel] : null);
  const two = E.chords(st, st.chords.slice(0, 2)), one = E.remove(two, 0), full = E.chords(st, Array(S.MAX / 4).fill(st.chords).flat());
  out.edits = {
    select: ser(E.select(st, 2)), selectOut: ser(E.select(st, 4)),
    bars: ser(E.bars(st, 1, 2)), barsSame: ser(E.bars(st, 1, 1)), barsBad: ser(E.bars(st, 1, 5)),
    left: ser(E.move(st, 2, -1)), right: ser(E.move(st, 3, 1)), firstLeft: ser(E.move(st, 0, -1)),
    remove: ser(E.remove(st, 3)), removeTwo: ser(one), removeLast: ser(E.remove(one, 0)), removeNone: ser(E.remove(E.clear(st), 0)), clear: ser(E.clear(st)),
    insert: ser(E.insert(st, 1, S.chord(2, "m7"))), insertFull: ser(E.insert(full, S.MAX, S.chord(2, "m7"))), full: full.chords.length,
    replace: ser(E.replace(E.bars(st, 1, 2), 1, S.chord(4, "m"))), replaceSame: ser(E.replace(st, 1, S.chord(9, "m"))),
    one: ser(E.chords(st, st.chords.slice(0, 1))), noChord: ser(E.chords(st, [])), over: ser(E.chords(st, [...full.chords, st.chords[0]])),
    untouched: S.serial(st).chords,
  };
  // keeping, on stand-in storages
  const memory = () => { const m = {}; return { getItem: (k) => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, m }; };
  const store = memory(), shelf = S.shelf(store), rows = (sh) => sh.list().map((x) => [x.name, x.heard, x.note, x.sketch && S.line(x.sketch)]);
  const other = { ...st, tonic: 9, minor: true, chords: S.parse("Am*2 F C G*1/2").chords };
  const steps = [];
  steps.push(["save b", shelf.save("b sketch", st, "t1"), rows(shelf)]);
  steps.push(["save a", shelf.save("a sketch", other, "t2"), rows(shelf)]);
  steps.push(["heard", shelf.mark("a sketch", { heard: true }), rows(shelf)]);
  steps.push(["note", shelf.mark("a sketch", { note: "lands on F?" }), rows(shelf)]);
  steps.push(["save again", shelf.save("a sketch", other, "t3"), rows(shelf)]);
  steps.push(["mark none", shelf.mark("nothing", { heard: true }), rows(shelf)]);
  steps.push(["remove", shelf.remove("b sketch"), rows(shelf)]);
  const throwing = { getItem() { throw new Error("blocked"); }, setItem() { throw new Error("blocked"); } };
  const junk = memory(); junk.setItem("transcriptor.sketches", "[1, 2]");
  const bad = memory(); bad.setItem("transcriptor.sketches", JSON.stringify({ x: { sketch: { tonic: 0, chords: [[0, "nope", null, 1], [0, "", null, 1]] } } }));
  out.keeping = { steps, throwing: [rows(S.shelf(throwing)), S.shelf(throwing).save("x", st)],
    none: [rows(S.shelf(null)), S.shelf(null).save("x", st)], junk: [rows(S.shelf(junk))], bad: [rows(S.shelf(bad))],
    roundTrip: S.serial(S.unserial(JSON.parse(JSON.stringify(S.serial(other))))), other: S.serial(other) };
  out.startIn = S.serial(S.start(9, true));
  // playback helpers: voiceLedMidis, midisToChord, feelEvents, midiFile
  const vlRepeat = S.voiceLedMidis([...st.chords, ...st.chords, ...st.chords, ...st.chords]);
  const vlOne = S.voiceLedMidis(st.chords);
  const midiSamples = [
    [[48, 60, 64, 67], { root: 0, shape: "" }],
    [[52, 60, 64, 67], { root: 0, shape: "" }],
    [[45, 57, 60, 64, 67], { root: 9, shape: "m7" }],
    [[50, 62, 65, 69, 72], { root: 2, shape: "m7" }],
    [[48, 60, 63, 66, 69], { root: 0, shape: "dim7" }],
  ];
  const recognized = midiSamples.map(([m, d]) => [S.midisToChord(m), S.midisToChord(m, d)]);
  const feels = Object.fromEntries(S.FEELS.map((f) => [f, S.feelEvents(st.chords[0], 4, S.midisOf(st.chords[0]), f)]));
  const long = { ...st.chords[0], bars: 2 };
  const feelsLong = Object.fromEntries(S.FEELS.map((f) => [f, S.feelEvents(long, 8, S.midisOf(long), f)]));
  // the feels counted in the bar's beats, on chords that start on each of them: each strike's beat from the start, its length and what it plays
  const uneven = [1, 0.25, 0.5, 0.25, 3, 0.25, 0.25].map((bars, i) => ({ ...st.chords[i % 4], bars }));
  const inBar = Object.fromEntries(["eighths", "shuffle", "backbeat"].map((f) => {
    let at = 0;
    return [f, uneven.flatMap((c) => {
      const notes = S.midisOf(c), beats = c.bars * S.BEATS, hits = S.feelEvents(c, beats, notes, f, at % S.BEATS);
      at += beats;
      return hits.map((h) => [at - beats + h.at, h.dur, h.midis.length === notes.length ? "all" : h.midis[0] === notes[0] ? "bass" : "chord", h.bassHit]);
    })];
  }));
  const inBarMidi = [...S.midiFile(st, { chords: uneven, voiceLead: false, feel: "backbeat" })];
  const multiTempoSeq = [
    { ...st.chords[0], _tempo: 80 }, { ...st.chords[1], _tempo: 80 },
    { ...st.chords[2], _tempo: 120 }, { ...st.chords[3], _tempo: 120 },
  ];
  const midBytes = [...S.midiFile(st, { chords: multiTempoSeq, voiceLead: true, feel: "comp" })];
  // what a tapped triangle sounds: every triangle of the drawing on the 12 tonics
  const triSound = [...Array(T.N).keys()].flatMap((t) => S.lattice(t).tris.map((x) => [t, x.corners, S.triMidis(t, x)]));
  const fileNotes = [...S.midiFile(st, {})], drawnBytes = [...S.midiFile(st, { voicings: S.drawnMidis(st) })];
  out.playback = { vlFirst: S.midisOf(st.chords[0]), vlOne, vlRepeat, recognized, feels, feelsLong, inBar, inBarMidi, midBytes, triSound, fileNotes, drawnBytes };
  out.side = S.SIDE;
  out.ms = Date.now() - t0;
  process.stdout.write(JSON.stringify(out));
});
"""

QUALITIES = list(moves.QUALITY_TONES)  # the tables' qualities (theory.js's TABLES.qualities is written from them)
LENGTHS = [0.25, 0.5, 1, 2, 3, 4]
MAX = 24   # chords in a loop, as docs/sketch_music.js has it

# The page's words for each short name of a move (triads.change_label); a mediant's numeral is said with its chord
MOVE_WORDS = {"P": "parallel", "L": "leading tone", "R": "relative", "S": "slide", "N": "Nebenverwandt", "H": "hexpole",
              "R′": "one note kept", "+½": "a half step up", "−½": "a half step down"}

def pc(x) -> PitchClass:
    return PitchClass(int(x))


def make_cases(seed: int = 7, count: int = 300) -> list[dict]:
    """Made-up loops: the fixed ones first, then seeded ones (half the chords plain triads, the rest any quality, a
    slash chord now and then, mostly one bar)."""
    rng = random.Random(seed)
    fixed = [
        (0, False, [(0, ""), (9, "m"), (5, ""), (7, "")]),                   # C Am F G
        (0, False, [(0, ""), (7, ""), (9, "m"), (5, "")]),
        (9, True, [(9, "m"), (5, ""), (0, ""), (7, "")]),                    # A minor: Am F C G
        (2, True, [(2, "m"), (10, ""), (5, ""), (0, "")]),
        (0, False, [(0, "maj7"), (9, "m7"), (2, "m7"), (7, "7")]),
        (4, False, [(4, ""), (4, "m")]),
        (7, False, [(7, ""), (3, "dim"), (4, "m")]),                         # G D♯° Em: a chord that climbs to Em is there
        (7, False, [(7, "5"), (4, "m"), (0, "5"), (2, "5")]),                # G5 Em C5 D5: power chords, no third
        (4, True, [(4, "5"), (0, "5"), (2, "5"), (4, "m")]),
        (0, False, [(0, ""), (0, ""), (0, ""), (0, "")]),                    # no move: no shape
        (7, False, [(7, ""), (2, ""), (4, "m"), (0, ""), (7, ""), (2, ""), (0, ""), (2, "")]),
    ]
    cases = []
    for tonic, minor, chords in fixed:
        for sel in range(len(chords)):
            cases.append({"tonic": tonic, "minor": minor, "tempo": 90, "sel": sel,
                          "chords": [[r, q, None, 1] for r, q in chords]})
    while len(cases) < count:
        n = rng.randint(2, 8) if len(cases) % 10 else rng.randint(9, 14)
        chords = []
        for _ in range(n):
            q = rng.choice(["", "m"]) if rng.random() < 0.5 else rng.choice(QUALITIES)
            if q == " (bass)":
                q = "7"
            root = rng.randrange(12)
            bass = rng.randrange(12) if rng.random() < 0.1 else None
            bars = rng.choice(LENGTHS) if rng.random() < 0.3 else 1
            chords.append([root, q, bass, bars])
        if rng.random() < 0.3 and n == 4:
            for c in chords:
                c[3] = 1
        cases.append({"tonic": rng.randrange(12), "minor": rng.random() < 0.4, "tempo": 90,
                      "sel": rng.randrange(n), "chords": chords})
    return cases


TRIAD_Q = {"maj": "", "min": "m", "dim": "dim", "aug": "aug"}

TEXTS = ["C Am F G", "Cmaj7, G7/B | Fsus4 -> Am", "A minor: Am*2 F G*1/2", "a minor: Am F", "C Xyz H7 G",
         "C*5 G*1/2*2", "Q major: C G", "F♯m7♭5 B♭sus4 Bbm7b5 C6/9", "D♭ major: D♭ B♭m", ""]


def triad(c) -> triads.Triad | None:
    """The page's chord [root, q, bass] as a major or minor triad when it is one (its bass among its notes)."""
    root, q, bass = c[0], c[1], c[2]
    if q not in ("", "m"):
        return None
    t = triads.Triad(pc(root), q == "")
    return t if bass is None or pc(bass) in triads.notes(t) else None


def any_triad(c) -> tuple[PitchClass, str] | None:
    """[root, kind] of a chord whose notes are exactly a triad's (any kind), its bass among them."""
    kinds = {"": "maj", "m": "min", "dim": "dim", "aug": "aug"}
    if c[1] not in kinds:
        return None
    notes = notes_of(c)
    if c[2] is not None and pc(c[2]) not in {up(pc(c[0]), i) for i in moves.tones(c[1])}:
        return None
    return (pc(c[0]), kinds[c[1]]) if notes else None


def notes_of(c) -> frozenset[PitchClass]:
    return moves.notes(PitchClass(0), moves.Chord(c[0], c[1], c[2]))


def dist(a, b) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def check_lattice(got) -> tuple[list[str], int]:
    bad, n = [], 0
    for tonic, lat in enumerate(got["lattices"]):
        for c, r, p, _ in lat["points"]:
            n += 1
            want = up(PitchClass(tonic), pads.pitch("tonnetz", ((c + r) // 2, (r - c) // 2)))
            if p != want:
                bad.append(f"tonic {tonic}: the point ({c}, {r}) is {p}, pads.pitch gives {want}")
        for kind, root, notes, mid, pts, _ in lat["tris"]:
            n += 1
            t = triads.Triad(pc(root), kind == "maj")
            up_pointing = sorted(p[1] for p in pts)[1] > mid[1]   # two corners below the centre: pointing up
            if sorted(notes) != sorted(triads.notes(t)) or notes[0] != root or up_pointing != (kind == "maj"):
                bad.append(f"tonic {tonic}: a {kind} triangle on {root} holds {notes}, points {'up' if up_pointing else 'down'}")
    return bad, n


def corner_pitches(case: dict, got: dict, tri: list) -> list[int]:
    """The pitches a triangle's corners are drawn at (tris: kind, root, notes, mid, pts, inner): the drawing's units back to cells."""
    return [drawn_pitch(case["tonic"], round(2 * x / got["side"]), round(-y / (got["side"] * 3 ** 0.5 / 2))) for x, y in tri[4]]


def check_path(cases, got) -> tuple[list[str], int]:
    bad, n = [], 0
    for case, g in zip(cases, got["cases"], strict=True):
        tris = got["lattices"][case["tonic"]]["tris"]
        points = {(c, r): (p, at) for c, r, p, at in got["lattices"][case["tonic"]]["points"]}
        where = g["line"]
        path = g["path"]
        # where a chord is drawn is its pitch: each root in the octave from the IV under the home note, whatever the loop
        home = drawn_pitch(case["tonic"], 0, 0)
        low = home - 7   # a fifth
        for i, (c, p) in enumerate(zip(case["chords"], path, strict=True)):
            n += 1
            t = triad(c)
            if t is not None:
                kind = "maj" if t.major else "min"
                if p["tri"] is None or tris[p["tri"]][0] != kind or sorted(tris[p["tri"]][2]) != sorted(triads.notes(t)):
                    bad.append(f"{where}: chord {i + 1} drawn on {p}, not a triangle of its notes")
                    continue
                root = min(corner_pitches(case, got, tris[p["tri"]]))
                if not (low <= root < low + 12 and root % 12 == t.root and tris[p["tri"]][5]):
                    bad.append(f"{where}: chord {i + 1} drawn with its root at {root}, home at {home}")
            else:
                held = {points[tuple(d)][0] for d in (p["dots"] or [])}
                if p["tri"] is not None or held != set(notes_of(c)) or len(p["dots"]) != len(notes_of(c)):
                    bad.append(f"{where}: chord {i + 1} ({c}) as dots {p['dots']} holding {sorted(held)}, not {sorted(notes_of(c))}")
                    continue
                at = {points[tuple(d)][0]: drawn_pitch(case["tonic"], *d) for d in p["dots"]}
                root = at[c[0]]
                if not (low <= root < low + 12 and all(low <= m <= root + 14 for m in at.values())):
                    bad.append(f"{where}: chord {i + 1} ({c}) drawn at {at}, its root not in the octave from {low} or a note out of reach")
        # the selected chord's flips: P, L, R, each sharing an edge (two corners) with its triangle
        n += 1
        t = triad(case["chords"][case["sel"]])
        nb = g["neighbours"]
        if t is None:
            if nb:
                bad.append(f"{where}: neighbours {nb} for a chord that is not a major or minor triad")
            continue
        here = tris[path[case["sel"]]["tri"]]
        want = [triads.FLIPS[f](t) for f in ("P", "L", "R")]
        corners = lambda x: {tuple(round(v, 3) for v in q) for q in x[4]}  # noqa: E731
        if ([x["letter"] for x in nb] != ["P", "L", "R"]
                or [(x["root"], x["kind"] == "maj") for x in nb] != [(w.root, w.major) for w in want]
                or any(len(corners(tris[x["tri"]]) & corners(here)) != 2 for x in nb)):
            bad.append(f"{where}: the neighbours of chord {case['sel'] + 1} {nb} where triads gives {want}, beside it")
    return bad, n


def with_degree(note: str, home: str) -> str:
    """A note with its number above the home note: "B (7)" in C."""
    return f"{note} ({waiting.degree(waiting.place_of_name(note) - waiting.place_of_name(home))})"


def check_junctions(cases, got) -> tuple[list[str], int]:
    bad, n = [], 0
    for case, g in zip(cases, got["cases"], strict=True):
        names = g["key"]["names"]
        cs = case["chords"]
        for i, j in enumerate(g["junctions"]):
            n += 1
            a, b = cs[i], cs[(i + 1) % len(cs)]
            d = between(pc(a[0]), pc(b[0]))
            ta, tb = triad(a), triad(b)
            label = triads.change_label(ta, tb) if ta and tb else ""
            name = None if not label else f"{label} ({MOVE_WORDS[label]})" if label in MOVE_WORDS else f"{label} of {names[a[0]]} (a mediant)"
            xs, ys = chord_notes(a), chord_notes(b)
            na, nb = (chord_names(c, case, names) for c in (a, b))
            voices = [[na[v.start], nb[v.to], v.steps, v.up] for v in triads.voices(xs, ys)]
            got_j = (j["distance"], j["move"], j["strong"], j["name"], j["held"],
                     [[v["from"], v["to"], v["steps"], v["up"]] for v in j["voices"]], j["back"])
            want = (int(d), loop_shape.MOVES[d], loop_shape.strong(pc(a[0]), pc(b[0])), name, [na[x] for x in xs if x in ys],
                    voices, i == len(cs) - 1)
            if got_j != want:
                bad.append(f"{g['line']}: junction {i + 1} {got_j} where the code gives {want}")
            n += 1
            deg = lambda x: with_degree(x, names[case["tonic"]])  # noqa: E731
            moved = ", ".join(f"{deg(v[0])} {'up' if v[3] else 'down'} to {deg(v[1])}" for v in voices)
            held = want[4]
            words = "; ".join(x for x in (" ".join(deg(x) for x in held) + " held" if held else "no note held", moved) if x)
            if j["words"] != words:
                bad.append(f"{g['line']}: junction {i + 1} said '{j['words']}', not '{words}'")
    return bad, n


def chord_notes(c) -> list[PitchClass]:
    """A chord's notes as the page lists them: its bass first, then its quality's notes up from the root, each once."""
    out = [pc(c[2] if c[2] is not None else c[0])]
    for d in moves.tones(c[1]):
        if up(pc(c[0]), d) not in out:
            out.append(up(pc(c[0]), d))
    return out


@functools.cache
def spellings() -> dict:
    """The 12 names in each mode and key, as theory.js holds them (theory_js_test.guide_names, compared there)."""
    return guide_names()


def key_names(case) -> list[str]:
    return spellings()["minor" if case["minor"] else "major"][case["tonic"]]


def chord_names(c, case, names) -> list[str]:
    """The key's `names` as the chord writes its notes (moves.chord_names)."""
    return moves.chord_names(pc(c[0]), c[1], pc(case["tonic"]), scale_of(case), names)


def chord_name(c, case, names) -> str:
    """The page's name of a chord: shapes.name of its root and quality, its bass after a slash, as the chord writes them."""
    names = chord_names(c, case, names)
    return shapes.name(shapes.Chord(pc(c[0]), c[1]), names) + ("" if c[2] is None else "/" + names[c[2]])


def numeral_of(c, case) -> str:
    """The page's numeral of a chord [root, quality, bass]: shapes.key_chord for a shape of the tables, else its triad's."""
    tonic, scale = pc(case["tonic"]), scale_of(case)
    if c[1] in shapes.SHAPES:
        want = shapes.key_chord(shapes.Chord(pc(c[0]), c[1]), tonic, "minor" if case["minor"] else "major").numeral
    elif c[1] == "5":
        want = schemas.word_of((between(tonic, pc(c[0])), "open"))
    else:
        inside = next((k for k in ("maj", "min", "dim", "aug") if set(moves.tones(TRIAD_Q[k])) <= set(moves.tones(c[1]))), None)
        want = (theory.numeral(pc(c[0]), TRIAD_Q[inside], tonic, scale) if inside else theory.degree(pc(c[0]), tonic, scale)) + f" ({c[1]})"
    if c[2] is None:
        return want
    # the bass on the letter the chord writes it on, III7/♯5, read on C
    on_c, root = {**case, "tonic": 0}, int(between(tonic, pc(c[0])))
    bass = chord_names([root, c[1]], on_c, key_names(on_c))[between(tonic, pc(c[2]))]
    return want + "/" + waiting.degree(waiting.place_of_name(bass) - waiting.place_of_name("C"))


def scale_of(case) -> list[PitchClass]:
    steps = modes.SCALES["minor" if case["minor"] else "major"][0]
    return [up(PitchClass(case["tonic"]), s) for s in steps]


def check_readings(cases, got) -> tuple[list[str], int]:
    bad, n = [], 0
    for case, g in zip(cases, got["cases"], strict=True):
        r, cs, tonic = g["readings"], case["chords"], PitchClass(case["tonic"])
        names = g["key"]["names"]
        where = g["line"]
        scale = scale_of(case)
        n += 1
        if sorted(g["key"]["scale"]) != sorted(scale):
            bad.append(f"{where}: the key's scale {g['key']['scale']}, not {scale}")
        mode = "minor" if case["minor"] else "major"
        for c, num in zip(cs, r["numerals"], strict=True):
            n += 1
            want = numeral_of(c, case)
            if num != want:
                bad.append(f"{where}: {c} numeral {num} where the code gives {want}")
        roots = [pc(c[0]) for c in cs]
        even = len({c[3] for c in cs}) == 1
        n += 1
        sh = loop_shape.shape([(rt, 1) for rt in roots]) if len(cs) == 4 and even else None
        want_shape = None if sh is None else {"label": loop_shape.label(sh), "roles": sh["roles"]}
        got_shape = None if r["shape"] is None else {"label": r["shape"]["label"], "roles": r["shape"]["roles"]}
        if got_shape != want_shape or (r["arrives"] != ([i for i, x in enumerate(sh["roles"]) if x == "destination"] if sh else [])):
            bad.append(f"{where}: shape {got_shape} arriving {r['arrives']} where loop_shape gives {want_shape}")
        n += 1
        heard = set().union(*(notes_of(c) for c in cs))
        if r["fits"] != list(modes.fits(heard, tonic)):
            bad.append(f"{where}: fits {r['fits']} where modes.fits gives {modes.fits(heard, tonic)}")
        n += 1
        ts = [any_triad(c) for c in cs]
        want_reading = (modes.reading([(t[0], t[1]) for t in ts], tonic, "minor" if case["minor"] else "major")
                        if sh is not None and all(t and t[1] != "aug" for t in ts) else None)
        got_reading = None if r["reading"] is None else {k: v for k, v in r["reading"].items() if k != "shape"}
        if got_reading != (None if want_reading is None else dict(want_reading)):
            bad.append(f"{where}: reading {got_reading} where modes.reading gives {want_reading}")
        n += 1
        want_pairs = loop_shape.pairings(roots) if len(cs) == 4 else None
        if r["pairings"] != want_pairs:
            bad.append(f"{where}: pairings {r['pairings']} where loop_shape gives {want_pairs}")
        n += 1
        if r["names"] != [chord_name(c, case, names) for c in cs]:
            bad.append(f"{where}: names {r['names']}")
    return bad, n


def check_suggestions(cases, got) -> tuple[list[str], int]:
    bad, n = [], 0
    for case, g in zip(cases, got["cases"], strict=True):
        cs, i, tonic = case["chords"], case["sel"], PitchClass(case["tonic"])
        c = cs[i]
        where = f"{g['line']} (chord {i + 1})"
        groups = {x["id"]: x["items"] for x in g["suggestions"]}

        def put(new, cs=cs, i=i, c=c):
            out = [list(x) for x in cs]
            out[i] = [new[0], new[1], None, c[3]]
            return out

        n += 1
        t = triad(c)
        if t is not None:
            want = [put((int(w.root), "" if w.major else "m")) for w in (triads.P(t), triads.L(t), triads.R(t))]
            want = [w for w in want if w != [list(x) for x in cs]]
            if [x["chords"] for x in groups.get("flips", [])] != want or any(x["sel"] != i for x in groups.get("flips", [])):
                bad.append(f"{where}: flips {[x['label'] for x in groups.get('flips', [])]} where triads gives {want}")
        elif "flips" in groups:
            bad.append(f"{where}: flips offered for a chord that is not a major or minor triad")
        n += 1
        added = [up(tonic, modes.LEADING_TONE)] if case["minor"] else []
        quality = {"maj": "", "min": "m", "dim": "dim", "aug": "aug"}
        want = [put((int(r), quality[k])) for r, k in modes.key_triads(tonic, scale_of(case), added)
                if not (int(r) == c[0] and quality[k] == c[1] and c[2] is None)]
        if [x["chords"] for x in groups["key"]] != want:
            bad.append(f"{where}: the key's chords {[x['label'] for x in groups['key']]} where modes.key_triads gives {want}")
        n += 1
        if len(cs) == 4:
            roots = [pc(x[0]) for x in cs]
            orders = [o for o in loop_shape.reorderings(list(range(4))) if o != [0, 1, 2, 3]]
            want = [[list(cs[j]) for j in o] for o in orders]
            even = len({x[3] for x in cs}) == 1
            labels = [loop_shape.label(loop_shape.shape([(roots[j], 1) for j in o])) if even else "" for o in orders]
            got_o = groups.get("orders", [])
            if ([x["chords"] for x in got_o] != want or [x["sel"] for x in got_o] != [o.index(i) for o in orders]
                    or [x["words"] if x["words"] != "no shape read" else "" for x in got_o] != labels):
                bad.append(f"{where}: other orders {[(x['label'], x['words']) for x in got_o]} where loop_shape gives {want} {labels}")
        elif "orders" in groups:
            bad.append(f"{where}: other orders offered for {len(cs)} chords")
        n += 1
        home = up(tonic, -moves.MINOR_HOME) if case["minor"] else tonic
        chart = [moves.Chord(between(home, pc(x[0])), x[1], None if x[2] is None else between(home, pc(x[2]))) for x in cs]
        want = []
        for o in variations.options(chart, case["minor"], True):
            if o.at != i:
                continue
            v = variations.apply(chart, o)
            if len(v.chart) > MAX:
                continue
            fam = variations.BY_ID[o.rule].family
            g_n = len(o.gives)
            bars = ([x[3] for x in cs[:o.at]] + [1] * g_n + [x[3] for x in cs[o.at:]] if fam == "adding"
                    else [x[3] for x in cs[:o.at]] + [c[3]] * g_n + [x[3] for x in cs[o.at + 1:]] if fam == "replacing"
                    else [x[3] for x in cs[o.at:] + cs[:o.at]])
            want.append(([[int(up(home, m.root)), m.quality, None if m.bass is None else int(up(home, m.bass)), b]
                          for m, b in zip(v.chart, bars, strict=True)],
                         {"adding": o.at + g_n, "replacing": o.at, "rotating": 0}[fam]))
        got_s = [(x["chords"], x["sel"]) for x in groups["steps"]]
        if got_s != want:
            bad.append(f"{where}: steps {[x['label'] for x in groups['steps']]} where variations.options gives "
                       f"{len(want)}: {[w[0] for w in want][:3]}")
    return bad, n


def check_waits(cases, got) -> tuple[list[str], int]:
    """What waits, on each loop, on 12, 19 and 31 notes, without and with the pop steps, against hearsight/waiting.py."""
    bad, n = [], 0
    w = waiting
    for case, g in zip(cases, got["cases"], strict=True):
        where = f"{g['line']} (chord {case['sel'] + 1})"
        names, cs = g["names"], case["chords"]
        key = w.Key(w.place_of_name(names[case["tonic"]]), "minor" if case["minor"] else "major")
        wcs = [w.chord_of(chord_names(c, case, names)[c[0]], [int(t) for t in moves.tones(c[1])]) for c in cs]
        as_list = lambda c: None if c is None else {"place": c.place, "family": c.family, "seventh": c.seventh}  # noqa: E731
        n += 2
        if g["waitKey"] != {"tonic": key.tonic, "mode": key.mode}:
            bad.append(f"{where}: the key {g['waitKey']}, expected {key}")
        if g["waitChords"] != [as_list(c) for c in wcs]:
            bad.append(f"{where}: the chords read {g['waitChords']}, expected {[as_list(c) for c in wcs]}")
        # the chords not read are left out, the rest read as a loop of their own
        at = [i for i, c in enumerate(wcs) if c is not None]
        wcs = [wcs[i] for i in at]
        before = sum(i <= case["sel"] for i in at) - 1   # the chord read last, up to the one chosen
        for ci, size in enumerate(w.CLOCKS):
            cl = w.CLOCKS[size]
            for pi, pop in enumerate((False, True)):
                got_w, n = g["waits"][ci][pi], n + 1
                here = f"{where} on {size} notes{' with pop' if pop else ''}"
                if got_w["at"] != at or len(got_w["unread"]) != len(cs) - len(at):
                    bad.append(f"{here}: chords {got_w['at']} read and {got_w['unread']} not, expected {at}")
                    continue
                if len(wcs) < 2:
                    if "steps" in got_w:
                        bad.append(f"{here}: a ring of fewer than two chords read")
                    continue
                home, score = w.home(wcs, cl, pop, key.tonic)
                piles = w.pile(wcs, key, cl, pop)
                ring = w.ring(wcs, key, cl, pop)
                kind = lambda why, nxt, k: ("on" if not why else "holds" if why == "prolongs"  # noqa: E731
                                            else "cadence" if why in w.CADENTIAL and w.is_tonic(nxt, k, cl) else "settles")
                nx = w.next_chords(piles[before], key, cl, pop) if before >= 0 else {k: [] for k in ("resolve", "prolong", "tension", "home")}
                back = lambda c: [cl_note12(c.place), w.QUALITY[(c.family, c.seventh)]]  # noqa: E731
                climbs = lambda y, x: climb_words(w.climb(y, x, key, cl), key)  # noqa: E731
                because = lambda k, chs: {"pull": climbs(*[wcs[before], *chs][-2:])  # noqa: E731
                                          or phrase_words(case, names, *[cs[at[before]], *([*back(c), None] for c in chs)][-2:])} if k in ("resolve", "tension") else {}  # noqa: E731
                want = {
                    "home": {"tonic": home.tonic, "mode": home.mode}, "score": score,
                    "steps": [{"why": r, "kind": kind(r, wcs[(i + 1) % len(wcs)], key),
                               "climb": climbs(wcs[i], wcs[(i + 1) % len(wcs)])} for i, r in enumerate(ring)],
                    "homeSteps": [{"why": r, "kind": kind(r, wcs[(i + 1) % len(wcs)], home)}
                                  for i, r in enumerate(w.ring(wcs, home, cl, pop))],
                    "piles": [{"chords": [w.name(c.place) + w.QUALITY[(c.family, c.seventh)] for c in p],
                               "numerals": [numeral_of([*back(c), None], case) for c in p], "waits": w.waiting(p, key, cl)}
                              for p in piles],
                    "ending": w.ending(wcs[-2] if len(wcs) > 1 else wcs[0], wcs[-1], key, cl),
                    "next": {k: [{"chords": [back(c) for c in chs], "why": why, "waits": m, **because(k, chs)} for chs, why, m in its] for k, its in nx.items()},
                }
                for field, value in want.items():
                    if got_w.get(field) != value:
                        bad.append(f"{here}: {field} {got_w.get(field)}, expected {value}")
                        break
    return bad, n


def chart_of(case) -> tuple[PitchClass, list[moves.Chord]]:
    """The loop as the variations write it: the major home, and the chords up from it."""
    home = up(PitchClass(case["tonic"]), -moves.MINOR_HOME) if case["minor"] else PitchClass(case["tonic"])
    return home, [moves.Chord(between(home, pc(x[0])), x[1], None if x[2] is None else between(home, pc(x[2]))) for x in case["chords"]]


def in_key(home: PitchClass, c: moves.Chord) -> list:
    return [int(up(home, c.root)), c.quality, None if c.bass is None else int(up(home, c.bass))]


def shaped(c) -> shapes.Chord | None:
    return shapes.Chord(pc(c[0]), c[1]) if c[1] in shapes.SHAPES else None


def tones_of(c) -> list[PitchClass]:
    return [up(pc(c[0]), i) for i in moves.tones(c[1])]


def guides_of(c) -> list[PitchClass]:
    s = shaped(c)
    return shapes.guide_tones(s) if s else tones_of(c)


def check_inside(cases, got) -> tuple[list[str], int]:
    """The guide-tone line, what it plays, and the notes the key adds to the chosen chord."""
    bad, n = [], 0
    for case, g in zip(cases, got["cases"], strict=True):
        cs, names, where = case["chords"], g["names"], f"{g['line']} (chord {case['sel'] + 1})"
        guides = [guides_of(c) for c in cs]
        n += 3
        for i, x in enumerate(g["line2"]):
            after = guides[(i + 1) % len(cs)]
            own, then = (chord_names(x_, case, names) for x_ in (cs[i], cs[(i + 1) % len(cs)]))
            want = [(own[a], then[b]) for a, b, *_ in triads.voices(guides[i], after)]
            if x["numeral"] != numeral_of(cs[i], case) or [f"{a} ({b})" for a, b in zip(x["guides"], x["degrees"], strict=True)] != \
                    [with_degree(own[p], names[case["tonic"]]) for p in guides[i]] or [(v["from"], v["to"]) for v in x["voices"]] != want:
                bad.append(f"{where}: guide tones {x}, expected {guides[i]} and {want}")
                break
        for c, gs, midis in zip(cs, guides, g["guideMidis"], strict=True):
            if (midis[0] % 12 != c[0] or {m % 12 for m in midis[1:]} != {int(p) for p in gs} or midis[0] >= min(midis[1:])):
                bad.append(f"{where}: {c[:2]} plays {midis} for its root under {gs}")
                break
        c = cs[case["sel"]]
        s = shaped(c)
        ts = (shapes.key_tensions(s, pc(case["tonic"]), modes.MINOR if case["minor"] else modes.MAJOR) if s else None) or []
        want = [(t.name, int(t.note), t.avoid) for t in sorted(ts, key=lambda t: t.avoid)]
        if [(x["name"], x["note"], x["avoid"]) for x in g["colours"]] != want:
            bad.append(f"{where}: notes to add {g['colours']}, expected {want}")
        for x in g["colours"]:
            whole = {*tones_of(c), pc(x["note"])}
            if x["chord"] and (x["chord"][0] != c[0] or set(tones_of(x["chord"])) != whole or x["chord"][2:] != c[2:]):
                bad.append(f"{where}: with {x['name']} it is said to be {x['chord']}")
            if x["played"][:-1] != g["plain"] or x["played"][-1] % 12 != x["note"] or x["played"][-1] <= max(g["plain"]):
                bad.append(f"{where}: with {x['name']} on top it plays {x['played']} over {g['plain']}")
    return bad, n


def shade(case, c) -> int | None:
    """How far a chord is borrowed: 0 for one in the key (a minor key's raised seventh too)."""
    tonic, notes = pc(case["tonic"]), notes_of(c)
    own = {*scale_of(case), *([up(tonic, modes.LEADING_TONE)] if case["minor"] else [])}
    return 0 if notes <= own else modes.borrowing_notes(notes, tonic, modes.MINOR if case["minor"] else modes.MAJOR)


def climb_words(c: waiting.Climb | None, key: waiting.Key) -> dict | None:
    """What the page says of a dominant's step (waiting.climb): the note that climbs, the root it climbs to, their degrees, the words."""
    if c is None:
        return None
    note, root = waiting.name(c.note), waiting.name(c.root)
    below, on = waiting.degree(c.note - key.tonic), waiting.degree(c.root - key.tonic)
    return {"from": note, "to": root, "degrees": [below, on], "home": c.home, "outside": c.outside,
            "words": f"{note} ({below}){', outside the key,' if c.outside else ''} climbs a half step to {root} ({on}){', home' if c.home else ''}"}


def phrase_words(case, names, a, b) -> dict | None:
    """What a row says of a step of a phrase in a major key (schemas.phrase_step), each chord with its numeral."""
    up_from = lambda c: moves.Chord(between(pc(case["tonic"]), pc(c[0])), c[1])  # noqa: E731
    step = None if case["minor"] else schemas.phrase_step(up_from(a), up_from(b))
    said = [f"{chord_name(c, case, names)} ({numeral_of(c, case)})" for c in (a, b)]
    return step and {"phrase": step, "words": "{} leaves home behind, {} prepares the way back".format(*said) if step == "away"
                     else "{} prepares the way back, {} pulls home".format(*said)}


def pull_words(case, names, a, b, x: moves.Chord) -> dict | None:
    """What a row of Where songs go next says from the chosen chord `a` to `b` (`x`, up from the major home): the
    dominant that comes home, a borrowed one (schemas.borrowed_pull), or a step of a phrase; a sus or augmented chord nothing."""
    key = waiting.Key(waiting.place_of_name(names[case["tonic"]]), "minor" if case["minor"] else "major")
    y, z = (waiting.chord_of(chord_names(c, case, names)[c[0]], [int(t) for t in moves.tones(c[1])]) for c in (a, b))
    climb = y and z and waiting.climb(y, z, key, waiting.CLOCKS[12])
    own = chart_of(case)[1][case["sel"]]
    if climb and (climb.home or schemas.borrowed_pull(own, x)):
        return climb_words(climb, key)
    return phrase_words(case, names, a, b)


def check_tries(cases, got) -> tuple[list[str], int]:
    """What to try, by intention: the ladder, and every suggestion under the one it belongs to."""
    bad, n = [], 1
    # no stock progression listed twice, a loop begun on another of its chords being the same one (it would count double)
    turned = []
    for x in schemas.SCHEMAS:
        cs = [(int(r), schemas.third_family(q)) for r, q in x.chords]
        turned.append((x.minor, x.loop, min(cs[k:] + cs[:k] for k in range(len(cs))) if x.loop else cs))
    if any(x in turned[:k] for k, x in enumerate(turned)):
        bad.append(f"a stock progression twice: {[schemas.SCHEMAS[k].name for k, x in enumerate(turned) if x in turned[:k]]}")
    for case, g in zip(cases, got["cases"], strict=True):
        cs, i, where = case["chords"], case["sel"], f"{g['line']} (chord {case['sel'] + 1})"
        home, chart = chart_of(case)
        n += 4
        # the ladder: variations.ladder's rungs, and the time each chord gets
        rungs = variations.ladder(chart, case["minor"], True)
        want = [(r.id, [in_key(home, c) for c in r.chart]) for r in rungs[1:] if r.changed and len(r.chart) <= MAX]
        if [(r["id"], [c[:3] for c in r["chords"]]) for r in g["ladder"]] != want:
            bad.append(f"{where}: the ladder {[r['id'] for r in g['ladder']]}, expected {want}")
        added = set(next(r for r in rungs if r.id == "ii-v").changed)
        for r in g["ladder"]:
            bars = [c[3] for c in r["chords"]]
            if len(bars) == len(cs) and (not added or r["id"] == "sevenths"):
                ok = bars == [c[3] for c in cs]
            else:   # each chord of the loop with the two-five after it: twice its time, or its own and half a bar each
                slots, at = [], -1
                for k, b in enumerate(bars):
                    if k in added:
                        slots[at].append(b)
                    else:
                        slots.append([b])
                        at += 1
                twice = min(bars) >= 0.5 and all(sum(x) == 2 * c[3] for x, c in zip(slots, cs, strict=True))
                kept = all(x[0] == c[3] and set(x[1:]) <= {0.5} for x, c in zip(slots, cs, strict=True))
                ok = set(bars) <= set(LENGTHS) and (twice or kept)
            if not ok:
                bad.append(f"{where}: the rung {r['id']} has the lengths {bars}")
        # every change once, none the loop itself, the part heard inside it
        items = [(t["id"], x) for t in g["tries"] if t["id"] != "songs" for x in t["items"]]
        made = [json.dumps(x["chords"]) for _, x in items]
        if len(set(made)) != len(made) or json.dumps(cs) in made or any(
                len(x["chords"]) > MAX or not 0 <= x["from"] < x["to"] <= len(x["chords"]) or not 0 <= x["sel"] < len(x["chords"]) for _, x in items):
            bad.append(f"{where}: a change given twice, equal to the loop, or heard past its end")
        # where songs go next: the stock progressions' chords after the ones up to it, less the one the loop goes to (its first chord after its last)
        goes = cs[(i + 1) % len(cs)]
        played = [c for k, c in enumerate(cs[:i + 1])
                  if not k or (c[0], schemas.third_family(c[1])) != (cs[k - 1][0], schemas.third_family(cs[k - 1][1]))]
        for style, made_ in zip(("", *schemas.STYLES), g["styled"], strict=True):
            n += 1
            want, there, reason = [], None, None
            for x in schemas.next_chords(chart[:i + 1], case["minor"], style or None):
                c = in_key(home, x.chord)
                if goes[0] == c[0] and schemas.third_family(goes[1]) == schemas.third_family(c[1]):
                    there, reason = chord_name(goes, case, g["names"]), pull_words(case, g["names"], cs[i], c, x.chord)
                elif len(cs) < MAX:
                    want.append(([*cs[:i + 1], [*c, 1], *cs[i + 1:]], i + 1, chord_name(c, case, g["names"]), [schemas.SCHEMAS[k].name for k in x.schemas],
                                 [x.songs, x.among, [chord_name(p, case, g["names"]) for p in played[-x.after:]] if x.after else [],
                                  " ".join(numeral_of(p, case) for p in played[-x.after:]) if x.after else ""], numeral_of(c, case), pull_words(case, g["names"], cs[i], c, x.chord)))
            if [(x["chords"], x["sel"], x["label"], x["schemas"], x["counted"], x["numerals"], x["pull"]) for x in made_["items"]] != want or \
                    (made_["there"], made_["pull"]) != (there, reason):
                bad.append(f"{where}: the songs of style '{style}' go on to {[x['label'] for x in made_['items']]} (already there: {made_['there']}), expected {[w[2] for w in want]} ({there})")
        # a chord in place of the chosen one: under darker, brighter, swap or surprise by how far it is borrowed
        old = shade(case, cs[i]) or 0
        beside = [cs[i - 1][:3], cs[(i + 1) % len(cs)][:3]]
        for tid, x in items:
            if tid not in ("darker", "brighter", "swap", "surprise"):
                continue
            new = shade(case, x["chords"][i])
            group = "surprise" if new is None else "darker" if new < old else "brighter" if new > old else "swap"
            if tid != group or x["chords"][i][:3] in beside:
                bad.append(f"{where}: {x['label']} ({new} against {old}) under {tid}, expected {group}")
        # held on in another colour: both chords named, no note from outside the key but the chosen chord's own; no label twice
        rows = next((t["items"] for t in g["tries"] if t["id"] == "colour"), [])
        if len({x["label"] for x in rows}) != len(rows):
            bad.append(f"{where}: a colour listed twice, {[x['label'] for x in rows]}")
        for x in rows:
            if x.get("waits") is not None:
                new, allowed = x["chords"][i + 1], {*scale_of(case), *notes_of(cs[i]), *([up(pc(case["tonic"]), 11)] if case["minor"] else [])}
                if x["label"] != f"{chord_name(cs[i], case, g['names'])} {chord_name(new, case, g['names'])}" or not set(notes_of(new)) <= allowed or new[:3] == goes[:3]:
                    bad.append(f"{where}: {x['label']} held on, {new} after it")
        # none of the suggestions is lost
        lost = [x["label"] for sg in g["suggestions"] for x in sg["items"]
                if json.dumps(x["chords"]) not in made and x["chords"] != cs and not (len(x["chords"]) == len(cs) and x["chords"][i][:3] in beside)]
        if lost:
            bad.append(f"{where}: {lost} suggested and under no intention")
        w = g["waits"][0][0].get("next")
        for kind, tid in (("resolve", "home"), ("tension", "moving")) if w else ():
            for it in w[kind]:
                after = [c[:2] for c in cs[:i + 1]] + it["chords"] + [c[:2] for c in cs[i + 1:]]
                rows = [x for _, x in items if [c[:2] for c in x["chords"]] == after]
                if any(x.get("waits") is not None and x.get("pull") != it["pull"] for x in rows):
                    bad.append(f"{where}: {it['chords']} after it ({kind}) says {[x.get('pull') for x in rows]}, expected {it['pull']}")
                twice = it["chords"] == [goes[:2]] and goes[2] is None   # the chord the loop goes to already
                if twice and any(x.get("waits") is not None for x in rows):
                    bad.append(f"{where}: {it['chords']} after it ({kind}) only plays the next chord twice")
                if len(after) <= MAX and not rows and not twice:
                    bad.append(f"{where}: {it['chords']} after it ({kind}) is under no intention, {tid} expected")
    return bad, n


def check_colours(cases, got) -> tuple[list[str], int]:
    """Colour your loop: the minor iv after a major key's IV (both on the way back when a loop from I has no IV), then
    the applied V7 of each chord of the key that a note from outside the key climbs to, each once, one bar, at its first place."""
    bad = []
    for case, g in zip(cases, got["cases"], strict=True):
        cs, tonic, minor, names = case["chords"], pc(case["tonic"]), case["minor"], g["names"]
        key, clock = waiting.Key(waiting.place_of_name(names[case["tonic"]]), "minor" if minor else "major"), waiting.CLOCKS[12]
        read = lambda c: waiting.chord_of(chord_names(c, case, names)[c[0]], [int(t) for t in moves.tones(c[1])])  # noqa: B023, E731
        climbs = lambda y, x: read(y) and read(x) and waiting.climb(read(y), read(x), key, clock)  # noqa: B023, E731
        said = lambda place: f"{waiting.name(key.tonic + place)} ({waiting.degree(place)})"  # noqa: B023, E731
        family = lambda c: schemas.third_family(c[1])  # noqa: E731
        want: list = []

        def put(kind, at, added, near, home, words):
            label = " ".join(chord_name(c, case, names) for c in added)  # noqa: B023
            if len(cs) + len(added) <= MAX and label not in [w["label"] for w in want]:  # noqa: B023
                want.append({"id": kind, "label": label, "numerals": " ".join(numeral_of(c, case) for c in added),  # noqa: B023
                             "near": f"{chord_name(near, case, names)} ({numeral_of(near, case)})", "home": home, "words": words,  # noqa: B023
                             "chords": [*cs[:at], *added, *cs[at:]], "sel": at + len(added) - 1})  # noqa: B023
        four = int(up(tonic, 5))
        if not minor:
            at = next((i for i, c in enumerate(cs) if c[0] == four and family(c) == "maj"
                       and not ((d := cs[(i + 1) % len(cs)])[0] == four and family(d) == "min")), None)
            after = cs[0] if at is None else cs[(at + 1) % len(cs)]
            words = f"{said(3)} falls a half step to {said(-4)}" + (f", then to {said(1)}" if up(tonic, 7) in notes_of(after) else "")
            if at is not None:
                put("iv", at + 1, [[four, "m", None, 1]], cs[at], False, words)
            elif cs[0][0] == int(tonic) and family(cs[0]) == "maj" and four not in [c[0] for c in cs]:
                put("iv", len(cs), [[four, "", None, 1], [four, "m", None, 1]], cs[0], True, words)
        home, chart = chart_of(case)
        for o in variations.options(chart, minor, True):
            if o.rule == "applied-v7":
                added, x = [*in_key(home, o.gives[0]), 1], cs[o.at]
                kind = next((k for k in ("maj", "min", "dim", "aug") if set(moves.tones(TRIAD_Q[k])) <= set(moves.tones(x[1]))), None)
                own = kind is not None and shade(case, [x[0], TRIAD_Q[kind], None]) == 0
                if own and (c := climbs(added, x)) and c.outside and not climbs(cs[o.at - 1], x):
                    put("dominant", o.at or len(cs), [added], x, o.at == 0, climb_words(c, key)["words"])
        if g["colourLoop"] != want:
            bad.append(f"{g['line']}: colours {g['colourLoop']}, expected {want}")
        start = [] if minor else [[int(up(tonic, d)), q, None, 1] for d, q in ((0, ""), (9, "m"), (2, "m"), (7, ""))]
        if g["startLoop"] != start:
            bad.append(f"{g['line']}: the loop to start from {g['startLoop']}")
    return bad, 2 * len(cases)


def check_joins(cases, got) -> tuple[list[str], int]:
    """How a section leads to the next: the notes the keys share, darker or brighter on one home note (the centre of
    gravity of the notes on the line of fifths, a place or more away), the same degrees, the chords both play, the join."""
    bad = []

    def triads_of(case) -> list[tuple[int, str]]:
        kinds = [next((k for k in ("maj", "min", "dim", "aug") if set(moves.tones(TRIAD_Q[k])) <= set(moves.tones(c[1]))), None) for c in case["chords"]]
        return list(dict.fromkeys((int(pc(c[0])), k) for c, k in zip(case["chords"], kinds, strict=True) if k))

    def centre(case):
        notes = {n for c in case["chords"] for n in notes_of(c)}
        return modes.line_centre(modes.line_place([int(between(pc(case["tonic"]), n)) for n in notes]))
    for i, (a, pair) in enumerate(zip(cases, got["joined"], strict=True)):
        nxt = cases[(i + 1) % len(cases)]
        for b, g in zip((nxt, {**nxt, "tonic": a["tonic"]}), pair, strict=True):
            key = g["names"]
            both = lambda c: {"name": chord_name(c, b, key), "here": numeral_of(c, a), "there": numeral_of(c, b)}  # noqa: B023, E731
            home, far = a["tonic"] == b["tonic"], centre(b) - centre(a)
            na, nb = ([numeral_of(c, x) for c in x["chords"]] for x in (a, b))
            last, first = a["chords"][-1], b["chords"][0]
            wk = waiting.Key(waiting.place_of_name(key[b["tonic"]]), "minor" if b["minor"] else "major")
            y, x = (waiting.chord_of(chord_names(c, b, key)[c[0]], [int(t) for t in moves.tones(c[1])]) for c in (last, first))
            want = {"steps": int(between(pc(a["tonic"]), pc(b["tonic"]))),
                    "notes": modes.shared_notes(pc(a["tonic"]), a["minor"], pc(b["tonic"]), b["minor"]),
                    "lean": None if not home else "brighter" if far >= 1 else "darker" if far <= -1 else "level",
                    "degrees": na if not home and any(nb[k:k + len(na)] == na for k in range(len(nb))) else None,
                    "shared": [both([r, TRIAD_Q[k], None]) for r, k in triads_of(a) if (r, k) in triads_of(b)],
                    "last": both(last), "first": both(first),
                    "pull": climb_words(y and x and waiting.climb(y, x, wk, waiting.CLOCKS[12]), wk) or phrase_words(b, key, last, first)}
            bad += [f"{a['tonic']} {a['chords']} then {b['tonic']} {b['chords']}: {k} {g[k]}, expected {want[k]}" for k in want if g[k] != want[k]][:1]
    return bad, 2 * len(cases)


def check_sections(cases, got) -> tuple[list[str], int]:
    """The loops offered for another section, and the twelve-bar forms."""
    bad, n = [], 0
    loops = {name: [(d, q) for d, q in chords] for name, chords in modes.MIXTURE_LOOPS}
    for case, g in zip(cases, got["cases"], strict=True):
        tonic, minor, where, n = pc(case["tonic"]), case["minor"], g["line"], n + 7
        own = [c[:2] for c in case["chords"]]
        want = []
        for name, verse, chorus in modes.SECTION_PAIRS:
            made = [[int(up(tonic, d)), q] for d, q in loops[chorus]]
            if (loops[verse][0][1] == "m") == minor and made != own:
                want.append((name, int(tonic), loops[chorus][0][1] == "m", made))
        pairs = [(x["pair"], x["tonic"], x["minor"], [c[:2] for c in x["chords"]]) for x in g["sections"] if x["id"] == "pair"]
        if pairs != want:
            bad.append(f"{where}: pairs {pairs}, expected {want}")
        # the lift: every chord the same steps up, so its numeral in the new key is the old one; the new V before it
        lifts = [x for x in g["sections"] if x["id"] == "lift" and "straight" not in x]
        for x, step in zip(lifts, (1, 2), strict=True):
            lifted = [[int(up(pc(c[0]), step)), c[1], None if c[2] is None else int(up(pc(c[2]), step)), c[3]] for c in case["chords"]]
            home = up(tonic, step)
            five, there = up(home, 7), {**case, "tonic": int(home)}
            lead = len(lifted) < MAX and lifted[0][0] != int(five)
            want_way = (theory.numeral(five, TRIAD_Q["maj"], tonic), "V") if lead else (None, None)
            if (x["up"], x["tonic"], x["minor"], x["chords"], (x.get("here"), x.get("there"))) != \
                    (step, int(home), minor, [*([[int(five), "", None, 1]] if lead else []), *lifted], want_way) \
                    or [numeral_of(c, there) for c in lifted] != g["readings"]["numerals"]:
                bad.append(f"{where}: the lift {x}, expected {lifted} after {want_way}")
            # the whole step a second time with no V, unless the first has none; what leads there is the loop's last chord
            straight = [[y["up"], y["tonic"], y["minor"], y["chords"], y["straight"]["here"], y["straight"]["there"]]
                        for y in g["sections"] if y["id"] == "lift" and "straight" in y and y["up"] == step]
            ends = case["chords"][-1]
            if straight != ([[step, int(home), minor, lifted, numeral_of(ends, case), numeral_of(ends, there)]] if lead and step == 2 else []):
                bad.append(f"{where}: the lift straight there {straight}, expected {lifted}")
        # away and back: the loop a fourth or a fifth up, between the two home chords, each left out where a loop ends on it
        aways = {x["up"]: x for x in g["sections"] if x["id"] == "away"}
        for step in (5, 7):
            home, q = up(tonic, step), "m" if minor else ""
            mine = [[int(pc(c[0])), c[1], c[2], c[3]] for c in case["chords"]]
            lifted = [[int(up(pc(c[0]), step)), c[1], None if c[2] is None else int(up(pc(c[2]), step)), c[3]] for c in mine]
            first = [] if mine[-1][0] == int(tonic) else [[int(tonic), q, None, 1]]
            last = [] if lifted[-1][0] == int(home) else [[int(home), q, None, 1]]
            made = [*first, *lifted, *last]
            if len(made) > MAX:
                if step in aways:
                    bad.append(f"{where}: a section away of {len(made)} chords")
                continue
            x = aways.get(step)
            lead, back = (first or mine)[-1], made[-1]
            both = [[numeral_of(c, case), numeral_of(c, {**case, "tonic": int(home)})] for c in (lead, back)]
            if x is None or (x["tonic"], x["minor"], x["chords"]) != (int(home), minor, made) \
                    or [[x[k]["here"], x[k]["there"]] for k in ("lead", "back")] != both:
                bad.append(f"{where}: away and back {x}, expected {made}, {both}")
        keys = [x for x in g["sections"] if x["id"] == "key"]
        for x, (move, mode) in zip(keys, ((0, not minor), (1, minor), (-1, minor)), strict=True):
            t, kind = pc(x["tonic"]), {"": "maj", "m": "min", "dim": "dim"}
            pivot, dominant, last = x["chords"]
            if (x["minor"] != mode or modes.key_move(tonic, minor, t, mode) != move
                    or (pivot[0], kind[pivot[1]]) not in [(int(r), k) for r, k in modes.shared_chords(tonic, minor, t, mode)]
                    or pivot[0] in (int(t), dominant[0]) or dominant[:2] != [int(up(t, 7)), ""] or last != [int(t), "m" if mode else "", None, 2]):
                bad.append(f"{where}: the way into another key {x}")
        for f, x in zip(shapes.BLUES_FORMS, g["forms"], strict=True):
            bars = shapes.blues_bars(f, tonic)
            if x["name"] != f.name or x["chords"] != [[int(c.root), c.shape, None, 1 / len(bar)] for bar in bars for c in bar]:
                bad.append(f"{where}: the form {x}")
    return bad, n


def cl_note12(place: int) -> int:
    """A place as the pitch class of 12 notes (waiting.CLOCKS[12])."""
    return waiting.CLOCKS[12].note(place)


def check_text(cases, got) -> tuple[list[str], int]:
    bad, n = [], 0
    for case, g in zip(cases, got["cases"], strict=True):
        n += 1
        back = g["back"]
        want = [[c[0], c[1], c[2], c[3]] for c in case["chords"]]
        mine = [[c["root"], c["q"], c["bass"], c["bars"]] for c in back["chords"]]
        if back["unread"] or back["key"] != {"tonic": case["tonic"], "minor": case["minor"]} or mine != want:
            bad.append(f"'{g['line']}' read back as {back}")
    expected = {
        "C Am F G": (None, [[0, "", None, 1], [9, "m", None, 1], [5, "", None, 1], [7, "", None, 1]], []),
        "Cmaj7, G7/B | Fsus4 -> Am": (None, [[0, "maj7", None, 1], [7, "7", 11, 1], [5, "sus4", None, 1], [9, "m", None, 1]], []),
        "A minor: Am*2 F G*1/2": ({"tonic": 9, "minor": True}, [[9, "m", None, 2], [5, "", None, 1], [7, "", None, 0.5]], []),
        "a minor: Am F": ({"tonic": 9, "minor": True}, [[9, "m", None, 1], [5, "", None, 1]], []),
        "C Xyz H7 G": (None, [[0, "", None, 1], [7, "", None, 1]], ["Xyz", "H7"]),
        "C*5 G*1/2*2": (None, [], ["C*5", "G*1/2*2"]),
        "Q major: C G": (None, [[0, "", None, 1], [7, "", None, 1]], ["Q major:"]),
        "F♯m7♭5 B♭sus4 Bbm7b5 C6/9": (None, [[6, "m7♭5", None, 1], [10, "sus4", None, 1], [10, "m7♭5", None, 1],
                                            [0, "6/9", None, 1]], []),
        "D♭ major: D♭ B♭m": ({"tonic": 1, "minor": False}, [[1, "", None, 1], [10, "m", None, 1]], []),
        "": (None, [], []),
    }
    for text, g in zip(TEXTS, got["texts"], strict=True):
        n += 1
        mine = (g["key"], [[c["root"], c["q"], c["bass"], c["bars"]] for c in g["chords"]], g["unread"])
        if mine != expected[text]:
            bad.append(f"'{text}' read as {mine}, expected {expected[text]}")
    n += 1
    start, start_in = got["start"], got["startIn"]
    if ((start["tonic"], start["minor"], [c[:2] for c in start["chords"]]) != (0, False, [[0, ""], [9, "m"], [5, ""], [7, ""]])
            or (start_in["tonic"], start_in["minor"], start_in["chords"]) != (9, True, start["chords"])):
        bad.append(f"the start {start} (in A minor {start_in}), not the made-up C Am F G in the bar's key")
    return bad, n


def check_edits(got) -> tuple[list[str], int]:
    e = got["edits"]
    start = e["untouched"]
    c = lambda r, q, b=None, bars=1: [r, q, b, bars]  # noqa: E731
    C, Am, F, G, Em, Dm7 = c(0, ""), c(9, "m"), c(5, ""), c(7, ""), c(4, "m"), c(2, "m7")
    want = {
        "select": [[C, Am, F, G], 2], "selectOut": None,
        "bars": [[C, c(9, "m", None, 2), F, G], 0], "barsSame": None, "barsBad": None,
        "left": [[C, F, Am, G], 1], "right": None, "firstLeft": None,
        "remove": [[C, Am, F], 2], "removeTwo": [[Am], 0], "removeLast": [[], 0], "removeNone": None, "clear": [[], 0],
        "insert": [[C, Dm7, Am, F, G], 1], "insertFull": None, "full": MAX,
        "replace": [[C, c(4, "m", None, 2), F, G], 1], "replaceSame": None,
        "one": [[C], 0], "noChord": None, "over": None, "untouched": [C, Am, F, G],
    }
    del Em
    bad = [f"edit {k}: {e[k]} where {w} is expected" for k, w in want.items() if e[k] != w]
    if start != [C, Am, F, G]:
        bad.append("an edit changed the state it was given")
    return bad, len(want)


def check_none(got: dict) -> tuple[list[str], int]:
    bad, n, named = [], 0, {x.name: x for x in schemas.SCHEMAS}
    passing = next(x for x in shapes.PROGRESSIONS if x.name == "I ♯i°7 ii7")
    triads_of = {"maj": "", "min": "m", "dim": "dim"}
    for e in got["none"]:
        tonic, minor = pc(e["tonic"]), e["minor"]
        added = [up(tonic, modes.LEADING_TONE)] if minor else []
        scale = scale_of(e)
        own = [[int(r), triads_of[k], None, 1] for r, k in modes.key_triads(tonic, scale, added)]
        # each triad outside the key, and how many stock progressions on such a home play it
        outside: Counter[tuple[int, str]] = Counter()
        for x in (x for x in schemas.SCHEMAS if x.minor == minor):
            for d, q in {(d, triads_of[schemas.third_family(q)]) for d, q in x.chords}:
                if not {up(up(tonic, d), t) for t in moves.tones(q)} <= {*scale, *added}:
                    outside[int(up(tonic, d)), q] += 1
        counts = [outside[c[0], c[1]] for c in e["others"]]
        # in major the last one is Jazz's passing diminished seventh, a V7 after it
        last = [] if minor else e["examples"][-1:]
        examples = [(named[x["name"]], x["chords"], x["home"]) for x in e["examples"][:len(e["examples"]) - len(last)]]
        checks = {
            "no chord left, drawn or heard": [e[k] for k in ("chords", "sel", "again", "path", "drawn", "near")] == [[], 0, None, [], [], []],
            "kept and read back": e["kept"] == {"tonic": e["tonic"], "minor": minor, "tempo": got["start"]["tempo"], "chords": []},
            "the key's chords": e["own"] == own,
            "the chords outside": sorted((c[0], c[1]) for c in e["others"]) == sorted(outside),
            "the most played first": counts == sorted(counts, reverse=True),
            "the passing diminished": [(x["chords"], x["home"]) for x in last]
                == ([] if minor else [([[int(up(tonic, d)), q, None, 1] for d, q in (*passing.chords, (7, "7"))], 0)]),
            "six loops, of this home": len({x.name for x, _, _ in examples}) + len(last) == 6 and all(x.loop and x.minor == minor for x, _, _ in examples),
            "their chords": all(cs == [[int(up(tonic, d)), q, None, 1] for d, q in x.chords] for x, cs, _ in examples),
            "where home comes": [h for _, _, h in examples] == [next((i for i, (d, _) in enumerate(x.chords) if not d), -1) for x, _, _ in examples],
            "a loop that begins away from home": any(h for _, _, h in examples),
        }
        for c, (offers, there) in zip(own, e["next"], strict=True):
            home, chart = chart_of({"tonic": tonic, "minor": minor, "chords": [c]})
            want = [[c, [*in_key(home, x.chord), 1]] for x in schemas.next_chords(chart, minor, None)]
            checks[f"after {c[:2]} alone"] = offers == want and there is None
        n += len(checks)
        bad += [f"empty, tonic {e['tonic']}, {'minor' if minor else 'major'}: {name}" for name, ok in checks.items() if not ok]
    if not any(x["home"] < 0 for e in got["none"] for x in e["examples"]):
        bad.append("no example loop that never plays the home chord")
    return bad, n + 1


def check_keeping(got) -> tuple[list[str], int]:
    k = got["keeping"]
    b_line, a_line = "C major: C Am F G", "A minor: Am*2 F C G*1/2"
    want_steps = [
        ["save b", True, [["b sketch", False, "", b_line]]],
        ["save a", True, [["a sketch", False, "", a_line], ["b sketch", False, "", b_line]]],
        ["heard", True, [["a sketch", True, "", a_line], ["b sketch", False, "", b_line]]],
        ["note", True, [["a sketch", True, "lands on F?", a_line], ["b sketch", False, "", b_line]]],
        ["save again", True, [["a sketch", False, "lands on F?", a_line], ["b sketch", False, "", b_line]]],
        ["mark none", False, [["a sketch", False, "lands on F?", a_line], ["b sketch", False, "", b_line]]],
        ["remove", True, [["a sketch", False, "lands on F?", a_line]]],
    ]
    bad = [f"keeping, {w[0]}: {s} where {w} is expected" for s, w in zip(k["steps"], want_steps, strict=True) if s != w]
    for name, want in (("throwing", [[], False]), ("none", [[], False]), ("junk", [[]]), ("bad", [[]])):
        if k[name] != want:
            bad.append(f"keeping on a storage {name}: {k[name]} where {want} is expected")
    if k["roundTrip"] != k["other"]:
        bad.append(f"a sketch kept and read back: {k['roundTrip']} where {k['other']} was kept")
    return bad, len(want_steps) + 5


TONNETZ_UPPER, TONNETZ_FROM = 55, 7   # the rule: the home note between G3 (MIDI 55) and F♯4


def note_starts(b: bytes) -> dict[int, int]:
    """How many notes start at each tick of a one-track MIDI file."""
    at, tick, out = 22, 0, {}
    while at < len(b):
        delta = 0
        while True:
            delta = delta << 7 | b[at] & 0x7F
            at += 1
            if b[at - 1] < 0x80:
                break
        tick += delta
        if b[at] == 0xFF:
            at += 3 + b[at + 2]
            continue
        if b[at] & 0xF0 == 0x90:
            out[tick] = out.get(tick, 0) + 1
        at += 3
    return out


def check_playback(got: dict) -> tuple[list[str], int]:
    """The sketchpad's playback helpers: voiceLedMidis, midisToChord, feelEvents, midiFile, and the sound of a tapped
    triangle (triMidis)."""
    p = got["playback"]
    bad: list[str] = []
    n = 0
    # 1. voiceLedMidis: first chord matches midisOf; upper voices stay within MIDI 48..79; bass stays below upper; no drift on repeat
    n += 1
    if p["vlOne"][0] != p["vlFirst"]:
        bad.append(f"voiceLedMidis[0]: {p['vlOne'][0]} != midisOf {p['vlFirst']}")
    for ci, notes in enumerate(p["vlRepeat"]):
        n += 1
        if any(m < 48 or m > 79 for m in notes[1:]):
            bad.append(f"voiceLedMidis chord {ci}: upper voices out of 48..79: {notes}")
        if notes[0] >= min(notes[1:]):
            bad.append(f"voiceLedMidis chord {ci}: bass crosses upper voices: {notes}")
    n += 1
    if p["vlRepeat"][4:8] != p["vlRepeat"][12:16]:
        bad.append(f"voiceLedMidis drifted over repeated loop: {p['vlRepeat'][4:8]} vs {p['vlRepeat'][12:16]}")
    # 2. midisToChord: same result with and without GuideExquis event detail
    want_chords = [
        {"root": 0, "q": "", "bass": None, "bars": 1},
        {"root": 0, "q": "", "bass": 4, "bars": 1},
        {"root": 9, "q": "m7", "bass": None, "bars": 1},
        {"root": 2, "q": "m7", "bass": None, "bars": 1},
        {"root": 0, "q": "dim7", "bass": None, "bars": 1},
    ]
    for i, ((no_det, with_det), want) in enumerate(zip(p["recognized"], want_chords, strict=True)):
        n += 1
        if no_det != want or with_det != want:
            bad.append(f"midisToChord[{i}]: got ({no_det}, {with_det}), want {want}")
    # 3. feelEvents: expected counts, timings in [0, 4], bassHit flags
    for feel, want_len, want_bass in (("block", 1, [True]), ("pulse", 4, [True, False, False, False]), ("comp", 3, [True, False, False])):
        n += 1
        evs = p["feels"][feel]
        if len(evs) != want_len:
            bad.append(f"feelEvents({feel}): {len(evs)} events, want {want_len}")
        elif [e["bassHit"] for e in evs] != want_bass:
            bad.append(f"feelEvents({feel}): bassHit {[e['bassHit'] for e in evs]}, want {want_bass}")
        elif any(e["at"] < 0 or e["at"] + e["dur"] > 4 + 1e-6 for e in evs):
            bad.append(f"feelEvents({feel}): event outside [0, 4]: {evs}")
    # a chord of two bars: comp plays its bar twice, the bass on each bar's first beat
    n += 1
    longer = p["feelsLong"]["comp"]
    if [(e["at"], e["bassHit"]) for e in longer] != [(b * 4 + e["at"], e["bassHit"]) for b in (0, 1) for e in p["feels"]["comp"]]:
        bad.append(f"feelEvents(comp) on two bars: {longer}, not its bar twice")
    # the feels counted in the beats of the bar, on chords of 4, 1, 2, 1, 12, 1 and 1 beats
    starts, spans = [], (4, 1, 2, 1, 12, 1, 1)
    for i in range(len(spans)):
        starts.append(sum(spans[:i]))
    beats = range(sum(spans))
    want: dict[str, list] = {}
    for feel, second in (("eighths", 1 / 2), ("shuffle", 2 / 3)):
        want[feel] = [x for b in beats for x in (
            [b, second * 0.88, "all" if b in starts or b % 4 == 0 else "chord", b in starts or b % 4 == 0],
            [b + second, (1 - second) * 0.88, "chord", False])]
    want["backbeat"] = [[b, 0.5 if b % 2 else 0.88,
                         "all" if b in starts and (b % 2 or spans[starts.index(b)] == 1) else "chord" if b % 2 else "bass",
                         b % 2 == 0 or b in starts] for b in beats]
    for feel, hits in want.items():
        n += 1
        mine = p["inBar"][feel]
        if len(mine) != len(hits) or any(abs(a[0] - b[0]) > 1e-6 or abs(a[1] - b[1]) > 1e-6 or a[2:] != b[2:] for a, b in zip(mine, hits, strict=True)):
            bad.append(f"feelEvents({feel}) in the bar: {mine}, want {hits}")
    # the same in the MIDI file: how many notes start on each beat
    n += 1
    sizes = {"all": 4, "bass": 1, "chord": 3}
    if (on := note_starts(bytes(p["inBarMidi"]))) != {round(b * 480): sizes[what] for b, _, what, _ in want["backbeat"]}:
        bad.append(f"midiFile(backbeat): notes start at {on}")
    # 4. midiFile: valid SMF header (MThd, format 0, 1 track, 480 PPQ), MTrk, end-of-track, and both tempo meta events
    b = bytes(p["midBytes"])
    n += 1
    if b[:4] != b"MThd" or b[8:14] != bytes([0, 0, 0, 1, 1, 0xE0]) or b[14:18] != b"MTrk":
        bad.append(f"midiFile: bad SMF header {b[:18]!r}")
    n += 1
    if b[-3:] != b"\xff\x2f\x00":
        bad.append(f"midiFile: missing end-of-track marker ({b[-4:]!r})")
    tempos = []
    for i in range(len(b) - 5):
        if b[i:i + 3] == b"\xff\x51\x03":
            tempos.append((b[i + 3] << 16) | (b[i + 4] << 8) | b[i + 5])
    n += 1
    if tempos != [750000, 500000]:
        bad.append(f"midiFile: tempo events {tempos}, want [750000, 500000]")
    # 5. a tapped triangle: each corner at the pitch of its place (drawn_pitch), on every triangle the sketch draws, on
    #    the 12 tonics; so a copy of a chord further right or up is higher, and all of it on a piano's keys
    n += 1
    wrong = [(t, corners, midis) for t, corners, midis in p["triSound"]
             if midis != [drawn_pitch(t, *map(int, c.split(","))) for c in corners] or not all(21 <= m <= 108 for m in midis)]
    if wrong or not p["triSound"]:
        bad.append(f"triMidis: {len(wrong)} of {len(p['triSound'])} triangles wrong, e.g. {wrong[:3]}")
    centre = next((m for t, c, m in p["triSound"] if t == 0 and c == ["0,0", "1,1", "2,0"]), None)
    n += 1
    if centre != [60, 64, 67]:
        bad.append(f"triMidis: C major at the centre in C sounds {centre}, not C4 E4 G4 [60, 64, 67]")
    return bad, n


def drawn_pitch(tonic: int, c: int, r: int) -> int:
    """The pitch of the map's place at column c, row r: the home note in the middle, then the Tonnetz pads' steps
    (pads.STEPS), never folded back by an octave."""
    right, left = pads.STEPS["tonnetz"]
    return TONNETZ_UPPER + int(between(PitchClass(TONNETZ_FROM), PitchClass(tonic))) + (c + r) // 2 * right + (r - c) // 2 * left


def check_drawn(cases: list[dict], got: dict) -> tuple[list[str], int]:
    """What the loop plays (drawnMidis): each chord's notes at the pitches of the places it is drawn on, low to high, over
    its bass, the nearest one below them; and the MIDI file's notes, the same."""
    bad: list[str] = []
    n = 0
    for case, g in zip(cases, got["cases"], strict=True):
        tris = got["lattices"][case["tonic"]]["tris"]
        for c, p, midis in zip(case["chords"], g["path"], g["drawn"], strict=True):
            n += 1
            # a triangle's corners from its first (tris: kind, root, notes, mid, pts, inner): the drawing's units back to cells
            cells = p["dots"] or [(round(2 * x / got["side"]), round(-y / (got["side"] * 3 ** 0.5 / 2))) for x, y in tris[p["tri"]][4]]
            want = sorted(drawn_pitch(case["tonic"], *cell) for cell in cells)
            bass = c[0] if c[2] is None else c[2]
            under = max(m for m in range(want[0]) if m % 12 == bass)
            if midis != [under, *want]:
                bad.append(f"{case['tonic']}: {c} drawn at {cells} plays {midis}, not {[under, *want]}")
    # the example a user heard with its B♭ an octave too low, then a loop begun on another chord: one place a chord
    n += 1
    if got["placedC"] != [[[48, 60, 64, 67], [46, 58, 62, 65], [41, 53, 57, 60]], [[46, 58, 62, 65], [41, 53, 57, 60], [48, 60, 64, 67]]]:
        bad.append(f"C B♭ F, then B♭ F C, in C played at {got['placedC']}")
    n += 1
    if got["playback"]["fileNotes"] != got["playback"]["drawnBytes"]:
        bad.append("midiFile without Voice-led does not hold the notes drawn")
    return bad, n


def check_own_theory() -> tuple[list[str], int]:
    """The page's scripts hold no table or rule of the music theory: they read Theory's."""
    text = PAGE.read_text(encoding="utf-8")
    code = MUSIC_FILE.read_text(encoding="utf-8") + PAGE_SCRIPT.search(text).group(1)
    bad = []
    for pattern, what in ((r"%\s*12\b", "a bare % 12"), (r"\[\s*0\s*,\s*[34]\s*,\s*7\s*\]", "a triad's notes"),
                          (r"\b(maj|min)\s*:\s*\{", "a table of flips"), (r"requestMIDIAccess|/api/lights", "a keyboard reached"),
                          (r"(?<!\bt\()\"(Locrian|Dorian|Lydian)\"", "a mode written out, but as a word to translate"), (r"createOscillator", "an oscillator")):
        if re.search(pattern, code):
            bad.append(f"sketch.html holds {what} ({pattern})")
    used = ("T.flip(", "T.changeLabel(", "T.voices(", "T.rootPairings(", "T.reorderings(", "T.strong(", "T.shape(", "T.fits(",
            "T.reading(", "T.keyChords(", "T.keyChord(", "T.shapeName(", "T.variationOptions(", "T.variationApply(",
            "T.variationWords(", "T.typedChart(", "T.jazzLadder(", "T.guideTones(", "T.keyTensions(", "T.builtChord(", "T.borrowingNotes(",
            "T.sharedChords(", "T.SECTION_PAIRS", "T.bluesBars(", "T.padNote(", "T.numeral(", "T.key(")
    for name in used:
        if name not in code:
            bad.append(f"sketch.html does not read {name}")
    wired = ("GuideExquis.show(", "GuideSound.strike(", "TheoryPages.run(", "g.homeMarks(", "g.loopLines(", "g.onKey(",
             'src="theory_pages.js"', 'href="theory_pages.css"')
    for name in wired:
        if name not in text:
            bad.append(f"sketch.html does not use {name}")
    for own, what in (("GuideSound.ready(", "waits for samples itself (a tap must strike at once)"),
                      ("theme-btn\").onclick", "its own light / dark button"), ("GuideSound.controls(", "its own sound menus")):
        if own in code:
            bad.append(f"sketch.html {what}")
    return bad, 6 + len(used) + len(wired) + 3


def report(name, problems, total, extra="", verbose=False):
    print(f"{name:<12} {total - len(problems)}/{total} as expected{extra}")
    for p in problems[: None if verbose else 6]:
        print(f"    {p}")
    if not verbose and len(problems) > 6:
        print(f"    ... {len(problems) - 6} more (-v)")
    return not problems


def check_song_counts(node: str, code: str) -> tuple[list[str], int]:
    """sketch_songs' reading of the page: C Am Dm, then the song's C, the first chord of the piece written so far,
    which nothing else on the page offers there."""
    lines = ["C major: C Am Dm C G", "C major: C F Am C G", "C major: C F Dm C G"]
    request = {"code": code, "theory": str(ROOT / "hearsight" / "webui" / "theory.js"), "lines": lines, "pop": False, "style": ""}
    done = subprocess.run([node, "-e", sketch_songs.RUNNER], input=json.dumps(request), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"sketch_songs' reader failed in Node: {done.stderr.strip()[-400:]}"], 1
    bad, n = [], 0
    read = [(f"song {i}", g) for i, g in enumerate(json.loads(done.stdout))]
    for name, got in read:
        for i, _, _, after in sketch_songs.spots_of(got["chords"]):
            songs = next((g for g in got["begun"][i] if g["id"] == "songs"), None)
            first = got["chords"][0]
            n += 1
            if songs and songs["there"] and songs["there"] != first:
                bad.append(f"{name}, chord {i + 1}: {songs['there']} named, not the first chord written, {first}")
            if after[:2] == first[:2] and not (songs and songs["there"]):
                bad.append(f"{name}, chord {i + 1}: goes on to {first[2]}, which the page does not name")
    counts = sketch_songs.measured(read, "next")[0]
    silent = [(name, {**got, "begun": [b and [{**g, "there": None} for g in b] for b in got["begun"]]}) for name, got in read]
    without = sketch_songs.measured(silent, "next")[0]
    back = sum(b[:2] == got["chords"][0][:2] for _, got in read for _, _, _, b in sketch_songs.spots_of(got["chords"]))
    n += 2
    if not back or counts["own next"] - without["own next"] != back or counts["own next shown"] - without["own next shown"] != back:
        bad.append(f"the songs go on to the first chord written {back} times; counted as offered {counts['own next']}, "
                   f"{without['own next']} without the chord the page names")
    if counts["spots"] != without["spots"]:
        bad.append(f"{counts['spots']} spots, {without['spots']} without the chord named")
    return bad, n


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("-v", "--verbose", action="store_true", help="every disagreement")
    args = ap.parse_args()
    node = shutil.which("node")
    if not node:
        print("Node is not installed (no node on PATH): the sketchpad's code is not checked")
        sys.exit(0)
    start = time.perf_counter()
    text = PAGE.read_text(encoding="utf-8")
    if not MUSIC_FILE.exists():
        sys.exit("docs/sketch_music.js: missing")
    code = (ROOT / "docs" / "next_counts.js").read_text(encoding="utf-8") + MUSIC_FILE.read_text(encoding="utf-8")
    cases = make_cases()
    request = {"code": code, "theory": str(ROOT / "hearsight" / "webui" / "theory.js"),
               "cases": cases, "texts": TEXTS}
    done = subprocess.run([node, "-e", RUNNER], input=json.dumps(request, ensure_ascii=False), capture_output=True,
                          text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        print(done.stderr)
        sys.exit(f"the page's sketchMusic failed in Node (code {done.returncode})")
    got = json.loads(done.stdout)
    passed = []
    for name, (bad, n), extra in (
            ("lattice", check_lattice(got), " (the Tonnetz drawn from pads.pitch, its triangles triads)"),
            ("path", check_path(cases, got), " (each chord on its triangle or dots, each root from the IV under home to the III above, G and B♭ under C; P, L, R beside it)"),
            ("junctions", check_junctions(cases, got), " (root moves, the flip named, notes held and moving)"),
            ("readings", check_readings(cases, got), " (names, numerals, shape, modes, reading, pairings)"),
            ("suggestions", check_suggestions(cases, got), " (flips, the key's chords, other orders, the variations' steps)"),
            ("waits", check_waits(cases, got), " (what waits on 12, 19 and 31 notes: ring, home, piles, next chords, tuning)"),
            ("inside", check_inside(cases, got), " (guide tones, their moves, the notes the key adds)"),
            ("tries", check_tries(cases, got), " (the ladder, every suggestion under its intention)"),
            ("colours", check_colours(cases, got), " (colour your loop, one chord at a time)"),
            ("joins", check_joins(cases, got), " (how each section leads to the next)"),
            ("sections", check_sections(cases, got), " (section pairs, near keys through a pivot, the blues forms)"),
            ("text", check_text(cases, got), " (a sketch's line read back; typed lines)"),
            ("edits", check_edits(got), ""),
            ("empty", check_none(got), " (Start empty: the first chords, the example loops, what follows one chord alone)"),
            ("keeping", check_keeping(got), " (the kept list on stand-in storages)"),
            ("playback", check_playback(got), " (voiceLedMidis, midisToChord, feelEvents, midiFile, triMidis)"),
            ("drawn", check_drawn(cases, got), " (each chord of the loop played at the pitches of the places it is drawn on, over its bass)"),
            ("song counts", check_song_counts(node, code), " (scripts/sketch_songs.py: the chord the page names counts as offered)"),
            ("own theory", check_own_theory(), " (no rule of the page's own)")):
        passed.append(report(name, bad, n, extra, args.verbose))
    print(f"{sum(passed)}/{len(passed)} kinds pass ({time.perf_counter() - start:.1f} s; in Node {got['ms'] / 1000:.1f} s)")
    sys.exit(len(passed) - sum(passed))


if __name__ == "__main__":
    main()
