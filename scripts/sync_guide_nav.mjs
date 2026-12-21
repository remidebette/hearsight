// Single-source generator for the shared <div class="guide-top"> header across docs/*.html.
// Reads GuideSite (JOURNEY, SKETCH, GAME, DOCS, TOOLS, INTERNALS) from docs/guide_site.js so
// navigation changes happen in one place instead of hand-editing 17 HTML files.
//
// Usage:
//   node scripts/sync_guide_nav.mjs           # rewrite <div class="guide-top">...</div> in every guide HTML
//   node scripts/sync_guide_nav.mjs --check   # exit 1 if any page differs from GuideSite
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const DOCS = join(ROOT, "docs");
const G = new Function(readFileSync(join(DOCS, "guide_site.js"), "utf-8") + "\nreturn GuideSite;")();
const esc = (s) => s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");
const titleOf = ([, name, term]) => name + (term ? ": " + term : "");

export function renderGuideTop(page) {
  const cur = (p) => (page === p ? ' aria-current="page"' : "");
  const tab = (item) => `<a href="${item[0]}"${cur(item[0])} title="${esc(titleOf(item))}">${esc(item[3])}</a>`;
  const docsMenu = G.DOCS.map(tab).join("");
  const tools = G.TOOLS.map(([p, label]) => `<a href="${p}"${cur(p)}>${esc(label)}</a>`).join("");
  const internals = G.INTERNALS.map(([p, label]) => `<a class="gt-intern" href="${p}"${cur(p)}>${esc(label)}</a>`).join("");
  return [
    '<div class="guide-top">',
    '<header class="appbar"><h1><a href="/">Hearsight</a></h1><nav><a href="/study">Study mode</a><a href="/docs/start.html" aria-current="page">Guides</a></nav><span class="spacer"></span><button type="button" class="quiet" id="theme-btn" title="Switch light / dark">◐</button></header>',
    `<div class="guide-row"><nav class="guides" aria-label="Guides">${tab(G.SKETCH)}${tab(G.GAME)}<details class="guide-docs"><summary>Docs</summary><div class="gt-menu">${docsMenu}</div></details></nav>` +
      `<details class="guide-tools"><summary>Tools</summary><div class="gt-menu"><a class="gt-app" href="/">Live listener</a><a class="gt-app" href="/study">Study mode</a><p class="gt-alone">The live listener and study mode need the program on a computer: <a href="../README.md#setup">how to install it</a>.</p><hr>${tools}<hr>${internals}</div></details></div>`,
    "</div>",
  ].join("\n");
}

const BLOCK = /<div class="guide-top">\r?\n[\s\S]*?\r?\n<\/div>/;
const check = process.argv.includes("--check");
let changed = 0;
for (const name of readdirSync(DOCS).filter((f) => f.endsWith(".html")).sort()) {
  const path = join(DOCS, name);
  const src = readFileSync(path, "utf-8");
  const m = BLOCK.exec(src);
  if (!m) continue;
  const want = renderGuideTop(name);
  const norm = (s) => s.replace(/\r\n/g, "\n");
  if (norm(m[0]) !== want) {
    changed++;
    if (check) {
      console.error(`out of sync: docs/${name}`);
    } else {
      const eol = src.includes("\r\n") ? "\r\n" : "\n";
      writeFileSync(path, src.replace(BLOCK, want.replace(/\n/g, eol)), "utf-8");
      console.log(`synced docs/${name}`);
    }
  }
}
if (check) {
  if (changed) process.exit(1);
  console.log("all guide headers match docs/guide_site.js");
} else if (!changed) {
  console.log("all guide headers already match docs/guide_site.js");
}
