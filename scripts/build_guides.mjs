// The guides (the journey's pages docs/start.html, notes.html, chords.html, loops.html, keys.html, moves.html,
// change.html, shapes.html, otherkeys.html, blues.html, jazz.html, chains.html, then the sketchpad sketch.html, the harmony trees tree.html and layouts.html) built as one standalone HTML file each, for
// publishing or reading opened from disk: their stylesheets (hearsight/webui/tokens.css, docs/guide.css, the theory
// pages' theory_pages.css), their classic scripts (guide_site.js, guide_theory.js, guide_sound.js, guide_exquis.js,
// the theory pages' theory_pages.js) and their modules (the music theory, util.js, the notes' player, the instrument
// panel and Lit) inside the file. The page of proofs (docs/proofs.html: text, tables and its own inline script, no
// module) and the old first page theory.html (now a page that sends its addresses on) are copied beside them with their
// stylesheets and docs/guide_site.js inside, so that the guides' links to them, and old links, work from disk too.
//
// The method. Vite/Rolldown bundles docs/guide_modules.js once (with what it imports, "lit" being the pages' own
// copy hearsight/webui/vendor/lit-core.min.js), and every page receives that same bundle inlined beside its stylesheets
// and classic scripts. Before inserting, inlinePlain puts each linked stylesheet and classic script in its place as inline
// text (Vite bundles modules only, and the cascade's order and the pages' inline scripts need them where they were),
// marks <html> with data-guide-bundle (docs/guide_theory.js then imports nothing and waits for provide). Nothing is
// fetched by the built page but the samples.
//
// The samples stay beside the file: sounds/<name>.js (scripts/guide_sounds.py, about 1.2 to 1.5 MB each, 4.2 MB the
// three), as for a served guide, a classic script a page opened from disk may load. Inlined, each guide would carry
// all three, read on opening even when nothing is played. When out/guide_sounds/ holds them (guide_sounds.py's
// default), they are copied to sounds/ beside the built guides; without them the guides fetch the soundfont's site,
// else are silent and say so.
//
// Limits: the smplr trial (?sound-engine=smplr) imports smplr's copy from beside the page, not carried: they
// are silent there. The guides' links to the app (its menu, the live listener and study mode in the Tools menu) lead nowhere
// from disk, as on any copy outside the app: docs/guide.css hides them there and shows the line that says they need the
// program, its link to the README (../README.md#setup, beside a copy of the repository only).
//
// Usage:
//   npm run guides                                  # out/guides/start.html ... chains.html, sketch.html, tree.html, layouts.html, proofs.html,
//                                                   # theory.html, architecture.html, scoring.html, live.html (+ sounds/)
//   npm run site                                    # the public site, out/site/ (--site: publicPage below, index.html),
//                                                   # then scripts/site_check.py on it
//   node scripts/build_guides.mjs --out DIR         # elsewhere
//   uv run scripts/guide_sounds.py                  # first, for the samples beside them (out/guide_sounds/)
import { build } from "vite";
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { ICONS, iconPng } from "./app_icons.mjs";
import { LANGS, dictionary, translatePage, translateText } from "./i18n.mjs";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const DOCS = join(ROOT, "docs");
export const PAGES = ["start.html", "notes.html", "chords.html", "loops.html", "keys.html", "moves.html", "change.html", "tonnetz.html", "shapes.html",
  "otherkeys.html", "blues.html", "jazz.html", "chains.html", "sketch.html", "tree.html", "scales.html", "layouts.html"];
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

let modulesBundle;
async function bundleModules() {
  if (!modulesBundle) {
    modulesBundle = (async () => {
      const res = await build({
        configFile: false,
        root: DOCS,
        publicDir: false,
        logLevel: "warn",
        cacheDir: join(ROOT, "out", "vite"),
        resolve: { alias: [{ find: /^lit$/, replacement: LIT }] },
        build: {
          write: false,
          minify: true,
          lib: { entry: join(DOCS, ENTRY), formats: ["es"], fileName: () => "guide_modules" },
          rollupOptions: { output: { codeSplitting: false } },
        },
      });
      const first = Array.isArray(res) ? res[0] : res;
      const chunk = first.output.find((o) => o.type === "chunk");
      return chunk.code;
    })();
  }
  return modulesBundle;
}

export async function buildGuides(out, lang = null) {
  mkdirSync(out, { recursive: true });
  const moduleJs = (await bundleModules()).replace(/<\/script/gi, "<\\/script");
  const scriptTag = `<script type="module">\n${moduleJs}\n</script>\n`;
  const built = [];
  for (const page of PAGES) {
    const raw = readFileSync(join(DOCS, page), "utf-8");
    const html = lang ? translatePage(raw, lang, page).html : raw;
    const bundled = inlinePlain(html, DOCS)
      .replace(/<html([^>]*)>/, (_, attrs) => `<html${attrs} data-guide-bundle>`)
      .replace("</head>", () => `${scriptTag}</head>`);
    writeFileSync(join(out, page), bundled);
    built.push([page, statSync(join(out, page)).size]);
  }
  for (const page of PLAIN) {
    const html = readFileSync(join(DOCS, page), "utf-8");
    writeFileSync(join(out, page), inlinePlain(lang ? translatePage(html, lang, page).html : html, DOCS));
    built.push([page, statSync(join(out, page)).size]);
  }
  if (lang) return { built, sounds: [] };   // the samples once, at the site's root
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
// t: the words in the page's language (GuideSite.t's way: the English when there is no translation); each English
// string is written as the literal first argument of a call to t, so that scripts/i18n.mjs finds it
const same = (s, vars) => (vars ? s.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : s);
export function footer(repo, t = same) {
  return `<footer class="site-foot" style="max-width: 48em; margin: 32px auto 0; padding: 14px 16px 28px; border-top: 1px solid var(--line, #ddd); ` +
    `color: var(--muted, #666); font-size: 0.8rem; line-height: 1.5;">${t("Hearsight, guides to learn to write music by ear and by shape.")} ` +
    (repo ? `<a href="${esc(repo)}">${t("Source and licence: the repository on GitHub")}</a>. ` : "") +
    `${t("Instrument samples: Fluid R3 GM soundfont (CC BY 3.0), pre-rendered by gleitz/midi-js-soundfonts.")}</footer>\n`;
}
// The switch between the site's languages, in the app's bar before the light / dark button: a link to the same page in
// each other language (a translated page lives in <lang>/), the choice kept (localStorage hearsight.lang). Each page
// also names its versions in <head> (hreflang), and an English page goes on to the language kept, or at the first
// visit to the browser's own when the site has it
const LANG_KEY = "hearsight.lang";
export function langLinks(page, lang = "en") {
  const at = (l) => (l === "en" ? (lang === "en" ? "" : "../") : (lang === "en" ? `${l}/` : `../${l}/`)) + (page === "start.html" ? "" : page);
  const all = ["en", ...Object.keys(LANGS)];
  const name = { en: "English", ...LANGS };
  const bar = all.filter((l) => l !== lang).map((l) =>
    `<a class="lang-switch" href="${at(l) || "./"}" hreflang="${l}" lang="${l}" title="${name[l]}" ` +
    `onclick="try{localStorage.setItem('${LANG_KEY}','${l}')}catch(e){}if(location.hash)this.href=this.getAttribute('href').split('#')[0]+location.hash">${l.toUpperCase()}</a>`).join("");
  const head = all.map((l) => `<link rel="alternate" hreflang="${l}" href="${at(l) || "./"}">`).join("\n");
  const go = lang !== "en" ? "" : `<script>try{(function(){var k=localStorage.getItem("${LANG_KEY}"),` +
    `w=k||((navigator.languages&&navigator.languages[0])||navigator.language||"").slice(0,2).toLowerCase(),` +
    `at=${JSON.stringify(Object.fromEntries(Object.keys(LANGS).map((l) => [l, at(l)])))};` +
    `if(at[w]!==undefined){if(!k)localStorage.setItem("${LANG_KEY}",w);location.replace(at[w]+location.hash);}})()}catch(e){}</script>`;
  return { bar, head: head + (go ? "\n" + go : "") };
}
export function publicPage(html, page, repo = SITE.SITE_REPO, about = SITE.ABOUT, lang = "en") {
  if (!about[page]) throw new Error(`${page}: no description in GuideSite.ABOUT`);
  const js = lang === "en" ? {} : dictionary(lang, page).js;
  const t = (s, vars) => same(Object.prototype.hasOwnProperty.call(js, s) ? js[s] : s, vars);
  const blob = (path) => `${repo}/${path.endsWith("/") ? "tree" : "blob"}/main/${path}`;
  let out = html
    .replace(/<h1><a href="\/">Hearsight<\/a><\/h1><nav>[\s\S]*?<\/nav>/, '<h1><a href="start.html">Hearsight</a></h1>')
    .replace(/<a class="gt-app" href="\/">([^<]*)<\/a><a class="gt-app" href="\/study">[^<]*<\/a>/, (m, words) => `<a href="live.html">${words}</a>`)
    .replace(/<p class="gt-alone">[\s\S]*?<\/p>/, () => `<p class="gt-alone">${t("It runs on your own computer, not on this site.")}</p>`)
    .replace(/<a href="\.\.\/README\.md#setup">([^<]*)<\/a>/, (m, words) => (/live listener|écoute/i.test(words) ? `<a href="live.html">${words}</a>` : m));
  out = repo ? out.replace(/(href|src)="\.\.\/([^"#]*)((?:#[^"]*)?)"/g, (_, attr, path, hash) => `${attr}="${blob(path)}${hash}"`)
    : out.replace(/<a\b[^>]*\bhref="\.\.\/[^"]*"[^>]*>([\s\S]*?)<\/a>/g, "$1");
  out = out.replace(/<a href="http:\/\/localhost:(\d+)">localhost:\d+<\/a>/g, (_, port) => t("port {port} of your computer", { port }));
  if (!/<meta name="description" content=/.test(out)) out = out.replace(/(<title>[^<]*<\/title>)/, (m) => `${m}\n<meta name="description" content="${esc(t(about[page]))}">`);
  if (!/<link rel="icon"/.test(out)) out = out.replace("</head>", () => `${ICON}\n</head>`);
  out = out.replace("</head>", () => `${appHead(lang === "en" ? "" : "../")}\n</head>`);
  const links = langLinks(page, lang);
  out = out.replace("</head>", () => `${links.head}\n</head>`)
    .replace(/(<span class="spacer"><\/span>)/, (m) => `${m}${links.bar}`);
  const end = out.lastIndexOf("</body>");
  return end < 0 ? out : out.slice(0, end) + footer(repo, t) + out.slice(end);
}
// The site as an app that can be installed (a PWA) and played offline: a manifest per language (the English one at the
// root, each other language's in its folder: its words, the same icons, drawn by scripts/app_icons.mjs), opening on the Tonnetz game, and
// one service worker for the whole site, sw.js at the root. The worker keeps the game, Start (the site's address) and the samples from the
// install on; every other page once it has been opened. A page asked for is fetched first, so the newest one is shown
// when online, and the kept copy otherwise; a sample or an icon is read from what is kept. Its cache is named by a
// hash of the whole site, so that a new build replaces the old copies. Every page links its manifest and registers
// the worker (where the page is a secure context: HTTPS, or this computer to try it); prefix: the way from the page's folder to the site's root.
const APP_START = "tonnetz.html", APP_BG = "#0e0f13";
export function appHead(prefix) {
  const scope = prefix || "./";
  // with the page's cookies: a Vercel preview behind its sign-in answers a manifest fetched without them with 401,
  // and the browser then offers no install
  return `<link rel="manifest" href="manifest.webmanifest" crossorigin="use-credentials">\n` +
    `<link rel="apple-touch-icon" href="${prefix}icons/apple-touch-icon.png">\n` +
    // Vercel Web Analytics (no cookies); the script only exists on Vercel's servers, elsewhere it fails quietly
    `<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)}</script>\n` +
    `<script defer src="${prefix}_vercel/insights/script.js"></script>\n` +
    `<script>if("serviceWorker"in navigator&&window.isSecureContext)` +
    `addEventListener("load",function(){navigator.serviceWorker.register("${prefix}sw.js",{scope:"${scope}"}).catch(function(){})})</script>`;
}
export function manifest(lang, words = (s) => s) {
  const up = lang === "en" ? "" : "../";
  return JSON.stringify({
    id: (lang === "en" ? "" : `${lang}/`) + APP_START, name: "Hearsight", short_name: "Hearsight",
    description: words(SITE.ABOUT[APP_START]), lang, dir: "ltr",
    start_url: APP_START, scope: up || "./", display: "standalone", orientation: "any",
    background_color: APP_BG, theme_color: APP_BG,
    icons: [
      { src: `${up}icons/icon-192.png`, sizes: "192x192", type: "image/png" },
      { src: `${up}icons/icon-512.png`, sizes: "512x512", type: "image/png" },
      { src: `${up}icons/maskable-512.png`, sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
  }, null, 2) + "\n";
}
export function serviceWorker(version, keep) {
  return `// Hearsight's service worker (scripts/build_guides.mjs, appHead): written by the build, not by hand
const CACHE = "hearsight-${version}";
const KEEP = ${JSON.stringify(keep)};
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => Promise.all(KEEP.map((u) => c.add(u).catch(() => null)))).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith("hearsight-") && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const r = e.request;
  if (r.method !== "GET" || new URL(r.url).origin !== location.origin) return;
  const keep = (res) => { if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(r, copy)); } return res; };
  if (/\\/(sounds|icons)\\//.test(new URL(r.url).pathname)) {
    // a sample, an icon (never changed in place): the kept copy, else fetched and kept
    e.respondWith(caches.match(r).then((m) => m || fetch(r).then(keep)));
    return;
  }
  // a page, its style and scripts: the newest when online (kept for later), else the kept copy, so a new
  // version shows on the first visit after it is published
  e.respondWith(fetch(r).then(keep).catch(() => caches.match(r, { ignoreSearch: true })
    .then((m) => m || (r.mode === "navigate" ? caches.match("${APP_START}") : Response.error()))));
});
`;
}
function writeApp(out) {
  mkdirSync(join(out, "icons"), { recursive: true });
  for (const [file, size, pad] of ICONS) writeFileSync(join(out, "icons", file), iconPng(size, pad));
  writeFileSync(join(out, "manifest.webmanifest"), manifest("en"));
  for (const lang of Object.keys(LANGS)) {
    const d = dictionary(lang, APP_START), words = (s) => d.js[s] ?? d.text.get(s) ?? s;
    writeFileSync(join(out, lang, "manifest.webmanifest"), manifest(lang, words));
  }
  const all = [];
  const walk = (dir) => { for (const f of readdirSync(dir)) { const p = join(dir, f); if (statSync(p).isDirectory()) walk(p); else all.push(p); } };
  walk(out);
  const hash = createHash("sha256");
  for (const p of all.filter((p) => !p.endsWith("sw.js")).sort()) hash.update(relative(out, p)).update(readFileSync(p));
  const sounds = existsSync(join(out, "sounds")) ? readdirSync(join(out, "sounds")).map((f) => `sounds/${f}`) : [];
  const keep = ["./", APP_START, ...Object.keys(LANGS).flatMap((l) => [`${l}/`, `${l}/${APP_START}`]), ...sounds,
    "icons/icon-192.png"];
  writeFileSync(join(out, "sw.js"), serviceWorker(hash.digest("hex").slice(0, 12), keep));
}
// Each other language (scripts/i18n.mjs's LANGS) in its folder, <lang>/, the same pages translated as far as their
// catalogues go, their own index.html, the samples shared at the root
export async function buildSite(out) {
  const done = await buildGuides(out);
  for (const [page] of done.built) writeFileSync(join(out, page), publicPage(readFileSync(join(out, page), "utf-8"), page));
  copyFileSync(join(out, "start.html"), join(out, "index.html"));
  done.built.push(["index.html", statSync(join(out, "index.html")).size]);
  for (const lang of Object.keys(LANGS)) {
    const dir = join(out, lang);
    const more = await buildGuides(dir, lang);
    for (const [page] of more.built) {
      writeFileSync(join(dir, page), translateText(publicPage(readFileSync(join(dir, page), "utf-8"), page, SITE.SITE_REPO, SITE.ABOUT, lang), lang, page).html);
      done.built.push([`${lang}/${page}`, statSync(join(dir, page)).size]);
    }
    copyFileSync(join(dir, "start.html"), join(dir, "index.html"));
    done.built.push([`${lang}/index.html`, statSync(join(dir, "index.html")).size]);
  }
  writeApp(out);
  return done;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const i = process.argv.indexOf("--out"), site = process.argv.includes("--site");
  const out = resolve(i > 0 ? process.argv[i + 1] : join(ROOT, "out", site ? "site" : "guides"));
  const { built, sounds } = await (site ? buildSite(out) : buildGuides(out));
  for (const [page, size] of built) console.log(`${join(out, page)}  ${(size / 1024).toFixed(1)} KB`);
  console.log(sounds.length ? `samples beside them: sounds/${sounds.join(", sounds/")}`
    : "no samples beside them (uv run scripts/guide_sounds.py, then build again): the soundfont's site, else no sound");
}
