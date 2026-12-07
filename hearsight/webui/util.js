/* Small helpers every page's script needs, one copy: the live page (hearsight/webui/index.html), its instrument panel
   (instrument_panel.js, exquis_view.js) and the guides (docs/moves.html, loaded by docs/guide_theory.js).
     Util.esc(text)   the text made safe inside HTML and its quoted attributes (& < > " '); null and undefined give ""
     Util.noteLevel(note, t)   how full a sounding note's pad or key is filled at time t (s), 0 to 1: the live page's
                      and the guides' one rule (FILL: struck nearly full, dimmed towards half while held, faded out
                      over FILL.release after its end); note {seen, off, offSeen, vel}: when the page learnt of its
                      start, its end (null while it sounds), when the page learnt of the end, its velocity
     Util.t(english, vars)   the words in the page's language: the guides' GuideSite.t (docs/guide_site.js, a page of
                      the public site in French, scripts/i18n.mjs) when it is there, else the English with each {name}
                      filled in (the app, Node); the English is written as the call's literal first argument

   Limits: an ES module (no build step), its API the named exports (`import * as Util from "./util.js"`), loaded with
   theory.js and set as the global Util for the scripts not yet modules in the same way (see theory.js). It touches no
   document. Its types are JSDoc comments, checked by TypeScript (tsconfig.json, scripts/npm_test.py). */
/** @type {(s: string, vars?: Record<string, unknown>) => string} */
export const t = (s, vars) => {
  const site = /** @type {any} */ (globalThis).GuideSite;
  if (site && site.t) return site.t(s, vars);
  return vars ? s.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m)) : s;
};
/** @type {Record<string, string>} */
const ENTITIES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
/** @type {(s: unknown) => string} */
export const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ENTITIES[c]);

// Sounding notes fill their pad or key fully (a little less for a soft hit), then dim to half within about a second
// while held, so the latest notes stand out from the ones still sounding; they fade out when they end. The fill only
// ever grows dimmer while a note sounds: no flash. attack: s of the dimming, hold: the level it dims to, release: s of
// the fade after the end
export const FILL = { attack: 0.4, hold: 0.5, release: 0.3 };
/** @type {(n: {vel?: number}) => number} */
export const attackPeak = (n) => 0.9 + 0.1 * Math.min(1, (n.vel || 90) / 110);
/** @type {(n: {seen: number, off: number | null, offSeen?: number | null, vel?: number}, t: number) => number} */
export function noteLevel(n, t) {
  const peak = attackPeak(n);
  const at = (/** @type {number} */ u) => FILL.hold + (peak - FILL.hold) * Math.exp(-Math.max(0, u - n.seen) / FILL.attack);
  if (n.off === null || n.off > t) return at(t);
  const end = Math.max(n.off, n.offSeen ?? n.seen);   // fade from when the page learnt of the end
  return t < end + FILL.release ? at(end) * (1 - (t - end) / FILL.release) : 0;
}
