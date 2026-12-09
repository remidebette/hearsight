/* The link to a physical Exquis: the one piece of code that talks to the keyboard, for every page that shows the
instrument panel (hearsight/webui/instrument_panel.js: the song page and the two live pages, hearsight/webui/index.html,
and the guides, docs/guide_exquis.js), and to any MIDI keyboard for the notes played. The panel owns the switches and the choice of keyboard, and hands the link
what its page shows; the pages never call the link themselves.

What it does, each part measured on the device (PLAN.md, section D):
- the keyboard chosen ("Keyboard" in the panel's More settings): Automatic, the first connected output whose name
  holds "Exquis"; None, no keyboard: nothing is sent and the browser is asked for nothing; or an output by its name;
- the lights ("light my Exquis"): the notes the panel says light their pads on the keyboard itself, every pad of a
  note on the keyboard's own layout. Plain Note On [0x90, pitch, 127] and Note Off [0x80, pitch, 0] on channel 1, no
  SysEx and no Developer Mode, so the pads keep playing as usual and the Exquis app can stay connected (Windows
  shares the port). The light is always the same green, whatever the velocity, channel, aftertouch or controller, so
  the root, the scale or the next chord can't be told apart there: the panel's pads show them;
- the key ("key on my Exquis"): the page's key, its tonic and scale, on the keyboard's own scale display, through the
  manufacturer's Developer Mode on its other-buttons zone only, so the pads play as usual (velocity, pressure, MPE);
  the keyboard's own key put back when it stops;
- the key the other way ("key from my Exquis"): the keyboard's own key read, the one its pads show (with the Exquis
  app open, the app's), and handed to the panel, whose on-screen Exquis shows it; the same Developer Mode zone. The
  page's key is never written: only the key the pads already show, and a key changed in the keyboard's own menu sent
  back, as the manufacturer's Ableton script does (Developer Mode keeps a key of its own, below); leaving is mask 00;
- the layout read: while the key is on, either way, the keyboard's note on each pad (its Snapshot), handed to the
  panel, whose view takes the keyboard's layout.
- the notes played ("play from my keyboard", on a page that takes them): the notes held on any MIDI keyboard
  connected, an Exquis or another, handed to the page as they are pressed and let go; nothing is sent back.

Two ways to the keyboard. This browser's Web MIDI, for all of it: Chrome or Edge on the PC the keyboard is plugged
into, at a real address (the browser asks once per address; the key asks apart, for SysEx). And, for the lights only,
the PC through the app (`relay`: a page served by scripts/study_web.py, its /api/lights and hearsight/exquis_lights.py),
which works from any browser on the home network, a phone too. The key and the layout read through the PC are not
built (PLAN.md, section D: later).

  const link = ExquisLink({ store, relay, darkWhenHidden, onChange, onLayout, onKey })
    store           {get(key, default), set(key, value)}: the switches and the keyboard chosen, kept between visits:
                    exquisLights, exquisKey (true page → Exquis, "exquis" Exquis → page, false off) and exquisDevice
                    ("" automatic, null None, else a name),
                    shared by every page with the panel. A guide's lights switch kept before (guideLights, "1" / "0")
                    is read when exquisLights was never set
    relay           true: the lights go through the PC when the app answers /api/lights and has a keyboard (with
                    Automatic chosen), or when this browser has no Web MIDI; false (default): Web MIDI only
    darkWhenHidden  true: the lights go out while the page is hidden (another tab in front), and come back when it is
                    shown (the guides: the last page to light wins); false (default): they stay (the live page keeps
                    lighting from a tab behind the music's)
    onChange()      after every change of what state() and choices() say
    onLayout(notes) the keyboard's note on each pad, 0 to 60 as the device numbers them, from its Snapshot while the
                    key is on; null when they stop coming (switched off, unplugged, another keyboard chosen, None)
    onKey(key)      the keyboard's own key, {tonic, scale} as pitch classes of its 12, read while the key goes
                    Exquis → page, each time it changes; null when it stops (switched off or the other way, unplugged)
    onNotes(notes, struck)   the MIDI notes held on any keyboard, the note just struck (null on a release), while
                    "play from my keyboard" is on (kept as keyboardNotes); without it, no such switch
  link.choose(name)          the keyboard: "" automatic, null None, else an output's name (kept)
  link.choices()             the Keyboard menu: {value (ExquisLink.NONE for None), options [[value, text, disabled]],
                             warning (a device chosen that isn't named Exquis)}
  link.lights(on)            the lights' switch; link.key(way): the key's, true or "page" (page → Exquis), "exquis"
                             (Exquis → page), false (off) (promises: the browser may ask first)
  link.hear(on)              the notes played's switch (a promise: the browser may ask first)
  link.light(notes)          the MIDI notes to light now; only what changes is sent
  link.showKey(tonic, scale) the page's key (pitch classes); a key without tonic or scale keeps the last one
  link.state()               {none, lights: {on, ready, via, out, lit, asking, reachable, error, text, warning},
                              key: {on, dir ("page", "exquis" or null), read (the keyboard's key or null), ready, out,
                                    in, asking, reachable, error, text, warning, note (switched off by another
                                    page, or "")},
                              hear: {on, ready, asking, reachable, held, error, text, warning}}
  ExquisLink.lightMessages(lit, want)   the messages from the notes lit to the notes wanted, offs first, each sorted;
                             hearsight/exquis_lights.messages is a copy (scripts/guide_page_test.py compares the two)

Switches come back on at load where the browser says the MIDI permission is granted, or can't say (Chrome remembers
the answer), or through the PC: never a question at load, and nothing with None. The lights' notes are sent when the
panel says, and kept: a page closed puts them out, as does switching off (Note Off for all 128 notes, which also
clears notes a page closed while lit may have left on, sent too on finding the keyboard).

Limits: one link per page. The keyboard chosen is found by name (two outputs of one name can't be told apart; a
port's id may change between sessions); through the PC the app takes the first output named Exquis whatever is
chosen, so a name chosen goes through Web MIDI. Through the PC the last page to post wins, a keepalive post on
leaving may overtake a post still on its way, and an unplugged keyboard shows only when a send fails. One page drives
the key at a time: the last to turn a key switch on (or opened with one on), the others stepping aside (below), but
only among pages at the same address; the key can't run beside the Ableton Live script, which takes the same zone. An
ES module (export ExquisLink, with ExquisLink.NONE and ExquisLink.lightMessages), imported by the panel's host
(panel_host.js); it uses no framework, and reads the document, the window, the navigator, the timers and
BroadcastChannel as globals,
only inside ExquisLink, so scripts/page_test.js and scripts/guide_page_test.py require it and run it with stand-ins
set as those globals. Facts of 12 notes to the octave are marked where they are written
(the keyboard's scale message, MIDI's 128 notes).
*/
/** @param {{store: any, relay?: boolean, darkWhenHidden?: boolean, onChange?: () => void,
 *   onLayout?: (notes: number[] | null) => void,
 *   onKey?: (key: {tonic: number, scale: number[]} | null) => void,
 *   onNotes?: (notes: number[], struck: number | null) => void}} options */
export function ExquisLink({ store, relay = false, darkWhenHidden = false, onChange = () => {}, onLayout = () => {},
                             onKey = () => {}, onNotes = null }) {
  const NO_MIDI = "this browser has no Web MIDI: use Chrome or Edge";
  const hasMidi = () => typeof navigator !== "undefined" && !!navigator && typeof navigator.requestMIDIAccess === "function";
  const MIDI_NOTES = 128;   // MIDI's notes, 0 to 127
  const allOff = () => [...Array(MIDI_NOTES).keys()].map((p) => [0x80, p, 0]);
  const sorted = (notes) => [...notes].sort((a, b) => a - b);
  const changed = () => onChange();

  // ---------- the keyboard chosen ----------
  // "Keyboard" in the panel's More settings: the MIDI device both switches use. Automatic (the default) takes the
  // first connected output whose name holds "Exquis", as the switches always did; None takes none, so nothing is sent
  // and no MIDI access is asked for (a switch on stays on, inert, until another choice); otherwise the output of the
  // name chosen. Kept by name (the store's "exquisDevice": "" automatic, null None), as a port's id may change from
  // one session to the next. Needed when several Exquis are connected (automatic takes the first listed, maybe not
  // the one played) and when the device's name doesn't hold "Exquis" (a hub, another system's or Windows MIDI
  // Services' naming, a port renamed). The name is also a guard: the lights' plain notes sent to a synth would sound,
  // and the key's SysEx is meant for an Exquis only. So any output may be chosen, but one not named Exquis is marked
  // in the list and warned of in the switches' tooltips.
  // The key also needs an input, where the device answers: the input of the same name as the output (as macOS and
  // Windows MIDI Services name them); else the one input named Exquis when there is exactly one (Windows' classic MIDI
  // names the two sides apart, "Exquis 1" in and "Exquis 2" out on the user's PC); else none. Automatic keeps the
  // first input named Exquis.
  // The list needs a MIDI access, which only a switch asks for, on its click (the browser asks the user once): it is
  // filled from whichever switch has one, again on each of their statechange (a device plugged in or out); before,
  // it holds automatic, None, the choice kept and a note. A choice not connected stays listed, marked, so it is kept.
  // A change of choice goes to both switches' find (lightsFind, keyDevFind): a switch on leaves the device it used as
  // when switched off (the lights' notes cleared, the key's own put back and Developer Mode left) and starts on the
  // new one as when switched on. The sound's own MIDI output (the live page's system synth) is another list.
  const pick = { name: store.get("exquisDevice", "") };
  const NONE = ExquisLink.NONE;
  const PICK_NOTE = "turn on a switch to list the devices";
  const NONE_TEXT = "None is chosen in More settings (Keyboard): nothing is sent to a keyboard.";
  const namedExquis = (name) => /exquis/i.test(name);
  const connectedPorts = (ports) => [...ports.values()].filter((p) => p.state === "connected");
  const portNames = (ports) => [...new Set(connectedPorts(ports).map((p) => p.name))];
  function pickAccess() {   // the MIDI access of a switch, the lights' first
    return lights.access || keyDev.access || null;
  }
  function pickedOutput(access) {   // the output the switches use, or null
    if (!access || pick.name === null) return null;
    const want = pick.name;
    return connectedPorts(access.outputs).find((o) => (want ? o.name === want : namedExquis(o.name))) || null;
  }
  function pickedInput(access, out) {   // the key's input, or null: the output's own name, else the one named Exquis
    if (!access || pick.name === null) return null;
    const ins = connectedPorts(access.inputs), named = ins.filter((i) => namedExquis(i.name));
    if (!pick.name) return named[0] || null;
    if (!out) return null;
    return ins.find((i) => i.name === out.name) || (named.length === 1 ? named[0] : null);
  }
  function pickWarning(use) {   // a device chosen that isn't named Exquis: what a switch then does to it
    const n = pick.name;
    return n && !namedExquis(n) ? `${n}, chosen in More settings, isn't named Exquis: ${use}.` : "";
  }
  function pickOthers(access, out) {   // automatic, several Exquis connected: the others, to choose
    if (pick.name || !access) return "";
    const others = portNames(access.outputs).filter((n) => namedExquis(n) && n !== out.name);
    return others.length ? ` It is the first named Exquis; ${others.join(", ")} can be chosen in More settings (Keyboard).` : "";
  }
  function pickMissing(access) {   // nothing found: why, and the devices there are
    const outs = access ? portNames(access.outputs) : [], n = pick.name;
    if (n) return `${n} (chosen in More settings) is not connected.` + (outs.length ? ` Connected: ${outs.join(", ")}.` : "");
    return outs.length ? `No Exquis among: ${outs.join(", ")}. Choose it in More settings (Keyboard).` : "No Exquis connected.";
  }
  function choices() {   // the menu: automatic, None, the outputs connected, the choice kept
    const access = pickAccess(), names = access ? portNames(access.outputs) : [], n = pick.name;
    const marks = (name) => [namedExquis(name) ? "" : "not named Exquis", access && !names.includes(name) ? "not connected" : ""]
      .filter(Boolean).join(", ");
    const options = [["", "Automatic (the first named Exquis)", false], [NONE, "None (nothing sent to a keyboard)", false],
      ...[...names, ...(n && !names.includes(n) ? [n] : [])].map((name) => [name, marks(name) ? `${name} (${marks(name)})` : name, false]),
      ...(access ? [] : [[null, PICK_NOTE, true]])];
    return { value: n === null ? NONE : n, options,
             warning: pickWarning("the lights will play their notes on it, and the key's SysEx is meant only for an Exquis") };
  }
  function choose(value) {
    pick.name = value === NONE || value === null ? null : String(value);
    store.set("exquisDevice", pick.name);
    // Through the PC, the way may change with the choice (None, or a name: this browser): the lights put out there
    if (lights.via === "relay") { darken(false); Object.assign(lights, { via: null, out: null, lit: new Set() }); }
    lightsFind();
    keyDevFind();
    if (pick.name === null) return;
    // A switch left on with no way to the keyboard yet (from None, from the PC): it starts now (the choice is a click)
    if (lights.on && !lights.via) lightsSwitch(true);
    if (keyDev.on && !keyDev.access) keyDevSwitch(keyDev.dir);
  }

  // ---------- the lights ----------
  // "light my Exquis": the notes the panel says (light) light their pads on the keyboard: only the notes that change are
  // sent, offs first. Through this browser ("midi"): its own MIDI access, without SysEx (the key asks apart); the
  // keyboard chosen, followed through plugging and unplugging (the access's statechange), Note Off for all 128 notes
  // when it is found and when switched off. Through the PC ("relay", when allowed: the app has a keyboard and
  // Automatic is chosen, or this browser has no Web MIDI): the page posts the notes it wants lit, {"notes": [...]},
  // and the app sends the keyboard what changes (hearsight/exquis_lights.py, which keeps the notes lit; it puts out all
  // 128 when it opens the keyboard). A post only when the notes wanted change, one after the other (a chord's post
  // waits for the one before, so an earlier chord never lands last); an error turns the switch off and drops the posts
  // still waiting. On leaving the page, the notes lit go out (a keepalive post through the PC).
  // via: "relay" or "midi", chosen at switching on; app: what /api/lights said (null: no app, or not asked yet);
  // posted: the notes last posted to the app, as text ("": none)
  const lights = { on: false, asking: false, access: null, out: null, lit: new Set(), want: new Set(), hidden: false,
                   error: "", via: null, app: null, posted: "", chain: Promise.resolve(), failed: 0 };
  const RELAY = "/api/lights";
  function lightsSend(msgs) {
    if (!lights.out) return;
    try { for (const m of msgs) lights.out.send(m); }
    catch (e) { lights.out = null; lights.lit = new Set(); lights.error = "the keyboard stopped answering"; changed(); }
  }
  // The app's lights, {keyboard, name, lit, error}, or null where the page is not served by the app
  async function askApp() {
    if (typeof location === "undefined" || !/^https?:$/.test(location.protocol) || typeof fetch !== "function") return null;
    try {
      const r = await fetch(RELAY, { cache: "no-store" });
      const s = r.ok ? await r.json() : null;
      lights.app = s && typeof s.keyboard === "boolean" ? s : null;
    } catch (e) { lights.app = null; }
    changed();
    return lights.app;
  }
  const throughPC = (app) => !!app && (!hasMidi() || app.keyboard && pick.name === "");
  // The notes wanted, to the app, once the post before it is answered; now: at once (the page is going)
  function post(notes, now) {
    const send = () => fetch(RELAY, { method: "POST", headers: { "Content-Type": "application/json" }, keepalive: true,
                                      body: JSON.stringify({ notes }) });
    if (now) { try { send().catch(() => { /* the page is going */ }); } catch (e) { /* the page is going */ } return; }
    const failed = lights.failed;
    lights.chain = lights.chain.then(async () => {
      if (failed !== lights.failed) return;   // an error came meanwhile: the switch is off
      let s = null;
      try { const r = await send(); s = await r.json(); if (!r.ok && !(s && s.error)) s = null; } catch (e) { s = null; }
      if (failed !== lights.failed) return;
      if (!s || s.error) { relayFailed((s && s.error) || "The app did not answer: is it still running on the PC?"); return; }
      if (lights.via !== "relay") return;   // switched off meanwhile
      lights.lit = new Set(s.lit); lights.out = { name: s.name };
      changed();
    });
  }
  function relayFailed(error) {
    lights.failed++;
    Object.assign(lights, { on: false, via: null, out: null, lit: new Set(), posted: "", error });
    store.set("exquisLights", false);
    changed();
  }
  function relight() {   // the keyboard shows the notes wanted: only what changes is sent
    if (!lights.on || lights.hidden) return;
    if (lights.via === "relay") {
      const text = sorted(lights.want).join(" ");
      if (text !== lights.posted) { lights.posted = text; post(sorted(lights.want)); }
      return;
    }
    if (lights.via !== "midi" || !lights.out) return;
    lightsSend(ExquisLink.lightMessages(lights.lit, lights.want));
    if (lights.out) lights.lit = new Set(lights.want);
  }
  function darken(leaving) {   // the notes lit put out (hidden, leaving)
    if (lights.via === "relay") {
      if (lights.posted !== "" || leaving) { lights.posted = ""; post([], leaving); }
      return;
    }
    lightsSend(ExquisLink.lightMessages(lights.lit, [])); lights.lit = new Set();
  }
  function lightsClear() {   // all off: also clears notes a page closed while they were lit may have left on
    if (lights.out) lightsSend(allOff());
    lights.lit = new Set();
  }
  function lightsFind() {   // the output chosen; one still there but left is cleared first, a new one cleared then lit
    if (lights.via === "relay") return changed();
    const out = pickedOutput(lights.access);
    if (out !== lights.out) {
      if (lights.on && lights.out && lights.out.state === "connected") lightsClear();
      lights.out = out; lights.error = "";
      if (lights.on) { lightsClear(); relight(); }
    }
    changed();
  }
  function refusal(e, what) {
    let framed = false;
    try { framed = typeof window !== "undefined" && window.top !== window.self; } catch (x) { framed = true; }
    if (framed) return `${what} is not allowed here: open the page on the PC from the app (uv run scripts/study_web.py).`;
    return `${what} not allowed (${(e && (e.message || e.name)) || e}): allow MIDI devices for this page in the browser's site settings, then press again.`;
  }
  async function lightsSwitch(on) {
    if (!on) {
      if (lights.via === "relay") { if (lights.posted !== "") post([]); lights.posted = ""; lights.lit = new Set(); lights.out = null; }
      else lightsClear();
      Object.assign(lights, { on: false, via: null, error: "" });
      store.set("exquisLights", false);
      changed();
      return;
    }
    Object.assign(lights, { on: true, error: "" });
    store.set("exquisLights", true);
    if (pick.name === null) { lights.via = null; return changed(); }   // None: nothing asked, nothing sent
    const app = relay ? await askApp() : null;
    if (!lights.on) return;   // switched off meanwhile
    if (throughPC(app)) {
      Object.assign(lights, { via: "relay", out: app.name ? { name: app.name } : null, lit: new Set() });
      lights.posted = sorted(lights.want).join(" ");
      post(sorted(lights.want));   // the app puts out all 128 notes when it opens the keyboard, then lights these
      return changed();
    }
    if (!hasMidi()) { Object.assign(lights, { on: false, error: NO_MIDI }); store.set("exquisLights", false); return changed(); }
    lights.via = "midi";
    const was = lights.access ? lights.out : undefined;
    if (!lights.access) {
      lights.asking = true; changed();   // the browser asks once per address: say where the question is
      try { lights.access = await navigator.requestMIDIAccess({ sysex: false }); lights.access.onstatechange = lightsFind; }
      catch (e) { Object.assign(lights, { on: false, via: null, error: refusal(e, "MIDI") }); store.set("exquisLights", false); }
      lights.asking = false;
    }
    lightsFind();
    if (lights.on && lights.out && lights.out === was) { lightsClear(); relight(); }   // on again, the keyboard already found
  }
  function light(notes) {
    lights.want = new Set([...notes].filter((p) => Number.isInteger(p) && p >= 0 && p < MIDI_NOTES));
    relight();
  }
  function lightsText() {
    if (lights.error) return lights.error;
    if (!lights.on) return "";
    if (pick.name === null) return NONE_TEXT;
    if (lights.asking) return "The browser asks to use MIDI devices: allow it to light the Exquis.";
    if (lights.via === "relay") return `Now lighting the notes on ${lights.out ? lights.out.name : "the Exquis"}, through the PC.`;
    return lights.out ? `Now lighting the notes on ${lights.out.name}.${pickOthers(lights.access, lights.out)}` : pickMissing(lights.access);
  }

  // ---------- the key on the physical Exquis ----------
  // "key on my Exquis": the key the page shows, its tonic and scale, on the keyboard's own scale display (the root
  // and scale lights it gives a key set on the device), through the manufacturer's Developer Mode: SysEx
  // F0 00 21 7E 7F cmd data… F7, a Get being the command alone, which the device answers with its value. Measured on
  // the device (PLAN.md, section D, firmware 3.0.0): with Developer Mode on the "other buttons" zone only (mask 20)
  // the pads keep playing as usual (velocity, pressure, MPE); the root (06) and the scale as 12 degrees from the root
  // (08) move the lights, not the notes under the fingers. Switched on: mask 20, then the device's own root, scale
  // number and degrees asked for (06, 07, 08) and kept, the answers awaited up to KEY_READ_MS; then the page's key.
  // Switched off, the page closed: what answered put back (06, 07, 08 in that order), then mask 00. The device sends
  // Refresh (03) on entering and leaving its Settings / Sound menu: the mask and the key are sent again, as the
  // manufacturer's Ableton Live script does. A MIDI access of its own, with SysEx (the browser asks for it apart):
  // the lights keep theirs, without.
  // The live pages' server sends a "key" event with every beat decided (keys mode, scripts/live_piano.py; band mode on
  // each beat, models/band/live.py), always the committed key, not each estimate (hearsight/webui/events.py), and the
  // last one again to a page that connects; a study page shows its song's key once, a guide each key it shows. So only
  // what differs from what was last sent goes out: the root when the tonic moves, the degrees when the scale's shape
  // above it changes.
  // The keyboard's notes, pad by pad, go to the panel too (onLayout), whose view takes the keyboard's note layout and
  // pad 0's note when it draws that layout: its Snapshot (09) asked for on entering, on each Refresh, and every
  // PADS_ASK_MS once it has answered one (its octave buttons, not taken over, send nothing when pressed). The answer:
  // an 11-byte header (its byte 5 the layout slot, the rest not known), then for each pad from 0 (bottom left) to 60
  // (top right) its MIDI note and its colour R G B (measured on firmware 3.1, PLAN.md section D).
  // Limits: a key set on the device while this is on is covered by the page's next one, and the key read at the start
  // comes back at the end; a page that ends without its pagehide (a crash) leaves the page's key and Developer Mode on
  // (the next start reads that key as the device's own); unplugged, nothing can be put back (entered again when
  // plugged back in). What the device sends besides (F0 00 21 7E F7 about every 0.4 s while the Exquis app is open,
  // 00 21 7E 2A id state on some button presses, the values it reports later) is ignored.
  const DEV_HEAD = [0xF0, 0x00, 0x21, 0x7E, 0x7F];   // Developer Mode's SysEx header
  const DEV = { mask: 0x00, refresh: 0x03, root: 0x06, scaleNumber: 0x07, degrees: 0x08, snapshot: 0x09 };
  const OTHER_BUTTONS = 0x20;         // the zone taken: the other buttons only, the pads keep playing
  const KEY_READ_MS = 1000;           // the device answered its Gets at once (measured)
  const MENU_CLOSED = 0x7F;           // Refresh's data on leaving its menu (0 entering Settings, 1 Sound)
  const MENU_ZONE = [0x04, 0x05];     // the zone taken while its Settings, its Sound menu is open (the Ableton script's)
  // The device's scale: 12 degrees, one per semitone above its root. That is the keyboard's own octave of 12 notes:
  // with a page of 24 notes to the octave the message would still hold 12
  const DEVICE_STEPS = 12;
  const KEY_PARTS = [DEV.root, DEV.scaleNumber, DEV.degrees];   // read at the start, put back in this order
  const ANSWER_SIZE = { [DEV.root]: 1, [DEV.scaleNumber]: 1, [DEV.degrees]: DEVICE_STEPS };
  const SNAP_HEAD = 11, SNAP_PADS = 61, SNAP_PAD_BYTES = 4;   // the Snapshot's header, its pads, each pad's note R G B
  const PADS_ASK_MS = 2000;
  // The keyboard's notes, pad 0 to 60, from a Snapshot's data; null for anything else (another size, not 7-bit data)
  function snapshotNotes(data) {
    if (data.length !== SNAP_HEAD + SNAP_PADS * SNAP_PAD_BYTES || data.some((b) => b > 0x7F)) return null;
    return Array.from({ length: SNAP_PADS }, (_, i) => data[SNAP_HEAD + i * SNAP_PAD_BYTES]);
  }
  function deviceDegrees(tonic, scale) {   // 1 where the note i semitones above the tonic is in the scale
    return Array.from({ length: DEVICE_STEPS }, (_, i) => (scale.includes((tonic + i) % DEVICE_STEPS) ? 1 : 0));
  }
  // ---- Exquis → page: the keyboard's own key read ----
  // What the keyboard's pads show is what counts: with the Exquis app open, the app pushes its own key and layout to
  // the keyboard, and the Snapshot's colours showed the app's key while the Gets (06 root, 08 degrees) still gave the
  // keyboard's stored one (PLAN.md, section D, firmware 3.1). So the key is read from the colours of the pads in each
  // Snapshot: the tonic's colour (SHOWN.tonic) on every pad of the tonic, the scale's on the scale's other notes, dark
  // elsewhere, the same at any brightness (compared by their direction, as R G B). A note whose pads all show another
  // colour (lit by "light my Exquis", pressed) takes its place from the last key read on that tonic, or from the Gets.
  // Without a pad in the tonic's colour (the scale display off, every tonic pad lit), the last reading stays, or the
  // Gets give the key.
  // In Developer Mode the keyboard's Settings menu belongs to the host (measured, firmware 3.1). The menu
  // opens on a key of its own (here always D, scale number 7, whatever the pads showed), reports each change made in
  // it (06 the root, 07 the scale's number in the keyboard's own list, never the degrees), and when it closes every
  // part the host doesn't send again goes back to that key: a root turned to G came back to D, and stayed D outside
  // Developer Mode; sending 06 after it closed kept G, and 07 alone kept the scale chosen. Changes echoed while the menu
  // was open were lost all the same. The manufacturer's Ableton script works this way: on Refresh it takes the menu's
  // zone only (04 Settings, 05 Sound) while the menu is open and the other buttons back on leaving, sets Live's key
  // from each report, and sends Live's key once the menu is closed. So here: while the menu is open nothing is asked
  // and each change it reports is kept; once it closes, the whole key is sent: the root changed there or the one read
  // before, the scale number changed there, else the degrees read before (not when the key read had a note no pad
  // told). Then it is read again.
  const SHOWN = { tonic: [0x7E, 0x5F, 0x40], scale: [0x57, 0x23, 0x67] };   // the pads' colours, firmware 3.1
  const DARK = 8, ALIKE = 0.98;   // brighter than DARK in some colour; a colour's direction this close to one shown
  function colourKind(r, g, b) {   // "tonic", "scale", "off", or null for another colour
    if (Math.max(r, g, b) < DARK) return "off";
    const size = Math.hypot(r, g, b);
    const found = Object.entries(SHOWN).find(([, c]) => (r * c[0] + g * c[1] + b * c[2]) / (size * Math.hypot(...c)) >= ALIKE);
    return found ? found[0] : null;
  }
  // The key the Snapshot's colours show, {tonic, scale, unknown}: the pitch classes (of the keyboard's 12) in the
  // scale and those no pad tells; null without exactly one note in the tonic's colour
  function snapshotKey(data, notes) {
    const seen = Array.from({ length: DEVICE_STEPS }, () => new Set());
    notes.forEach((note, i) => {
      const at = SNAP_HEAD + i * SNAP_PAD_BYTES, kind = colourKind(data[at + 1], data[at + 2], data[at + 3]);
      if (kind) seen[note % DEVICE_STEPS].add(kind);
    });
    const pcs = [...seen.keys()], tonics = pcs.filter((p) => seen[p].has("tonic"));
    if (tonics.length !== 1) return null;
    return { tonic: tonics[0], scale: pcs.filter((p) => seen[p].has("tonic") || seen[p].has("scale")),
             unknown: pcs.filter((p) => !seen[p].size) };
  }
  function keyRead() {   // the keyboard's key from what was read, handed on (onKey) when it changes
    if (keyDev.timer) return;   // the first Snapshot still awaited
    const g = keyDev.gets, c = keyDev.colours;
    const fromGets = Number.isInteger(g.root) && g.degrees
      ? { tonic: g.root, scale: g.degrees.flatMap((on, i) => (on ? [(g.root + i) % DEVICE_STEPS] : [])) } : null;
    let k = fromGets;
    keyDev.partial = false;
    if (c) {
      const kept = [keyDev.read, fromGets].find((x) => x && x.tonic === c.tonic);
      k = { tonic: c.tonic, scale: [...c.scale, ...c.unknown.filter((p) => kept && kept.scale.includes(p))] };
      keyDev.partial = !kept && c.unknown.length > 0;   // a note no pad tells, and nothing to take it from
    }
    if (k) k.scale = sorted(new Set([k.tonic, ...k.scale]));
    if (JSON.stringify(k) === JSON.stringify(keyDev.read)) return;
    keyDev.read = k;
    onKey(k);
    changed();
  }
  function keyAsk() {   // the keyboard's root and scale, and its pads (Exquis → page)
    keyDevSend(DEV.root); keyDevSend(DEV.degrees); keyDevSend(DEV.snapshot);
  }
  function keyRestore() {   // its menu closed: the key back, with what was changed in the menu (above)
    const k = keyDev.read, m = keyDev.menuKey;
    const root = DEV.root in m ? m[DEV.root] : k ? [k.tonic] : null;
    if (root) keyDevSend(DEV.root, root);
    if (DEV.scaleNumber in m) keyDevSend(DEV.scaleNumber, m[DEV.scaleNumber]);
    else if (DEV.degrees in m) keyDevSend(DEV.degrees, m[DEV.degrees]);
    else if (k && !keyDev.partial) keyDevSend(DEV.degrees, deviceDegrees(k.tonic, k.scale));   // its shape, from the root
    keyDev.menuKey = {};
  }
  // dir: "page" (the page's key shown on the keyboard), "exquis" (the keyboard's key read), null (off)
  const keyDev = { on: false, dir: null, asking: false, access: null, out: null, in: null, error: "",
                   entered: false, reading: false, timer: null, kept: {}, want: null, sent: null, padsRead: false,
                   gets: {}, colours: null, read: null, partial: false, menu: false, menuKey: {}, yielded: false };
  function keyDevMissing() {   // on, not ready: no output, or no input paired with it
    if (!keyDev.out) return pickMissing(keyDev.access);
    const ins = portNames(keyDev.access.inputs);
    const why = pick.name ? "none of its name, and not exactly one named Exquis" : "none named Exquis";
    return `No input found for ${keyDev.out.name}, to read its answers: ${why}. Inputs: ${ins.length ? ins.join(", ") : "none"}.`;
  }
  function keyText() {
    if (keyDev.error) return keyDev.error;
    if (!keyDev.on) return "";
    if (pick.name === null) return NONE_TEXT;
    const doing = (n) => (keyDev.dir === "exquis" ? `reading the key from ${n}` : `showing the key on ${n}`);
    if (keyDev.asking)
      return `The browser asks to use MIDI devices with SysEx: allow it to ${keyDev.dir === "exquis" ? "read the key off" : "show the key on"} the Exquis.`;
    return keyDev.out && keyDev.in ? `Now ${doing(keyDev.out.name)} (its answers from ${keyDev.in.name}).`
      + pickOthers(keyDev.access, keyDev.out) : keyDevMissing();
  }
  function keyDevSend(cmd, data = []) {
    try { keyDev.out.send([...DEV_HEAD, cmd, ...data, 0xF7]); }
    catch (e) { keyDev.out = null; keyDev.entered = false; keyDev.error = "the keyboard stopped answering"; changed(); }
  }
  function keyDevEnter() {   // Developer Mode on the other buttons, then the device's own key asked for
    clearTimeout(keyDev.timer);
    if (keyDev.dir === "exquis") {   // its own key is what it shows, so nothing to keep: its key read, its pads
      Object.assign(keyDev, { entered: true, reading: false, kept: {}, sent: null, padsRead: false, menu: false, menuKey: {} });
      keyDevSend(DEV.mask, [OTHER_BUTTONS]);
      keyAsk();
      // the Gets alone wait for the pads' answer, up to KEY_READ_MS: the app's key, shown, is not the Gets'
      keyDev.timer = setTimeout(() => { keyDev.timer = null; keyRead(); }, KEY_READ_MS);
      return;
    }
    Object.assign(keyDev, { entered: true, reading: true, kept: {}, sent: null, padsRead: false });
    keyDevSend(DEV.mask, [OTHER_BUTTONS]);
    for (const cmd of KEY_PARTS) keyDevSend(cmd);
    keyDevSend(DEV.snapshot);
    keyDev.timer = setTimeout(keyDevRead, KEY_READ_MS);
  }
  function keyDevRead() {   // the answers are in, or the wait is over: the page's key from now on
    clearTimeout(keyDev.timer);
    keyDev.timer = null; keyDev.reading = false;
    keyDevPush(true);
  }
  function keyDevPush(all) {   // the page's key: all of it, or what differs from what was last sent
    const k = keyDev.want, s = keyDev.sent;
    if (keyDev.dir !== "page" || !keyDev.out || !keyDev.entered || keyDev.reading || !k) return;
    if (all || !s || s.root !== k.root) keyDevSend(DEV.root, [k.root]);
    if (all || !s || s.degrees.join() !== k.degrees.join()) keyDevSend(DEV.degrees, k.degrees);
    keyDev.sent = k;
  }
  function keyDevLeave() {   // the device's own key back (the parts that answered), then out of Developer Mode
    clearTimeout(keyDev.timer);
    if (keyDev.out && keyDev.entered) {
      for (const cmd of KEY_PARTS) if (keyDev.kept[cmd]) keyDevSend(cmd, keyDev.kept[cmd]);
      keyDevSend(DEV.mask, [0x00]);
    }
    Object.assign(keyDev, { entered: false, reading: false, timer: null, sent: null, padsRead: false, menu: false, menuKey: {} });
    onLayout(null);   // the pads' own settings back
    keyForget();
  }
  function keyForget() {   // no keyboard's key any more (switched off, the other way, unplugged)
    Object.assign(keyDev, { gets: {}, colours: null });
    if (keyDev.read) { keyDev.read = null; onKey(null); }
  }
  function keyDevAskPads() {   // the keyboard's notes asked for again, while it answers (Exquis → page: its key too)
    if (!keyDev.on || !keyDev.out || !keyDev.entered || !keyDev.padsRead) return;
    if (keyDev.dir === "exquis") { if (!keyDev.menu) keyAsk(); } else keyDevSend(DEV.snapshot);
  }
  function keyDevHear(e) {
    const d = e.data, n = DEV_HEAD.length;
    if (!keyDev.on || !keyDev.entered || !d || d.length < n + 2 || d[d.length - 1] !== 0xF7
        || DEV_HEAD.some((b, i) => d[i] !== b)) return;   // not a Developer Mode message
    const cmd = d[n], data = [...d.slice(n + 1, d.length - 1)], reading = keyDev.dir === "exquis";
    if (cmd === DEV.refresh && reading) {   // its Settings or Sound menu opened, or closed (above)
      const was = keyDev.menu;
      keyDev.menu = data[0] !== MENU_CLOSED;
      keyDevSend(DEV.mask, [keyDev.menu ? MENU_ZONE[data[0]] || MENU_ZONE[0] : OTHER_BUTTONS]);
      if (!keyDev.menu) { if (was) keyRestore(); keyAsk(); }
      return;
    }
    if (cmd === DEV.refresh) {
      keyDevSend(DEV.mask, [OTHER_BUTTONS]);
      keyDevPush(true); keyDevSend(DEV.snapshot);
      return;
    }
    const pads = cmd === DEV.snapshot ? snapshotNotes(data) : null;
    if (pads) {
      keyDev.padsRead = true;
      onLayout(pads);
      if (reading && !keyDev.menu) {   // not the menu's key, which it shows while open
        clearTimeout(keyDev.timer); keyDev.timer = null;
        keyDev.colours = snapshotKey(data, pads) || keyDev.colours;
        keyRead();
      }
      return;
    }
    if (reading && KEY_PARTS.includes(cmd) && data.length === ANSWER_SIZE[cmd]) {
      if (keyDev.menu) { keyDev.menuKey[cmd] = data; return; }   // a change made in its menu, sent once it closes
      if (cmd === DEV.root) keyDev.gets.root = data[0]; else if (cmd === DEV.degrees) keyDev.gets.degrees = data;
      keyRead();
      return;
    }
    if (keyDev.reading && KEY_PARTS.includes(cmd) && data.length === ANSWER_SIZE[cmd] && !(cmd in keyDev.kept)) {
      keyDev.kept[cmd] = data;
      if (KEY_PARTS.every((c) => c in keyDev.kept)) keyDevRead();
    }
  }
  // The output chosen and its input (the keyboard chosen, above); a device new or back is entered (when on), one left
  // while still connected (another chosen, None, or its input gone) gets its own key back first
  function keyDevFind() {
    const out = pickedOutput(keyDev.access), inp = pickedInput(keyDev.access, out);
    if (out !== keyDev.out || inp !== keyDev.in) {
      if (keyDev.out && keyDev.out.state === "connected") keyDevLeave();
      if (keyDev.in) keyDev.in.onmidimessage = null;
      clearTimeout(keyDev.timer);
      Object.assign(keyDev, { out, in: inp, error: "", entered: false, reading: false, timer: null, sent: null, padsRead: false });
      onLayout(null);   // unplugged too: no keyboard to follow, nor its key
      keyForget();
      if (inp) inp.onmidimessage = keyDevHear;
      if (keyDev.on && out && inp) keyDevEnter();
    }
    changed();
  }
  // The key's way: true or "page" (page → Exquis), "exquis" (Exquis → page), false (off); the store keeps true for
  // page → Exquis, as before there were two ways
  const keyWay = (want) => (want === "exquis" ? "exquis" : want ? "page" : null);
  async function keyDevSwitch(want) {
    const dir = keyWay(want);
    if (!dir || (keyDev.dir && keyDev.dir !== dir)) keyDevLeave();   // off, or turned the other way: as when off first
    keyDev.on = !!dir; keyDev.dir = dir; keyDev.yielded = false;
    store.set("exquisKey", dir === "exquis" ? dir : !!dir);
    if (dir) keyClaim();   // the other pages step aside (below)
    if (dir && pick.name !== null && !keyDev.access) {   // None: nothing asked
      if (!hasMidi()) { keyDev.on = false; keyDev.error = NO_MIDI; }
      else {
        keyDev.asking = true; changed();
        try { keyDev.access = await navigator.requestMIDIAccess({ sysex: true }); keyDev.access.onstatechange = keyDevFind; }
        catch (e) { keyDev.on = false; keyDev.error = refusal(e, "MIDI with SysEx"); }
        keyDev.asking = false;
      }
      if (!keyDev.on) { keyDev.dir = null; store.set("exquisKey", false); }
    }
    keyDevFind();
    if (keyDev.on && keyDev.out && keyDev.in && !keyDev.entered) keyDevEnter();
  }
  // ---- one page at a time ----
  // The pages with the panel in this browser, at one address, share a channel. A page turning either key switch on, or
  // opened with one left on, tells the others, and a page whose key is on steps aside: switched off without a word to
  // the keyboard (the newcomer already talks to it), a note under its buttons saying why, the store left as the newcomer
  // set it. Going page → Exquis, it hands over the keyboard's own key it kept; the newcomer puts that back when it stops
  // (page → Exquis), or at once and reads it (Exquis → page): as if the other page had been switched off first, without
  // its messages crossing the newcomer's. Without this, a page left on "key on my Exquis" sent its key over each change
  // made in the keyboard's menu while another page read it (seen, PLAN.md section D). Pages at other
  // addresses (localhost and 127.0.0.1, the app's port and scripts/guides.py's) don't hear each other.
  const KEY_CHANNEL = "exquis-key";
  const YIELDED = "key switched off here: another page turned its key switch on (one page drives the keyboard's key at a time)";
  const me = Math.random().toString(36).slice(2);
  const channel = typeof BroadcastChannel === "function" ? new BroadcastChannel(KEY_CHANNEL) : null;
  if (channel && /** @type {any} */ (channel).unref) /** @type {any} */ (channel).unref();   // Node, running the tests: not kept alive by it
  function keyClaim() { if (channel) channel.postMessage({ take: me }); }
  function keyHeard(/** @type {MessageEvent} */ e) {
    const m = e.data || {};
    if (m.take && m.take !== me && keyDev.on) {   // another page took the key: this one steps aside
      const kept = keyDev.dir === "page" && keyDev.entered ? { ...keyDev.kept } : {};
      clearTimeout(keyDev.timer);
      Object.assign(keyDev, { on: false, dir: null, yielded: true, entered: false, reading: false, timer: null, sent: null,
                              padsRead: false, menu: false, menuKey: {} });
      onLayout(null);   // the page's own pad settings back, as when switched off
      keyForget();
      if (channel) channel.postMessage({ released: me, to: m.take, kept });
      changed();
    } else if (m.to === me && m.kept && keyDev.on) {   // the keyboard's own key, kept by the page that stepped aside
      const parts = KEY_PARTS.filter((c) => Array.isArray(m.kept[c]));
      if (!parts.length) return;
      if (keyDev.dir === "page") { keyDev.kept = Object.fromEntries(parts.map((c) => [c, m.kept[c]])); return; }
      if (!keyDev.out || !keyDev.entered) return;
      for (const c of parts) keyDevSend(c, m.kept[c]);
      if (!keyDev.menu) keyAsk();
    }
  }
  if (channel) channel.onmessage = keyHeard;
  function showKey(tonic, scale) {   // the key the page shows, sent where it differs
    if (!Number.isInteger(tonic) || !scale || !scale.length) return;   // no key yet ("listening…"): the last one stays
    keyDev.want = { root: tonic, degrees: deviceDegrees(tonic, scale) };
    keyDevPush(false);
  }

  // ---------- the notes played on a keyboard ----------
  // "play from my keyboard": the notes held on any MIDI keyboard connected (every input, the Exquis's too, whatever the
  // Keyboard menu says: it chooses where the lights and the key go), handed to the page (onNotes) on each Note On and
  // Note Off, as the MIDI notes held, and the note just struck (null on a release). Only a page that takes them
  // (onNotes given) has the switch. Its own MIDI access, without SysEx, asked on its click; a listener added beside
  // the key's (addEventListener, not onmidimessage), on each input connected now and plugged in later. A Note On at
  // velocity 0 is a Note Off, as MIDI says; the channel is not read. Limits: no sustain pedal (a note let go is gone),
  // and Web MIDI only (Chrome or Edge; not Safari, so no iPhone)
  const hear = { on: false, access: null, asking: false, error: "", held: new Set(), ins: new Set() };
  function hearMessage(e) {
    const d = e.data;
    if (!hear.on || !d || d.length < 3) return;
    const kind = d[0] & 0xF0, note = d[1];
    if (kind === 0x90 && d[2] > 0) hear.held.add(note);
    else if (kind === 0x80 || kind === 0x90) hear.held.delete(note);
    else return;
    if (onNotes) onNotes(sorted(hear.held), kind === 0x90 && d[2] > 0 ? note : null);
  }
  function hearFind() {   // a listener on each input connected, once
    if (!hear.access) return;
    for (const i of connectedPorts(hear.access.inputs)) {
      if (hear.ins.has(i)) continue;
      hear.ins.add(i);
      i.addEventListener("midimessage", hearMessage);
    }
    changed();
  }
  async function hearSwitch(on) {
    hear.on = !!on;
    hear.error = "";
    store.set("keyboardNotes", hear.on);
    if (!hear.on) { hear.held.clear(); if (onNotes) onNotes([], null); return changed(); }
    if (!hasMidi()) { Object.assign(hear, { on: false, error: NO_MIDI }); store.set("keyboardNotes", false); return changed(); }
    if (!hear.access) {
      hear.asking = true; changed();
      try {
        hear.access = await navigator.requestMIDIAccess({ sysex: false });
        hear.access.addEventListener("statechange", hearFind);
      } catch (e) { Object.assign(hear, { on: false, error: refusal(e, "MIDI") }); store.set("keyboardNotes", false); }
      hear.asking = false;
    }
    hearFind();
  }
  function hearText() {
    if (hear.error) return hear.error;
    if (!hear.on) return "";
    if (hear.asking) return "The browser asks to use MIDI devices: allow it to hear your keyboard.";
    const names = hear.access ? portNames(hear.access.inputs) : [];
    return names.length ? `Now hearing ${names.join(", ")}.` : "No MIDI keyboard found: plug one in (on a phone, by USB).";
  }

  // ---------- what the panel reads ----------
  function state() {
    const lightsReady = lights.on && pick.name !== null && (lights.via === "relay" || !!lights.out);
    return {
      none: pick.name === null,
      lights: { on: lights.on, ready: lightsReady, via: lights.via, out: lights.out ? lights.out.name : null, lit: sorted(lights.lit),
                asking: lights.asking, reachable: hasMidi() || !!(relay && lights.app), error: lights.error, text: lightsText(),
                warning: lights.via === "relay" ? "" : pickWarning("the lights will play their notes on it (a synth would sound them)") },
      key: { on: keyDev.on, dir: keyDev.dir, read: keyDev.read,
             ready: keyDev.on && !!keyDev.out && !!keyDev.in, out: keyDev.out ? keyDev.out.name : null,
             in: keyDev.in ? keyDev.in.name : null, asking: keyDev.asking, reachable: hasMidi(), error: keyDev.error, text: keyText(),
             note: keyDev.yielded ? YIELDED : "",
             warning: pickWarning("the key's SysEx is meant only for an Exquis") },
      hear: { on: hear.on, ready: hear.on && !!hear.access && portNames(hear.access.inputs).length > 0, asking: hear.asking,
              reachable: !!onNotes && hasMidi(), held: sorted(hear.held), error: hear.error, text: hearText(), warning: "" },
    };
  }

  // ---------- the link, set up ----------
  // Back on at load as left, without a question: through the PC, or where the browser says the permission is granted
  // (where it can't say, it is asked, as Chrome then answers from what it remembers). With None, nothing.
  async function granted(sysex) {
    try {
      if (typeof navigator !== "undefined" && navigator.permissions && navigator.permissions.query)
        // (MIDI's sysex field is the browser's, not in TypeScript's list of permission descriptors)
        return (await navigator.permissions.query(/** @type {any} */ ({ name: "midi", sysex }))).state === "granted";
    } catch (e) { /* the browser can't say */ }
    return true;
  }
  async function comeBack() {
    const lightsKept = !!store.get("exquisLights", store.get("guideLights", false)), keyKept = keyWay(store.get("exquisKey", false));
    // the notes played: any keyboard, whatever the Keyboard menu says
    if (onNotes && store.get("keyboardNotes", false) && hasMidi() && await granted(false)) hearSwitch(true);
    if (pick.name === null) { lights.on = lightsKept; keyDev.on = !!keyKept; keyDev.dir = keyKept; return changed(); }   // inert until another choice
    if (lightsKept) {
      if (relay && throughPC(await askApp())) lightsSwitch(true);
      else if (hasMidi() && await granted(false)) lightsSwitch(true);
    } else if (relay) askApp();   // whether the app relays: the switch is shown where it can reach the keyboard
    if (keyKept && hasMidi() && await granted(true)) keyDevSwitch(keyKept);
  }
  if (typeof window !== "undefined") {
    window.addEventListener("pagehide", () => { if (lights.on) darken(true); keyDevLeave(); });
    // Back from the browser's back-forward cache: the pagehide put the device's key back, so enter again
    window.addEventListener("pageshow", (e) => { if (e.persisted && keyDev.on && keyDev.out && keyDev.in) { keyClaim(); keyDevEnter(); } });
  }
  if (darkWhenHidden && typeof document !== "undefined" && document.addEventListener) {
    document.addEventListener("visibilitychange", () => {
      lights.hidden = !!document.hidden;
      if (!lights.on) return;
      if (lights.hidden) darken(false); else relight();
    });
  }
  setInterval(keyDevAskPads, PADS_ASK_MS);
  comeBack();
  return { choose, choices, lights: lightsSwitch, key: keyDevSwitch, hear: hearSwitch, light, showKey, state };
}
ExquisLink.NONE = "∅";   // the Keyboard menu's value for None (no output is named so)
// From the notes lit to the notes wanted: Note Off for those to go out, then Note On for those to light, each in
// rising order; nothing for a note in both (channel 1; the light is the same green at any velocity)
ExquisLink.lightMessages = function (lit, want) {
  const was = new Set(lit), now = new Set(want), up = (a, b) => a - b;
  return [...was].filter((p) => !now.has(p)).sort(up).map((p) => [0x80, p, 0])
    .concat([...now].filter((p) => !was.has(p)).sort(up).map((p) => [0x90, p, 127]));
};
