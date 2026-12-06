// The order of notions along the guides' journey: no page explains with a notion that a later tab introduces.
// The glossary (GuideSite.GLOSSARY, docs/guide_site.js) gives each term its home: the tab of the journey
// (GuideSite.JOURNEY) that introduces it, and the id of the element where it does when there is one. A page may
// *name* a notion early, as a chip (<a class="term" data-term="mode">), which links to the home; a use outside a chip
// whose home is a later tab, or later on the same page (before the element with the home's id), is **early**.
//
// What is read: each journey page's HTML as written, no script run, but for the cards of moves.html, which its script
// draws from its data: their group headings, and each move's name and words (`say`), read from the page's data block
// (moves-table) into its #groups, a move that the page shows only with richer chords (its own guideMusic's triadMoves,
// run here) marked as the switch marks it; their chord names, numerals and the words of each junction are not read.
// The visible text of <body>, SVG labels included (an SVG's <title> left out: it is a tooltip; an element the guides'
// stylesheets hide outright, or marked hidden, left out), at two levels:
//   - first glance: outside a closed <details> (its <summary> is seen: "More: ..."), outside any other .more;
//   - folded: inside a closed <details> or .more, or inside what a switch on the page shows (data-switch: moves.html's
//     "With richer chords"), read even while hidden.
// Never counted: the top block (.guide-top: the tabs and the Tools menu), Previous / Next (nav.guide-pager), the
// contents (nav.toc), the app's bar and the sticky bar of the key and sound menus (.appbar, .guide-bar: controls, as the
// tabs are), the sources behind "i" (details.src, and the "i" mark itself), chips (a.term), a link whose text is a tab's
// name (Start's list of the journey: it is the tab, as the tabs are), scripts and styles. On its
// home page, a notion named in the page's title block (main > header) is not early.
// A term is found by its variants, whole words only (a letter or digit on either side is no match; "key" is not found
// in "keyboard"), the longest first so that "seventh chord" is not also counted as "chord"; a variant in lower case
// matches any case, one with a capital matches exactly; `patterns` are regular expressions for symbols (numerals).
//
// A ratchet, not a gate: the counts of early uses (page, level, term) are compared with a committed baseline,
// scripts/term_order_baseline.json. A count above it fails (a new early use); a count below it also fails until the
// baseline is lowered with --accept, so that a page made better stays better.
//
// Usage:
//   node scripts/term_order.mjs            the table to out/term_order.tsv, a summary, exit 1 when it differs from the baseline
//   node scripts/term_order.mjs --accept   write the current counts as the baseline (lowered after a page is made better)
// Checked by scripts/term_order.test.mjs (part of `npm test`, so of scripts/npm_test.py and the quick checks), which
// also checks the glossary itself: every home on the journey with its id present, every chip pointing to its term's
// home, no term or variant given twice.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { Window } from "happy-dom";

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const DOCS = join(ROOT, "docs");
export const BASELINE = join(ROOT, "scripts", "term_order_baseline.json");
export const SITE = new Function(readFileSync(join(DOCS, "guide_site.js"), "utf-8") + "\nreturn GuideSite;")();
export const PAGES = SITE.JOURNEY.map((p) => p[0]);
const TAB_NAMES = new Set(SITE.JOURNEY.map((p) => p[1]));   // a link with one of these as its text names a tab

// Elements whose text is never counted, and those that end a run of text (a word never runs across them)
const SKIP = "script, style, template, title, desc, .guide-top, .appbar, .guide-bar, nav.guide-pager, nav.toc, details.src, .i-mark, a.term";
const BLOCK = /^(P|DIV|LI|UL|OL|DL|DT|DD|FIGURE|FIGCAPTION|H[1-6]|HEADER|FOOTER|SECTION|ARTICLE|ASIDE|MAIN|NAV|TABLE|TR|TD|TH|THEAD|TBODY|CAPTION|SUMMARY|DETAILS|BUTTON|OPTION|SELECT|LABEL|BR|BLOCKQUOTE|PRE|svg|text|tspan|g)$/;

// The selectors the guides' stylesheets hide outright (a top-level rule with `display: none`, from docs/guide.css,
// docs/theory_pages.css and the page's own <style>; rules inside @media are left out: they hide for one width only):
// #st-svg .tn hides the numerals of the Start page's map, for one
function hiddenBy(css) {
  const out = [];
  css = css.replace(/\/\*[\s\S]*?\*\//g, "");
  let depth = 0, start = 0, at = false;
  for (let i = 0; i < css.length; i++) {
    if (css[i] === "{") {
      if (depth === 0) { const sel = css.slice(start, i).trim(); at = sel.startsWith("@"); if (!at) start = [sel, i + 1]; }
      depth++;
    } else if (css[i] === "}") {
      depth--;
      if (depth === 0) {
        if (!at && /(^|;|\s)display:\s*none\b/.test(css.slice(start[1], i))) out.push(...start[0].split(",").map((x) => x.trim()));
        start = i + 1;
      }
    }
  }
  return out;
}
const SHARED_CSS = ["guide.css", "theory_pages.css"].map((f) => readFileSync(join(DOCS, f), "utf-8")).join("\n");
const hidden = (el, sels) => sels.some((sel) => { try { return el.matches(sel); } catch { return false; } });

const window = new Window();
// A page's HTML read as a document, its stylesheets and scripts' sources left out (happy-dom would fetch them)
export function parse(html) {
  return new window.DOMParser().parseFromString(html.replace(/<link [^>]*>/g, "").replace(/<script src="[^"]*"><\/script>/g, ""), "text/html");
}

// A page's text, in order, as runs: {level: "first" | "folded", text, at, head}, `at` counting the elements met so far,
// `head` true in the page's title block (main > header: on its home page, a notion named in the title is not early); and
// `ids`: each id's `at`, to say whether a use comes before the element that introduces its term
export function runs(doc) {
  const out = [], ids = {};
  const sels = hiddenBy(SHARED_CSS + [...doc.querySelectorAll("style")].map((st) => st.textContent).join("\n"));
  let at = 0, cur = null;
  const cut = () => { cur = null; };
  function walk(node, folded, head) {
    if (node.nodeType === 3) {
      const level = folded ? "folded" : "first";
      if (!cur || cur.level !== level) { cur = { level, text: "", at, head }; out.push(cur); }
      cur.text += node.textContent;
      return;
    }
    const switched = node.nodeType === 1 && node.hasAttribute("data-switch");
    if (node.nodeType !== 1 || node.matches(SKIP) || (node.tagName === "A" && TAB_NAMES.has(node.textContent.trim())) || (!switched && (node.hasAttribute("hidden") || hidden(node, sels)))) return;
    at++;
    if (node.id) { ids[node.id] = at; cut(); }
    const block = BLOCK.test(node.tagName) || BLOCK.test(node.localName);
    if (block) cut();
    // inside a closed fold, all but its <summary>; inside a .more that is not a fold, all
    const closed = node.tagName === "DETAILS" && !node.hasAttribute("open");
    const fold = folded || switched || (node.classList.contains("more") && !closed), title = head || node.matches("main > header");
    for (const child of node.childNodes) {
      const seen = !(closed && !(child.nodeType === 1 && child.tagName === "SUMMARY"));
      walk(child, fold || !seen, title);
    }
    if (block) cut();
  }
  walk(doc.body, false, false);
  return { runs: out.filter((r) => /\S/.test(r.text)).map((r) => ({ ...r, text: r.text.replace(/\s+/g, " ") })), ids };
}

const escape = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
// Every variant of every term as one matcher: [term, RegExp], the longest variants first
export function matchers(glossary) {
  const list = [];
  for (const g of glossary) {
    for (const v of g.variants) list.push([g.term, v.length, new RegExp(`(?<![\\p{L}\\p{N}])${escape(v)}(?![\\p{L}\\p{N}])`, /[A-Z]/.test(v) ? "gu" : "giu")]);
    for (const p of g.patterns || []) list.push([g.term, 99, new RegExp(p, "gu")]);
  }
  return list.sort((a, b) => b[1] - a[1]).map(([term, , re]) => [term, re]);
}

// The terms found in a text: [{term, index, length}], no two overlapping (a longer variant takes its letters first)
export function find(text, match) {
  const taken = new Uint8Array(text.length), found = [];
  for (const [term, re] of match) {
    for (const m of text.matchAll(re)) {
      const a = m.index, b = a + m[0].length;
      if (!m[0].length || taken.subarray(a, b).some(Boolean)) continue;
      taken.fill(1, a, b);
      found.push({ term, index: a, length: m[0].length });
    }
  }
  return found.sort((x, y) => x.index - y.index);
}

// The early uses of one page: [{page, level, term, home, snippet}], in the page's order
export function early(page, doc, glossary, match = matchers(glossary)) {
  const here = PAGES.indexOf(page), byTerm = Object.fromEntries(glossary.map((g) => [g.term, g]));
  const { runs: list, ids } = runs(doc);
  const uses = [];
  for (const r of list) {
    for (const f of find(r.text, match)) {
      const g = byTerm[f.term], home = PAGES.indexOf(g.home);
      const later = home > here || (home === here && !r.head && g.id && ids[g.id] !== undefined && r.at < ids[g.id]);
      if (!later) continue;
      const a = Math.max(0, f.index - 40), b = Math.min(r.text.length, f.index + f.length + 40);
      uses.push({ page, level: r.level, term: f.term, home: g.home + (g.id ? "#" + g.id : ""),
        snippet: (a ? "…" : "") + r.text.slice(a, b).trim() + (b < r.text.length ? "…" : "") });
    }
  }
  return uses;
}

// The cards a page's script draws from its data (moves.html): into its #groups, each group's heading, then each move's
// name and words; a move shown only with richer chords inside an element marked data-switch, as the page hides it
export function drawCards(doc) {
  const block = doc.getElementById("moves-table"), code = doc.getElementById("moves-music"), at = doc.getElementById("groups");
  if (!block || !code || !at) return doc;
  const data = JSON.parse(block.textContent);
  const shown = new Set(new Function(code.textContent + "\nreturn guideMusic;")()(data).triadMoves(SITE.GLOSSARY));
  const esc = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");
  at.innerHTML = data.groups.map((g) => `<section class="group"><h2>${esc(g.name)}</h2>` + data.moves.filter((m) => m.group === g.name)
    .map((m) => `<article class="card"${shown.has(m.id) ? "" : " data-switch hidden"}><h3>${esc(m.name)}</h3><p>${esc(m.say)}</p></article>`)
    .join("") + "</section>").join("");
  return doc;
}

export const readPage = (page) => drawCards(parse(readFileSync(join(DOCS, page), "utf-8")));

// Every early use along the journey, and their counts {page: {level: {term: n}}}
export function survey(glossary = SITE.GLOSSARY) {
  const match = matchers(glossary), uses = [];
  for (const p of PAGES) uses.push(...early(p, readPage(p), glossary, match));
  const counts = {};
  for (const p of PAGES) counts[p] = { first: {}, folded: {} };
  for (const u of uses) counts[u.page][u.level][u.term] = (counts[u.page][u.level][u.term] || 0) + 1;
  return { uses, counts };
}

// What differs from the baseline: [{page, level, term, now, was}]
export function compare(counts, baseline) {
  const out = [];
  for (const p of new Set([...Object.keys(counts), ...Object.keys(baseline)])) {
    for (const level of ["first", "folded"]) {
      const a = (counts[p] || {})[level] || {}, b = (baseline[p] || {})[level] || {};
      for (const term of new Set([...Object.keys(a), ...Object.keys(b)])) {
        if ((a[term] || 0) !== (b[term] || 0)) out.push({ page: p, level, term, now: a[term] || 0, was: b[term] || 0 });
      }
    }
  }
  return out;
}

// The table: one row per page, level and term, its count, its home and its first use
export function table(uses) {
  const rows = new Map();
  for (const u of uses) {
    const k = [u.page, u.level, u.term].join("\t");
    if (!rows.has(k)) rows.set(k, { ...u, count: 0 });
    rows.get(k).count++;
  }
  const order = (r) => PAGES.indexOf(r.page) * 2 + (r.level === "folded");
  const sorted = [...rows.values()].sort((x, y) => order(x) - order(y) || y.count - x.count || x.term.localeCompare(y.term));
  return ["page\tlevel\tterm\tcount\thome\tfirst use", ...sorted.map((r) =>
    [r.page, r.level === "first" ? "first glance" : "folded", r.term, r.count, r.home, r.snippet.replace(/\t/g, " ")].join("\t"))].join("\n") + "\n";
}

export function sortedCounts(counts) {
  const out = {};
  for (const p of PAGES) {
    out[p] = {};
    for (const level of ["first", "folded"]) out[p][level] = Object.fromEntries(Object.entries(counts[p][level]).sort(([a], [b]) => a.localeCompare(b)));
  }
  return out;
}

export function writeTable(uses) {
  mkdirSync(join(ROOT, "out"), { recursive: true });
  writeFileSync(join(ROOT, "out", "term_order.tsv"), table(uses), "utf-8");
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const { uses, counts } = survey();
  writeTable(uses);
  const sum = (o) => Object.values(o).reduce((s, n) => s + n, 0);
  console.log("early uses (a notion used before the tab that introduces it), outside chips:");
  console.log("  page             first glance  folded");
  for (const p of PAGES) console.log(`  ${p.padEnd(17)}${String(sum(counts[p].first)).padStart(12)}${String(sum(counts[p].folded)).padStart(8)}`);
  console.log(`  table: out/term_order.tsv (${uses.length} uses)`);
  if (process.argv.includes("--accept")) {
    writeFileSync(BASELINE, JSON.stringify(sortedCounts(counts), null, 1) + "\n", "utf-8");
    console.log("baseline written: scripts/term_order_baseline.json");
  } else {
    let base = {};
    try { base = JSON.parse(readFileSync(BASELINE, "utf-8")); } catch { console.log("no baseline yet: write it with --accept"); }
    const diff = compare(counts, base);
    for (const d of diff) console.log(`  ${d.now > d.was ? "MORE" : "fewer"}: ${d.page} ${d.level} "${d.term}" ${d.was} -> ${d.now}`);
    console.log(diff.length ? `${diff.length} counts differ from the baseline (more: a page uses a notion early; fewer: lower the baseline with --accept)` : "as the baseline");
    process.exit(diff.length ? 1 : 0);
  }
}
