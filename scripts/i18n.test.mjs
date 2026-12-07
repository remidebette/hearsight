// The site in other languages (scripts/i18n.mjs): the pieces read from a page (text of the innermost blocks, a row of
// links split, attributes people read, scripts and styles skipped, words with no letters left out), a translation put
// in place with the page's language and its scripts' dictionary, the scripts' t("...") strings, every catalogue's
// translations keeping their tags, links and {names}, and the switch between languages of the public site
// (scripts/build_guides.mjs langLinks). GuideSite.t on a translated page and on an English one.
import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { LANGS, check, pieces, scriptStrings, translatePage } from "./i18n.mjs";
import { langLinks } from "./build_guides.mjs";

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
  it("are read from t(\"...\") and GuideSite.t(\"...\") calls", () => {
    expect(scriptStrings('a = GuideSite.t("Step {n}", { n }); b = t("A \\"quoted\\" one"); c = at("no"); d = x.t("no")'))
      .toEqual(["Step {n}", 'A "quoted" one']);
  });
});

describe("a translated page", () => {
  it("has each translated piece in place, its language and its scripts' dictionary", () => {
    const { html } = translatePage(readFileSync(join(ROOT, "docs", "start.html"), "utf-8"), "fr", "start.html");
    expect(html).toContain('<html lang="fr"');
    expect(html).toMatch(/<head>\n<script>var GUIDE_I18N = \{"lang":"fr","base":"\.\.\/","dict":\{/);
    expect(html).toContain("La musique a une <em>forme</em>.");
    expect(html).not.toContain("Music has a <em>shape</em>.");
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

describe("the catalogues", () => {
  it("keep in each translation the English's tags, links and {names}", () => {
    for (const lang of Object.keys(LANGS)) expect(check(lang)).toEqual([]);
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
  });
});
