// @vitest-environment happy-dom
// The order of notions along the guides' journey (scripts/term_order.mjs) and the glossary it reads
// (GuideSite.GLOSSARY in docs/guide_site.js):
// - the ratchet: the early uses counted on the journey's pages (page, first glance or folded, term) equal the committed
//   baseline, scripts/term_order_baseline.json. More is a page using a notion before its tab; fewer is a page made
//   better, and the baseline is lowered with `node scripts/term_order.mjs --accept` so that it stays better. The table
//   of every early use is written to out/term_order.tsv;
// - the glossary: each term once, no variant claimed by two terms, a one-sentence definition, a home on the journey
//   whose id is on that page; every chip (a.term) on the guides names a term and links to its home;
// - the reading itself, on made-up pages: whole words, the longest variant first, chips and the top block not counted,
//   a link naming a tab (Start's journey) not counted, a closed fold read as folded, the order compared the right way, on the same page before the home's id; what a
//   switch shows (data-switch) read as folded even while hidden; the cards moves.html's script draws read from its data,
//   those it shows only with richer chords folded;
// - the chip in a page (docs/guide_site.js run in happy-dom): its link and title from the glossary, a first tap opening
//   the note with the definition, a second following the link, Escape closing the note.
import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { BASELINE, PAGES, ROOT, SITE, compare, drawCards, early, find, matchers, parse, readPage, runs, survey, writeTable } from "./term_order.mjs";

const G = SITE.GLOSSARY;

describe("the journey's early uses", () => {
  it("equal the baseline (a ratchet)", () => {
    const { uses, counts } = survey();
    writeTable(uses);
    const diff = compare(counts, JSON.parse(readFileSync(BASELINE, "utf-8")));
    const said = diff.map((d) => `${d.page} ${d.level} "${d.term}" ${d.was} -> ${d.now}` + (d.now > d.was
      ? " (a new early use: name it with a chip, or introduce it before)" : " (fewer: lower the baseline with node scripts/term_order.mjs --accept)"));
    expect(said).toEqual([]);
  });
});

describe("the glossary", () => {
  it("gives each term once, and each variant to one term", () => {
    expect(new Set(G.map((g) => g.term)).size).toBe(G.length);
    const owner = {};
    for (const g of G) {
      for (const v of g.variants) {
        const k = /[A-Z]/.test(v) ? v : v.toLowerCase();
        expect(owner[k], `"${v}" in ${owner[k]} and ${g.term}`).toBeUndefined();
        owner[k] = g.term;
      }
    }
  });
  it("defines each term in one sentence", () => {
    for (const g of G) {
      expect(g.def, g.term).toMatch(/^\S.*[.]$/);
      expect(g.def.split(/[.!?] (?=[A-Z])/).length, g.term).toBe(1);
    }
  });
  it("gives each term a home on the journey, its id on that page", () => {
    for (const g of G) {
      expect(PAGES, g.term).toContain(g.home);
      if (!g.id) continue;
      const doc = parse(readFileSync(join(ROOT, "docs", g.home), "utf-8"));
      expect(doc.getElementById(g.id), `${g.term}: ${g.home}#${g.id}`).toBeTruthy();
    }
  });
  it("is what every chip names, each chip linking to its term's home", () => {
    const by = Object.fromEntries(G.map((g) => [g.term, g]));
    for (const p of [...PAGES, "layouts.html"]) {
      for (const a of parse(readFileSync(join(ROOT, "docs", p), "utf-8")).querySelectorAll("a.term")) {
        const g = by[a.getAttribute("data-term")];
        expect(g, `${p}: a chip for "${a.getAttribute("data-term")}"`).toBeTruthy();
        expect(a.getAttribute("href"), `${p}: the chip "${a.textContent}"`).toBe(SITE.homeOf(g));
      }
    }
  });
});

describe("the reading", () => {
  const gloss = [
    { term: "key", variants: ["key", "keys"], home: "keys.html", id: "modes", def: "." },
    { term: "seventh", variants: ["seventh", "seventh chord"], home: "shapes.html", def: "." },
    { term: "chord", variants: ["chord", "chords"], home: "chords.html", def: "." },
    { term: "half step", variants: ["half step"], home: "notes.html", def: "." },
    { term: "Lydian", variants: ["Lydian"], home: "keys.html", def: "." },
  ];
  const m = matchers(gloss);
  const page = (body) => parse(`<html><body>${body}</body></html>`);
  const terms = (p, body) => early(p, page(body), gloss, m).map((u) => `${u.level} ${u.term}`);
  it("finds whole words, the longest variant first, a capital exactly", () => {
    expect(find("a keyboard, a seventh chord, two keys, the lydian", m).map((f) => f.term)).toEqual(["seventh", "key"]);
    expect(find("Key of C, then Lydian", m).map((f) => f.term)).toEqual(["key", "Lydian"]);
  });
  it("counts a use before its home, not after it", () => {
    expect(terms("chords.html", "<p>a key and a chord, a half step</p>")).toEqual(["first key"]);
    expect(terms("shapes.html", "<p>a key and a seventh chord</p>")).toEqual([]);
    expect(terms("notes.html", "<p>a chord</p>")).toEqual(["first chord"]);
  });
  it("on the home page, counts a use above the home's id only, the title block aside", () => {
    expect(terms("keys.html", '<main><header><h1>Keys</h1></header><p>a key</p><h2 id="modes">Modes</h2><p>a key</p></main>'))
      .toEqual(["first key"]);
  });
  it("leaves out a link whose text is a tab's name, not another link", () => {
    expect(terms("notes.html", '<ol><li><a href="chords.html">Chords</a> <span>a chord</span></li></ol><p><a href="x.html">chords</a></p>'))
      .toEqual(["first chord", "first chord"]);
  });
  it("leaves out chips, the top block, the sources and the contents", () => {
    expect(terms("notes.html", '<div class="guide-top"><a>Chords</a></div><nav class="toc">chords</nav><p><a class="term" data-term="chord">chords</a></p>'
      + '<details class="src"><summary>i</summary>a chord</details>')).toEqual([]);
  });
  it("reads a closed fold and any other .more as folded, an open fold and a summary at first glance", () => {
    expect(terms("notes.html", "<details><summary>a chord</summary><p>chords</p></details><details open><p>a chord</p></details>"
      + '<div class="more"><p>chords</p></div><details class="more"><summary>More: chords</summary><p>a chord</p></details>'))
      .toEqual(["first chord", "folded chord", "first chord", "folded chord", "first chord", "folded chord"]);
  });
  it("leaves out what a stylesheet hides outright, not what it hides at one width", () => {
    expect(terms("notes.html", "<style>.x { display: none } @media (max-width: 400px) { .y { display: none } }</style>"
      + '<p class="x">a chord</p><p class="y">a chord</p><p hidden>a chord</p>')).toEqual(["first chord"]);
  });
  it("reads what a switch shows as folded, even while it is hidden", () => {
    expect(terms("notes.html", '<p>a chord</p><div data-switch hidden><p>a chord</p><p class="more">chords</p></div><p hidden>a chord</p>'))
      .toEqual(["first chord", "folded chord", "folded chord"]);
  });
  it("reads the cards moves.html draws from its data, those shown only with richer chords as folded", () => {
    const at = (body) => parse(`<html><body><main><div id="groups"></div></main>${body}</body></html>`);
    const data = { groups: [{ name: "One key", jp: "" }], moves: [
      { id: "a", name: "Plain", group: "One key", say: "a chord", tri: [[0, "", null]] },
      { id: "b", name: "Rich", group: "One key", say: "a chord", tri: [[0, "7", null]] }] };
    const code = "function guideMusic(data) { return { triadMoves: () => data.moves.filter((m) => m.tri[0][1] === \"\").map((m) => m.id) }; }";
    const doc = drawCards(at(`<script type="application/json" id="moves-table">${JSON.stringify(data)}</script><script id="moves-music">${code}</script>`));
    expect(early("notes.html", doc, gloss, m).map((u) => `${u.level} ${u.term} ${u.snippet}`))
      .toEqual(["first key One key", "first chord a chord", "folded chord a chord"]);
    const page = readPage("moves.html"), cards = page.querySelectorAll("#groups article");
    expect(cards.length).toBe(JSON.parse(page.getElementById("moves-table").textContent).moves.length);
    expect([...cards].filter((c) => c.hasAttribute("data-switch")).map((c) => c.querySelector("h3").textContent))
      .toContain("The tritone substitution");
    expect([...cards].filter((c) => !c.hasAttribute("data-switch")).map((c) => c.querySelector("h3").textContent))
      .toContain("The resolution");
  });
  it("counts the labels of a figure", () => {
    const r = runs(page('<figure><svg><title>a chord</title><text>C chord</text></svg></figure>')).runs;
    expect(r.map((x) => x.text)).toEqual(["C chord"]);
  });
});

describe("a chip", () => {
  it("gets its home and definition, opens its note on a first tap, follows its link on a second", () => {
    document.body.innerHTML = '<main><p>a few <a class="term" data-term="Tonnetz">map</a> words</p></main>';
    new Function(readFileSync(join(ROOT, "docs", "guide_site.js"), "utf-8"))();
    window.dispatchEvent(new Event("DOMContentLoaded"));
    const a = document.querySelector("a.term"), g = G.find((x) => x.term === "Tonnetz");
    expect([a.getAttribute("href"), a.title]).toEqual(["change.html#tonnetz", g.def]);
    const tap = () => { const e = new MouseEvent("click", { bubbles: true, cancelable: true }); a.dispatchEvent(e); return e.defaultPrevented; };
    expect(tap()).toBe(true);
    const pop = document.querySelector(".term-pop");
    expect(pop.textContent).toContain(g.def);
    expect(pop.querySelector("a").getAttribute("href")).toBe("change.html#tonnetz");
    expect(pop.querySelector("a").textContent).toContain("The grid of chords");
    expect(a.getAttribute("aria-expanded")).toBe("true");
    expect(tap()).toBe(false);
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    expect(document.querySelector(".term-pop")).toBe(null);
    expect(a.getAttribute("aria-expanded")).toBe("false");
  });
});
