/* <exquis-view>: the on-screen Exquis, one element for every page that shows it: the keyboard's 61 pads with their note
names and degrees, the key's scale and tonic, the chord as borders (thick on its root) with the notes sounding as fills,
the chord triangles and the key's own chords (Tonnetz), the buttons under the pads (the notes moved by an octave, a 5th,
a 3rd or a semitone, turned a quarter, following the song, the triangles, the note layout), the legend and the settings.
It is the instrument panel's view of the Exquis (instrument_panel.js hosts it, with the keyboard's switches and
chooser); a page creates the panel, not the view.

The method. A Lit element (the pages' local copy of Lit, the import map's "lit": vendor/lit-core.min.js) holding the
markup and the look in its shadow root; the drawing and the answers to its own buttons and menus are exquis_pads.js's,
handed that shadow root once the markup is there (the first render, at once when the element is connected). The
element draws what it is handed and keeps no music of its own: properties in, events out.

  Before it is connected (read once, at the first render):
    store         {get(key, default), set(key, value)}: where the settings are kept between visits (default: kept
                  for this page only). The keys are the live page's: base, bottom, labels, rotation, unisons,
                  padLayout, baseAuto, tonnetz
    settings      the settings object shared with the page ({base, bottom, labels, rotation, auto, unisons, tonnetz,
                  pads}): the page reads it, the view changes it when a setting or a button does
    follow        true (default): the "follow the song" button and checkbox, and settings.auto obeyed (the page
                  places pad 0 on "settings-change" with place, through setBase); false: the pads placed by hand only
    arrowNote     a function: what the pitch arrow's tooltip adds while the pads follow the song ("": its own words)
  Properties, any time (the pads are drawn again in the same task, once, after any of key, chord and pointed change):
    key           {tonic, scale, altered, added, leans, names, label}: the tonic (or null), the pitch classes of the scale
                  shown (a minor key's seven), those outside plain major / natural minor, the notes shown beside the
                  scale as [pitch class, role] ([[8, "leading tone"]] in A minor: a plain pad, marked; none if left
                  out), the form of minor they lean towards ("harmonic minor", "melodic minor" or null: said in
                  the legend), the 12 note names, the key's name for the tooltips
    chord         the chord playing, {name, root, pcs} or null
    pointed       a chord pointed at, drawn dashed in its own colour with the chord playing faint under it, or null
    held          {levels, hands, byHand}: the notes sounding (MIDI note -> level 0-1), their hands ("L" / "R"),
                  whether to colour by hand: the fills follow at once (set it on every frame)
    hands         whether the legend shows the left and right hands
  Methods:
    draw()        the pads drawn now
    followDevice(notes)   the keyboard's note on each pad, 0 to 60 as the device numbers them (the panel's link reads
                  them while "key on my Exquis" is on): the pads take its layout and pad 0's note, the user's settings
                  kept aside; null, or a layout the view doesn't draw: the user's settings back (a note under the
                  buttons says which)
    setBase(base) pad 0 on that MIDI note (stored), drawn again
    showBaseInfo()   the pitch arrow's tooltip and the buttons' state again (what arrowNote says has changed)
    padNotes(set) the pads, [{id, x, r, note}], for the settings as they are (or {pads, base, bottom})
    reset()       the key and the notes sounding forgotten (a new song); the settings stay
    padArea       the pads' SVG element (a page that sizes it)
  Events (bubbling, composed: they reach the page through the panel):
    settings-change   detail {settings, place}: a setting or a button changed the settings; place: following the
                  song was turned on, or the note layout changed while following, so the page places pad 0 again
    pad0-move     detail {base, by}: pad 0 is on another note, moved by "hand" (a button or a menu), "page"
                  (setBase) or "keyboard" (followDevice)
    shape-change  detail {wide}: after each drawing, whether the view is wider than tall (a page may give it a wider
                  column)
  Slots (the host's own controls, light DOM): "bar" (after the buttons under the pads), "settings" (at the end of More
  settings), "caption" (under the title), "below-bar" (under the buttons).
  Parts, for a page's styles (exquis-view::part(...), or through the panel's exportparts): title (the "Exquis"
  heading), pads (the SVG), bar (the buttons under the pads), legend, gear (the More settings button), settings.
  Theming: its colours are the app's tokens (tokens.css, which every page that shows it links: --panel, --ink, --muted,
  --line, --chord, --chord-soft, --scale, --held, --pad, --pad-ink, --pad-scale, --pad-altered, --tonic, --tonic-ink,
  --left, --right, --fill-max, --lit-ink, --hover, --hover-soft), light and dark as the page chose; tokens.css sets them
  on <instrument-panel> and <exquis-view> themselves, so a guide's own colours stop there. A page's rule on the
  element overrides any of them. They and the parts and slots are also written as JSDoc tags on the class below, for
  the elements' manifest (custom-elements.json, `npm run manifest`).

Limits: one document: its styles are adopted by the document it is made in (a pop-out window builds its own). A page
without tokens.css draws it without colours. The settings object and the store are read at the first render. Its facts are those of 12 notes to the octave (theory.js). */
import { LitElement, html, css, nothing } from "lit";
import { exquisPads } from "./exquis_pads.js";
import { t } from "./util.js";

// The settings kept by a page that gives no store: for as long as it is open
const memoryStore = () => { const kept = new Map(); return { get: (k, d) => (kept.has(k) ? kept.get(k) : d), set: (k, v) => { kept.set(k, v); } }; };

// The buttons under the pads: hexagons like the instrument's own, in pairs (down / up) with what they move
const ARROW = html`<svg class="dir" viewBox="-6 -6 12 12" aria-hidden="true"><path d="M-4.5 0H3M0.5 -3.5L4.5 0L0.5 3.5"/></svg>`;
// (the moves' names in the page's language, Util.t, read when drawn)
const MOVES = () => [[12, t("octave")], [7, t("5th")], [4, t("maj 3rd")], [3, t("min 3rd")], [1, t("note")]];

const STYLES = css`
:host { display: flex; flex-direction: column; align-items: center; }
:host([hidden]) { display: none; }
*, *::before { box-sizing: border-box; }
/* The heading, as the live page's panels have theirs */
h2 { align-self: flex-start; font-size: 12px; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); margin: 0 0 10px; font-weight: 600; }
button { font: inherit; color: var(--ink); background: var(--scale); border: 1px solid var(--line);
  border-radius: 8px; padding: 4px 10px; cursor: pointer; }
select { font: inherit; color: var(--ink); background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 2px 6px; max-width: 100%; }
.exquis-pads { width: 100%; max-width: 420px; height: auto; }
.pad { stroke: var(--line); stroke-width: 1.5; fill: var(--pad); }
.pad.scale { fill: var(--pad-scale); stroke: var(--line); }
/* The key's note of consequence: a scale note outside plain major / natural minor (Dorian's raised 6th, the
   major 3rd of Phrygian dominant) keeps the scale's tint, with a line of its own colour inside the pad while it's in the chord or
   sounding (always drawn, it read as part of the chord) */
.alt-line { fill: none; stroke: var(--pad-altered); stroke-width: 2; pointer-events: none; opacity: 0; }
.alt-line.on { opacity: 1; }
/* A note shown beside the scale (a minor key's leading tone): a plain pad, its edge dashed in the altered colour,
   with the same line inside while it's in the chord or sounding */
.pad.added { stroke: var(--pad-altered); stroke-dasharray: 3 2; }
.pitch-arrow line { stroke: var(--muted); stroke-width: 1.6; }
.pitch-arrow polygon { fill: var(--muted); }
.pitch-arrow text { font-size: 9px; fill: var(--muted); text-anchor: middle; }
.pitch-arrow .hit { fill: transparent; }
/* The key's tonic, filled as on the instrument (white on the dark theme, near-black on the light one): the
   home note, seen at once */
.pad.tonic { fill: var(--tonic); stroke: var(--tonic); }
.pad-label.out { opacity: .38; }
/* The chord is a border (thick on the root, whose pad is tinted in the chord's colour), the sounding notes
   fill their pad: the border only changes with the chord, so what moves on the pads is the playing */
.ring { fill: none; stroke: var(--chord); stroke-width: 1.8; pointer-events: none; }
.ring.root { stroke-width: 4.2; }
.ring.outside { stroke-dasharray: 1.5 3; stroke-linecap: round; stroke-width: 2.4; }
.ring.outside.root { stroke-width: 4.2; stroke-dasharray: 2 4; }
.pad.root { fill: var(--chord-soft); }
.pad.root.hover { fill: var(--hover-soft); }
.fill { fill: var(--held); fill-opacity: var(--fill-max); opacity: 0; pointer-events: none; }
.fill.off { fill: url(#off-held); }   /* outside the scale: hatched, in the note's own colour */
.off-a.held { fill: var(--held); } .off-a.left { fill: var(--left); } .off-a.right { fill: var(--right); }
.off-b { fill: var(--panel); opacity: .55; }
.pad-degree { font-size: 8px; fill: var(--muted); text-anchor: middle; dominant-baseline: central; pointer-events: none; }
.pad-label { font-size: 11px; fill: var(--pad-ink); text-anchor: middle; dominant-baseline: central; pointer-events: none; }
.pad-label.root { fill: var(--chord); font-weight: 800; }
.pad-label.tone { fill: var(--chord); font-weight: 600; }
/* A chord pointed at in song mode: dashed, in its own colour; the chord playing faint under it */
.ring.hover { stroke: var(--hover); stroke-width: 2.4; stroke-dasharray: 7 3; }
.ring.hover.root { stroke-width: 4.2; }
.ring.hover.outside { stroke-dasharray: 1.5 3; }
.ring.hover.outside.root { stroke-dasharray: 2 4; }
.ring.faint { opacity: .4; }
/* Chord triangles (Tonnetz): the chord's three pads joined, the three chords one flip away faint beside it */
.tri { fill: var(--chord); fill-opacity: .14; stroke: var(--chord); stroke-width: 2.4; stroke-linejoin: round; pointer-events: none; }
.tri.hover { fill: var(--hover); stroke: var(--hover); }
.tri.in { fill-opacity: .08; stroke-width: 1.6; }   /* a seventh chord's other triad */
.tri.next { fill: none; stroke-width: 1.4; stroke-dasharray: 4 3; opacity: .6; }
.tri-label { font-size: 9px; font-weight: 700; fill: var(--chord); text-anchor: middle; dominant-baseline: central;
  paint-order: stroke; stroke: var(--panel); stroke-width: 3px; cursor: help; }
.tri-label.hover { fill: var(--hover); }
/* The key's own chords: the scale's tint, a shade deeper, under the chord and its flips; a diminished or augmented
   chord is a dashed line through its pads. Small numerals, quieter than the flips' labels */
.tri.key { fill: color-mix(in srgb, var(--pad-scale), var(--pad-ink) 35%); fill-opacity: .45; stroke: var(--muted);
  stroke-opacity: .45; stroke-width: 1; pointer-events: visiblePainted; cursor: help; }
.key-line { fill: none; stroke: var(--muted); stroke-opacity: .75; stroke-width: 1.4; stroke-dasharray: 3 3; stroke-linecap: round; cursor: help; }
.tri-label.key { font: 600 8px Georgia, "Times New Roman", serif; fill: var(--muted); stroke: var(--pad-scale); stroke-width: 2.5px; }
.pad-label.hover { fill: var(--hover); }
.pad-label.on-tonic, .pad-degree.on-tonic { fill: var(--tonic-ink); font-weight: 700; opacity: 1; }
.lit .pad-label, .lit .pad-degree { fill: var(--lit-ink); opacity: 1; }   /* on a filled pad */
/* The legend, in three rows (the key, the chord, the playing), with the song's own notes named */
.legend { display: grid; gap: 4px; font-size: 12px; color: var(--muted); margin-top: 8px; justify-items: center; }
.lg-row { display: flex; flex-wrap: wrap; gap: 3px 12px; justify-content: center; align-items: baseline; }
.lg-row > b { font-weight: 600; color: var(--ink); text-transform: uppercase; letter-spacing: .06em; font-size: 10px; }
.legend span::before { content: ""; display: inline-block; width: 11px; height: 11px; border-radius: 3px; margin-right: 5px; vertical-align: -1px; box-sizing: border-box; }
.legend span i { font-style: normal; color: var(--ink); font-weight: 600; }
.lg-tonic::before { background: var(--tonic); }
.lg-scale::before { background: var(--pad-scale); }
.lg-altered::before { background: var(--pad-scale); box-shadow: 0 0 0 2px var(--pad-altered) inset; border: 2px solid var(--pad-scale); }
.lg-added::before { background: var(--pad); border: 2px dashed var(--pad-altered); }
.lg-outside::before { border: 2px dotted var(--chord); }
.lg-root::before { background: var(--chord-soft); border: 3px solid var(--chord); } .lg-tone::before { border: 1.5px solid var(--chord); }
.lg-held::before { background: var(--held); opacity: var(--fill-max); }
.lg-hover::before { border: 2px dashed var(--hover); }
.lg-tonic::before { box-shadow: 0 0 0 1px var(--line); }
.lg-off::before { background: repeating-linear-gradient(45deg, var(--held) 0 3px, var(--panel) 3px 4.5px); opacity: var(--fill-max); }
.lg-left::before { background: var(--left); opacity: var(--fill-max); } .lg-right::before { background: var(--right); opacity: var(--fill-max); }
.legend .hands { display: none; } .legend.hands-on .hands { display: inline; }
.settings { display: none; gap: 10px 16px; flex-wrap: wrap; align-items: center; font-size: 13px; color: var(--muted);
  margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--line); width: 100%; justify-content: center; }
.settings.open { display: flex; }
.settings label { max-width: 100%; }
/* The buttons under the pads: hexagons like the instrument's own, in pairs (down / up) with what they move */
.pad-bar { display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; justify-content: center; margin-top: 8px; }
.pb-group { display: inline-flex; align-items: center; gap: 4px; }
.pb-group small { font-size: 11px; color: var(--muted); min-width: 2.8em; text-align: center; }
.pb-group button { width: 30px; height: 34px; padding: 0; border: 0; border-radius: 0; font-size: 13px; line-height: 34px;
  background: var(--pad-scale); color: var(--ink); clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
/* A move's arrow points the way the notes go on the pads, to the nearest pad that far in the note layout
   (--a, set by updateMoveButtons), turned with the pads */
.pb-group .dir { width: 13px; height: 13px; vertical-align: middle; fill: none; stroke: currentColor; stroke-width: 1.8;
  stroke-linecap: round; stroke-linejoin: round; transform: rotate(calc(var(--a) + var(--turn, 0deg))); }
.pb-group button:hover, .pb-group button:focus-visible { background: var(--chord-soft); color: var(--chord); outline: none; }
.pb-group button:active { background: var(--chord); color: var(--panel); }
/* As on the instrument: a note sounding below or above the pads lights, in green, the octave button that brings it on */
.pb-group button.reach, .pb-group button.reach:hover { background: var(--held); color: var(--panel); }
/* The switches, the view's own and the host's (slotted in the bar: a page's own rule for buttons would win over
   ::slotted, so the host's switches keep this look with !important) */
.pb-follow { font: inherit; font-size: 12px; color: var(--ink); background: var(--scale); border: 1px solid var(--line);
  padding: 3px 10px; border-radius: 999px; cursor: pointer; }
::slotted(.pb-follow) { font: inherit !important; font-size: 12px !important; color: var(--ink) !important; background: var(--scale) !important;
  border: 1px solid var(--line) !important; padding: 3px 10px !important; border-radius: 999px !important; cursor: pointer !important; }
/* Greyed out while the keyboard decides them (followDevice) */
.pad-bar button:disabled { opacity: 0.4; pointer-events: none; }
::slotted(button:disabled) { opacity: 0.4 !important; pointer-events: none !important; }
/* What the view says of the keyboard's own layout while "key on my Exquis" reads it (followDevice) */
.device-note { font-size: 12px; color: var(--muted); margin: 6px 0 0; text-align: center; }
.pb-follow[aria-pressed="true"] { background: var(--chord); color: var(--panel); border-color: var(--chord); }
::slotted(.pb-follow[aria-pressed="true"]) { background: var(--chord) !important; color: var(--panel) !important; border-color: var(--chord) !important; }
`;

/**
 * The on-screen Exquis: the pads, the buttons under them, the legend and the settings (the file's comment above).
 * @tagname exquis-view
 * @summary The on-screen Exquis keyboard: pads, chord, scale and the notes sounding.
 * @fires settings-change - {settings, place}: a setting or a button changed the settings
 * @fires pad0-move - {base, by}: pad 0 is on another note ("hand", "page" or "keyboard")
 * @fires shape-change - {wide}: after each drawing, whether the view is wider than tall
 * @slot caption - under the title
 * @slot bar - after the buttons under the pads (the host's switches)
 * @slot below-bar - under the buttons
 * @slot settings - at the end of More settings (the host's Keyboard chooser)
 * @csspart title - the "Exquis" heading
 * @csspart pads - the pads' SVG
 * @csspart bar - the buttons under the pads
 * @csspart legend - the legend, three rows
 * @csspart gear - the More settings button
 * @csspart settings - the settings, shown by the gear
 * @cssprop --panel - the background behind labels and the pressed buttons' text (tokens.css, the app's palette)
 * @cssprop --ink - text
 * @cssprop --muted - quieter text, the degrees, the pitch arrow
 * @cssprop --line - the pads' borders and the lines
 * @cssprop --chord - the chord's borders, labels and triangles
 * @cssprop --chord-soft - the chord's root pad
 * @cssprop --scale - the buttons' background
 * @cssprop --held - a sounding note's fill
 * @cssprop --pad - a pad outside the scale
 * @cssprop --pad-ink - the note names
 * @cssprop --pad-scale - a pad of the scale
 * @cssprop --pad-altered - the line of a scale note outside plain major / natural minor, and the mark of a note added beside the scale
 * @cssprop --tonic - the tonic's pad
 * @cssprop --tonic-ink - the names on the tonic's pad
 * @cssprop --left - the left hand's fill
 * @cssprop --right - the right hand's fill
 * @cssprop --fill-max - the opacity of a sounding note's fill
 * @cssprop --lit-ink - the names on a filled pad
 * @cssprop --hover - a chord pointed at
 * @cssprop --hover-soft - its root pad
 */
export class ExquisView extends LitElement {
  static styles = STYLES;

  constructor() {
    super();
    this.store = memoryStore();
    /** @type {any} */
    this.settings = null;
    this.follow = true;
    this.arrowNote = () => "";
    /** @type {any} */
    this._pads = null;
    this._key = null; this._chord = null; this._pointed = null; this._held = null; this._hands = false;
    this._due = false;
  }

  render() {
    const follow = this.follow;
    return html`<h2 part="title">Exquis</h2><slot name="caption"></slot><svg class="exquis-pads" part="pads" viewBox="0 0 270 420" role="img" aria-label=${t("Exquis pads with the current chord and scale")}></svg><div class="pad-bar" part="bar" role="toolbar" aria-label=${t("Move the pads")}>${MOVES().map(([by, what]) =>
        html`<span class="pb-group"><button data-move="base" data-by=${by}>${ARROW}</button><small>${what}</small><button data-move="base" data-by=${-by}>${ARROW}</button></span>`)}<span class="pb-group"><button data-move="turn" data-by="-90" title=${t("Turn the pads a quarter left")}>⟲</button><small>${t("turn")}</small><button data-move="turn" data-by="90" title=${t("Turn the pads a quarter right")}>⟳</button></span>${follow ? html`<button class="pb-follow" data-move="follow" aria-pressed="true" title=${t("Place the pads by the song (the tonic at the bottom left, the octave the notes sit in; for a whole song, the note that shows the most of it). Moving them by hand stops it")}>${t("follow the song")}</button>` : nothing}<button class="pb-follow" data-move="tonnetz" aria-pressed="false" title=${t("The chord as a triangle through its three pads, and the three chords one flip away (P, L, R: two notes kept, one moved by a half or whole step) as dashed triangles beside it. Point at a letter for the move. Once the key is known, the key's own chords are shaded faintly around it, each with its numeral (I ii iii IV V vi in a major key): one copy of each, their roots kept within an octave so they sound close together, joined side by side where they can be (in C major two groups, such as Am C Em G beside Dm F). With nothing played, the chord playing goes to its place among them, so the key's chords stay put. A diminished or augmented chord (vii°, ♭III+) is three pads in a line, drawn as a dashed line")}>${t("chord triangles")}</button><button class="pb-follow" data-move="layout" aria-pressed="false" title=${t("Lay the notes out as the tilted Tonnetz: hold the keyboard turned 60° clockwise, so its long diagonal (pad 0 to pad 60) runs left to right, and set it in the Exquis app as an isomorphic layout with up-left (3st) = 4 and up-right (4st) = 7. A 5th from each pad to the next one on the right, a major 3rd up-right, a minor 3rd down-right; about 6 octaves, every note on one pad only, the lowest at the left end. Every major chord is then a triangle pointing up, every minor chord one pointing down. Off: the Exquis layout, held straight, a half step across")}>${t("Tonnetz layout")}</button><slot name="bar"></slot></div><slot name="below-bar"></slot><p class="device-note" hidden></p><div class="legend" part="legend"><div class="lg-row"><b>${t("Key")}</b><span class="lg-tonic" title=${t("The key's home note (degree 1), filled on every pad as on the instrument")} .textContent=${t("tonic")}></span><span class="lg-scale" title=${t("The notes of the key's scale")}>${t("scale")}</span><span class="lg-altered" title=${t("Scale notes that plain major or natural minor don't have: the notes that give the key its colour, like F♯ in A Dorian or G♯ in E Phrygian dominant. A line inside the pad, while the note is in the chord or sounding")} .textContent=${t("altered")}></span><span class="lg-added" title=${t("Notes used beside the key's scale, with their role: in a minor key the leading tone (G♯ in A minor, the 3rd of the E chord that pulls home) and the raised 6th. Not scale notes: a plain pad, its edge dashed, with a line inside while the note is in the chord or sounding")} .textContent=${t("added")}></span></div><div class="lg-row"><b>${t("Chord")}</b><span class="lg-root" title=${t("The chord's root: a thick border, its pad tinted")} .textContent=${t("root")}></span><span class="lg-tone" title=${t("The chord's other notes: a thin border")}>${t("other chord notes")}</span><span class="lg-outside" title=${t("A note of the chord that isn't in the key's scale (a borrowed or secondary chord): its border is dotted")}>${t("chord note outside the scale")}</span><span class="lg-hover" title=${t("A chord you point at (in the chord history, on the roll's lane while paused; in a song, under the roll and in its chords too): dashed in its own colour; the chord playing stays faint")}>${t("chord pointed at")}</span></div><div class="lg-row"><b>${t("Playing")}</b><span class="lg-held" title=${t("The notes sounding fill their pad")}>${t("sounding")}</span><span class="lg-off" title=${t("Hatched, in the note's colour (or its hand's)")}>${t("sounding, outside the scale")}</span><span class="lg-left hands">${t("left hand")}</span><span class="lg-right hands">${t("right hand")}</span></div></div><button class="gear" part="gear" style="margin-top:6px">${t("More settings")}</button><div class="settings" part="settings"><label>${t("Bottom-left pad")} <select name="base-note"></select><select name="base-oct"></select></label>${follow ? html`<label title=${t("Bottom-left pad on the key's tonic, in the octave that puts the notes played in the middle of the pads. Untick to freeze it.")}><input type="checkbox" name="base-auto"> ${t("follow the song")}</label>` : nothing}<label title=${t("A note can sit on several pads: show the one closest to the other notes played, the others faint")}>${t("Repeated notes")} <select name="unisons"><option value="focus">${t("one pad, others faint")}</option><option value="all">${t("all pads")}</option></select></label><label title=${t("Which note each pad plays. Exquis: the instrument's own, a half step from one pad to the next across, a 5th two rows up. Tilted Tonnetz: the keyboard held turned 60° clockwise (its long diagonal left to right), set in the Exquis app as an isomorphic layout with up-left (3st) = 4 and up-right (4st) = 7; a 5th across, a major 3rd up-right, a minor 3rd down-right, about 6 octaves with every note on one pad only, so each major or minor chord is a triangle of pads side by side")}>${t("Note layout")} <select name="pad-layout"><option value="exquis">${t("Exquis (a half step across)")}</option><option value="tonnetz">${t("Tilted Tonnetz (a 5th across, keyboard turned 60° clockwise)")}</option></select></label><label>${t("Bottom row")} <select name="bottom"><option value="6">${t("6 pads")}</option><option value="5">${t("5 pads")}</option></select></label><label>${t("Rotation")} <select name="rotation"><option value="0">0°</option><option value="90">${t("90° (clockwise)")}</option><option value="180">180°</option><option value="270">270°</option></select></label><label>${t("Labels")} <select name="labels"><option value="both">${t("names and degrees")}</option><option value="names">${t("note names")}</option><option value="degrees">${t("degrees in the key")}</option><option value="none">${t("none")}</option></select></label><slot name="settings"></slot></div>`;
  }

  // The drawing, handed the markup once it is there; what was set before goes to it
  firstUpdated() {
    // the guides' Do Ré Mi names when the reader chose them (docs/guide_site.js GuideSite.watchNames; none in the app)
    /** @type {any} */ (globalThis).GuideSite?.watchNames?.(this.renderRoot);
    const send = (type, detail) => this.dispatchEvent(new CustomEvent(type, { detail, bubbles: true, composed: true }));
    this._pads = exquisPads(this.renderRoot, {
      store: this.store, layout: this.settings, follow: this.follow, arrowNote: () => this.arrowNote(),
      onShape: (wide) => send("shape-change", { wide }),
      onSettings: (place) => send("settings-change", { settings: this.settings, place }),
      onMove: (base, by) => send("pad0-move", { base, by }),
    });
    if (this._key) this._pads.setKey(this._key);
    this._pads.setChord(this._chord, this._pointed);
    if (this._held) this._pads.setHeld(this._held.levels, this._held.hands, this._held.byHand);
    if (this._hands) this._pads.setHands(true);
  }
  // The drawing, made now if the element is connected and not yet rendered (a page calls it right after adding it)
  _now() {
    if (!this._pads && this.isConnected && !this.hasUpdated) this.performUpdate();
    return this._pads;
  }
  // Drawn again once, at the end of the current task's microtasks, after the key or the chords changed
  _later() {
    if (this._due) return;
    this._due = true;
    queueMicrotask(() => { if (this._due) this.draw(); });
  }

  get key() { return this._key; }
  set key(k) { this._key = k; this._now()?.setKey(k); this._later(); }
  get chord() { return this._chord; }
  set chord(c) { this._chord = c; this._now()?.setChord(c, this._pointed); this._later(); }
  get pointed() { return this._pointed; }
  set pointed(c) { this._pointed = c; this._now()?.setChord(this._chord, c); this._later(); }
  get held() { return this._held; }
  set held(h) { this._held = h; if (h) this._now()?.setHeld(h.levels, h.hands, h.byHand); }
  get hands() { return this._hands; }
  set hands(on) { this._hands = !!on; this._now()?.setHands(this._hands); }
  get padArea() { return this.renderRoot && this._now() ? this.renderRoot.querySelector(".exquis-pads") : null; }

  draw() { this._due = false; this._now()?.draw(); }
  followDevice(notes) { this._now()?.followDevice(notes); }
  setBase(base) { this._now()?.setBase(base); }
  showBaseInfo() { this._now()?.showBaseInfo(); }
  padNotes(set) { const pads = this._now(); return pads ? pads.padNotes(set) : []; }
  reset() { this._key = null; this._held = null; this._now()?.reset(); }
}
if (!customElements.get("exquis-view")) customElements.define("exquis-view", ExquisView);
