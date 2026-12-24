// A page of the guides opened in happy-dom, for the Vitest tests of the pages (scripts/sketch_sections.test.mjs,
// jazz_page.test.mjs): its own scripts run on its own markup with docs/theory_pages.js, with stand-ins for the shared
// sound (GuideSound: the notes of each strike kept) and the on-screen Exquis (GuideExquis: the chords shown kept).
// openPage(file, {search, scripts}): the page at that address; {struck, shown}, filled as it plays. `scripts`: the
// page's other scripts of docs/, before its own.
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import * as Theory from "../hearsight/webui/theory.js";
import * as Util from "../hearsight/webui/util.js";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const read = (f) => readFileSync(join(ROOT, "docs", f), "utf-8");
const SITE = new Function(read("guide_site.js") + "\nreturn GuideSite;")();
const pages = new Map();
function prepared(file, scripts) {
  if (!pages.has(file)) {
    const text = read(file), body = text.slice(text.indexOf("<body"), text.indexOf("</body>"));
    const own = [...body.matchAll(/<script(?: id="[^"]*")?>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
    // one function for all of them, as a page's classic scripts share their names
    pages.set(file, { markup: body.slice(body.indexOf(">") + 1).replace(/<script(?![^>]*json)[\s\S]*?<\/script>/g, ""),
      run: new Function([read("theory_pages.js"), ...scripts.map(read), ...own].join("\n")) });
  }
  return pages.get(file);
}

export function openPage(file, { search = "", scripts = [] } = {}) {
  const { markup, run } = prepared(file, scripts), heard = { struck: [], shown: [] };
  window.happyDOM.setURL(`http://localhost/${file}${search}`);
  document.body.innerHTML = markup;
  globalThis.Theory = Theory;
  globalThis.Util = Util;
  globalThis.GuideSound = { strike: (notes) => { heard.struck.push(notes); return notes.map(() => 0); }, stop() {}, controls() {} };
  globalThis.GuideExquis = { show: (chord) => { if (chord) heard.shown.push(chord.name); }, onDeviceKey() {}, baseFor: (tonic) => 36 + tonic };
  globalThis.GuideTheory = { run: (f) => f() };
  globalThis.GuideSite = SITE;
  run();
  return heard;
}
