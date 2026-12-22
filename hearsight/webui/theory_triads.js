/* Triads, flips (P, L, R, S, N, H, R′), cycles, tours, and voice leading (triads.py).
   Re-exported by theory.js. */

import { N, TABLES, between, numeral, up } from "./theory_tables.js";

/** @import { Chord, Flip, Kind, More, Near, Sharing } from "./theory_tables.js" */

// ---------------------------------------------------------------- triads and flips
/** @type {(root: number, kind: Kind) => number[]} */
export const chordNotes = (root, kind) => TABLES.triads[kind].map((d) => up(root, d));
/** @type {(names: string[], root: number, kind: Kind) => string} */
export const chordName = (names, root, kind) => names[root] + TABLES.quality[kind];
/** @param {number} root  @param {"maj" | "min"} kind  @param {Flip} letter  @returns {Chord} */
export function flip(root, kind, letter) {
  const [d, to] = TABLES.flips[kind][letter];
  return [up(root, d), to];
}
// The cycle two flips walk from a major or minor triad, first flip first, until it comes back (triads.cycle): P and L
// 6 chords, P and R 8, L and R all 24
/** @param {Flip} first  @param {Flip} second  @param {number} root  @param {"maj" | "min"} kind  @returns {Chord[]} */
export function cycle(first, second, root, kind) {
  /** @type {Chord[]} */
  const met = [[root, kind]];
  let t = flip(root, kind, first);
  while (t[0] !== root || t[1] !== kind) {
    met.push(t);
    t = flip(t[0], /** @type {"maj" | "min"} */ (t[1]), (met.length - 1) % 2 ? second : first);
  }
  return met;
}
// The cycles of two flips that hold the 24 triads, each from the first triad not met yet, C, Cm, C♯... (triads.cycles)
/** @param {Flip} first  @param {Flip} second  @returns {Chord[][]} */
export function cycles(first, second) {
  /** @type {Chord[][]} */
  const split = [];
  for (let r = 0; r < N; r++) for (const k of /** @type {("maj" | "min")[]} */ (["maj", "min"]))
    if (!split.some((c) => c.some(([x, y]) => x === r && y === k))) split.push(cycle(first, second, r, k));
  return split;
}
// The notes of chord a that chord b holds too, and those it has not, in a's order (triads.held and leaving)
/** @type {(a: Chord, b: Chord) => number[]} */
export const held = (a, b) => chordNotes(...a).filter((x) => chordNotes(...b).includes(x));
/** @type {(a: Chord, b: Chord) => number[]} */
export const leaving = (a, b) => chordNotes(...a).filter((x) => !chordNotes(...b).includes(x));

// ---------------------------------------------------------------- three more flips; the augmented triads between the cycles
// Open Music Theory, "Neo-Riemannian Triadic Progressions", pp. 512-522 (the names, the closeness in half steps, the
// Weitzmann regions, the Cube Dance); the rules are triads.py's, proved in spec/lean/MusicSpec/Augmented.lean.
// S, N or H of a major or minor triad: its chain of P, L, R, first flip first (S: C, Em, E, C♯m)
/** @param {number} root  @param {"maj" | "min"} kind  @param {More} letter  @returns {Chord} */
export function more(root, kind, letter) {
  /** @type {Chord} */
  let t = [root, kind];
  for (const f of TABLES.chains[letter]) t = flip(t[0], /** @type {"maj" | "min"} */ (t[1]), f);
  return t;
}
// R′ of a major or minor triad: its chain of three flips (triads.R_prime, R_PRIME_CHAIN): C to Gm, keeping G. R′ and
// sharing below are proved in spec/lean/MusicSpec/Sharing.lean.
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Chord} */
export function rPrime(root, kind) {
  /** @type {Chord} */
  let t = [root, kind];
  for (const f of TABLES.primeChain) t = flip(t[0], /** @type {"maj" | "min"} */ (t[1]), f);
  return t;
}
// The 12 triads that share a note with one (triads.sharing): its flips P, L, R (two notes kept, a side of its triangle),
// then by its root, third and fifth in turn the three that keep that note alone, the one of the other kind (N, S, R′)
// first, then the two of its kind in TRIAD_CHORDS' order, each named by its word of two flips. From C: Cm P, Em L, Am R,
// Fm N, F RL, A♭ PL, C♯m S, E LP, A RP, Gm R′, E♭ PR, G LR. The words reach chords keeping one note on 12 notes only.
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Sharing[]} */
export function sharing(root, kind) {
  /** @type {Flip[]} */
  const flips = ["P", "L", "R"];
  /** @type {(t: Chord, f: Flip) => Chord} */
  const step = (t, f) => flip(t[0], /** @type {"maj" | "min"} */ (t[1]), f);
  /** @type {(c: string) => Chord} */
  const corner = (c) => (c in TABLES.chains ? more(root, kind, /** @type {More} */ (c)) : rPrime(root, kind));
  /** @type {[string, Chord][]} */
  const moves = [...flips.map((f) => /** @type {[string, Chord]} */ ([f, step([root, kind], f)])),
    ...TABLES.corners.map((c) => /** @type {[string, Chord]} */ ([c, corner(c)])),
    ...flips.flatMap((a) => flips.filter((b) => b !== a).map((b) => /** @type {[string, Chord]} */ ([a + b, step(step([root, kind], a), b)])))];
  const own = chordNotes(root, kind), at = (/** @type {Chord} */ c) => TRIAD_CHORDS.findIndex((t) => sameChord(t, c));
  const found = moves.map(([name, chord]) => ({ chord, kept: held([root, kind], chord), name }));
  /** @type {(s: Sharing) => number[]} */
  const order = (s) => [-s.kept.length, s.kept.length === 1 ? own.indexOf(s.kept[0]) : -1, Number(s.chord[1] === kind),
    s.kept.length === 1 ? at(s.chord) : 0];
  // Array sort keeps the order above among equals: P, L, R
  return found.sort((a, b) => { const x = order(a), y = order(b), i = x.findIndex((v, j) => v !== y[j]); return i < 0 ? 0 : x[i] - y[i]; });
}
/** @type {Chord[]} the 24 major and minor triads, C, Cm, C♯, C♯m... (triads.TRIADS) */
export const TRIAD_CHORDS = [...Array(N).keys()].flatMap((r) => [/** @type {Chord} */ ([r, "maj"]), /** @type {Chord} */ ([r, "min"])]);
// As many augmented triads as half steps in a major third (the augmented triad's own step), each named by its low note
/** @type {Chord[]} */
export const AUGMENTED = [...Array(TABLES.triads.aug[1]).keys()].map((k) => /** @type {Chord} */ ([k, "aug"]));
/** @type {Chord[]} the Cube Dance's 28 chords: the triads, then the augmented triads (triads.DANCE) */
export const DANCE = [...TRIAD_CHORDS, ...AUGMENTED];
/** @type {(a: Chord, b: Chord) => boolean} */
export const sameChord = (a, b) => a[0] === b[0] && a[1] === b[1];
// Chords of any size (triads.step, pairings, steps_apart, largest_apart, voices; the same size proved in
// spec/lean/MusicSpec/Shapes.lean for every clock). How far one voice goes from x to y, the shorter way round
/** @param {number} x  @param {number} y  @returns {number} */
export const step = (x, y) => Math.min(between(x, y), between(y, x));
// Every order of a list, in itertools' order (permutations)
/** @template T  @param {T[]} xs  @returns {T[][]} */
const orders = (xs) => (xs.length < 2 ? [xs] : xs.flatMap((x, i) => orders([...xs.slice(0, i), ...xs.slice(i + 1)]).map((r) => [x, ...r])));
// Every choice of k of a list, repeats allowed, in itertools' order (combinations_with_replacement)
/** @template T  @param {T[]} xs  @param {number} k  @param {number} [from]  @returns {T[][]} */
const choices = (xs, k, from = 0) => (k === 0 ? [[]] : xs.slice(from).flatMap((x, i) => choices(xs, k - 1, from + i).map((r) => [x, ...r])));
// Every way to lead the voices of the notes xs to the notes ys, as pairs [from, to] in xs' order: with as many notes
// in each, every order of ys; with fewer in one, some of its notes doubled first (triads.pairings)
/** @param {number[]} xs  @param {number[]} ys  @returns {[number, number][][]} */
export function pairings(xs, ys) {
  const zip = (/** @type {number[]} */ f, /** @type {number[]} */ o) => f.map((x, i) => /** @type {[number, number]} */ ([x, o[i]]));
  if (xs.length <= ys.length)
    return choices(xs, ys.length - xs.length).flatMap((more) => orders(ys).map((o) => zip([...xs, ...more], o)));
  return choices(ys, xs.length - ys.length).flatMap((more) => orders([...ys, ...more]).map((o) => zip(xs, o)));
}
// The fewest half steps the voices move in all from xs to ys, the best pairing (triads.steps_apart): Cmaj7 to Am7 2
/** @param {number[]} xs  @param {number[]} ys  @returns {number} */
export const stepsApart = (xs, ys) => Math.min(...pairings(xs, ys).map((p) => p.reduce((sum, [x, y]) => sum + step(x, y), 0)));
// How far the voice that moves most goes, the pairing taken that makes this least (triads.largest_apart)
/** @param {number[]} xs  @param {number[]} ys  @returns {number} */
export const largestApart = (xs, ys) => Math.min(...pairings(xs, ys).map((p) => Math.max(...p.map(([x, y]) => step(x, y)))));
// The fewest half steps the notes of a move in all to b's, each note paired with one and moved the shorter way, the best
// pairing taken (triads.half_steps): C to Cm 1, C to Am 2, C to A♭m 3, C to D 6
/** @param {Chord} a  @param {Chord} b  @returns {number} */
export const halfSteps = (a, b) => stepsApart(chordNotes(...a), chordNotes(...b));
// The triads one half step from the augmented triad on `low`, its Weitzmann region (C+: C, C♯m, E, Fm, A♭, Am)
/** @param {number} low  @returns {Chord[]} */
export const region = (low) => TRIAD_CHORDS.filter((t) => halfSteps(t, [low, "aug"]) === 1);
// The augmented triad whose region holds a triad (C+ for C, E♭+ for Cm)
/** @param {Chord} t  @returns {Chord} */
export const regionOf = (t) => /** @type {Chord} */ (AUGMENTED.find((a) => region(a[0]).some((u) => sameChord(u, t))));
// The chords of the Cube Dance one half step away, in DANCE's order (C: Cm, Em, C+; C+: its region)
/** @param {Chord} c  @returns {Chord[]} */
export const danceNeighbours = (c) => DANCE.filter((d) => halfSteps(c, d) === 1);
// Each augmented triad in turn from C+, with the P and L cycle of its region's major triads (triads.ring): C+, E♭+, D+, D♭+
/** @returns {[Chord, Chord[]][]} */
export function ring() {
  /** @type {[Chord, Chord[]][]} */
  const out = [];
  let a = AUGMENTED[0];
  while (!out.length || !sameChord(a, out[0][0])) {
    const major = /** @type {Chord} */ (region(a[0]).find((t) => t[1] === "maj"));
    const c = cycle("P", "L", major[0], "maj");
    out.push([a, c]);
    a = regionOf(/** @type {Chord} */ (c.find((t) => t[1] === "min")));
  }
  return out;
}
// A shortest way from a to b along the Cube Dance, both ends included: each step the first neighbour one half step
// nearer (triads.path): C to Am is C, C+, Am
/** @param {Chord} a  @param {Chord} b  @returns {Chord[]} */
export function dancePath(a, b) {
  const out = [a];
  while (!sameChord(out[out.length - 1], b)) {
    const here = halfSteps(out[out.length - 1], b);
    out.push(/** @type {Chord} */ (danceNeighbours(out[out.length - 1]).find((d) => halfSteps(d, b) === here - 1)));
  }
  return out;
}
// The chords the flips of `word` meet in turn from a triad until it comes back (triads.walk): P, L, R from C walk the
// six that hold C
/** @param {Flip[]} word  @param {number} root  @param {"maj" | "min"} kind  @returns {Chord[]} */
export function walk(word, root, kind) {
  /** @type {Chord[]} */
  const met = [[root, kind]];
  let t = flip(root, kind, word[0]);
  while (!sameChord(t, [root, kind])) {
    met.push(t);
    t = flip(t[0], /** @type {"maj" | "min"} */ (t[1]), word[(met.length - 1) % word.length]);
  }
  return met;
}
// Tours: every triad once, one flip at a time, and home again (triads.met, is_tour, TOURS, tour_moves, tour,
// is_triad_tour, major_keys, key_stretch; proved in spec/lean/MusicSpec/Tours.lean, the last two tested only). A walk on
// any graph of chords: `step(move, chord)` the chord a move leads to. met: the chords it meets, the start first, the
// last move's chord not listed
/** @template C, M  @param {(m: M, c: C) => C} step  @param {M[]} moves  @param {C} start  @returns {C[]} */
export function met(step, moves, start) {
  /** @type {C[]} */
  const out = [];
  let t = start;
  for (const m of moves) { out.push(t); t = step(m, t); }
  return out;
}
// The walk meets each of `chords` exactly once, as many as there are, and its last move leads back to the start;
// `same` tells two chords apart (sameChord for [root, kind])
/** @template C, M  @param {(m: M, c: C) => C} step  @param {C[]} chords  @param {M[]} moves  @param {C} start
    @param {(a: C, b: C) => boolean} same  @returns {boolean} */
export function isTour(step, chords, moves, start, same) {
  const seen = met(step, moves, start);
  let t = start;
  for (const m of moves) t = step(m, t);
  return seen.length === chords.length && seen.every((c, i) => !seen.slice(0, i).some((d) => same(c, d)))
    && chords.every((c) => seen.some((d) => same(c, d))) && same(t, start);
}
// The five words of the guide's tours, by name ("PRLR": ["P", "R", "L", "R"]: triads.TOURS)
/** @type {Record<string, Flip[]>} */
export const TOURS = TABLES.tours;
const flipStep = (/** @type {Flip} */ f, /** @type {Chord} */ c) => flip(c[0], /** @type {"maj" | "min"} */ (c[1]), f);
// A word taken in turn until it has made as many moves as there are triads (P R L R six times); a word whose length
// does not divide 24 makes fewer, and tours from nowhere
/** @param {Flip[]} word  @returns {Flip[]} */
export const tourMoves = (word) => Array.from({ length: Math.floor(TRIAD_CHORDS.length / word.length) }, () => word).flat();
// The triads the word's tour meets from a triad: P R L R from C, C Cm E♭ Gm B♭ B♭m D♭ Fm A♭...
/** @param {Flip[]} word  @param {number} root  @param {"maj" | "min"} kind  @returns {Chord[]} */
export const tour = (word, root, kind) => met(flipStep, tourMoves(word), /** @type {Chord} */ ([root, kind]));
// The word visits the 24 triads once from the triad and comes back to it
/** @param {Flip[]} word  @param {number} root  @param {"maj" | "min"} kind  @returns {boolean} */
export const isTriadTour = (word, root, kind) => isTour(flipStep, TRIAD_CHORDS, tourMoves(word), /** @type {Chord} */ ([root, kind]), sameChord);
// The major keys whose scale holds every note of the chords, by tonic from C: Dm F Am C in C and F major, [0, 5]
/** @param {Chord[]} chords  @returns {number[]} */
export function majorKeys(chords) {
  return [...Array(N).keys()].filter((k) => chords.every((c) => chordNotes(...c).every((x) => TABLES.major.includes(between(k, x)))));
}
// The longest stretch of the chords ending at `end` inside one major key, at least three: [its first index, the key],
// of the keys holding it the one whose home chord comes latest in it, else the first from C; null when the three
// chords ending at `end` share no key
/** @param {Chord[]} chords  @param {number} end  @returns {[number, number] | null} */
export function keyStretch(chords, end) {
  let first = end;
  while (first > 0 && majorKeys(chords.slice(first - 1, end + 1)).length) first -= 1;
  const keys = majorKeys(chords.slice(first, end + 1));
  if (end - first < 2 || !keys.length) return null;
  const last = (/** @type {number} */ k) => {
    for (let i = end; i >= first; i--) if (sameChord(chords[i], [k, "maj"])) return i;
    return -1;
  };
  const homes = keys.filter((k) => last(k) >= 0);
  return [first, homes.length ? homes.reduce((a, b) => (last(b) > last(a) ? b : a)) : keys[0]];
}
// H, the far side of the cycle (triads.all_half_steps, hexatonic, faces, joined, opposite; proved in
// spec/lean/MusicSpec/Pole.lean). The triads every note of a triad reaches by one half step, each note to a different
// one, in TRIAD_CHORDS' order: a half step up, a half step down and H, the only one of the other kind (C: C♯, A♭m, B)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Chord[]} */
export function allHalfSteps(root, kind) {
  const xs = chordNotes(root, kind);
  return TRIAD_CHORDS.filter((u) => {
    const [p, q, r] = chordNotes(...u);
    return [[p, q, r], [p, r, q], [q, p, r], [q, r, p], [r, p, q], [r, q, p]]
      .some((ys) => xs.every((x, i) => Math.min(between(x, ys[i]), between(ys[i], x)) === 1));
  });
}
// The six notes of a triad's P and L cycle, rising from C (C E♭ E G A♭ B for C)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {number[]} */
export const hexatonic = (root, kind) =>
  [...new Set(cycle("P", "L", root, kind).flatMap((c) => chordNotes(...c)))].sort((a, b) => a - b);
// The faces of the octahedron of its six notes: the chords of the Cube Dance whose notes all lie in them, in DANCE's
// order; the cycle's six triads and two augmented triads (C: C, Cm, E, Em, A♭, A♭m, C+, E♭+)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Chord[]} */
export function faces(root, kind) {
  const six = hexatonic(root, kind);
  return DANCE.filter((c) => chordNotes(...c).every((x) => six.includes(x)));
}
// Two notes of the cycle joined on its octahedron: different, and held by one of its faces
/** @param {number} x  @param {number} y  @param {number} root  @param {"maj" | "min"} kind  @returns {boolean} */
export const joined = (x, y, root, kind) =>
  x !== y && faces(root, kind).some((f) => chordNotes(...f).includes(x) && chordNotes(...f).includes(y));
// The note of the cycle opposite x (one of its six): the one other note not joined to it, a half step away (C: B)
/** @param {number} x  @param {number} root  @param {"maj" | "min"} kind  @returns {number} */
export const opposite = (x, root, kind) =>
  /** @type {number} */ (hexatonic(root, kind).find((y) => y !== x && !joined(x, y, root, kind)));
// The chords a half step away (triads.largest_step, NEAR, near; proved in spec/lean/MusicSpec/Near.lean). How far the
// note that moves most goes from a to b, the pairing taken that makes this least: C to Cm 1, C to A♭m 1, C to Am 2
/** @param {Chord} a  @param {Chord} b  @returns {number} */
export const largestStep = (a, b) => largestApart(chordNotes(...a), chordNotes(...b));
// The triads other than [root, kind] reached by the moves of triads.NEAR (P, L, R, S, N, PL, LP, H, a half step up +½
// and down −½) with every note moving at most `each` half steps and all at most `total`, by half steps in all, then in
// that order. From C, near(0, "maj", 1, 3): Cm P, Em L, C♯m S, Fm N, A♭ PL, E LP, A♭m H, C♯ +½, B −½
/** @param {number} root  @param {"maj" | "min"} kind  @param {number} each  @param {number} total  @returns {Near[]} */
export function near(root, kind, each, total) {
  /** @type {Chord} */
  const t = [root, kind];
  /** @type {(c: Chord, fs: Flip[]) => Chord} */
  const run = (c, fs) => fs.reduce((u, f) => flip(u[0], /** @type {"maj" | "min"} */ (u[1]), f), c);
  /** @type {[string, Chord][]} */
  const moves = [["P", run(t, ["P"])], ["L", run(t, ["L"])], ["R", run(t, ["R"])], ["S", more(root, kind, "S")],
    ["N", more(root, kind, "N")], ["PL", run(t, ["P", "L"])], ["LP", run(t, ["L", "P"])], ["H", more(root, kind, "H")],
    ["+½", [up(root, 1), kind]], ["−½", [up(root, -1), kind]]];
  /** @type {Near[]} */
  const found = [];
  for (let k = 1; k <= total; k++) for (const [name, u] of moves)
    if (!sameChord(u, t) && halfSteps(t, u) === k && largestStep(t, u) <= each)
      found.push({ chord: u, name, moving: 3 - held(t, u).length, total: k });
  return found;
}

// Changing a chord (triads.flips, voice_leading, NAMED, move_between, change_name, changes, MEASURES, distance,
// ranked; proved in spec/lean/MusicSpec/Change.lean and MoveNames.lean): the 23 other triads seen from one, by three
// measures that part ways beyond the nearest, the notes kept, the half steps in all and the fewest flips (C to F 2
// flips, 3 half steps; C to Fm 3 flips, 2 half steps). The fewest flips P, L, R from a to b, breadth first: C to F 2,
// C to B♭m 5, the most
/** @param {Chord} a  @param {Chord} b  @returns {number} */
export function flipSteps(a, b) {
  const key = (/** @type {Chord} */ c) => c[0] + c[1], seen = new Set([key(a)]);
  let layer = [a], k = 0;
  while (!seen.has(key(b))) {
    /** @type {Chord[]} */
    const next = [];
    for (const s of layer) for (const f of /** @type {Flip[]} */ (["P", "L", "R"])) {
      const u = flip(s[0], /** @type {"maj" | "min"} */ (s[1]), f);
      if (!seen.has(key(u))) { seen.add(key(u)); next.push(u); }
    }
    layer = next;
    k += 1;
  }
  return k;
}
// Steps with fifths (triads.fifth_up, fifth_down, FIFTH_MOVES, steps_with_fifths, fifth_path, fifth_path_names;
// proved in spec/lean/MusicSpec/FifthSteps.lean): a step is P, L, R or the same kind a fifth up or down (D, D⁻¹),
// C. L. Krumhansl's Model 3 ("Perceived Triad Distance", Journal of Music Theory 42/2, 1998: D both ways, p. 266; the
// fewest steps, p. 269; its paths from C, Tables 1 and 2, pp. 270-271). The fifth is TABLES.fifth, the 12-note clock's
/** @param {string} name  @param {Chord} t  @returns {Chord} */
const fifthMove = (name, t) => (name === "D" ? [up(t[0], TABLES.fifth), t[1]] : name === "D⁻¹" ? [up(t[0], -TABLES.fifth), t[1]]
  : flip(t[0], /** @type {"maj" | "min"} */ (t[1]), /** @type {Flip} */ (name)));
// The fewest steps from a to b, breadth first: C to F 1, C to Fm 2, C to B♭m 3, C to F♯ 4, the most
/** @param {Chord} a  @param {Chord} b  @returns {number} */
export function stepsWithFifths(a, b) {
  const key = (/** @type {Chord} */ c) => c[0] + c[1], seen = new Set([key(a)]);
  let layer = [a], k = 0;
  while (!seen.has(key(b))) {
    /** @type {Chord[]} */
    const next = [];
    for (const s of layer) for (const m of TABLES.fifthMoves) {
      const u = fifthMove(m, s);
      if (!seen.has(key(u))) { seen.add(key(u)); next.push(u); }
    }
    layer = next;
    k += 1;
  }
  return k;
}
// One shortest way from a to b: at each chord the first move of TABLES.fifthMoves that leads one step nearer, with
// the chord it reaches (C to B♭m: P Cm, D⁻¹ Fm, D⁻¹ B♭m)
/** @param {Chord} a  @param {Chord} b  @returns {[string, Chord][]} */
export function fifthPath(a, b) {
  /** @type {[string, Chord][]} */
  const way = [];
  let at = a;
  while (!sameChord(at, b)) {
    const here = stepsWithFifths(at, b), from = at;
    const name = /** @type {string} */ (TABLES.fifthMoves.find((m) => stepsWithFifths(fifthMove(m, from), b) < here));
    at = fifthMove(name, at);
    way.push([name, at]);
  }
  return way;
}
// The names the guide shows for fifthPath's moves: P, L, R as they are, a fifth move by its numeral from the chord it
// leaves (V or IV from a major chord, v or iv from a minor one): C to B♭m P, iv, iv
/** @param {Chord} a  @param {Chord} b  @returns {string[]} */
export function fifthPathNames(a, b) {
  let at = a;
  return fifthPath(a, b).map(([name, u]) => {
    const said = name === "D" || name === "D⁻¹" ? numeral(u[0], u[1], at[0]) : name;
    at = u;
    return said;
  });
}
/** @typedef {{from: number, to: number, steps: number, up: boolean}} VoiceMove  one voice that moves (triads.VoiceMove) */
// The voices that move from the notes xs to the notes ys, the notes both hold staying (triads.voices): each note ys
// drops, in xs' order, paired with a note ys brings, the pairing that moves least in all, the first in order on a
// tie; with fewer notes in xs, the notes brought beyond those dropped come from notes of xs doubled (C to C7: C down to
// B♭), with fewer in ys the notes dropped beyond those brought go to notes of ys doubled. How far (the shorter way
// round) and whether up, a tritone up. The steps add up to stepsApart(xs, ys)
/** @param {number[]} xs  @param {number[]} ys  @returns {VoiceMove[]} */
export function voices(xs, ys) {
  const goes = xs.filter((x) => !ys.includes(x)), comes = ys.filter((y) => !xs.includes(y));
  const zip = (/** @type {number[]} */ f, /** @type {number[]} */ o) => f.map((x, i) => /** @type {[number, number]} */ ([x, o[i]]));
  const ways = xs.length <= ys.length
    ? choices(xs, ys.length - xs.length).flatMap((more) => orders(comes).map((o) => zip([...goes, ...more], o)))
    : choices(ys, xs.length - ys.length).flatMap((more) => orders([...comes, ...more]).map((o) => zip(goes, o)));
  const cost = (/** @type {[number, number][]} */ w) => w.reduce((sum, [x, y]) => sum + step(x, y), 0);
  const best = ways.reduce((x, y) => (cost(y) < cost(x) ? y : x));
  return best.map(([p, q]) => ({ from: p, to: q, steps: step(p, q), up: between(p, q) <= N / 2 }));
}
// The voices that move from triad a to triad b (triads.voice_leading): voices of their notes; C to F: E to F, G to A
/** @param {Chord} a  @param {Chord} b  @returns {VoiceMove[]} */
export const voiceLeading = (a, b) => voices(chordNotes(...a), chordNotes(...b));
// The seven moves that have a name (triads.NAMED: P, L, R, S, N, H, R′), each from a major or minor triad
/** @param {string} name  @param {Chord} t  @returns {Chord} */
const namedMove = (name, t) => {
  const kind = /** @type {"maj" | "min"} */ (t[1]);
  return name === "R′" ? rPrime(t[0], kind) : name in TABLES.chains ? more(t[0], kind, /** @type {More} */ (name)) : flip(t[0], kind, /** @type {Flip} */ (name));
};
// The name of the change from a to b (triads.move_between): the letter of the named move that leads there, else the
// two written from C with flats, the first on C ("C G" a fifth up, "Cm B♭"): the same in every key
/** @param {Chord} a  @param {Chord} b  @returns {string} */
export function moveBetween(a, b) {
  const named = TABLES.named.find((m) => sameChord(namedMove(m, a), b));
  return named || `C${a[1] === "min" ? "m" : ""} ${TABLES.flats[between(a[0], b[0])]}${b[1] === "min" ? "m" : ""}`;
}
// The short name of the move from a to b (triads.change_name): a named move, else +½ or −½ for the same kind a half
// step up or down, else ""; from every triad 9 of the 23 others have one
/** @param {Chord} a  @param {Chord} b  @returns {string} */
export function changeName(a, b) {
  const named = TABLES.named.find((m) => sameChord(namedMove(m, a), b));
  return named || (sameChord([up(a[0], 1), a[1]], b) ? "+½" : sameChord([up(a[0], -1), a[1]], b) ? "−½" : "");
}
// The name the guide shows for the move from a to b (triads.change_label): changeName's, else for the same kind a
// major or minor third away (two flips: PL, LP, PR, RP) its numeral counted from a's root (from C: A♭ ♭VI, E III,
// E♭ ♭III, A VI), else ""
/** @param {Chord} a  @param {Chord} b  @returns {string} */
export function changeLabel(a, b) {
  const name = changeName(a, b);
  /** @type {Flip[][]} */
  const mediants = [["P", "L"], ["L", "P"], ["P", "R"], ["R", "P"]];
  const run = (/** @type {Flip[]} */ fs) => fs.reduce((/** @type {Chord} */ u, f) => flip(u[0], /** @type {"maj" | "min"} */ (u[1]), f), a);
  if (name || !mediants.some((w) => sameChord(run(w), b))) return name;
  return numeral(b[0], b[1], a[0]);
}
/**
 * @typedef {{chord: Chord, kept: number[], halfSteps: number, largest: number, flips: number, withFifths: number, name: string,
 *   moves: VoiceMove[], counted: string}} Change  another triad seen from one (triads.Change)
 */
// The 23 others from [root, kind], in TRIAD_CHORDS' order, each with its four measures, its short name, the voices
// that move and the change's name as scripts/move_count.py counts it (moveBetween)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Change[]} */
export function changes(root, kind) {
  /** @type {Chord} */
  const t = [root, kind];
  return TRIAD_CHORDS.filter((u) => !sameChord(u, t)).map((u) => ({ chord: u, kept: held(t, u), halfSteps: halfSteps(t, u),
    largest: largestStep(t, u), flips: flipSteps(t, u), withFifths: stepsWithFifths(t, u), name: changeName(t, u), moves: voiceLeading(t, u), counted: moveBetween(t, u) }));
}
/** @typedef {"kept" | "halfSteps" | "flips" | "withFifths"} Measure */
// The four measures, the maths of each first: notes kept, half steps in all, fewest flips, fewest steps with fifths
// (triads.MEASURES)
/** @type {Measure[]} */
export const MEASURES = ["kept", "halfSteps", "flips", "withFifths"];
// How far a change is under a measure, smaller nearer: 3 minus the notes kept; for the half steps, how far the note
// that moves most goes (1, no note more than a half step: the nine of near(t, 1, 3); 2, a whole step; 3); the flips;
// the steps with fifths
/** @param {Change} c  @param {Measure} measure  @returns {number} */
export const distance = (c, measure) => (measure === "kept" ? chordNotes(...c.chord).length - c.kept.length : measure === "halfSteps" ? c.largest
  : measure === "flips" ? c.flips : c.withFifths);
// The 23 in groups of equal distance under a measure, the nearest first; inside a group by the counts, the measure's
// own first, then the others of notes kept, half steps and flips in MEASURES' order (the half steps counted in all
// there; the steps with fifths order only their own groups), then in TRIAD_CHORDS' order (triads.ranked)
/** @param {number} root  @param {"maj" | "min"} kind  @param {Measure} measure  @returns {Change[][]} */
export function ranked(root, kind, measure) {
  const at = (/** @type {Chord} */ c) => TRIAD_CHORDS.findIndex((t) => sameChord(t, c));
  const count = (/** @type {Change} */ c, /** @type {Measure} */ m) => (m === "halfSteps" ? c.halfSteps : distance(c, m));
  const keyOf = (/** @type {Change} */ c) => [distance(c, measure), ...[measure, ...MEASURES.filter((m) => m !== measure && m !== "withFifths")].map((m) => count(c, m)), at(c.chord)];
  const order = changes(root, kind).sort((a, b) => { const x = keyOf(a), y = keyOf(b), i = x.findIndex((v, j) => v !== y[j]); return i < 0 ? 0 : x[i] - y[i]; });
  /** @type {Change[][]} */
  const groups = [];
  for (const c of order) {
    const last = groups[groups.length - 1];
    if (last && distance(last[0], measure) === distance(c, measure)) last.push(c); else groups.push([c]);
  }
  return groups;
}

