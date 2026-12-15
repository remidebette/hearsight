// @vitest-environment happy-dom
// The single-file guides (scripts/build_guides.mjs, `npm run guides`): the eleven build, each one file that refers to
// no other file but its samples (sounds/<name>.js, which stay beside it: the player's own reference), with its
// stylesheets, classic scripts and modules inside, in the source's order, Lit the pages' own copy, and the mark that
// tells docs/guide_theory.js to wait for the bundled modules; the page of proofs (docs/proofs.html) and the old first
// page (docs/theory.html, which sends its addresses on), the technical pages and the live listener's page beside them,
// their stylesheets and docs/guide_site.js inside
// and nothing else changed. Then that waiting in happy-dom: the loader of a marked
// page imports nothing and writes no import map, docs/guide_modules.js hands it the three modules and defines the
// panel, which docs/guide_exquis.js then builds without importing anything, and a marked page whose module never ran
// says false at DOMContentLoaded. The public site's pages (publicPage, indexPage) on the source pages. Opening a built guide from disk in a
// browser is checked by hand (PLAN.md, the front-end stack, step 8).
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { appHead, buildGuides, footer, inlinePage, manifest, PAGES, PLAIN, publicPage, serviceWorker } from "./build_guides.mjs";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const read = (rel) => readFileSync(join(ROOT, rel), "utf-8");
let out, built = {};
beforeAll(async () => {
  mkdirSync(join(ROOT, "out"), { recursive: true });
  out = mkdtempSync(join(ROOT, "out", "guides-test-"));
  await buildGuides(out);
  for (const page of [...PAGES, ...PLAIN]) built[page] = readFileSync(join(out, page), "utf-8");
}, 60000);
afterAll(() => { if (out) rmSync(out, { recursive: true, force: true }); });

describe("the single-file guides", () => {
  it("build, one file each, referring to no other file", () => {
    for (const page of PAGES) {
      const html = built[page];
      expect(existsSync(join(out, page)), page).toBe(true);
      expect(html.match(/<script\b[^>]*\bsrc=/g), page).toBe(null);
      expect(html.match(/<link\b[^>]*rel="(stylesheet|modulepreload|preload)"/g), page).toBe(null);
      expect(html.match(/<script type="importmap"/g), page).toBe(null);
      expect(html).toContain('<html lang="en" class="guide" data-guide-bundle>');
      const modules = [...html.matchAll(/<script type="module"[^>]*>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
      expect(modules, page).toHaveLength(1);
      // no import of a file left in the bundle (the smplr trial's, through a variable, is the one import() kept)
      expect(modules[0].match(/\bimport\s*\(\s*["'`]|\bfrom\s*["'`]|\bimport\s*["'`{*]/g), page).toBe(null);
      expect(modules[0].match(/\bimport\(/g), page).toHaveLength(1);
      // the only addresses of scripts: the soundfont's site's and the samples beside the page, built by the player
      expect((html.match(/https?:\/\/[^"'`\s]*\.(js|mjs|css)\b/g) || []).filter((u) => !u.includes("midi-js-soundfonts")), page).toEqual([]);
    }
  });
  it("carry their stylesheets and classic scripts in their place, in the source's order", () => {
    const src = read("docs/moves.html");
    const page = inlinePage(src, join(ROOT, "docs"));
    const at = (s) => page.indexOf(s);
    const tokens = read("hearsight/webui/tokens.css"), guide = read("docs/guide.css");
    expect(at(tokens)).toBeGreaterThan(0);
    expect(at(guide)).toBeGreaterThan(at(tokens));
    const scripts = ["docs/guide_site.js", "docs/guide_theory.js", "docs/guide_sound.js", "docs/guide_exquis.js"].map((f) => at(read(f)));
    expect(scripts.every((i) => i > at(guide))).toBe(true);
    expect([...scripts].sort((a, b) => a - b)).toEqual(scripts);
    // the same page up to the first stylesheet, but for the mark
    expect(page.slice(0, at("<style>\n" + tokens))).toBe(src.slice(0, src.indexOf('<link rel="stylesheet" href="../hearsight/webui/tokens.css">'))
      .replace('<html lang="en" class="guide">', '<html lang="en" class="guide" data-guide-bundle>'));
    for (const page of PAGES) for (const css of [tokens, guide]) expect(built[page]).toContain(css.split(/\r?\n/)[0]);
    // the theory guide's pages: their shared stylesheet and script inside each
    const shared = ["docs/theory_pages.css", "docs/theory_pages.js"].map((f) => read(f).split(/\r?\n/)[0]);
    for (const page of PAGES.filter((p) => !["moves.html", "layouts.html", "tonnetz24.html"].includes(p))) for (const s of shared) expect(built[page], page).toContain(s);
  });
  it("copy the page of proofs and the old first page beside them, their stylesheets and guide_site.js inside and nothing else changed", () => {
    const tokens = read("hearsight/webui/tokens.css"), guide = read("docs/guide.css"), site = read("docs/guide_site.js");
    for (const page of PLAIN) {
      const src = read(`docs/${page}`), html = built[page];
      expect(html.match(/<link\b|<script\b[^>]*\bsrc=|<script type="module"/g), page).toBe(null);
      expect(html).toBe(src.replace('<link rel="stylesheet" href="../hearsight/webui/tokens.css">', `<style>\n${tokens}</style>`)
        .replace('<link rel="stylesheet" href="guide.css">', `<style>\n${guide}</style>`)
        .replace('<script src="guide_site.js"></script>', () => `<script>\n${site}</script>`));
    }
  });
  it("bundle the modules and Lit", () => {
    for (const page of PAGES) {
      for (const s of ["instrument-panel", "exquis-view", "GuideTheory.provide(", "litElementVersions", "sounds/"]) expect(built[page], s).toContain(s);
    }
  });
});

// The public site (--site): each page made fit for a static host by publicPage, on the source pages (the bundling
// aside); the whole built folder is read by scripts/site_check.py (npm run site)
describe("the public site", () => {
  const SITE = new Function(read("docs/guide_site.js") + "\nreturn GuideSite;")();
  it("has a description for every page it builds", () => {
    for (const page of [...PAGES, ...PLAIN]) expect(SITE.ABOUT[page], page).toMatch(/\w.*\.$/);
    expect(SITE.SITE_REPO).toMatch(/^(https:\/\/github\.com\/.+)?$/);   // empty until the public repository exists
  });
  it("leaves the app and the repository's folders behind, the footer and the description in", () => {
    for (const page of ["start.html", "shapes.html", "proofs.html", "live.html"]) {
      const html = publicPage(read(`docs/${page}`), page, "https://example.org/repo");
      expect(html.match(/(href|src)="\/[^"]*"/g), page).toBe(null);   // nothing on the server's root: the app's "/", "/study"
      expect(html.match(/(href|src)="\.\.\//g), page).toBe(null);   // nothing beside docs/
      expect(html, page).toContain('<a href="live.html">Live listener</a>');
      expect(html, page).not.toContain("Study mode");
      expect(html, page).toContain('<a href="start.html">Hearsight</a>');
      expect(html.split("</head>")[0], page).toContain(`<meta name="description" content="${SITE.ABOUT[page].replace(/&/g, "&amp;")}">`);
      expect(html.split("</head>")[0], page).toMatch(/<link rel="icon" href="data:/);
      expect(html.match(/<footer class="site-foot"[^>]*>[^]*?<\/footer>\n<\/body>/), page).toBeTruthy();
      expect(html, page).toContain('<a href="https://example.org/repo">');
    }
    expect(publicPage(read("docs/live.html"), "live.html", "https://example.org/repo")).toContain('href="https://example.org/repo/blob/main/README.md#setup"');
    expect(publicPage(read("docs/start.html"), "start.html", "https://example.org/repo")).toContain('<a href="live.html">The live listener</a>');
    expect(publicPage('<head><title>x</title></head><body><a href="http://localhost:8765">localhost:8765</a></body>', "architecture.html", "r"))
      .toContain("port 8765 of your computer</body>".replace("</body>", ""));
  });
  it("names the repository's files without linking them while there is no public repository", () => {
    const html = publicPage(read("docs/live.html"), "live.html", "");   // its stylesheet, inlined in the build, aside
    expect(html.match(/<a\b[^>]*href="\.\.\//g)).toBe(null);
    expect(html).toContain("how to set it up");
    expect(html).not.toContain("github.com/");
    expect(html).toContain('<a href="start.html">Hearsight</a>');
    expect(footer("")).not.toContain("<a ");
    expect(footer("https://example.org/repo")).toContain('<a href="https://example.org/repo">');
  });
  it("puts Start at the site's address and builds it on Vercel", () => {
    const vercel = JSON.parse(read("vercel.json"));
    expect(vercel.redirects).toEqual([{ source: "/start.html", destination: "/", permanent: false },
      { source: "/fr/start.html", destination: "/fr/", permanent: false }]);
    expect(vercel.outputDirectory).toBe("out/site");
    expect(vercel.buildCommand).toBe("sh scripts/vercel_build.sh");
  });
});

describe("docs/guide_theory.js in a single-file guide", () => {
  const loader = () => new Function(read("docs/guide_theory.js") + "\nreturn GuideTheory;")();
  it("imports nothing and waits for the bundled modules, which define the panel", async () => {
    document.documentElement.setAttribute("data-guide-bundle", "");
    const before = document.querySelectorAll('script[type="importmap"]').length;
    globalThis.GuideTheory = loader();
    expect(document.querySelectorAll('script[type="importmap"]').length).toBe(before);
    await import("../docs/guide_modules.js");
    expect(await GuideTheory.ready).toBe(true);
    expect(Theory.TABLES.clock).toBe(12);
    expect(typeof Util.esc).toBe("function");
    expect(typeof SoundPlayer).toBe("function");
    expect(customElements.get("instrument-panel")).toBeTruthy();
    // docs/guide_exquis.js then builds its panel from the element defined, importing nothing (no app to relay the
    // lights through: its address answers nothing)
    globalThis.fetch = () => Promise.reject(new Error("no app here"));
    globalThis.GuideExquis = new Function(read("docs/guide_exquis.js") + "\nreturn GuideExquis;")();
    await new Promise((r) => setTimeout(r, 50));
    expect(document.querySelector(".gx-panel instrument-panel")).toBeTruthy();
  });
  it("says false at DOMContentLoaded when its module never ran", async () => {
    document.documentElement.setAttribute("data-guide-bundle", "");
    const G = loader();
    document.dispatchEvent(new Event("DOMContentLoaded"));
    expect(await G.ready).toBe(false);
  });
});

// The site as an app (a PWA): the manifest per language, the worker, each page linked to both, all addresses relative
describe("the installable app", () => {
  it("has a manifest opening on the game, its icons from the language's folder", () => {
    const en = JSON.parse(manifest("en")), fr = JSON.parse(manifest("fr", () => "mot"));
    expect([en.start_url, en.scope, en.display, en.lang]).toEqual(["tonnetz.html", "./", "standalone", "en"]);
    expect([fr.id, fr.scope, fr.description, fr.icons[0].src]).toEqual(["fr/tonnetz.html", "../", "mot", "../icons/icon-192.png"]);
    expect(en.icons.map((i) => i.sizes)).toEqual(["192x192", "512x512", "512x512"]);
    expect(en.icons.some((i) => i.purpose === "maskable")).toBe(true);
  });
  it("links each page to its manifest and registers one worker at the site's root", () => {
    expect(appHead("")).toContain('href="manifest.webmanifest"');
    expect(appHead("../")).toContain('register("../sw.js",{scope:"../"})');
    expect(appHead("../")).toContain('src="../_vercel/insights/script.js"');
    const html = publicPage(read("docs/tonnetz.html"), "tonnetz.html", "https://example.org/repo");
    expect(html).toContain('<link rel="manifest" href="manifest.webmanifest" crossorigin="use-credentials">');
    expect(html).not.toMatch(/(href|src|register\()="?\//);
  });
  it("keeps what it is given under a cache named by the build", () => {
    const sw = serviceWorker("abc123", ["./", "tonnetz.html"]);
    expect(sw).toContain('const CACHE = "hearsight-abc123"');
    expect(sw).toContain('const KEEP = ["./","tonnetz.html"]');
    expect(sw).not.toMatch(/["'`]\/[a-z]/);   // nothing on the server's root
    // only samples and icons come from the cache first: a page, its style and scripts are fetched when online
    expect(sw).toContain("/\\/(sounds|icons)\\//.test");
    expect(() => new Function(sw)).not.toThrow();
  });
});
