/* The instrument panel's host: between the page's messages, the instrument's view and the link to the physical
keyboard. The element <instrument-panel> (instrument_panel.js) makes the view and this host; the host makes the
keyboard's switches and chooser, puts them in the view's slots, runs the link (exquis_link.js) they turn on and off,
and decides what the keyboard lights. It uses no framework, so that scripts/page_test.js and
scripts/guide_page_test.py run it in Node with a stand-in view and document.

  const host = panelHost(view, { store, link, doc })
    view          the view element (the view contract, instrument_panel.js): the host sets its key, chord, pointed
                  and held, calls draw() and followDevice(notes), and appends its controls to it with slot "bar"
                  (the two switches) and slot "settings" (the Keyboard chooser)
    store         {get(key, default), set(key, value)}: the link's settings kept between visits
    link          the link's options (exquis_link.js: {relay, darkWhenHidden}) and the host's own, pointedLit (default
                  true: a chord pointed at is lit on the keyboard, every note of it, instead of the notes sounding;
                  false: the notes sounding only) and hear (true: the switch "play from my keyboard", the notes held
                  handed to host.onNotes's listeners); null: no keyboard, no switches, no chooser
    doc           the document the controls are made in (default: the page's)
  host.setKey(key)   the key to the view ({tonic, scale, altered, added, leans, names, label}) and its tonic and scale to the
                  keyboard's own scale display: the scale shown only, never the notes added beside it (a minor key
                  lights its seven). While the key goes Exquis → page, the view shows the keyboard's key instead, with
                  a line under its buttons ("key from your Exquis: A minor"); the page's own comes back when it stops
  host.onDeviceKey(listener)   listener(key) with the keyboard's key, named (theory.js keyOfScale), now and each time
                  it changes, null when there is none; also the event "device-key" from the view (detail: the same)
  host.setChord(chord, pointed), host.setHeld({levels, hands, byHand}), host.setSounding(notes)
                  (the MIDI notes sounding, for the keyboard's lights: on a timer, not on frames), host.draw()
  host.onKeyboard(listener)   listener(state) now and after each change of the link (its state()); nothing without one
  host.onNotes(listener)   listener(notes, struck) with the MIDI notes held on a keyboard and the note just struck (null
                  on a release), while "play from my keyboard" is on
  host.onLayout(listener)   listener(notes) with the keyboard's note on each pad (0 to 60 as the device numbers them),
                  read while a key switch is on, and null when they stop (exquis_link.js onLayout): a guide that draws
                  the keyboard on its own figures (the Tonnetz game) places it by them; nothing without a link
  host.setTranspose(n)   the keyboard heard n half steps higher than it plays (a page that moves its grid, as the
                  Exquis's own transpose would): the notes played and its pads' notes come up by n, the key and the
                  lights sent to it down by n, so that its pads show what they sound; 0 by default
  host.link       the link (exquis_link.js's ExquisLink), or null
  host.view       the view the host talks to; host.setView(view): another view (the panel's switch, Exquis or piano):
                  the host's controls move into it, in the same slots, and the link stays as it is (the page hands
                  the new view what it shows)

The switches, under the pads after the view's own buttons: "light my Exquis", and the key's two, "key on my Exquis"
(page → Exquis) and "key from my Exquis" (Exquis → page), one at a time (the keyboard's layout followed while either
is on), each pressed while it reaches the keyboard, its words while the browser asks
or no Exquis is found, its tooltip its own words (TITLES), then what it does now, then a warning for a device not
named Exquis; hidden where it can't reach a keyboard (no Web MIDI, and for the lights no app either), greyed out
while None is chosen. The chooser, in More settings: Automatic, None, the devices connected. The same on every page.

On a page that takes the notes played (link.hear), one more, "play from my keyboard", for any MIDI keyboard.

Limits: the controls' ids (pb-device, pb-key, pb-key-in, pb-hear, exquis-device) are unique in their shadow root, so one host per panel.
The lights of a chord pointed at count MIDI's 12 notes to the octave. */
import { ExquisLink } from "./exquis_link.js";
import { pc, up, keyOfScale } from "./theory.js";
import { esc, t } from "./util.js";

// The switches' and the chooser's own words (their tooltips begin with them)
export const TITLES = {
  lights: t("Light the notes sounding on the keyboard itself, in green, on its own layout (on a song or live page, a chord pointed at: every note of it; in a guide, each chord played until the next). From this browser (Chrome or Edge, which ask once to use MIDI devices), or, in a guide the app serves, through the PC the keyboard is plugged into (from a phone too). The keyboard plays as usual and the Exquis app can stay connected"),
  key: t("Show the page's key on the keyboard's own scale display: its tonic and scale light as a key set on the Exquis does, and follow the key the page shows. It uses the Exquis's Developer Mode on its other-buttons zone only, so the pads play as usual (velocity, pressure, MPE). The browser asks once to let the page send SysEx (Chrome or Edge). While on, the pads here also take the keyboard's note layout and its pad 0, read from it (the Exquis layout or the tilted Tonnetz; your own settings come back when it is off). Switched off, or the page closed, the keyboard's own key is put back. It can't run alongside the Ableton Live script, which drives the same display"),
  keyFrom: t("Show the keyboard's own key on the pads here: the tonic and scale its pads light, read from it (with the Exquis app open, the app's key, as the keyboard shows it), named when the scale has a name, its degrees otherwise. A guide takes it as its key; a song or live page keeps the key it hears in its text. Nothing of the page's is sent to the keyboard: it uses the Exquis's Developer Mode on its other-buttons zone only, to read, so the pads play as usual. The browser asks once to let the page use SysEx (Chrome or Edge). While on, the pads here also take the keyboard's note layout and its pad 0. It can't run alongside the Ableton Live script, which takes the same zone"),
  hear: t("Play here from a MIDI keyboard plugged into this computer or phone (by USB, or Bluetooth where the system pairs it): any keyboard, an Exquis or another, whatever the Keyboard setting. The page shows the notes you hold, names their chord and plays them. Chrome or Edge, which ask once to use MIDI devices; not Safari, so not on an iPhone"),
  keyboard: t("The MIDI device that \"light my Exquis\" and the key's switches use. Automatic: the first whose name holds \"Exquis\". None: no keyboard, nothing is sent and the browser is not asked for MIDI. Choose one when several are connected, or when yours has another name (a hub, a port renamed): one not named Exquis would get the lights' notes (a synth would sound them) and the key's SysEx, meant only for an Exquis. The list fills once a switch has asked for MIDI"),
};

/** @param {any} view @param {{store: any, link?: any, doc?: any}} options */
export function panelHost(view, { store, link = null, doc = document }) {
  let pointed = null, sounding = [];
  const pointedLit = !link || link.pointedLit !== false;
  const listeners = [];

  // ---------- the keyboard's switches and chooser ----------
  let exquis = null, lightsButton = null, keyButton = null, keyInButton = null, hearButton = null, select = null, shown = "";
  const noteListeners = [], layoutListeners = [];
  let pageKey = null, deviceKey = null, deviceNote = null;
  // the keyboard transposed by the page (setTranspose): its pad playing MIDI note m stands for m + transpose
  let transpose = 0, padNotes = null;
  const sendKey = () => { if (exquis && pageKey) exquis.showKey(up(pageKey.tonic, -transpose), pageKey.scale.map((p) => up(p, -transpose))); };
  function layoutRead(notes) {
    padNotes = notes;
    const heard = notes ? notes.map((m) => m + transpose) : null;
    if (view.followDevice) view.followDevice(heard);
    for (const f of layoutListeners) f(heard);
  }
  const keyListeners = [];
  function button(id, text, title) {
    const b = doc.createElement("button");
    b.className = "pb-follow";
    b.id = id;
    b.textContent = text;
    b.title = title;
    b.setAttribute("aria-pressed", "false");
    b.slot = "bar";
    view.append(b);
    return b;
  }
  // The switches and the chooser as the link says; then the page's listeners
  function show() {
    if (!exquis) return;
    const s = exquis.state(), c = exquis.choices();
    const html = c.options.map(([value, text, disabled]) => (disabled ? `<option disabled>${esc(text)}</option>`
      : `<option value="${esc(value)}">${esc(text)}</option>`)).join("");
    if (html !== shown) { select.innerHTML = html; shown = html; }   // not redrawn while open, unchanged
    select.value = c.value;
    select.title = TITLES.keyboard + (c.warning ? `\n${c.warning}` : "");
    // The key's two switches share its state: the one of its way (dir) is the one on
    const way = (dir) => ({ ...s.key, on: s.key.on && s.key.dir === dir, ready: s.key.ready && s.key.dir === dir,
                            asking: s.key.asking && s.key.dir === dir, text: s.key.dir === dir ? s.key.text : "" });
    const sysex = t("allow MIDI with SysEx in the browser");
    for (const [b, k, plain, asking, title] of [[lightsButton, s.lights, t("light my Exquis"), t("allow MIDI in the browser"), TITLES.lights],
                                                 [keyButton, way("page"), t("key on my Exquis"), sysex, TITLES.key],
                                                 [keyInButton, way("exquis"), t("key from my Exquis"), sysex, TITLES.keyFrom]]) {
      b.hidden = !k.reachable;
      b.disabled = s.none;
      b.setAttribute("aria-pressed", String(!!k.ready));
      b.textContent = k.asking ? asking : !k.on || k.ready || s.none ? plain : t("Exquis not found");
      b.title = title + (k.text ? `\n${k.text}` : "") + (k.warning ? `\n${k.warning}` : "");
    }
    if (hearButton) {   // any keyboard: None in the Keyboard menu doesn't turn it off
      const h = s.hear;
      hearButton.hidden = !h.reachable;
      hearButton.setAttribute("aria-pressed", String(!!h.ready));
      hearButton.textContent = h.asking ? t("allow MIDI in the browser") : !h.on || h.ready ? t("play from my keyboard") : t("no keyboard found");
      hearButton.title = TITLES.hear + (h.text ? `\n${h.text}` : "");
    }
    if (!deviceKey) { deviceNote.textContent = s.key.note; deviceNote.hidden = !s.key.note; }   // switched off by another page
    for (const f of listeners) f(s);
  }
  if (link) {
    lightsButton = button("pb-device", t("light my Exquis"), TITLES.lights);
    keyButton = button("pb-key", t("key on my Exquis"), TITLES.key);
    keyInButton = button("pb-key-in", t("key from my Exquis"), TITLES.keyFrom);
    if (link.hear) hearButton = button("pb-hear", t("play from my keyboard"), TITLES.hear);
    deviceNote = doc.createElement("p");
    deviceNote.id = deviceNote.className = "device-key";
    deviceNote.hidden = true;
    deviceNote.slot = "below-bar";
    view.append(deviceNote);
    const label = doc.createElement("label");
    label.className = "keyboard-pick";
    label.append(t("Keyboard") + " ");
    select = doc.createElement("select");
    select.id = "exquis-device";
    select.title = TITLES.keyboard;
    label.append(select);
    label.slot = "settings";
    view.append(label);
    exquis = ExquisLink({ store, relay: !!link.relay, darkWhenHidden: !!link.darkWhenHidden, onChange: show,
                          onLayout: layoutRead,
                          onKey: deviceKeyRead,
                          onNotes: link.hear ? (notes, struck) => {
                            const heard = notes.map((m) => m + transpose), hit = struck === null ? null : struck + transpose;
                            for (const f of noteListeners) f(heard, hit);
                          } : null });
    lightsButton.onclick = () => exquis.lights(!exquis.state().lights.on);
    // one way at a time: a click on the way that is on turns the key off, on the other turns it that way
    const turn = (dir) => () => { const k = exquis.state().key; exquis.key(k.on && k.dir === dir ? false : dir); };
    keyButton.onclick = turn("page");
    keyInButton.onclick = turn("exquis");
    if (hearButton) hearButton.onclick = () => exquis.hear(!exquis.state().hear.on);
    select.onchange = (e) => exquis.choose(e.target.value);
    show();
  }

  // ---------- the keyboard's own key (Exquis → page) ----------
  // Named as the on-screen Exquis shows it (theory.js keyOfScale), with no altered or added notes: those belong to a
  // key heard or chosen, not to the scale display. The view shows it in place of the page's key until it stops
  function deviceKeyRead(k) {
    deviceKey = k ? { ...keyOfScale(up(k.tonic, transpose), k.scale.map((p) => up(p, transpose))), altered: [], added: [] } : null;
    deviceNote.hidden = !deviceKey;
    deviceNote.textContent = deviceKey ? t("key from your Exquis: {key}", { key: deviceKey.label }) : "";
    const now = deviceKey || pageKey;
    if (now) view.key = now;
    for (const f of keyListeners) f(deviceKey);
    if (view.dispatchEvent && typeof CustomEvent === "function")
      view.dispatchEvent(new CustomEvent("device-key", { detail: deviceKey, bubbles: true, composed: true }));
  }

  // ---------- what the keyboard lights ----------
  // The notes sounding; while a chord is pointed at (pointedLit), that chord's notes instead, on every pad, so that its
  // shapes can be found on the keyboard (MIDI's notes)
  function relight() {
    if (!exquis) return;
    const pcs = pointedLit && pointed && pointed.pcs && pointed.pcs.length ? pointed.pcs : null;
    exquis.light(pcs ? [...Array(128).keys()].filter((p) => pcs.includes(pc(p + transpose))) : sounding.map((m) => m - transpose));
  }

  // The host's own elements in the view's light DOM (the switches, the line under them, the chooser)
  const own = () => [lightsButton, keyButton, keyInButton, hearButton, deviceNote, select && select.parentNode].filter(Boolean);
  return {
    link: exquis,
    get view() { return view; },
    setView(next) {
      if (next === view) return;
      for (const el of own()) next.append(el);
      view = next;
      if (deviceKey) view.key = deviceKey;
    },
    setKey(k) { pageKey = k; if (!deviceKey) view.key = k; sendKey(); },
    setTranspose(n) {
      if (n === transpose) return;
      transpose = n; sendKey(); relight();
      if (padNotes) layoutRead(padNotes);
    },
    setChord(chord, point = null) { view.chord = chord; view.pointed = point; pointed = point; relight(); },
    setHeld(held) { view.held = held; },
    setSounding(notes) { sounding = [...notes]; relight(); },
    draw() { view.draw(); },
    onKeyboard(listener) { if (!exquis) return; listeners.push(listener); listener(exquis.state()); },
    onNotes(listener) { noteListeners.push(listener); },
    onLayout(listener) { if (exquis) layoutListeners.push(listener); },
    onDeviceKey(listener) { if (!exquis) return; keyListeners.push(listener); listener(deviceKey); },
  };
}
