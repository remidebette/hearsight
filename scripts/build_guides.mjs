// The guides (the journey's pages docs/start.html, notes.html, chords.html, loops.html, keys.html, moves.html,
// change.html, shapes.html, otherkeys.html, jazz.html, chains.html, then the sketchpad sketch.html and layouts.html) built as one standalone HTML file each, for
// publishing or reading opened from disk: their stylesheets (hearsight/webui/tokens.css, docs/guide.css, the theory
// pages' theory_pages.css), their classic scripts (guide_site.js, guide_theory.js, guide_sound.js, guide_exquis.js,
// the theory pages' theory_pages.js) and their modules (the music theory, util.js, the notes' player, the instrument
// panel and Lit) inside the file. The page of proofs (docs/proofs.html: text, tables and its own inline script, no
// module) and the old first page theory.html (now a page that sends its addresses on) are copied beside them with their
// stylesheets and docs/guide_site.js inside, so that the guides' links to them, and old links, work from disk too.
//
// The method. Vite builds each page alone (vite-plugin-singlefile inlines one entry's chunks; seven pages make seven
// builds). The pages keep their relative links to each other (and theory.html#mirror goes on to chains.html#mirror), so
// the files work together from one folder. Before Vite reads a page, guidePage puts each linked stylesheet and classic script in its place as inline
// text (Vite bundles modules only, and the cascade's order and the pages' inline scripts need them where they were),
// marks <html> with data-guide-bundle (docs/guide_theory.js then imports nothing and waits for provide) and adds the
// entry docs/guide_modules.js, which Vite bundles with what it imports, "lit" being the pages' own copy
// (hearsight/webui/vendor/lit-core.min.js), and the plugin inlines. Nothing is fetched by the built page but the
// samples.
//
// The samples stay beside the file: sounds/<name>.js (scripts/guide_sounds.py, about 1.2 to 1.5 MB each, 4.2 MB the
// three), as for a served guide, a classic script a page opened from disk may load. Inlined, each guide would carry
// all three, read on opening even when nothing is played. When out/guide_sounds/ holds them (guide_sounds.py's
// default), they are copied to sounds/ beside the built guides; without them the guides fetch the soundfont's site,
// else play the synth.
//
// Limits: the smplr trial (?sound-engine=smplr) imports smplr's copy from beside the page, not carried: the synth
// plays there. The guides' links to the app (its menu, the live listener and study mode in the Tools menu) lead nowhere
// from disk, as on any copy outside the app: docs/guide.css hides them there and shows the line that says they need the
// program, its link to the README (../README.md#setup, beside a copy of the repository only).
//
// Usage:
//   npm run guides                                  # out/guides/start.html ... chains.html, sketch.html, layouts.html, proofs.html,
//                                                   # theory.html, architecture.html, scoring.html, live.html (+ sounds/)
//   npm run site                                    # the public site, out/site/ (--site: publicPage below, index.html),
//                                                   # then scripts/site_check.py on it
//   node scripts/build_guides.mjs --out DIR         # elsewhere
//   uv run scripts/guide_sounds.py                  # first, for the samples beside them (out/guide_sounds/)
import { build } from "vite";
import { viteSingleFile } from "vite-plugin-singlefile";
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const DOCS = join(ROOT, "docs");
export const PAGES = ["start.html", "notes.html", "chords.html", "loops.html", "keys.html", "moves.html", "change.html", "shapes.html",
  "otherkeys.html", "jazz.html", "chains.html", "sketch.html", "layouts.html"];
// No module to bundle: their stylesheets and classic scripts inline, nothing else (the technical pages of the Tools
// menu and the live listener's page of the public site among them)
export const PLAIN = ["proofs.html", "theory.html", "architecture.html", "scoring.html", "live.html"];
export const ENTRY = "guide_modules.js";
const LIT = join(ROOT, "hearsight", "webui", "vendor", "lit-core.min.js");
const SOUNDS = join(ROOT, "out", "guide_sounds");   // guide_sounds.py's default output

// A page's linked stylesheets as inline text in their place
export function inlineStyles(html, at) {
  return html.replace(/<link rel="stylesheet" href="([^":]+)">/g,
    (_, href) => `<style>\n${readFileSync(resolve(at, href), "utf-8")}</style>`);
}

// A page's linked stylesheets and classic scripts as inline text in their place
export function inlinePlain(html, at) {
  const text = (href) => readFileSync(resolve(at, href), "utf-8");
  return inlineStyles(html, at)
    .replace(/<script src="([^":]+)"><\/script>/g, (_, src) => `<script>\n${text(src).replace(/<\/script/gi, "<\\/script")}</script>`);
}

// A page's linked stylesheets and classic scripts as inline text in their place, the bundle's mark and its entry
export function inlinePage(html, at) {
  return inlinePlain(html, at)
    .replace(/<html([^>]*)>/, (_, attrs) => `<html${attrs} data-guide-bundle>`)
    .replace("</head>", () => `<script type="module" src="./${ENTRY}"></script>\n</head>`);
}

function guidePage() {
  return {
    name: "guide-page",
    transformIndexHtml: { order: "pre", handler: (html, ctx) => inlinePage(html, dirname(ctx.filename)) },
  };
}

export async function buildGuides(out) {
  const built = [];
  for (const page of PAGES) {
    await build({
      configFile: false,
      root: DOCS,
      publicDir: false,
      logLevel: "warn",
      cacheDir: join(ROOT, "out", "vite"),
      resolve: { alias: [{ find: /^lit$/, replacement: LIT }] },
      plugins: [guidePage(), viteSingleFile()],
      // the styles as written (Vite's CSS minifier rewrites the inline ones and adds its own variables)
      build: { outDir: out, emptyOutDir: false, cssMinify: false, rollupOptions: { input: join(DOCS, page) } },
    });
    built.push([page, statSync(join(out, page)).size]);
  }
  for (const page of PLAIN) {
    writeFileSync(join(out, page), inlinePlain(readFileSync(join(DOCS, page), "utf-8"), DOCS));
    built.push([page, statSync(join(out, page)).size]);
  }
  let sounds = [];
  if (existsSync(SOUNDS)) {
    sounds = readdirSync(SOUNDS).filter((f) => f.endsWith(".js"));
    mkdirSync(join(out, "sounds"), { recursive: true });
    for (const f of sounds) copyFileSync(join(SOUNDS, f), join(out, "sounds", f));
  }
  return { built, sounds };
}

// The public site (--site, `npm run site`): the guides as built above, made fit for a static host with nothing of the
// app or the repository's folders behind them (publicPage, each HTML file):
// - the app's bar keeps the name, as a link to Start, and loses the app's menu ("/", "/study": the app's server);
// - the Tools menu's Live listener leads to live.html (docs/live.html: what it does, that it runs on your own computer,
//   the setup's link) instead of the app, and study mode is left out; Start's line on it too;
// - a link to a file of the repository beside docs/ (../README.md#setup) goes to that file in the public repository,
//   GuideSite.SITE_REPO; while there is none (SITE_REPO empty) the link is left out and its words kept;
// - the architecture page's links to the app on your own computer (http://localhost:8765) are said in words, "port 8765
//   of your computer": a public page links to no machine;
// - each page its description meta (GuideSite.ABOUT), an icon inside it (no request for /favicon.ico), and a
//   footer line: the repository's link (when there is one), the samples' licence;
// - index.html is Start itself, so that the site's address opens on it; the repository's vercel.json sends start.html on
//   to the site's address, so that Start has one address (the browser keeps the #hash across the redirect). Vercel
//   builds and serves the site from the repository (vercel.json, scripts/vercel_build.sh).
// Checked by scripts/site_check.py (`npm run site` = this, then the check): every local link and anchor resolves,
// nothing loaded from another host, nothing private.
const SITE = new Function(readFileSync(join(DOCS, "guide_site.js"), "utf-8") + "\nreturn GuideSite;")();
const esc = (s) => s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");
export const ICON = `<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M8 2L15 14H1z' fill='%23c4501f'/%3E%3C/svg%3E">`;
export function footer(repo) {
  return `<footer class="site-foot" style="max-width: 48em; margin: 32px auto 0; padding: 14px 16px 28px; border-top: 1px solid var(--line, #ddd); ` +
    `color: var(--muted, #666); font-size: 0.8rem; line-height: 1.5;">Hearsight, guides to learn to write music by ear and by shape. ` +
    (repo ? `<a href="${esc(repo)}">Source and licence: the repository on GitHub</a>. ` : "") + `Instrument samples: Fluid R3 GM soundfont ` +
    `(CC BY 3.0), pre-rendered by gleitz/midi-js-soundfonts.</footer>\n`;
}
export function publicPage(html, page, repo = SITE.SITE_REPO, about = SITE.ABOUT) {
  if (!about[page]) throw new Error(`${page}: no description in GuideSite.ABOUT`);
  const blob = (path) => `${repo}/${path.endsWith("/") ? "tree" : "blob"}/main/${path}`;
  let out = html
    .replace(/<h1><a href="\/">Hearsight<\/a><\/h1><nav>[\s\S]*?<\/nav>/, '<h1><a href="start.html">Hearsight</a></h1>')
    .replace('<a class="gt-app" href="/">Live listener</a><a class="gt-app" href="/study">Study mode</a>', '<a href="live.html">Live listener</a>')
    .replace(/<p class="gt-alone">[\s\S]*?<\/p>/, '<p class="gt-alone">It runs on your own computer, not on this site.</p>')
    .replace('<a href="../README.md#setup">The live listener</a>', '<a href="live.html">The live listener</a>');
  out = repo ? out.replace(/(href|src)="\.\.\/([^"#]*)((?:#[^"]*)?)"/g, (_, attr, path, hash) => `${attr}="${blob(path)}${hash}"`)
    : out.replace(/<a\b[^>]*\bhref="\.\.\/[^"]*"[^>]*>([\s\S]*?)<\/a>/g, "$1");
  out = out.replace(/<a href="http:\/\/localhost:(\d+)">localhost:\d+<\/a>/g, (_, port) => `port ${port} of your computer`);
  if (!/<meta name="description" content=/.test(out)) out = out.replace(/(<title>[^<]*<\/title>)/, (t) => `${t}\n<meta name="description" content="${esc(about[page])}">`);
  if (!/<link rel="icon"/.test(out)) out = out.replace("</head>", () => `${ICON}\n</head>`);
  const end = out.lastIndexOf("</body>");
  return end < 0 ? out : out.slice(0, end) + footer(repo) + out.slice(end);
}
export async function buildSite(out) {
  const done = await buildGuides(out);
  for (const [page] of done.built) writeFileSync(join(out, page), publicPage(readFileSync(join(out, page), "utf-8"), page));
  copyFileSync(join(out, "start.html"), join(out, "index.html"));
  done.built.push(["index.html", statSync(join(out, "index.html")).size]);
  return done;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const i = process.argv.indexOf("--out"), site = process.argv.includes("--site");
  const out = resolve(i > 0 ? process.argv[i + 1] : join(ROOT, "out", site ? "site" : "guides"));
  const { built, sounds } = await (site ? buildSite(out) : buildGuides(out));
  for (const [page, size] of built) console.log(`${join(out, page)}  ${(size / 1024).toFixed(1)} KB`);
  console.log(sounds.length ? `samples beside them: sounds/${sounds.join(", sounds/")}`
    : "no samples beside them (uv run scripts/guide_sounds.py, then build again): the soundfont's site, else the synth");
}
