/* Progression-level music theory split out from theory_tables.js (re-exported by theory.js):
   one-octave regions (regions.py), variations (variations.py), applied chords (moves.py),
   chords left waiting (waiting.py), and harmony trees (harmony_tree.py). */

import { N, TABLES, between, up } from "./theory_tables.js";

/** @import { MoveChord, Pad, VarOption, VarRule, Varied } from "./theory_tables.js" */
// ---------------------------------------------------------------- one-octave regions (regions.py)
// A one-octave region: as many pads as the clock has notes, every note on one of them, in one piece. A pad is [a, b]
// (a steps up-right, b up-left), `steps` a layout's two steps ([4, -3]: the Tonnetz layout), `touching` "thirds" (the
// four pads one step away) or "pads" (the six a hexagonal pad touches). The count (747 and 3,487 on 12 notes) is an
// enumeration; that one-pad swaps link every region to every other is proved in the project's second repository,
// music-conjectures (regions.py says where, and names the sources). A pad is a Pad, as in the shapes' footprints.
/** @type {Record<string, Pad[]>} */
export const REGION_TOUCH = { thirds: [[1, 0], [0, 1], [-1, 0], [0, -1]], pads: [[1, -1], [1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1]] };
// The block of 3 major thirds by 4 minor thirds, the tile of the torus (regions.BLOCK; a fact of 12 notes)
export const REGION_BLOCK = /** @type {Pad[]} */ ([0, 1, 2].flatMap((a) => [0, 1, 2, 3].map((b) => [a, b])));
// How many regions there are up to moving them, on 12 notes with the pads' steps (the length of `regions`, which takes
// a second to list: scripts/theory_js_test.py checks these against it)
export const REGION_COUNTS = { thirds: 747, pads: 3487 };
// The device's 61 pads as the player sees them with the tilted Tonnetz setting (regions.SEEN: pads.WINDOW, each pad
// turned 60° clockwise, pads.turn), pad 0 first: 11 rows of 6 and 5 pads, a fact of the instrument
const PAD_ROWS = 11, PAD_WIDTH = 10;
export const SEEN_PADS = /** @type {Pad[]} */ ([...Array(PAD_ROWS).keys()].flatMap((r) => [...Array(PAD_WIDTH + 1).keys()]
  .filter((x) => (x + r) % 2 === 0).map((x) => [(x + r) / 2, (r - x) / 2]).map(([a, b]) => [a + b, -a])));
const padKey = (/** @type {number[]} */ p) => p[0] + "," + p[1];
const byPad = (/** @type {number[]} */ p, /** @type {number[]} */ q) => p[0] - q[0] || p[1] - q[1];
/** @param {Pad} p  @param {string} touching  @returns {Pad[]} */
const padsTouching = (p, touching) => REGION_TOUCH[touching].map(([da, db]) => [p[0] + da, p[1] + db]);
// The note on a pad, round a clock of n notes from the starting pad's (regions.note_at)
/** @param {number[]} steps  @param {number[]} pad  @param {number} [n]  @returns {number} */
export const noteAt = (steps, pad, n = N) => up(0, steps[0] * pad[0] + steps[1] * pad[1], n);
// Whether the pads are in one piece (regions.connected)
/** @param {Pad[]} cells  @param {string} touching  @returns {boolean} */
export function padsConnected(cells, touching) {
  const all = new Set(cells.map(padKey)), seen = new Set(cells.slice(0, 1).map(padKey));
  for (const todo = cells.slice(0, 1); todo.length;) {
    for (const q of padsTouching(/** @type {Pad} */ (todo.pop()), touching)) {
      if (all.has(padKey(q)) && !seen.has(padKey(q))) { seen.add(padKey(q)); todo.push(q); }
    }
  }
  return seen.size === all.size && all.size > 0;
}
// Whether the pads are a one-octave region (regions.is_region)
/** @param {Pad[]} cells  @param {number[]} steps  @param {string} touching  @param {number} [n]  @returns {boolean} */
export const isRegion = (cells, steps, touching, n = N) => new Set(cells.map(padKey)).size === n
  && new Set(cells.map((p) => noteAt(steps, p, n))).size === n && padsConnected(cells, touching);
// The pads moved so that the least a and the least b are 0, sorted (regions.at_corner, as a sorted list)
/** @param {Pad[]} cells  @returns {Pad[]} */
export function atCorner(cells) {
  const la = Math.min(...cells.map((p) => p[0])), lb = Math.min(...cells.map((p) => p[1]));
  return /** @type {Pad[]} */ (cells.map(([a, b]) => [a - la, b - lb])).sort(byPad);
}
// One name for a shape wherever it lies: its pads at the corner, as text
/** @param {Pad[]} cells  @returns {string} */
export const shapeKey = (cells) => atCorner(cells).map(padKey).join(" ");
// Every one-octave region up to moving it, each at the corner, in the order of their sorted pads (regions.regions)
/** @param {number[]} steps  @param {string} touching  @param {number} [n]  @returns {Pad[][]} */
export function regions(steps, touching, n = N) {
  /** @type {Map<string, Pad[]>} */
  let level = new Map([["0,0", [[0, 0]]]]);
  for (let k = 1; k < n; k++) {
    /** @type {Map<string, Pad[]>} */
    const grown = new Map();
    for (const cells of level.values()) {
      const used = new Set(cells.map((p) => noteAt(steps, p, n))), has = new Set(cells.map(padKey));
      for (const p of cells) {
        for (const q of padsTouching(p, touching)) {
          if (has.has(padKey(q)) || used.has(noteAt(steps, q, n))) continue;
          const next = atCorner([...cells, q]);
          grown.set(next.map(padKey).join(" "), next);
        }
      }
    }
    level = grown;
  }
  const order = (/** @type {Pad[]} */ x, /** @type {Pad[]} */ y) => { for (let i = 0; i < x.length; i++) { const d = byPad(x[i], y[i]); if (d) return d; } return 0; };
  return [...level.values()].sort(order);
}
// The swaps of a region, each [the pad that leaves, the pad that comes], sorted: the first leaves the rest in one
// piece, the second holds the same note, is another pad and touches the rest; with `inside`, on one of those pads
// only (regions.swaps)
/** @param {Pad[]} cells  @param {number[]} steps  @param {string} touching  @param {number} [n]  @param {Pad[] | null} [inside]  @returns {[Pad, Pad][]} */
export function regionSwaps(cells, steps, touching, n = N, inside = null) {
  const has = new Set(cells.map(padKey)), within = inside && new Set(inside.map(padKey));
  /** @type {[Pad, Pad][]} */
  const out = [];
  for (const leaves of cells) {
    const rest = cells.filter((p) => p !== leaves);
    if (rest.length && !padsConnected(rest, touching)) continue;
    const note = noteAt(steps, leaves, n), around = new Map();
    for (const p of rest) for (const q of padsTouching(p, touching)) if (!has.has(padKey(q))) around.set(padKey(q), q);
    for (const comes of around.values()) {
      if (noteAt(steps, comes, n) === note && (!within || within.has(padKey(comes)))) out.push([leaves, comes]);
    }
  }
  return out.sort((x, y) => byPad(x[0], y[0]) || byPad(x[1], y[1]));
}
// The region after one swap (regions.swap), its pads sorted
/** @param {Pad[]} cells  @param {number[]} leaves  @param {Pad} comes  @returns {Pad[]} */
export const regionSwap = (cells, leaves, comes) => [...cells.filter((p) => padKey(p) !== padKey(leaves)), comes].sort(byPad);
// The longest way across a region, walking through its pads only (regions.width)
/** @param {Pad[]} cells  @param {string} touching  @returns {number} */
export function regionWidth(cells, touching) {
  const has = new Set(cells.map(padKey));
  let longest = 0;
  for (const start of cells) {
    const far = new Map([[padKey(start), 0]]);
    for (let todo = [start]; todo.length;) {
      /** @type {Pad[]} */
      const next = [];
      for (const p of todo) {
        for (const q of padsTouching(p, touching)) {
          if (has.has(padKey(q)) && !far.has(padKey(q))) { far.set(padKey(q), /** @type {number} */ (far.get(padKey(p))) + 1); next.push(q); }
        }
      }
      todo = next;
    }
    longest = Math.max(longest, ...far.values());
  }
  return longest;
}
// The pavement (ours, elementary): a period is a move that keeps every note; a region holds every note once, so its
// copies moved by every period cover the grid with no gap and no overlap. Two periods, [p, q] and [0, r], every
// period a sum of whole multiples of them, one way only (regions.period_basis: [3, 0] and [0, 4] with the pads' steps)
/** @param {number[]} steps  @param {number} [n]  @returns {[Pad, Pad]} */
export function periodBasis(steps, n = N) {
  /** @type {(a: number, b: number) => number} */
  const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
  const g = gcd(steps[1], n), r = n / g, p = g / gcd(steps[0], g);
  let q = 0;
  while (noteAt(steps, [p, q], n) !== 0) q++;
  return [[p, q], [0, r]];
}
// Which copy of the region holds `pad`: the move from the region's pad with its note to it, a period; [0, 0] on the
// region itself (regions.copy_of: for a set that is not a region, the first of its sorted pads with the note; null if none)
/** @param {Pad[]} cells  @param {number[]} steps  @param {Pad} pad  @param {number} [n]  @returns {Pad | null} */
export function padCopy(cells, steps, pad, n = N) {
  const note = noteAt(steps, pad, n), held = [...cells].sort(byPad).find((c) => noteAt(steps, c, n) === note);
  return held ? [pad[0] - held[0], pad[1] - held[1]] : null;
}
// The triangles of three pads touching each other whole in the set, sorted: {at: the left pad, up: pointing up, pads}
// (regions.triangles); in the Tonnetz layout one pointing up is the major triad on its left pad's note, one pointing
// down the minor triad on it (regions.triads_inside)
/** @param {Pad[]} cells  @returns {{at: Pad, up: boolean, pads: Pad[]}[]} */
export function padTriangles(cells) {
  const has = new Set(cells.map(padKey));
  /** @type {{at: Pad, up: boolean, pads: Pad[]}[]} */
  const out = [];
  for (const [a, b] of [...cells].sort(byPad)) {
    if (!has.has(padKey([a + 1, b - 1]))) continue;
    for (const [isUp, third] of /** @type {[boolean, Pad][]} */ ([[false, [a, b - 1]], [true, [a + 1, b]]])) {
      if (has.has(padKey(third))) out.push({ at: [a, b], up: isUp, pads: [[a, b], [a + 1, b - 1], third] });
    }
  }
  return out;
}

// ---------------------------------------------------------------- another progression from one (variations.py)
// A chart is a list of chords [root, quality, bass] (bass null for root position), roots and basses distances up from
// the major home, qualities moves.py's ("", "m7", "7♭9"...), as the guide's data writes them. The rules, their order,
// distances, degrees and tables are TABLES.variations; each quality's intervals and family TABLES.qualities.
const VT = TABLES.variations, VS = VT.steps, VD = VT.degrees;
/** @param {string} q */
function qualityOf(q) {
  const found = TABLES.qualities[q];
  if (!found) throw new Error(`not a chord quality: ${JSON.stringify(q)}`);
  return found;
}
/** @param {MoveChord} c */
const famOf = (c) => qualityOf(c[1]).family;
/** @param {MoveChord | null} a  @param {MoveChord | null} b */
const sameMoveChord = (a, b) => !!a && !!b && a[0] === b[0] && a[1] === b[1] && a[2] === b[2];
// A major chord with no major seventh: a triad, or with a sixth or an added ninth (not a maj7 chord)
/** @param {MoveChord} c */
const plainMajor = (c) => famOf(c) === "major" && !qualityOf(c[1]).tones.includes(VS.majorSeventh);
// Whether a chord holds a note outside the major scale of the major home, a tone or its bass (moves._outside_scale)
/** @param {MoveChord} c */
const outsideScale = (c) => [c[2] === null ? c[0] : c[2], ...qualityOf(c[1]).tones.map((i) => up(c[0], i))]
  .some((d) => !TABLES.major.includes(d));
// Whether c is the V or V7 of the chord after it as the finder reads one by c's own notes (moves._triad_applies): a
// dominant a fifth above it, or a plain major chord a fifth above it that holds a note outside the major home's scale or
// is V of the home going to its I
/** @param {MoveChord} c  @param {MoveChord | null} after */
function vOf(c, after) {
  if (!after || between(c[0], after[0]) !== VS.fourth) return false;
  if (famOf(c) === "dominant") return true;
  const fam = famOf(after);
  return fam !== null && plainMajor(c) && (outsideScale(c) || (c[0] === VS.fifth && after[0] === VD.home && fam === "major"));
}
// The bass of c kept under a chord of quality q on the same root when that chord holds it, else null
/** @param {MoveChord} c  @param {string} q  @returns {number | null} */
const heldBass = (c, q) => (c[2] === null || !qualityOf(q).tones.includes(between(c[0], c[2])) ? null : c[2]);
// The chord before chord i and the chord after it (with `loop`, round the end)
/** @param {MoveChord[]} chart  @param {number} i  @param {boolean} loop  @returns {[MoveChord | null, MoveChord | null]} */
function around(chart, i, loop) {
  const n = chart.length;
  /** @param {number} j */
  const at = (j) => (0 <= j && j < n ? chart[j] : loop ? chart[((j % n) + n) % n] : null);
  return [at(i - 1), at(i + 1)];
}
/** @param {MoveChord | null} c  @param {number} root  @param {string[]} families */
const isOn = (c, root, families) => !!c && c[0] === root && families.includes(String(famOf(c)));
// Whether c has four notes or more: a rule naming a degree writes a seventh chord before it, else a triad
/** @param {MoveChord} c */
const seventhOf = (c) => qualityOf(c[1]).tones.length >= 4;
// The degree of the key a diatonic fifth (four scale steps) above a root, or null off the key (variations.diatonic_fifth)
/** @param {number} root  @returns {number | null} */
function diatonicFifth(root) {
  const i = VT.diatonic.findIndex(([r]) => r === root);
  return i < 0 ? null : VT.diatonic[(i + VT.scaleFifth) % VT.diatonic.length][0];
}
// The key's chord on a degree of it, a triad or a seventh chord (variations._degree_chord)
/** @param {number} root  @param {boolean} seventh  @returns {MoveChord} */
function degreeChord(root, seventh) {
  const [, triad, sev] = /** @type {[number, string, string]} */ (VT.diatonic.find(([r]) => r === root));
  return [root, seventh ? sev : triad, null];
}

// What a rule gives on the chord c (the chord before it, the chord after it), the key minor or not; null where it is
// not offered (variations._gives)
/** @param {string} rule  @param {MoveChord} c  @param {MoveChord | null} before  @param {MoveChord | null} after
    @param {boolean} minor  @returns {MoveChord[] | null} */
function givesOn(rule, c, before, after, minor) {
  const fam = famOf(c), root = c[0];
  /** @type {(r: number, q: string, b?: number | null) => MoveChord} */
  const ch = (r, q, b = null) => [r, q, b];
  const vBefore = before !== null && vOf(before, c);
  switch (rule) {
    case "applied-v7":
      return fam === null || vBefore ? null : [ch(up(root, VS.fifth), "7")];
    case "applied-ii": {
      const ii = ch(up(root, VS.fifth), isOn(after, up(root, VS.fourth), ["minor"]) ? "m7♭5" : "m7");
      return fam === "dominant" && !isOn(before, ii[0], ["minor", "half-diminished"]) ? [ii] : null;
    }
    case "ii-v": {
      const ii = ch(up(root, VD.ii), fam === "minor" ? "m7♭5" : "m7"), v = ch(up(root, VS.fifth), "7");
      if (!["major", "minor", "dominant"].includes(String(fam)) || vBefore || isOn(before, ii[0], ["minor", "half-diminished"])) {
        return null;
      }
      return [ii, v];
    }
    case "diatonic-fifth": {
      const above = diatonicFifth(root);
      return fam === null || above === null ? null : [degreeChord(above, seventhOf(c))];
    }
    case "plagal":
      if (!["major", "minor", "dominant"].includes(String(fam))) return null;
      return [ch(up(root, VS.fourth), fam === "minor" ? (seventhOf(c) ? "m7" : "m") : (seventhOf(c) ? "maj7" : ""))];
    case "leading-tone-before":
      return ["major", "minor", "dominant"].includes(String(fam)) && !vBefore
        ? [ch(up(root, VS.majorSeventh), seventhOf(c) ? "dim7" : "dim")] : null;
    case "iv-before-v":
    case "flat-vi-before-v": {
      if (root !== (minor ? VD.minorV : VD.v) || !["major", "dominant", "suspended"].includes(String(fam))) return null;
      if (rule === "iv-before-v") return [degreeChord(minor ? VD.minorIv : VD.iv, seventhOf(c))];
      return [minor ? degreeChord(VD.minorVi, seventhOf(c)) : ch(VD.flatVi, seventhOf(c) ? "maj7" : "")];
    }
    case "common-tone-dim7":
      return ["major", "dominant"].includes(String(fam)) && !isOn(before, root, ["diminished"]) ? [ch(root, "dim7")] : null;
    case "applied-seventh":
      return fam !== null && fam !== "dominant" && after !== null && between(root, after[0]) === VS.fourth
        ? [ch(root, "7", heldBass(c, "7"))] : null;
    case "tritone":
      return fam === "dominant" ? [ch(up(root, VS.tritone), c[1])] : null;
    case "mode-mixture": {
      const to = (VT.mixture[String(root)] || {})[c[1]];
      return minor || to === undefined ? null : [ch(root, to, heldBass(c, to))];
    }
    case "leading-tone":
      if (!vOf(c, after)) return null;
      return fam === "dominant" ? [ch(up(root, VS.majorThird), "dim7")]
        : [ch(up(root, VS.majorThird), "dim", up(root, VS.fifth))];   // first inversion: V's fifth below
    case "ii-for-iv": {
      const to = VT.minorOf[c[1]];
      return !minor && root === VD.iv && to !== undefined && isOn(after, VD.v, ["major", "dominant", "suspended"])
        ? [ch(VD.ii, to)] : null;
    }
    case "flat-vii-for-v": {
      if (after === null || between(root, after[0]) !== VS.fourth || famOf(after) !== "major") return null;
      if (fam === "dominant") return [ch(up(after[0], -VS.wholeStep), c[1])];
      return !minor && root === VD.v && after[0] === VD.home && plainMajor(c) ? [ch(VD.flatVii, c[1])] : null;
    }
    case "v-for-flat-vii":
      return minor && root === VD.minorVii && plainMajor(c) && isOn(after, VD.minorHome, ["minor"]) ? [ch(VD.minorV, c[1])] : null;
    case "interrupted": {
      const [vRoot, home, toRoot] = minor ? [VD.minorV, VD.minorHome, VD.minorVi] : [VD.v, VD.home, VD.vi];
      const to = (minor ? VT.majorOf : VT.minorOf)[c[1]];
      return root === home && to !== undefined && before !== null && before[0] === vRoot
        && (famOf(before) === "dominant" || plainMajor(before)) ? [ch(toRoot, to)] : null;
    }
    case "eleven":
      if (!vOf(c, after)) return null;
      return fam === "dominant" ? [ch(up(root, VS.fifth), "m7", root)]   // ii7 over V's root: Dm7/G
        : [ch(up(root, VS.minorSeventh), "", root)];                   // IV over V's root: F/G
    default:
      return null;
  }
}

// Every form a rule gives on the chord c, in order (variations._forms): one, or for the applied ii and the ii-V a
// second with the ii of the other quality (m7 for ø7, ø7 for m7)
/** @param {string} rule  @param {MoveChord} c  @param {MoveChord | null} before  @param {MoveChord | null} after
    @param {boolean} minor  @returns {MoveChord[][]} */
function formsOn(rule, c, before, after, minor) {
  const first = givesOn(rule, c, before, after, minor);
  if (!first) return [];
  if (rule !== "applied-ii" && rule !== "ii-v") return [first];
  const [ii, ...rest] = first;
  return [first, [[ii[0], ii[1] === "m7♭5" ? "m7" : "m7♭5", ii[2]], ...rest]];
}
// Whether a step would play a chord twice (variations._played_twice): a replacement equal to the chord before or after
// the one it replaces, or chords added whose first is the chord already before
/** @param {string} family  @param {MoveChord[]} gives  @param {MoveChord | null} before  @param {MoveChord | null} after */
const playedTwice = (family, gives, before, after) => (family === "adding" ? gives.length > 0 && sameMoveChord(gives[0], before)
  : family === "replacing" && gives.some((g) => sameMoveChord(g, before) || sameMoveChord(g, after)));
/** @param {MoveChord[]} a  @param {MoveChord[]} b */
const sameChords = (a, b) => a.length === b.length && a.every((c, i) => sameMoveChord(c, b[i]));

// ---- a start typed by name (chordname.read, moves.name_quality, variations.typed_chart)
// A chord name: a root, the quality as written, a slash and a bass; a trailing ? (a guess) is read and dropped
const CHORD_NAME = /^([A-G][#b]?)(.*?)(?:\/([A-G][#b]?))?(\??)$/;
/** @param {string} s  a letter and at most one # or b */
const noteOfName = (s) => up(VT.letters[s[0]], s[1] === "#" ? 1 : s[1] === "b" ? -1 : 0);
// A written chord name read into its parts, or null when it is not one ("N.C.", "H7", "C/") (chordname.read)
/** @param {string} text  @returns {{root: number, quality: string, bass: number | null} | null} */
export function readChordName(text) {
  const m = CHORD_NAME.exec(text.trim().replace(/♯/g, "#").replace(/♭/g, "b").replace(/Δ/g, "maj"));
  if (!m) return null;
  const quality = m[2].trim();
  if (quality.replaceAll("6/9", "").includes("/")) return null;   // a slash neither of 6/9 nor before a bass
  return { root: noteOfName(m[1]), quality, bass: m[3] ? noteOfName(m[3]) : null };
}
// The quality of a name as our tables write it, or null (moves.name_quality): as written, a chart's spelling of it,
// its start written otherwise, or a capital M before a number ("M7" is maj7). Never guessed
/** @param {string} written  @returns {string | null} */
export function nameQuality(written) {
  const q = written.replace(/#/g, "♯").replace(/b/g, "♭");
  /** @type {(string | null)[]} */
  const found = [];
  for (const text of [q, q.replace(/[()]/g, "")]) {
    found.push(text, Object.hasOwn(VT.spellings, text) ? VT.spellings[text] : null);
    for (const [p, to] of VT.prefixes) if (text.startsWith(p)) found.push(to + text.slice(p.length));
    if (text[0] === "M" && /^[0-9]$/.test(text[1] || "")) found.push("maj" + text.slice(1));
  }
  return found.find((t) => t !== null && VT.named.includes(t)) ?? null;
}
// A progression typed by name ("Cmaj7 Fmaj7", "Am | Dm -> E7"), each chord written up from the major home `home`, and
// the names not read (variations.typed_chart); separators: spaces, commas, bars and arrows
/** @param {string} text  @param {number} home  @returns {{chart: MoveChord[], unread: string[]}} */
export function typedChart(text, home) {
  /** @type {MoveChord[]} */
  const chart = [];
  /** @type {string[]} */
  const unread = [];
  for (const word of text.split(/(?:->|=>|→|[|,\s])+/).filter(Boolean)) {
    const name = readChordName(word), quality = name === null ? null : nameQuality(name.quality);
    if (name === null || quality === null) { unread.push(word); continue; }
    chart.push([between(home, name.root), quality, name.bass === null ? null : between(home, name.bass)]);
  }
  return { chart, unread };
}

/** The rules, in the order the options are listed (variations.RULES)  @type {VarRule[]} */
export const VARIATION_RULES = VT.rules;
/** @param {string} id */
const ruleFamily = (id) => /** @type {VarRule} */ (VARIATION_RULES.find((r) => r.id === id)).family;

// Every rule at every place of the chart where it can be used, by rule, then by place, then by form
// (variations.options); a step that would play a chord twice (round the end of a loop) is left out, and an adding
// option giving the chords an earlier adding option gives at the same place (the rule listed first keeps them)
/** @param {MoveChord[]} chart  @param {boolean} [homeMinor]  @param {boolean} [loop]  @returns {VarOption[]} */
export function variationOptions(chart, homeMinor = false, loop = false) {
  /** @type {VarOption[]} */
  const out = [];
  for (const rule of VARIATION_RULES) {
    chart.forEach((c, i) => {
      if (rule.id === "rotation") {
        if (loop && i > 0) out.push({ rule: "rotation", at: i, gives: [] });
        return;
      }
      const [before, after] = around(chart, i, loop);
      for (const gives of formsOn(rule.id, c, before, after, homeMinor)) {
        if (playedTwice(rule.family, gives, before, after)) continue;
        const adding = rule.family === "adding";
        if (adding && out.some((p) => ruleFamily(p.rule) === "adding" && p.at === i && sameChords(p.gives, gives))) continue;
        out.push({ rule: rule.id, at: i, gives });
      }
    });
  }
  return out;
}

// The chart an option gives, with the indices of the chords added or put in place (variations.apply)
/** @param {MoveChord[]} chart  @param {VarOption} option  @returns {Varied} */
export function variationApply(chart, option) {
  const { at, gives } = option, family = ruleFamily(option.rule);
  if (family === "adding") return { chart: [...chart.slice(0, at), ...gives, ...chart.slice(at)], changed: gives.map((_, k) => at + k) };
  if (family === "replacing") return { chart: [...chart.slice(0, at), ...gives, ...chart.slice(at + 1)], changed: [at] };
  return { chart: [...chart.slice(at), ...chart.slice(0, at)], changed: [] };
}

// The loop started on each of its chords but the first, in order (variations.rotations)
/** @param {MoveChord[]} chart  @returns {MoveChord[][]} */
export const rotations = (chart) => chart.slice(1).map((_, k) => [...chart.slice(k + 1), ...chart.slice(0, k + 1)]);

// A triad as the seventh chord on its root (variations.key_seventh): on a degree of the key holding the key's triad,
// the key's seventh chord; off the key a major triad a fifth above the chord after it a dominant seventh, another a
// maj7, a minor triad a m7, a diminished one a diminished seventh; any other chord kept, its bass where it is held
/** @param {MoveChord} c  @param {MoveChord | null} after  @returns {MoveChord} */
export function keySeventh(c, after) {
  if (!["", "m", "dim"].includes(c[1])) return c;
  const deg = VT.diatonic.find((d) => d[0] === c[0]);
  const q = deg && deg[1] === c[1] ? deg[2]
    : c[1] === "" ? (after !== null && between(c[0], after[0]) === VS.fourth ? "7" : "maj7")
    : c[1] === "m" ? "m7" : "dim7";
  return [c[0], q, heldBass(c, q)];
}
// A maj7, m7 or dominant seventh chord with its ninth added where the key holds it (variations.ninth_of)
/** @param {MoveChord} c  @returns {MoveChord} */
export function ninthOf(c) {
  const q = VT.ninthOf[c[1]];
  if (q === undefined || !VT.diatonic.some((d) => d[0] === up(c[0], VS.wholeStep))) return c;
  return [c[0], q, heldBass(c, q)];
}
/** @param {MoveChord[]} a  @param {MoveChord[]} b */
const replacedAt = (a, b) => a.flatMap((c, i) => (sameMoveChord(c, b[i]) ? [] : [i]));
// A chart jazzed up a rung at a time (variations.ladder): the chart, its sevenths, the ii-Vs put in front (in a loop
// the first chord's at the end), the tritone substitutes of the dominants a fifth above the next chord, the ninths
/** @param {MoveChord[]} chart  @param {boolean} [homeMinor]  @param {boolean} [loop]
    @returns {{id: string, chart: MoveChord[], changed: number[]}[]} */
export function jazzLadder(chart, homeMinor = false, loop = false) {
  const [triads, sevenths, iiV, tritone, ninths] = VT.rungs;
  const sev = chart.map((c, i) => keySeventh(c, around(chart, i, loop)[1]));
  const adds = sev.map((c, i) => {
    const [before, after] = around(sev, i, loop);
    const g = givesOn("ii-v", c, before, after, homeMinor);
    return g === null || playedTwice("adding", g, before, after) ? [] : g;
  });
  /** @type {[MoveChord, boolean][]} */
  const items = [];
  sev.forEach((c, i) => {
    if (!(loop && i === 0)) for (const a of adds[i]) items.push([a, true]);
    items.push([c, false]);
  });
  if (loop && sev.length) for (const a of adds[0]) items.push([a, true]);
  const two = items.map((x) => x[0]);
  const three = two.map((c, i) => {
    const [before, after] = around(two, i, loop);
    const g = givesOn("tritone", c, before, after, homeMinor);
    const fifthDown = after !== null && between(c[0], after[0]) === VS.fourth;
    return g !== null && fifthDown && !playedTwice("replacing", g, before, after) ? g[0] : c;
  });
  const four = three.map(ninthOf);
  return [{ id: triads, chart: [...chart], changed: [] }, { id: sevenths, chart: sev, changed: replacedAt(chart, sev) },
    { id: iiV, chart: two, changed: items.flatMap((x, k) => (x[1] ? [k] : [])) },
    { id: tritone, chart: three, changed: replacedAt(two, three) }, { id: ninths, chart: four, changed: replacedAt(three, four) }];
}

// Which form of the ii an option is, when it is the second of the applied ii or the ii-V, else "" (variations.form_words)
/** @param {MoveChord[]} chart  @param {VarOption} option  @param {boolean} [homeMinor]  @param {boolean} [loop]
    @returns {string} */
export function variationForm(chart, option, homeMinor = false, loop = false) {
  if (option.rule !== "applied-ii" && option.rule !== "ii-v") return "";
  const [before, after] = around(chart, option.at, loop);
  const first = givesOn(option.rule, chart[option.at], before, after, homeMinor);
  return first && sameChords(first, option.gives) ? "" : VT.otherForm[option.gives[0][1]];
}

// The option in words (variations.words): "C7 added before F: the applied V7 of F". `name` names a chord in the key
// shown (the Python takes the key's name and names with moves.spelled; theory.js names no seventh chord, the page does);
// `t` says a sentence in the page's language, its {names} filled in (the guides' Util.t), the English without one
/** @type {(s: string, vars?: Record<string, unknown>) => string} */
const inEnglish = (s, vars) => (vars ? s.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m)) : s);
/** @param {(c: MoveChord) => string} name  @param {MoveChord[]} chart  @param {VarOption} option
    @param {boolean} [homeMinor]  @param {boolean} [loop]  @param {typeof inEnglish} [t]  @returns {string} */
export function variationWords(name, chart, option, homeMinor = false, loop = false, t = inEnglish) {
  if (option.rule === "rotation") {
    return t("the loop started on {chord}: {chords}", { chord: name(chart[option.at]), chords: variationApply(chart, option).chart.map(name).join(" ") });
  }
  const c = chart[option.at], [, after] = around(chart, option.at, loop);
  let what;
  if (option.rule in VT.beforeV) {
    what = t(VT.what[option.rule], { numeral: VT.beforeV[option.rule][homeMinor ? 1 : 0] });
  } else if (option.rule === "flat-vii-for-v") {
    what = famOf(c) === "dominant" ? t("the backdoor dominant of {after}", { after: name(/** @type {MoveChord} */ (after)) }) : t("♭VII in place of V");
  } else if (option.rule === "v-for-flat-vii") {
    what = t("V in place of VII");
  } else {
    what = t(VT.what[option.rule], { target: name(c), after: after === null ? "" : name(after),
      numeral: homeMinor ? t("VI in place of i") : t("vi in place of I") });
  }
  const form = variationForm(chart, option, homeMinor, loop);
  if (form) what += ", " + t(form);
  const said = { given: option.gives.map(name).join(" "), chord: name(c), what };
  return ruleFamily(option.rule) === "adding" ? t("{given} added before {chord}: {what}", said) : t("{chord} replaced by {given}: {what}", said);
}

// ---------------------------------------------------------------- the stock progressions (schemas.py)
// SCHEMAS: each {name, numerals, minor, loop, styles, source, chords: [distance above the home note, quality][]}, and
// STYLES, the styles they are listed under; what comes next in them after a chart (schemas.next_in_schemas).
const ST = TABLES.schemas;
export const SCHEMAS = ST.list, STYLES = ST.styles;
// A quality's family by its third, a minor one's diminished by its fifth, "open" with no third (schemas.third_family)
/** @param {string} quality  @returns {"maj" | "min" | "dim" | "open"} */
export function thirdFamily(quality) {
  const d = TABLES.qualities[quality].tones, [minor, major, flatFifth, fifth] = ST.degrees;
  return d.includes(major) ? "maj" : !d.includes(minor) ? "open" : d.includes(flatFifth) && !d.includes(fifth) ? "dim" : "min";
}
/** @type {Record<string, string>} */
const FAMILY_TRIAD = { maj: "", min: "m", dim: "dim" };
// A schema's chord as rich as the quality it follows (schemas.dressed)
/** @param {MoveChord} c  @param {MoveChord | null} after  @param {string} like  @returns {MoveChord} */
function dressed(c, after, like) {
  const triad = FAMILY_TRIAD[thirdFamily(c[1])];
  if (like === "5") return [c[0], "5", null];
  if (TABLES.qualities[like].tones.length <= 3) return [c[0], triad, null];
  return c[1] !== triad ? c : keySeventh(c, after);
}
// The chords with one held counted once (schemas._once), and the chart's last chord on a root and of a family, without
// its bass (schemas._back)
/** @param {[number, string][]} chords */
const heardOnce = (chords) => chords.filter((x, i) => !i || x[0] !== chords[i - 1][0] || x[1] !== chords[i - 1][1]);
/** @param {MoveChord[]} chart  @param {number} root  @param {string} family  @returns {MoveChord | null} */
function playedBefore(chart, root, family) {
  const c = chart.findLast((x) => x[0] === root && thirdFamily(x[1]) === family);
  return c ? [c[0], c[1], null] : null;
}
// What the schemas play after the chart's last chord: [{chord, run, schemas}]: the more of the last chords agree with a
// schema the earlier, then the more schemas agree with that many, then their order (each chord's schemas too); styles:
// only the schemas listed under one of them (none given: all)
/** @param {MoveChord[]} chart  @param {boolean} [homeMinor]  @param {string[]} [styles]
    @returns {{chord: MoveChord, run: number, schemas: number[]}[]} */
export function schemaNext(chart, homeMinor = false, styles = []) {
  const heard = heardOnce(chart.map((c) => [c[0], thirdFamily(c[1])]));
  if (!heard.length) return [];
  /** @type {Map<string, {chord: MoveChord, runs: Map<number, number>}>} */
  const found = new Map();
  SCHEMAS.forEach((/** @type {any} */ schema, /** @type {number} */ at) => {
    if (schema.minor !== homeMinor || (styles.length && !schema.styles.some((/** @type {string} */ s) => styles.includes(s)))) return;
    const n = schema.chords.length;
    /** @type {MoveChord[]} */
    const cs = schema.chords.map((/** @type {[number, string]} */ [d, q]) => [schema.minor ? up(VT.degrees.minorHome, d) : d, q, null]);
    const own = cs.map((c) => thirdFamily(c[1]));
    const agree = (/** @type {[number, string]} */ h, /** @type {number} */ i) => h[0] === cs[i][0] && (h[1] === own[i] || h[1] === "open");
    for (let p = 0; p < (schema.loop ? n : n - 1); p++) {
      let run = 0;
      while (run < Math.min(heard.length, n) && (schema.loop || run <= p) && agree(heard[heard.length - 1 - run], (p - run + n) % n)) run++;
      if (!run) continue;
      const q = (p + 1) % n, follows = schema.loop || q + 1 < n ? cs[(q + 1) % n] : null;
      const c = playedBefore(chart, cs[q][0], own[q]) || dressed(cs[q], follows, chart[chart.length - 1][1]);
      const key = c[0] + ":" + c[1], had = found.get(key) || { chord: c, runs: new Map() };
      had.runs.set(at, Math.max(had.runs.get(at) || 0, run));
      found.set(key, had);
    }
  });
  return [...found.values()].map(({ chord, runs }) => {
    const by = [...runs].sort((a, b) => b[1] - a[1] || a[0] - b[0]), run = by[0][1];
    return { chord, run, schemas: by.map((x) => x[0]), agree: by.filter((x) => x[1] === run).length };
  }).sort((a, b) => b.run - a.run || b.agree - a.agree || a.schemas[0] - b.schemas[0]).map(({ chord, run, schemas }) => ({ chord, run, schemas }));
}

// The borrowed dominant (schemas.borrowed_pull): the note of `a` from outside the key, its major third, and the root of
// `b`, a chord of the key a fifth below, that it climbs a half step to: [third, root], both up from the major home; else null
/** @param {MoveChord} a  @param {MoveChord} b  @returns {[number, number] | null} */
export function borrowedPull(a, b) {
  const inKey = (/** @type {number} */ d) => VT.diatonic.some((k) => k[0] === d);
  const [minorThird, majorThird, , fifth] = ST.degrees, third = up(a[0], majorThird), family = thirdFamily(b[1]);
  if (thirdFamily(a[1]) !== "maj" || qualityOf(a[1]).tones.includes(VS.majorSeventh) || inKey(third) || b[0] !== up(a[0], VS.fourth)) return null;
  const notes = family === "maj" ? [0, majorThird, fifth] : family === "min" ? [0, minorThird, fifth] : null;
  return notes && notes.every((d) => inKey(up(b[0], d))) ? [third, b[0]] : null;
}

// The step of a phrase from one chord of a major key to the next, up from its home (schemas.phrase_step): "away", iii or vi to
// ii or IV; "ready", ii or IV to V; else null
/** @param {MoveChord} a  @param {MoveChord} b  @returns {"away" | "ready" | null} */
export function phraseStep(a, b) {
  const scale = VT.diatonic.map((/** @type {[number, string, string]} */ k) => k[0]), [minorThird, majorThird] = ST.degrees;
  const stage = (/** @type {MoveChord} */ c) => {
    const family = thirdFamily(c[1]), own = scale.includes(c[0]) && (family === "maj" || family === "min")
      && scale.includes(up(c[0], family === "maj" ? majorThird : minorThird));
    return own ? ST.phrase.findIndex((/** @type {number[]} */ degrees) => degrees.includes(scale.indexOf(c[0]) + 1)) : -1;
  };
  const from = stage(a), to = stage(b);
  return from === 0 && to === 1 ? "away" : from === 1 && to === 2 ? "ready" : null;
}

// A chord as docs/next_counts.js writes it above its home note (schemas.word_of), and read back as [distance, quality]
/** @param {number} d  @param {string} family */
export const countWord = (d, family) => (family === "min" || family === "dim" ? TABLES.numerals[d].toLowerCase() : TABLES.numerals[d])
  + (family === "dim" ? "°" : family === "open" ? "5" : "");
/** @param {string} word  @returns {[number, string]} */
function readCountWord(word) {
  const numeral = word.replace(/[°5]$/, ""), upper = numeral.toUpperCase();
  return [TABLES.numerals.indexOf(upper), word.endsWith("°") ? "dim" : word.endsWith("5") ? "5" : numeral === upper ? "" : "m"];
}
// After a power chord on `last`: one chord on each root, with the schemas of all of them, none on `last` (schemas._by_root)
/** @param {{chord: MoveChord, run: number, schemas: number[]}[]} known  @param {number} last */
function byRoot(known, last) {
  /** @type {Map<number, {chord: MoveChord, run: number, schemas: number[]}>} */
  const out = new Map();
  for (const x of known) {
    if (x.chord[0] === last) continue;
    const had = out.get(x.chord[0]) || x;
    out.set(x.chord[0], { ...had, schemas: [...new Set([...had.schemas, ...x.schemas])] });
  }
  return [...out.values()];
}
// Where songs go after the chart's last chord (schemas.next_chords): the chords counted in the style's songs ("": every
// one), the most songs first, one no schema gives when enough of them go there; then the schemas' others, not counted. counts: NEXT_COUNTS of
// docs/next_counts.js (schemas.NEXT_COUNTS), which only the page that shows it loads
/** @param {MoveChord[]} chart  @param {boolean} [homeMinor]  @param {string} [style]
    @param {Record<string, Record<string, Record<string, [number, Record<string, number>]>>>} [counts]
    @returns {{chord: MoveChord, schemas: number[], songs: number, among: number, after: number}[]} */
export function songsNext(chart, homeMinor = false, style = "", counts = {}) {
  const heard = heardOnce(chart.map((c) => [c[0], thirdFamily(c[1])]));
  if (!heard.length) return [];
  const home = homeMinor ? VT.degrees.minorHome : 0, like = chart[chart.length - 1][1];
  const listed = schemaNext(chart, homeMinor, style ? [style] : []), known = like === "5" ? byRoot(listed, chart[chart.length - 1][0]) : listed;
  /** @type {[number, string][]} */
  const said = like === "5" ? heardOnce(heard.map((x) => [x[0], "open"])) : heard;
  const words = said.slice(-2).map((x) => countWord(between(home, x[0]), x[1]));
  const rows = like !== "5" && said[said.length - 1][1] === "open" ? {} : (counts[ST.countedIn[style]] || {})[homeMinor ? "minor" : "major"] || {};
  const after = [2, 1].find((n) => n <= words.length && words.slice(-n).join(" ") in rows) || 0;
  /** @type {[number, Record<string, number>]} */
  const [among, to] = after ? rows[words.slice(-after).join(" ")] : [0, {}];
  const out = Object.entries(to).flatMap(([word, songs]) => {
    const [d, q] = readCountWord(word), root = up(home, d), family = thirdFamily(q);
    const x = known.find((k) => k.chord[0] === root && (like === "5" || thirdFamily(k.chord[1]) === family));
    if (x) return [{ chord: x.chord, schemas: x.schemas, songs, among, after }];
    if (songs * ST.share < among) return [];
    // a chord off the key leans on the key's chord a fifth below, when there is one (schemas._target)
    const target = up(root, VS.fourth), inKey = VT.diatonic.some((k) => k[0] === target);
    return [{ chord: playedBefore(chart, root, family) || dressed([root, q, null], inKey ? [target, "", null] : null, like), schemas: [], songs, among, after }];
  });
  const rest = known.filter((k) => !out.some((x) => x.chord[0] === k.chord[0] && x.chord[1] === k.chord[1]));
  return [...out, ...rest.map((k) => ({ chord: k.chord, schemas: k.schemas, songs: 0, among: 0, after: 0 }))];
}

// ---------------------------------------------------------------- the applied chords (moves.py)
// For every chord of a chart, whether it is a chord added in front of another, of which kind and in front of which
// chord: the applied dominant, the tritone substitute of that dominant, the backdoor dominant, the applied ii
// (moves.applied_by_chord, one pass, each chord against the next; moves.applied_across, a chord the one pass leaves
// tried against the chords its neighbour leads into). A chart is the variations' (MoveChord: up from the major home);
// held chords (the same root, notes and bass in a row) are merged first and the results index the merged chords
// (`merge` gives each one's places). The kinds, words and distances are TABLES.applied; the major scale TABLES.major.
// A description of a chart, never a label: no move found changes.
const AT = TABLES.applied, AS = AT.steps;
const [DOMINANT, TRITONE_SUB, BACKDOOR, APPLIED_II] = AT.kinds;
/** @typedef {{root: number, family: string, bass: number}} Heard  one way to hear a chord (moves.Reading) */
/** @typedef {{c: MoveChord, root: number, family: string | null, tones: number[], bass: number}} Seen  a chord as the finder sees it (moves.Seen) */
/** @typedef {{kind: string, to: number}} Applied  an applied chord: its kind and the index of the chord it is applied to */
/** @param {MoveChord} c  @returns {Seen} */
function seen(c) {
  const q = qualityOf(c[1]);
  return { c, root: c[0], family: q.family, tones: q.tones, bass: c[2] === null ? c[0] : c[2] };
}
/** @param {Seen} a  @param {Seen} b  the same root, notes and bass (moves.Seen's equality) */
const sameSeen = (a, b) => a.root === b.root && a.bass === b.bass
  && [...a.tones].sort((x, y) => x - y).join() === [...b.tones].sort((x, y) => x - y).join();
// Successive equal chords as one: for each chord once merged, [its first place, one past its last] (moves._merge)
/** @param {MoveChord[]} chart  @returns {[number, number][]} */
export function merge(chart) {
  /** @type {[number, number][]} */
  const out = [];
  chart.forEach((c, i) => {
    const last = out[out.length - 1];
    if (last && sameSeen(seen(chart[last[0]]), seen(c))) last[1] = i + 1;
    else out.push([i, i + 1]);
  });
  return out;
}
// Rule 2 of reading a chart (moves.suspended_on_bass): a major chord over the note a whole step above its root (F/G),
// or a minor seventh or half-diminished chord over the note a fourth above it (Dm7/G), is also a suspended chord on
// its bass
/** @param {Seen} s  @returns {Heard | null} */
function suspendedOnBass(s) {
  if (s.family === null) return null;
  const step = between(s.root, s.bass);
  const seventh = s.family === "half-diminished" || (s.family === "minor" && s.tones.includes(AS.minorSeventh));
  return (s.family === "major" && step === AS.wholeStep) || (seventh && step === AS.fourth)
    ? { root: s.bass, family: "suspended", bass: s.bass } : null;
}
// Rule 3 (moves.rootless_dominant): a diminished chord a half step under the next root of another root is also the
// dominant a major third below its own root, without that root (E° before F: C7/E)
/** @param {Seen} s  @param {number | null} nextRoot  @returns {Heard | null} */
function rootlessDominant(s, nextRoot) {
  if (s.family !== "diminished" || nextRoot === null || between(s.root, nextRoot) !== AS.halfUp) return null;
  return { root: between(AS.majorThird, s.root), family: "dominant", bass: s.bass };
}
// Each chord's readings: its own, then rule 2's and rule 3's when they apply; none for a chord with no family
// (moves.readings). Rule 3's next chord is the first after it with another root
/** @param {Seen[]} chords  @returns {Heard[][]} */
function readings(chords) {
  return chords.map((s, i) => {
    if (s.family === null) return [];
    const after = chords.slice(i + 1).find((t) => t.root !== s.root);
    const others = [suspendedOnBass(s), rootlessDominant(s, after === undefined ? null : after.root)];
    return [{ root: s.root, family: s.family, bass: s.bass }, ...others.filter((r) => r !== null)];
  });
}
// Whether the chord a, a plain major chord (no maj7), counts as an applied dominant before the reading t of the next
// chord: when it holds a note outside the major home's scale, or is V of the home going to its I (moves._triad_applies)
/** @param {Seen} a  @param {Heard} t */
const triadApplies = (a, t) => plainMajor(a.c)
  && (outsideScale(a.c) || (a.root === AS.fifth && t.root === AT.homeRoot && t.family === "major"));
// Whether the reading r of a chord is of one of the three dominant kinds before the reading t of the next chord, by
// the distance up from r's root to t's (moves._applied_test): a fourth for the applied dominant (a dominant, a
// suspended chord, or a plain major triad `triad` lets in), down a half step for the tritone substitute, a whole step
// up to a major chord for the backdoor dominant
/** @param {string} kind  @param {Heard} r  @param {Heard} t  @param {boolean} triad */
function appliedTest(kind, r, t, triad) {
  const upTo = between(r.root, t.root);
  if (kind === DOMINANT) {
    return upTo === AS.fourth && (r.family === "dominant" || r.family === "suspended" || (r.family === "major" && triad));
  }
  if (kind === TRITONE_SUB) return r.family === "dominant" && upTo === AS.halfDown;
  return kind === BACKDOOR && r.family === "dominant" && upTo === AS.wholeStep && t.family === "major";
}
// The first of the three dominant kinds a reading of the chord a has before a reading of the next, or null
// (moves._dominant_kind)
/** @param {Seen} a  @param {Heard[]} ra  @param {Heard[]} rb  @returns {string | null} */
const dominantKind = (a, ra, rb) => AT.kinds.slice(0, 3)
  .find((k) => ra.some((r) => rb.some((t) => appliedTest(k, r, t, triadApplies(a, t))))) ?? null;
// The readings of the chord b an applied ii is measured from: those by which b is of its kind before its next chord
// (rc), else its dominant readings (moves._heads)
/** @param {Seen} b  @param {Heard[]} rb  @param {Heard[]} rc  @param {string | null} kind */
const heads = (b, rb, rc, kind) => (kind === null ? rb.filter((r) => r.family === "dominant")
  : rb.filter((r) => rc.some((t) => appliedTest(kind, r, t, triadApplies(b, t)))));
// Whether a reading of a chord is minor or half-diminished a fifth above one of the next chord's heads, or a half step
// above a tritone substitute (moves._applied_ii)
/** @param {Heard[]} ra  @param {Heard[]} hs  @param {string | null} kind */
const appliedIi = (ra, hs, kind) => ra.some((r) => (r.family === "minor" || r.family === "half-diminished") && hs.some((h) =>
  between(r.root, h.root) === AS.fourth || (kind === TRITONE_SUB && between(h.root, r.root) === AS.halfUp)));
// The key told minor, a minor chord on the minor home is never an applied ii (moves._home_left)
/** @param {Seen} s  @param {string | null} kind  @param {boolean} minor */
const homeLeft = (s, kind, minor) => (minor && kind === APPLIED_II && s.root === AT.minorHome && s.family === "minor" ? null : kind);
// The one pass on chords once merged; a loop is read twice in a row, the first copy kept (moves._applied)
/** @param {Seen[]} chords  @param {boolean} loop  @param {boolean} minor  @returns {(Applied | null)[]} */
function onePass(chords, loop, minor) {
  const n = chords.length, seq = loop ? [...chords, ...chords] : chords, heard = readings(seq);
  /** @type {(Applied | null)[]} */
  const out = [];
  for (let i = 0; i < n; i++) {
    if (i + 1 === seq.length) { out.push(null); continue; }
    const rb = heard[i + 1], rc = i + 2 < seq.length ? heard[i + 2] : [];
    let kind = dominantKind(seq[i], heard[i], rb);
    if (kind === null) {
      const nextKind = dominantKind(seq[i + 1], rb, rc);
      if (appliedIi(heard[i], heads(seq[i + 1], rb, rc, nextKind), nextKind)) kind = APPLIED_II;
    }
    kind = homeLeft(seq[i], kind, minor);
    out.push(kind === null ? null : { kind, to: (i + 1) % n });
  }
  return out;
}
// The chord i tried against the chords after it, `out` holding what the reading across gives them: the next chord,
// then the chord that one is applied to, along that chain; the first for which a test holds is the target; with n
// (a loop read twice), a candidate stays less than n chords on (moves._across_target)
/** @param {Seen[]} seq  @param {Heard[][]} heard  @param {(Applied | null)[]} out  @param {number} i
    @param {number | null} n  @returns {Applied | null} */
function acrossTarget(seq, heard, out, i, n) {
  /** @type {number | null} */
  let j = i + 1;
  while (j !== null && j < seq.length && (n === null || j - i < n)) {
    /** @type {Applied | null} */
    const to = out[j];
    const kd = to !== null && to.kind !== APPLIED_II ? to.kind : null;
    const rc = to !== null && kd !== null ? heard[to.to] : [];
    let kind = dominantKind(seq[i], heard[i], heard[j]);
    if (kind === null && appliedIi(heard[i], heads(seq[j], heard[j], rc, kd), kd)) kind = APPLIED_II;
    if (kind !== null) return { kind, to: j };
    j = to === null ? null : to.to;
  }
  return null;
}
// The reading across on chords once merged, from the last chord to the first (moves._across)
/** @param {Seen[]} chords  @param {boolean} loop  @param {boolean} minor  @returns {(Applied | null)[]} */
function across(chords, loop, minor) {
  const n = chords.length, seq = loop ? [...chords, ...chords] : chords, heard = readings(seq);
  const one = onePass(seq, false, false);   // the one pass, before the minor home is left
  /** @type {(Applied | null)[]} */
  const out = seq.map(() => null);
  for (let i = seq.length - 1; i >= 0; i--) {
    const found = one[i] || acrossTarget(seq, heard, out, i, loop ? n : null);
    const kind = homeLeft(seq[i], found === null ? null : found.kind, minor);
    out[i] = kind === null || found === null ? null : { kind, to: found.to };
  }
  return out.slice(0, n).map((a) => (a === null ? null : { kind: a.kind, to: a.to % n }));
}
/** @param {MoveChord[]} chart */
const mergedSeen = (chart) => merge(chart).map(([first]) => seen(chart[first]));
// For each chord once merged, its kind and the chord it is applied to (the next; with `loop`, the first for the last),
// or null: the one pass (moves.applied_by_chord); `minor`, the key told minor, leaves the minor home chord
/** @param {MoveChord[]} chart  @param {boolean} [loop]  @param {boolean} [minor]  @returns {(Applied | null)[]} */
export const appliedByChord = (chart, loop = false, minor = false) => onePass(mergedSeen(chart), loop, minor);
// The same read across (moves.applied_across): D7 Dm7 G7 Cmaj7 gives D7 applied to G7, index 2
/** @param {MoveChord[]} chart  @param {boolean} [loop]  @param {boolean} [minor]  @returns {(Applied | null)[]} */
export const appliedAcross = (chart, loop = false, minor = false) => across(mergedSeen(chart), loop, minor);
// The indices of the chords left without the applied chords (moves.left_chords)
/** @param {(Applied | null)[]} applied  @returns {number[]} */
export const leftChords = (applied) => applied.flatMap((a, i) => (a === null ? [i] : []));
// The places of the chords strictly between the chord i and the chord `to` it is applied to, among n chords: a loop's
// target may come round past the end (moves._between)
/** @param {number} i  @param {number} to  @param {number} n  @returns {number[]} */
export const chordsBetween = (i, to, n) => [...Array(between(i + 1, to, n)).keys()].map((s) => up(i, 1 + s, n));
/** @param {string[]} names  the chords between, named: ", across Dm7", or nothing */
const acrossWords = (names) => (names.length ? `, ${AT.across} ${names.join(" ")}` : "");
// An applied chord in words, its target named as given: "the applied dominant of F", "the ii of C7", with the chords
// between "the applied dominant of G7, across Dm7" (moves.applied_words); short, under a chord, "V of G7, across Dm7"
// (moves.applied_mark)
/** @param {string} kind  @param {string} target  @param {string[]} [over]  @returns {string} */
export const appliedWords = (kind, target, over = []) => `${AT.words[kind]} ${target}${acrossWords(over)}`;
/** @param {string} kind  @param {string} target  @param {string[]} [over]  @returns {string} */
export const appliedMark = (kind, target, over = []) => `${AT.marks[kind]} ${target}${acrossWords(over)}`;
// For each chord of a chart once merged, the words of an applied chord read across (the mark when `short`), its
// target and the chords between named by `name`, null for a chord left (moves.chord_applied_words, which takes the
// key's name; here a function that names a chord in the key, and the key told minor or not)
/** @param {(c: MoveChord) => string} name  @param {MoveChord[]} chart  @param {boolean} [loop]  @param {boolean} [minor]
    @param {boolean} [short]  @returns {(string | null)[]} */
export function chordAppliedWords(name, chart, loop = false, minor = false, short = false) {
  const merged = merge(chart).map(([first]) => chart[first]), found = appliedAcross(chart, loop, minor);
  const say = short ? appliedMark : appliedWords;
  return found.map((a, i) => (a === null ? null
    : say(a.kind, name(merged[a.to]), chordsBetween(i, a.to, found.length).map((k) => name(merged[k])))));
}
// The line of the chords left, read across: "Left without the applied chords: Cmaj7 Fmaj7"; null when no chord is
// applied (moves.chord_left_words)
/** @param {(c: MoveChord) => string} name  @param {MoveChord[]} chart  @param {boolean} [loop]  @param {boolean} [minor]
    @returns {string | null} */
export function chordLeftWords(name, chart, loop = false, minor = false) {
  const merged = merge(chart).map(([first]) => chart[first]), found = appliedAcross(chart, loop, minor);
  const left = leftChords(found);
  return left.length === found.length ? null : `${AT.left}: ${left.map((i) => name(merged[i])).join(" ")}`;
}

// ---------------------------------------------------------------- chords left waiting (waiting.py), on any note clock
// Which chord waits for which, read left to right with a pile, or round a loop as a ring of steps; every rule compares
// places on the chain of fifths, so the same readings hold on 19 and 31 notes (waiting.py says the rules, their
// sources and the home score, a heuristic of this program). A chord is {place, family, seventh}: its root as a place
// on the chain of fifths from C (fifths up), "maj", "min" or "dim", and "", "7", "maj7", "m7", "ø7" or "°7"; a key
// {tonic, mode}: a place, and a mode of TABLES.waiting.modes; a clock [n, g]: n notes, a fifth of g steps.
/** @typedef {{place: number, family: string, seventh: string}} WaitChord */
/** @typedef {{tonic: number, mode: string}} WaitKey */
/** @typedef {[number, number]} WaitClock */
const WT = TABLES.waiting;
/** @type {(place: number, clock: WaitClock) => number} */
export const clockNote = (place, [n, g]) => up(0, place * g, n);
/** @type {(a: number, b: number, clock: WaitClock) => boolean} */
const sameNote = (a, b, clock) => clockNote(a, clock) === clockNote(b, clock);
/** @type {(c: WaitChord) => number[]} its notes as places from C */
export function waitPlaces(c) {
  const s = /** @type {Record<string, number | null>} */ (WT.seventhPlace)[c.seventh];
  return [...WT.familyPlaces[c.family].map((/** @type {number} */ p) => c.place + p), ...(s === null || s === undefined ? [] : [c.place + s])];
}
/** @type {(key: WaitKey, clock: WaitClock) => Set<number>} */
const modeNotes = (key, clock) => new Set([...Array(7).keys()].map((j) => clockNote(key.tonic + WT.modes[key.mode] + j, clock)));
/** @type {(c: WaitChord, key: WaitKey, clock: WaitClock) => boolean} */
export function inMode(c, key, clock) {
  const scale = modeNotes(key, clock);
  return WT.familyPlaces[c.family].every((/** @type {number} */ p) => scale.has(clockNote(c.place + p, clock)));
}
/** @type {(c: WaitChord, key: WaitKey, clock: WaitClock) => boolean} */
export const isTonic = (c, key, clock) => sameNote(c.place, key.tonic, clock);
// The rule by which y waits for, and is settled by, the later chord x, or null (waiting.dep)
/** @type {(y: WaitChord, x: WaitChord, key: WaitKey, clock: WaitClock, pop?: boolean) => string | null} */
export function waitDep(y, x, key, clock, pop = false) {
  const d = y.place - x.place, at = (/** @type {number} */ k) => sameNote(d, k, clock), P = WT.places;
  const major = y.family === "maj", dominant = major && y.seventh === "7";
  if (at(0) && y.family === x.family) return "prolongs";
  if (at(P.fifth) && major && y.seventh !== "maj7") return "V/X";
  if (at(P.fifth) && inMode(y, key, clock) && inMode(x, key, clock)) return "diatonic fifth";
  if (at(P["leading tone"]) && y.family === "dim") return "vii°/X";
  if (at(P.fifth) && y.family === "min") return "ii before V";
  if (at(P["flat two"]) && dominant && x.seventh === "") return "tritone sub";
  const ry = y.place - key.tonic, rx = x.place - key.tonic;
  if (sameNote(rx, P.fifth, clock) && x.family === "maj") {
    if (sameNote(ry, P.fourth, clock)) return "IV → V";
    if (sameNote(ry, P["flat six"], clock)) return "♭VI → V";
  }
  if (pop) for (const [a, b, name] of WT.popSteps) if (sameNote(ry, a, clock) && sameNote(rx, b, clock)) return name;
  // The three jazz moves, tried last (waiting.py's docstring: Levine, Tymoczko, Demsey)
  if (y.seventh === "°7" && at(P.tritone) && x.family === "maj") return "passing °7";
  if (dominant && x.family === "maj" && x.seventh === "7" && (at(P["flat two"]) || at(P["chromatic half step"]))) return "half-step V7";
  if (y.seventh === "maj7" && x.seventh === "maj7" && at(P["major third"])) return "major-third keys";
  return null;
}
// The leading note of x that y holds, when y is its dominant or its leading-tone chord: the note and the root it climbs a
// half step to, as places, whether the note is outside the key and whether the root is the tonic; else null (waiting.climb)
/** @type {(y: WaitChord, x: WaitChord, key: WaitKey, clock: WaitClock) => {note: number, root: number, outside: boolean, home: boolean} | null} */
export function waitClimb(y, x, key, clock) {
  if (!["V/X", "vii°/X"].includes(waitDep(y, x, key, clock) || "")) return null;
  const note = x.place + WT.places["leading tone"];
  return { note, root: x.place, outside: !modeNotes(key, clock).has(clockNote(note, clock)), home: isTonic(x, key, clock) };
}
// The pile after each chord, read left to right (waiting.pile)
/** @type {(chords: WaitChord[], key: WaitKey, clock: WaitClock, pop?: boolean) => WaitChord[][]} */
export function waitPile(chords, key, clock, pop = false) {
  /** @type {WaitChord[]} */ const st = [];
  return chords.map((x) => { while (st.length && waitDep(st[st.length - 1], x, key, clock, pop)) st.pop(); st.push(x); return [...st]; });
}
// How many chords of a pile wait: less a tonic chord at its bottom and one on its top (waiting.waiting)
/** @type {(p: WaitChord[], key: WaitKey, clock: WaitClock) => number} */
export function waitCount(p, key, clock) {
  let n = p.length;
  if (n && isTonic(p[0], key, clock)) n--;
  if (p.length > 1 && isTonic(p[p.length - 1], key, clock)) n--;
  return n;
}
// A loop's steps, each chord to the next and the last back to the first: the rule, or null (waiting.ring)
/** @type {(loop: WaitChord[], key: WaitKey, clock: WaitClock, pop?: boolean) => (string | null)[]} */
export const waitRing = (loop, key, clock, pop = false) => loop.map((c, i) => waitDep(c, loop[(i + 1) % loop.length], key, clock, pop));
/** @type {(key: WaitKey) => WaitChord} */
const tonicChord = (key) => ({ place: key.tonic, family: WT.tonicFamily[key.mode], seventh: "" });
// How strongly a loop leans towards a key (waiting.home_score: a heuristic of this program)
/** @type {(loop: WaitChord[], key: WaitKey, clock: WaitClock, pop?: boolean) => number} */
export function homeScore(loop, key, clock, pop = false) {
  let s = 0;
  waitRing(loop, key, clock, pop).forEach((why, i) => {
    const c = loop[i], next = loop[(i + 1) % loop.length];
    if (why) s += WT.cadential.includes(why) && isTonic(next, key, clock) ? 3 : 1;
    s += inMode(c, key, clock) ? 0.5 : -1;
    if (isTonic(c, key, clock)) s += 0.5;
  });
  const last = loop[loop.length - 1];
  if (!isTonic(last, key, clock) && waitDep(last, tonicChord(key), key, clock, pop)) s += 1;
  if (key.mode !== "major" && key.mode !== "minor") s -= 1.5;
  return s;
}
// The key a loop leans towards and its score: every tonic from -7 to 7 places, every mode; ties to `prefer` (waiting.home)
/** @type {(loop: WaitChord[], clock: WaitClock, pop?: boolean, prefer?: number | null) => [WaitKey, number]} */
export function waitHome(loop, clock, pop = false, prefer = null) {
  /** @type {[WaitKey, number] | null} */ let best = null;
  for (let t = -7; t <= 7; t++) for (const mode of Object.keys(WT.modes)) {
    const key = { tonic: t, mode }, sc = homeScore(loop, key, clock, pop);
    if (!best || sc > best[1] + 1e-9 || (Math.abs(sc - best[1]) < 1e-9 && prefer !== null && t === prefer && best[0].tonic !== prefer)) best = [key, sc];
  }
  return /** @type {[WaitKey, number]} */ (best);
}
// The kind of a phrase's ending from its last two chords, or null (waiting.ending)
/** @type {(a: WaitChord, b: WaitChord, key: WaitKey, clock: WaitClock) => string | null} */
export function waitEnding(a, b, key, clock) {
  const ra = a.place - key.tonic, rb = b.place - key.tonic, at = (/** @type {number} */ r, /** @type {number} */ k) => sameNote(r, k, clock);
  if (at(rb, 0)) {
    for (const [k, name] of /** @type {[number, string][]} */ ([[1, "authentic"], [5, "authentic (vii°)"], [-1, "plagal"], [-2, "♭VII → I"], [-4, "♭VI → I"]])) if (at(ra, k)) return name;
    return null;
  }
  if (at(rb, 1)) return at(ra, -4) && a.family === "min" ? "Phrygian half" : "half";
  if (at(ra, 1) && (at(rb, 3) || at(rb, -4))) return "deceptive";
  if (at(rb, -1)) return "ends on IV";
  if (at(rb, 3)) return "ends on vi";
  return null;
}
// A note's name from its place on the chain of fifths from C: one name per place (waiting.name)
/** @type {(place: number) => string} */
export function placeName(place) {
  const k = place + 1, sharps = Math.floor(k / 7), L = WT.letters;
  return L[((k % 7) + 7) % 7] + (sharps > 0 ? "♯".repeat(sharps) : "♭".repeat(-sharps));
}
// A note's degree from its places above the tonic, spelled as the note is: "7", "♭3", "♯4" (waiting.degree)
/** @type {(above: number) => string} */
export const placeDegree = (above) => { const note = placeName(above); return note.slice(1) + ("CDEFGAB".indexOf(note[0]) + 1); };
// A note of 12 as a place on the chain of fifths from C, ♭II (-5) to ♯IV (6) (waiting.place_of; 12 notes)
/** @type {(semitones: number) => number} */
export function placeOf(semitones) {
  const twelve = /** @type {WaitClock} */ (WT.clocks["12"]);
  for (let p = -5; p <= 6; p++) if (clockNote(p, twelve) === up(0, semitones, twelve[0])) return p;
  throw new Error(String(semitones));
}
// A note's place on the chain of fifths from C, from its name (a letter, then ♯ or ♭ signs; waiting.place_of_name)
/** @type {(note: string) => number} */
export const placeOfName = (note) => WT.letters.indexOf(note[0]) - 1 + 7 * ([...note].filter((x) => x === "♯").length - [...note].filter((x) => x === "♭").length);
// The chords offered next in a key: the mode's triads by degree, then the applied dominant seventh of each but the
// diminished one (waiting.candidates)
/** @type {(key: WaitKey, clock: WaitClock) => WaitChord[]} */
export function waitCandidates(key, clock) {
  const low = WT.modes[key.mode], inW = (/** @type {number} */ r) => r >= low && r < low + 7;
  const degrees = [...Array(7).keys()].map((j) => low + j).sort((a, b) => up(0, a * 4, 7) - up(0, b * 4, 7));
  const family = (/** @type {number} */ r) => (!inW(r + 1) ? "dim" : inW(r + 4) ? "maj" : "min");
  const all = [...degrees.map((r) => ({ place: key.tonic + r, family: family(r), seventh: "" })),
    ...degrees.filter((r) => family(r) !== "dim").map((r) => ({ place: key.tonic + r + WT.places.fifth, family: "maj", seventh: "7" }))];
  const seen = new Set();
  return all.filter((c) => { const k = `${clockNote(c.place, clock)}:${c.family}:${c.seventh}`; return seen.has(k) ? false : (seen.add(k), true); });
}
/** @type {(p: WaitChord[], x: WaitChord, key: WaitKey, clock: WaitClock, pop: boolean) => WaitChord[]} */
function waitPush(p, x, key, clock, pop) {
  const st = [...p];
  while (st.length && waitDep(st[st.length - 1], x, key, clock, pop)) st.pop();
  return [...st, x];
}
/** @type {(p: WaitChord[], seq: WaitChord[], key: WaitKey, clock: WaitClock, pop: boolean) => number} */
const waitAfter = (p, seq, key, clock, pop) => waitCount(seq.reduce((q, x) => waitPush(q, x, key, clock, pop), p), key, clock);
/** @type {(p: WaitChord[], z: WaitChord, key: WaitKey, clock: WaitClock, pop: boolean) => number} */
function waitSettles(p, z, key, clock, pop) {
  let n = 0;
  for (let i = p.length - 1; i >= 0 && waitDep(p[i], z, key, clock, pop); i--) n++;
  return n;
}
// The pile holds the tonic alone (waiting.at_home)
/** @type {(p: WaitChord[], key: WaitKey, clock: WaitClock) => boolean} */
export const waitAtHome = (p, key, clock) => p.length === 1 && isTonic(p[0], key, clock);
// The fewest candidates, each settled by the next, after which the pile holds the tonic alone: [] when it already
// does, null when none is found within `limit` states (waiting.way_home)
/** @type {(p: WaitChord[], key: WaitKey, clock: WaitClock, pop?: boolean, limit?: number) => WaitChord[] | null} */
export function wayHome(p, key, clock, pop = false, limit = 4000) {
  if (waitAtHome(p, key, clock)) return [];
  const cs = waitCandidates(key, clock), s = [...p].reverse();
  const eat = (/** @type {number} */ i, /** @type {WaitChord} */ y) => { while (i < s.length && waitDep(s[i], y, key, clock, pop)) i++; return i; };
  /** @type {Map<string, string | null>} */ const prev = new Map();
  /** @type {[number, number][]} */ const queue = [];
  cs.forEach((y, j) => { const st = [eat(0, y), j], k = st.join(); if (!prev.has(k)) { prev.set(k, null); queue.push(/** @type {[number, number]} */ (st)); } });
  while (queue.length) {
    const [i, j] = /** @type {[number, number]} */ (queue.shift()), here = `${i},${j}`;
    if (i === s.length && isTonic(cs[j], key, clock)) {
      /** @type {WaitChord[]} */ const path = [];
      for (let at = /** @type {string | null | undefined} */ (here); at; at = prev.get(at)) path.unshift(cs[+at.split(",")[1]]);
      return path;
    }
    cs.forEach((y2, j2) => {
      if (!waitDep(cs[j], y2, key, clock, pop)) return;
      const k = `${eat(i, y2)},${j2}`;
      if (!prev.has(k)) { prev.set(k, here); queue.push([eat(i, y2), j2]); }
    });
    if (prev.size > limit) break;
  }
  return null;
}
// What could come after a pile (bottom first): groups resolve, prolong, tension and home, each item {chords, why,
// waits} (waiting.next_chords)
/** @typedef {{chords: WaitChord[], why: string, waits: number}} WaitNext */
/** @type {(p: WaitChord[], key: WaitKey, clock: WaitClock, pop?: boolean) => {resolve: WaitNext[], prolong: WaitNext[], tension: WaitNext[], home: WaitNext[]}} */
export function nextChords(p, key, clock, pop = false) {
  const top = p[p.length - 1], cs = waitCandidates(key, clock), homeNow = waitAtHome(p, key, clock);
  const same = (/** @type {WaitChord} */ a, /** @type {WaitChord} */ b) => sameNote(a.place, b.place, clock) && a.family === b.family;
  const item = (/** @type {WaitChord[]} */ chords, /** @type {string} */ why) => ({ chords, why, waits: waitAfter(p, chords, key, clock, pop) });
  const resolve = homeNow ? [] : cs.map((z) => ({ z, n: waitSettles(p, z, key, clock, pop) })).filter(({ z, n }) => n && !same(z, top))
    .sort((a, b) => b.n - a.n).slice(0, 5).map(({ z }) => item([z], waitDep(top, z, key, clock, pop) || ""));
  const prolong = WT.familySevenths[top.family].filter((/** @type {string} */ s) => s !== top.seventh)
    .map((/** @type {string} */ seventh) => item([{ place: top.place, family: top.family, seventh }], "prolongs"));
  /** @type {{it: WaitNext, back: boolean, far: boolean}[]} */ const tension = [];
  for (const z of cs) {
    if (waitSettles(p, z, key, clock, pop) || sameNote(z.place, top.place, clock)) continue;
    const w = cs.find((w) => waitDep(z, w, key, clock, pop)
      && (homeNow ? isTonic(w, key, clock) && w.family === top.family : waitDep(top, w, key, clock, pop)));
    if (w) tension.push({ it: item([z, w], waitDep(z, w, key, clock, pop) || ""), back: sameNote(w.place, top.place, clock),
      far: !sameNote(z.place - top.place, WT.places.fifth, clock) });
  }
  tension.sort((a, b) => +a.back - +b.back || +a.far - +b.far);
  const way = wayHome(p, key, clock, pop);
  return { resolve, prolong, tension: tension.slice(0, 6).map((x) => x.it), home: way && way.length ? [item(way, "way home")] : [] };
}
// A chord of 12 notes, from its root's name and its notes as half steps above the root, read on the chain: the first
// family whose triad it holds, and its seventh; null with none of the three triads (waiting.chord_of; 12 notes)
/** @type {(root: string, tones: number[]) => WaitChord | null} */
export function waitChordOf(root, tones) {
  const family = Object.keys(WT.twelveTriads).find((f) => WT.twelveTriads[f].every((/** @type {number} */ t) => tones.includes(t)));
  if (!family) return null;
  const seventh = family === "maj" ? (tones.includes(10) ? "7" : tones.includes(11) ? "maj7" : "")
    : family === "min" ? (tones.includes(10) ? "m7" : "")
    : tones.includes(10) ? "ø7" : tones.includes(9) ? "°7" : "";
  return { place: placeOfName(root), family, seventh };
}
// A chord's quality as the chart names it (waiting.QUALITY)
/** @type {(c: WaitChord) => string} */
export const waitQuality = (c) => WT.quality[`${c.family}:${c.seventh}`];
// The note at a place as half steps of 12 above place 0, fractional on 19 and 31 notes (waiting.semitones)
/** @type {(place: number, clock: WaitClock) => number} */
export const clockSemitones = (place, clock) => (clockNote(place, clock) * 12) / clock[0];

// ---------------------------------------------------------------- harmony trees (harmony_tree.py)
// The cheapest ways to nest a chord sequence, each part headed by its last chord, a cut explained when the left part's
// last chord waits for the right part's (waitDep), the rhythm choosing among them; harmony_tree.py says the rules, the
// costs and their sources. A tree is {lo, hi, cost, cut, why, left, right}: chords lo..hi-1, a leaf when left is null.
/** @typedef {{lo: number, hi: number, cost: number, cut: number | null, why: string | null, left: HarmonyTree | null, right: HarmonyTree | null}} HarmonyTree */
/** @typedef {{rule: number, unexplained: number, rhythm: number}} TreeCosts */
const HT = TABLES.harmonyTree;
// The metrical strength of a chord starting `onset` beats after the first, in bars of `bar` beats (harmony_tree.strength)
/** @type {(onset: number, bar: number) => number} */
export function treeStrength(onset, bar) {
  if (onset % bar) return 0;
  let v = 1, m = Math.floor(onset / bar);
  while (m % 2 === 0 && v < HT.strongest) { m /= 2; v += 1; }
  return v;
}
// The strength of each chord, from the beats each lasts (harmony_tree.strengths)
/** @type {(beats: number[], bar: number) => number[]} */
export function treeStrengths(beats, bar) {
  let at = 0;
  return beats.map((b) => { const s = treeStrength(at, bar); at += b; return s; });
}
// The `count` cheapest trees, cheapest first, ties in the order the cuts are tried (harmony_tree.trees)
/** @type {(chords: (WaitChord | null)[], strong: number[], key: WaitKey, clock: WaitClock, pop?: boolean, costs?: TreeCosts, count?: number) => HarmonyTree[]} */
export function harmonyTrees(chords, strong, key, clock, pop = false, costs = HT.costs, count = 3) {
  const n = chords.length;
  /** @type {Map<string, HarmonyTree[]>} */ const best = new Map();
  for (let i = 0; i < n; i++) best.set(i + "," + (i + 1), [{ lo: i, hi: i + 1, cost: 0, cut: null, why: null, left: null, right: null }]);
  for (let size = 2; size <= n; size++) {
    for (let lo = 0; lo + size <= n; lo++) {
      const hi = lo + size, top = size > 2 ? Math.max(...strong.slice(lo + 1, hi)) : 0, head = chords[hi - 1];
      /** @type {HarmonyTree[]} */ const found = [];
      for (let cut = lo + 1; cut < hi; cut++) {
        const y = chords[cut - 1], why = y && head ? waitDep(y, head, key, clock, pop) : null;
        let pay = why ? costs.rule : costs.unexplained;
        if (size > 2) pay += costs.rhythm * HT.rhythm[Math.min(top - strong[cut], HT.strongest)];
        for (const a of /** @type {HarmonyTree[]} */ (best.get(lo + "," + cut)))
          for (const b of /** @type {HarmonyTree[]} */ (best.get(cut + "," + hi)))
            found.push({ lo, hi, cost: a.cost + b.cost + pay, cut, why, left: a, right: b });
      }
      found.sort((a, b) => a.cost - b.cost);
      best.set(lo + "," + hi, found.slice(0, count));
    }
  }
  return n ? /** @type {HarmonyTree[]} */ (best.get("0," + n)) : [];
}
// Every part of a tree, the tree first, then its left part's, then its right part's (Tree.parts)
/** @type {(t: HarmonyTree) => HarmonyTree[]} */
export const treeParts = (t) => (t.left && t.right ? [t, ...treeParts(t.left), ...treeParts(t.right)] : [t]);
// The tree as brackets of the chords' names (Tree.text)
/** @type {(t: HarmonyTree, names: string[]) => string} */
export const treeText = (t, names) => (t.left && t.right ? `(${treeText(t.left, names)} ${treeText(t.right, names)})` : names[t.lo]);
