// @vitest-environment happy-dom
// The element <instrument-panel> (hearsight/webui/instrument_panel.js) in happy-dom: it hosts the view (<exquis-view>)
// in its shadow root and exports its parts, hands the view what the page sets (the key, the chord, the chord pointed
// at, the notes held, the hands), set before or after it is connected, passes the page's caption and switches' line
// on to the view's slots, lets the view's events through to the page, forgets the song on reset, and with a link puts
// the keyboard's switches and chooser in the view's slots, inside its own shadow root (none without). The host's
// keyboard rules and the link's bytes are scripts/page_test.js's and scripts/guide_page_test.py's (stand-ins in
// Node); this checks the element around them. Web MIDI here is a stand-in that records what it is asked: no device.
import { afterEach, describe, expect, it } from "vitest";
import * as Theory from "../hearsight/webui/theory.js";
import "../hearsight/webui/instrument_panel.js";

const defaults = () => ({ base: 48, bottom: 6, labels: "both", rotation: 0, auto: true, unisons: "focus", tonnetz: false, pads: "exquis" });
const C_MAJOR = { tonic: 0, scale: [0, 2, 4, 5, 7, 9, 11], altered: [], names: Theory.SHARPS, label: "C major" };
const settle = () => new Promise((r) => setTimeout(r, 0));
function make(options = {}, before = {}) {
  const stored = { instrument: "exquis" }, events = [];   // the Exquis chosen (a first visit's piano: piano_view.test.mjs)
  const store = { get: (k, d) => (k in stored ? stored[k] : d), set: (k, v) => { stored[k] = v; } };
  const panel = document.createElement("instrument-panel");
  Object.assign(panel, { store, settings: defaults(), ...options });
  Object.assign(panel, before);   // what the page shows, set before the panel is connected
  for (const type of ["settings-change", "pad0-move", "shape-change"]) document.addEventListener(type, (e) => events.push([type, e.composedPath()]));
  document.body.append(panel);
  return { panel, stored, events };
}
afterEach(() => { document.body.innerHTML = ""; });

describe("<instrument-panel>", () => {
  it("hosts the view in its shadow root, its parts exported", () => {
    const { panel } = make();
    const view = panel.view;
    expect(view.tagName).toBe("EXQUIS-VIEW");
    expect(panel.shadowRoot.contains(view)).toBe(true);
    expect(view.getAttribute("exportparts")).toBe("title, pads, bar, legend, gear, settings");
    view.draw();
    expect(view.shadowRoot.querySelectorAll("path.pad")).toHaveLength(61);
    expect(view.settings).toBe(panel.settings);   // the page's settings object, shared
  });

  it("hands the view the key, the chord, the chord pointed at, the notes held and the hands", async () => {
    const { panel } = make();
    const view = panel.view, chord = { name: "C", root: 0, pcs: [0, 4, 7] }, pointed = { name: "Am", root: 9, pcs: [9, 0, 4] };
    panel.key = C_MAJOR;
    panel.chord = chord;
    panel.pointed = pointed;
    const held = { levels: new Map([[60, 1]]), hands: new Map([[60, "R"]]), byHand: false };
    panel.held = held;
    panel.hands = true;
    expect([view.key, view.chord, view.pointed, view.held, view.hands]).toEqual([C_MAJOR, chord, pointed, held, true]);
    expect([panel.key, panel.chord, panel.pointed, panel.held, panel.hands]).toEqual([C_MAJOR, chord, pointed, held, true]);
    panel.pointed = null;
    expect([view.chord, view.pointed]).toEqual([chord, null]);   // the chord kept when the pointer goes
    panel.draw();
    await settle();
    expect(view.shadowRoot.querySelectorAll("path.pad.tonic").length).toBeGreaterThan(0);
    panel.reset();
    expect([panel.key, panel.held]).toEqual([null, null]);
  });

  it("takes what the page shows before it is connected", () => {
    const chord = { name: "G", root: 7, pcs: [7, 11, 2] };
    const { panel } = make({}, { key: C_MAJOR, chord, hands: true, sounding: [55, 59] });
    const view = panel.view;
    expect([view.key, view.chord, view.hands]).toEqual([C_MAJOR, chord, true]);
    expect(panel.sounding).toEqual([55, 59]);
  });

  it("passes the page's caption and line on to the view's slots", async () => {
    const { panel } = make();
    await panel.updateComplete;   // rendered (by itself: a task after it is connected)
    const caption = document.createElement("p"), line = document.createElement("p");
    caption.slot = "caption";
    line.slot = "below-bar";
    panel.append(caption, line);
    const own = (name) => [...panel.shadowRoot.querySelectorAll("slot")].find((s) => s.getAttribute("name") === name);
    expect(own("caption").assignedElements()).toEqual([caption]);
    expect(own("below-bar").assignedElements()).toEqual([line]);
    expect(own("caption").getAttribute("slot")).toBe("caption");   // and on, into the view's slot of that name
    expect(own("below-bar").getAttribute("slot")).toBe("below-bar");
  });

  it("lets the view's events through to the page", () => {
    const { panel, events } = make();
    events.length = 0;
    panel.view.setBase(50);
    panel.view.shadowRoot.querySelector('[data-move="tonnetz"]').click();   // the triangles switched on
    const types = events.map(([t]) => t);
    expect(types).toContain("pad0-move");
    expect(types).toContain("settings-change");
    expect(events.every(([, path]) => path.includes(panel) && path.includes(document))).toBe(true);   // through the panel to the page
  });

  it("without a link: no switches, no chooser, no keyboard state", () => {
    const { panel } = make();
    const heard = [];
    panel.onKeyboard((s) => heard.push(s));
    expect(panel.view.querySelectorAll("button, select")).toHaveLength(0);
    expect(heard).toEqual([]);
  });

  it("with a link: the switches and the chooser in the view's slots, inside the panel; MIDI asked on a click only", async () => {
    const asked = [];
    Object.defineProperty(navigator, "requestMIDIAccess", { configurable: true,
      value: async (o) => { asked.push(o); return { outputs: new Map(), inputs: new Map(), onstatechange: null }; } });
    try {
      const { panel, stored } = make({ link: {} });
      const view = panel.view, heard = [];
      panel.onKeyboard((s) => heard.push(s));
      const lights = view.querySelector("#pb-device"), key = view.querySelector("#pb-key"), pick = view.querySelector("#exquis-device");
      expect([lights.slot, key.slot, pick.closest("label").slot]).toEqual(["bar", "bar", "settings"]);
      expect([lights.textContent, key.textContent]).toEqual(["light my Exquis", "key on my Exquis"]);
      expect([lights.hidden, key.hidden]).toEqual([false, false]);
      expect(document.getElementById("pb-device")).toBe(null);   // not in the page's document: the panel's own
      expect(panel.shadowRoot.getElementById("pb-device")).toBe(lights);
      expect(heard).toHaveLength(1);
      await settle();
      expect(asked).toEqual([]);
      lights.click();
      await settle();
      expect(asked).toEqual([{ sysex: false }]);
      expect(stored.exquisLights).toBe(true);
      expect(heard.length).toBeGreaterThan(1);
    } finally {
      delete navigator.requestMIDIAccess;
    }
  });
});
