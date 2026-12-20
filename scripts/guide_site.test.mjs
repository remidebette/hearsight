// @vitest-environment happy-dom
// The guides as one site (docs/guide_site.js): the journey's pages read as HTML, no script run.
// - Every page of the journey (GuideSite.JOURNEY) and the Exquis layouts begin with the same top block, but for the
//   one marked current: the Tonnetz game's tab (tonnetz.html, GuideSite.GAME), then the Docs menu holding the journey's
//   pages in order but the tutorial (start.html: the site's name leads to it), each one word, its plain name and its classic term in its title, its own entry current;
//   the Tools menu after them (the app's live listener and study mode, the line said outside the app,
//   then GuideSite.TOOLS).
// - Previous and Next at the foot of each page of the journey, in the tabs' order (none before the first, none after
//   the last).
// - Every old address forwards to a page that holds its id: each id GuideSite.MOVED names is on its new page and no
//   more on its old one, and every id the first page of the old theory guide held (THEORY_IDS) goes on somewhere; a bare
//   theory.html goes to the first tab.
// - The first screen: on each page of the journey, from <main> to its first figure (the page of proofs, which has none:
//   its first chapter), outside a closed fold, no table, no
//   list of sources and no list of contents, and at most three sentences besides the title; the contents (nav.toc) in a
//   closed fold. What a reader on a phone sees there is checked by eye (PLAN.md, the theory guide's entry 33).
import { describe, expect, it } from "vitest";
import { existsSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const DOCS = join(ROOT, "docs");
const G = new Function(readFileSync(join(DOCS, "guide_site.js"), "utf-8") + "\nreturn GuideSite;")();
const pages = G.JOURNEY.map((p) => p[0]);
// a page's HTML, its stylesheets left out (happy-dom would fetch them)
const parse = (name) => new DOMParser().parseFromString(readFileSync(join(DOCS, name), "utf-8").replace(/<link [^>]*>/g, ""), "text/html");
const docs = Object.fromEntries([...pages, G.SKETCH[0], G.TONNETZ, "layouts.html", "tree.html", "scales.html"].map((p) => [p, parse(p)]));
// The ids the old theory.html held (its own parts, then the ones it already sent on to change.html, chains.html and
// loops.html when sections 2 and 3 got pages of their own)
const THEORY_IDS = ["clock", "f1-t", "ah-strong", "ah-weak", "guide-pages", "exquis", "f5-t", "f6-t", "best-layout",
  "best-table", "loop-rule", "sources", "tonnetz", "flips", "near", "mirror", "torus", "all-24", "all-chords", "families", "tagg"];
// Ids a page dropped after it got them, still sent on to it (the mirror's scale, figure 3c of chains.html)
const GONE = ["mi-scale"];

describe("the top block", () => {
  const text = (el) => (el ? el.textContent.replace(/\s+/g, " ").trim() : "");
  it("is the same on every page but for the current one", () => {
    const blocks = Object.entries(docs).map(([p, d]) => [p, d.querySelector("body > .guide-top").outerHTML.replace(/ aria-current="page"/g, "")]);
    for (const [p, b] of blocks) expect(b, p).toBe(blocks[0][1]);
  });
  it("holds Sketchpad and the Tonnetz game's tabs, then the Docs menu with the journey's pages but the tutorial in order, each one word, its name and its term its title, its own current", () => {
    const title = ([, n, s]) => n + (s ? ": " + s : "");
    for (const [p, d] of Object.entries(docs)) {
      const tabs = [...d.querySelectorAll(".guide-row nav.guides > a")];
      const sk = G.SKETCH, tz = G.GAME;
      expect(tabs.map((a) => [a.getAttribute("href"), text(a), a.getAttribute("title")]), p).toEqual([
        [sk[0], sk[3], title(sk)],
        [tz[0], tz[3], title(tz)],
      ]);
      const menu = [...d.querySelectorAll(".guide-row nav.guides > details.guide-docs:not([open]) > .gt-menu > a")];
      expect(text(d.querySelector(".guide-row nav.guides > details.guide-docs > summary")), p).toBe("Docs");
      expect(menu.map((a) => [a.getAttribute("href"), text(a), a.getAttribute("title")]), p).toEqual(G.DOCS.map((j) => [j[0], j[3], title(j)]));
      expect(G.DOCS.map(([q]) => q)).toEqual(pages.filter((q) => q !== "start.html"));
      for (const [, , , w] of G.JOURNEY) expect(w, w).toMatch(/^\S+$/);
      const current = [...d.querySelectorAll('.guide-top [aria-current="page"]')].map((a) => a.getAttribute("href"));
      // the tutorial has no tab: the site's name leads to it
      expect(current, p).toEqual(p === "start.html" ? ["/docs/start.html"] : ["/docs/start.html", p]);
    }
  });
  it("ends with the Tools menu: the app's two, the line said outside it, the user tools, then internals", () => {
    for (const [p, d] of Object.entries(docs)) {
      const menu = d.querySelector(".guide-row > details.guide-tools:last-child:not([open]) .gt-menu");
      expect(menu, p).toBeTruthy();
      expect([...menu.querySelectorAll("a.gt-app")].map((a) => a.getAttribute("href")), p).toEqual(["/", "/study"]);
      expect(text(menu.querySelector(".gt-alone")), p).toMatch(/need the program on a computer/);
      expect([...menu.querySelectorAll(":scope > a:not(.gt-app):not(.gt-intern)")].map((a) => [a.getAttribute("href"), text(a)]), p).toEqual(G.TOOLS);
      expect([...menu.querySelectorAll(":scope > a.gt-intern")].map((a) => [a.getAttribute("href"), text(a)]), p).toEqual(G.INTERNALS);
    }
  });
  it("loads docs/guide_site.js in <head>", () => {
    for (const p of [...pages, G.TONNETZ, "layouts.html", "theory.html"]) expect(readFileSync(join(DOCS, p), "utf-8").split("</head>")[0], p).toContain('<script src="guide_site.js"></script>');
  });
});

describe("Previous and Next", () => {
  it("follow the tabs' order", () => {
    pages.forEach((p, i) => {
      const nav = docs[p].querySelectorAll("main nav.guide-pager");
      expect(nav.length, p).toBe(1);
      const rel = (r) => { const a = nav[0].querySelector(`a[rel="${r}"]`); return a ? a.getAttribute("href") : null; };
      expect([rel("prev"), rel("next")], p).toEqual([pages[i - 1] || null, pages[i + 1] || null]);
    });
  });
});

describe("old addresses", () => {
  // A page holds an id when an element of its HTML has it, or its script gives it ("id", "#id": a figure drawn by it)
  const ids = {};
  const has = (page, id) => {
    if (!(page in ids)) ids[page] = { html: new Set([...parse(page).querySelectorAll("[id]")].map((e) => e.id)), text: readFileSync(join(DOCS, page), "utf-8") };
    return ids[page].html.has(id) || ids[page].text.includes(`"${id}"`) || ids[page].text.includes(`#${id}`);
  };
  it("go on to the page that holds their part", () => {
    for (const [old, { ids: moved }] of Object.entries(G.MOVED)) {
      for (const [to, list] of Object.entries(moved)) {
        expect(existsSync(join(DOCS, to)), to).toBe(true);
        for (const id of list) {
          expect(G.target(old, id), `${old}#${id}`).toBe(`${to}#${id}`);
          expect(has(to, id) || GONE.includes(id), `${to} has #${id}`).toBe(true);
          if (old !== "theory.html") expect(has(old, id), `${old} still has #${id}`).toBe(false);
        }
      }
    }
  });
  it("leave no part of the old theory.html behind", () => {
    for (const id of THEORY_IDS) {
      const to = G.target("theory.html", id);
      expect(to, id).toMatch(/#/);
      expect(has(to.split("#")[0], id), to).toBe(true);
    }
    expect(G.target("theory.html", "")).toBe("start.html");
    expect(G.target("theory.html", "not-a-part")).toBe("start.html");
    expect(G.target("keys.html", "modes")).toBe(null);
  });
  it("are not linked to by the guides themselves", () => {
    for (const p of [...pages, "layouts.html", "architecture.html", "scoring.html"]) {
      const html = readFileSync(join(DOCS, p), "utf-8");
      const old = [...html.matchAll(/href="(theory\.html|keys\.html|loops\.html)(?:#([^"]*))?"/g)].filter(([, page, id]) => G.target(page, id || ""));
      expect(old.map((m) => m[0]), p).toEqual([]);
    }
  });
});

describe("the first screen", () => {
  // The text a reader sees, headings aside: nothing inside a closed fold
  function shown(el) {
    if (el.nodeType === 3) return el.textContent;
    if (el.nodeType !== 1 || /^(SCRIPT|STYLE|TEMPLATE|H[1-6])$/.test(el.tagName)) return "";
    if (el.tagName === "DETAILS" && !el.hasAttribute("open")) return "";
    return [...el.childNodes].map(shown).join(" ");
  }
  const sentences = (s) => s.replace(/\s+/g, " ").split(/(?<=[.!?])\s+(?=[A-Z“"])/).filter((x) => /\w/.test(x));
  for (const p of pages) {
    it(p, () => {
      const d = docs[p], main = d.querySelector("main");
      expect(d.querySelector("nav.toc > details:not([open]) > summary"), `${p}: its contents not folded`).toBeTruthy();
      // Start's first screen is its story, above <main>, a playable drawing from the top; <main> holds the journey's list
      if (p === "start.html") { expect(d.querySelector("#st-story svg"), p).toBeTruthy(); return; }
      const end = main.querySelector(p === "proofs.html" ? "h2" : "figure");
      expect(end, p).toBeTruthy();
      const before = [];
      for (const el of main.children) {
        if (el === end || el.contains(end)) break;
        before.push(el);
      }
      const open = (el) => !el.closest("details:not([open])");
      for (const el of before) {
        for (const t of [el, ...el.querySelectorAll("table, #sources, ol, ul")].filter((x) => x.matches("table, #sources, ol, ul")))
          expect(open(t) ? t.outerHTML.slice(0, 80) : "", `${p}: a table or a list before its first figure`).toBe("");
      }
      const said = before.filter((el) => el.tagName !== "HEADER").map(shown).join(" ")
        + " " + [...(main.querySelector("header") || d.createElement("i")).querySelectorAll("p")].map(shown).join(" ");
      expect(sentences(said).length, `${p}: ${sentences(said).join(" | ")}`).toBeLessThanOrEqual(3);
    });
  }
});
