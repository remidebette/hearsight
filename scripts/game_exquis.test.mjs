// The reader's own Exquis in the Tonnetz game (docs/guide_exquis.js deviceLayout and onGrid, docs/tonnetz.html): the
// keyboard's layout read from its notes, and where its 61 pads lie on the game's grid (a fifth to the right, a major
// third up-right), in the tilted Tonnetz (the pads are places of the grid, in one piece) and in the Exquis's own layout
// (the places whose note a pad holds).
import { createRequire } from "node:module";
import { describe, expect, test } from "vitest";
import * as Theory from "../hearsight/webui/theory.js";

const GuideExquis = createRequire(import.meta.url)("../docs/guide_exquis.js");
const { deviceLayout, onGrid } = GuideExquis;
const seen = Theory.SEEN_PADS, steps = Theory.padNote;
const unturn = ([a, b]) => [-b, a + b];

// The game's grid round a home note: 7 rows, the places drawn as the page draws them (x within the drawing)
function grid(home) {
  const drawn = [];
  for (let j = 0; j < 7; j++) for (let i = -6; i <= 6; i++) {
    const x = 240 + 60 * i + 30 * (j - 3);
    if (x >= 28 && x <= 452) drawn.push([i, j]);
  }
  return { drawn, note: (i, j) => home + 7 * i + 4 * (j - 3) };
}
const tilted = (low) => seen.map(([a, b]) => low + steps("tonnetz", a, b));
const straight = (low) => seen.map(unturn).map(([a, b]) => low + steps("exquis", a, b));

describe("the keyboard's layout from its notes", () => {
  test("the tilted Tonnetz and the Exquis's own, any pad 0", () => {
    for (const low of [12, 25, 48, 60]) {
      expect(deviceLayout(tilted(low), seen, steps)).toEqual({ pads: "tonnetz", low });
      expect(deviceLayout(straight(low), seen, steps)).toEqual({ pads: "exquis", low });
    }
  });
  test("the tilted Tonnetz spans 70 half steps with every note once; the Exquis's own 40 with repeats", () => {
    expect(Math.max(...tilted(0)) - Math.min(...tilted(0))).toBe(70);
    expect(new Set(tilted(0)).size).toBe(61);
    expect(Math.max(...straight(0)) - Math.min(...straight(0))).toBe(40);
    expect(new Set(straight(0)).size).toBe(41);
  });
  test("another layout, a wrong length or nothing: none", () => {
    const other = seen.map(([a, b]) => 50 + 5 * a + 2 * b);
    expect(deviceLayout(other, seen, steps)).toBe(null);
    expect(deviceLayout(tilted(40).slice(1), seen, steps)).toBe(null);
    expect(deviceLayout(null, seen, steps)).toBe(null);
  });
});

describe("the pads on the game's grid", () => {
  const { drawn, note } = grid(60);
  test("tilted, centred on the home note: one piece, each place holding its pad's note", () => {
    // pad 30 (the middle one, 35 half steps above pad 0) on C4
    const g = onGrid({ pads: "tonnetz", low: 25, seen, steps, note, drawn });
    const on = drawn.filter(([i, j]) => g.on(i, j));
    expect(g.count).toBe(on.length);
    expect(on.length).toBeGreaterThan(40);
    expect(g.on(0, 3)).toBe(true);
    // every pad is a place, each with the pad's note, 61 different places
    const places = [];
    for (let i = -20; i <= 20; i++) for (let j = -20; j <= 20; j++) if (g.on(i, j)) places.push(note(i, j));
    expect(places.length).toBe(61);
    expect(places.sort((a, b) => a - b)).toEqual(tilted(25).sort((a, b) => a - b));
    // its places listed, for the page to draw enough of the grid: 11 rows, 21 half places across (pad 0 to pad 60)
    expect(g.places.length).toBe(61);
    expect(g.places.every(([i, j]) => g.on(i, j))).toBe(true);
    const rows = g.places.map(([, j]) => j), across = g.places.map(([i, j]) => 2 * i + j);
    expect(Math.max(...rows) - Math.min(...rows)).toBe(10);
    expect(Math.max(...across) - Math.min(...across)).toBe(20);
  });
  test("tilted: an octave up moves the outline, the notes still the pads'", () => {
    const g = onGrid({ pads: "tonnetz", low: 37, seen, steps, note, drawn });
    const held = new Set(tilted(37));
    for (const [i, j] of drawn) if (g.on(i, j)) expect(held.has(note(i, j))).toBe(true);
  });
  test("tilted, far off the grid: no place", () => {
    const g = onGrid({ pads: "tonnetz", low: 200, seen, steps, note, drawn });
    expect(g.count).toBe(0);
    expect(drawn.some(([i, j]) => g.on(i, j))).toBe(false);
    expect(g.places).toEqual([]);
  });
  test("the Exquis's own layout: the places whose note is on a pad", () => {
    const g = onGrid({ pads: "exquis", low: 48, seen, steps, note, drawn });
    for (const [i, j] of drawn) expect(g.on(i, j)).toBe(note(i, j) >= 48 && note(i, j) <= 88);
    expect(g.count).toBe(drawn.filter(([i, j]) => note(i, j) >= 48 && note(i, j) <= 88).length);
  });
});

// The big grid (docs/tonnetz.html BIG_BOX, eleven rows, 115 places, drawn on a wide screen or with an Exquis set up):
// a tilted Exquis whose middle pad (pad 30, 35 half steps above pad 0) is on the home note lies in it whole, and a
// straight one whose middle note (20 above pad 0) is the home note has each of its 41 notes on a place of it
describe("the big grid holds the keyboard", () => {
  const home = 60, drawn = [];
  for (let j = -2; j <= 8; j++) for (let i = -30; i <= 30; i++) {
    const x = 240 + 60 * i + 30 * (j - 3);
    if (x >= -60 && x <= 540) drawn.push([i, j]);
  }
  const note = (i, j) => home + 7 * i + 4 * (j - 3);
  test("115 places", () => expect(drawn.length).toBe(115));
  test("the tilted Tonnetz, whole", () => {
    const on = onGrid({ pads: "tonnetz", low: home - 35, seen, steps, note, drawn });
    expect(on.places.length).toBe(61);
    expect(on.count).toBe(61);
  });
  test("the Exquis's own, every note", () => {
    const notes = new Set(drawn.map(([i, j]) => note(i, j)));
    for (const m of straight(home - 20)) expect(notes.has(m), String(m)).toBe(true);
  });
});
