/* <instrument-panel>: the on-screen instrument of every page that shows one (the song page and the two live pages,
hearsight/webui/index.html; the guides, docs/guide_exquis.js). The pages hand it what they show, in one small set of
properties; it hands that to its instrument's view, which draws it, and to the link to the physical keyboard, which
its own switches and chooser turn on or off. A page never talks to the view's insides or to the keyboard.

Three parts, each in its file next to this one:
- the panel (this file): a Lit element (the import map's "lit", vendor/lit-core.min.js) holding the view in its
  shadow root, its look around it and the page's properties;
- the host (panel_host.js): the keyboard's switches under the pads and the "Keyboard" chooser in More settings, put in
  the view's slots, the link they drive (exquis_link.js: the lights, the key, the layout read, through this browser's
  Web MIDI or the PC), and the rule of what the keyboard lights;
- the instrument's views (VIEWS): the Exquis, <exquis-view> (exquis_view.js, drawn by exquis_pads.js), and the piano,
  <piano-view> (piano_view.js, its keys from piano_keys.js), for a reader who has a piano rather than an Exquis. A
  switch above the view ("Exquis | Piano") chooses one; the choice is kept in the store under "instrument", so it holds
  on every page that shares the store (the live pages and the guides: transcriptor.instrument). The keyboard's
  switches and chooser are moved to the view shown; the piano has no slot for them (they are the Exquis's), so they
  show only with the Exquis.

The view contract. Another instrument (a <piano-view>, a fretboard) plugs in as an entry of VIEWS: an element that
takes the properties key ({tonic, scale, altered, added, leans, names, label}: added, the notes shown beside the scale
as [pitch class, role], drawn but never sent to the keyboard; leans, the form of minor they lean towards, in the legend), chord and pointed ({name, root, pcs} or null) and
held ({levels: MIDI note -> 0-1, hands: MIDI note -> "L" / "R", byHand}), draws on draw() (and once by itself after
key, chord or pointed change), forgets the song on reset(), shows the hands in its legend when hands is set, takes
store and settings before it is connected, and has the slots "bar" and "settings" for the host's controls. It may
have followDevice(notes) (the keyboard's note on each pad, while either key switch reads it) and its own events,
which reach the page through the panel (bubbling, composed).

  const panel = document.createElement("instrument-panel");
  Object.assign(panel, { store, settings, link, follow, arrowNote });   // before it is connected (read once)
  someElement.append(panel);
    store         {get(key, default), set(key, value)}: the settings kept between visits (the view's and the link's)
    settings      the view's settings object, shared with the page (exquis_view.js)
    link          the link's options (panel_host.js: {relay, darkWhenHidden, pointedLit, hear}); null (default): no keyboard,
                  no switches, no Keyboard chooser
    follow, arrowNote   the view's (exquis_view.js): whether the page places pad 0 by the song, the arrow's words
    instruments   the views offered by the switch, left to right, of VIEWS (default all, FIRST on the left: ["piano",
                  "exquis"]; one: no switch)
  panel.instrument  the view shown, of VIEWS: read from the store ("instrument"; on a first visit FIRST, the piano) when first drawn;
                  set it, or use the switch, to change it (kept in the store). Event "instrument-change" (detail:
                  {instrument}) after the new view is there: a page that places the Exquis's pad 0 places it again
  What the page shows, properties set any time (drawn once at the end of the task, or at once by draw()):
    panel.key       the key: to the view, and to the keyboard's own scale display (the key switch)
    panel.chord     the chord playing, panel.pointed a chord pointed at: to the view, and the keyboard's lights
    panel.held      the notes sounding as the view fills them ({levels, hands, byHand}), every frame
    panel.sounding  the MIDI notes sounding now, for the keyboard's lights (a page sets it on a timer, not on frames:
                    a covered window gets none)
    panel.hands     whether the legend shows the hands
  panel.draw()      the view drawn now; panel.reset(): the song forgotten (a new song), the settings kept
  panel.onKeyboard(listener)   listener(state) now and after each change of the link (its state(): a page's own line
                  saying where the lights go); nothing without a link
  panel.onDeviceKey(listener)   listener(key) now and each time the keyboard's own key read changes ("key from my
                  Exquis": the key named, {tonic, scale, names, label}, or null): a guide takes it as its key; the
                  view already shows it, so a song or live page needs nothing
  panel.onNotes(listener)   listener(notes, struck): the MIDI notes held on a keyboard, the note just struck (null on a
                  release), while "play from my keyboard" is on (a link with hear: the guides)
  panel.onLayout(listener)   listener(notes): the keyboard's note on each pad, read while a key switch is on (null when
                  they stop): the host's onLayout
  panel.keyboard    the link to the keyboard (exquis_link.js), for a page that turns its switches on itself (the Tonnetz
                  game's one "Connect my Exquis"); null without one
  panel.transpose(n)   the keyboard heard n half steps higher than it plays: the host's setTranspose (the Tonnetz
                  game's moved grid)
  panel.view        the view, for what is its own and not the contract's: the Exquis's pad 0 (setBase, showBaseInfo,
                  padNotes, padArea), which the live page places by the song and a guide by its key
  Events: the view's (exquis_view.js: settings-change, pad0-move, shape-change), from the panel, and the host's
  device-key (detail: as onDeviceKey's).
  Parts: the view's, exported (title, pads, bar, legend, gear, settings): instrument-panel::part(pads).
  Theming: the app's tokens (tokens.css sets them on the panel itself, light and dark as the page chose), which the
  view and the host's controls read; written as JSDoc tags on the class too, for the elements' manifest.
  Slots: caption (under the view's heading) and below-bar (under its buttons), passed on to the view's: a page's own
  elements there keep the page's styles (the guides' caption and switches' line).

Limits: one document: a window of its own (the live page's pop-out) builds its own panel rather than moving this one.
*/
import { LitElement, html, css } from "lit";
import "./exquis_view.js";
import "./piano_view.js";
import { panelHost } from "./panel_host.js";
import { t } from "./util.js";

// The views a panel can host, by name: a template given the panel (its store, settings and options before connecting)
const PARTS = "title, pads, bar, legend, gear, settings";
const VIEWS = {
  exquis: (p) => html`<exquis-view class="view" exportparts=${PARTS} .store=${p.store} .settings=${p.settings}
    .follow=${p.follow} .arrowNote=${p.arrowNote}><slot name="caption" slot="caption"></slot><slot name="below-bar"
    slot="below-bar"></slot></exquis-view>`,
  piano: (p) => html`<piano-view class="view" exportparts=${PARTS} .store=${p.store} .settings=${p.settings}><slot
    name="caption" slot="caption"></slot><slot name="below-bar" slot="below-bar"></slot></piano-view>`,
};
// The view a first visit shows, before any choice is kept: the piano, which every reader knows (the maintainer's choice)
export const FIRST = "piano";
// The switch's words: each view's name and what it is for, in the page's language (Util.t)
const NAMES = () => ({ exquis: ["Exquis", t("The notes on the Exquis's hexagonal pads")],
                       piano: [t("Piano"), t("The notes on a piano's keys: for a reader who plays a piano or a keyboard")] });

/**
 * The on-screen instrument of a page: its view (the Exquis), the keyboard's switches and chooser, the link.
 * @tagname instrument-panel
 * @summary A page's on-screen instrument and its link to the physical keyboard.
 * @fires settings-change - the view's, passed on
 * @fires pad0-move - the view's, passed on
 * @fires shape-change - the view's, passed on
 * @fires device-key - the keyboard's own key read ("key from my Exquis"), named, or null when it stops (detail)
 * @fires instrument-change - {instrument}: the view shown changed (the switch, or the property)
 * @slot caption - under the view's heading
 * @slot below-bar - under the view's buttons
 * @csspart title - the view's "Exquis" heading
 * @csspart pads - the view's pads (SVG)
 * @csspart bar - the view's buttons under the pads
 * @csspart legend - the view's legend
 * @csspart gear - the view's More settings button
 * @csspart settings - the view's settings
 * @csspart choose - the switch between the views
 * @cssprop --ink - text of the Keyboard chooser (and the view's, tokens.css)
 * @cssprop --panel - background of the Keyboard chooser
 * @cssprop --line - border of the Keyboard chooser
 */
export class InstrumentPanel extends LitElement {
  // The host's controls, slotted into the view but kept in this shadow root, with their look: the page's rules don't
  // reach them, the view's ::slotted rules give the switches theirs
  static styles = css`
    :host { display: flex; flex-direction: column; min-height: 0; }
    :host([hidden]) { display: none; }
    .view { flex: 1 1 auto; min-height: 0; }
    .keyboard-pick { max-width: 100%; }
    .device-key { margin: 4px 0 0; font-size: .9em; color: var(--muted); }
    .choose { display: flex; gap: 0; align-self: flex-start; margin: 0 0 4px; font-size: 12px; }
    .choose button { font: inherit; color: var(--ink); background: var(--scale); border: 1px solid var(--line);
      padding: 3px 12px; cursor: pointer; min-height: 28px; }
    .choose button:first-child { border-radius: 999px 0 0 999px; }
    .choose button:last-child { border-radius: 0 999px 999px 0; margin-left: -1px; }
    .choose button[aria-pressed="true"] { background: var(--chord); color: var(--panel); border-color: var(--chord); }
    select { font: inherit; color: var(--ink); background: var(--panel); border: 1px solid var(--line);
      border-radius: 6px; padding: 2px 6px; max-width: 100%; }
  `;

  constructor() {
    super();
    /** @type {any} */
    this.store = { get: (k, d) => d, set() {} };
    /** @type {any} */
    this.settings = null;
    /** @type {any} */
    this.link = null;
    this.follow = true;
    this.arrowNote = () => "";
    this.instruments = [FIRST, ...Object.keys(VIEWS).filter((n) => n !== FIRST)];   // the first visit's view on the left
    /** @type {string | null} */
    this._instrument = null;
    /** @type {any} */
    this._host = null;
    this._shown = { key: null, chord: null, pointed: null, held: null, sounding: [], hands: false };
  }

  get instrument() {
    if (this._instrument === null) { const kept = this.store.get("instrument", FIRST); this._instrument = VIEWS[kept] ? kept : FIRST; }
    return this._instrument;
  }
  set instrument(name) {
    if (!VIEWS[name] || name === this._instrument) return;
    const was = this._instrument;
    this._instrument = name;
    if (was === null || !this.hasUpdated) return;   // not drawn yet: the first render takes it
    this.store.set("instrument", name);
    this.requestUpdate();
    this.performUpdate();   // the new view now, so that the page's next message reaches it
  }

  render() {
    const offered = this.instruments.filter((n) => VIEWS[n]), now = this.instrument, names = NAMES();
    const choose = offered.length > 1 ? html`<div class="choose" part="choose" role="group" aria-label=${t("Instrument shown")}>${offered.map((n) =>
      html`<button type="button" aria-pressed=${String(n === now)} title=${names[n][1]} @click=${() => { this.instrument = n; }}>${names[n][0]}</button>`)}</div>` : "";
    return html`${choose}${VIEWS[now](this)}`;
  }

  updated() {
    // A new view (the switch): the host's controls and what the page shows go to it
    const view = /** @type {any} */ (this.renderRoot.querySelector(".view"));
    if (!this._host || this._host.view === view) return;
    this._host.setView(view);
    this._send(view);
    view.draw();
    this.dispatchEvent(new CustomEvent("instrument-change", { detail: { instrument: this._instrument }, bubbles: true, composed: true }));
  }
  // What the page shows, handed to the view and the keyboard (the first view, or the one switched to)
  _send(view) {
    const s = this._shown;
    if (s.key) this._host.setKey(s.key);
    this._host.setChord(s.chord, s.pointed);
    if (s.held) this._host.setHeld(s.held);
    if (s.sounding.length) this._host.setSounding(s.sounding);
    if (s.hands) view.hands = true;
  }

  firstUpdated() {
    // the guides' Do Ré Mi names when the reader chose them (docs/guide_site.js GuideSite.watchNames; none in the app)
    /** @type {any} */ (globalThis).GuideSite?.watchNames?.(this.renderRoot);
    const view = /** @type {any} */ (this.renderRoot.querySelector(".view"));
    this._host = panelHost(view, { store: this.store, link: this.link, doc: this.ownerDocument });
    this._send(view);
  }
  // The host, made now if the panel is connected and not yet rendered (a page sets its key right after adding it)
  _now() {
    if (!this._host && this.isConnected && !this.hasUpdated) this.performUpdate();
    return this._host;
  }

  get view() { this._now(); return this.renderRoot ? /** @type {any} */ (this.renderRoot.querySelector(".view")) : null; }
  get key() { return this._shown.key; }
  set key(k) { this._shown.key = k; this._now()?.setKey(k); }
  get chord() { return this._shown.chord; }
  set chord(c) { this._shown.chord = c; this._now()?.setChord(c, this._shown.pointed); }
  get pointed() { return this._shown.pointed; }
  set pointed(c) { this._shown.pointed = c; this._now()?.setChord(this._shown.chord, c); }
  get held() { return this._shown.held; }
  set held(h) { this._shown.held = h; if (h) this._now()?.setHeld(h); }
  get sounding() { return this._shown.sounding; }
  set sounding(notes) { this._shown.sounding = [...notes]; this._now()?.setSounding(notes); }
  get hands() { return this._shown.hands; }
  set hands(on) { this._shown.hands = !!on; const v = this.view; if (v) v.hands = this._shown.hands; }

  draw() { this._now()?.draw(); }
  reset() { this._shown.key = null; this._shown.held = null; this.view?.reset(); }
  onKeyboard(listener) { this._now()?.onKeyboard(listener); }
  onDeviceKey(listener) { this._now()?.onDeviceKey(listener); }
  onNotes(listener) { this._now()?.onNotes(listener); }
  onLayout(listener) { this._now()?.onLayout(listener); }
  get keyboard() { return this._now()?.link ?? null; }
  transpose(n) { this._now()?.setTranspose(n); }
}
if (!customElements.get("instrument-panel")) customElements.define("instrument-panel", InstrumentPanel);
