/* The on-screen Exquis beside a guide's text: the live page's own instrument panel (<instrument-panel>,
   hearsight/webui/instrument_panel.js, with its host panel_host.js, its view exquis_view.js drawn by exquis_pads.js and
   its link to the keyboard exquis_link.js), so a chord tapped in
   a page of the guides (docs/start.html and the other tabs of the journey) or docs/layouts.html is seen on the pads exactly as the live page draws the chord
   playing, in the key of the figure it comes from, and on the physical Exquis with the panel's switches.

   The method. The panel's files are loaded from where the repository keeps them, ../hearsight/webui/ (the app serves
   the guides at /docs/ and the files beside them; scripts/guides.py does too),
   else from beside the page (a published copy of a guide carries the seven files, COMPONENT, next to it): the panel is
   an ES module, imported (MODULES), which imports the rest, theory.js and util.js and Lit through the import map
   docs/guide_theory.js writes, once the guides' music theory has loaded (docs/guide_theory.js); a single-file build of
   the guide carries them and has defined the panel by then (docs/guide_modules.js). The panel talks to the
   guide through its properties only (hand). Its look is its own (shadow DOM): the guides' figure styles do not reach
   the pads, and the view's heading is given the guides' look through its part, title. The caption and the switches'
   line are the guide's elements, in the panel's slots caption and below-bar. When
   neither answers, no panel and no button appear and the page works as before, without the keyboard's switches either. One
   panel is built (no "follow the song": the guide places the pads), with the view's own buttons, legend and
   settings, so the reader can set the pads as their keyboard is, and the panel's keyboard switches and chooser, the
   live page's ("light my Exquis", "key on my Exquis" with the keyboard's layout followed, Keyboard in More settings):
   its link (LINK) may light the keyboard through the PC (the app's lights relay: from a phone too), puts the lights out
   while the page is hidden (the last guide shown lights the keyboard), and lights each chord struck until the next,
   not a chord pointed at. What the switches say (through the PC or from this browser, the keyboard's name, an error)
   on one line under the bar of buttons, so that the pads never move when it changes.
   The panel's switch shows a piano instead of the pads (<piano-view>, hearsight/webui/piano_view.js), for a reader who
   has only a piano: the same key, chord and notes sounding (one by one in an arpeggio) on its keys. The choice is
   kept under transcriptor.instrument, the live page's too, so it holds on every page; the
   panel's labels name the one shown, its open button says "Instrument". The keyboard's switches stay: they reach a physical Exquis.
   - GuideExquis.show(chord, key, options): chord {name, root, pcs, notes}: its root and notes as pitch classes,
     `notes` the MIDI notes sounding; key {tonic, scale, names, label}: its tonic and scale as pitch classes, the 12
     note names it spells, its name ("C major"); key null keeps the key shown. A chord struck is drawn as the
     live page's chord playing (borders, thick on the root) with its exact notes filling their pads, until the
     next one, and lit on the keyboard as long; chord null with a key: the key alone (a new key or level: nothing
     struck yet, nothing lit). options.pointed: a chord pointed at (hover, keyboard focus), drawn in the live page's
     "pointed" look (dashed) over the last one struck, which stays faint under it; null takes the pointer away. The
     key goes to the keyboard's scale display too, while its switch is on. options.onsets: when each note of the
     chord starts (what GuideSound.strike returns): an arpeggio's notes fill their pads, and light on the keyboard,
     one after another as they sound (lightSteps), its name and borders at once; every copy of a note (the same
     MIDI note on several pads) at once; each note out again when it ends (its onset's seconds), as on the live
     page, its fill dimming while held and fading out at the end by the live page's rule (Util.noteLevel); the next chord, or a stop of the sound, drops the lights still to come and puts out what is lit.
     A block: the whole chord at once, out at its end. No onsets: the whole chord until the next, as before.
   - The notes played on a MIDI keyboard ("play from my keyboard" under the pads, Chrome or Edge): each sounds, the
     notes held show as a chord, named, and the page gets the event "guide-keyboard" (played).
     GuideExquis.nameNotes(midis, names): {name, root, shape, pcs}, a chord's name from MIDI notes ("C major").
   - GuideExquis.hand(panel, key, chord, pointed, lit): what show hands the panel, its messages (for the tests);
     lit: the chord's notes filled now (all of them when left out).
   - GuideExquis.lightSteps(onsets): [{at, notes}], the notes lit from each start or end on; null for notes
     starting together with no end known.
     GuideExquis.lit(): the notes of the chord struck filled now (for the tests).
   - GuideExquis.onDeviceKey(listener): listener(chosen, key) each time the keyboard's own key read ("key from my
     Exquis", panel_host.js) changes: key as the panel names it ({tonic, scale, names, label}), chosen as a guide's
     key chooser takes it (chooserKey). The guide sets its chooser, and its figures and chords follow; the pads
     already show the keyboard's key, and keep it whatever the chooser says while the switch is on.
   - GuideExquis.chooserKey(key): {tonic, minor, major}: minor when the scale has a minor third above the tonic and
     no major one (Dorian and Phrygian too); major, the tonic of the major key of the same notes for a chooser of
     major keys only (A minor: C, the notes the keyboard lights).
   - GuideExquis.baseFor(tonic, low): pad 0 on the key's tonic, the highest one not above `low`, the lowest note
     the page plays (its <body data-gx-low>: 48 in the chord moves, 36 in the two other guides), so that every
     note a chord sounds has a pad; never under C0, the menus' lowest.
   - GuideExquis.padLayout(): the pad layout the on-screen Exquis shows, as the reader chose it in the panel
     ("exquis" or "tonnetz", stored under padLayout as on the live page), read when asked, so that a guide plays a
     chord on the pads it lights.
   - For a page built round the reader's own Exquis (the Tonnetz game, docs/tonnetz.html):
     GuideExquis.connect(on): the notes played from the keyboard on or off, and when on its layout read once
     (readLayout); no lights, so nothing goes to the keyboard as notes are played (a promise; the browser may ask).
     readLayout(): the key read from the keyboard for a moment (Developer Mode on its other buttons), until its
     Snapshot gives the pads' notes, then left. keyOn(on): the page's key on the keyboard's scale display, held
     while on. transpose(n): the keyboard heard n half steps higher than it plays (the panel's, panel_host.js
     setTranspose). attach(el, slot): an element of the page's in the panel (slot below-bar by default). onKeyboard(listener):
     listener(state) with the link's state (exquis_link.js state()) now and after each change.
     onDeviceLayout(listener): listener(found, notes) with the keyboard's note on each pad while the key is on, and
     found = deviceLayout(notes), or null when they stop. onPlayed(listener): the notes played on a keyboard go to
     the listener, listener(notes, struck), and are neither sounded nor shown here: the page sounds and lights them.
     mark(midis): notes kept lit on the keyboard beside the notes sounding (the note a question asks from), [] for
     none. place(set): the on-screen pads laid out as the reader's keyboard ({pads: "tonnetz" or "exquis", base: pad
     0's MIDI note}), not stored, the guide no longer placing pad 0 by the key; null: the stored settings back.
     open(on): the panel opened or closed (kept, as its own buttons keep it).
     deviceLayout(notes): {pads, low} for the device's notes on its 61 pads (pad 0 first) when one of the two note
     layouts gives them all, the tilted Tonnetz (Theory.PAD_LAYOUTS.tonnetz, the pads as the player sees them,
     Theory.SEEN_PADS) or the Exquis's own (the same pads turned back, pads.unturn); else null.
     onGrid({pads, low, seen, steps, note, drawn}): where the keyboard's pads lie on a Tonnetz drawn as the guides
     draw it (a place [i, j]: i fifths right, j major thirds up-right; note(i, j) its MIDI note; drawn: the places
     shown). With the tilted Tonnetz the pads are places of the grid, seen pad [a, b] (a steps up-right, b up-left)
     at [-b, a + b] from pad 0's, which goes where the most pads land on places drawn holding their notes; with the
     Exquis's own layout, whose shapes are not the grid's, a place is on the keyboard when its note is on a pad.
     {on(i, j), count, places}: whether a place is on the keyboard, how many of the places drawn are, and the
     places of its 61 pads (the tilted Tonnetz; none with the Exquis's own layout, or no pad on a place drawn), so
     that the page can draw enough of the grid to hold them all. steps(layout, a, b):
     a pad's note above pad 0's (Theory.padNote); seen: Theory.SEEN_PADS. Pure, for the tests.
   The pad settings are the live page's, under the same keys and read and written the same way (`store`, as in
   hearsight/webui/index.html): pad layout, rotation, bottom row, labels, chord triangles, repeated notes. Pad 0:
   the stored one while the live page's "follow the song" is off (a move here is kept for the live page too);
   while it is on, the guide places pad 0 itself, on each key's tonic under the notes it plays (baseFor), and
   keeps that and its own moves to itself. The guide never writes "follow the song". Open or closed is kept under transcriptor.guidePanel.
   Where the panel sits: from 1400 px wide a column at the right edge, the text beside it, open at first, under the
   guides' top block while that is in view (the block keeps the window's width; the sticky bar under it is in the
   body, which leaves the column its room, so it ends where the column begins); from 700 px a card docked at the
   bottom right, kept below the page's sticky bar (an element marked data-gx-clear: every guide page has one,
   under the top block, with the page's key and the Sound menu) and below the guides' top block (the app's bar and
   the guides' row, docs/guide.css) while it is in view; on a phone a bottom sheet, closed at first, opened by the floating "Exquis" button. The column's room is
   kept before the page is first drawn: this script is read in <head>, and then sets html.gx-column and --gx-w
   from what is stored, for docs/guide.css's rule (the body's right padding); it is taken away again when the
   component cannot be loaded.
   Its size, by a grip (a pointer: mouse, pen or touch; or the arrow keys once it has the focus, Shift for bigger
   steps; a double click or double tap: back to the default size): the column's left edge sets its width (the
   text beside it gives way), the card's top-left corner its width and height, the sheet's top edge its height,
   from a strip that still shows the caption to nearly the whole screen. The pads fill the room they get. Sizes
   stay within the window (and below the sticky bar), also when it changes or the phone turns, and are kept per
   placement under transcriptor.guidePanelSize ({column: {w}, card: {w, h}, sheet: {h}}, px); GuideExquis.fitSize
   and keptSizes are those rules, for the tests.

   Limits: a classic script, loadable in Node (the document is touched only inside functions; module.exports when
   there is a `module`). The settings are read when the page loads: a change made on the live page meanwhile shows
   here after a reload. The fills follow the notes and fade as the live page's.
   One panel per page. The column's room is kept from what is stored when
   the script is read: a window resized meanwhile is put right once the component has loaded. */
var GuideExquis = (function () {
  "use strict";
  const W = typeof window !== "undefined" ? window : null;
  // The words in the page's language (docs/guide_site.js, GuideSite.t); the English where there is none (Node)
  const t = (s, v) => (typeof GuideSite === "object" && GuideSite.t ? GuideSite.t(s, v)
    : v ? s.replace(/\{(\w+)\}/g, (m, k) => String(v[k])) : s);
  const PLACES = ["../hearsight/webui/", ""];   // where the panel's files are looked for, in this order
  const COMPONENT = ["instrument_panel.js", "panel_host.js", "exquis_view.js", "exquis_pads.js", "exquis_link.js",
                     "piano_view.js", "piano_keys.js"];
  const MODULES = ["instrument_panel.js"];   // of COMPONENT, imported: it imports the others
  // The panel's link: the lights through the PC where the app has the keyboard, out while the page is hidden, the chord
  // struck only (the relay takes at most 32 notes, and a pointer moving over the figures would flicker the keyboard);
  // and the notes played on a MIDI keyboard, heard (hear: "play from my keyboard", played)
  const LINK = { relay: true, darkWhenHidden: true, pointedLit: false, hear: true };
  const WIDE = 1400, PHONE = 700;               // px: a column from WIDE, a card from PHONE, else a sheet
  const OCTAVE = 12, LOWEST = 12, HIGHEST = 83; // MIDI: 12 notes to the octave; pad 0 from C0 to B5, the menus'
  // px: the panel's sizes. The column at least COLUMN_MIN wide, leaving TEXT_MIN to the text; the card at least
  // CARD_MIN wide and tall, a MARGIN from the window's edges; the sheet at least SHEET_MIN tall (its caption shows),
  // a GAP under the top (or the sticky bar). STEP: an arrow key's step (STEPS with Shift)
  const COLUMN_MIN = 280, TEXT_MIN = 480, CARD_MIN = { w: 260, h: 160 }, MARGIN = 32, SHEET_MIN = 96, GAP = 16;
  const STEP = 24, STEPS = 96, DOUBLE_TAP = 400;   // ms between the taps of a double tap

  // The live page's store (hearsight/webui/index.html): one key per setting under "transcriptor.", JSON values
  const store = {
    get(k, d) { try { const v = localStorage.getItem("transcriptor." + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
    set(k, v) { try { localStorage.setItem("transcriptor." + k, JSON.stringify(v)); } catch {} },
  };

  // ---------------------------------------------------------------- the panel's size (pure: tested in Node)
  function placeOf(width) { return width >= WIDE ? "column" : width >= PHONE ? "card" : "sheet"; }
  // The limits of each placement's size, [least, most] px per dimension it has, in a window `win` {w, h, clear}
  // (clear: where the page's sticky bar ends, 0 without one)
  function limits(place, win) {
    const clear = win.clear || 0, most = (least, room) => [least, Math.max(least, Math.floor(room))];
    if (place === "column") return { w: most(COLUMN_MIN, win.w - TEXT_MIN) };
    if (place === "card") return { w: most(CARD_MIN.w, win.w - MARGIN), h: most(CARD_MIN.h, win.h - clear - MARGIN) };
    return { h: most(SHEET_MIN, win.h - clear - GAP) };
  }
  // A size asked for (dragged, typed, or read back from storage) within the limits: {w, h} of the dimensions the
  // placement has, whole px; a dimension missing or not a number is left out (its default size)
  function fitSize(place, size, win) {
    const out = {}, lim = limits(place, win);
    for (const [d, [least, most]] of Object.entries(lim)) {
      const v = size ? size[d] : undefined;
      if (typeof v === "number" && Number.isFinite(v)) out[d] = Math.round(Math.min(most, Math.max(least, v)));
    }
    return out;
  }
  // What is stored after a placement's size changes: the others as they were, this one's size (none: its default)
  function keptSizes(stored, place, size) {
    const out = {};
    for (const p of ["column", "card", "sheet"]) {
      const v = p === place ? size : stored && typeof stored === "object" ? stored[p] : null;
      const kept = {};
      if (v && typeof v === "object") for (const d of ["w", "h"]) if (typeof v[d] === "number" && Number.isFinite(v[d])) kept[d] = v[d];
      if (Object.keys(kept).length) out[p] = kept;
    }
    return out;
  }

  function baseFor(tonic, low) {
    const down = (((low - tonic) % OCTAVE) + OCTAVE) % OCTAVE;   // semitones down from the lowest note to the tonic
    const under = low - down;
    return under < LOWEST ? under + OCTAVE : under > HIGHEST ? under - OCTAVE : under;
  }
  const LOW = 48;   // the lowest note played, when the page does not say (C3)
  function padLayout() { return store.get("padLayout", "exquis"); }

  // What is shown, kept while the component loads: the key, the chord struck with its notes, the chord pointed at
  // (lit: the notes of it filled now, all of them when null)
  const shown = { key: null, chord: null, pointed: null, lit: null, marked: [] };
  let pads = null, layout = null, panel = null, button = null, what = null, placedFor = null, grip = null;

  // The notes on the pads as they sound, from the onsets the sound plays them at (GuideSound.onsets: {midi, at,
  // seconds}): each note lit from its start (an arpeggio's one after another) to its end, as the live page's pads
  // follow what is heard. [{at, notes}]: the notes sounding from `at` on (s from the strike), in the order they
  // started; null when the notes all start together and no end is known (a block or a note alone: the whole chord at
  // once, until the next)
  function lightSteps(onsets) {
    if (!onsets || !onsets.length) return null;
    const order = [...onsets].sort((a, b) => a.at - b.at), end = (o) => o.at + o.seconds;
    const ends = order.filter((o) => typeof o.seconds === "number" && o.seconds > 0);
    if (!ends.length && order.every((o) => o.at === order[0].at)) return null;
    const times = [...new Set([...order.map((o) => o.at), ...ends.map(end)])].sort((a, b) => a - b);
    return times.map((at) => ({ at, notes: order.filter((o) => o.at <= at && !(ends.includes(o) && end(o) <= at)).map((o) => o.midi) }));
  }
  // The lights still to come, on timers (the sound's are on the audio clock, started the same moment): dropped by
  // the next chord struck and by a stop of the sound (GuideSound.onStop), which also puts out what is lit
  let pending = [], hooked = false;
  function dropLights() { pending.forEach((t) => clearTimeout(t)); pending = []; }
  function stopped() {
    const was = pending.length || (shown.chord && lit().length);
    dropLights();
    if (fading) {   // what sounds ends now, fading out; what had not started never will
      const t = now() - fading.t0;
      fading.notes = fading.notes.filter((n) => n.at <= t).map((n) => ({ ...n, end: n.end === null ? t : Math.min(n.end, t) }));
    }
    if (was) { shown.lit = []; render(); }
  }
  // The fills of the chord struck as on the live page (Util.noteLevel: nearly full, dimmed towards half while held,
  // faded out after the note's end), drawn on each animation frame while any of them changes; without onsets (no
  // times known) the whole chord full until the next, as before. The keyboard's lights stay on or off (lit)
  let fading = null, framing = false;   // {t0: s on the page's clock at the strike, notes: [{midi, at, end}]}
  const now = () => (typeof performance !== "undefined" ? performance.now() : Date.now()) / 1000;
  function fillLevels() {
    if (!fading || typeof Util === "undefined" || !Util.noteLevel) return null;
    const t = now(), out = new Map();
    for (const n of fading.notes) {
      if (fading.t0 + n.at > t) continue;
      const level = Util.noteLevel({ seen: fading.t0 + n.at, off: n.end === null ? null : fading.t0 + n.end }, t);
      if (level > 0) out.set(n.midi, Math.max(level, out.get(n.midi) || 0));
    }
    return out;
  }
  function frame() {
    if (framing || !pads || !W || !W.requestAnimationFrame) return;
    framing = true;
    W.requestAnimationFrame(() => {
      framing = false;
      if (!fading || !shown.chord) return;
      const levels = fillLevels();
      pads.held = { levels, hands: new Map(), byHand: false };
      const t = now() - fading.t0, fill = Util.FILL;
      // frames while a note starts, dims, or fades: until the last one has faded out
      if (fading.notes.some((n) => (n.end !== null && t < n.end + fill.release) || t < n.at + 4 * fill.attack)) frame();
    });
  }
  function show(chord, key, options) {
    if (key) shown.key = key;
    if (options && options.pointed) { shown.pointed = chord || null; render(); return; }
    if (!hooked && typeof GuideSound !== "undefined" && GuideSound.onStop) { hooked = true; GuideSound.onStop(stopped); }
    dropLights();
    shown.chord = chord || null; shown.pointed = null;
    const onsets = options && options.onsets, steps = chord ? lightSteps(onsets) : null;
    // the chord's name and borders at once; its notes as they start (a block: at once), out when they end
    const together = !!steps && onsets.every((o) => o.at === onsets[0].at);
    fading = steps ? { t0: now(), notes: onsets.map((o) => ({ midi: o.midi, at: o.at, end: o.seconds > 0 ? o.at + o.seconds : null })) } : null;
    shown.lit = steps && !together ? [] : null;
    if (steps) pending = steps.filter((st) => !(together && st.at === onsets[0].at))
      .map((st) => setTimeout(() => { shown.lit = st.notes; render(); }, st.at * 1000));
    render();
  }
  // A chord's name from the MIDI notes held: the first shape holding exactly their notes (theory.js namedShape), as
  // "C major", "G dominant seventh" where the shape has words, else as the guide writes it ("C6/9"); with no shape,
  // the notes ("C D"). {name, root (the shape's, else the lowest note's), shape (or null), pcs}; names: the 12 note
  // names to spell with (default: C major's, flats)
  // The shapes' words (Theory.TABLES.shapeTables.words) in the page's language
  const WORDS = () => ({ major: t("major"), minor: t("minor"), diminished: t("diminished"), augmented: t("augmented"),
    "major seventh": t("major seventh"), "dominant seventh": t("dominant seventh"), "minor seventh": t("minor seventh"),
    "half-diminished seventh": t("half-diminished seventh"), "diminished seventh": t("diminished seventh"),
    "minor-major seventh": t("minor-major seventh"), sixth: t("sixth"), "minor sixth": t("minor sixth"),
    "added ninth": t("added ninth"), ninth: t("ninth"), "major ninth": t("major ninth"), "minor ninth": t("minor ninth"),
    eleventh: t("eleventh"), thirteenth: t("thirteenth") });
  function nameNotes(midis, names) {
    const T = typeof Theory !== "undefined" ? Theory : null;
    const pcs = [...new Set([...midis].sort((a, b) => a - b).map((m) => ((m % OCTAVE) + OCTAVE) % OCTAVE))];
    if (!T || !pcs.length) return { name: "", root: null, shape: null, pcs };
    const N = names || T.TABLES.flats, c = pcs.length > 1 ? T.namedShape(pcs) : null;
    const word = c && T.TABLES.shapeTables.words[c[1]];
    const name = c ? (word ? `${N[c[0]]} ${WORDS()[word] || word}` : T.shapeName(c, N)) : pcs.map((p) => N[p]).join(" ");
    return { name, root: c ? c[0] : pcs[0], shape: c ? c[1] : null, pcs };
  }
  // The notes played on a MIDI keyboard ("play from my keyboard", panel_host.js): the note struck sounds (the
  // keyboard may make none of its own: an Exquis doesn't), the notes held are shown as one chord, named, until the
  // next; and the page hears them (the event "guide-keyboard" on the document, detail {notes, struck, name, root,
  // shape, pcs}: the Start page lights them on its drawing)
  const takers = [];
  function played(notes, struck) {
    const said = nameNotes(notes);
    if (takers.length) for (const f of takers) f(notes, struck);   // the page sounds and shows them
    else {
      if (struck !== null && typeof GuideSound !== "undefined") GuideSound.strike([struck], 1.6);
      if (notes.length) show({ name: said.name, root: said.root, pcs: said.pcs, notes }, null, {});
    }
    if (typeof CustomEvent === "function")
      document.dispatchEvent(new CustomEvent("guide-keyboard", { detail: { notes, struck, ...said } }));
  }
  // The notes of the chord struck filled on the pads now (and lit on the keyboard), for the tests
  function lit() { return shown.chord ? shown.lit || shown.chord.notes : []; }

  // The panel's messages: the key, the chord struck with its notes (sounding until the next one, on the pads and on
  // the keyboard), the chord pointed at
  // The keyboard's key as a guide's chooser takes it. Facts of 12 notes to the octave (the thirds, MIDI's octave)
  const MINOR_THIRD = 3, MAJOR_THIRD = 4;
  function chooserKey(k) {
    const has = (d) => k.scale.includes((k.tonic + d) % OCTAVE), minor = has(MINOR_THIRD) && !has(MAJOR_THIRD);
    return { tonic: k.tonic, minor, major: minor ? (k.tonic + MINOR_THIRD) % OCTAVE : k.tonic };
  }
  const deviceListeners = [];
  function onDeviceKey(listener) { deviceListeners.push(listener); }

  function hand(to, key, chord, pointed, on, levels, marked) {
    if (key) to.key = { tonic: key.tonic, scale: key.scale, altered: [], names: key.names, label: key.label };
    const plain = (c) => (c ? { name: c.name, root: c.root, pcs: c.pcs } : null), notes = chord ? on || chord.notes : [];
    to.chord = plain(chord);
    to.pointed = plain(pointed);
    to.held = { levels: levels || new Map(notes.map((n) => [n, 1])), hands: new Map(), byHand: false };
    to.sounding = marked && marked.length ? [...new Set([...notes, ...marked])] : notes;
    to.draw();
  }
  function render() {
    if (!pads) return;
    const { key, chord, pointed } = shown;
    // Following the song on the live page: here pad 0 goes on this key's tonic under the page's notes, once per key
    if (key && layout.auto && !placed && placedFor !== key.tonic) {
      placedFor = key.tonic;
      pads.view.setBase(baseFor(key.tonic, +document.body.dataset.gxLow || LOW));
    }
    hand(pads, key, chord, pointed, shown.lit, chord ? fillLevels() : null, shown.marked);
    if (fading && chord) frame();
    what.textContent = what.title = [key && key.label, chord && chord.name, pointed && t("pointing at {name}", { name: pointed.name })].filter(Boolean).join(" · ");
    clearBar();
  }

  // ---------------------------------------------------------------- the reader's own Exquis (the Tonnetz game)
  // The device's pads as the player sees them in each note layout: the tilted Tonnetz held turned (Theory.SEEN_PADS),
  // the Exquis's own held straight (the same pads turned back: pads.unturn, (a, b) to (-b, a + b))
  const unturn = ([a, b]) => [-b, a + b];
  function deviceLayout(notes, seen, steps) {
    if (!notes || !seen || notes.length !== seen.length) return null;
    for (const pads of ["tonnetz", "exquis"]) {
      const at = pads === "tonnetz" ? seen : seen.map(unturn);
      if (at.every(([a, b], k) => notes[k] === notes[0] + steps(pads, a, b))) return { pads, low: notes[0] };
    }
    return null;
  }
  function onGrid({ pads, low, seen, steps, note, drawn }) {
    if (pads === "exquis") {
      const held = new Set(seen.map(unturn).map(([a, b]) => low + steps("exquis", a, b)));
      const on = (i, j) => held.has(note(i, j));
      return { on, count: drawn.filter(([i, j]) => on(i, j)).length, places: [] };
    }
    // each pad's place from pad 0's, and its note; pad 0 where the most pads fall on places drawn holding their notes
    const from = seen.map(([a, b]) => [-b, a + b, low + steps("tonnetz", a, b)]);
    const votes = new Map();
    for (const [i, j] of drawn) for (const [di, dj, m] of from) {
      if (note(i, j) !== m) continue;
      const k = (i - di) + "," + (j - dj);
      votes.set(k, (votes.get(k) || 0) + 1);
    }
    let best = null, most = 0;
    for (const [k, n] of votes) if (n > most) { most = n; best = k; }
    const [i0, j0] = best ? best.split(",").map(Number) : [0, 0];
    const list = best ? from.map(([di, dj]) => [i0 + di, j0 + dj]) : [], places = new Set(list.map((p) => p.join()));
    return { on: (i, j) => places.has(i + "," + j), count: most, places: list };
  }
  const kbListeners = [], layoutListeners = [];
  let kbState = null;
  function onKeyboard(listener) { kbListeners.push(listener); if (kbState) listener(kbState); }
  function onDeviceLayout(listener) { layoutListeners.push(listener); }
  function onPlayed(listener) { takers.push(listener); }
  function mark(midis) {
    const next = [...(midis || [])];
    if (next.join() === shown.marked.join()) return;
    shown.marked = next;
    render();
  }
  // The on-screen pads as the reader's keyboard: its layout and pad 0, kept apart from the stored settings
  let placed = null;
  function place(set) {
    placed = set && set.pads ? { pads: set.pads, base: set.base } : null;
    if (pads) placeNow();
  }
  function placeNow() {
    if (!pads.view || !pads.view.setBase) return;   // the piano: nothing to place
    if (placed) {
      Object.assign(layout, { pads: placed.pads, bottom: 6, auto: false });   // the device's 61 pads: a bottom row of 6
      pads.view.setBase(placed.base);
    } else {
      Object.assign(layout, { pads: store.get("padLayout", "exquis"), bottom: store.get("bottom", 6), auto: store.get("baseAuto", true) });
      if (!layout.auto) pads.view.setBase(store.get("base", 48));
      placedFor = null;
    }
    render();
  }
  // The notes played from the keyboard, and its layout read once: nothing is sent to it for each note (no lights),
  // and its Developer Mode is entered only for the read, then left (keyOn holds it for the key display)
  async function connect(on) {
    const link = pads && pads.keyboard;
    if (!link) return false;
    await link.hear(on);
    if (on) await readLayout();
    return true;
  }
  // The keyboard's note on each pad, read once: its key read for a moment ("key from my Exquis", which sends nothing
  // of the page's), until its Snapshot comes or READ_MS pass, then switched off again; nothing when a key switch is
  // already on (the layout comes with it)
  const READ_MS = 4000;
  let reading = false;   // the keyboard's key read only for its layout: not handed to the page as its key
  async function readLayout() {
    const link = pads && pads.keyboard;
    if (!link || link.state().key.on) return false;
    let got = null;
    const came = new Promise((done) => { got = (found, notes) => { if (notes) done(); }; layoutListeners.push(got); setTimeout(done, READ_MS); });
    reading = true;
    await link.key("exquis");
    await came;
    layoutListeners.splice(layoutListeners.indexOf(got), 1);
    if (link.state().key.dir === "exquis") await link.key(false);
    reading = false;
    return true;
  }
  // The page's key on the keyboard's own scale display, held while on (Developer Mode on its other buttons only)
  async function keyOn(on) {
    const link = pads && pads.keyboard;
    if (!link) return false;
    await link.key(on ? "page" : false);
    return true;
  }
  // The keyboard heard n half steps higher than it plays (the panel's transpose)
  let moved = 0;
  function transpose(n) { moved = n; if (pads && pads.transpose) pads.transpose(n); }
  // An element of the page's in the panel, under its buttons (slot below-bar) or another slot
  const extras = [];
  function attach(el, slot = "below-bar") { el.slot = slot; extras.push(el); if (pads) pads.append(el); }
  function open(on) { if (panel) setOpen(!!on, true); }

  // ---------------------------------------------------------------- loading the component
  async function component() {
    if (customElements.get("instrument-panel")) return true;   // a single-file build's own module defined it
    for (const at of PLACES) {
      try {
        await Promise.all(MODULES.map((file) => import(new URL(at + file, document.baseURI).href)));
        if (customElements.get("instrument-panel")) return true;
      } catch (e) { /* the next place */ }
    }
    return false;
  }

  // ---------------------------------------------------------------- the panel
  const STYLE = `
.gx-panel { position: fixed; z-index: 30; box-sizing: border-box; display: flex; flex-direction: column; overflow: hidden;
  background: var(--panel, #fff); color: var(--ink, #1d1d1f); border: 1px solid var(--line, #ddd); padding: 10px 12px 12px;
  font: 14px/1.4 var(--font-app); }
.gx-panel[hidden], .gx-open-btn[hidden] { display: none; }
/* The view scrolls inside the panel (the close button and the grip stay put); the pads as wide as the panel, and
   no taller than the view shows under the caption (fitPads): the buttons and the legend scroll under them */
.gx-panel .gx-view { flex: 1 1 auto; min-height: 0; overflow: hidden auto; overscroll-behavior: contain; }
.gx-panel instrument-panel::part(pads) { flex: none; max-width: none; }
.gx-grip { position: absolute; z-index: 2; touch-action: none; user-select: none; -webkit-user-select: none; display: flex;
  justify-content: center; align-items: center; color: var(--muted, #666); }
.gx-grip::before { content: ""; display: block; background: currentColor; opacity: .45; border-radius: 3px; }
.gx-grip:hover::before, .gx-grip:focus-visible::before, .gx-grip.gx-pulling::before { opacity: .9; }
.gx-grip:focus-visible { outline: 2px solid var(--chord, #1d4ed8); outline-offset: -2px; }
.gx-panel .gx-close { position: absolute; top: 4px; right: 4px; z-index: 1; min-width: 44px; min-height: 44px; border: 0; background: none;
  color: var(--muted, #666); font-size: 20px; cursor: pointer; border-radius: 8px; }
.gx-panel .gx-close:hover { color: var(--ink, #000); }
/* the caption on one line, cut short (a second line would push the pads down); the whole of it in its title */
.gx-panel .gx-what { margin: 0 44px 4px 0; min-height: 1.4em; color: var(--muted, #666); font-size: 13px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
/* the view's heading as the guides' own (the view's look is the live page's) */
/* the panel's switch (Exquis | piano) on the left, clear of the close button */
.gx-panel instrument-panel::part(choose) { margin-right: 44px; }
.gx-panel instrument-panel::part(title) { margin: 0 0 2px; padding: 0; border: 0; font-size: 1rem; line-height: 1.4; color: inherit;
  text-transform: none; letter-spacing: normal; font-weight: bold; }
/* what the keyboard's switches say, one line under the bar of buttons, cut short (the whole of it in its title) */
.gx-panel .gx-lights-status { margin: 4px 0 0; max-width: 100%; color: var(--muted, #666); font-size: 12px; line-height: 1.4;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.gx-panel .gx-lights-status[hidden] { display: none; }
.gx-open-btn { position: fixed; z-index: 29; right: 16px; bottom: max(16px, env(safe-area-inset-bottom, 0px)); min-height: 44px;
  min-width: 44px; padding: 0 18px; border-radius: 999px; border: 1px solid var(--line, #ddd); background: var(--panel, #fff);
  color: var(--ink, #1d1d1f); font: 600 15px var(--font-app); cursor: pointer;
  box-shadow: 0 4px 16px rgb(0 0 0 / .18); }
/* The sizes the reader set (--gx-w, --gx-h on the root element, within the limits of limits()); without them
   the defaults */
@media (min-width: ${WIDE}px) {
  .gx-panel { top: var(--gx-top, 0px); right: 0; bottom: 0; width: var(--gx-w, 360px); border-width: 0 0 0 1px; }
  .gx-grip { left: 0; top: 0; bottom: 0; width: 12px; cursor: ew-resize; }
  .gx-grip::before { width: 4px; height: 44px; }
}
@media (min-width: ${PHONE}px) and (max-width: ${WIDE - 0.02}px) {
  .gx-panel { right: 16px; bottom: 16px; width: min(var(--gx-w, 340px), calc(100vw - ${MARGIN}px)); height: var(--gx-h, auto);
    max-height: calc(100vh - var(--gx-clear, 0px) - ${MARGIN}px); max-height: calc(100dvh - var(--gx-clear, 0px) - ${MARGIN}px);
    border-radius: 12px; box-shadow: 0 8px 28px rgb(0 0 0 / .22); }
  .gx-grip { left: 0; top: 0; width: 32px; height: 32px; cursor: nwse-resize; border-top-left-radius: 12px; }
  .gx-grip::before { width: 12px; height: 12px; background: none; border: solid currentColor; border-width: 3px 0 0 3px; border-radius: 3px 0 0 0; }
  .gx-panel instrument-panel::part(title), .gx-panel instrument-panel::part(choose) { margin-left: 24px; }
}
@media (max-width: ${PHONE - 0.02}px) {
  .gx-panel { left: 0; right: 0; bottom: 0; height: var(--gx-h, auto); max-height: min(65vh, calc(100vh - var(--gx-clear, 0px) - ${GAP}px));
    border-width: 1px 0 0; border-radius: 14px 14px 0 0; box-shadow: 0 -6px 24px rgb(0 0 0 / .2); padding-top: 22px;
    padding-bottom: max(12px, env(safe-area-inset-bottom, 0px)); }
  .gx-panel.gx-sized { max-height: calc(100vh - var(--gx-clear, 0px) - ${GAP}px); max-height: calc(100dvh - var(--gx-clear, 0px) - ${GAP}px); }
  .gx-grip { left: 0; right: 48px; top: 0; height: 44px; align-items: flex-start; padding-top: 8px; box-sizing: border-box; cursor: ns-resize; }
  .gx-grip::before { width: 40px; height: 5px; margin-left: 48px; }
  /* the instrument's switch below the grip's strip (44 px from the top), where a tap reaches it */
  .gx-panel instrument-panel::part(choose) { margin-top: 24px; }
}`;

  function setOpen(open, keep) {
    panel.hidden = !open;
    button.hidden = open;
    button.setAttribute("aria-expanded", String(open));
    document.documentElement.classList.toggle("gx-column", open && W.innerWidth >= WIDE);
    if (keep) store.set("guidePanel", open);
    clearBar();
    applySize();
  }
  // The card and the sheet stay below the page's bars, where they are now: its sticky bar (data-gx-clear), lower
  // down before the page is scrolled and at the top once it sticks, and the guides' top block while it is in view
  const BARS = "[data-gx-clear], .guide-top";
  function barBottom() {
    let low = 0;
    for (const bar of document.querySelectorAll(BARS)) low = Math.max(low, Math.ceil(bar.getBoundingClientRect().bottom));
    return low;
  }
  function clearBar() {
    if (!panel) return;
    panel.style.setProperty("--gx-clear", barBottom() + "px");
    // The column begins under the page's top block (guide.css gives the block the window's whole width)
    const top = document.querySelector(".guide-top");
    panel.style.setProperty("--gx-top", (top ? Math.max(0, Math.ceil(top.getBoundingClientRect().bottom)) : 0) + "px");
  }

  // ---------------------------------------------------------------- resizing the panel
  const SIZE_KEY = "guidePanelSize";
  const here = () => ({ w: W.innerWidth, h: W.innerHeight, clear: barBottom() });
  let sized = {}, drag = null, lastTap = -Infinity;
  // The size kept for the placement the window gives now, within this window: on the root element, and said by the grip
  function applySize(size) {
    const place = placeOf(W.innerWidth), root = document.documentElement.style;
    sized = fitSize(place, size || (store.get(SIZE_KEY, null) || {})[place], here());
    for (const d of ["w", "h"]) {
      if (sized[d] === undefined) root.removeProperty("--gx-" + d); else root.setProperty("--gx-" + d, sized[d] + "px");
    }
    panel.classList.toggle("gx-sized", sized.h !== undefined);
    if (!panel.hidden) fitPads();
    const main = place === "sheet" ? "h" : "w", [least, most] = limits(place, here())[main];
    const r = panel.hidden ? null : panel.getBoundingClientRect();
    const now = sized[main] !== undefined ? sized[main] : r ? Math.round(main === "w" ? r.width : r.height) : least;
    grip.setAttribute("aria-orientation", place === "sheet" ? "horizontal" : "vertical");
    grip.setAttribute("aria-valuemin", String(least));
    grip.setAttribute("aria-valuemax", String(most));
    grip.setAttribute("aria-valuenow", String(Math.min(most, Math.max(least, now))));
    grip.setAttribute("aria-valuetext", place === "card" && r ? t("{w} by {h} pixels", { w: Math.round(r.width), h: Math.round(r.height) })
      : main === "w" ? t("{n} pixels wide", { n: now }) : t("{n} pixels tall", { n: now }));
    grip.setAttribute("aria-label", t("{panel}: {how}", { panel: named(2), how: {
      column: t("drag its edge, or the left and right arrow keys; double-click for the default width"),
      card: t("drag its corner, or the arrow keys; double-click for the default size"),
      sheet: t("drag it up or down, or the up and down arrow keys; double-tap for the default height"),
    }[place] }));
  }
  // The pads fill the view's height under the heading and the caption, at most (their width sets the rest)
  function fitPads() {
    const v = panel.querySelector(".gx-view"), area = pads.view.padArea;
    if (!area) return;
    const above = area.getBoundingClientRect().top - v.getBoundingClientRect().top + v.scrollTop;
    area.style.maxHeight = Math.max(0, Math.floor(v.clientHeight - above)) + "px";
  }
  function keepSize() {
    store.set(SIZE_KEY, keptSizes(store.get(SIZE_KEY, null), placeOf(W.innerWidth), sized));
  }
  // From the size it has on screen, grown by dw, dh (px): the edges that move are the left and the top
  function grow(from, dw, dh) { applySize({ w: from.width + dw, h: from.height + dh }); }
  function grab(e) {
    if (e.button > 0) return;
    e.preventDefault();
    try { grip.setPointerCapture(e.pointerId); } catch (x) { /* a pointer already gone: the drag ends at once */ }
    grip.classList.add("gx-pulling");
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, from: panel.getBoundingClientRect(), moved: false };
  }
  function pull(e) {
    if (!drag || e.pointerId !== drag.id) return;
    const dw = drag.x - e.clientX, dh = drag.y - e.clientY;
    if (!drag.moved && Math.abs(dw) + Math.abs(dh) < 4) return;   // a tap, not a drag
    drag.moved = true;
    grow(drag.from, dw, dh);
  }
  function release(e) {
    if (!drag || e.pointerId !== drag.id) return;
    const moved = drag.moved;
    drag = null;
    grip.classList.remove("gx-pulling");
    if (moved) { keepSize(); lastTap = -Infinity; return; }
    if (e.type === "pointercancel") return;
    if (e.timeStamp - lastTap < DOUBLE_TAP) {   // a double tap or click: the default size again
      lastTap = -Infinity;
      store.set(SIZE_KEY, keptSizes(store.get(SIZE_KEY, null), placeOf(W.innerWidth), null));
      applySize();
    } else lastTap = e.timeStamp;
  }
  function press(e) {
    const step = e.shiftKey ? STEPS : STEP;
    const by = { column: { ArrowLeft: [step, 0], ArrowRight: [-step, 0] },
                 card: { ArrowLeft: [step, 0], ArrowRight: [-step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] },
                 sheet: { ArrowUp: [0, step], ArrowDown: [0, -step] } }[placeOf(W.innerWidth)][e.key];
    if (!by) return;
    e.preventDefault();
    grow(panel.getBoundingClientRect(), by[0], by[1]);
    keepSize();
  }

  // The open button says "Instrument" whatever the panel shows (its switch inside: Exquis or piano, kept under
  // "instrument"; a guitar may come later); the panel's labels name the one shown
  // (its words: the panel's label, the close button's, the grip's)
  const NAMED = {
    exquis: () => [t("The chords on the Exquis pads"), t("Close the Exquis"), t("Resize the Exquis panel")],
    piano: () => [t("The chords on a piano's keys"), t("Close the piano"), t("Resize the piano panel")],
  };
  function named(i) { return (NAMED[store.get("instrument", "piano")] || NAMED.piano)()[i]; }   // the panel's FIRST
  function nameIt() {
    // a page that keeps its screen bare (<body data-gx-icon>: the Tonnetz game) shows a keyboard in place of the word
    const icon = document.body.hasAttribute("data-gx-icon");
    button.textContent = icon ? "🎹" : t("Instrument");
    if (icon) button.setAttribute("aria-label", t("Instrument"));
    button.title = t("The chords on an instrument: the Exquis pads or a piano's keys (the switch inside the panel)");
    panel.setAttribute("aria-label", named(0));
    panel.querySelector(".gx-close").setAttribute("aria-label", named(1));
  }

  function build() {
    const style = document.createElement("style");
    style.textContent = STYLE;
    document.head.appendChild(style);
    panel = document.createElement("aside");
    panel.className = "gx-panel";
    panel.id = "gx-panel";
    panel.innerHTML = `<button type="button" class="gx-close" title="${t("Close")}">×</button>`
      + `<div class="gx-grip" role="separator" tabindex="0" title="${t("Drag to resize; double-click: the default size")}"></div>`
      + `<div class="gx-view"></div>`;
    grip = panel.querySelector(".gx-grip");
    grip.addEventListener("pointerdown", grab);
    grip.addEventListener("pointermove", pull);
    grip.addEventListener("pointerup", release);
    grip.addEventListener("pointercancel", release);
    grip.addEventListener("keydown", press);
    button = document.createElement("button");
    button.type = "button";
    button.className = "gx-open-btn";
    button.setAttribute("aria-controls", panel.id);
    document.body.append(panel, button);
    layout = { base: store.get("base", 48), bottom: store.get("bottom", 6), labels: store.get("labels", "both"),
               rotation: store.get("rotation", 0), auto: store.get("baseAuto", true), unisons: store.get("unisons", "focus"),
               tonnetz: store.get("tonnetz", false), pads: store.get("padLayout", "exquis") };
    // While the live page follows the song, pad 0 is placed here by the key and not written back
    // The piano starts, unless the reader chose, on the C under the lowest note the page plays (its bass in view)
    const low = +document.body.dataset.gxLow || LOW, pianoFrom = low - (((low % OCTAVE) + OCTAVE) % OCTAVE);
    const own = { get: (k, d) => store.get(k, k === "pianoFrom" ? pianoFrom : d),
                  set: (k, v) => { if (k !== "base" || !layout.auto && !placed) store.set(k, v); } };
    pads = document.createElement("instrument-panel");
    Object.assign(pads, { store: own, settings: layout, follow: false, link: LINK });
    panel.querySelector(".gx-view").append(pads);
    nameIt();
    // Another instrument chosen in the panel: its name on the button, and on the Exquis pad 0 placed again by the key
    pads.addEventListener("instrument-change", () => { nameIt(); placedFor = null; if (placed) placeNow(); render(); applySize(); });
    what = document.createElement("p");
    what.className = "gx-what";
    what.slot = "caption";   // under the view's heading
    pads.append(what);
    sayKeyboard();
    pads.onNotes(played);
    for (const el of extras) pads.append(el);
    if (moved && pads.transpose) pads.transpose(moved);
    pads.onKeyboard((st) => { kbState = st; for (const f of kbListeners) f(st); });
    pads.onLayout((notes) => {
      const found = typeof Theory !== "undefined" ? deviceLayout(notes, Theory.SEEN_PADS, Theory.padNote) : null;
      for (const f of layoutListeners) f(found, notes);
    });
    if (placed) placeNow();
    pads.onDeviceKey((k) => { if (k && !reading) for (const f of deviceListeners) f(chooserKey(k), k); });   // none: the last stays
    panel.querySelector(".gx-close").onclick = () => { setOpen(false, true); button.focus(); };
    button.onclick = () => { setOpen(true, true); panel.querySelector(".gx-close").focus(); };
    // open at first from a card's width, unless the page asks for it closed (<body data-gx-closed>: Start, whose stage
    // fills the window); the reader's own choice, once made, holds on every page
    setOpen(store.get("guidePanel", W.innerWidth >= PHONE && !document.body.hasAttribute("data-gx-closed")), false);
    const again = () => setOpen(!panel.hidden, false);   // the placement and the limits change with the window
    W.addEventListener("resize", again);
    for (const at of [WIDE, PHONE]) W.matchMedia(`(min-width: ${at}px)`).addEventListener("change", again);
    if (W.ResizeObserver) new W.ResizeObserver(fitPads).observe(panel.querySelector(".gx-view"));
    // The bars move with the scroll, and with the page above them as it is laid out
    W.addEventListener("scroll", clearBar, { passive: true });
    if (W.ResizeObserver) new W.ResizeObserver(clearBar).observe(document.body);
    render();
  }

  // ---------------------------------------------------------------- what the keyboard's switches say
  // The panel's lights and key switches, on one line under the bar of buttons: where the lights go, the key shown
  function sayKeyboard() {
    const said = document.createElement("p");
    said.className = "gx-lights-status";
    said.setAttribute("role", "status");
    said.slot = "below-bar";   // under the view's buttons
    pads.append(said);
    pads.onKeyboard((s) => {
      said.textContent = said.title = [s.lights.text, s.key.text, s.hear ? s.hear.text : ""].filter((t, i, all) => t && all.indexOf(t) === i).join(" ");
      said.hidden = !said.textContent;
    });
  }

  // ---------------------------------------------------------------- before the first paint
  // Read in <head>: the column's room (docs/guide.css) from what is stored, before the text is laid out
  function early() {
    const root = document.documentElement;
    if (placeOf(W.innerWidth) !== "column" || !store.get("guidePanel", true)) return;
    root.classList.add("gx-column");
    const size = fitSize("column", (store.get(SIZE_KEY, null) || {}).column, { w: W.innerWidth, h: W.innerHeight, clear: 0 });
    if (size.w !== undefined) root.style.setProperty("--gx-w", size.w + "px");
  }

  // The panel's modules need the import map and the music theory the guides load first (docs/guide_theory.js)
  async function start() {
    const theory = typeof GuideTheory === "undefined" || await GuideTheory.ready;
    if (theory && await component()) build();
    else { document.documentElement.classList.remove("gx-column"); document.documentElement.style.removeProperty("--gx-w"); }
  }
  if (W && typeof document !== "undefined") {
    early();
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
    else start();
  }

  return { show, hand, lightSteps, lit, nameNotes, onDeviceKey, chooserKey, LINK, COMPONENT, baseFor, padLayout, placeOf, limits, fitSize, keptSizes,
    connect, keyOn, readLayout, transpose, attach, onKeyboard, onDeviceLayout, onPlayed, mark, place, open, deviceLayout, onGrid };
})();
if (typeof module !== "undefined") module.exports = GuideExquis;
