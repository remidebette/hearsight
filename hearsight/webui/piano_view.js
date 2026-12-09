/* <piano-view>: the on-screen piano, the instrument panel's second view (instrument_panel.js, VIEWS), for a reader who
plays a piano rather than an Exquis. It shows what the Exquis view shows, on a piano's keys: the key's scale and tonic,
the chord as borders on its keys in every octave (thick on the root), a chord pointed at dashed, the notes sounding
filled (one after another in an arpeggio, as the page hands them), the legend and its own settings.

The method. A Lit element, as <exquis-view> (exquis_view.js): the markup and the look in its shadow root, properties
in, events out. The keys and what each shows are piano_keys.js's (plain data, tested in Node); this file turns them
into SVG. The keyboard stays put while chords change: only the borders and fills move (the guides' fixed-grid rule);
its range changes only by its settings (the C it starts on and the number of octaves), kept in the store.

  The view contract (instrument_panel.js): properties key ({tonic, scale, altered, added, leans, names, label}), chord,
  pointed ({name, root, pcs} or null), held ({levels, hands, byHand}), hands; draw(), reset(); store and settings
  before it is connected; slots caption and below-bar, not bar and settings: the host's keyboard switches and
  chooser are the Exquis's, so they stay out of sight on the piano (the link keeps its state); parts title, pads (the SVG, so a page sizes it
  as the pads), bar, legend, gear, settings. It has no followDevice, setBase, showBaseInfo or padNotes of its own
  beyond harmless ones (a page that places the Exquis's pad 0 calls them whichever view is shown): setBase and
  showBaseInfo do nothing, padNotes gives none.
  The bar under the keys: the keys an octave lower or higher (pianoFrom, the same as the settings' From).
  Store keys: pianoFrom (MIDI of the C at the left, default C3) and pianoOctaves (default 3), pianoLabels
  ("scale": names on the scale's keys, "names": on every key, "degrees", "none").
  Events: shape-change ({wide}: always wide, a piano is wider than tall), settings-change ({settings, place: false}).

Limits: a piano has 12 notes to the octave (piano_keys.js). One document, as the Exquis view. */
import { LitElement, html, css } from "lit";
import { pianoKeys, keyLooks, beyond, RANGE } from "./piano_keys.js";
import { SHARPS, degree, noteName, addedWords } from "./theory.js";
import { esc, t } from "./util.js";

const memoryStore = () => { const kept = new Map(); return { get: (k, d) => (kept.has(k) ? kept.get(k) : d), set: (k, v) => { kept.set(k, v); } }; };
// The drawing's units: a white key is W wide and H tall, a black key BH tall; room for the arrows at both ends
const W = 24, H = 120, BH = 74, ARROW = 14;

const STYLES = css`
:host { display: flex; flex-direction: column; align-items: center; }
:host([hidden]) { display: none; }
h2 { align-self: flex-start; font-size: 12px; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); margin: 0 0 10px; font-weight: 600; }
button { font: inherit; color: var(--ink); background: var(--scale); border: 1px solid var(--line); border-radius: 8px; padding: 4px 10px; cursor: pointer; }
select { font: inherit; color: var(--ink); background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 2px 6px; max-width: 100%; }
.piano-keys { width: 100%; height: auto; }
/* White keys: the plain colour of the pads outside the scale, the scale's tint, an altered note's line, an added
   note's dashed edge; black keys darker, the scale's tint mixed in */
.k { stroke: var(--line); stroke-width: 1.2; }
.k.white { fill: var(--key-white); stroke: var(--key-black); stroke-opacity: .35; }
.k.white.scale, .k.white.altered { fill: var(--key-scale); }
.k.black { fill: var(--key-black); stroke: var(--key-black); }
.k.black.scale, .k.black.altered { fill: var(--key-scale-black); }
.alt-line { fill: none; stroke: var(--pad-altered); stroke-width: 2.2; pointer-events: none; }
.k.added { stroke: var(--pad-altered); stroke-dasharray: 3 2; stroke-width: 1.6; stroke-opacity: 1; }
/* The chord: a border on its keys (thick on the root, whose key is tinted), dotted outside the scale */
.ring { fill: none; stroke: var(--chord); stroke-width: 2; pointer-events: none; }
.ring.root { stroke-width: 4; }
.ring.outside { stroke-dasharray: 1.5 3; stroke-linecap: round; stroke-width: 2.4; }
.ring.outside.root { stroke-width: 4; stroke-dasharray: 2 4; }
.ring.pointed { stroke: var(--hover); stroke-dasharray: 7 3; }
.ring.faint { opacity: .4; }
.k.white.root { fill: var(--key-root); }
.k.white.root.pointed { fill: var(--hover-soft); }
/* The notes sounding fill their key; hatched outside the scale; by hand in the hands' colours */
.fill { fill: var(--held); fill-opacity: var(--fill-max); pointer-events: none; }
.fill.L { fill: var(--left); } .fill.R { fill: var(--right); }
.fill.off { fill: url(#pk-off); }
.off-a { fill: var(--held); } .off-b { fill: var(--key-white); opacity: .55; }
/* The tonic: a dot near the bottom of its keys */
.tonic-dot { fill: var(--key-tonic); stroke: var(--key-white); stroke-width: 1.2; pointer-events: none; }
.label { font-size: 9px; text-anchor: middle; fill: var(--key-ink); pointer-events: none; }
.label.on-black { fill: var(--key-white); }
.label.chord { font-weight: 800; }
.degree { font-size: 7.5px; text-anchor: middle; fill: var(--muted); pointer-events: none; }
.octave { font-size: 8px; text-anchor: middle; fill: var(--muted); }
.beyond { fill: var(--line); } .beyond.on { fill: var(--held); }
.legend { display: grid; gap: 4px; font-size: 12px; color: var(--muted); margin-top: 8px; justify-items: center; }
.lg-row { display: flex; flex-wrap: wrap; gap: 3px 12px; justify-content: center; align-items: baseline; }
.lg-row > b { font-weight: 600; color: var(--ink); text-transform: uppercase; letter-spacing: .06em; font-size: 10px; }
.legend span::before { content: ""; display: inline-block; width: 11px; height: 11px; border-radius: 3px; margin-right: 5px; vertical-align: -1px; box-sizing: border-box; }
.legend span i { font-style: normal; color: var(--ink); font-weight: 600; }
.lg-tonic::before { background: var(--key-tonic); border: 1px solid var(--key-white); border-radius: 50% !important; }
.lg-scale::before { background: var(--key-scale); }
.lg-altered::before { background: var(--key-scale); box-shadow: 0 0 0 2px var(--pad-altered) inset; }
.lg-added::before { background: var(--key-white); border: 2px dashed var(--pad-altered); }
.lg-outside::before { border: 2px dotted var(--chord); }
.lg-root::before { background: var(--key-root); border: 3px solid var(--chord); } .lg-tone::before { border: 1.5px solid var(--chord); }
.lg-held::before { background: var(--held); opacity: var(--fill-max); }
.lg-hover::before { border: 2px dashed var(--hover); }
.lg-off::before { background: repeating-linear-gradient(45deg, var(--held) 0 3px, var(--panel) 3px 4.5px); opacity: var(--fill-max); }
.lg-left::before { background: var(--left); opacity: var(--fill-max); } .lg-right::before { background: var(--right); opacity: var(--fill-max); }
.legend .hands { display: none; } .legend.hands-on .hands { display: inline; }
.legend [hidden] { display: none !important; }
.pad-bar { display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; justify-content: center; margin-top: 8px; }
.pb-group { display: inline-flex; align-items: center; gap: 6px; }
.pb-group small { font-size: 12px; color: var(--muted); min-width: 5.5em; text-align: center; }
.pb-group button { min-width: 44px; min-height: 34px; padding: 0 10px; font-size: 13px; border-radius: 999px; }
.pb-group button:disabled { opacity: .4; cursor: default; }
.settings { display: none; gap: 10px 16px; flex-wrap: wrap; align-items: center; font-size: 13px; color: var(--muted);
  margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--line); width: 100%; justify-content: center; }
.settings.open { display: flex; }
`;

/**
 * The on-screen piano: its keys with the key's scale, the chord and the notes sounding, the legend and the settings.
 * @tagname piano-view
 * @summary The on-screen piano keyboard: scale, chord and the notes sounding.
 * @fires shape-change - {wide}: after each drawing (always wide)
 * @fires settings-change - {settings, place}: its range or labels changed
 * @slot caption - under the title
 * @slot below-bar - under the bar
 * @csspart title - the "Piano" heading
 * @csspart pads - the keys' SVG
 * @csspart bar - the line under the keys
 * @csspart legend - the legend, three rows
 * @csspart gear - the More settings button
 * @csspart settings - the settings, shown by the gear
 * @cssprop --chord - the chord's borders
 * @cssprop --fill-max - the opacity of a sounding note's fill
 * @cssprop --held - a sounding note's fill
 * @cssprop --hover - a chord pointed at
 * @cssprop --hover-soft - its root key
 * @cssprop --ink - text
 * @cssprop --key-black - a black key
 * @cssprop --key-ink - the note names
 * @cssprop --key-root - the chord's root key
 * @cssprop --key-scale - a white key of the scale
 * @cssprop --key-scale-black - a black key of the scale
 * @cssprop --key-tonic - the tonic's dot
 * @cssprop --key-white - a white key
 * @cssprop --left - the left hand's fill
 * @cssprop --line - the borders, the arrows at the ends
 * @cssprop --muted - quieter text, the degrees, the octaves' names
 * @cssprop --pad-altered - the line of an altered note, the edge of an added one
 * @cssprop --panel - the background behind the settings
 * @cssprop --right - the right hand's fill
 * @cssprop --scale - the buttons' background
 */
export class PianoView extends LitElement {
  static styles = STYLES;

  constructor() {
    super();
    this.store = memoryStore();
    /** @type {any} */
    this.settings = null;
    this._key = null; this._chord = null; this._pointed = null; this._held = null; this._hands = false;
    this._due = false;
    this._open = false;
  }

  _range() {
    const from = this.store.get("pianoFrom", RANGE.defaults.from), octaves = this.store.get("pianoOctaves", RANGE.defaults.octaves);
    return { from: RANGE.from.includes(from) ? from : RANGE.defaults.from, octaves: RANGE.octaves.includes(octaves) ? octaves : RANGE.defaults.octaves };
  }
  _labels() { return this.store.get("pianoLabels", "scale"); }

  render() {
    const { from, octaves } = this._range(), labels = this._labels();
    const choose = (name, value) => (e) => { this.store.set(name, value(e.target.value)); this.requestUpdate(); this._later();
      this.dispatchEvent(new CustomEvent("settings-change", { detail: { settings: this.settings, place: false }, bubbles: true, composed: true })); };
    return html`<h2 part="title">${t("Piano")}</h2><slot name="caption"></slot><svg class="piano-keys" part="pads" role="img"
      aria-label=${t("Piano keys with the current chord and scale")}></svg><div class="pad-bar" part="bar" role="toolbar"
      aria-label=${t("Move the keys")}><span class="pb-group"><button data-move="octave" ?disabled=${from <= RANGE.from[0]}
      title=${t("The keys an octave lower")} @click=${() => this._octave(-1)}>◀</button><small>${t("octave {note}", { note: noteName(from) })}</small><button
      data-move="octave" ?disabled=${from >= RANGE.from[RANGE.from.length - 1]} title=${t("The keys an octave higher")}
      @click=${() => this._octave(1)}>▶</button></span></div><slot name="below-bar"></slot><div class="legend" part="legend"><div class="lg-row"><b>${t("Key")}</b><span class="lg-tonic"
      title=${t("The key's home note (degree 1): a dot on its keys")} .textContent=${t("tonic")}></span><span class="lg-scale" title=${t("The notes of the key's scale: tinted keys")}>${t("scale")}</span><span
      class="lg-altered" title=${t("Scale notes that plain major or natural minor don't have (F♯ in A Dorian): a line inside the key")} .textContent=${t("altered")}></span><span
      class="lg-added" title=${t("Notes used beside the key's scale (in a minor key the leading tone): the key's edge dashed")} .textContent=${t("added")}></span></div><div
      class="lg-row"><b>${t("Chord")}</b><span class="lg-root" title=${t("The chord's root, in every octave: a thick border")} .textContent=${t("root")}></span><span class="lg-tone"
      title=${t("The chord's other notes, in every octave: a thin border")}>${t("other chord notes")}</span><span class="lg-outside"
      title=${t("A chord note outside the key's scale: dotted")}>${t("chord note outside the scale")}</span><span class="lg-hover"
      title=${t("A chord you point at: dashed in its own colour, the chord playing faint")}>${t("chord pointed at")}</span></div><div class="lg-row"><b>${t("Playing")}</b><span
      class="lg-held" title=${t("The exact notes sounding fill their key; an arrow at an end lights for a note beyond the keys shown")}>${t("sounding")}</span><span
      class="lg-off" title=${t("Hatched")}>${t("sounding, outside the scale")}</span><span class="lg-left hands">${t("left hand")}</span><span class="lg-right hands">${t("right hand")}</span></div></div><button
      class="gear" part="gear" style="margin-top:6px" @click=${() => { this._open = !this._open; this.requestUpdate(); }}>${t("More settings")}</button><div
      class="settings ${this._open ? "open" : ""}" part="settings"><label>${t("From")} <select name="piano-start" @change=${choose("pianoFrom", Number)}>${RANGE.from.map((m) =>
        html`<option value=${m} ?selected=${m === from}>${noteName(m)}</option>`)}</select></label><label>${t("Octaves")} <select name="piano-octaves"
      @change=${choose("pianoOctaves", Number)}>${RANGE.octaves.map((n) => html`<option value=${n} ?selected=${n === octaves}>${n}</option>`)}</select></label><label>${t("Labels")}
      <select name="piano-labels" @change=${choose("pianoLabels", String)}>${[["scale", t("names on the scale's keys")], ["names", t("names on every key")],
        ["degrees", t("degrees in the key")], ["none", t("none")]].map(([v, l]) => html`<option value=${v} ?selected=${v === labels}>${l}</option>`)}</select></label></div>`;
  }

  // The keys an octave lower or higher (by = -1 or 1), within the starts the settings offer; kept, as the setting is
  _octave(by) {
    const i = RANGE.from.indexOf(this._range().from) + by;
    if (i < 0 || i >= RANGE.from.length) return;
    this.store.set("pianoFrom", RANGE.from[i]);
    this.requestUpdate();
    this._later();
    this.dispatchEvent(new CustomEvent("settings-change", { detail: { settings: this.settings, place: false }, bubbles: true, composed: true }));
  }

  firstUpdated() {
    // the guides' Do Ré Mi names when the reader chose them (docs/guide_site.js GuideSite.watchNames; none in the app)
    /** @type {any} */ (globalThis).GuideSite?.watchNames?.(this.renderRoot);
    this._later();
  }
  updated() { if (this.hasUpdated) this._later(); }
  _later() {
    if (this._due) return;
    this._due = true;
    queueMicrotask(() => { if (this._due) this.draw(); });
  }

  get key() { return this._key; }
  set key(k) { this._key = k; this._later(); }
  get chord() { return this._chord; }
  set chord(c) { this._chord = c; this._later(); }
  get pointed() { return this._pointed; }
  set pointed(c) { this._pointed = c; this._later(); }
  get held() { return this._held; }
  set held(h) { this._held = h; this._later(); }
  get hands() { return this._hands; }
  set hands(on) { this._hands = !!on; this._later(); }
  get padArea() {
    if (!this.hasUpdated && this.isConnected) this.performUpdate();
    return this.renderRoot ? this.renderRoot.querySelector(".piano-keys") : null;
  }

  // The Exquis's own (a page that places pad 0 calls them whichever view is shown): nothing on a piano
  setBase() {}
  showBaseInfo() {}
  padNotes() { return []; }
  reset() { this._key = null; this._held = null; this._later(); }

  // The keys drawn now, from what is shown (piano_keys.js says what each key shows)
  draw() {
    this._due = false;
    if (!this.hasUpdated && this.isConnected) this.performUpdate();   // drawn now, as the page asks (the Exquis's too)
    const svg = this.padArea;
    if (!svg) return;
    const { from, octaves } = this._range(), labels = this._labels();
    const keys = pianoKeys(from, octaves), k = this._key || {}, held = this._held || {};
    const names = k.names || SHARPS, tonic = k.tonic ?? null, scale = k.scale || [];
    const looks = keyLooks(keys, {
      tonic, scale, altered: k.altered || [], added: (k.added || []).map(([p]) => p), chord: this._chord, pointed: this._pointed,
      levels: held.levels || new Map(), hands: held.hands || new Map(), byHand: !!held.byHand, names,
      degree: (p) => degree(p, tonic, scale),
    });
    const whites = keys.filter((x) => !x.black).length, width = whites * W + 2 * ARROW, out = [];
    const at = (x) => ARROW + x * W;
    out.push(`<defs><pattern id="pk-off" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect class="off-a" width="4" height="6"/><rect class="off-b" x="4" width="2" height="6"/></pattern></defs>`);
    keys.forEach((key, i) => {
      const look = looks[i], x = at(key.x), w = key.w * W, h = key.black ? BH : H, cls = look.classes.join(" ");
      const name = look.degree ? t("{note}, degree {degree}", { note: noteName(key.midi, names), degree: look.degree }) : noteName(key.midi, names);
      out.push(`<g class="key"><title>${esc(name)}</title><rect class="k ${key.black ? "black" : "white"} ${cls}" x="${x}" y="0" width="${w}" height="${h}" rx="${key.black ? 2 : 3}"/>`);
      if (look.classes.includes("altered")) out.push(`<rect class="alt-line" x="${x + 3}" y="3" width="${w - 6}" height="${h - 6}" rx="2"/>`);
      if (look.fill) out.push(`<rect class="fill${look.fill.hand ? " " + look.fill.hand : ""}${look.fill.off ? " off" : ""}" x="${x + 1.5}" y="1.5" width="${w - 3}" height="${h - 3}" rx="2" style="opacity:${Math.min(1, look.fill.level)}"/>`);
      if (look.ring) out.push(`<rect class="ring ${cls}" x="${x + 1}" y="1" width="${w - 2}" height="${h - 2}" rx="2"/>`);
      if (look.classes.includes("tonic")) out.push(`<circle class="tonic-dot" cx="${x + w / 2}" cy="${h - (key.black ? 9 : 34)}" r="${key.black ? 3.2 : 4}"/>`);
      const inScale = look.classes.includes("scale") || look.classes.includes("altered");
      const text = labels === "names" || (labels === "scale" && (inScale || look.ring)) ? look.label : labels === "degrees" ? look.degree || "" : "";
      if (text) {
        const y = key.black ? BH - 18 : H - 14, chord = look.ring ? " chord" : "";
        out.push(`<text class="label${key.black ? " on-black" : ""}${chord}" x="${x + w / 2}" y="${y}"${key.black ? ' style="font-size:7px"' : ""}>${esc(text)}</text>`);
      }
      out.push("</g>");
      // Each C named under the keys, so the octave is found
      if (key.pc === 0) out.push(`<text class="octave" x="${x + w / 2}" y="${H + 11}">${noteName(key.midi)}</text>`);
    });
    // A note sounding beyond the keys shown lights the arrow at that end
    const far = beyond(keys, held.levels || new Map());
    out.push(`<path class="beyond${far.below ? " on" : ""}" d="M2 ${H / 2}L${ARROW - 3} ${H / 2 - 9}V${H / 2 + 9}Z"><title>${t("Notes below the keys shown: {n}", { n: far.below })}</title></path>`);
    out.push(`<path class="beyond${far.above ? " on" : ""}" d="M${width - 2} ${H / 2}L${width - ARROW + 3} ${H / 2 - 9}V${H / 2 + 9}Z"><title>${t("Notes above the keys shown: {n}", { n: far.above })}</title></path>`);
    // the black keys after the white ones: pianoKeys lists them in that order
    svg.setAttribute("viewBox", `0 0 ${width} ${H + 14}`);
    svg.innerHTML = out.join("");
    this._legend(names, tonic, scale, k);
    this.dispatchEvent(new CustomEvent("shape-change", { detail: { wide: true }, bubbles: true, composed: true }));
  }

  // The legend names the key's tonic, its altered and added notes, as the Exquis view's does
  _legend(names, tonic, scale, k) {
    const q = (s) => /** @type {HTMLElement} */ (this.renderRoot.querySelector(s));
    const known = tonic !== null && scale.length > 0, altered = k.altered || [], added = k.added || [];
    q(".legend").classList.toggle("hands-on", this._hands);
    q(".lg-tonic").innerHTML = known ? `${t("tonic")} <i>${esc(names[tonic])}</i>` : t("tonic");
    q(".lg-altered").hidden = !(known && altered.length);
    q(".lg-altered").innerHTML = `${t("altered")} <i>${altered.map((p) => esc(names[p])).join(" ")}</i>`;
    q(".lg-added").hidden = !(known && added.length);
    q(".lg-added").innerHTML = `${t("added")} <i>${added.map(([p]) => esc(names[p])).join(" ")}</i> (${esc(added.length ? addedWords(added, k.leans || null) : "")})`;
    q(".lg-root").innerHTML = this._chord ? `${t("root")} <i>${esc(names[this._chord.root])}</i>` : t("root");
  }
}
if (!customElements.get("piano-view")) customElements.define("piano-view", PianoView);
