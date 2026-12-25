// The gritty guitar (docs/guide_sound.js, DRIVE; hearsight/webui/sound.js, driven), in Node on the stand-ins of
// scripts/sound_world.js: the clean guitar's samples, fetched once for both sounds, each note at the same level, sent
// through one amplifier (soft clipping, a low-pass) into the player's chain; the clean guitar goes straight there.
import { createRequire } from "node:module";
import { afterEach, expect, test } from "vitest";
import { SoundPlayer } from "../hearsight/webui/sound.js";

const require = createRequire(import.meta.url);
const { soundWorld, settle } = require("./sound_world.js");
const URL_ = SoundPlayer.SOUNDFONTS.fluid + "electric_guitar_clean-mp3.js";
const CHORD = [40, 60, 64, 67];
const FONT = "MIDI.Soundfont.electric_guitar_clean = {" + ["E2", "C4", "E4", "G4"].map((n) =>
  `"${n}": "data:audio/mp3;base64,${btoa(n)}"`).join(",") + "}";
const GLOBALS = ["window", "document", "caches", "fetch", "localStorage", "SoundPlayer"];
const before = GLOBALS.map((k) => [k, Object.getOwnPropertyDescriptor(globalThis, k)]);
afterEach(() => { for (const [k, d] of before) if (d) Object.defineProperty(globalThis, k, d); else delete globalThis[k]; });

// The guides' sound afresh with this one chosen: a chord struck twice; the nodes made by each strike
async function strikes(name, w) {
  const define = (k, value) => Object.defineProperty(globalThis, k, { configurable: true, writable: true, value });
  define("window", Object.assign(w.window, { location: { search: "" } })); define("document", w.document);
  define("caches", w.caches); define("fetch", w.fetch); define("SoundPlayer", SoundPlayer);
  define("localStorage", { getItem: (k) => (k === "transcriptor.guideSound" ? name : null), setItem() {} });
  const path = require.resolve("../docs/guide_sound.js");
  delete require.cache[path];
  const G = require(path);
  await G.shared;
  await G.ready(CHORD);
  await settle(12);
  const ctx = w.log.contexts.at(-1), out = [];
  for (let i = 0; i < 2; i++) { const at = ctx.nodes.length; G.strike(CHORD, 1); out.push(ctx.nodes.slice(at)); }
  return { chain: ctx.nodes[0], out };
}
const notes = (made) => made.filter((n) => n.kind === "source").map((n) => n.to[0]);   // each note's gain
const levels = (made) => notes(made).map((g) => g.gain.events[0][1]);

test("the gritty guitar: the clean one's notes through one soft clipping, made once", async () => {
  const w = soundWorld({ site: { [URL_]: FONT } });
  const clean = await strikes("clean", w), grit = await strikes("grit", w);
  expect(w.log.fetched.filter((u) => u === URL_).length).toBe(1);   // kept in the browser's cache for both
  expect(notes(clean.out[0]).length).toBe(4);
  for (const g of notes(clean.out[0])) expect(g.to).toEqual([clean.chain]);
  expect(clean.out[0].some((n) => n.kind === "shaper")).toBe(false);

  const shapers = grit.out.flat().filter((n) => n.kind === "shaper");
  expect(shapers.length).toBe(1);
  for (const g of [...notes(grit.out[0]), ...notes(grit.out[1])]) expect(g.to).toEqual(shapers);
  const filter = shapers[0].to[0], out = filter.to[0];
  expect([filter.kind, filter.type, out.kind]).toEqual(["filter", "lowpass", "gain"]);
  expect(out.to).toEqual([grit.chain]);
  expect(levels(grit.out[0])).toEqual(levels(clean.out[0]));
  expect(levels(clean.out[0])[0]).toBeCloseTo(1.1 * 10 ** (-4 / 20), 9);   // E2, an octave below E3: 4 dB down
  expect(levels(clean.out[0])[1]).toBeCloseTo(0.85, 9);

  // the curve: odd, rising, a quiet note left as it is, a loud one held under 1 / gain
  const c = shapers[0].curve, mid = (c.length - 1) / 2, at = (x) => c[Math.round(mid * (1 + x))];
  expect(at(0)).toBe(0);
  expect(at(-0.5)).toBeCloseTo(-at(0.5), 6);
  for (let i = 1; i < c.length; i++) expect(c[i]).toBeGreaterThanOrEqual(c[i - 1]);
  expect(at(0.01) / 0.01).toBeCloseTo(1, 1);
  expect(at(1)).toBeLessThan(1 / 12 + 1e-6);
});
