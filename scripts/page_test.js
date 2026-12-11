/* The live page's code, run outside the browser for scripts/page_test.py.

The page's code is its inline script (hearsight/webui/index.html), the instrument panel it shows: the on-screen
Exquis's drawing (hearsight/webui/exquis_pads.js, which the element <exquis-view> of exquis_view.js runs), the panel's
host (panel_host.js, which the element <instrument-panel> of instrument_panel.js runs) and its link to the keyboard
(exquis_link.js), and the notes' player (sound.js). The drawing, the host, the link, the music theory (theory.js) and
the helpers (util.js) are ES modules, loaded here by require (Node loads a module without top-level await that way);
the link reads the navigator, the window, the document and the timers as globals, set to each run's stand-ins
(useGlobals). The page's own code is pulled out by its comment lines, and sound.js taken whole, and run in a sandbox
(new Function) with stubs for what it reads from elsewhere: the DOM, the key and the chord, the stored settings, the
clock.

  pads    exquis_pads.js on a stand-in root: the pads' notes and frame, the drawing, the chord triangles and the key's
          chords
  lights  the panel's host (panel_host.js, with exquis_link.js) with the page's "// ---------- the notes
          sounding, for the keyboard's lights" up to "// ---------- events" (soundingTick), a stand-in view, panel and
          document: "light my Exquis" with a fake Web MIDI output that records what is sent
  keysync the same: "key on my Exquis" beside the lights, the page's keys handed to the panel (key), a fake
          Web MIDI access per request, its output recording what is sent and its input answering as the device
          does, and a fake timer
  padsync the same, its Snapshot (09) answered with the keyboard's notes, handed to the drawing (followDevice) as
          the panel's view
  keyread the same: "key from my Exquis", the keyboard's own key read from its Gets and its Snapshots' colours,
          handed to the stand-in view, the line under the buttons and the host's listener (onDeviceKey)
  handover two pages with the panel, A and B, on one keyboard: the key's switches turned on in one, then the other,
          a stand-in BroadcastChannel between them delivered by hand
  devices the same, on a fake Web MIDI holding several devices (two Exquis, a synth, an Exquis under another
          name), the "Keyboard" select of More settings filled and chosen from, None chosen and kept, a fake timer
  youtube from "// ---------- YouTube: the song's video as its player ----------" up to "// ---------- song
          mode": the links read, the offset maths, and the player adapter on a fake YT.Player and clock
  falling from "// ---------- the keyboard strip's keys and the falling notes' road ----------" up to
          "// ---------- piano roll + chord lane": the keys' geometry and the falling view's road, with
          drawKeyboard (from "let keysDrawn = null;" up to "// ---------- the notes sounding") on a fake canvas
  popout  from "// ---------- pop-out window ----------" up to "// ---------- the on-screen Exquis, created": the
          chord panel copied to a fake Document Picture-in-Picture window, the page's changes carried over (popMirror)
          and its clicks handed back, on a fake DOM; then closed, the page's panel shown again
  sound   the notes' player (hearsight/webui/sound.js, whole, loaded afresh in each world of stand-ins: Web Audio, an
          offline context that decodes, the Cache API, fetch, the cut files beside a page) and the page's use of it,
          "// ---------- the notes' sound" up to "let replayPosted" (its notes, levels, instruments, MIDI output)

It reads a request on stdin (JSON: the keys as the server would send them, the bases to try) and writes
what the page did on stdout (JSON). It judges nothing: the checks, and the Python they compare with,
are in page_test.py. No browser, no audio, no network.

Usage:
  node scripts/page_test.js hearsight/webui/index.html hearsight/webui/exquis_pads.js [panel_host.js sound.js]
       < request.json > answer.json
  (the host and the player: beside the drawing when not given, as theory.js and util.js always are; the link beside
  the host, which imports it)
*/
"use strict";
const fs = require("fs");

// A file's code: an .html page's inline module script, or a .js file whole
const PAGE_SCRIPT = '<script type="module">';
function codeOf(file) {
  const text = fs.readFileSync(file, "utf8");
  return { file, js: file.endsWith(".js") ? text
    : text.slice(text.indexOf(PAGE_SCRIPT) + PAGE_SCRIPT.length, text.lastIndexOf("</script>")) };
}
function sectionOf(code, start, end) {
  const a = code.js.indexOf(start), b = code.js.indexOf(end);
  if (a < 0 || b < a) throw new Error(`${code.file}: no section from "${start}" to "${end}"`);
  return code.js.slice(a, b);
}

// ---------- the pads ----------
// The drawing (exquis_pads.js, the view's ES module, required in main as `exquisPads`) on a stand-in root: the SVG keeps
// what is drawn in it and counts the drawings (one viewBox each), the note under the buttons keeps its text, and every
// other element the drawing looks up answers and is kept per selector (the menus, the legend, the buttons: nothing read
// back). The settings start as the live page's defaults, following the song; the store keeps nothing.
let exquisPads = null;
function loadPads() {
  let svgHtml = "", draws = 0;
  const deviceNote = { textContent: "", hidden: true };
  const fake = () => ({ value: "", innerHTML: "", textContent: "", title: "", disabled: false, checked: false, hidden: false,
    dataset: {}, children: [], style: { setProperty() {} }, classList: { toggle() {}, add() {}, remove() {}, contains: () => false },
    setAttribute() {}, querySelector: () => fake(), querySelectorAll: () => [] });
  const svg = { setAttribute(k) { if (k === "viewBox") draws++; }, set innerHTML(v) { svgHtml = v; }, get innerHTML() { return svgHtml; },
    querySelector: () => ({ children: [] }), querySelectorAll: () => [] };
  const els = new Map();
  const root = { querySelectorAll: () => [],
    querySelector: (sel) => (sel === ".exquis-pads" ? svg : sel === ".device-note" ? deviceNote : els.get(sel) || els.set(sel, fake()).get(sel)) };
  const layout = { base: 48, bottom: 6, labels: "both", rotation: 0, auto: true, unisons: "focus", tonnetz: false, pads: "exquis" };
  const V = exquisPads(root, { store: { get: (k, d) => d, set() {} }, layout, follow: true });
  return { ...V.parts, layout, drawExquis: V.draw, padNotes: V.padNotes, followDevice: V.followDevice,
    svg: () => svgHtml,
    legend: (sel) => (els.get(sel) || { innerHTML: "", style: {} }),
    setKey(k) { V.setKey({ ...k, label: k.key }); },
    setChord(c) { V.setChord(c, null); },
    seen: () => ({ draws, note: deviceNote.textContent, noteHidden: deviceNote.hidden }) };
}

// A major or minor triad as the page's chords are: {root, pcs} (12 notes to the octave)
const tri = (root, minor) => ({ root, pcs: [root, (root + (minor ? 3 : 4)) % 12, (root + 7) % 12] });

function setLayout(P, pads, base, extra = {}) {
  Object.assign(P.layout, { pads, base, bottom: 6, rotation: 0, labels: "both", tonnetz: true, ...extra });
}
function padList(P) {
  return P.padNotes().map((p) => ({ id: p.id, x: p.x, r: p.r, note: p.note }));
}
// The key's chords drawn by keyTriangles: name, kind (a triangle or a line) and the notes of their pads
function drawnChords(P, all, at, svg) {
  const byAt = new Map(all.map((p) => [at(p).map((v) => v.toFixed(1)).join(","), p]));
  const near = (x, y) => all.reduce((b, p) => { const [u, v] = at(p), d = Math.hypot(u - x, v - y); return !b || d < b.d ? { d, p } : b; }, null).p;
  const out = [];
  for (const m of svg.matchAll(/<polygon class="tri key" points="([^"]+)"><title>([^<]+)<\/title>/g)) {
    out.push({ title: m[2], shape: "triangle", notes: m[1].split(" ").map((q) => byAt.get(q).note) });
  }
  for (const m of svg.matchAll(/<path class="key-line" d="([^"]+)"><title>([^<]+)<\/title>/g)) {
    // a line's segments stop short of its pads: the pad nearest each end
    const ps = [...m[1].matchAll(/[ML](-?[\d.]+),(-?[\d.]+)/g)].map((q) => near(+q[1], +q[2]));
    out.push({ title: m[2], shape: "line", notes: [...new Set(ps)].map((p) => p.note) });
  }
  return out;
}

function numerals(P, keys) {
  return keys.map((k) => { P.setKey(k); return { key: k.key, triads: P.keyTriads() }; });
}

// Each note's degree in each key: as named (degreeName) and as a numeral's (degreeNumeral) for the 12 notes, and
// as the pads show it under their names (labels "both"), [name, degree] once per name
function degrees(P, keys) {
  return keys.map((k) => {
    setLayout(P, "exquis", 48, { tonnetz: false, labels: "both" });
    P.setKey(k); P.setChord(null); P.resetAnchor(); P.drawExquis();
    const pads = new Map([...P.svg().matchAll(/>([^<]+)<\/text><text class="pad-degree[^"]*"[^>]*>([^<]+)<\/text>/g)].map((m) => [m[1], m[2]]));
    const all = [...Array(12).keys()];
    // each pad's class by its note's pitch class (a scale pad, an added note's, a plain one), and the legend's
    // entries for the altered and the added notes
    const classes = new Map([...P.svg().matchAll(/<path class="(pad[^"]*)" d="[^"]*"><title>[^<]+<\/title><\/path>/g)]
      .map((m, i) => [i, m[1]]));
    const notes = padList(P).map((p) => p.note);
    const byPc = {};
    for (const [i, cls] of classes) byPc[((notes[i] % 12) + 12) % 12] = cls;
    const lg = (sel) => ({ text: P.legend(sel).innerHTML, shown: P.legend(sel).style.display !== "none" });
    return { names: all.map((p) => P.degreeName(p)), numerals: all.map((p) => P.degreeNumeral(p)), pads: [...pads],
      classes: byPc, added: lg(".lg-added"), altered: lg(".lg-altered") };
  });
}

// Every pad as drawn: its note (the title), its centre turned as the drawing turns it, and padNotes' own values
function padRuns(P, bases, rotations) {
  const runs = [];
  for (const pads of Object.keys(P.PAD_LAYOUTS)) for (const base of bases) for (const rotation of rotations) {
    setLayout(P, pads, base, { rotation, tonnetz: false, labels: "none" });
    P.setKey({ tonic: null, scale: [], names: null, key: "–" }); P.setChord(null); P.resetAnchor();
    P.drawExquis();
    const svg = P.svg(), list = padList(P);
    const turn = (svg.match(/<g transform="(translate\([^)]*\) rotate\([^)]*\))?">(?=<path class="pad)/) || [])[1] || "";
    const [tx, ty] = turn ? turn.match(/translate\(([-\d.]+) ([-\d.]+)\)/).slice(1).map(Number) : [0, 0];
    const deg = turn ? Number(turn.match(/rotate\(([-\d.]+)\)/)[1]) : 0;
    const c = Math.cos(deg * Math.PI / 180), s = Math.sin(deg * Math.PI / 180);
    const drawn = [...svg.matchAll(/<path class="pad[^"]*" d="M([^"]+)Z"><title>([^<]+)<\/title>/g)].map((m) => {
      const pts = m[1].split("L").map((q) => q.split(",").map(Number));
      const [x, y] = [0, 1].map((i) => pts.reduce((a, p) => a + p[i], 0) / pts.length);
      return { title: m[2], sx: tx + c * x - s * y, sy: ty + s * x + c * y };   // SVG: rotate(deg) is clockwise on screen
    });
    runs.push({ layout: pads, base, rotation, pads: list.map((p, i) => ({ ...p, ...drawn[i] })), drawn: drawn.length });
  }
  return { layouts: Object.keys(P.PAD_LAYOUTS), HALF: P.HALF, ROW: P.ROW, runs };
}

// Every copy of each key's triads on the pads (keyChords), and each of the 24 major and minor chords' own triangle
// with no key (chordTriangles)
function triangles(P, keys, bases) {
  const out = [];
  for (const pads of Object.keys(P.PAD_LAYOUTS)) for (const base of bases) {
    setLayout(P, pads, base);
    const all = P.padNotes(), { at } = P.padFrame(all), list = padList(P);
    const copies = [];
    for (const k of keys) {
      P.setKey(k);
      const kc = P.keyChords(all, at);
      for (const c of kc ? kc.copies : []) copies.push({ key: k.id, name: c.t.name, kind: c.t.kind, root: c.t.root, ids: c.vs.map((v) => v.id) });
    }
    P.setKey({ tonic: null, scale: [], names: null, key: "–" });
    const own = [];
    for (let root = 0; root < 12; root++) for (const minor of [false, true]) {
      P.resetAnchor();
      const d = P.chordTriangles({ ...tri(root, minor), name: "x" }, "", all, at, 0)[2];
      own.push({ root, kind: minor ? "minor" : "major", ids: d ? d.vs.map((v) => v.id) : null });
    }
    out.push({ layout: pads, base, pads: list, copies, own });
  }
  return out;
}

// The key's chords as drawn on the Tonnetz layout: with nothing played and no chord (home), with each of its
// chords as the chord and nothing played, and with each of its triangles played on its lowest and highest copy.
// Each scene: the notes of the chord's own triangle (root first) and the key's chords drawn around it
function compaction(P, keys) {
  const out = [];
  for (const k of keys) {
    setLayout(P, "tonnetz", k.base);
    const all = P.padNotes(), { at } = P.padFrame(all);
    P.setKey(k);
    const kc = P.keyChords(all, at);
    const res = { key: k.key, id: k.id, base: k.base, triads: P.keyTriads().map((t) => t.name),
      copies: kc ? kc.copies.map((c) => ({ name: c.t.name, root: c.vs[0].note })) : [],
      home: kc ? { w: kc.home.w, note: kc.home.note, score: kc.home.score } : null, scenes: [] };
    const scene = (label, ch, played) => {
      P.resetAnchor(); P.play([]); P.setChord(ch);
      if (played) P.play(played.map((p) => { const [x, y] = at(p); return { note: p.note, x, y }; }));
      const d = ch ? P.chordTriangles(ch, "", all, at, 0)[2] : null;
      const [svg] = P.keyTriangles(all, at, 0, d);
      res.scenes.push({ label, played: !!played, own: d ? d.vs.map((v) => v.note) : null, drawn: drawnChords(P, all, at, svg) });
    };
    scene("home", null, null);
    for (const t of kc ? kc.triads : []) {
      if (t.kind !== "major" && t.kind !== "minor") continue;
      const ch = { ...tri(t.root, t.kind === "minor"), name: t.name };
      scene(`${t.name}`, ch, null);
      const mine = kc.copies.filter((c) => c.t === t).sort((a, b) => a.vs[0].note - b.vs[0].note);
      if (mine.length) {
        scene(`${t.name} played low`, ch, mine[0].vs);
        scene(`${t.name} played high`, ch, mine[mine.length - 1].vs);
      }
    }
    P.play([]);
    out.push(res);
  }
  return out;
}

// A chord sequence with nothing played: the pads of each chord's triangle, drawn twice (a redraw keeps it)
function sequence(P, req) {
  setLayout(P, "tonnetz", req.base);
  const all = P.padNotes(), { at } = P.padFrame(all);
  P.setKey(req.key); P.resetAnchor(); P.play([]);
  return req.chords.map((c) => {
    const ch = { ...tri(c.root, c.minor), name: c.name };
    P.setChord(ch);
    const ids = [0, 1].map(() => { const d = P.chordTriangles(ch, "", all, at, 0)[2]; P.keyTriangles(all, at, 0, d); return d ? d.vs.map((v) => v.id) : null; });
    const d = ids[0] && all[ids[0][0]];
    return { name: c.name, ids: ids[0], again: ids[1], note: d ? d.note : null };
  });
}

// Triangles off: the drawing holds none of the triangles' elements, chord after chord; triangles on: the drawing with
// them taken out against the drawing with them off; switched off after a run with them on: as if never on
const TRIANGLE_PARTS = [/<polygon class="tri[^"]*" points="[^"]*"(\/>|><title>[^<]*<\/title><\/polygon>)/g,
  /<path class="key-line" d="[^"]*"><title>[^<]*<\/title><\/path>/g, /<text class="tri-label[^"]*"[^>]*>(<title>[^<]*<\/title>)?[^<]*<\/text>/g];
function untouched(keys, chords) {
  const A = loadPads(), C = loadPads();
  let off = 0, offSame = 0, on = 0, onSame = 0, after = 0, afterSame = 0;
  const firstDiff = [];
  for (const pads of Object.keys(A.PAD_LAYOUTS)) for (const rotation of [0, 90, 180, 270]) for (const labels of ["both", "names", "none"]) for (const k of keys) {
    for (const P of [A, C]) { setLayout(P, pads, k.base, { rotation, labels, tonnetz: P === C }); P.setKey(k); P.resetAnchor(); }
    const strip = (svg) => TRIANGLE_PARTS.reduce((s, re) => s.replace(re, ""), svg);
    for (const c of chords) {
      const ch = c ? { ...tri(c.root, c.minor), name: c.name } : null;
      for (const P of [A, C]) { P.setChord(ch); P.drawExquis(); }
      off++; if (strip(A.svg()) === A.svg()) offSame++; else if (firstDiff.length < 3) firstDiff.push(`off ${pads} ${k.key} ${c && c.name}`);
      on++; if (strip(C.svg()) === A.svg()) onSame++; else if (firstDiff.length < 3) firstDiff.push(`on ${pads} ${k.key} ${c && c.name}`);
    }
    // the triangles switched off after a run with them on: as if they had never been on
    C.layout.tonnetz = false; C.drawExquis(); after++;
    if (C.svg() === A.svg()) afterSame++; else if (firstDiff.length < 3) firstDiff.push(`after ${pads} ${k.key}`);
  }
  return { off, offSame, on, onSame, after, afterSame, firstDiff };
}

// ---------- the instrument panel and its link to the keyboard ----------
// The panel's host (panel_host.js, required in main as HOST) and its link (exquis_link.js, which it imports), with the
// page's own "notes sounding" section (index.html, from "// ---------- the notes sounding, for the keyboard's lights"
// up to "// ---------- events": soundingTick, which hands the panel the notes on a timer). Stand-ins: a document whose
// elements keep what the host sets on them (the switches and the Keyboard select, by id), the view (VIEW: a stand-in
// by default, the drawing in padsync), whose slotted switches are kept by id, the panel (padPanel: the element's
// properties key, chord, pointed and sounding handed to the host as <instrument-panel> hands them), the window's
// listeners, the intervals, a fake timer (fire), a Web MIDI (MIDI: what requestMIDIAccess answers, made by each run)
// and the link's options of the page (LINK: {} for index.html). The link's globals are the run's stand-ins
// (useGlobals), until the next run. Tooltips are read back with the host's own words (TITLES) written "<id> tooltip",
// so that the checks hold the link's words only.
let HOST = null, LINK_MODULE = null, THEORY = null;
const GLOBALS = ["navigator", "window", "document", "setTimeout", "clearTimeout", "setInterval", "BroadcastChannel"];
const NODE_GLOBALS = Object.fromEntries(GLOBALS.map((name) => [name, Object.getOwnPropertyDescriptor(globalThis, name)]));
let globalsNow = null;
for (const name of GLOBALS) {
  const own = NODE_GLOBALS[name];
  const node = () => (own ? (own.get ? own.get.call(globalThis) : own.value) : undefined);
  Object.defineProperty(globalThis, name, { configurable: true, get: () => (globalsNow ? globalsNow[name] : node()) });
}
function useGlobals(stand) { globalsNow = stand; }
const PANEL_PRE = `
const stored = { ...START.stored };
const store = { get: (k, d) => (k in stored ? stored[k] : d), set: (k, v) => { stored[k] = v; } };
const els = {};
const el = (tag) => ({ tag, id: "", className: "", title: "", textContent: "", innerHTML: "", value: "", hidden: false,
  disabled: false, attrs: {}, children: [], setAttribute(k, v) { this.attrs[k] = String(v); },
  append(...cs) { for (const c of cs) { this.children.push(c); if (c && c.id) els[c.id] = c; } } });
const view = Object.assign(VIEW, { append(...cs) { for (const c of cs) if (c && c.id) els[c.id] = c; } });
const document = { createElement: el };
let review = null, clock = 0;
const notes = [], shownFamilies = new Set(START.families || ["keys"]);
const now = () => clock, cursorT = () => review.t;
const handlers = {};
const window = { addEventListener: (ev, f) => { (handlers[ev] = handlers[ev] || []).push(f); } };
const intervals = [];
const setInterval = (f, ms) => { intervals.push({ f, ms }); };
let timers = [], timerId = 0;
const setTimeout = (f, ms) => { timers.push({ id: ++timerId, f, ms }); return timerId; };
const clearTimeout = (id) => { timers = timers.filter((t) => t.id !== id); };
const navigator = { requestMIDIAccess: async (opts) => MIDI(opts) };
const BroadcastChannel = START.channel;   // none unless the run gives one (handover)
`;
const PANEL_MAKE = `
USE({ navigator, window, document, setTimeout, clearTimeout, setInterval, BroadcastChannel });
const host = HOST.panelHost(view, { store, link: LINK, doc: document });
const shown = { chord: null, pointed: null };
const padPanel = { link: host.link, set key(k) { host.setKey(k); }, set sounding(n) { host.setSounding(n); },
  set chord(c) { shown.chord = c; host.setChord(c, shown.pointed); }, set pointed(c) { shown.pointed = c; host.setChord(shown.chord, c); } };
`;
const PANEL_POST = `
const T = HOST.TITLES, OWN = { "pb-device": T.lights, "pb-key": T.key, "pb-key-in": T.keyFrom, "exquis-device": T.keyboard };
const titled = (id) => { const e = els[id]; if (!e) return ""; return e.title.startsWith(OWN[id]) ? id + " tooltip" + e.title.slice(OWN[id].length) : e.title; };
return { padPanel, host, link: padPanel.link, NONE: LINK_MODULE.ExquisLink.NONE, els, stored, handlers, notes, titled,
  soundingMs: (intervals.find((i) => i.f === soundingTick) || {}).ms,
  timers: () => timers.map((t) => t.ms), fire: () => { const t = timers.shift(); if (t) t.f(); },
  tick: (ms) => { for (const i of intervals) if (i.ms === ms) i.f(); },
  set: (o) => { if ("clock" in o) clock = o.clock; if ("review" in o) review = o.review; } };`;
const stubView = () => ({ draw() {}, followDevice() {} });   // what the host sets on it (key, chord...) kept as is
function panelPage(page, { start, midi, view = stubView(), link = {} }) {
  const section = sectionOf(page, "// ---------- the notes sounding, for the keyboard's lights ----------", "// ---------- events ----------");
  const body = PANEL_PRE + PANEL_MAKE + section + PANEL_POST;
  return new Function("START", "VIEW", "MIDI", "LINK", "HOST", "LINK_MODULE", "USE", body)(start, view, midi, link, HOST, LINK_MODULE, useGlobals);
}
// A fake Web MIDI as Chrome gives it: each access asked for gets its own output ("Exquis 2") and input ("Exquis 1");
// what an output is sent is recorded (LOG for the access with SysEx, the key's; LIGHTS_LOG for one without, the
// lights'), and its input can answer as the device does
function fakeMidi(log, lightsLog) {
  const requests = [], accesses = [];
  const port = (name, sent) => ({ name, state: "connected", onmidimessage: null,
    send(m) { if (this.fail) throw new Error("gone"); sent.push([...m]); } });
  const midi = async (opts) => {
    requests.push(opts === undefined ? null : { ...opts });
    const sysex = !!(opts && opts.sysex), out = port("Exquis 2", sysex ? log : lightsLog), inp = port("Exquis 1", null);
    const access = { sysex, out, inp, outputs: new Map([["o", out]]), inputs: new Map([["i", inp]]), onstatechange: null };
    accesses.push(access);
    return access;
  };
  return { midi, requests, accesses, keyAccess: () => accesses.find((a) => a.sysex), lightsAccess: () => accesses.find((a) => !a.sysex) };
}
const settle = () => new Promise((r) => setImmediate(r));
const dev = (cmd, ...data) => [0xF0, 0x00, 0x21, 0x7E, 0x7F, cmd, ...data, 0xF7];

// ---------- the lights ----------
// "light my Exquis" with one fake output named Exquis: the page's notes sounding (its timer, ticked by hand), a chord
// pointed at (the host's rule), the reviewed time, the page closed, unplugged and plugged back in, a failing output
async function lights(page) {
  const log = [];
  let output, access, asked;
  const make = (startOn) => {
    log.length = 0; asked = 0;
    output = { name: "Exquis", state: "connected", send(m) { if (this.fail) throw new Error("gone"); log.push([...m]); } };
    access = { outputs: new Map([["x", output]]), inputs: new Map(), onstatechange: null };
    return panelPage(page, { start: { stored: { exquisLights: startOn }, families: ["keys", "bass"] },
      midi: async () => { asked++; return access; } });
  };
  const take = () => log.splice(0, log.length);
  const steps = [];
  const step = (label, extra = {}) => steps.push({ label, sent: take(), ...extra });
  let L;
  const button = () => L.els["pb-device"];
  const lit = () => L.link.state().lights.lit;
  const tick = () => L.tick(30);
  const click = async () => { button().onclick(); await settle(); };

  // A page opened with the lights left on: back on without asking, and every note off first
  L = make(true);
  await settle();
  step("opened with the lights on", { lit: lit(), interval: L.soundingMs, asked });
  // A page opened with them off: nothing sent until switched on, then every note off first
  L = make(false);
  await settle();
  step("opened with the lights off", { asked });
  await click();
  step("switched on", { pressed: button().attrs["aria-pressed"] });
  tick(); step("nothing sounding");
  L.notes.push({ pitch: 60, on: 0, off: null, family: "keys" }, { pitch: 64, on: 0, off: null, family: "keys" },
    { pitch: 67, on: 0, off: null, family: "keys" }, { pitch: 55, on: 0, off: null, family: "voice" });
  L.set({ clock: 1 }); tick(); step("C E G struck (and a voice note, not shown)", { lit: lit() });
  L.set({ clock: 1.5 }); tick(); tick(); step("held", { lit: lit() });
  L.notes[1].off = 1.6; L.set({ clock: 2 }); tick(); step("E released", { lit: lit() });
  L.notes.push({ pitch: 65, on: 2.1, off: null, family: "bass" }); L.set({ clock: 2.2 }); tick();
  step("F added", { lit: lit() });
  L.padPanel.pointed = { name: "Dm", root: 2, pcs: [2, 5, 9] }; tick(); step("Dm pointed at", { lit: lit() });
  tick(); step("still pointed at");
  L.padPanel.pointed = null; tick(); step("pointer gone", { lit: lit() });
  L.set({ review: { t: 0.5 } }); tick(); step("reviewing at 0.5 s", { lit: lit() });
  L.set({ review: null }); tick(); step("back to live", { lit: lit() });
  for (const f of L.handlers.pagehide) f({});
  step("page closed", { lit: lit() });
  tick(); take();
  await click(); step("switched off", { lit: lit(), pressed: button().attrs["aria-pressed"] });
  L.set({ clock: 3 }); tick(); step("off, notes still sounding");
  // Unplugged and plugged back in
  await click(); tick(); take();
  output.state = "disconnected"; access.onstatechange(); tick(); step("unplugged", { text: button().textContent });
  output.state = "connected"; access.onstatechange(); step("plugged back in", { lit: lit() });
  tick(); step("lit again", { lit: lit() });
  output.fail = true; L.notes.push({ pitch: 72, on: 3, off: null, family: "keys" }); tick();
  step("send fails", { error: L.link.state().lights.error, out: !!L.link.state().lights.out });
  return steps;
}

// ---------- the key on the device ----------
// "key on my Exquis": the page's keys handed to the panel (key, as showKey does), on the fake Web MIDI above;
// `req.keys`: the key events by name, `req.sequence`: key events shown one after the other
async function keysync(page, req) {
  const log = [], lightsLog = [];
  let K, M;
  const make = (startOn) => {
    log.length = 0; M = fakeMidi(log, lightsLog);
    return panelPage(page, { start: { stored: { exquisKey: startOn, exquisLights: false } }, midi: M.midi });
  };
  const take = () => log.splice(0, log.length);
  const steps = [];
  const button = () => K.els["pb-key"];
  const state = () => ({ asked: M.requests.length, pressed: button().attrs["aria-pressed"], text: button().textContent,
    title: K.titled("pb-key"), stored: K.stored.exquisKey, timers: K.timers() });
  const step = (label, extra = {}) => steps.push({ label, sent: take(), ...state(), ...extra });
  const show = (k) => { K.padPanel.key = { tonic: k.tonic, scale: k.scale, altered: [], added: k.added || [], names: k.names, label: k.key }; };
  const hear = (bytes) => { const a = M.keyAccess(); if (a && a.inp.onmidimessage) a.inp.onmidimessage({ data: Uint8Array.from(bytes) }); };
  const PHRYGIAN = [1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0];   // the device's own key: D Phrygian, scale number 5
  const answerAll = () => { hear(dev(0x06, 2)); hear(dev(0x07, 5)); hear(dev(0x08, ...PHRYGIAN)); };
  const click = async () => { button().onclick(); await settle(); };

  // Opened with the switch off: nothing asked, nothing sent, a key shown meanwhile kept for later
  K = make(false);
  await settle();
  step("opened with the key off");
  show(req.keys["C major"]); step("a key while off");
  await click(); step("switched on", { request: M.requests[0] });
  // The device's other traffic: the Exquis app's keep-alive, a button press, an answer of the wrong size
  hear([0xF0, 0x00, 0x21, 0x7E, 0xF7]); hear([0xF0, 0x00, 0x21, 0x7E, 0x2A, 0x07, 0x01, 0xF7]); hear(dev(0x06, 2, 3));
  step("other messages from the device");
  hear(dev(0x06, 2)); step("root answered");
  hear(dev(0x07, 5)); hear(dev(0x08, ...PHRYGIAN)); step("all answered");
  hear(dev(0x06, 7)); step("a value reported after the reading");
  req.sequence.forEach((k, i) => { show(k); step(`key ${i}`); });
  hear(dev(0x03, 0x00)); step("Refresh, entering the menu");
  hear(dev(0x03, 0x7F)); step("Refresh, leaving the menu");
  await click(); step("switched off");
  show(req.keys["D Dorian"]); hear(dev(0x03, 0x7F)); step("off: a key and a Refresh");
  // On again: the access kept (not asked again); nothing answers, so the wait ends it
  await click(); step("switched on again");
  K.fire(); step("nothing answered, the wait over");
  await click(); step("switched off, nothing had answered");
  // Two of the three answer
  await click(); take();
  hear(dev(0x06, 4)); hear(dev(0x08, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1)); K.fire(); take();
  await click(); step("switched off, two had answered");
  // The page closed while on, then back from the browser's cache
  await click(); answerAll(); take();
  for (const f of K.handlers.pagehide) f({});
  step("page closed");
  for (const f of K.handlers.pageshow) f({ persisted: true });
  step("back from the cache");
  answerAll(); take();
  // Unplugged, then plugged back in
  const a = M.keyAccess();
  a.out.state = a.inp.state = "disconnected"; a.onstatechange(); step("unplugged");
  show(req.keys["A minor"]); step("a key while unplugged");
  a.out.state = a.inp.state = "connected"; a.onstatechange(); step("plugged back in");
  answerAll(); step("answered again");
  a.out.fail = true; show(req.keys["C major"]);
  step("send fails", { error: K.link.state().key.error, out: !!K.link.state().key.out });
  // The lights switched on beside it: their own access, without SysEx, and their own handler
  K.els["pb-device"].onclick(); await settle();
  const L = M.lightsAccess();
  step("lights switched on", { requests: M.requests, separate: !!L && L !== a,
    lightsHandler: L && L.onstatechange ? L.onstatechange.name : null, keyHandler: a.onstatechange ? a.onstatechange.name : null,
    lightsOut: !!L && lightsLog.length > 0 && K.link.state().lights.out === L.out.name,
    lightsSysex: lightsLog.filter((m) => m[0] === 0xF0).length });
  // Opened with the switch left on: back on, asking once (Chrome remembers), entered at once
  K = make(true);
  await settle();
  step("opened with the key on", { request: M.requests[0] });
  return steps;
}

// ---------- the keyboard's own key read ----------
// "key from my Exquis": the keyboard's key read from its Snapshots' colours and its Gets, on the fake Web MIDI above,
// and the key sent back once the keyboard's menu closes, with what was changed there;
// `req.snapshots`: whole answers by name (made by page_test.py: the pads' notes and the colours the keyboard's scale
// display gives them), `req.page`: the page's key, `req.askMs`: the poll. Each step: what was sent, both key switches,
// the key read (the link's state), the line under the buttons, the key on the view, the listener's calls
async function keyread(page, req) {
  const log = [];
  let K, M, V, heard;
  const make = (stored) => {
    log.length = 0; M = fakeMidi(log, []); V = stubView(); heard = [];
    K = panelPage(page, { start: { stored: { exquisKey: stored, exquisLights: false } }, midi: M.midi, view: V });
    K.host.onDeviceKey((k) => heard.push(k ? k.label : null));
  };
  const steps = [];
  const step = (label) => {
    const s = K.link.state().key, note = K.els["device-key"];
    steps.push({ label, sent: log.splice(0, log.length), stored: K.stored.exquisKey, dir: s.dir,
      pressedKey: K.els["pb-key"].attrs["aria-pressed"], pressedIn: K.els["pb-key-in"].attrs["aria-pressed"],
      textIn: K.els["pb-key-in"].textContent, titleIn: K.titled("pb-key-in"), read: s.read,
      note: note.hidden ? null : note.textContent, viewKey: V.key ? V.key.label : null, heard: heard.splice(0), timers: K.timers() });
  };
  const hear = (bytes) => { const a = M.keyAccess(); if (a && a.inp.onmidimessage) a.inp.onmidimessage({ data: Uint8Array.from(bytes) }); };
  const snap = (name) => hear(req.snapshots[name]);
  const gets = (root, degrees) => { hear(dev(0x06, root)); hear(dev(0x08, ...degrees)); };
  const click = async (id) => { K.els[id].onclick(); await settle(); };
  const PHRYGIAN = [1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0];   // the keyboard's own key stored: D Phrygian
  const MINOR = [1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0];

  make(false);
  K.padPanel.key = req.page;
  await settle(); step("opened, the page's key shown");
  await click("pb-key-in"); step("switched on");
  gets(2, PHRYGIAN); step("its stored key answered, the pads awaited");
  snap("A minor"); step("the pads show A minor (the app's)");
  K.padPanel.key = req.page; step("the page's key again");
  K.tick(req.askMs); step("tick");
  gets(2, PHRYGIAN); snap("A minor, dimmer"); step("the same, dimmer");
  snap("A minor, its E lit green and a C pressed"); step("A minor, its E lit green and a C pressed");
  snap("D Dorian, dimmer"); step("D Dorian, dimmer");
  snap("E harmonic minor, its B lit green"); step("E harmonic minor, its B lit green, first seen");
  hear(dev(0x03, 0x00)); hear(dev(0x03, 0x7F)); step("its menu opened and closed, the B unknown");
  snap("E harmonic minor"); step("E harmonic minor");
  snap("a made-up scale on F"); step("a made-up scale on F");
  snap("display off"); step("the scale display off");
  snap("two tonics"); step("two notes in the tonic's colour");
  hear(dev(0x03, 0x7F)); step("Refresh");
  gets(0, [1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1]); step("another stored key answered");
  hear(dev(0x03, 0x00)); step("its Settings menu opened");
  K.tick(req.askMs); step("a tick, the menu open");
  hear(dev(0x06, 7)); step("the root turned to G in the menu");
  snap("A minor"); step("a Snapshot, the menu open");
  hear(dev(0x03, 0x7F)); step("its menu closed");
  gets(7, MINOR); snap("G minor"); step("the pads show G minor");
  hear(dev(0x03, 0x01)); step("its Sound menu opened");
  hear(dev(0x07, 2)); step("the scale's number changed in the menu");
  hear(dev(0x03, 0x7F)); step("its menu closed again");
  await click("pb-key"); step("turned the other way");
  await click("pb-key-in"); step("turned back");
  gets(2, PHRYGIAN); step("its stored key answered");
  K.fire(); step("no pads answered, the wait over");
  await click("pb-key-in"); step("switched off");
  K.tick(req.askMs); snap("A minor"); step("off: a tick and an answer");
  await click("pb-key-in"); K.fire(); snap("A minor"); log.length = 0; heard.length = 0;
  const a = M.keyAccess();
  a.out.state = a.inp.state = "disconnected"; a.onstatechange(); step("unplugged");
  a.out.state = a.inp.state = "connected"; a.onstatechange(); step("plugged back in");
  make("exquis");
  await settle(); step("opened with it left on");
  make(true);
  await settle(); step("opened with the key on, kept before there were two ways");
  return steps;
}

// ---------- two pages, one keyboard ----------
// BroadcastChannel as a browser gives it: a message goes to the other instances of its name, cloned, a task later;
// here it waits for deliver, which hands over only what was posted before it (an answer posted meanwhile waits)
function fakeChannels() {
  const all = [];
  let queue = [];
  class Channel {
    constructor(name) { this.name = name; this.onmessage = null; all.push(this); }
    postMessage(data) {
      const copy = JSON.parse(JSON.stringify(data));
      for (const c of all) if (c !== this && c.name === this.name) queue.push(() => c.onmessage && c.onmessage({ data: copy }));
    }
  }
  return { Channel, deliver: () => { const now = queue; queue = []; now.forEach((f) => f()); } };
}
// "key on my Exquis" on page A, then "key from my Exquis" on page B, then A again, then B page → Exquis: each page its own fake Web MIDI to
// the one keyboard (what it says heard by both pages' inputs, as Windows shares the port), a channel between them
// delivered by hand, so that each page's messages show before and after the other page is told. `req.page`: the
// pages' key. Each step: what each page sent, its switches, its stored way, the note under its buttons
async function handover(page, req) {
  const logs = { A: [], B: [] }, pages = {}, midis = {}, ch = fakeChannels();
  const make = async (name) => {
    midis[name] = fakeMidi(logs[name], []);
    pages[name] = panelPage(page, { start: { stored: { exquisKey: false, exquisLights: false }, channel: ch.Channel },
                                    midi: midis[name].midi });
    pages[name].padPanel.key = req.page;
    await settle();
  };
  const hear = (bytes) => {
    for (const n of Object.keys(pages)) { const a = midis[n].keyAccess(); if (a && a.inp.onmidimessage) a.inp.onmidimessage({ data: Uint8Array.from(bytes) }); }
  };
  const seen = (n) => {
    const P = pages[n], s = P.link.state().key, note = P.els["device-key"];
    return { sent: logs[n].splice(0), dir: s.dir, pressedKey: P.els["pb-key"].attrs["aria-pressed"],
             pressedIn: P.els["pb-key-in"].attrs["aria-pressed"], stored: P.stored.exquisKey, note: note.hidden ? null : note.textContent };
  };
  const steps = [];
  const step = (label) => steps.push({ label, A: seen("A"), B: pages.B ? seen("B") : null });
  const click = async (n, id) => { pages[n].els[id].onclick(); await settle(); };
  const PHRYGIAN = [1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0];   // the keyboard's own key: D Phrygian, scale number 5
  const answerAll = () => { hear(dev(0x06, 2)); hear(dev(0x07, 5)); hear(dev(0x08, ...PHRYGIAN)); };

  await make("A");
  await click("A", "pb-key"); step("A: key on my Exquis");
  answerAll(); step("A: the keyboard's own key answered, the page's sent");
  await make("B"); step("B opened, its key off");
  await click("B", "pb-key-in"); step("B: key from my Exquis, A not told yet");
  ch.deliver(); step("A steps aside");
  ch.deliver(); step("B puts the keyboard's own key back and reads it");
  hear(dev(0x03, 0x00)); hear(dev(0x03, 0x7F)); step("the keyboard's menu opened and closed: A sends nothing");
  await click("A", "pb-key"); step("A: key on again, B not told yet");
  ch.deliver(); step("B steps aside");
  ch.deliver(); answerAll(); step("A answered: the page's key sent, B silent");
  // B on page → Exquis in turn: the keyboard shows A's key (C major), and A hands over the keyboard's own
  await click("B", "pb-key"); step("B: key on my Exquis, A not told yet");
  hear(dev(0x06, 0)); hear(dev(0x07, 0)); hear(dev(0x08, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1));
  step("B answered with A's key (C major), its own sent");
  ch.deliver(); step("A steps aside, handing over D Phrygian");
  ch.deliver(); step("B keeps D Phrygian to put back");
  await click("B", "pb-key"); step("B switched off: the keyboard's own key back, not A's");
  for (const f of pages.A.handlers.pagehide) f({});
  step("A closed after stepping aside");
  return steps;
}

// ---------- the keyboard's own layout ----------
// "key on my Exquis" asking the keyboard for its notes (Snapshot, 09) and handing them to the on-screen Exquis: the
// panel's link on the fake Web MIDI above, its view the view's layout and keyboard's own layout sections (with the
// user's settings `req.user`); the device answers with `req.snapshots` (whole messages, by name, made by
// page_test.py). Each step: what was sent, the settings, how many drawings, the note under the buttons
async function padsync(page, req) {
  const log = [];
  const V = loadPads();
  Object.assign(V.layout, req.user);
  const M = fakeMidi(log, []);
  const P = panelPage(page, { start: { stored: { exquisKey: false, exquisLights: false } }, midi: M.midi, view: V });
  const steps = [];
  const step = (label) => {
    const { pads, base, bottom, auto, rotation } = V.layout, seen = V.seen();
    steps.push({ label, sent: log.splice(0, log.length), layout: { pads, base, bottom, auto, rotation }, draws: seen.draws,
      note: seen.note, noteHidden: seen.noteHidden, padNotes: V.padNotes().map((p) => p.note) });
  };
  const hear = (bytes) => { const a = M.keyAccess(); if (a && a.inp.onmidimessage) a.inp.onmidimessage({ data: Uint8Array.from(bytes) }); };
  const snap = (name) => hear(req.snapshots[name]);
  const tick = () => P.tick(req.askMs);
  const click = async () => { P.els["pb-key"].onclick(); await settle(); };

  step("opened");
  P.link.showKey(req.key.tonic, req.key.scale);
  await click(); step("switched on");
  hear(dev(0x06, 2)); hear(dev(0x07, 5)); hear(dev(0x08, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0)); log.length = 0;
  tick(); step("tick, no answer yet");
  snap("exquis from D#1"); step("Exquis layout from D#1");
  snap("exquis from D#1"); step("the same again");
  snap("exquis from D#1, the app's"); step("the same notes, another header and colours");
  tick(); step("tick");
  hear(dev(0x03, 0x7F)); step("Refresh");
  snap("tonnetz from D2"); step("tilted Tonnetz from D2");
  snap("tonnetz from D#1"); step("tilted Tonnetz from D#1");
  snap("tonnetz from D3"); step("tilted Tonnetz an octave up");
  snap("exquis from D#0"); step("Exquis layout an octave down");
  snap("chromatic"); step("a layout the page doesn't draw");
  snap("tonnetz held straight"); step("another the page doesn't draw");
  snap("drums"); step("a drum layout");
  snap("exquis from D#1"); step("Exquis layout again");
  for (const name of ["short", "long", "not 7-bit"]) snap(name);
  hear([0xF0, 0x00, 0x21, 0x7E, 0xF7]); hear(dev(0x09)); step("garbled answers");
  tick(); step("tick, still answering");
  await click(); step("switched off");
  tick(); snap("tonnetz from D2"); step("off: a tick and an answer");
  await click(); log.length = 0;
  tick(); step("on again, tick before an answer");
  snap("tonnetz from D2"); step("on again, tilted Tonnetz from D2");
  const a = M.keyAccess();
  a.out.state = a.inp.state = "disconnected"; a.onstatechange(); step("unplugged");
  return steps;
}

// ---------- the keyboard chosen ----------
// The "Keyboard" select of More settings with both switches, on a fake Web MIDI holding several devices: each
// access asked for gets its own ports for the devices plugged in (as Chrome's), every message sent recorded with
// the name of the output it went to. plug / unplug change what is plugged in, in every access, and tell each its
// statechange. `stored`: what the page's store holds at its start; `outputs`, `inputs`: the devices' names, in order.
// Then None (ExquisLink.NONE): chosen while both are on, and kept from an earlier visit with both left on
async function devices(page) {
  const log = [];
  let plugged, accesses;
  const port = (name) => ({ name, state: "connected", onmidimessage: null, send(m) { log.push([this.name, [...m]]); } });
  const portsOf = (names) => new Map(names.map((n, i) => [n + i, port(n)]));
  const make = (start) => {
    log.length = 0;
    plugged = { outputs: [...start.outputs], inputs: [...start.inputs] }; accesses = [];
    return panelPage(page, { start: { stored: start.stored }, midi: async (opts) => {
      const access = { sysex: !!(opts && opts.sysex), outputs: portsOf(plugged.outputs), inputs: portsOf(plugged.inputs), onstatechange: null };
      accesses.push(access);
      return access;
    } });
  };
  const plug = (kind, name) => {
    plugged[kind].push(name);
    for (const a of accesses) { a[kind].set(name + "+", port(name)); if (a.onstatechange) a.onstatechange(); }
  };
  const unplug = (kind, name) => {
    for (const a of accesses) {
      for (const p of a[kind].values()) if (p.name === name) p.state = "disconnected";
      if (a.onstatechange) a.onstatechange();
    }
  };
  const hear = (name, bytes) => { const a = accesses.find((x) => x.sysex), p = a && [...a.inputs.values()].find((i) => i.name === name);
    if (p && p.onmidimessage) p.onmidimessage({ data: Uint8Array.from(bytes) }); };
  const take = () => log.splice(0, log.length);
  const steps = [];
  let D;
  const el = (id) => D.els[id] || {};
  const choose = (name) => { const s = el("exquis-device"); s.value = name; s.onchange({ target: s }); };
  const options = () => [...(el("exquis-device").innerHTML || "").matchAll(/<option(?: value="([^"]*)")?( disabled)?>([^<]*)<\/option>/g)]
    .map((m) => [m[1] === undefined ? null : m[1], m[3], !!m[2]]);
  const state = () => {
    const s = D.link.state();
    return { options: options(), value: el("exquis-device").value, selectTitle: D.titled("exquis-device"), stored: D.stored.exquisDevice,
      lightsOut: s.lights.out, keyOut: s.key.out, keyIn: s.key.in, lightsText: el("pb-device").textContent, keyText: el("pb-key").textContent,
      lightsTitle: D.titled("pb-device"), keyTitle: D.titled("pb-key"), lightsDisabled: !!el("pb-device").disabled,
      keyDisabled: !!el("pb-key").disabled, asked: accesses.length };
  };
  const step = (label) => steps.push({ label, sent: take(), ...state() });
  const click = async (id) => { el(id).onclick(); await settle(); };
  const C_MAJOR = [0, 2, 4, 5, 7, 9, 11], D_MAJOR = [2, 4, 6, 7, 9, 11, 1];
  const PHRYGIAN = [1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0];

  // Two Exquis, a synth first in the list and an Exquis under another name (a hub's port), which has no input
  D = make({ stored: {}, outputs: ["Piano", "Exquis A", "Exquis B", "Hub port 3"], inputs: ["Piano", "Exquis A", "Exquis B"] });
  await settle();
  step("before any access");
  D.link.showKey(0, C_MAJOR);
  await click("pb-device"); step("lights on, automatic");
  await click("pb-key"); step("key on, automatic");
  hear("Exquis A", dev(0x06, 2)); hear("Exquis A", dev(0x07, 5)); hear("Exquis A", dev(0x08, ...PHRYGIAN));
  step("Exquis A answered");
  choose("Exquis B"); step("Exquis B chosen");
  hear("Exquis B", dev(0x06, 4)); hear("Exquis B", dev(0x07, 1)); hear("Exquis B", dev(0x08, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1));
  step("Exquis B answered");
  choose("Hub port 3"); step("Hub port 3 chosen");
  unplug("inputs", "Exquis B"); step("input Exquis B unplugged");
  D.fire(); step("the wait over");
  plug("inputs", "Hub port 3"); step("input Hub port 3 plugged in");
  choose("Piano"); step("Piano chosen");
  choose(""); step("automatic again");
  // No device named Exquis
  D = make({ stored: {}, outputs: ["Piano", "Hub port 3"], inputs: ["Piano"] });
  await settle();
  await click("pb-device"); await click("pb-key"); step("no Exquis, both on");
  // A device chosen on an earlier visit, not plugged in
  D = make({ stored: { exquisDevice: "Exquis C" }, outputs: ["Piano", "Exquis A"], inputs: ["Exquis A"] });
  await settle();
  step("remembered, before any access");
  await click("pb-device"); step("remembered, lights on");
  plug("outputs", "Exquis C"); step("Exquis C plugged in");
  // None chosen while both are on: the lights put out and the keyboard's own key put back, then nothing sent until
  // another choice, which starts both again
  D = make({ stored: {}, outputs: ["Exquis A"], inputs: ["Exquis A"] });
  await settle();
  D.link.showKey(0, C_MAJOR);
  await click("pb-device"); await click("pb-key");
  hear("Exquis A", dev(0x06, 2)); hear("Exquis A", dev(0x07, 5)); hear("Exquis A", dev(0x08, ...PHRYGIAN)); take();
  choose(D.NONE); step("None chosen");
  D.padPanel.sounding = [60, 64]; D.link.showKey(2, D_MAJOR); D.tick(2000); D.fire(); step("None: notes, a key, a tick");
  choose(""); step("automatic, from None");
  // None kept from an earlier visit, both switches left on: nothing asked at the start, nothing sent
  D = make({ stored: { exquisDevice: null, exquisLights: true, exquisKey: true }, outputs: ["Exquis A"], inputs: ["Exquis A"] });
  await settle();
  step("opened with None, both left on");
  D.padPanel.sounding = [60]; D.link.showKey(0, C_MAJOR); D.tick(2000); step("opened with None: notes and a key");
  // the switches turned off and on again through the link (greyed out on the page): still nothing asked or sent
  await D.link.lights(false); await D.link.key(false); await D.link.lights(true); await D.link.key(true); await settle();
  step("None: both switched off and on again");
  choose(""); await settle(); step("automatic, from None at the start");
  return steps;
}

// ---------- the YouTube player ----------
// The links read, the offset maths, and YouTubeAudio driving a fake YT.Player on a fake clock: what it was told
// to do (seekTo, playVideo...) and the times it gave back, frame by frame (16 ms)
function youtube(page, links) {
  const section = sectionOf(page, "// ---------- YouTube: the song's video as its player ----------", "// ---------- song mode: a song's study page ----------");
  const Y = new Function(section + `
return { YT_STATE, youtubeId, nearestStart, tapOffset, syncOffset, barNudge, YouTubeAudio };`)();
  const out = { ids: links.map((l) => Y.youtubeId(l)) };
  const starts = [0.5, 2.5, 4.5, 6.5, 9.0];   // bars of 2 s, then a longer one
  out.taps = {
    near: Y.tapOffset(13.1, 10, starts),       // capture time 3.1: bar 2.5, so 10.6
    far: Y.tapOffset(14.0, 10, starts),        // capture time 4.0: bar 4.5, so 9.5
    agree: Y.syncOffset([10.62, 10.58, 10.6]),
    restart: Y.syncOffset([10.6, 10.6, 11.1]),  // a beat off: starts afresh
    four: Y.syncOffset([1, 10.5, 10.6, 10.7, 10.65]),
  };
  out.bars = {
    later: Y.barNudge(10, starts, 3.0, 1), earlier: Y.barNudge(10, starts, 3.0, -1),
    lastLater: Y.barNudge(10, starts, 9.5, 1), firstEarlier: Y.barNudge(10, starts, 0.6, -1),
    longer: Y.barNudge(10, starts, 7.0, 1),
  };
  // A fake player: the true video time runs on the fake clock while playing; it reports it every `every` ms
  // (plus `noise`), as the iframe does through its messages
  const make = ({ every = 250, noise = () => 0 } = {}) => {
    let clock = 0, truth = 0, rate = 1, state = -1, reported = 0, lastReport = -1e9, muted = false;
    const calls = [];
    const player = {
      getCurrentTime: () => reported, getPlaybackRate: () => rate, setPlaybackRate: (r) => { calls.push(["rate", r]); rate = r; },
      seekTo: (v) => { calls.push(["seekTo", v]); truth = v; if (state === 5 || state === -1) state = 1; },
      playVideo: () => { calls.push(["playVideo"]); state = 1; }, pauseVideo: () => { calls.push(["pauseVideo"]); state = 2; },
      mute: () => { muted = true; }, unMute: () => { muted = false; }, isMuted: () => muted,
    };
    const A = new Y.YouTubeAudio(null, 10, () => clock);
    const tick = (ms) => {   // the world moves on by ms
      clock += ms;
      if (state === 1) truth += (ms / 1000) * rate;
      if (clock - lastReport >= every) { reported = truth + noise(); lastReport = clock; }
    };
    return { A, player, calls, tick, truth: () => truth, setState: (s) => { state = s; A.stateChange(s); }, report: () => { reported = truth; lastReport = clock; },
             setReported: (v) => { reported = v; }, freeze: () => { lastReport = 1e12; } };
  };
  // Before the player is ready; then cued: seeks kept for Play, nothing started
  let F = make();
  const steps = {};
  steps.notReady = { time: F.A.currentTime };
  steps.start = { late: new Y.YouTubeAudio(null, -2.5).start, early: F.A.start };   // the capture's time at the video's 0:00
  F.A.currentTime = 30;
  steps.keptBeforeReady = { time: F.A.currentTime, calls: F.calls.length };
  let rejected = false;
  F.A.play().catch(() => { rejected = true; });
  F.A.player = F.player;
  F.setState(5);
  F.A.currentTime = 40;
  steps.cued = { time: F.A.currentTime, calls: [...F.calls] };
  return Promise.resolve().then(() => {
    steps.notReady.rejected = rejected;
    F.A.play();
    steps.played = { calls: F.calls.splice(0) };
    F.setState(1);
    // Playing: 10 s of frames, reports every 250 ms
    const run = (G, ms, frames) => {
      const o = [];
      for (let i = 0; i < frames; i++) { G.tick(ms); o.push([G.A.videoTime(), G.truth()]); }
      return o;
    };
    const stats = (o) => {
      let back = 0, worst = 0;
      for (let i = 1; i < o.length; i++) back = Math.max(back, o[i - 1][0] - o[i][0]);
      for (const [t, truth] of o.slice(30)) worst = Math.max(worst, Math.abs(t - truth));
      return { back, worst };
    };
    steps.steady = stats(run(F, 16, 625));
    // A seek while playing: the old time still reported for 300 ms
    F.A.currentTime = 80;   // video 90
    steps.seek = { calls: F.calls.splice(0) };
    F.setReported(F.truth() - 39.9);   // what the stale report says (the old place, before the jump)
    F.freeze();
    const afterSeek = run(F, 16, 18);
    F.report();
    const settled = run(F, 16, 120);
    steps.seek.first = afterSeek[0][0];
    steps.seek.stats = stats([...afterSeek, ...settled]);
    // Small seeks are not sent
    F.A.currentTime = F.A.currentTime + 0.02;
    steps.small = { calls: F.calls.splice(0) };
    // A stall: no report for 2 s while "playing"
    F.report(); F.tick(0);
    const r0 = F.A.videoTime();
    F.freeze();
    let stall = 0;
    for (let i = 0; i < 125; i++) { F.tick(16); stall = F.A.videoTime(); }
    steps.stall = { past: stall - F.player.getCurrentTime(), r0 };
    // Paused: the report as it is, minus the offset
    F.A.pause();
    F.setState(2);
    F.setReported(50);
    steps.paused = { time: F.A.currentTime, calls: F.calls.splice(0) };
    // Noisy reports (±40 ms), at 0.5x
    const rnd = (() => { let x = 7; return () => { x = (x * 16807) % 2147483647; return (x / 2147483647 - 0.5) * 0.08; }; })();
    const N = make({ every: 200, noise: rnd });
    N.A.player = N.player;
    N.A.playbackRate = 0.5;
    N.setState(5);
    N.A.play(); N.setState(1);
    steps.noisy = stats(run(N, 16, 625));
    // What the player's own buttons do, and what the page's do
    const E = make();
    E.A.player = E.player;
    const seen = [];
    E.A.onexternalplay = () => seen.push("external play");
    E.A.onexternalpause = () => seen.push("external pause");
    E.A.onended = () => seen.push("ended");
    E.setState(5);
    E.setState(1);                // the player's own play button
    E.setState(2);                // its pause button
    E.A.play(); E.setState(3); E.setState(1);   // the page's Play, through buffering
    E.A.pause(); E.setState(2);   // the page's Pause
    E.A.play(); E.setState(1); E.setState(0);   // played to the end
    E.A.muted = true;
    steps.events = { seen, muted: E.A.muted, ended: E.A.ended };
    out.adapter = steps;
    return out;
  });
}

// ---------- the keyboard strip and the falling view's road ----------
// The keys' x and width (keyX, keyWidth) for the pitches asked, the key found at each key's middle (pitchAtX), the
// rectangles drawKeyboard draws on a fake canvas (white keys, then black), and the road (roadOf...) at the times asked
function falling(page, req) {
  const section = sectionOf(page, "// ---------- the keyboard strip's keys and the falling notes' road ----------", "// ---------- piano roll + chord lane ----------");
  const strip = sectionOf(page, "let keysDrawn = null;", "// ---------- the notes sounding, for the keyboard's lights ----------");
  const F = new Function("W", "H", "Theory", `
const rects = [];
const ctx = { globalAlpha: 1, fillStyle: "", fillRect(x, y, w, h) { rects.push({ x, y, w, h, colour: this.fillStyle, alpha: this.globalAlpha }); } };
const $ = () => ({ getBoundingClientRect: () => ({ width: W, height: H }) });
const fitCanvas = () => [ctx, W, H];
const css = (v) => v, handColour = (h) => h;
let held = new Map(), heldHand = new Map(), colourHands = false, scale = [];
${section}
${strip}
drawKeyboard();
return { keyX, keyWidth, pitchAtX, roadOf, roadScale, roadY, roadX, roadAhead, KEY_LO, KEY_HI,
  drawn: rects.filter((r) => r.colour === "#f4f4f2" || r.colour === "#26262b") };`);
  const P = F(req.width, 46, THEORY), out = { keys: {}, middles: {}, drawn: P.drawn };
  for (const p of req.pitches) out.keys[p] = { x: P.keyX(p, req.width), w: P.keyWidth(p, req.width) };
  for (let p = P.KEY_LO; p <= P.KEY_HI; p++) out.middles[p] = P.pitchAtX(P.keyX(p, req.width) + P.keyWidth(p, req.width) / 2, req.width);
  out.offStrip = [P.pitchAtX(-1, req.width), P.pitchAtX(req.width, req.width)];
  const [W, H, span, far] = req.road, R = P.roadOf(W, H, span, far);
  out.road = { vanishY: R.hitY - R.rise, points: req.aheads.map((z) => ({
    ahead: z, y: P.roadY(R, z), scale: P.roadScale(R, z), back: P.roadAhead(R, P.roadY(R, z)),
    keys: req.pitches.map((p) => P.roadX(R, P.keyX(p, W), z)) })) };
  return out;
}

// ---------- the pop-out window ----------
// A fake DOM just big enough: elements with their attributes (id, class and hidden among them, as the browser keeps
// them), a parent and children, an innerHTML that is their markup (here JSON of the text and the children: read back
// by setting it, as the browser parses it), found by getElementById in the document that holds them. An element appended into another document is
// noted (crossed): the pop-out builds its own panel and moves none (the style elements copied aside)
class FakeEl {
  constructor(doc, tag, id = "", children = []) {
    Object.assign(this, { doc, tag, parentNode: null, children: [], dataset: {}, attrs: {}, text: "", listeners: {}, onclick: null });
    this.nodeType = 1;
    if (id) this.attrs.id = id;
    const set = new Set();
    this.classList = { add: (c) => set.add(c), contains: (c) => set.has(c) };
    this.append(...children);
  }
  get id() { return this.attrs.id ?? ""; }
  set id(v) { this.attrs.id = String(v); }
  get className() { return this.attrs.class ?? ""; }
  set className(v) { this.attrs.class = String(v); }
  get hidden() { return "hidden" in this.attrs; }
  set hidden(v) { if (v) this.attrs.hidden = ""; else delete this.attrs.hidden; }
  get textContent() { return this.text; }
  set textContent(v) { this.text = String(v); }
  get attributes() { return Object.entries(this.attrs).map(([name, value]) => ({ name, value })); }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }
  hasAttribute(k) { return k in this.attrs; }
  removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); }
  getBoundingClientRect() { return { width: 600, height: 700 }; }
  get markup() { return { tag: this.tag, attrs: { ...this.attrs }, text: this.text, children: this.children.map((c) => c.markup) }; }
  get innerHTML() { return JSON.stringify({ text: this.text, children: this.children.map((c) => c.markup) }); }
  set innerHTML(v) {
    for (const c of this.children) c.parentNode = null;
    this.children = [];
    const build = (m) => { const e = new FakeEl(this.doc, m.tag); Object.assign(e.attrs, m.attrs); e.text = m.text; e.append(...m.children.map(build)); return e; };
    const m = JSON.parse(v || '{"text": "", "children": []}');
    this.text = m.text;
    this.append(...m.children.map(build));
  }
  place(c) {
    if (c.doc !== this.doc && c.tag !== "style" && c.tag !== "link") FakeEl.crossed.push(c.id || c.tag);
    if (c.parentNode) c.parentNode.children.splice(c.parentNode.children.indexOf(c), 1);
    c.parentNode = this;
  }
  append(...cs) { for (const c of cs) { this.place(c); this.children.push(c); } }
  before(o) { const p = this.parentNode; p.place(o); p.children.splice(p.children.indexOf(this), 0, o); }
  remove() { if (this.parentNode) { this.parentNode.children.splice(this.parentNode.children.indexOf(this), 1); this.parentNode = null; } }
  cloneNode() { const c = new FakeEl(this.doc, this.tag); Object.assign(c.attrs, this.attrs); c.text = this.text; return c; }
  querySelectorAll(sel) { return sel.startsWith("style") ? this.children.filter((c) => c.tag === "style" || c.tag === "link") : []; }
  querySelector(sel) { return sel.startsWith("#") ? this.find(sel.slice(1)) : null; }
  find(id) { if (this.id === id) return this; for (const c of this.children) { const f = c.find(id); if (f) return f; } return null; }
}
FakeEl.crossed = [];
function fakeDoc(build) {
  const doc = { createElement: (tag) => new FakeEl(doc, tag), title: "" };
  doc.head = new FakeEl(doc, "head");
  doc.body = new FakeEl(doc, "body");
  doc.documentElement = new FakeEl(doc, "html", "", [doc.head, doc.body]);
  doc.getElementById = (id) => doc.documentElement.find(id);
  if (build) build(doc);
  return doc;
}
// The page's pop-out section on the fake DOM: the button without the API, then with a fake documentPictureInPicture
// (its window a fake window with a fake document): the window's own copy of the panel, the page's panel hidden behind
// a note, the page's changes carried over by the mirror (fire: the observers called with the records the browser
// would give: the element changed, or a text node in it), the clicks and pointing on the copy's last chords handed to
// the page's handlers, the key and tempo line and the theme followed, the size remembered, a second click closing it
async function popout(html) {
  const section = sectionOf(html, "// ---------- pop-out window ----------", "// ---------- the on-screen Exquis, created ----------");
  const page = () => fakeDoc((d) => {
    const E = (tag, id, ...cs) => new FakeEl(d, tag, id, cs);
    const tokens = E("link");   // tokens.css: its attribute relative, its address (href) whole, as a browser gives it
    Object.assign(tokens.attrs, { rel: "stylesheet", href: "tokens.css" });
    tokens.href = "http://127.0.0.1:8767/tokens.css";
    d.head.append(tokens, E("style"), E("style"), E("meta"));
    d.body.append(E("header", "", E("b", "key"), E("b", "tempo"), E("button", "popout"), E("button", "theme")),
      E("main", "main", E("section", "video-panel"),
        E("section", "chord-panel", E("h2"), E("div", "chord-line", E("div", "chord"), E("div", "numeral"), E("div", "chord-next")),
          E("div", "chord-notes"), E("div", "chord-why"), E("div", "history")),
        E("section", "exquis-wrap")));
    d.getElementById("chord-panel").className = "panel";
    d.getElementById("key").textContent = "A minor";
    d.getElementById("tempo").textContent = "96 bpm";
    d.getElementById("chord").textContent = "G";
    d.getElementById("chord-why").setAttribute("title", "why");
    d.getElementById("history").append(E("span", "chip-1"));
  });
  const settle = () => new Promise((r) => setImmediate(r));
  const load = (window, document) => {
    const saved = new Map(), observers = [], handled = [];
    const store = { get: (k, d) => saved.has(k) ? JSON.parse(saved.get(k)) : d, set: (k, v) => saved.set(k, JSON.stringify(v)) };
    class MutationObserver {
      constructor(f) { this.f = f; this.on = false; observers.push(this); }
      observe() { this.on = true; }
      disconnect() { this.on = false; }
    }
    const historyClick = (e) => handled.push(["click", e.target.id]);
    const historyMove = (e) => handled.push(["move", e.target.id]);
    const historyLeave = () => handled.push(["leave"]);
    const P = new Function("window", "document", "store", "MutationObserver", "historyClick", "historyMove", "historyLeave", section + `
return { $, popButton, popWin: () => popWin };`)(window, document, store, MutationObserver, historyClick, historyMove, historyLeave);
    return { ...P, saved, handled, fire: (records = []) => observers.filter((o) => o.on).forEach((o) => o.f(records)),
             watching: () => observers.filter((o) => o.on).length };
  };
  const ids = (el) => el.children.map((c) => c.id);
  const out = {};
  FakeEl.crossed = [];
  out.noApi = { hidden: load({}, page()).popButton.hidden };
  // With the API: a fake window per request, closed by close() (pagehide, as the browser does)
  const requests = [];
  const pip = {
    requestWindow: async (size) => {
      requests.push(size);
      const listeners = {};
      const w = { document: fakeDoc(), innerWidth: size.width, innerHeight: size.height, listeners,
        addEventListener: (t, f) => { (listeners[t] = listeners[t] || []).push(f); },
        fire: (t) => (listeners[t] || []).forEach((f) => f({})),
        close() { w.fire("pagehide"); } };
      return w;
    },
  };
  const doc = page(), P = load({ documentPictureInPicture: pip }, doc), main = doc.getElementById("main");
  const panel = doc.getElementById("chord-panel"), before = ids(main);
  doc.documentElement.dataset.theme = "dark";
  P.popButton.onclick(); P.popButton.onclick();   // a double click: one window
  await settle();
  const w = P.popWin(), wd = w && w.document;
  const copy = wd ? wd.getElementById("chord-panel") : null, there = (id) => (copy ? copy.find(id) : null);
  out.open = {
    hidden: P.popButton.hidden, requests: requests.length, size: requests[0], pressed: P.popButton.attrs["aria-pressed"],
    inPip: !!copy, copy: copy ? ids(copy) : null, copied: there("chord") ? there("chord").textContent : null,
    className: copy ? copy.className : null, page: ids(main), panelHidden: panel.hidden, stillOnPage: doc.getElementById("chord-panel") === panel,
    styles: wd ? wd.head.children.length : 0, linked: wd && wd.head.children[0] ? wd.head.children[0].href ?? null : null, popout: !!(wd && wd.body.classList.contains("popout")),
    theme: wd ? wd.documentElement.dataset.theme ?? null : null, title: wd ? wd.title : null,
    line: wd && wd.getElementById("pop-line") ? wd.getElementById("pop-line").textContent : null,
    found: P.$("chord") === doc.getElementById("chord"),
  };
  // The copy's last chords: clicked, pointed at and left, handled by the page's own handlers
  const hist = there("history");
  if (hist) {
    if (hist.onclick) hist.onclick({ target: hist.children[0] });
    for (const f of hist.listeners.pointermove || []) f({ target: hist.children[0] });
    for (const f of hist.listeners.pointerleave || []) f({});
  }
  out.history = { handled: P.handled.splice(0) };
  // The page's changes while it is out, through $ as renderChord, renderGuess and showHarmony make them, each told to
  // the mirror as the browser tells it: the element whose children changed (deep in a part), a text node changed,
  // an attribute
  P.$("chord").textContent = "Am";
  P.fire([{ target: P.$("chord") }]);   // inside the chord's line
  P.$("chord-notes").textContent = "A · C · E";
  P.fire([{ target: { nodeType: 3, parentNode: P.$("chord-notes") } }]);
  P.$("chord-why").removeAttribute("title");
  P.$("chord-why").className = "minor";
  P.fire([{ target: P.$("chord-why") }, { target: P.$("chord-why") }]);
  P.$("history").append(doc.createElement("span"));
  P.fire([{ target: P.$("history") }]);
  P.fire([{ target: panel }]);   // the panel's own attribute (hidden): none of its parts
  out.updates = {
    chord: there("chord") ? there("chord").textContent : null,
    notes: there("chord-notes") ? there("chord-notes").textContent : null,
    whyAttrs: there("chord-why") ? there("chord-why").attrs : null,
    chips: there("history") ? there("history").children.length : null,
    sameHistory: there("history") === hist,
    line: wd && wd.getElementById("pop-line") ? wd.getElementById("pop-line").textContent : null,
  };
  doc.getElementById("key").textContent = "C major";
  doc.getElementById("tempo").textContent = "–";
  doc.documentElement.dataset.theme = "light";
  P.fire();
  out.followed = { line: wd && wd.getElementById("pop-line") ? wd.getElementById("pop-line").textContent : null,
                   theme: wd ? wd.documentElement.dataset.theme ?? null : null };
  delete doc.documentElement.dataset.theme;
  doc.getElementById("tempo").textContent = "120 bpm";
  P.fire();
  out.followed.noTheme = wd ? wd.documentElement.dataset.theme ?? null : null;
  out.followed.tempo = wd && wd.getElementById("pop-line") ? wd.getElementById("pop-line").textContent : null;
  if (w) { w.innerWidth = 420; w.innerHeight = 250; w.fire("resize"); }
  out.size = JSON.parse(P.saved.get("popoutSize") || "null");
  // A second click: closed, the copy gone, the page's panel shown again in its place
  P.popButton.onclick();
  await settle();
  P.$("chord").textContent = "F";
  out.closed = {
    popWin: P.popWin() !== null, pressed: P.popButton.attrs["aria-pressed"], page: ids(main), same: ids(main).join() === before.join(),
    panelHidden: panel.hidden, pipEmpty: wd ? wd.body.children.length === 0 : null, watching: P.watching(),
    chord: doc.getElementById("chord").textContent,
  };
  // Opened again: at the size left, a copy of the panel as it is now; closed by the window's own button
  P.popButton.onclick();
  await settle();
  const w2 = P.popWin(), copy2 = w2 && w2.document.getElementById("chord-panel");
  out.again = { size: requests[1] || null, open: !!copy2, chord: copy2 && copy2.find("chord") ? copy2.find("chord").textContent : null };
  if (w2) w2.fire("pagehide");
  out.again.back = ids(main).join() === before.join() && !panel.hidden;
  out.again.popWin = P.popWin() !== null;
  out.crossed = FakeEl.crossed;
  return out;
}

// ---------- the notes' player (sound.js) and the page's use of it ----------
// In worlds of stand-ins (scripts/sound_world.js: Web Audio, an offline context that decodes, the Cache API, fetch, a
// document that loads the cut files beside a page): what the player does, and what the page's notes do through it
const { soundWorld, soundIn, made, settle: soundSettle } = require("./sound_world.js");
async function sound(code, page, req) {
  const out = {};
  const { url, font, other, cut } = req;   // a soundfont file at `url`, another url (404), a cut file's notes
  // the parser
  const P0 = soundIn(code, soundWorld());
  out.parsed = P0.parse(font);
  try { P0.parse("var x = 1;"); out.notFont = "parsed"; } catch (e) { out.notFont = String(e.message); }
  out.soundfonts = P0.SOUNDFONTS;
  // the engine a page's address asks for (the smplr trial): our own unless ?sound-engine=smplr
  out.engines = { list: P0.ENGINES, none: P0.engineFrom(""), asked: P0.engineFrom("?sound-engine=smplr"),
                  other: P0.engineFrom("?sound-engine=tone&x=1"), noSearch: P0.engineFrom(undefined) };

  // the site and the cache: the first player fetches and keeps the file, a second finds it kept; with no Cache API, each fetches
  {
    const w = soundWorld({ site: { [url]: font } });
    const P = soundIn(code, w), states = [];
    const p = P({ onState: () => states.push([...p.instruments.values()].map((s) => s.state).join()) });
    const s = p.instrument(url, "electric piano");
    out.first = { state: s.state, same: p.instrument(url, "electric piano") === s };
    await s.ready;
    out.first.after = s.state;
    out.first.notes = Object.keys(s.notes).map(Number);
    out.first.states = states;
    out.first.fetched = w.log.fetched.slice();
    out.first.put = w.log.put.slice();
    out.first.cacheNames = [...new Set(w.log.cacheNames)];
    const again = P().instrument(url, "electric piano");
    await again.ready;
    out.kept = { state: again.state, fetched: w.log.fetched.length };
    const n = soundWorld({ site: { [url]: font }, noCache: true }), Q = soundIn(code, n);
    await Q().instrument(url, "x").ready;
    const last = Q().instrument(url, "x");
    await last.ready;
    out.noCache = { state: last.state, fetched: n.log.fetched.length };
  }
  // the cut files beside the page: tried first with `beside` and a cut name; missing, the site; without `beside`, not tried
  {
    const w = soundWorld({ site: { [url]: font, [other]: font }, beside: { "sounds/epiano.js": ["epiano", cut] } });
    const P = soundIn(code, w), p = P({ beside: "sounds/" });
    const a = p.instrument(url, "electric piano", "epiano");
    await a.ready;
    out.beside = { state: a.state, notes: Object.keys(a.notes).map(Number), scripts: w.log.scripts.slice(), fetched: w.log.fetched.slice() };
    const b = p.instrument(other, "piano", "piano");
    await b.ready;
    out.besideMissing = { state: b.state, scripts: w.log.scripts.slice(), fetched: w.log.fetched.slice() };
    const q = P({});
    const c = q.instrument(other + "?again", "piano", "piano");
    await c.ready;
    out.notBeside = { scripts: w.log.scripts.length, state: c.state };
  }
  // playing: the chain, a note of an instrument loading, decoding, decoded, out of range, failed, none; stop; volume
  {
    const w = soundWorld({ site: { [url]: font } });
    const P = soundIn(code, w), p = P({ ahead: 0, fade: 0.2, limit: -8, volume: 1.5 });
    const lv = { synth: 0.12, sample: 0.06 };
    out.beforeStart = { contexts: w.log.contexts.length };
    out.start = p.start();
    const ctx = w.log.contexts[0];
    out.chain = made(ctx);
    out.chainTo = ctx.nodes.map((n) => n.to.map((x) => (x === ctx.destination ? "destination" : ctx.nodes.indexOf(x))));
    out.resumed = ctx.state;
    const s = p.instrument(url, "electric piano");
    let at = ctx.nodes.length;
    out.loading = { how: p.play(s, 60, 1, lv), made: made(ctx, at), has: p.has(s, [60]) };
    await s.ready;
    at = ctx.nodes.length;
    out.decoding = { how: p.play(s, 60, 1, lv), now: made(ctx, at).length };
    await soundSettle();
    out.decoding.then = made(ctx, at);
    at = ctx.nodes.length;
    out.decoded = { how: p.play(s, 60, 1, lv), made: made(ctx, at), has: p.has(s, [60]) };
    // a note given ahead of its time (delay): decoded, on the synth, decoded before its time, decoded after it
    at = ctx.nodes.length;
    out.delayed = { how: p.play(s, 60, 1, lv, 0.75), made: made(ctx, at) };
    at = ctx.nodes.length;
    out.delayed.synth = { how: p.play(null, 69, 1, lv, 0.75), made: made(ctx, at) };
    at = ctx.nodes.length;
    out.delayed.early = { how: p.play(s, 107, 1, lv, 0.75) };
    await soundSettle();
    out.delayed.early.then = made(ctx, at);
    at = ctx.nodes.length;
    out.delayed.lateBy = { how: p.play(s, 21, 1, lv, 0.2) };
    ctx.currentTime = 10.5;   // decoded 0.3 s after its time
    await soundSettle();
    ctx.currentTime = 10;
    out.delayed.lateBy.then = made(ctx, at);
    at = ctx.nodes.length;
    out.outside = { how: p.play(s, 30, 1, lv) };
    await soundSettle();
    out.outside.made = made(ctx, at);
    at = ctx.nodes.length;
    out.outside.far = { how: p.play(s, 5, 1, lv), made: made(ctx, at) };
    at = ctx.nodes.length;
    out.bad = { how: p.play(s, 62, 1, lv) };
    await soundSettle();
    out.bad.then = made(ctx, at).length;
    out.bad.again = p.play(s, 62, 1, lv);
    out.bad.load = await p.load(s, [60, 62]);
    out.load = { has: p.has(s, [60, 61]), loaded: await p.load(s, [60, 61]), after: p.has(s, [60, 61]) };
    // stopped while a note is decoded: it stays silent
    at = ctx.nodes.length;
    out.stopped = { how: p.play(s, 64, 1, lv) };
    p.stop();
    await soundSettle();
    out.stopped.then = made(ctx, at).length;
    // stop fades what sounds
    at = ctx.nodes.length;
    p.play(s, 60, 2, lv);
    p.play(null, 60, 2, lv);
    ctx.currentTime = 10.5;
    p.stop(0.1);
    out.stop = made(ctx, at);
    // release lets go under a damper what sounds (a sample, a synth note), past `ahead`; a note still to start never
    // sounds; a later release brings an earlier-asked one forward, never later; the MIDI output untouched
    at = ctx.nodes.length;
    ctx.currentTime = 20;
    p.play(s, 60, 2, lv);
    p.play(null, 60, 2, lv);
    p.play(null, 64, 2, lv, 1);   // starts at 21
    ctx.currentTime = 20.5;
    p.release(1.5, 0.3);          // at 22: the note at 21 has started by then
    p.release(0.1, 0.09);         // at 20.6: brought forward (the note at 21 then never starts)
    p.release(0.2, 0.09);         // at 20.7: later, kept at 20.6
    out.release = made(ctx, at);
    at = ctx.nodes.length;
    p.play(null, 67, 2, lv, 1);   // starts at 21.5
    p.release(0.1, 0.09);         // at 20.6: before it starts
    out.releaseUnstarted = made(ctx, at);
    ctx.currentTime = 10.5;
    const f = p.instrument(other, "piano");
    await f.ready;
    at = ctx.nodes.length;
    out.failed = { state: f.state, how: p.play(f, 60, 1, lv), made: made(ctx, at).map((n) => n.kind) };
    p.retry();
    const r = p.instrument(other, "piano");
    out.retried = { asked: r.state };
    await r.ready;
    out.retried.fetched = w.log.fetched.filter((u) => u === other).length;
    at = ctx.nodes.length;
    out.volume = { before: ctx.nodes[1].gain.value };
    p.volume(2);
    out.volume.events = ctx.nodes[1].gain.events;
    // the guides' options: 20 ms ahead, their own synth voice
    const g = P({ ahead: 0.02, limit: -6, synth: { partials: [[1, 1, "triangle"]], attack: 0.02, sustain: 1, release: 0.4 } });
    g.start();
    const gctx = w.log.contexts[1];
    at = gctx.nodes.length;
    g.play(null, 69, 1.1, { synth: 0.22, sample: 0 });
    out.guideSynth = made(gctx, at);
    out.guideLimit = gctx.nodes[2].threshold.value;
    const none = soundIn(code, soundWorld({ noAudio: true }))();
    out.none = { start: none.start(), how: none.play(null, 60, 1, lv) };
  }
  // the MIDI output: nothing without one; a program change once per channel and program, the channel's volume, Note
  // On, Note Off timed at the end; All Notes Off on stop and when another output is chosen; an output that fails
  {
    const P = soundIn(code, soundWorld()), p = P({ volume: 1 });
    const sent = [], port = (id) => ({ id, send: (m, t) => sent.push([id, ...m, t === undefined ? null : "timed"]), clear: () => sent.push([id, "clear"]) });
    out.midi = { none: p.send(60, 0.5, { ch: 1, program: 33, vel: 100 }) };
    p.midi(port("a"));
    out.midi.first = p.send(60, 0.5, { ch: 1, program: 33, vel: 100 });
    p.send(62, 0.5, { ch: 1, program: 33, vel: 100 });
    p.send(64, 0.5, { ch: 1, program: 34 });
    p.volume(0.5);
    p.stop();
    p.send(65, 0.5, { ch: 2, program: 0, vel: 127 });
    p.volume(2);
    p.send(67, 0.5, { ch: 2, program: 0, vel: 100 });
    p.midi(port("b"));
    p.send(69, 0.5, { ch: 2, program: 0, vel: 50 });
    p.midi({ id: "c", send() { throw new Error("gone"); } });
    out.midi.failing = p.send(60, 0.5, { ch: 1, program: 0, vel: 90 });
    out.midi.sent = sent;
  }
  // the live page's own use (index.html, "the notes' sound" up to the replay's POST): its notes, its levels, the
  // simple synth, the instruments, the MIDI output
  {
    const w = soundWorld({ site: { [req.page.keys]: font } });
    const P = soundIn(code, w);
    const els = {};
    const $ = (id) => els[id] || (els[id] = { id, value: "", textContent: "", innerHTML: "", checked: true, style: {},
      classList: { on: new Set(), toggle(c, v) { v ? this.on.add(c) : this.on.delete(c); } } });
    const kept = new Map(Object.entries(req.page.stored));
    const store = { get: (k, d) => (kept.has(k) ? kept.get(k) : d), set: (k, v) => kept.set(k, v) };
    const notes = [{ pitch: 60, family: "keys" }, { pitch: 64, family: "keys" }, { pitch: 40, family: "bass" }];
    const section = sectionOf(page, "// ---------- the notes' sound: instruments, the system's MIDI synth, or a simple synth ----------", "let replayPosted = 0;");
    const L = new Function("SoundPlayer", "$", "store", "notes", "shownFamilies", "renderFamilies", "esc", "navigator", "addEventListener", "location",
      section + "\nreturn { playNote, silenceNotes, setMidiOut, preloadSounds, decoded, notePeak, SAMPLE_LEVEL, soundPlayer, midi };")(
      P, $, store, notes, new Set(["keys", "bass"]), () => {}, (s) => s, {}, () => {}, { search: "" });
    const page_ = {};
    // the engine the page asks its player for, from its address (the smplr trial); the player made with ours here
    page_.engines = ["", "?sound-engine=smplr"].map((search) => {
      let asked = null;
      const Q = Object.assign((o) => { asked = o.engine; return P(Object.assign({}, o, { engine: "own" })); }, P);
      const mine = {}, $2 = (id) => mine[id] || (mine[id] = { id, value: "", textContent: "", innerHTML: "", checked: true, style: {},
        classList: { toggle() {} } });
      new Function("SoundPlayer", "$", "store", "notes", "shownFamilies", "renderFamilies", "esc", "navigator", "addEventListener", "location",
        section)(Q, $2, { get: (k, d) => d, set() {} }, notes, new Set(["keys"]), () => {}, (s) => s, {}, () => {}, { search });
      return asked;
    });
    page_.peak = L.notePeak(90);
    page_.sampleLevel = L.SAMPLE_LEVEL;
    $("sound-source").value = "synth";
    L.playNote(64, 90, 0.5, "keys");
    const ctx = w.log.contexts[0];
    page_.synth = made(ctx, 4);   // after the chain's four nodes
    page_.fetchedOnSynth = w.log.fetched.length;
    $("sound-source").value = "samples";
    let at = ctx.nodes.length;
    L.playNote(60, 90, 0.5, "keys");
    page_.loading = { made: made(ctx, at).length, status: els["sound-status"].textContent };
    await Promise.all([...L.decoded.values()]);
    await soundSettle();
    page_.fetched = w.log.fetched.slice();
    page_.decoded = w.log.decoded.slice().sort();
    at = ctx.nodes.length;
    L.playNote(60, 90, 0.5, "keys");
    page_.sample = made(ctx, at);
    L.playNote(40, 90, 0.5, "bass");   // its instrument is not on the site: the synth, and the status line says so
    await soundSettle();
    at = ctx.nodes.length;
    L.playNote(40, 90, 0.5, "bass");
    page_.failed = { made: made(ctx, at).map((n) => n.kind), status: els["sound-status"].textContent, bad: els["sound-status"].classList.on.has("error") };
    // the MIDI output chosen: the family's channel and program, no audio
    $("sound-source").value = "midi";
    const sent = [];
    L.setMidiOut({ id: "gs", name: "Microsoft GS Wavetable Synth", send: (m, t) => sent.push([...m, t === undefined ? null : "timed"]), clear() {} });
    at = ctx.nodes.length;
    L.playNote(40, 100, 0.5, "bass");
    L.playNote(60, 100, 0.5, "keys");
    page_.midi = { sent: sent.slice(), made: made(ctx, at).length };
    L.setMidiOut(null);
    at = ctx.nodes.length;
    L.playNote(60, 90, 0.5, "keys");
    page_.midiNone = { made: made(ctx, at).map((n) => n.kind), status: els["sound-status"].textContent };
    // the replay's queue (queueNotes): the notes ahead of the cursor, each at its time on the audio clock; one keys
    // note a step, a bass note (its family not shown) among them; [start, pitch, length] of each note queued
    {
      const timed = [[10.2, "keys"], [11.0, "keys"], [11.3, "bass"], [11.6, "keys"], [12.4, "keys"]]
        .map(([on, family], i) => ({ pitch: 60 + i, on, off: on + 0.5, vel: 90, family }));
      const w3 = soundWorld(), mine = {};
      const $3 = (id) => mine[id] || (mine[id] = { id, value: "", textContent: "", innerHTML: "", checked: true, style: {},
        classList: { on: new Set(), toggle() {} } });
      const Q = new Function("SoundPlayer", "$", "store", "notes", "shownFamilies", "renderFamilies", "esc", "navigator", "addEventListener", "location",
        section + "\nreturn { queueNotes, silenceNotes, setMidiOut };")(
        soundIn(code, w3), $3, { get: (k, d) => d, set() {} }, timed, new Set(["keys"]), () => {}, (s) => s, {}, () => {}, { search: "" });
      $3("sound-source").value = "synth";
      let seen = 0;
      const step = (f) => {
        f();
        const c = w3.log.contexts[0], got = c ? c.nodes.slice(seen).filter((n) => n.type === "triangle") : [];
        seen = c ? c.nodes.length : 0;
        return got.map((n) => [n.started, Math.round(69 + 12 * Math.log2(n.frequency.value / 440)), n.stopped - n.started - 0.25 - 0.05]);
      };
      const q = {};
      q.first = step(() => Q.queueNotes(10, 1, 100));
      q.next = step(() => Q.queueNotes(10.25, 1, 100));
      q.again = step(() => Q.queueNotes(10.3, 1, 100));
      q.silenced = step(() => { Q.silenceNotes(); Q.queueNotes(10.5, 1, 100); });
      q.jumped = step(() => Q.queueNotes(13, 1, 100));
      q.faster = step(() => { Q.silenceNotes(); Q.queueNotes(10, 2, 100); });
      q.end = step(() => { Q.silenceNotes(); Q.queueNotes(10, 1, 10.5); });
      // the MIDI output: each note at its time, none ahead; a jump skips
      const sentQ = [];
      $3("sound-source").value = "midi";
      Q.setMidiOut({ id: "gs", name: "Microsoft GS Wavetable Synth", send: (m, t) => sentQ.push([m[0], m[1], t === undefined ? null : "timed"]), clear() {} });
      const ons = () => sentQ.splice(0).filter((m) => (m[0] & 0xF0) === 0x90).map((m) => [m[1], m[2]]);
      Q.silenceNotes(); ons();
      Q.queueNotes(10, 1, 100); q.midiAt = ons();
      Q.queueNotes(10.3, 1, 100); q.midiThen = ons();
      Q.queueNotes(11.2, 1, 100); q.midiJumped = ons();
      page_.queue = q;
    }
    // the replay's steps on a timer with no frame (a hidden tab): a sheet's song on the page's clock, played, its
    // cursor moved and its notes queued by the timer alone; another speed starts the queue over; stopped, no more.
    // The timer in a worker (its code kept); with no Worker, the page's own timer.
    const replayWith = (Worker) => {
      const replay = sectionOf(page, "// ---------- replay ----------", "// ---------- the notes' sound: instruments, the system's MIDI synth, or a simple synth ----------");
      const cursorLine = page.js.match(/^function cursorT\(\) \{.*\}$/m)[0];
      const mine = {}, $4 = (id) => mine[id] || (mine[id] = { id, value: id === "speed" ? "1" : "", listeners: {},
        addEventListener(ev, f) { this.listeners[ev] = f; } });
      let p = 0;
      const timers = [], queued = [], log = [], code = [];
      const workers = [];
      class FakeWorker { constructor(url) { this.url = url; workers.push(this); } }
      class FakeBlob { constructor(parts, o) { code.push([parts.join(""), o.type]); } }
      const R = new Function("$", "song", "review", "playing", "WINDOW", "liveEnd", "QUEUE_AHEAD", "performance", "setInterval",
        "Worker", "Blob", "URL",
        "soundPlayer", "showSoundStatus", "seekSong", "showReviewState", "silenceNotes", "queueNotes", "preloadSounds", "decoded",
        "soundSource", "startMidi",
        cursorLine + "\n" + replay + "\nreturn { startPlay, stopPlay, playing: () => playing, song };")(
        $4, { end: 100, t: 10, audio: null, hear: "notes" }, { t: 10 + 10 * 0.7, at: 0.3 }, null, 10, 0, 1.5,
        { now: () => p }, (f, ms) => timers.push([f, ms]), Worker === "fake" ? FakeWorker : Worker, FakeBlob,
        { createObjectURL: () => "blob:ticker" }, { start() {} }, () => {}, () => {}, () => {},
        () => log.push("silence"), (c, speed, end) => queued.push([c, speed, end]), () => [], new Map(), () => "synth", () => {});
      const tick = (ms) => { p += ms; for (const [f] of timers) f(); for (const w of workers) if (w.onmessage) w.onmessage({ data: 0 }); };
      return { R, $4, tick, queued, log, r: { periods: timers.map(([, ms]) => ms), worker: workers.map((w) => w.url), code } };
    };
    page_.noWorker = replayWith(undefined).r;
    {
      const { R, $4, tick, queued, log, r } = replayWith("fake");
      await R.startPlay();
      tick(1000);
      r.first = queued.splice(0);
      $4("speed").value = "2";
      $4("speed").listeners.change();
      r.speedChange = log.splice(0);
      tick(500);
      r.faster = queued.splice(0);
      R.stopPlay();
      r.stopped = log.splice(0);
      tick(1000);
      r.after = { queued: queued.splice(0), t: R.song.t, playing: R.playing() };
      page_.timer = r;
    }
    out.page = page_;
  }
  return out;
}

async function main() {
  const path = require("path"), view = path.resolve(process.argv[3]), here = path.dirname(view), page = codeOf(process.argv[2]);
  const host = path.resolve(process.argv[4] || path.join(here, "panel_host.js"));
  const sound_ = codeOf(process.argv[5] || path.join(here, "sound.js"));
  // The music theory and the small helpers the page imports (theory.js and util.js beside the drawing, ES modules),
  // loaded first: the drawing, the host and the link import them (each module is loaded once)
  require(path.resolve(here, "util.js"));
  THEORY = require(path.resolve(here, "theory.js"));   // also the page's Theory, for its sections that use it
  exquisPads = require(view).exquisPads;
  LINK_MODULE = require(path.join(path.dirname(host), "exquis_link.js"));   // before the host, which imports it
  HOST = require(host);
  const req = JSON.parse(fs.readFileSync(0, "utf8"));
  const P = loadPads(), ms = {}, ans = {};
  const timed = async (name, f) => { const t = process.hrtime.bigint(); ans[name] = await f(); ms[name] = Number(process.hrtime.bigint() - t) / 1e6; };
  await timed("numerals", () => numerals(P, req.numerals));
  await timed("degrees", () => degrees(P, req.numerals));
  await timed("pads", () => padRuns(P, req.bases, req.rotations));
  await timed("triangles", () => triangles(P, req.triangles, req.bases));
  await timed("compaction", () => compaction(P, req.compaction));
  await timed("sequence", () => sequence(P, req.sequence));
  await timed("untouched", () => untouched(req.untouched.keys, req.untouched.chords));
  await timed("lights", () => lights(page));
  await timed("keysync", () => keysync(page, req.keysync));
  await timed("padsync", () => padsync(page, req.padsync));
  await timed("keyread", () => keyread(page, req.keyread));
  await timed("handover", () => handover(page, req.keyread));
  await timed("devices", () => devices(page));
  await timed("youtube", () => youtube(page, req.youtube));
  await timed("falling", () => falling(page, req.falling));
  await timed("popout", () => popout(page));
  await timed("sound", () => { useGlobals(null); return sound(sound_, page, req.sound); });
  ans.ms = ms;
  process.stdout.write(JSON.stringify(ans));
}
main().catch((e) => { console.error(e.stack || String(e)); process.exit(2); });
