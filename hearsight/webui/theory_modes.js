/* Degrees, numerals, loops, modes, keys, line of fifths, scales, and scale network
   (theory.py, loop_shape.py, modes.py, scales.py, scale_network.py). Re-exported by theory.js. */

import { KINDS, MODES, N, NAMES, TABLES, between, degreeIn, reflect, up } from "./theory_tables.js";
import { chordNotes } from "./theory_triads.js";

/** @import { Chord, Key, Kind, Mixture, Mode, Reading, Shape } from "./theory_tables.js" */

// ---------------------------------------------------------------- scale chords and tendencies (theory.py)
// The distances that move the scale onto itself (theory.scale_moves)
/** @param {number[]} notes  @returns {number[]} */
function scaleMoves(notes) {
  if (!notes.length) return [];
  const first = Math.min(...notes);
  return [...new Set(notes.map((x) => between(first, x)))].filter((t) => notes.every((x) => notes.includes(up(x, t))))
    .sort((a, b) => a - b);
}
// A triad is listed when its third and fifth are two and four degrees up from its root, or when it is such a triad
// moved by one of the scale's own moves; by the root's distance above the tonic, then KINDS' order
/** @param {number} tonic  @param {number[]} scale  @returns {Chord[]} */
export function scaleTriads(tonic, scale) {
  const notes = [...new Set(scale)];
  const number = (/** @type {number} */ x) => degreeIn(x, tonic, notes)[1];
  const degreesUp = (/** @type {number} */ low, /** @type {number} */ high) => between(number(low), number(high), TABLES.roman.length);
  /** @type {Map<string, Chord>} */
  const listed = new Map();
  for (const root of notes) for (const kind of KINDS) {
    const [, third, fifth] = chordNotes(root, kind);
    if (notes.includes(third) && notes.includes(fifth) && degreesUp(root, third) === 2 && degreesUp(root, fifth) === 4) {
      for (const t of scaleMoves(notes)) listed.set(up(root, t) + kind, [up(root, t), kind]);
    }
  }
  return [...listed.values()].sort((a, b) => between(tonic, a[0]) - between(tonic, b[0]) || KINDS.indexOf(a[1]) - KINDS.indexOf(b[1]));
}
// The chords listed with a key shown (modes.key_triads): its scale's triads, then, when its leading tone is among the
// notes added beside the scale, the two of TABLES.raisedSeventh (the V and the vii°, whose root is the leading tone):
// A minor shown with G♯ added lists Am B° C Dm Em F G, E and G♯°, a minor key's nine; never C+
/** @param {number} tonic  @param {number[]} scale  @param {number[]} [added]  the added notes' pitch classes  @returns {Chord[]} */
export function keyChords(tonic, scale, added = []) {
  const listed = scaleTriads(tonic, scale), raised = TABLES.raisedSeventh;
  if (!added.includes(up(tonic, raised[raised.length - 1][0]))) return listed;
  for (const [d, kind] of raised) {
    const root = up(tonic, d);
    if (!listed.some((c) => c[0] === root && c[1] === kind)) listed.push([root, kind]);
  }
  return listed;
}
// The words in brackets after the notes added beside a scale (scales.added_words): with the form of minor they lean
// towards (scales.leans, in the key event), what that form raises and its name, from TABLES.leanWords ("leading tone,
// as in harmonic minor", "raised 6th and 7th, as in melodic minor"); with none, the notes' roles
/** @param {[number, string][]} added  [pitch class, role]  @param {string | null} [leans]  @returns {string} */
export function addedWords(added, leans = null) {
  if (leans) return `${TABLES.leanWords[leans]}, as in ${leans}`;
  return added.map(([, role]) => role).join(", ");
}

// ---------------------------------------------------------------- loops (loop_shape.py)
/** @type {(a: number, b: number) => boolean} */
export const strong = (a, b) => TABLES.strong.includes(between(a, b));
// Four roots, one per slot: the shape of their pattern of strong (1) and weak (0) moves, slot 1 to 2 first
/** @param {number[]} roots  @returns {Shape | null} */
export function shape(roots) {
  if (new Set(roots).size < 2) return null;
  return TABLES.shapes[roots.map((r, i) => (strong(r, roots[(i + 1) % roots.length]) ? "1" : "0")).join("")] || null;
}
// The strong moves (0, 1 or 2) in each of the three ways of pairing up four roots a b c d: a-b with c-d, a-c with b-d,
// a-d with b-c (loop_shape.pairings; named apart from triads.pairings, the voices' pairings above). A loop makes
// neighbours of two of them, and their two numbers give its kind (proved: spec/lean/MusicSpec/Orders.lean)
/** @param {number[]} roots  @returns {number[]} */
export function rootPairings(roots) {
  const [a, b, c, d] = roots, s = (/** @type {number} */ x, /** @type {number} */ y) => Number(strong(x, y));
  return [s(a, b) + s(c, d), s(a, c) + s(b, d), s(a, d) + s(b, c)];
}
// The three loops four roots (or anything else) a b c d can make, the first kept first: a b c d, a b d c, a c b d
// (loop_shape.reorderings); every other order is one of them read from another chord or backwards
/** @template T  @param {T[]} four  @returns {T[][]} */
export function reorderings(four) {
  const [a, b, c, d] = four;
  return [[a, b, c, d], [a, b, d, c], [a, c, b, d]];
}
// Tagg's positions: the chord j (from 0) of k chords between two home chords
/** @type {(k: number, j: number) => string[]} */
const excursion = (k, j) => [["outgoing", j === 0], ["medial", 0 < j && (j + 1 < k || k === 2)], ["incoming", j + 1 === k]]
  .filter(([, on]) => on).map(([p]) => /** @type {string} */ (p));
// Each entry's positions against the home root, in the cycle's order; [] each without the home root in the loop
/** @param {number[]} cycle  @param {number} home  @returns {string[][]} */
export function positions(cycle, home) {
  /** @type {string[][]} */
  const out = cycle.map(() => []);
  const n = cycle.length, start = cycle.indexOf(home);
  if (start < 0) return out;
  /** @type {number[]} */
  let away = [];
  const close = () => {
    const chords = [0];
    for (let t = 1; t < away.length; t++) chords.push(chords[t - 1] + (cycle[away[t]] !== cycle[away[t - 1]] ? 1 : 0));
    away.forEach((i, t) => { out[i] = excursion(chords[chords.length - 1] + 1, chords[t]); });
  };
  for (let t = 0; t < n; t++) {
    const i = (start + t) % n;
    if (cycle[i] === home) { close(); away = []; out[i] = ["home"]; } else away.push(i);
  }
  close();
  return out;
}
// Tagg's type of the two-chord shuttle between the home root and another (12 notes); null for none
/** @type {(home: number, other: number, minor?: boolean) => string | null} */
export const shuttle = (home, other, minor = false) =>
  (minor && between(home, other) === TABLES.aeolian ? "aeolian" : TABLES.shuttles[between(home, other)]);
// The line for a learner: each chord once from the home chord on, with its positions; two chords as a shuttle
/** @param {number[]} cycle  @param {number} home  @param {Record<number, string> | string[]} names  @param {boolean} [minor]
    @returns {string} */
export function positionsLine(cycle, home, names, minor = false) {
  const start = cycle.indexOf(home);
  if (start < 0) return "";
  const pos = positions(cycle, home), n = cycle.length, held = new Map();
  for (let t = 0; t < n; t++) {
    const i = (start + t) % n;
    held.set(cycle[i], new Set([...(held.get(cycle[i]) || []), ...pos[i]]));
  }
  if (held.size === 2) {
    const other = [...held.keys()].find((r) => r !== home), kind = shuttle(home, other, minor);
    const what = kind ? ("aeiou".includes(kind[0]) ? "an " : "a ") + kind + " shuttle" : "a shuttle with no type name";
    return names[home] + " home ↔ " + names[other] + ": " + what;
  }
  return [...held].map(([r, ps]) => names[r] + " " + ["home", "outgoing", "medial", "incoming"].filter((p) => ps.has(p))
    .join(" and ")).join(" · ");
}

// ---------------------------------------------------------------- modes (modes.py)
export const mode = (/** @type {string} */ name) => /** @type {Mode} */ (MODES.find((m) => m.name === name));   // one of the 7
/** @type {(home: number, name: string) => Chord[]} */
export const modeChords = (home, name) => mode(name).steps.map((d, k) => [up(home, d), mode(name).kinds[k]]);
/** @type {(heard: number[], home: number) => string[]} */
export const fits = (heard, home) => MODES.filter((m) => heard.every((x) => m.steps.includes(between(home, x)))).map((m) => m.name);
// Where a mirror sends a mode on `home` (modes.mirror_mode): the mirrored home note and the mode of the mirrored
// notes from there (BRIGHTNESS read backwards: C major with C and G goes to G Phrygian, the notes of C minor)
/** @param {number} a  @param {number} b  @param {number} home  @param {string} name  @returns {[number, string]} */
export function mirrorMode(a, b, home, name) {
  const image = reflect(a, b, home);
  return [image, fits(mode(name).steps.map((d) => reflect(a, b, up(home, d))), image)[0]];
}
// The mode the notes of a mode on `home` make read from `root`, one of them, or null (modes.mode_from: D in C major,
// Dorian)
/** @param {number} home  @param {string} name  @param {number} root  @returns {string | null} */
export function modeFrom(home, name, root) {
  const own = mode(name).steps.map((d) => up(home, d));
  return own.includes(root) ? fits(own, root)[0] : null;
}
// The mode the mirrored notes make on the same home note, or null when it is not among them (modes.same_home_mode:
// C major with C and G, minor; with C and C♯, null)
/** @param {number} a  @param {number} b  @param {number} home  @param {string} name  @returns {string | null} */
export const sameHomeMode = (a, b, home, name) => modeFrom(reflect(a, b, home), mirrorMode(a, b, home, name)[1], home);
// The mirrored notes read from the twin of the home chord: its root (the image of the home chord's fifth) and mode
// (modes.home_chord_mirror: major and minor swap, Mixolydian and Dorian, Lydian and Phrygian, Locrian stays)
/** @param {number} a  @param {number} b  @param {number} home  @param {string} name  @returns {[number, string]} */
export function homeChordMirror(a, b, home, name) {
  const [r, k] = modeChords(home, name)[0], root = reflect(a, b, chordNotes(r, k)[2]), [image, to] = mirrorMode(a, b, home, name);
  return [root, /** @type {string} */ (modeFrom(image, to, root))];
}
// How far outside a mode on `home` a chord is borrowed from, along the order of brightness (modes.borrowing): 0 for a
// chord of the mode, the signed steps to the nearest mode holding its notes (darker negative), null when none does
/** @param {Chord} chord  @param {number} home  @param {string} name  @returns {number | null} */
export const borrowing = (chord, home, name) => borrowingNotes(chordNotes(chord[0], chord[1]), home, name);
// borrowing for any chord, by its notes: Fm7 in C major -3, Bø7 0, B♭7 -1 (modes.borrowing_notes)
/** @param {number[]} heard  @param {number} home  @param {string} name  @returns {number | null} */
export function borrowingNotes(heard, home, name) {
  const run = fits(heard, home).map((m) => MODES.findIndex((x) => x.name === m));
  if (!run.length) return null;
  const at = MODES.findIndex((x) => x.name === name), lo = Math.min(...run), hi = Math.max(...run);
  return run.includes(at) ? 0 : lo > at ? lo - at : hi - at;
}
// The loop moved `by` notes along the mode's scale (modes.slide, diatonic transposition), or null when a chord is not
// one of the mode's
/** @param {Chord[]} loop  @param {number} home  @param {string} name  @param {number} by  @returns {Chord[] | null} */
export function slide(loop, home, name, by) {
  const own = modeChords(home, name), at = loop.map((c) => own.findIndex((o) => same(o, c)));
  if (at.some((i) => i < 0)) return null;
  return at.map((i) => own[(((i + by) % own.length) + own.length) % own.length]);
}
/** @type {(a: Chord, b: Chord) => boolean} */
const same = (a, b) => a[0] === b[0] && a[1] === b[1];

// ---------------------------------------------------------------- keys and modes (modes.py, spec/lean/MusicSpec/ModeChain.lean)
// A window of `size` notes in a row up the chain of `generator` on a clock of `clock` notes, from the `start`-th
// (modes.chain): the fifth, 7 notes, from 11, is the major scale in fifths F C G D A E B. One step along changes one note
/** @type {(generator: number, size: number, start: number, clock?: number) => number[]} */
export const chain = (generator, size, start, clock = N) => [...Array(size).keys()].map((j) => up(0, generator * (start + j), clock));
// One step along the chain: the note that leaves and the note that comes (modes.chain_step)
/** @type {(generator: number, size: number, start: number, clock?: number) => [number, number]} */
export const chainStep = (generator, size, start, clock = N) => [chain(generator, 1, start, clock)[0], chain(generator, 1, start + size, clock)[0]];
const brightness = (/** @type {string} */ name) => MODES.findIndex((m) => m.name === name);
// The mode `by` steps brighter on the same home note (darker for `by` negative), or null past either end (modes.brighter)
/** @type {(name: string, by?: number) => string | null} */
export const brighter = (name, by = 1) => { const at = brightness(name) + by; return at >= 0 && at < MODES.length ? MODES[at].name : null; };
// The notes that differ between two modes on one home note, scale step by scale step: [in `name`, in `other`]
// (modes.changed: major to Mixolydian [[11, 10]])
/** @type {(name: string, other: string) => [number, number][]} */
export const changed = (name, other) => mode(name).steps.map((a, k) => /** @type {[number, number]} */ ([a, mode(other).steps[k]])).filter(([a, b]) => a !== b);
// The two modes the others are heard against (modes.REFERENCES): minor and major
export const REFERENCES = TABLES.modeTables.references;
// A mode's characteristic note above the home note: the one it changes from its neighbour towards the nearer of
// major and minor (modes.characteristic: Lydian 6, Mixolydian 10, Dorian 9, Phrygian 1, Locrian 6); null for those two
/** @param {string} name  @returns {number | null} */
export function characteristic(name) {
  if (REFERENCES.includes(name)) return null;
  const at = brightness(name), refs = REFERENCES.map(brightness);
  const toward = refs.reduce((best, r) => (Math.abs(r - at) < Math.abs(best - at) ? r : best));
  return changed(name, MODES[at + (toward > at ? 1 : -1)].name)[0][0];
}
// The mode's major and minor chords holding its characteristic note, in the order of its notes (modes.characteristic_chords)
/** @param {number} home  @param {string} name  @returns {Chord[]} */
export function characteristicChords(home, name) {
  const note = characteristic(name);
  return note === null ? [] : modeChords(home, name).filter((c) => c[1] !== "dim" && chordNotes(c[0], c[1]).includes(up(home, note)));
}
// The mode's notes read from each of them, in the order of its scale: the note and its mode (modes.relatives)
/** @type {(home: number, name: string) => [number, string][]} */
export const relatives = (home, name) => mode(name).steps.map((d) => /** @type {[number, string]} */ ([up(home, d), modeFrom(home, name, up(home, d))]));
// A loop read as one mode on `home` or a mixture (modes.mixture): each chord its notes, root first; the modes holding
// each, how many each mode holds, the pure modes, the mode read (most chords, then most on the home note, then nearest
// `prefer`, then darker), each chord's borrowing and the mode it comes from
/** @param {number[][]} loop  @param {number} home  @param {string} prefer  @returns {Mixture} */
export function mixture(loop, home, prefer) {
  const held = loop.map((c) => fits(c, home));
  const counts = MODES.map((m) => held.filter((h) => h.includes(m.name)).length);
  const onHome = MODES.map((m) => held.filter((h, i) => loop[i].length > 0 && loop[i][0] === home && h.includes(m.name)).length);
  const near = brightness(prefer);
  const key = (/** @type {number} */ m) => [-counts[m], -onHome[m], Math.abs(m - near), m];
  const less = (/** @type {number[]} */ a, /** @type {number[]} */ b) => { const i = a.findIndex((x, j) => x !== b[j]); return i >= 0 && a[i] < b[i]; };
  const at = MODES.reduce((best, _, m) => (less(key(m), key(best)) ? m : best), 0), name = MODES[at].name;
  const borrowed = loop.map((c) => borrowingNotes(c, home, name));
  return { held, counts, pure: fits([...new Set(loop.flat())], home), mode: name, borrowed,
    source: borrowed.map((b) => (b === null ? null : MODES[at + b].name)) };
}
// The loops of the guide's figure "A loop read as one mode or a mixture" (modes.MIXTURE_LOOPS): numerals, and chords as
// [distance above the home note, shape]
export const MIXTURE_LOOPS = TABLES.modeTables.mixtureLoops;
// The page's pairs of loops, a verse and a chorus by their numerals (modes.SECTION_PAIRS): [name, verse, chorus]
export const SECTION_PAIRS = TABLES.modeTables.sectionPairs;
// The five pentatonic-triad structures by their numerals (modes.PENTATONIC_TRIADS): [name, numerals]
export const PENTATONIC_TRIADS = TABLES.modeTables.pentatonicTriads;

// ---------------------------------------------------------------- the line of fifths (modes.py, spec/lean/MusicSpec/LineOfFifths.lean)
// The windows a note may be placed in, home note at 0 (modes.LINE_LOWS: the three holding major and minor, -4 to +5,
// and the one reading ♭VI as ♯V, -3 to +8, last), and the strip's own (LINE_LOW, ♭II to ♯IV); on 12 notes with the fifth
export const LINE_LOWS = TABLES.modeTables.lineLows;
export const LINE_LOW = TABLES.modeTables.lineLow;
// The position of the note `d` above the home note in the window of `clock` positions from `low`: the first k there
// with k generators landing on it, or null (modes.line_position: E +4, B♭ -2 on C)
/** @type {(d: number, low: number, generator?: number, clock?: number) => number | null} */
export function linePosition(d, low, generator = TABLES.fifth, clock = N) {
  for (let k = low; k < low + clock; k++) if (chain(generator, 1, k, clock)[0] === up(0, d, clock)) return k;
  return null;
}
// The scale degree at position k of the line, spelled along it: IV I V II VI III VII from -1 to +5, a sharp more every
// seven positions up, a flat more every seven down (modes.line_degree: ♯IV at +6, ♭V at -6)
/** @type {(k: number) => string} */
export function lineDegree(k) {
  const size = TABLES.roman.length, sharps = Math.floor((k + 1) / size);   // seven degrees; a fifth is four steps
  return (sharps > 0 ? "♯".repeat(sharps) : "♭".repeat(-sharps)) + TABLES.roman[up(0, 4 * k, size)];
}
// The window the notes `ds` (steps above the home note) are placed in, among `lows`: the fewest positions outside
// `inside` (a mode's window, when given), then the narrowest span with the home note, then nearest `prefer`, then the
// lower (modes.line_low)
/** @type {(ds: number[], lows?: number[], prefer?: number, generator?: number, clock?: number, inside?: [number, number] | null) => number} */
export function lineLow(ds, lows = LINE_LOWS, prefer = LINE_LOW, generator = TABLES.fifth, clock = N, inside = null) {
  const key = (/** @type {number} */ low) => {
    const ks = [0, ...ds.filter((d) => up(0, d, clock) !== 0).map((d) => linePosition(d, low, generator, clock)).filter((k) => k !== null)];
    const out = inside ? new Set(ks.filter((k) => k < inside[0] || k > inside[1])).size : 0;
    return [out, Math.max(...ks) - Math.min(...ks), Math.abs(low - prefer), low];
  };
  return lows.reduce((best, low) => { const a = key(low), b = key(best), i = a.findIndex((x, j) => x !== b[j]); return i >= 0 && a[i] < b[i] ? low : best; });
}
// The distinct positions of the home note (0) and `ds` in that window, low to high (modes.line_place)
/** @type {(ds: number[], lows?: number[], prefer?: number, generator?: number, clock?: number, inside?: [number, number] | null) => number[]} */
export function linePlace(ds, lows = LINE_LOWS, prefer = LINE_LOW, generator = TABLES.fifth, clock = N, inside = null) {
  const low = lineLow(ds, lows, prefer, generator, clock, inside);
  const ks = new Set([0, ...ds.filter((d) => up(0, d, clock) !== 0).map((d) => linePosition(d, low, generator, clock)).filter((k) => k !== null)]);
  return /** @type {number[]} */ ([...ks]).sort((a, b) => a - b);
}
// The centre of gravity of positions, their mean, as [numerator, denominator] in lowest terms (modes.line_centre)
/** @param {number[]} ks  @returns {[number, number]} */
export function lineCentre(ks) {
  /** @type {(a: number, b: number) => number} */
  const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
  const s = ks.reduce((a, b) => a + b, 0), g = gcd(s, ks.length) || 1;
  return [s / g, ks.length / g];
}
// A mode's seven notes on the line: [lowest, highest], Locrian [-6, 0] to Lydian [0, 6] (modes.mode_window)
/** @type {(name: string) => [number, number]} */
export const modeWindow = (name) => [brightness(name) - (MODES.length - 1), brightness(name)];
// Major and minor together, ♭VI to VII (modes.SUPERMODE)
/** @type {[number, number]} */
export const SUPERMODE = [modeWindow("minor")[0], modeWindow("major")[1]];
// The modes whose window holds the positions lo to hi, darkest first (modes.line_windows)
/** @type {(lo: number, hi: number) => string[]} */
export const lineWindows = (lo, hi) => MODES.filter((m) => modeWindow(m.name)[0] <= lo && hi <= modeWindow(m.name)[1]).map((m) => m.name);
// The positions outside the mode's window, low to high, with how far past its end, negative past the flat end
// (modes.line_outside)
/** @type {(ks: number[], name: string) => [number, number][]} */
export function lineOutside(ks, name) {
  const [lo, hi] = modeWindow(name);
  return ks.slice().sort((a, b) => a - b).filter((k) => k < lo || k > hi).map((k) => /** @type {[number, number]} */ ([k, k < lo ? k - lo : k - hi]));
}
// The roots' places (each chord's first position) when they fill a stretch of the line with no gap, at least
// ROOT_RUN of them: [lowest, highest], else null (modes.root_run)
export const ROOT_RUN = 3;
/** @type {(chords: (number | null)[][]) => [number, number] | null} */
export function rootRun(chords) {
  const roots = [...new Set(chords.filter((c) => c.length && c[0] !== null).map((c) => /** @type {number} */ (c[0])))];
  if (roots.length < ROOT_RUN) return null;
  const lo = Math.min(...roots), hi = Math.max(...roots);
  return roots.length === hi - lo + 1 ? [lo, hi] : null;
}
// The pairs of positions seven apart (a degree of a seven-note scale in two forms), low to high (modes.two_forms)
/** @type {(ks: number[]) => [number, number][]} */
export function twoForms(ks) {
  const size = TABLES.roman.length, has = new Set(ks);
  return [...has].sort((a, b) => a - b).filter((k) => has.has(k + size)).map((k) => /** @type {[number, number]} */ ([k, k + size]));
}
// A loop on the line of fifths (modes.line_reading): the mode read (mixture), the window (placed to agree with it),
// each chord's positions, the span, the centre of gravity [numerator, denominator], the modes holding the span, the
// positions outside the mode's window, inside major and minor or not, the roots' run, the degrees in two forms
/** @param {number[][]} loop  @param {number} home  @param {string} prefer */
export function lineReading(loop, home, prefer) {
  const ds = loop.flat().map((x) => between(home, x)), name = mixture(loop, home, prefer).mode, w = modeWindow(name);
  const low = lineLow(ds, LINE_LOWS, LINE_LOW, TABLES.fifth, N, w), ks = linePlace(ds, LINE_LOWS, LINE_LOW, TABLES.fifth, N, w);
  const span = /** @type {[number, number]} */ ([ks[0], ks[ks.length - 1]]);
  const chords = loop.map((c) => c.map((x) => linePosition(between(home, x), low)));
  return { low, chords, span, centre: lineCentre(ks), fits: lineWindows(...span), mode: name, outside: lineOutside(ks, name),
    supermode: SUPERMODE[0] <= span[0] && span[1] <= SUPERMODE[1], roots: rootRun(chords), forms: twoForms(ks) };
}
// ---------- How near another key is (modes.py, the same section; the page of keys, "How near is another key?") ----------
// Three measures side by side, never merged: the line of fifths (ours), F. Lerdahl's regional distances as he prints
// them (Tonal Pitch Space, 2001, p. 69) and C. Krumhansl and E. Kessler's correlations as R. Cohn quotes them (2007,
// p. 111; second hand). A key: its tonic and whether it is minor (natural minor). The tables come from the Python.
// Lerdahl's Δ from I to each region, his order: [numeral, distance of the tonic above I, minor, Δ] (LERDAHL_REGIONS)
export const LERDAHL_REGIONS = TABLES.modeTables.lerdahlRegions;
// The correlations Cohn quotes from C major, in thousandths: [distance above the major home, minor, r × 1000]
export const KK_QUOTED = TABLES.modeTables.kkQuoted;
// Lerdahl's column of the same example, for the same keys (COHN_LERDAHL)
export const COHN_LERDAHL = TABLES.modeTables.cohnLerdahl;
/** The key's seven notes, the major scale or natural minor (modes.key_scale) @type {(tonic: number, minor: boolean) => number[]} */
export const keyScale = (tonic, minor) => mode(minor ? "minor" : "major").steps.map((d) => up(tonic, d));
/** The tonic of the major key with the same notes (modes.key_parent) @type {(tonic: number, minor: boolean) => number} */
export function keyParent(tonic, minor) {
  const own = keyScale(tonic, minor);
  return /** @type {number} */ (own.find((n) => keyScale(n, false).every((x) => own.includes(x))));
}
/** How many places the key's window moves on the line of fifths from the home key's, -5 to +6 (modes.key_move)
 * @type {(home: number, homeMinor: boolean, tonic: number, minor: boolean) => number} */
export const keyMove = (home, homeMinor, tonic, minor) =>
  /** @type {number} */ (linePosition(between(keyParent(home, homeMinor), keyParent(tonic, minor)), LINE_LOW));
/** How many notes the two keys' scales share (modes.shared_notes)
 * @type {(home: number, homeMinor: boolean, tonic: number, minor: boolean) => number} */
export const sharedNotes = (home, homeMinor, tonic, minor) => {
  const other = keyScale(tonic, minor);
  return keyScale(home, homeMinor).filter((x) => other.includes(x)).length;
};
/** The pivot chords: the home key's triads that are also triads of the other key, in the home key's order; 7, 4, 2,
 * then none as the window moves 0, 1, 2, 3 or more places (modes.shared_chords)
 * @type {(home: number, homeMinor: boolean, tonic: number, minor: boolean) => [number, string][]} */
export const sharedChords = (home, homeMinor, tonic, minor) => {
  const other = modeChords(tonic, minor ? "minor" : "major");
  return /** @type {[number, string][]} */ (modeChords(home, homeMinor ? "minor" : "major").filter(([r, k]) => other.some(([r2, k2]) => r2 === r && k2 === k)));
};
/** Lerdahl's Δ from a major home as printed; null from a minor home (modes.lerdahl_distance)
 * @type {(home: number, homeMinor: boolean, tonic: number, minor: boolean) => number | null} */
export function lerdahlDistance(home, homeMinor, tonic, minor) {
  if (homeMinor) return null;
  const d = between(home, tonic), r = LERDAHL_REGIONS.find((x) => x[1] === d && x[2] === minor);
  return r ? r[3] : null;
}
/** The correlation Cohn quotes, in thousandths, read both ways; null where none is quoted (modes.kk_correlation)
 * @type {(home: number, homeMinor: boolean, tonic: number, minor: boolean) => number | null} */
export function kkCorrelation(home, homeMinor, tonic, minor) {
  const find = (/** @type {number} */ d, /** @type {boolean} */ m) => { const q = KK_QUOTED.find((x) => x[0] === d && x[1] === m); return q ? q[2] : null; };
  if (!homeMinor) return find(between(home, tonic), minor);
  return minor ? null : find(between(tonic, home), true);
}
// What a loop of four chords, one per slot, is to the home chord of the mode `name` on `home`; null without a shape
/** @param {Chord[]} loop  @param {number} home  @param {string} name  @returns {Reading | null} */
export function reading(loop, home, name) {
  const sh = loop.length === 4 ? shape(loop.map((c) => c[0])) : null;
  if (!sh) return null;
  const own = modeChords(home, name), isOwn = (/** @type {Chord} */ c) => own.some((o) => same(o, c));
  const rests = loop.filter((c, i) => sh.roles[i] === "destination");
  const at = loop.findIndex((c) => same(c, own[0]));
  const heard = [...new Set([home, ...loop.flatMap((c) => chordNotes(c[0], c[1]))])];
  const fitting = fits(heard, home);
  return { rests: rests.map((c) => between(home, c[0])), rests_in_mode: rests.length ? rests.every(isOwn) : null,
    home: at < 0 ? null : sh.roles[at], way_home: at < 0 ? null : TABLES.moves[between(loop[(at + 3) % 4][0], home)],
    outside: loop.filter((c) => !isOwn(c)).length, fits: fitting, pinned: fitting.length === 1 && fitting[0] === name,
    shape: sh };
}
// A key for the on-screen Exquis (docs/guide_exquis.js): its tonic, its scale, its 12 note names, its name
/** @param {number} tonic  @param {string} name  @returns {Key} */
export function key(tonic, name) {
  const names = NAMES[name][tonic];
  return { tonic, scale: mode(name).steps.map((d) => up(tonic, d)), names, label: names[tonic] + " " + name };
}

// ---------------------------------------------------------------- a scale named (scales.py)
// The name in TABLES.scales (scales.SCALES) of the scale made of `notes` above `tonic`, the tonic counted among them
// (scales.named), or null
/** @param {number} tonic  @param {number[]} notes  @returns {string | null} */
export function scaleName(tonic, notes) {
  const held = [...new Set([0, ...notes.map((p) => between(tonic, p))])].sort((a, b) => a - b).join();
  return Object.keys(TABLES.scales).find((n) => [...TABLES.scales[n]].sort((a, b) => a - b).join() === held) ?? null;
}
// The name in TABLES.symmetric (scales.SYMMETRIC) of the symmetric scale `notes` make above `tonic`, the tonic counted
// among them (scales.symmetric_named), or null: a cycle's notes on one of its roots
/** @param {number} tonic  @param {number[]} notes  @returns {string | null} */
export function symmetricName(tonic, notes) {
  const held = [...new Set([0, ...notes.map((p) => between(tonic, p))])].sort((a, b) => a - b).join();
  return Object.keys(TABLES.symmetric).find((n) => TABLES.symmetric[n].join() === held) ?? null;
}
// The key the on-screen Exquis shows for a scale read from the keyboard's own display (a rule of the page, without a
// Python function: docs/proofs.html, "Proved, tested, or neither"): a mode's key as key() gives it; another named scale spelled as the
// minor or major key on its tonic (by its third) and named ("A harmonic minor"); a set with no name the same, its
// degrees for a name ("C (1 ♭2 2 ♭3 3 4 ♯4 5 ♭6 6 ♭7 7)", the chromatic scale). The tonic is among the notes, upward.
/** @param {number} tonic  @param {number[]} notes  @returns {Key} */
export function keyOfScale(tonic, notes) {
  const steps = [...new Set([0, ...notes.map((p) => between(tonic, p))])].sort((a, b) => a - b);
  const name = scaleName(tonic, notes);
  const spelling = name && MODES.some((m) => m.name === name) ? name : steps.includes(3) && !steps.includes(4) ? "minor" : "major";
  const names = NAMES[spelling][tonic];
  const label = names[tonic] + " " + (name || `(${steps.map((d) => TABLES.degrees[d]).join(" ")})`);
  return { tonic, scale: steps.map((d) => up(tonic, d)), names, label };
}

// ---------------------------------------------------------------- the scale network (scale_network.py)
// Four families of seven-note scales, twelve copies each, any note home: 336 places, and the moves between them.
// A place is {family, tonic, degree}: the family's first mode on `tonic` holds the notes, its note `degree` steps up
// is home. Tables for 12 notes to the octave (TABLES.scaleNetwork, from the Python).
/** @typedef {{family: string, tonic: number, degree: number}} Place  a mode of one family on one home note */
/** @typedef {{from: number, to: number, place: Place}} NoteMove  one note moved a half step, and the place reached */
const SN = TABLES.scaleNetwork, SN_SIZE = 7;
const snFirst = (/** @type {string} */ family) => /** @type {number[]} */ (SN.families[family]);
export const scaleNetwork = {
  FAMILIES: /** @type {string[]} */ (Object.keys(SN.families)),
  /** @param {Place} p  @returns {number[]}  the seven notes, rising from the tonic */
  notes: (p) => snFirst(p.family).map((d) => up(p.tonic, d)),
  /** @param {Place} p */
  home: (p) => up(p.tonic, snFirst(p.family)[p.degree]),
  /** @param {string} family  @param {number} degree  @returns {number[]} */
  modeSteps(family, degree) {
    const first = snFirst(family);
    return [...Array(SN_SIZE).keys()].map((k) => between(first[degree], first[(degree + k) % SN_SIZE]));
  },
  /** @param {Place} p  @returns {string} */
  modeName: (p) => SN.modeNames[p.family][p.degree],
  /** @param {string} family  @param {number} degree */
  brightness: (family, degree) => scaleNetwork.modeSteps(family, degree).reduce((a, b) => a + b, 0),
  /** @param {string} family  @returns {number[]}  the degrees from the darkest mode to the brightest */
  brighter: (family) => [...Array(SN_SIZE).keys()].sort((a, b) =>
    scaleNetwork.brightness(family, a) - scaleNetwork.brightness(family, b) || a - b),
  /** @param {number[]} held  @param {number} at  @returns {Place | null} */
  placeOf(held, at) {
    const key = [...new Set(held)].sort((a, b) => a - b).join();
    if (!held.includes(at)) return null;
    for (const family of scaleNetwork.FAMILIES) for (let t = 0; t < TABLES.clock; t++) {
      const p = { family, tonic: t, degree: 0 };
      if ([...scaleNetwork.notes(p)].sort((a, b) => a - b).join() === key) return { family, tonic: t, degree: snFirst(family).indexOf(between(t, at)) };
    }
    return null;
  },
  /** @param {Place} p  @param {number} by */
  degreeMove: (p, by) => ({ family: p.family, tonic: p.tonic, degree: ((p.degree + by) % SN_SIZE + SN_SIZE) % SN_SIZE }),
  /** @param {Place} p  @param {number} by */
  transpose: (p, by) => ({ family: p.family, tonic: up(p.tonic, by), degree: p.degree }),
  /** @param {Place} p  @returns {NoteMove[]}  from home up, up before down */
  oneNote(p) {
    const held = scaleNetwork.notes(p), at = scaleNetwork.home(p), steps = scaleNetwork.modeSteps(p.family, p.degree);
    /** @type {NoteMove[]} */
    const found = [];
    for (const s of steps) {
      const x = up(at, s);
      for (const d of [1, -1]) {
        const y = up(x, d);
        if (held.includes(y)) continue;
        const place = scaleNetwork.placeOf(held.map((n) => (n === x ? y : n)), x === at ? y : at);
        if (place) found.push({ from: x, to: y, place });
      }
    }
    return found;
  },
  /** @param {Place} p  @returns {{tones: number[], quality: string | null}} */
  homeChord(p) {
    const s = scaleNetwork.modeSteps(p.family, p.degree), tones = [s[0], s[2], s[4], s[6]];
    return { tones, quality: SN.sevenths[tones.join()] ?? null };
  },
  /** @param {Place} a  @param {Place} b */
  notesChanged: (a, b) => { const nb = scaleNetwork.notes(b); return scaleNetwork.notes(a).filter((n) => !nb.includes(n)).length; },
};

