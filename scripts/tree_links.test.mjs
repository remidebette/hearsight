// @vitest-environment happy-dom
// The links between the sketchpad (docs/sketch.html) and the harmony trees page (docs/tree.html), both opened by scripts/guide_page.mjs:
// a loop goes to its tree with its home chord again at the end and comes back without it, and a linked progression takes the place of the
// one kept only once it is edited. The trees themselves are scripts/tree_page_test.py's.
import { beforeEach, describe, expect, it } from "vitest";
import { openPage } from "./guide_page.mjs";

const DRAFT = "hearsight.treeDraft";
const $ = (sel) => document.querySelector(sel);
const sketch = (search = "") => openPage("sketch.html", { search, scripts: ["next_counts.js", "sketch_music.js"] });
const tree = (search = "") => openPage("tree.html", { search });
const search = (a) => a.getAttribute("href").replace(/^[^?]*/, "");
const shown = () => $("#tr-typed").placeholder;
const kept = () => JSON.parse(localStorage.getItem(DRAFT));
const type = (text) => { $("#tr-typed").value = text; $("#tr-typed-use").click(); };

describe("the sketchpad and the harmony trees page linked", () => {
  beforeEach(() => { localStorage.clear(); });

  it("goes to the tree with the home chord at the end, and back without it", () => {
    const loop = "B♭ minor: B♭m*1/4 F7/A*3 G♭maj7*1/2 E♭m";
    sketch("?tempo=72&loop=" + encodeURIComponent(loop));
    expect($("#wt-tree").getAttribute("href")).toMatch(/^tree\.html\?/);
    tree(search($("#wt-tree")));
    expect(shown()).toBe(loop + " B♭m");
    expect($("#tr-tempo").value).toBe("72");
    expect($("#tr-sketch").getAttribute("href")).toMatch(/^sketch\.html\?/);
    localStorage.clear();
    sketch(search($("#tr-sketch")));
    expect($("#sk-export").value).toBe(loop);
    expect($("#sk-tempo").value).toBe("72");
  });

  it("starts both pages at 120 beats a minute", () => {
    sketch();
    expect($("#sk-tempo").value).toBe("120");
    tree();
    expect($("#tr-tempo").value).toBe("120");
  });

  it("goes there with the pop and rock steps on: a coloured loop comes home with every join explained", () => {
    sketch("?loop=" + encodeURIComponent("G major: G B7 Em E7 Am A7 D C Cm"));
    tree(search($("#wt-tree")));
    expect($("#tr-pop").getAttribute("aria-pressed")).toBe("true");
    expect($("#tr-note").textContent).not.toMatch(/no rule explains/);
  });

  it("has no room for the home chord after 24 chords", () => {
    sketch("?loop=" + encodeURIComponent("C major: " + Array(12).fill("C G").join(" ")));
    tree(search($("#wt-tree")));
    expect(shown().split(" ")).toHaveLength(2 + 24);
  });

  it("shows a linked progression and keeps the one saved until it is edited", () => {
    tree();
    type("Dm7 G7 Cmaj7");
    const before = kept();
    expect(before.line).toBe("C major: Dm7 G7 Cmaj7");
    tree("?loop=" + encodeURIComponent("A minor: Am Dm E7 Am"));
    expect(shown()).toBe("A minor: Am Dm E7 Am");
    $('#tr-views [data-view="arcs"]').click();
    expect(kept()).toEqual(before);
    tree();
    expect(shown()).toBe(before.line);
    tree("?loop=" + encodeURIComponent("A minor: Am Dm E7 Am"));
    $('#tr-lengths [data-bars="2"]').click();
    expect(kept().line).toBe("A minor: Am*2 Dm E7 Am");
    expect(location.search).toBe("");
  });

  it("opens the progression kept when the link cannot be read", () => {
    tree();
    type("Dm7 G7 Cmaj7");
    tree("?loop=C%20Xyz");
    expect(shown()).toBe("C major: Dm7 G7 Cmaj7");
  });
});
