/* The pages' copy of smplr, for the trial of it as the notes' player (hearsight/webui/sound.js, engine "smplr", off by
default): one file, hearsight/webui/vendor/smplr.min.js, made from the smplr installed by npm (node_modules/smplr, pinned
in package.json), so that the pages need neither npm nor a CDN, as for Lit (scripts/vendor_lit.mjs).

The method. smplr's npm package is one ES module with no imports of its own, but holds every instrument it offers
(drum machines, the Splendid Grand Piano, the Mellotron, SFZ, Soundfont2 reading, a reverb worklet...). The player uses
two of its names, Soundfont (an instrument of the gleitz MIDI.js soundfonts, the files our own player reads) and
CacheStorage (the browser's Cache API under a name we choose); this bundles those two (ENTRY) with rolldown, as
scripts/vendor_lit.mjs does Lit (its `bundle`), into one minified ES module with no imports, its version and licence in
a comment at its top. smplr's npm package ships no licence file: its package.json and README say MIT, and LICENCE
(LICENSE-smplr.txt beside it) is written from those, with the MIT licence's text. The same input gives the same bytes:
scripts/vendor_smplr.test.mjs (Vitest, part of the quick checks' npm check) builds it again and compares.

Limits: only what the trial uses; another of smplr's names wanted later is added to ENTRY. Nothing here decides
whether the pages use smplr: the player imports this copy only for engine "smplr".

Usage (after `npm ci`, from the repository root):
  npm run vendor         writes it (with Lit's copy) into hearsight/webui/vendor/
  node scripts/vendor_smplr.mjs
*/
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { bundle, versionOf, OUT } from "./vendor_lit.mjs";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
export { OUT };
export const BUNDLE = "smplr.min.js", LICENCE = "LICENSE-smplr.txt";
export const NAMES = ["Soundfont", "CacheStorage"];   // what the player imports of it
const ENTRY = `export { ${NAMES.join(", ")} } from "smplr";`;
const meta = () => JSON.parse(readFileSync(join(ROOT, "node_modules", "smplr", "package.json"), "utf8"));

// The bundle's text, built from node_modules/ now
export async function build() {
  const m = meta();
  const head = `/* smplr ${versionOf("smplr")} (${NAMES.join(", ")} only), bundled for the pages by scripts/vendor_smplr.mjs from npm.\n`
    + ` * By ${m.author}, ${m.homepage}. SPDX-License-Identifier: ${m.license} (LICENSE-smplr.txt beside this file). */\n`;
  return head + await bundle(ENTRY);
}

// The licence beside it: the package's own statement (package.json, README: "MIT License") and the MIT licence's text
export function licence() {
  const m = meta();
  return `smplr ${m.version}, ${m.homepage}\n`
    + `The npm package ships no licence file; its package.json gives "license": "${m.license}" and "author": "${m.author}",\n`
    + `and its README ends with "## License" and "MIT License". The MIT licence's text:\n\n`
    + `Copyright (c) ${m.author}\n\n`
    + "Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated\n"
    + "documentation files (the \"Software\"), to deal in the Software without restriction, including without limitation the\n"
    + "rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit\n"
    + "persons to whom the Software is furnished to do so, subject to the following conditions:\n\n"
    + "The above copyright notice and this permission notice shall be included in all copies or substantial portions of the\n"
    + "Software.\n\n"
    + "THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE\n"
    + "WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR\n"
    + "COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR\n"
    + "OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.\n";
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const code = await build();
  mkdirSync(OUT, { recursive: true });
  writeFileSync(join(OUT, BUNDLE), code);
  writeFileSync(join(OUT, LICENCE), licence());
  console.log(`${join(OUT, BUNDLE)}: ${code.length} bytes (smplr ${versionOf("smplr")})`);
}
