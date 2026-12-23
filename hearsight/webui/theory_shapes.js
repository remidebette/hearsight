/* Chords of any shape, footprints, mirrors, torus, and octatonics (shapes.py, triads.py).
   Re-exported by theory.js. */

import { KINDS, N, SHARPS, TABLES, between, chordDegree, padNote, reflect, signs, up } from "./theory_tables.js";
import { AUGMENTED, TRIAD_CHORDS, chordNotes, cycle, flip, held, largestApart, sameChord, stepsApart, voices } from "./theory_triads.js";
import { borrowingNotes, mode } from "./theory_modes.js";

/** @import { Chord, Flip, Kind, Pad } from "./theory_tables.js" */
/** @import { VoiceMove } from "./theory_triads.js" */

// ---------------------------------------------------------------- chords of any shape (shapes.py)
// A chord is a root and a shape, a chord quality as the repository spells it ("", "m", "maj7", "m7♭5", "m(maj7)", "9"),
// its distances TABLES.qualities' (moves.tones). The guide's page "Seventh chords and other shapes" (docs/shapes.html)
// shows the groups of TABLES.shapeTables; proved in spec/lean/MusicSpec/Shapes.lean (on 12 notes; the voices' measures
// for every clock). Tonnetz rule, the drawing: ours.
/** @typedef {[number, string]} Shaped  a chord of any shape: its root and its shape (shapes.Chord) */
/** @typedef {{at: Pad, triad: Chord}} Triangle  a triangle of a footprint: its root's pad, its triad on C's footprint */
export const SHAPE_GROUPS = TABLES.shapeTables.groups;
export const SHAPES = Object.values(SHAPE_GROUPS).flat();
export const FOUR = SHAPE_GROUPS["four notes"];
// A shape's distances above the root (shapes.tones)
/** @param {string} shape  @returns {number[]} */
export const shapeTones = (shape) => TABLES.qualities[shape].tones;
// A chord's notes in its shape's order: C7 C E G B♭ (shapes.notes)
/** @param {Shaped} c  @returns {number[]} */
export const shapeNotes = (c) => shapeTones(c[1]).map((d) => up(c[0], d));
// How the guide writes a chord: "Cmaj7", "C♯ø7", "E♭°7", "Gsus4" (shapes.name)
/** @param {Shaped} c  @param {string[]} [names]  @returns {string} */
export const shapeName = (c, names = SHARPS) => names[c[0]] + (TABLES.shapeTables.shown[c[1]] ?? c[1]);
// Every chord of every shape, by shape then root from C (shapes.ALL)
/** @type {Shaped[]} */
export const ALL_SHAPED = SHAPES.flatMap((s) => [...Array(N).keys()].map((r) => /** @type {Shaped} */ ([r, s])));
/** @type {(xs: number[], ys: number[]) => boolean} */
const sameSet = (xs, ys) => xs.every((x) => ys.includes(x)) && ys.every((y) => xs.includes(y));
/** @type {(a: Shaped, b: Shaped) => boolean} */
const sameShaped = (a, b) => a[0] === b[0] && a[1] === b[1];
// The chords holding exactly c's notes: c first, then by SHAPES' order, each shape's roots up from c's (shapes.same_notes):
// C6, Am7; Csus2, Gsus4; C°7, E♭°7, F♯°7, A°7
/** @param {Shaped} c  @returns {Shaped[]} */
export function sameNotes(c) {
  const own = shapeNotes(c), found = ALL_SHAPED.filter((d) => !sameShaped(d, c) && sameSet(shapeNotes(d), own));
  return [c, ...found.sort((x, y) => SHAPES.indexOf(x[1]) - SHAPES.indexOf(y[1]) || between(c[0], x[0]) - between(c[0], y[0]))];
}
// The first chord of `among` (in its order, then by root from C) holding exactly the notes xs, or null (shapes.named)
/** @param {number[]} xs  @param {string[]} [among]  @returns {Shaped | null} */
export function namedShape(xs, among = SHAPES) {
  for (const s of among) for (let r = 0; r < N; r++) if (sameSet(shapeNotes([r, s]), xs)) return [r, s];
  return null;
}
// The shapes a chord built on the Tonnetz is named with: SHAPES first, then every other quality the tables name (C5,
// 7sus4, 7♯5...) (shapes.BUILT)
export const BUILT = [...SHAPES, ...TABLES.variations.named.filter((q) => !SHAPES.includes(q))];
// The chord the notes xs make with `tonic` as its root (shapes.built): the first shape of BUILT on the tonic holding
// exactly these notes (C E G B♭ on C: C7; C G: C5), else the first chord of BUILT holding them, over the tonic
// ({chord: F7, bass: C}, written F7/C), else null (a third alone). The guides' Tonnetz: the tonic is the left note of
// the first thing touched (our rule)
/** @param {number} tonic  @param {number[]} xs  @returns {{chord: Shaped, bass: number | null} | null} */
export function builtChord(tonic, xs) {
  const s = BUILT.find((q) => sameSet(shapeNotes([tonic, q]), xs));
  if (s !== undefined) return { chord: [tonic, s], bass: null };
  const other = namedShape(xs, BUILT);
  return other === null ? null : { chord: other, bass: tonic };
}
// The steps across a side of the Tonnetz from pad p to pad q, each a fifth, a major or a minor third (shapes.grid_steps)
/** @param {Pad} p  @param {Pad} q  @returns {number} */
export const gridSteps = (p, q) => { const da = q[0] - p[0], db = q[1] - p[1]; return (Math.abs(da) + Math.abs(db) + Math.abs(da + db)) / 2; };
// The sum of the grid steps between every two pads: how compact a drawing is (shapes.spread)
/** @param {Pad[]} placed  @returns {number} */
export const spread = (placed) => placed.reduce((sum, p, i) => sum + placed.slice(i + 1).reduce((t, q) => t + gridSteps(p, q), 0), 0);
// Where each note of a shape lies on the Tonnetz layout, its root on [0, 0] (shapes.footprint; our rule): the placement
// with the least spread; on a tie the one reaching furthest right (the sum of a - b), then highest (of a + b), then the
// first in the order searched (a from -reach to reach, b from -reach - 1 to reach + 1). Cmaj7: C, E [1, 0], G [1, -1],
// B [2, -1], the triangles C and Em sharing a side. Worked out once for each shape (FOOTPRINTS), a copy handed out
/** @type {Map<string, Pad[]>} */
const FOOTPRINTS = new Map();
/** @param {string} shape  @returns {Pad[]} */
export function footprint(shape) {
  if (!FOOTPRINTS.has(shape)) FOOTPRINTS.set(shape, findFootprint(shape));
  return /** @type {Pad[]} */ (FOOTPRINTS.get(shape)).map((p) => /** @type {Pad} */ ([...p]));
}
/** @param {string} shape  @returns {Pad[]} */
function findFootprint(shape) {
  const reach = TABLES.shapeTables.reach, near = /** @type {Pad[]} */ ([]);
  for (let a = -reach; a <= reach; a++) for (let b = -reach - 1; b <= reach + 1; b++) near.push([a, b]);
  const places = shapeTones(shape).slice(1).map((d) => near.filter(([a, b]) => up(0, padNote("tonnetz", a, b)) === up(0, d)));
  /** @type {Pad[][]} */
  let all = [[[0, 0]]];
  for (const ps of places) all = all.flatMap((pre) => ps.map((p) => [...pre, p]));
  const keyOf = (/** @type {Pad[]} */ ps) => [spread(ps), -ps.reduce((t, [a, b]) => t + a - b, 0), -ps.reduce((t, [a, b]) => t + a + b, 0)];
  return all.reduce((best, y) => { const x = keyOf(best), k = keyOf(y), i = x.findIndex((v, j) => v !== k[j]); return i >= 0 && k[i] < x[i] ? y : best; });
}
// A triangle's corners from its root's pad: a major triad points up, a minor one down (shapes.CORNERS)
/** @param {Triangle} t  @returns {Pad[]} */
export const triangleCorners = (t) => (t.triad[1] === "maj" ? [[0, 0], [1, 0], [1, -1]] : [[0, 0], [0, -1], [1, -1]])
  .map(([a, b]) => /** @type {Pad} */ ([t.at[0] + a, t.at[1] + b]));
/** @type {(ps: Pad[], p: Pad) => boolean} */
const hasPad = (ps, p) => ps.some((q) => q[0] === p[0] && q[1] === p[1]);
// The triangles whose three corners are notes of the footprint, in its notes' order, the major first (shapes.triangles)
/** @param {string} shape  @returns {Triangle[]} */
export function shapeTriangles(shape) {
  const placed = footprint(shape);
  return placed.flatMap((p) => /** @type {Kind[]} */ (["maj", "min"]).map((k) => ({ at: p, triad: /** @type {Chord} */ ([up(0, padNote("tonnetz", ...p)), k]) })))
    .filter((t) => triangleCorners(t).every((q) => hasPad(placed, q)));
}
// The sides between two notes of the footprint that are no side of its triangles: C7's G-B♭ (shapes.lines)
/** @param {string} shape  @returns {[Pad, Pad][]} */
export function shapeLines(shape) {
  const placed = footprint(shape), tris = shapeTriangles(shape).map(triangleCorners);
  return placed.flatMap((p, i) => placed.slice(i + 1).map((q) => /** @type {[Pad, Pad]} */ ([p, q])))
    .filter(([p, q]) => gridSteps(p, q) === 1 && !tris.some((cs) => hasPad(cs, p) && hasPad(cs, q)));
}
// The notes of the footprint on none of its triangles: C7's B♭, Cadd9's D (shapes.ringed)
/** @param {string} shape  @returns {Pad[]} */
export const ringed = (shape) => { const tris = shapeTriangles(shape).map(triangleCorners); return footprint(shape).filter((p) => !tris.some((cs) => hasPad(cs, p))); };
// A shape upside down: its distances below the root as distances above it, C7's 0 4 7 10 -> 0 8 5 2 (shapes.turned)
/** @param {string} shape  @returns {number[]} */
export const turned = (shape) => shapeTones(shape).map((d) => between(up(0, d), 0));
// The shape a mirror turns this one into (shapes.twin): itself when its notes turned over are the same shape moved,
// else the first of SHAPES that is (7 -> m7♭5, m6 -> 7), null when none is (m(maj7), add9, 11, 13)
/** @param {string} shape  @returns {string | null} */
export function twin(shape) {
  const upside = turned(shape).map((d) => up(0, d));
  return [shape, ...SHAPES].find((s) => [...Array(N).keys()].some((r) => sameSet(upside, shapeNotes([r, s])))) ?? null;
}
// A chord's notes in the mirror swapping a and b, in its shape's order (shapes.mirror)
/** @param {Shaped} c  @param {number} a  @param {number} b  @returns {number[]} */
export const shapeMirror = (c, a, b) => shapeNotes(c).map((x) => reflect(a, b, x));
// The chord of its twin's shape the mirror makes of c (shapes.mirror_chord): with C and G, G7 -> Dø7, Cmaj7 -> A♭maj7
/** @param {Shaped} c  @param {number} a  @param {number} b  @returns {Shaped | null} */
export function mirrorChord(c, a, b) {
  const s = twin(c[1]);
  if (s === null) return null;
  const image = shapeMirror(c, a, b);
  return /** @type {Shaped} */ ([[...Array(N).keys()].find((r) => sameSet(shapeNotes([r, s]), image)), s]);
}
// The triads whose notes are all in the chord, by root up from c's, then in KINDS' order, an augmented triad once
// (shapes.triads_in): Cmaj7 C, Em; C7 C, E°; Am7 Am, C
/** @param {Shaped} c  @returns {Chord[]} */
export function triadsIn(c) {
  const own = shapeNotes(c), found = /** @type {Chord[]} */ ([]);
  for (let k = 0; k < N; k++) for (const kind of KINDS) {
    const r = up(c[0], k), held = chordNotes(r, kind);
    if (held.every((x) => own.includes(x)) && !found.some((t) => sameSet(chordNotes(...t), held))) found.push([r, kind]);
  }
  return found;
}
// Each note that, added to a major or minor triad, makes a chord of FOUR, with that chord, by the note up from the root
// (shapes.added): C with D Cadd9, A Am7 (= C6), B♭ C7, B Cmaj7
/** @param {Chord} t  @returns {[number, Shaped][]} */
export function added(t) {
  const own = chordNotes(...t), out = /** @type {[number, Shaped][]} */ ([]);
  for (let k = 1; k < N; k++) {
    const x = up(t[0], k), c = own.includes(x) ? null : namedShape([...own, x], FOUR);
    if (c) out.push([x, c]);
  }
  return out;
}
// The four notes of a triad and its flip together, rising from the triad's root, and the chord of FOUR they make
// (shapes.flip_union): L a major seventh, R a minor seventh, P none (C E♭ E G)
/** @param {Chord} t  @param {Flip} f  @returns {[number[], Shaped | null]} */
export function flipUnion(t, f) {
  const both = [...new Set([...chordNotes(...t), ...chordNotes(...flip(t[0], /** @type {"maj" | "min"} */ (t[1]), f))])]
    .sort((x, y) => between(t[0], x) - between(t[0], y));
  return [both, namedShape(both, FOUR)];
}
// The chords of four notes, each set of notes once, by the first shape of FOUR naming it, then by root (shapes.SEVENTHS, 75)
/** @type {Shaped[]} */
export const SEVENTHS = [];
for (const s of FOUR) for (let r = 0; r < N; r++) {
  const c = namedShape(shapeNotes([r, s]), FOUR);
  if (c && !SEVENTHS.some((d) => sameShaped(d, c))) SEVENTHS.push(c);
}
// The chord of SEVENTHS holding c's notes: C6 -> Am7, E♭°7 -> C°7 (shapes.canonical)
/** @param {Shaped} c  @returns {Shaped} */
export const canonical = (c) => /** @type {Shaped} */ (namedShape(shapeNotes(c), FOUR));
/** @typedef {{chord: Shaped, kept: number[], halfSteps: number, largest: number, moves: VoiceMove[]}} ShapeChange  shapes.Change */
// The measures of the change from a to b, chords of any size (shapes.change)
/** @param {Shaped} a  @param {Shaped} b  @returns {ShapeChange} */
export function shapeChange(a, b) {
  const xs = shapeNotes(a), ys = shapeNotes(b);
  return { chord: b, kept: xs.filter((x) => ys.includes(x)), halfSteps: stepsApart(xs, ys), largest: largestApart(xs, ys), moves: voices(xs, ys) };
}
// The 74 others of SEVENTHS seen from a chord of FOUR, in SEVENTHS' order (shapes.changes)
/** @param {Shaped} c  @returns {ShapeChange[]} */
export const shapeChanges = (c) => { const own = canonical(c); return SEVENTHS.filter((d) => !sameShaped(d, own)).map((d) => shapeChange(c, d)); };
/** @typedef {"kept" | "halfSteps"} ShapeMeasure */
/** @type {ShapeMeasure[]} */
export const SHAPE_MEASURES = ["kept", "halfSteps"];
// How far a change is under a measure, smaller nearer: 4 minus the notes kept, or the voice that moves most (shapes.distance)
/** @param {ShapeChange} x  @param {ShapeMeasure} measure  @returns {number} */
export const shapeDistance = (x, measure) => (measure === "kept" ? shapeNotes(x.chord).length - x.kept.length : x.largest);
// The 74 others in groups of equal distance, nearest first; inside a group by the measure's own count, then the other's
// (the half steps in all), then in SEVENTHS' order (shapes.ranked)
/** @param {Shaped} c  @param {ShapeMeasure} measure  @returns {ShapeChange[][]} */
export function shapeRanked(c, measure) {
  const other = measure === "kept" ? "halfSteps" : "kept";
  const count = (/** @type {ShapeChange} */ x, /** @type {ShapeMeasure} */ m) => (m === "halfSteps" ? x.halfSteps : shapeDistance(x, "kept"));
  const at = (/** @type {Shaped} */ d) => SEVENTHS.findIndex((e) => sameShaped(e, d));
  const keyOf = (/** @type {ShapeChange} */ x) => [shapeDistance(x, measure), count(x, measure), count(x, other), at(x.chord)];
  const order = shapeChanges(c).sort((x, y) => { const p = keyOf(x), q = keyOf(y), i = p.findIndex((v, j) => v !== q[j]); return i < 0 ? 0 : p[i] - q[i]; });
  /** @type {ShapeChange[][]} */
  const groups = [];
  for (const x of order) {
    const last = groups[groups.length - 1];
    if (last && shapeDistance(last[0], measure) === shapeDistance(x, measure)) last.push(x); else groups.push([x]);
  }
  return groups;
}
// The chords of SEVENTHS reached with exactly `moving` voices a half step each, the others kept (shapes.neighbours):
// C7 with one Cmaj7, Cm7, Am7, C♯°7; G7 with two D♭7 among them
/** @param {Shaped} c  @param {number} moving  @returns {Shaped[]} */
export const neighbours = (c, moving) => shapeChanges(c).filter((x) => x.kept.length === shapeNotes(c).length - moving &&
  x.largest === 1 && x.halfSteps === moving).map((x) => x.chord);
// The seven chords of four notes of a mode, the notes 0, 2, 4 and 6 scale steps up on each, as [distance above the
// home note, shape] (shapes.sevenths): major maj7, m7, m7, maj7, 7, m7, m7♭5
/** @param {string} name  @returns {[number, string][]} */
export function sevenths(name) {
  const at = mode(name).steps, round = [...at, ...at];
  return at.map((_, k) => { const c = /** @type {Shaped} */ (namedShape([0, 2, 4, 6].map((j) => round[k + j]), FOUR)); return /** @type {[number, string]} */ ([c[0], c[1]]); });
}
/** @typedef {{chord: Shaped, numeral: string, borrowed: number | null}} KeyChord  a chord read in a key (shapes.KeyChord) */
// A chord read in the mode on `tonic`: its numeral and how far it is borrowed (shapes.key_chord)
/** @param {Shaped} c  @param {number} tonic  @param {string} name  @returns {KeyChord} */
export function keyChord(c, tonic, name) {
  const scale = mode(name).steps.map((d) => up(tonic, d)), [s, number] = chordDegree(c[0], c[1], tonic, scale);
  const n = signs(s) + TABLES.roman[number - 1], kind = TABLES.shapeTables.kind[c[1]];
  return { chord: c, numeral: (kind === "min" || kind === "dim" ? n.toLowerCase() : n) + TABLES.shapeTables.suffix[c[1]],
    borrowed: borrowingNotes(shapeNotes(c), tonic, name) };
}
// A note on the letter `degree` (1 to 7) steps up from the letter of the note named `base`, with ♭ or ♯; null where that
// needs C♭, F♭, E♯, B♯ or a double sign (scales.degree_name; the letters are those of 12 notes to the octave)
const NATURAL = TABLES.variations.letters, LETTERS = "CDEFGAB", RARE = ["C♭", "F♭", "E♯", "B♯"];
/** @param {number} pc  @param {string} base  @param {number} degree  @returns {string | null} */
export function degreeName(pc, base, degree) {
  const letter = LETTERS[(LETTERS.indexOf(base[0]) + degree - 1) % LETTERS.length], natural = NATURAL[letter];
  const name = pc === natural ? letter : pc === up(natural, 1) ? letter + "♯" : pc === up(natural, -1) ? letter + "♭" : null;
  return name && RARE.includes(name) ? null : name;
}
// The key's `names` of the 12 notes with a chord's own notes on their letters up from its root's name (E G♯ B D for E7,
// though G♯ alone is A♭ in C), the key's name where the letter has none (moves.tone_names). A sentence that names the
// notes of a chord reads them here: the note a move leaves in the first chord's names, the one it reaches in the second's
/** @param {Shaped} c  @param {string[]} names  @param {string} [rootName]  @returns {string[]} */
export function toneNames([root, quality], names, rootName = names[root]) {
  const out = [...names], q = TABLES.qualities[quality];
  out[root] = rootName;
  q.tones.forEach((d, i) => { const note = up(root, d);
    if (note !== root) out[note] = degreeName(note, rootName, q.letters[i] + 1) || names[note]; });
  return out;
}
// The same for a triad [root, kind] (moves.tone_names)
/** @param {[number, "maj" | "min" | "dim" | "aug"]} t  @param {string[]} names  @returns {string[]} */
export const triadNames = ([root, kind], names) => toneNames([root, TABLES.quality[kind]], names);
// The key's `names` as a chord of the key writes them: its root on the letter of its degree (chordDegree: C♯°, not D♭°,
// in C), its other notes from there (toneNames; moves.chord_names, scales.root_names)
/** @param {Shaped} c  @param {number} tonic  @param {number[]} scale  @param {string[]} names  @returns {string[]} */
export const chordNames = ([root, quality], tonic, scale, names) => toneNames([root, quality], names,
  degreeName(root, names[tonic], chordDegree(root, quality, tonic, scale)[1]) || names[root]);
// `chordNames` in the mode on `tonic` (shapes.names_in), and the chord's own name with them: C♯°7
/** @param {Shaped} c  @param {number} tonic  @param {string} name  @param {string[]} names */
export const namesIn = (c, tonic, name, names) => chordNames(c, tonic, mode(name).steps.map((d) => up(tonic, d)), names);
/** @param {Shaped} c  @param {number} tonic  @param {string} name  @param {string[]} names */
export const nameIn = (c, tonic, name, names) => shapeName(c, namesIn(c, tonic, name, names));
// The mode's seven sevenths on `tonic` with their numerals: in C major Cmaj7 Imaj7 ... Bø7 viiø7 (shapes.key_sevenths)
/** @param {number} tonic  @param {string} name  @returns {KeyChord[]} */
export const keySevenths = (tonic, name) => sevenths(name).map(([d, s]) => keyChord([up(tonic, d), s], tonic, name));
/** @typedef {{name: string, chords: [number, string][]}} Progression  a progression of the guide (shapes.Progression) */
// Figure C's presets, each chord a distance above the major home note and a shape (shapes.PROGRESSIONS)
/** @type {Progression[]} */
export const PROGRESSIONS = TABLES.shapeTables.progressions;
// The Jazz tab's forms (figure J4): turnarounds, a chain of dominants, the major-third cycle, rhythm changes (shapes.FORMS)
/** @type {Progression[]} */
export const FORMS = TABLES.shapeTables.forms;
// A progression's chords on a home note (shapes.progression)
/** @param {Progression} p  @param {number} tonic  @returns {Shaped[]} */
export const progression = (p, tonic) => p.chords.map(([d, s]) => /** @type {Shaped} */ ([up(tonic, d), s]));
// Each move of a progression on `tonic` (shapes.steps)
/** @param {Progression} p  @param {number} tonic  @returns {ShapeChange[]} */
export const progressionSteps = (p, tonic) => { const cs = progression(p, tonic); return cs.slice(1).map((b, i) => shapeChange(cs[i], b)); };
// A chord's guide tones, its third then its seventh, those it has (shapes.guide_tones): the first of GUIDE_THIRDS it
// holds (a suspended note where there is no third), then the first of GUIDE_SEVENTHS (the sixth or the diminished
// seventh where there is no seventh). C7 E B♭, C°7 E♭ A, C6 E A, Csus4 F. Distances on the 12-note clock
export const GUIDE_THIRDS = [4, 3, 5, 2], GUIDE_SEVENTHS = [10, 11, 9];
/** @param {Shaped} c  @returns {number[]} */
export function guideTones(c) {
  const held = shapeNotes(c).map((x) => between(c[0], x));
  return [GUIDE_THIRDS, GUIDE_SEVENTHS].map((ds) => ds.find((d) => held.includes(d))).filter((d) => d !== undefined).map((d) => up(c[0], /** @type {number} */ (d)));
}
// Each move of a progression on `tonic`, guide tones only (shapes.guide_steps): voices from one chord's guide tones to
// the next's, a tone both hold staying
/** @param {Progression} p  @param {number} tonic  @returns {VoiceMove[][]} */
export const guideSteps = (p, tonic) => { const cs = progression(p, tonic); return cs.slice(1).map((b, i) => voices(guideTones(cs[i]), guideTones(b))); };
// A chord's tensions in a scale (shapes.tensions): the scale's notes it does not hold, by their distance above the root,
// each named (TENSION_NAMES, the 12-note clock's names) and an avoid note when a half step above a note of the chord;
// null when the chord holds a note outside the scale. In C major: Cmaj7 9, 11 (avoid), 13; G7 9, 11 (avoid), 13
/** @type {Record<number, string>} */
export const TENSION_NAMES = { 1: "♭9", 2: "9", 3: "♯9", 4: "3", 5: "11", 6: "♯11", 7: "5", 8: "♭13", 9: "13", 10: "♭7", 11: "7" };
/** @typedef {{note: number, name: string, avoid: boolean}} Tension  a note of the scale a chord does not hold (shapes.Tension) */
/** @param {Shaped} c  @param {number[]} scale  @returns {Tension[] | null} */
export function tensions(c, scale) {
  const held = shapeNotes(c);
  if (!held.every((x) => scale.includes(x))) return null;
  return scale.filter((x) => !held.includes(x)).map((x) => ({ note: x, name: TENSION_NAMES[between(c[0], x)], avoid: held.some((h) => between(h, x) === 1) }))
    .sort((a, b) => between(c[0], a.note) - between(c[0], b.note));
}
// The chord's tensions in the mode on `tonic` (shapes.key_tensions)
/** @param {Shaped} c  @param {number} tonic  @param {string} name  @returns {Tension[] | null} */
export const keyTensions = (c, tonic, name) => tensions(c, mode(name).steps.map((d) => up(tonic, d)));
// The upper structures (shapes.UPPER_STRUCTURES): a triad above a dominant seventh, its label (the triad's root above
// the dominant's, capitals major), distance above the root and shape; over C7, USII is D (9 ♯11 13). On 12 notes
/** @type {[string, number, string][]} */
export const UPPER_STRUCTURES = TABLES.shapeTables.upper;
/** @typedef {{label: string, triad: Shaped, tensions: number[], names: string[]}} Upper  an upper structure (shapes.Upper) */
// The nine over the dominant seventh on `root` (shapes.upper_structures): the triad's notes the chord does not hold,
// by their distance above the root, and their names
/** @param {number} root  @returns {Upper[]} */
export function upperStructures(root) {
  const dom = shapeNotes([root, "7"]);
  return UPPER_STRUCTURES.map(([label, d, shape]) => {
    const triad = /** @type {Shaped} */ ([up(root, d), shape]);
    const extra = shapeNotes(triad).filter((x) => !dom.includes(x)).sort((a, b) => between(root, a) - between(root, b));
    return { label, triad, tensions: extra, names: extra.map((x) => TENSION_NAMES[between(root, x)]) };
  });
}
// The Blues tab's twelve-bar forms (shapes.BLUES_FORMS): each bar one or two chords, a distance above the home note
// and a shape (the basic blues, the quick change, the minor, jazz, bebop and Bird blues)
/** @typedef {{name: string, bars: [number, string][][]}} BluesForm  a twelve-bar form (shapes.BluesForm) */
/** @type {BluesForm[]} */
export const BLUES_FORMS = TABLES.shapeTables.blues.forms;
// The form's twelve bars on a home note, each its chords (shapes.blues_bars)
/** @param {BluesForm} f  @param {number} tonic  @returns {Shaped[][]} */
export const bluesBars = (f, tonic) => f.bars.map((bar) => bar.map(([d, s]) => /** @type {Shaped} */ ([up(tonic, d), s])));
// The scales played over the changes (shapes.BLUES_SCALES): "blues" 1 ♭3 4 ♯4 5 ♭7 and "major blues" 1 2 ♭3 3 5 6
/** @type {string[]} */
export const BLUES_SCALES = TABLES.shapeTables.blues.scales;
// A scale of TABLES.scales on `tonic`, upwards from it (shapes.blues_scale): C blues C E♭ F F♯ G B♭
/** @param {number} tonic  @param {string} name  @returns {number[]} */
export const bluesScale = (tonic, name = "blues") => TABLES.scales[name].map((d) => up(tonic, d));
/** @typedef {{note: number, name: string, role: string}} BlueNote  a note of a blues scale over a chord (shapes.BlueNote) */
// Each note of the blues scale on `tonic` over the chord c (shapes.blue_notes): its name above the chord's root ("1",
// else TENSION_NAMES) and its role, "chord", "rub" (a half step from a note of the chord, either way) or "tension".
// Over C7 in C: C G B♭ the chord's, E♭ F F♯ rub
/** @param {Shaped} c  @param {number} tonic  @param {string} name  @returns {BlueNote[]} */
export function blueNotes(c, tonic, name = "blues") {
  const held = shapeNotes(c);
  return bluesScale(tonic, name).map((x) => ({ note: x, name: TENSION_NAMES[between(c[0], x)] ?? "1",
    role: held.includes(x) ? "chord" : held.some((h) => between(h, x) === 1 || between(x, h) === 1) ? "rub" : "tension" }));
}
// Gollin's lattice (shapes.GOLLIN_AXES, GOLLIN_SHAPES): three axes of 4, 7 and 10 half steps, the tetrahedra up
// dominant sevenths and those down half-diminished ones. On 12 notes
/** @type {number[]} */
export const GOLLIN_AXES = TABLES.shapeTables.gollin.axes;
/** @type {string[]} */
export const GOLLIN_SHAPES = TABLES.shapeTables.gollin.shapes;
// The note at `point` [i, j, k] of the lattice from `origin` (shapes.gollin_note): [1, 0, 0] E, [1, 1, 0] B from C
/** @param {number[]} point  @param {number} origin  @returns {number} */
export const gollinNote = (point, origin) => point.reduce((x, n, i) => up(x, n * GOLLIN_AXES[i]), origin);
// The chord of a tetrahedron of the unit cube from `corner` (shapes.gollin_chord): up the 7 on the corner's note, down
// the ø7 on the note of corner + x + y
/** @param {number[]} corner  @param {boolean} down  @param {number} origin  @returns {Shaped} */
export const gollinChord = (corner, down, origin) => (down
  ? [gollinNote([corner[0] + 1, corner[1] + 1, corner[2]], origin), GOLLIN_SHAPES[1]] : [gollinNote(corner, origin), GOLLIN_SHAPES[0]]);
/** @typedef {{chord: Shaped, kept: number[], moves: VoiceMove[]}} Flip7  a 7 or ø7 reached from another (shapes.Flip7) */
// The 7 and ø7 sharing three notes with `c`, then two, each group by root counted up from c's, 7 before ø7, with the
// notes kept and the voices that move (shapes.seventh_flips); null for another shape. C7: Eø7 first, C up to D
/** @param {Shaped} c  @returns {Flip7[] | null} */
export function seventhFlips(c) {
  if (!GOLLIN_SHAPES.includes(c[1])) return null;
  const own = shapeNotes(c);
  const others = ALL_SHAPED.filter((d) => GOLLIN_SHAPES.includes(d[1]) && !(d[0] === c[0] && d[1] === c[1]))
    .sort((a, b) => between(c[0], a[0]) - between(c[0], b[0]) || GOLLIN_SHAPES.indexOf(a[1]) - GOLLIN_SHAPES.indexOf(b[1]));
  return [3, 2].flatMap((keep) => others.flatMap((d) => {
    const theirs = shapeNotes(d), kept = own.filter((x) => theirs.includes(x));
    return kept.length === keep ? [{ chord: d, kept, moves: voices(own, theirs) }] : [];
  }));
}

// The Tonnetz on a torus (triads.torus_position, torus_note, torus_cell; proved in spec/lean/MusicSpec/Torus.lean). On
// 12 notes three major thirds make the octave and four minor thirds, so the Tonnetz is a sheet of 3 by 4 places with
// opposite edges glued. A note's place [a, b]: round the circle of 3 (a major third up is a + 1) and round the circle
// of 4 (a minor third down is b + 1), its number mod 3 and mod 4 (C [0, 0], E [1, 0], A [0, 1], G [1, 3])
export const ROUND_MAJOR_THIRDS = 3, ROUND_MINOR_THIRDS = 4;
/** @param {number} x  @returns {[number, number]} */
export const torusPosition = (x) => [x % ROUND_MAJOR_THIRDS, x % ROUND_MINOR_THIRDS];
// The note at a place: a major thirds up and b minor thirds down from C
/** @param {number} a  @param {number} b  @returns {number} */
export const torusNote = (a, b) => up(up(0, 4 * a), -3 * b);
// The square a triad lies in: its root's place; it holds the major and the minor triad on that root (P of each other)
/** @param {number} root  @returns {[number, number]} */
export const torusCell = (root) => torusPosition(root);
// The mirror (pitch.reflect, triads.MIRRORS, mirror_of, mirror, mirror_augmented, home_mirror, flip_mirror; proved in
// spec/lean/MusicSpec/Mirror.lean). The mirror swapping a and b sends x to a + (b - x); it turns a chord upside down,
// major to minor, and commutes with every flip. With the home chord's root and fifth it is "negative harmony"
// One pair for each of the clock's mirrors: through each note from C to half the octave, and between it and the next
export const MIRRORS = /** @type {[number, number][]} */ ([...Array(N / 2).keys()].flatMap((k) => [[k, k], [k, up(k, 1)]]));
// The pair of MIRRORS that makes the same mirror as the one swapping a and b (the same image of C)
/** @param {number} a  @param {number} b  @returns {[number, number]} */
export const mirrorOf = (a, b) => /** @type {[number, number]} */ (MIRRORS.find(([x, y]) => reflect(x, y, 0) === reflect(a, b, 0)));
// A triad's mirror image: the image of its fifth is the new root, the other kind (with C and G: C -> Cm, Dm -> B♭)
/** @param {number} a  @param {number} b  @param {number} root  @param {"maj" | "min"} kind  @returns {Chord} */
export const mirror = (a, b, root, kind) => [reflect(a, b, chordNotes(root, kind)[2]), kind === "maj" ? "min" : "maj"];
// An augmented triad's mirror image, by its low note ([low, "aug"] of AUGMENTED)
/** @param {number} a  @param {number} b  @param {number} low  @returns {Chord} */
export const mirrorAugmented = (a, b, low) => /** @type {Chord} */ (AUGMENTED.find((c) => chordNotes(c[0], "aug").includes(reflect(a, b, low))));
// The mirror of a home chord: the one swapping its root and fifth
/** @param {number} root  @param {"maj" | "min"} kind  @returns {[number, number]} */
export const homeMirror = (root, kind) => [chordNotes(root, kind)[0], chordNotes(root, kind)[2]];
// The mirror a flip is at a triad: the one swapping the two notes it keeps (held), in the triad's order
/** @param {Flip} letter  @param {number} root  @param {"maj" | "min"} kind  @returns {[number, number]} */
export const flipMirror = (letter, root, kind) => /** @type {[number, number]} */ (held([root, kind], flip(root, kind, letter)));

// The diminished seventh chords between the P and R cycles (triads.DIMINISHED, OCTA, octa_notes, diminished, dim_region,
// dim_region_of, dim_ring, octa_neighbours, octa_steps, octa_path, octatonic, square_faces, edge, far; proved in
// spec/lean/MusicSpec/Octatonic.lean). As many as half steps in a minor third, each named by its low note: C°7, C♯°7, D°7
/** @typedef {[number, Kind | "dim7"]} OctaChord  a triad, or a diminished seventh chord [low, "dim7"] */
/** @type {OctaChord[]} */
export const DIMINISHED = [...Array(TABLES.qualities.dim7.tones[1]).keys()].map((k) => /** @type {OctaChord} */ ([k, "dim7"]));
/** @type {OctaChord[]} the ring's 27 chords: the triads, then the diminished seventh chords (triads.OCTA) */
export const OCTA = [...TRIAD_CHORDS, ...DIMINISHED];
/** @type {(a: OctaChord, b: OctaChord) => boolean} */
const sameOcta = (a, b) => a[0] === b[0] && a[1] === b[1];
// Its notes from the root or the low note up (C°7: C, E♭, F♯, A)
/** @param {OctaChord} c  @returns {number[]} */
export const octaNotes = (c) => (c[1] === "dim7" ? TABLES.qualities.dim7.tones.map((d) => up(c[0], d)) : chordNotes(c[0], c[1]));
// The diminished seventh chord that holds a note (A: C°7)
/** @param {number} x  @returns {OctaChord} */
export const diminished = (x) => /** @type {OctaChord} */ (DIMINISHED.find((d) => octaNotes(d).includes(x)));
// The triads that share two notes with a diminished seventh chord, its region (C°7: Cm, D, E♭m, F, F♯m, A♭, Am, B)
/** @param {number} low  @returns {Chord[]} */
export const dimRegion = (low) => {
  const four = octaNotes([low, "dim7"]);
  return TRIAD_CHORDS.filter((t) => chordNotes(...t).filter((x) => four.includes(x)).length === 2);
};
// The diminished seventh chord whose region holds a triad (C♯°7 for C, C°7 for Cm)
/** @param {Chord} t  @returns {OctaChord} */
export const dimRegionOf = (t) => /** @type {OctaChord} */ (DIMINISHED.find((d) => dimRegion(d[0]).some((u) => sameChord(u, t))));
// Each diminished seventh chord in turn from C°7, with the P and R cycle of its region's major triads (triads.dim_ring):
// C°7, D°7, C♯°7
/** @returns {[OctaChord, Chord[]][]} */
export function dimRing() {
  /** @type {[OctaChord, Chord[]][]} */
  const out = [];
  let d = DIMINISHED[0];
  while (!out.length || !sameOcta(d, out[0][0])) {
    const major = /** @type {Chord} */ (dimRegion(d[0]).find((t) => t[1] === "maj"));
    const c = cycle("P", "R", major[0], "maj");
    out.push([d, c]);
    d = dimRegionOf(/** @type {Chord} */ (c.find((t) => t[1] === "min")));
  }
  return out;
}
// The chords joined to c in the ring, in OCTA's order: from a triad its P, its R and its diminished seventh chord (C:
// Cm, Am, C♯°7), from a diminished seventh chord its region
/** @param {OctaChord} c  @returns {OctaChord[]} */
export function octaNeighbours(c) {
  if (c[1] === "dim7") return dimRegion(c[0]);
  const t = /** @type {Chord} */ (c), k = /** @type {"maj" | "min"} */ (t[1]);
  const near = [flip(t[0], k, "P"), flip(t[0], k, "R"), dimRegionOf(t)];
  return OCTA.filter((d) => near.some((e) => sameOcta(d, e)));
}
// The fewest lines of the ring between two chords, layer by layer (C to Am 1, C to Em 2 through C♯°7)
/** @param {OctaChord} a  @param {OctaChord} b  @returns {number} */
export function octaSteps(a, b) {
  const id = (/** @type {OctaChord} */ c) => c[0] + c[1], seen = new Set([id(a)]);
  let layer = [a], k = 0;
  while (!seen.has(id(b))) {
    layer = layer.flatMap(octaNeighbours).filter((d) => !seen.has(id(d)) && (seen.add(id(d)), true));
    k += 1;
  }
  return k;
}
// A shortest way from a to b round the ring, both ends included: each step the first neighbour one line nearer
// (triads.octa_path): C to Em is C, C♯°7, Em
/** @param {OctaChord} a  @param {OctaChord} b  @returns {OctaChord[]} */
export function octaPath(a, b) {
  const out = [a];
  while (!sameOcta(out[out.length - 1], b)) {
    const here = octaSteps(out[out.length - 1], b);
    out.push(/** @type {OctaChord} */ (octaNeighbours(out[out.length - 1]).find((d) => octaSteps(d, b) === here - 1)));
  }
  return out;
}
// The eight notes of a triad's P and R cycle, rising from C (C C♯ E♭ E F♯ G A B♭ for C)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {number[]} */
export const octatonic = (root, kind) =>
  [...new Set(cycle("P", "R", root, kind).flatMap((c) => chordNotes(...c)))].sort((a, b) => a - b);
// The faces of its square antiprism: the chords of the ring whose notes all lie in the eight, in OCTA's order; the
// cycle's eight triads and two diminished seventh chords (C: C, Cm, E♭, E♭m, F♯, F♯m, A, Am, C°7, C♯°7)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {OctaChord[]} */
export function squareFaces(root, kind) {
  const eight = octatonic(root, kind);
  return OCTA.filter((c) => octaNotes(c).every((x) => eight.includes(x)));
}
// Two notes of the cycle joined by an edge of the antiprism: both on a triad of the cycle, or a minor third apart on a
// diminished seventh chord (its sides, not its diagonals)
/** @param {number} x  @param {number} y  @param {number} root  @param {"maj" | "min"} kind  @returns {boolean} */
export function edge(x, y, root, kind) {
  const third = TABLES.qualities.dim7.tones[1];
  const onTriangle = squareFaces(root, kind).some((f) => f[1] !== "dim7" && octaNotes(f).includes(x) && octaNotes(f).includes(y));
  const onSquare = sameOcta(diminished(x), diminished(y)) && Math.min(between(x, y), between(y, x)) === third;
  return x !== y && (onTriangle || onSquare);
}
// The far chord of the cycle, four flips either way: the same kind a tritone away (C: F♯)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Chord} */
export const far = (root, kind) => [up(root, N / 2), kind];

