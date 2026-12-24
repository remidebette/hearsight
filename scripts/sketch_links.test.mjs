// @vitest-environment happy-dom
// The "Open in Sketchpad" links of the guides (g.sketchLink of docs/theory_pages.js) in happy-dom: each figure's link
// read back by the sketchpad's own reader (docs/sketch_music.js) gives the figure's key and chords, in every major and
// minor key, and it is hidden for a loop the sketchpad cannot take.
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import * as Theory from "../hearsight/webui/theory.js";
import { openPage } from "./guide_page.mjs";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const S = new Function(readFileSync(join(ROOT, "docs", "next_counts.js"), "utf-8") + readFileSync(join(ROOT, "docs", "sketch_music.js"), "utf-8") + "\nreturn sketchMusic;")()(Theory);
const $ = (sel) => document.querySelector(sel);
// What the link opens: {key, chords: [[root, shape, bars]]}, null while it is hidden
function opened(id) {
  const a = document.getElementById(id);
  if (a.hidden) return null;
  const got = S.parse(new URL(a.href, "http://localhost/").searchParams.get("loop"));
  return { key: got.key && { ...got.key }, chords: got.chords.map((c) => [c.root, c.q, c.bars]) };
}
function inKey(tonic, minor) {
  $("#pl-tonic").value = String(tonic);
  $("#pl-mode").value = minor ? "1" : "0";
  $("#pl-tonic").dispatchEvent(new Event("change"));
}
const KEYS = [...Array(12).keys()].flatMap((t) => [[t, false], [t, true]]);
const whole = (chords) => chords.map(([r, q]) => [r, q, 1]);

describe("Open in Sketchpad", () => {
  it("jazz.html: each progression and form as it is, and the ladder's rung shown", () => {
    openPage("jazz.html");
    for (const [tonic, minor] of KEYS) {
      inKey(tonic, minor);
      const want = (p) => ({ key: { tonic, minor }, chords: whole(Theory.progression(p, tonic)) });
      Theory.PROGRESSIONS.forEach((p, i) => { $(`#sc-presets [data-preset="${i}"]`).click(); expect(opened("sc-sketch")).toEqual(want(p)); });
      Theory.FORMS.forEach((p, i) => { $(`#fm-presets [data-fm-preset="${i}"]`).click(); expect(opened("fm-sketch")).toEqual(want(p)); });
      $('#ld-rungs [data-ld-rung="2"]').click();
      expect(opened("ld-sketch").chords.length).toBe(document.querySelectorAll("#ld-chords button").length);
    }
  });

  it("blues.html: the twelve bars of every form, two chords in a bar half a bar each", () => {
    openPage("blues.html");
    for (const [tonic, minor] of KEYS) {
      inKey(tonic, minor);
      Theory.BLUES_FORMS.slice(1).forEach((f, i) => {
        $(`#mb-presets [data-preset="${i + 1}"]`).click();
        const got = opened("mb-sketch");
        expect(got.chords).toEqual(Theory.bluesBars(f, tonic).flatMap((bar) => bar.map(([r, q]) => [r, q, 1 / bar.length])));
        expect(got.chords.reduce((n, c) => n + c[2], 0)).toBe(12);
        expect(got.key).toEqual({ tonic, minor });
      });
    }
  });

  it("shapes.html: the trail once it has two chords; otherkeys.html: the way in through the pivot played", () => {
    openPage("shapes.html");
    expect(opened("sb-sketch")).toBeNull();
    $("#sb-list .cc-go").click();
    expect(opened("sb-sketch").chords.length).toBe(2);
    openPage("otherkeys.html");
    const start = opened("pv-sketch");
    expect(start.chords.length).toBe(4);
    expect(start.chords[1]).not.toEqual(start.chords[0]);   // a pivot is heard before any is played, not home twice
    expect(start.chords[1]).not.toEqual(start.chords[3]);
    $('#pv-list [data-pv="0"]').click();
    const first = opened("pv-sketch");
    $('#pv-list [data-pv="1"]').click();
    const second = opened("pv-sketch");
    expect(second.chords[1]).not.toEqual(first.chords[1]);
    expect([second.chords[0], ...second.chords.slice(2)]).toEqual([first.chords[0], ...first.chords.slice(2)]);
  });

  it("takes as many chords as the sketchpad does", () => {
    const page = readFileSync(join(ROOT, "docs", "theory_pages.js"), "utf-8"), moves = readFileSync(join(ROOT, "docs", "moves.html"), "utf-8");
    expect(+/const SKETCH_MAX = (\d+);/.exec(page)[1]).toBe(S.MAX);
    expect(+/chords\.length >= 2 && chords\.length <= (\d+)\)/.exec(moves)[1]).toBe(S.MAX);
  });
});
