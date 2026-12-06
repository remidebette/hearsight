/* The guides' music theory: the live page's one copy of it, hearsight/webui/theory.js (Theory: note names, numerals,
   triads and flips, the loop rule, the modes, the keys, the pad layouts), its small helpers, util.js (Util.esc), and the
   notes' player, sound.js (SoundPlayer, for docs/guide_sound.js), loaded for the theory guide's pages
   (docs/start.html and the other tabs of the journey) and docs/layouts.html before their figures are drawn.

   The method. The three files are ES modules, imported here (a dynamic import, which a classic script may use) from
   where the repository keeps them, ../hearsight/webui/ (the app serves the guides at /docs/ and the files beside
   them; scripts/guides.py does too), else from beside the page (a published copy of a guide carries them, SHARED,
   next to it), as docs/guide_exquis.js looks for the panel's. The pages' own scripts and the guides' sound are not
   modules: they read them as the globals Theory, Util and SoundPlayer (GLOBALS: a module, or one of its exports), set
   here once the three have loaded. A page's script that uses them runs inside GuideTheory.run, once they have loaded;
   guide_exquis.js waits for them too before it builds the on-screen Exquis, whose view reads them.
   - GuideTheory.ready: a promise, true once Theory, Util and SoundPlayer are set, false when neither place has them or the page
     was opened from disk.
   - GuideTheory.run(fn): calls fn once they are there; when they cannot be had, the page's figures stay as written
     in the HTML and the console says why.
   - A page opened from disk (file://) loads no module (browsers fetch modules with CORS, which a file has not): no
     import is tried, and a line under the guides' row (DISK, .guide-disk in docs/guide.css) says to open the guide
     through the app or scripts/guides.py.
   - The import map. The shared modules written with Lit import it by its bare name, "lit", which the page's import
     map turns into the local copy beside them (VENDOR: hearsight/webui/vendor/lit-core.min.js, scripts/vendor_lit.mjs;
     no CDN). The map is written here, at once when this script is read (an import map counts only before the page's
     first module), for both places at a time: one scope per place of PLACES, so a module loaded from
     ../hearsight/webui/ finds Lit there and one beside a published page finds it beside the page (importMap).
   - A single-file build of a guide (scripts/build_guides.mjs, `npm run guides`) carries the three modules, the panel
     and Lit in itself, as one module of its own (docs/guide_modules.js) that hands them to GuideTheory.provide; its
     <html> is marked data-guide-bundle. Such a page imports nothing and writes no import map, and works opened from
     disk: ready is true once provide has been called (the bundled module runs before DOMContentLoaded), false if
     it has not by then.

   Limits: a classic script read in <head>, before guide_sound.js and guide_exquis.js, so that GuideTheory is there
   for the pages' inline scripts and the import map comes before any module; loadable in Node, where it imports nothing
   without a document (ready is whether Theory and Util are globals already, as a test defines them). */
var GuideTheory = (function () {
  "use strict";
  const PLACES = ["../hearsight/webui/", ""];   // where the shared files are looked for, in this order
  const SHARED = ["util.js", "theory.js", "sound.js"];
  const VENDOR = ["vendor/lit-core.min.js"];   // Lit, the import map's "lit" in each place (a published copy carries it)
  // The global each module is set as, for the scripts that are not modules: the module, or the export named second
  const GLOBALS = [["Util"], ["Theory"], ["SoundPlayer", "SoundPlayer"]];
  const DISK = "This guide is opened from disk, where browsers run none of its scripts' modules: its figures, sounds " +
    "and on-screen Exquis need it served. Open it through the app (Theory in its menu) or with `uv run scripts/guides.py`.";
  const have = () => typeof Theory === "object" && typeof Util === "object";
  const browser = typeof document !== "undefined" && typeof window !== "undefined";
  const bundled = browser && document.documentElement.hasAttribute("data-guide-bundle");
  const fromDisk = browser && !bundled && typeof location !== "undefined" && location.protocol === "file:";
  let provided = (ok) => {};   // a single-file build's: ready's answer once its module has handed the three

  // The line saying so, at the end of the guides' top block (or first in the body), once the body is there
  function sayDisk() {
    const show = () => {
      const p = document.createElement("p");
      p.className = "guide-disk";
      p.setAttribute("role", "note");
      p.textContent = DISK;
      const top = document.querySelector(".guide-top");
      if (top) top.append(p);
      else document.body.prepend(p);
    };
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", show);
    else show();
  }
  // The page's import map: "lit" in each place's scope, the place's own copy (the longest scope that holds a module's
  // address wins, so the page's folder, "", counts only for modules beside the page)
  function importMap() {
    const scopes = {};
    for (const at of PLACES) scopes[new URL(at || "./", document.baseURI).href] ={ lit: new URL(at + VENDOR[0], document.baseURI).href };
    const map = document.createElement("script");
    map.type = "importmap";
    map.textContent = JSON.stringify({ scopes });
    document.head.append(map);
    return map;
  }
  // The single-file build's module hands the three modules here, in the order of SHARED
  function provide(modules) {
    modules.forEach((m, i) => { const [name, pick] = GLOBALS[i]; /** @type {any} */ (globalThis)[name] = pick ? m[pick] : m; });
    provided(have());
  }
  async function load() {
    if (bundled) {
      return new Promise((done) => {
        provided = done;
        document.addEventListener("DOMContentLoaded", () => done(false));   // after provide, when the module has run
      });
    }
    if (fromDisk) {
      sayDisk();
      return false;
    }
    for (const at of PLACES) {
      try {
        const modules = await Promise.all(SHARED.map((file) => import(new URL(at + file, document.baseURI).href)));
        provide(modules);
        if (have()) return true;
      } catch (e) { /* the next place */ }
    }
    return false;
  }
  if (browser && !fromDisk && !bundled) importMap();
  const ready = browser ? load() : Promise.resolve(have());
  function run(fn) {
    return ready.then((ok) => {
      if (ok) fn();
      else if (fromDisk) console.error("The guide's figures need it served, not opened from disk: " + DISK);
      else if (bundled) console.error("The guide's own modules did not run (a browser without ES modules?)");
      else console.error("The guide's figures need hearsight/webui/theory.js, util.js and sound.js (" + PLACES.join(" or ") + "), not found");
    });
  }

  return { PLACES, SHARED, VENDOR, GLOBALS, DISK, ready, run, provide };
})();
if (typeof module !== "undefined") module.exports = GuideTheory;
