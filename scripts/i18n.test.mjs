// The site in other languages (scripts/i18n.mjs): the pieces read from a page (text of the innermost blocks, a row of
// links split, attributes people read, scripts and styles skipped, words with no letters left out), a translation put
// in place with the page's language and its scripts' dictionary, the scripts' t("...") strings, every catalogue's
// translations keeping their tags, links and {names}, and the switch between languages of the public site
// (scripts/build_guides.mjs langLinks). GuideSite.t on a translated page and on an English one.
import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { LANGS, check, dictionary, gapsIn, pieces, readTerms, scriptStrings, translatePage, typeset, typoProblems } from "./i18n.mjs";
import * as Theory from "../hearsight/webui/theory.js";
import { langLinks, publicPage } from "./build_guides.mjs";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const PAGE = `<!doctype html><html lang="en"><head><title>Start · Hearsight guides</title>
<script>const x = "<p>not a piece</p>";</script><style>p::after { content: "nor this"; }</style></head><body>
<nav class="guides" aria-label="Guides"><a href="a.html">Notes</a> <a href="b.html">Chords</a></nav>
<p>Each <a class="term" href="notes.html" data-term="octave">octave</a>
   has twelve notes.</p><ul><li><p>Inner one</p></li></ul>
<button type="button" data-notes="60 64 67">C E G</button><text class="tl">vi</text>
<div>Loose text<p>and a block</p></div></body></html>`;

describe("pieces of a page", () => {
  const keys = pieces(PAGE).map((p) => p.key);
  it("are the innermost blocks, with their inline tags, white space made one", () => {
    expect(keys).toContain('Each <a class="term" href="notes.html" data-term="octave">octave</a> has twelve notes.');
    expect(keys).toContain("Inner one");
    expect(keys).toContain("Start · Hearsight guides");
    expect(keys).toContain("Loose text");
    expect(keys).toContain("and a block");
  });
  it("split a row of links, and take the attributes people read", () => {
    expect(keys).toContain("Notes");
    expect(keys).toContain("Chords");
    expect(keys).toContain("Guides");
  });
  it("leave out scripts, styles, and words of no letters (note and chord names, numerals)", () => {
    expect(keys.join("|")).not.toMatch(/not a piece|nor this/);
    expect(keys).not.toContain("C E G");
    expect(keys).not.toContain("vi");
  });
});

describe("the scripts' strings", () => {
  it("are read from t(\"...\"), GuideSite.t(\"...\") and Util.t(\"...\") calls", () => {
    expect(scriptStrings('a = GuideSite.t("Step {n}", { n }); b = t("A \\"quoted\\" one"); c = at("no"); d = x.t("no"); e = Util.t("Kept")'))
      .toEqual(["Step {n}", 'A "quoted" one', "Kept"]);
  });
});

describe("a translated page", () => {
  it("has each translated piece in place, its language and its scripts' dictionary", () => {
    const { html } = translatePage(readFileSync(join(ROOT, "docs", "start.html"), "utf-8"), "fr", "start.html");
    expect(html).toContain('<html lang="fr"');
    expect(html).toMatch(/<head>\r?\n<meta charset="utf-8">\n<script>var GUIDE_I18N = \{"lang":"fr","base":"\.\.\/","dict":\{/);
    expect(html).toContain("Voir l’<em>Harmonie</em> autrement");
    expect(html).not.toContain("Visualize <em>Harmony</em>");
  });
  it("keeps its encoding first, whatever ends its lines", () => {
    for (const end of ["\n", "\r\n"]) {
      const { html } = translatePage(`<html lang="en">${end}<head>${end}<meta charset="utf-8">${end}<title>x</title>`, "fr", "start.html");
      expect(html.indexOf("<script>")).toBeGreaterThan(html.indexOf('<meta charset="utf-8">'));
    }
  });
  it("GuideSite.t gives the translation with its names filled in, and the English without one", () => {
    const src = readFileSync(join(ROOT, "docs", "guide_site.js"), "utf-8");
    const make = (i18n) => new Function("window", src + "\nreturn GuideSite;")(i18n ? { GUIDE_I18N: i18n } : {});
    const fr = make({ lang: "fr", base: "../", dict: { "Step {n}": "Étape {n}" } });
    expect(fr.t("Step {n}", { n: 2 })).toBe("Étape 2");
    expect(fr.t("Not there")).toBe("Not there");
    expect(fr.lang).toBe("fr");
    expect(make(null).t("Step {n}", { n: 3 })).toBe("Step 3");
  });
});

describe("Do Ré Mi names (GuideSite.solfege)", () => {
  const src = readFileSync(join(ROOT, "docs", "guide_site.js"), "utf-8");
  const G = new Function("window", src + "\nreturn GuideSite;")({ GUIDE_I18N: { lang: "fr", base: "../", dict: {} } });
  it("is the default on a French page, letters on an English one", () => {
    expect(G.noteNames).toBe("solfege");
    expect(new Function("window", src + "\nreturn GuideSite;")({}).noteNames).toBe("letters");
  });
  it("names notes and chords, and leaves words, numerals and the article alone", () => {
    expect(G.solfege("C E G sounds bright, and D F A")).toBe("Do Mi Sol sounds bright, and Ré Fa La");
    expect(G.solfege("F♯m7 to B♭maj7, C/E, G7, Csus4, Bø7, C°7, E+")).toBe("Fa♯m7 to Si♭maj7, Do/Mi, Sol7, Dosus4, Siø7, Do°7, Mi+");
    const en = new Function("window", src + "\nreturn GuideSite;")({});
    expect(en.solfege("A minor, A chord, Am, A♭ major")).toBe("La minor, A chord, Lam, La♭ major");
    expect(G.solfege("en A mineur, de A à F♯m")).toBe("en La mineur, de La à Fa♯m");
    expect(G.solfege("Chords, Dorian, ii–V–I, C’est, Do Ré Mi")).toBe("Chords, Dorian, ii–V–I, C’est, Do Ré Mi");
  });
});

describe("the catalogues", () => {
  it("keep in each translation the English's tags, links and {names}, and the language's typography", () => {
    for (const lang of Object.keys(LANGS)) expect(check(lang)).toEqual([]);
  });
});

describe("French typography (docs/i18n/fr/README.md)", () => {
  const N = "\u00a0";
  it("puts a no-break space before : ; ? ! and inside « » when the site is built", () => {
    expect(typeset("fr", "Majeur ou mineur ? Écoute : « tonique » ; oui !")).toBe(`Majeur ou mineur${N}? Écoute${N}: «${N}tonique${N}»${N}; oui${N}!`);
    expect(typeset("fr", '<a href="https://x.org/a:b">lien</a> : 3:2')).toBe(`<a href="https://x.org/a:b">lien</a>${N}: 3:2`);
  });
  it("flags a straight apostrophe, an em dash, a ? or ! glued to its word", () => {
    expect(typoProblems("fr", "l'accord")).toHaveLength(1);
    expect(typoProblems("fr", "un pas — puis")).toHaveLength(1);
    expect(typoProblems("fr", "Revoir la leçon?")).toHaveLength(1);
    expect(typoProblems("fr", "Revoir la leçon ? <code>a?</code> l’accord {x}")).toEqual([]);
  });
});

describe("the words chosen for each notion (docs/i18n/terms.tsv)", () => {
  const terms = readTerms();
  it("give every notion a word in each language", () => {
    for (const lang of Object.keys(LANGS)) for (const t of terms) expect(t[lang] && t[lang].length, t.en[0]).toBeTruthy();
  });
  it("find a translation that uses none of a notion's words, plurals and tags aside", () => {
    const gaps = gapsIn([
      { en: 'Two <a href="x">half steps</a> up', tr: 'Deux <a href="x">demi-tons</a> plus haut' },
      { en: "A major third", tr: "Des tierces majeures" },
      { en: "Back to the home chord", tr: "Retour à l’accord de tonique" },
      { en: "A half step up", tr: "Un semi-ton plus haut" },
      { en: "The interval", tr: "" }], "fr", terms);
    expect(gaps.map((g) => [g.term, g.want])).toEqual([["half step", "demi-ton"]]);
  });
});

describe("a translated page made public", () => {
  it("loses the app's links, its Tools menu's included, whatever their words", () => {
    const fr = translatePage(readFileSync(join(ROOT, "docs", "start.html"), "utf-8"), "fr", "start.html").html;
    const html = publicPage(fr, "start.html", "https://github.com/remidebette/hearsight", undefined, "fr");
    expect(html).not.toMatch(/href="\/(study)?"/);
    expect(html).toContain('<a href="live.html">Écoute en direct</a>');
  });
});

describe("the theory's sentences (Theory.variationWords, the rules' names)", () => {
  it("are said through t, each with its French", () => {
    const french = dictionary("fr", "sketch.html").js, said = new Set(), rules = new Set();
    const t = (s, vars) => { said.add(s); return "«" + s.replace(/\{(\w+)\}/g, (m, k) => String(vars[k])) + "»"; };
    // loops that reach every rule: plain, sevenths, with ♭VII or a dominant before home, and minor keys (written up from the major home)
    const charts = [[[[0, ""], [9, "m"], [5, ""], [7, ""]], false], [[[0, "maj7"], [2, "m7"], [7, "7"], [0, "maj7"]], false],
      [[[0, "maj7"], [5, "maj7"], [10, "7"], [0, "maj7"]], false], [[[5, "maj7"], [7, "7"], [0, "maj7"], [9, "m7"]], false],
      [[[9, "m"], [2, "m"], [4, ""], [9, "m"]], true], [[[9, "m7"], [5, "maj7"], [7, "7"], [9, "m7"]], true], [[[9, "m"], [7, ""]], true]];
    for (const [chords, minor] of charts) {
      const chart = chords.map(([root, q]) => [root, q, null]);
      for (const o of Theory.variationOptions(chart, minor, true)) {
        rules.add(o.rule);
        expect(Theory.variationWords((c) => c.join(""), chart, o, minor, true, t)).toMatch(/^«.*»$/);
      }
    }
    expect(Theory.VARIATION_RULES.map((r) => r.id).filter((id) => !rules.has(id))).toEqual([]);
    for (const s of [...said, ...Theory.VARIATION_RULES.flatMap((r) => [r.name, r.says])]) expect(french[s], s).toBeTruthy();
  });
});

describe("the language switch", () => {
  it("links each page to its version in the other language, and back", () => {
    expect(langLinks("notes.html").bar).toContain('href="fr/notes.html" hreflang="fr"');
    expect(langLinks("start.html").bar).toContain('href="fr/" hreflang="fr"');
    expect(langLinks("notes.html", "fr").bar).toContain('href="../notes.html" hreflang="en"');
    expect(langLinks("start.html", "fr").bar).toContain('href="./" hreflang="en"'.replace("./", "../"));
    expect(langLinks("notes.html", "fr").head).not.toContain("<script>");
    expect(langLinks("notes.html").head).toContain("localStorage");
    expect(langLinks("tonnetz.html").bar).toContain("location.hash");
  });
});
