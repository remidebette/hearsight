// @vitest-environment happy-dom
// The notes named in the pages' sentences and lists, in C: a chord's notes stand on the letters up from its root (E G♯ B,
// though C's own name for that note is A♭), and the note a move leaves is named by the first chord, the one it reaches by the second. The
// whole text of the pages' figures is scripts/guide_page_test.py's; here, literal answers and the places it does not read.
import { beforeEach, describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as Theory from "../hearsight/webui/theory.js";
import { openPage } from "./guide_page.mjs";

const $ = (sel) => document.querySelector(sel);
const C = Theory.NAMES.major[0];
const DOCS = join(dirname(fileURLToPath(import.meta.url)), "..", "docs");
const page = (f) => readFileSync(join(DOCS, f), "utf-8");
const cut = (text, name) => new RegExp(`^  function ${name}\\(.*?^  }$`, "ms").exec(text)[0];

describe("the names of a chord's notes in the pages' sentences", () => {
  beforeEach(() => { localStorage.clear(); });

  it("names the note that goes from the first chord, the note that comes from the second", () => {
    const noteMoves = new Function("Theory", cut(page("theory_pages.js"), "noteMoves") + "\nreturn noteMoves;")(Theory);
    expect(noteMoves([9, "min"], [9, "maj"], C).words).toContain("C moves up a half step to C♯");
    expect(noteMoves([0, "maj"], [4, "maj"], C).words).toContain("G up a half step to G♯");
    expect(noteMoves([4, "maj"], [8, "maj"], C).words).toMatch(/^keeps G♯, the third; /);
  });

  it("names an upper structure's tensions as its triad does (Jazz)", () => {
    openPage("jazz.html");
    const at = Theory.upperStructures(7).findIndex((u) => u.triad[0] === 9 && u.triad[1] === "");
    $(`#us-list [data-us="${at}"]`).click();
    expect($("#us-say").textContent).toContain("♯11 (C♯)");
  });

  it("names the notes of a chord tapped, and those held (Loops)", () => {
    openPage("loops.html");
    $('#play-svg .tr[data-root="4"][data-min="0"]').dispatchEvent(new MouseEvent("click", { bubbles: true }));
    expect($("#pl-say").textContent).toContain("E, G♯, B");
    $('#play-svg .tr[data-root="1"][data-min="1"]').dispatchEvent(new MouseEvent("click", { bubbles: true }));
    expect($("#pl-say").textContent).toMatch(/Notes held: E, G♯\./);   // as E, the chord before, writes them
  });

  it("names the notes of the far chord and of the mirrored loop (Math fun)", () => {
    const text = page("chains.html");
    const prismFigure = new Function("Theory", "gridNote", "PRISM_HUB", cut(text, "prismFigure") + "\nreturn prismFigure;")(
      Theory, Function("Theory", cut(page("theory_pages.js"), "gridNote") + "\nreturn gridNote;")(Theory), 0.5);
    // Em's far chord is B♭m: E to B♭, G to D♭; A's is E♭: C♯ to G
    expect(prismFigure({ root: 9, min: false }, { root: 9, min: false }, C).say).toContain("(A to E♭, C♯ to G, E to B♭)");
    openPage("chains.html");
    const rows = [...document.querySelectorAll("#mi-table tr[data-row]")].flatMap((r) => [[r.children[1], r.children[2]], [r.children[4], r.children[5]]]);
    expect(rows.length).toBeGreaterThan(4);
    for (const [name, notes] of rows) {
      const chord = Theory.readChordName(name.childNodes[0].textContent.trim());
      expect(notes.textContent.split(" "), name.textContent).toEqual(
        Theory.shapeNotes([chord.root, chord.quality]).map((p) => Theory.triadNames([chord.root, chord.quality === "m" ? "min" : "maj"], C)[p]));
    }
  });

  it("names the notes a chord keeps as it writes them (Change a chord)", () => {
    const f = new Function("Theory", "gridNote", "CC_BOX", cut(page("change.html"), "changeFigure") + "\nreturn changeFigure;")(
      Theory, Function("Theory", cut(page("theory_pages.js"), "gridNote") + "\nreturn gridNote;")(Theory), { left: -6, right: 8, bottom: -3, top: 3 });
    const says = f({ root: 4, min: false }, "halfSteps", 0, false, C).zone.rows.map((r) => r.say);
    expect(says.join(" ")).toMatch(/G♯/);
    expect(says.join(" ")).not.toMatch(/keeps [^;]*A♭/);
  });

  it("gives a power chord the same numeral in the sketchpad and in the trees", () => {
    const tree = new Function("Theory", /<script id="tree-music">([\s\S]*?)<\/script>/.exec(page("tree.html"))[1] + "\nreturn treeMusic;")(Theory)(Theory);
    const sketch = new Function(page("next_counts.js") + page("sketch_music.js") + "\nreturn sketchMusic;")()(Theory);
    const key = { ...Theory.key(0, "major"), mode: "major" };
    for (const [root, want] of [[0, "I5"], [5, "IV5"], [7, "V5"], [8, "♭VI5"]]) {
      const c = { root, q: "5", bass: null, bars: 1 };
      expect(tree.numeralOf(key, c)).toBe(want);
      expect(sketch.numeralOf(key, c)).toBe(want);
    }
  });
});
