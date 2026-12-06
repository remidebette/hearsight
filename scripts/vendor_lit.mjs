/* The pages' copy of Lit: one file, hearsight/webui/vendor/lit-core.min.js, made from the Lit installed by npm
(node_modules/lit, pinned in package.json), so that the pages need neither npm nor a CDN: users of the app may have no
Node, and the app works offline. The pages find it through an import map that maps the bare name "lit" to it
(hearsight/webui/index.html, and the guides through docs/guide_theory.js); the Node tests and Vitest import "lit" from
node_modules/ instead, which is the same code.

The method. Lit's npm package ships modules, not the single-file bundles of its CDN, so this bundles the package's
main entry ("lit": LitElement, html, svg, css, render, nothing, noChange, unsafeCSS, ...) with rolldown (pinned in
package.json), for browsers ("browser" and "import" exports, the production build), into one minified ES module with
no imports, the licence notice and the versions of Lit's four packages in a comment at its top. Lit's licence
(BSD-3-Clause, node_modules/lit/LICENSE) is copied beside it as LICENSE-lit.txt. The same input gives the same bytes:
scripts/vendor_lit.test.mjs (Vitest, part of the quick checks' npm check) builds it again and compares, so a Lit
updated in package.json without a refresh fails there.

Limits: Lit's core only (no directives beyond what "lit" exports): a directive wanted later is added to ENTRY.

Usage (after `npm ci`, from the repository root):
  npm run vendor         writes hearsight/webui/vendor/lit-core.min.js and LICENSE-lit.txt
*/
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { rolldown } from "rolldown";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
export const OUT = join(ROOT, "hearsight", "webui", "vendor");
export const BUNDLE = "lit-core.min.js", LICENCE = "LICENSE-lit.txt";
const PACKAGES = ["lit", "lit-html", "lit-element", "@lit/reactive-element"];
const ENTRY = "\0vendor-entry";   // a module of our own: what the bundle exports

export const versionOf = (name) => JSON.parse(readFileSync(join(ROOT, "node_modules", name, "package.json"), "utf8")).version;

// One minified ES module with no imports, for browsers, from a module of our own whose text is `entry` (what it
// exports of node_modules/); scripts/vendor_smplr.mjs makes its copy with it too
export async function bundle(entry) {
  const made = await rolldown({
    input: ENTRY,
    platform: "browser",
    logLevel: "silent",
    plugins: [{ name: "entry", resolveId: (id) => (id === ENTRY ? id : null), load: (id) => (id === ENTRY ? entry : null) }],
  });
  const { output } = await made.generate({ format: "es", minify: true, comments: false });
  await made.close();
  return output[0].code;
}

// The bundle's text, built from node_modules/ now
export async function build() {
  const head = `/* Lit, bundled for the pages by scripts/vendor_lit.mjs from npm: ${PACKAGES.map((p) => `${p} ${versionOf(p)}`).join(", ")}.\n`
    + " * Copyright 2017 Google LLC. SPDX-License-Identifier: BSD-3-Clause (LICENSE-lit.txt beside this file). */\n";
  return head + await bundle('export * from "lit";');
}
export const licence = () => readFileSync(join(ROOT, "node_modules", "lit", "LICENSE"), "utf8");

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const code = await build();
  mkdirSync(OUT, { recursive: true });
  writeFileSync(join(OUT, BUNDLE), code);
  writeFileSync(join(OUT, LICENCE), licence());
  console.log(`${join(OUT, BUNDLE)}: ${code.length} bytes (${PACKAGES.map((p) => `${p} ${versionOf(p)}`).join(", ")})`);
}
