// The site in other languages: the English pages (docs/*.html) stay the source, and each other language keeps, page by
// page, a catalogue of the English pieces of text and their translations (docs/i18n/<lang>/<page>.txt, and
// _shared.txt for what several pages hold: the top bar, the glossary, the scripts' words). The public site's build
// (scripts/build_guides.mjs --site) writes each page again under <lang>/ with every piece that has a translation put
// in its place; a piece without one stays in English, so a page can be translated a little at a time and the English
// can change while the translation catches up.
//
// The method. A page is read as a series of tags (scripts, styles and comments skipped). A piece of text is the
// content of the nearest element round it that is not an inline one (INLINE: a, em, strong, code...), when that element
// holds only text and inline elements (a paragraph, a heading, a list item, a button, a <text> of a figure); otherwise
// the content of the text's own element, or the bare text. Attributes read by people (title, aria-label, alt,
// placeholder, the description meta's content) are pieces too. A piece is named by its English content with its runs
// of white space made one space; its translation replaces the content as written (the tags inside included: a
// translation keeps the same links and marks, checked by `check`, in any order).
// The scripts' words: a script writes its text through GuideSite.t("English with {name}", {name: value})
// (docs/guide_site.js), which reads the page's dictionary (GUIDE_I18N, put in a translated page's <head> by the build)
// and gives the English back when it has none. Such strings are found by `update` in calls written t("...") or
// GuideSite.t("...") (a string literal in double quotes, as written in the source) in the guides' scripts and the
// pages' own; with the glossary's definitions, the tabs' names and the pages' descriptions of docs/guide_site.js, they
// are catalogued as `js:` entries.
//
// The catalogue's format (UTF-8 text, one entry per block, blocks apart by a blank line):
//   en: the English piece, on one line          (js: for a script's string)
//   fr: its translation, on one line            (empty: not translated yet; the English is shown)
// Lines starting with # are comments. `update` keeps the entries in the page's order, adds the new pieces with an empty
// translation, and moves the entries whose English is no longer on the page to the end, under "# Gone from the page",
// so that a translation of a sentence slightly changed can be taken back by hand; they are dropped at the next update.
//
// Usage:
//   node scripts/i18n.mjs update fr [page.html ...]    the catalogues brought up to date with the pages (all by default;
//                                                      the shared one with all, or when _shared.txt is named)
//   node scripts/i18n.mjs status fr                    per page: pieces translated, left, gone
//   node scripts/i18n.mjs check fr                     a translation's tags and links differ from its English: exit 1
//   node scripts/i18n.mjs missing fr page.html         the English pieces of a page still without translation
//   node scripts/i18n.mjs terms fr [page.html ...]     the pieces whose English uses a notion of docs/i18n/terms.tsv and
//                                                      whose translation none of the words chosen for it (a report)
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { TABLES } from "../hearsight/webui/theory.js";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const DOCS = join(ROOT, "docs");
export const I18N = join(DOCS, "i18n");
export const LANGS = { fr: "Français" };
// The pages written in each language: the journey, the Tools menu's pages and the others the site carries
export const SITE_PAGES = ["start.html", "notes.html", "chords.html", "loops.html", "keys.html", "moves.html", "change.html", "tonnetz.html",
  "shapes.html", "otherkeys.html", "blues.html", "jazz.html", "chains.html", "sketch.html", "tree.html", "scales.html", "layouts.html", "proofs.html", "theory.html",
  "architecture.html", "scoring.html", "live.html"];
// The scripts whose t("...") calls are the shared entries' (each page's own inline scripts go to its own catalogue)
const SHARED_SCRIPTS = ["scripts/build_guides.mjs", "docs/guide_site.js", "hearsight/webui/util.js", "docs/guide_theory.js", "docs/guide_sound.js", "docs/guide_exquis.js",
  "docs/theory_pages.js", "docs/sketch_music.js", "hearsight/webui/theory_prog.js", "hearsight/webui/instrument_panel.js", "hearsight/webui/panel_host.js",
  "hearsight/webui/piano_view.js", "hearsight/webui/exquis_view.js"];
const SHARED = "_shared.txt";
// A piece found on this many pages or more goes to the shared catalogue
const SHARED_FROM = 3;

const INLINE = new Set(["a", "abbr", "b", "bdi", "br", "cite", "code", "data", "em", "i", "img", "kbd", "mark", "q", "s",
  "samp", "small", "span", "strong", "sub", "sup", "time", "u", "var", "wbr", "tspan"]);
const VOID = new Set(["area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"]);
const RAW = new Set(["script", "style", "textarea"]);
// (data-label, data-flat, data-round: a button's words its script puts back after playing or toggling)
const ATTRS = ["title", "aria-label", "alt", "placeholder", "data-label", "data-flat", "data-round"];
// Text that needs no translation: no word of two letters or more (note names, numbers, symbols, "C E G")
const WORDLESS = (s) => !/\p{L}{2,}/u.test(s.replace(/&[a-z]+;|&#\d+;/g, " ")
  .replace(/(?<![\p{L}\p{N}])[♭♯]?(?:[A-G][♯♭#b]?(?:maj|min|m|dim|aug|sus|add)?|VII|VI|IV|III|II|V|I|vii|vi|iv|iii|ii|v|i)(?:maj|m|ø|°|\+|dim|sus|add)?\d*(?![\p{L}\p{N}])/gu, " "));
export const norm = (s) => s.replace(/\s+/g, " ").trim();

// The page's tree, light: each element {tag, attrs: [[name, value, start, end]], open: [start, end], inner: [start, end],
// kids: [element or {text: [start, end]}]}
function parse(html) {
  const root = { tag: "#root", attrs: [], kids: [], inner: [0, html.length] };
  const stack = [root];
  const re = /<!--[\s\S]*?-->|<!doctype[^>]*>|<\/([a-zA-Z][\w:-]*)\s*>|<([a-zA-Z][\w:-]*)((?:\s+[^\s=>\/]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?)*)\s*(\/?)>/gi;
  let at = 0, m;
  const text = (a, b) => { if (b > a) stack[stack.length - 1].kids.push({ text: [a, b] }); };
  while ((m = re.exec(html))) {
    text(at, m.index);
    at = re.lastIndex;
    if (m[0].startsWith("<!")) continue;
    if (m[1]) {
      const tag = m[1].toLowerCase();
      let i = stack.length - 1;
      while (i > 0 && stack[i].tag !== tag) i--;
      if (i === 0) continue;   // a stray end tag
      while (stack.length > i) stack.pop().inner[1] = m.index;
      continue;
    }
    const tag = m[2].toLowerCase();
    const el = { tag, attrs: [], kids: [], open: [m.index, re.lastIndex], inner: [re.lastIndex, re.lastIndex] };
    const attrRe = /([^\s=>\/]+)(?:\s*=\s*("([^"]*)"|'([^']*)'|([^\s>]+)))?/g;
    const base = m.index + 1 + m[2].length;
    let a;
    while ((a = attrRe.exec(m[3]))) {
      const value = a[3] ?? a[4] ?? a[5] ?? "";
      const vStart = a[2] ? base + a.index + a[0].length - a[2].length + (a[5] === undefined ? 1 : 0) : -1;
      el.attrs.push([a[1].toLowerCase(), value, vStart, vStart + value.length]);
    }
    stack[stack.length - 1].kids.push(el);
    if (RAW.has(tag)) {
      const end = html.toLowerCase().indexOf(`</${tag}`, re.lastIndex);
      const close = end < 0 ? html.length : html.indexOf(">", end) + 1;
      el.inner = [re.lastIndex, end < 0 ? html.length : end];
      re.lastIndex = at = close;
      continue;
    }
    if (!VOID.has(tag) && !m[4]) stack.push(el);
  }
  text(at, html.length);
  while (stack.length > 1) stack.pop().inner[1] = html.length;
  return root;
}

// The pieces of a page: [{key, start, end, kind: "text" | "attr"}], in the page's order
export function pieces(html) {
  const out = [];
  const onlyInline = (el) => el.kids.every((k) => k.text || (INLINE.has(k.tag) && onlyInline(k)));
  const hasWords = (a, b) => { const s = norm(html.slice(a, b).replace(/<[^>]*>/g, "")); return s && !WORDLESS(s); };
  const add = (a, b, kind) => { if (hasWords(a, b)) out.push({ key: norm(html.slice(a, b)), start: a, end: b, kind }); };
  function attrs(el) {
    for (const [name, value, a, b] of el.attrs) {
      if (a < 0 || !value) continue;
      if (ATTRS.includes(name) || (name === "content" && el.tag === "meta" && el.attrs.some(([n, v]) => n === "name" && v === "description"))) add(a, b, "attr");
    }
  }
  function walk(el, inPiece) {
    if (el.tag !== "#root") attrs(el);
    if (RAW.has(el.tag)) return;
    // a row of links or buttons with nothing but white space between them (a tab row): each its own piece
    const row = el.kids.filter((k) => !k.text).length > 1 && el.kids.every((k) => !k.text || !html.slice(k.text[0], k.text[1]).trim());
    const unit = !inPiece && el.tag !== "#root" && !INLINE.has(el.tag) && el.kids.length && onlyInline(el) && !row;
    if (unit) {
      add(el.inner[0], el.inner[1], "text");
      for (const k of el.kids) if (!k.text) walk(k, true);
      return;
    }
    for (const k of el.kids) {
      if (k.text) { if (!inPiece) add(k.text[0], k.text[1], "text"); continue; }
      if (!inPiece && INLINE.has(k.tag) && k.kids.length && onlyInline(k) && !RAW.has(k.tag)) {
        add(k.inner[0], k.inner[1], "text");
        attrs(k);
        for (const kk of k.kids) if (!kk.text) walk(kk, true);
        continue;
      }
      walk(k, inPiece);
    }
  }
  walk(parse(html), false);
  return out.sort((a, b) => a.start - b.start);
}

// The strings of the scripts' t("...") calls in a text
export function scriptStrings(src) {
  const out = [];
  const re = /(?<![\w$.])(?:(?:GuideSite|Util)\.)?t\(\s*"((?:[^"\\\n]|\\.)*)"/g;
  let m;
  while ((m = re.exec(src))) out.push(JSON.parse(`"${m[1]}"`));
  return out;
}
const inlineScripts = (html) => [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)].map((m) => m[1]).join("\n");
// The sentences of the theory's tables the pages say through t (theory.js, written from hearsight/variations.py): the ways
// to make another progression, by name and in a sentence, what each gives, and which form of the ii it is
export const theoryStrings = () => [...TABLES.variations.rules.flatMap((r) => [r.name, r.says]),
  ...Object.values(TABLES.variations.what), ...Object.values(TABLES.variations.otherForm),
  ...TABLES.schemas.list.map((x) => x.name)];
// What docs/guide_site.js holds for people to read: the tabs' names and terms, the Tools' names, the glossary's
// definitions, the pages' descriptions
export function siteStrings() {
  const SITE = new Function(readFileSync(join(DOCS, "guide_site.js"), "utf-8") + "\nreturn GuideSite;")();
  return [...SITE.JOURNEY.flatMap(([, name, term, word]) => [name, term, word]),
    SITE.SKETCH[1], SITE.SKETCH[2], SITE.SKETCH[3],
    ...SITE.TOOLS.map(([, n]) => n), ...SITE.INTERNALS.map(([, n]) => n),
    ...SITE.GLOSSARY.map((g) => g.def), ...Object.values(SITE.ABOUT)].filter(Boolean);
}

// A catalogue: [{kind: "en" | "js", en, tr, gone}] read from its file
export function readCatalogue(file) {
  if (!existsSync(file)) return [];
  const out = [];
  let gone = false, cur = null;
  for (const line of readFileSync(file, "utf-8").split(/\r?\n/)) {
    if (line.startsWith("# Gone from the page")) { gone = true; continue; }
    if (line.startsWith("#") || !line.trim()) continue;
    const m = /^(en|js|[a-z]{2}):\s?(.*)$/.exec(line);
    if (!m) throw new Error(`${file}: a line that is no entry: ${line.slice(0, 60)}`);
    if (m[1] === "en" || m[1] === "js") { cur = { kind: m[1], en: m[2], tr: "", gone }; out.push(cur); }
    else if (cur) cur.tr = m[2];
  }
  return out;
}
export function writeCatalogue(file, lang, entries, title) {
  const block = (e) => `${e.kind}: ${e.en}\n${lang}: ${e.tr}\n`;
  const live = entries.filter((e) => !e.gone), gone = entries.filter((e) => e.gone);
  const text = `# ${title}: the English pieces and their translation (${LANGS[lang]}); scripts/i18n.mjs says how\n\n` +
    live.map(block).join("\n") + (gone.length ? "\n# Gone from the page: translations kept for reuse, dropped at the next update\n\n" + gone.map(block).join("\n") : "");
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, text);
}
const catFile = (lang, page) => join(I18N, lang, page === SHARED ? SHARED : page.replace(/\.html$/, ".txt"));

// A language's typography, set when the site is built so that the catalogues may be typed with plain spaces: in French
// (docs/i18n/fr/README.md, Voice) a no-break space before : ; ? ! and inside « guillemets »
const TYPESET = {
  fr: (s) => s.replace(/ ([:;?!])(?=\s|$|<|[)»])/g, "\u00a0$1").replace(/« /g, "«\u00a0").replace(/ »/g, "\u00a0»"),
};
export const typeset = (lang, s) => (TYPESET[lang] ? TYPESET[lang](s) : s);
// What a language's typography forbids, in a translation's text (tags, code and {names} aside): [reason]
const TYPO_RULES = {
  fr: [[/'/, "a straight apostrophe (write ’)"], [/—/, "an em dash"], [/[\p{L}\d)][?!](?=[\s)»]|$)/u, "? or ! with no space before it"]],
};
export const typoProblems = (lang, s) => {
  const text = s.replace(/<code>[\s\S]*?<\/code>/g, " ").replace(/<[^>]*>/g, " ").replace(/\{\w+\}/g, "x").replace(/https?:\S+/g, " ");
  return (TYPO_RULES[lang] || []).filter(([re]) => re.test(text)).map(([, why]) => why);
};

// The dictionary of a page in a language: {text: Map(en → tr), js: {en: tr}} from its catalogue and the shared one,
// typeset
export function dictionary(lang, page) {
  const text = new Map(), js = {};
  for (const e of [...readCatalogue(catFile(lang, SHARED)), ...readCatalogue(catFile(lang, page))]) {
    if (!e.tr) continue;
    const tr = typeset(lang, e.tr);
    if (e.kind === "js") js[e.en] = tr; else text.set(e.en, tr);
  }
  return { text, js };
}

// A page in another language: each piece with a translation replaced, <html lang>, and the scripts' dictionary in its
// <head> (window.GUIDE_I18N: {lang, base, dict}; base: the way from the page's folder to the site's root, for the
// samples). Returns {html, done, total}
// translateText: the pieces only (for a page already marked, such as the built page with the site's own lines added)
export function translateText(html, lang, page) {
  const { text } = dictionary(lang, page);
  let out = html, done = 0;
  const all = pieces(html);
  for (const p of [...all].reverse()) {
    const tr = text.get(p.key);
    if (tr === undefined || tr === p.key) continue;
    // a piece's own white space round it stays (a bare text beside an <em> keeps its space)
    const [, lead, , trail] = /^(\s*)([\s\S]*?)(\s*)$/.exec(out.slice(p.start, p.end));
    out = out.slice(0, p.start) + (p.kind === "attr" ? tr.replace(/"/g, "&quot;") : lead + tr + trail) + out.slice(p.end);
    done++;
  }
  return { html: out, done, total: all.length };
}
export function translatePage(html, lang, page, base = "../") {
  const { js } = dictionary(lang, page);
  const done = translateText(html, lang, page);
  let out = done.html.replace(/<html lang="[^"]*"/, `<html lang="${lang}"`);
  const data = JSON.stringify({ lang, base, dict: js }).replace(/</g, "\\u003c");
  // after the page's encoding, which a browser looks for in the first 1024 bytes: opened from disk, nothing else says it
  out = out.replace(/<head>(\r?\n<meta charset="utf-8">)?/, (head) => `${head}\n<script>var GUIDE_I18N = ${data};</script>`);
  return { ...done, html: out };
}

// The catalogues of a language brought up to date with the pages
export function update(lang, pages = SITE_PAGES) {
  const found = {};   // page → [{kind, en}]
  const count = new Map();
  for (const page of SITE_PAGES) {
    const html = readFileSync(join(DOCS, page), "utf-8");
    const seen = new Set();
    const list = [];
    for (const p of pieces(html)) if (!seen.has(p.key)) { seen.add(p.key); list.push({ kind: "en", en: p.key }); }
    for (const s of scriptStrings(inlineScripts(html))) if (!seen.has("js:" + s)) { seen.add("js:" + s); list.push({ kind: "js", en: s }); }
    found[page] = list;
    for (const e of list) if (e.kind === "en") count.set(e.en, (count.get(e.en) || 0) + 1);
  }
  const shared = [];
  const sharedSeen = new Set();
  const addShared = (kind, en) => { const k = kind + ":" + en; if (!sharedSeen.has(k)) { sharedSeen.add(k); shared.push({ kind, en }); } };
  for (const page of SITE_PAGES) for (const e of found[page]) if (e.kind === "en" && count.get(e.en) >= SHARED_FROM) addShared("en", e.en);
  for (const f of SHARED_SCRIPTS) for (const s of scriptStrings(readFileSync(join(ROOT, f), "utf-8"))) addShared("js", s);
  for (const s of [...siteStrings(), ...theoryStrings()]) addShared("js", s);
  const merge = (file, want, title) => {
    const old = readCatalogue(file);
    const tr = new Map(old.filter((e) => e.tr).map((e) => [e.kind + ":" + e.en, e.tr]));
    const keys = new Set(want.map((e) => e.kind + ":" + e.en));
    const live = want.map((e) => ({ ...e, tr: tr.get(e.kind + ":" + e.en) || "", gone: false }));
    const gone = old.filter((e) => e.tr && !e.gone && !keys.has(e.kind + ":" + e.en)).map((e) => ({ ...e, gone: true }));
    writeCatalogue(file, lang, [...live, ...gone], title);
    return { total: live.length, done: live.filter((e) => e.tr).length, gone: gone.length };
  };
  // the shared catalogue only when every page is brought up to date (or it is named): one page's update leaves it alone
  const report = pages.length === SITE_PAGES.length || pages.includes(SHARED) ? { [SHARED]: merge(catFile(lang, SHARED), shared, "Shared by the pages") } : {};
  for (const page of pages.filter((p) => p !== SHARED)) {
    const own = found[page].filter((e) => !(e.kind === "en" && count.get(e.en) >= SHARED_FROM) && !sharedSeen.has(e.kind + ":" + e.en));
    report[page] = merge(catFile(lang, page), own, page);
  }
  return report;
}

// The tags of a piece, each with the attributes that make it work (links, chips, ids, classes), sorted: a
// translation must keep the same
const tagsOf = (s) => [...s.matchAll(/<\/?([a-zA-Z][\w-]*)([^>]*)>/g)].map(([, t, a]) =>
  t.toLowerCase() + [...a.matchAll(/\b(href|data-[\w-]+|class|id)="([^"]*)"/g)].map(([, n, v]) => ` ${n}=${v}`).sort().join("")).sort();
const varsOf = (s) => [...s.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort().join(",");
export function check(lang) {
  const problems = [];
  if (!existsSync(join(I18N, lang))) return problems;
  for (const f of readdirSync(join(I18N, lang)).filter((f) => f.endsWith(".txt"))) {
    for (const e of readCatalogue(join(I18N, lang, f))) {
      if (!e.tr || e.gone) continue;
      if (e.kind === "en" && tagsOf(e.en).join("|") !== tagsOf(e.tr).join("|")) problems.push(`${lang}/${f}: tags or links differ: ${e.en.slice(0, 70)}`);
      if (varsOf(e.en) !== varsOf(e.tr)) problems.push(`${lang}/${f}: {names} differ: ${e.en.slice(0, 70)}`);
      for (const why of typoProblems(lang, e.tr)) problems.push(`${lang}/${f}: ${why}: ${e.tr.slice(0, 70)}`);
    }
  }
  return problems;
}

// The words chosen for each notion (docs/i18n/terms.tsv): [{en: [forms], <lang>: [forms]}], the first form of a
// language the one to write. An English form is found as a whole word or words, a plural "s" allowed; a form of the
// translation when each of its words begins a word of it (so « demi-ton » finds « demi-tons », « tierce majeure »
// « tierces majeures »). Case is ignored, tags too.
export function readTerms(file = join(I18N, "terms.tsv")) {
  const lines = readFileSync(file, "utf-8").split(/\r?\n/).filter((l) => l.trim() && !l.startsWith("#"));
  const head = lines[0].split("\t");
  return lines.slice(1).map((l) => Object.fromEntries(l.split("\t").map((c, i) => [head[i], c.split("|").map((f) => f.trim()).filter(Boolean)])));
}
const plain = (s) => s.replace(/<[^>]*>/g, " ").replace(/\{\w+\}/g, " ").toLowerCase();
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const hasEnglish = (text, form) => new RegExp(`(^|[^\\p{L}-])${esc(form.toLowerCase())}s?(?![\\p{L}-])`, "u").test(text);
const hasForm = (text, form) => form.toLowerCase().split(/\s+/).every((w) => new RegExp(`(^|[^\\p{L}])${esc(w)}`, "u").test(text));
// The translated entries ({en, tr}) whose English uses a term and whose translation none of its forms: [{en, tr, term,
// want}], want the form to write
export function gapsIn(entries, lang, terms = readTerms()) {
  const out = [];
  for (const e of entries) {
    if (!e.tr || e.gone) continue;
    const en = plain(e.en), tr = plain(e.tr);
    for (const term of terms) {
      if (!term[lang] || !term[lang].length) continue;
      if (term.en.some((f) => hasEnglish(en, f)) && !term[lang].some((f) => hasForm(tr, f)))
        out.push({ en: e.en, tr: e.tr, term: term.en[0], want: term[lang][0] });
    }
  }
  return out;
}
// The same over the catalogues of a language: [{page, en, tr, term, want}]
export function termGaps(lang, pages = [SHARED, ...SITE_PAGES], terms = readTerms()) {
  return pages.flatMap((page) => gapsIn(readCatalogue(catFile(lang, page)), lang, terms).map((g) => ({ page, ...g })));
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [cmd, lang, ...rest] = process.argv.slice(2);
  if (!LANGS[lang]) { console.error(`usage: node scripts/i18n.mjs update|status|check|missing|terms <${Object.keys(LANGS).join("|")}> [page.html ...]`); process.exit(2); }
  if (cmd === "update" || cmd === "status") {
    const before = cmd === "status";
    const report = before ? Object.fromEntries([SHARED, ...SITE_PAGES].map((p) => {
      const c = readCatalogue(catFile(lang, p)).filter((e) => !e.gone);
      return [p, { total: c.length, done: c.filter((e) => e.tr).length, gone: readCatalogue(catFile(lang, p)).filter((e) => e.gone).length }];
    })) : update(lang, rest.length ? rest : SITE_PAGES);
    let t = 0, d = 0;
    for (const [p, r] of Object.entries(report)) {
      t += r.total; d += r.done;
      console.log(`${p.padEnd(18)} ${String(r.done).padStart(4)} / ${String(r.total).padEnd(4)} translated${r.gone ? `, ${r.gone} gone from the page` : ""}`);
    }
    console.log(`${"all".padEnd(18)} ${String(d).padStart(4)} / ${t} (${t ? Math.round((100 * d) / t) : 0}%)`);
  } else if (cmd === "check") {
    const problems = check(lang);
    for (const p of problems) console.log(p);
    console.log(problems.length ? `${problems.length} problem(s)` : "translations keep their tags, links and {names}, and the language's typography");
    process.exit(problems.length ? 1 : 0);
  } else if (cmd === "missing") {
    for (const page of rest) for (const e of readCatalogue(catFile(lang, page))) if (!e.tr && !e.gone) console.log(`${e.kind}: ${e.en}`);
  } else if (cmd === "terms") {
    const gaps = termGaps(lang, rest.length ? rest : undefined);
    for (const g of gaps) console.log(`${g.page}: "${g.term}" → « ${g.want} »\n  en: ${g.en}\n  ${lang}: ${g.tr}`);
    console.log(`${gaps.length} piece(s) without the word chosen (docs/i18n/terms.tsv): read them, some say it otherwise`);
  } else { console.error(`unknown command ${cmd}`); process.exit(2); }
}
