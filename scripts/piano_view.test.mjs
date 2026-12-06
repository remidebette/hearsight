// @vitest-environment happy-dom
// The on-screen piano (hearsight/webui/piano_keys.js, its keys and what each shows as plain data; piano_view.js, the
// element <piano-view>) and the instrument panel's switch between the Exquis and the piano (instrument_panel.js): the
// keyboard's keys from a C for whole octaves, the black keys between the white ones, the key's scale and tonic, the
// chord's borders in every octave (thick on the root, dashed when pointed at), the exact notes sounding filled, a note
// beyond the keys shown counted at its end; the keys do not move when the chord changes (only the settings move them);
// the switch kept in the store, the page's key, chord and notes handed to the new view, the keyboard's switches moved
// into it.
import { afterEach, describe, expect, it } from "vitest";
import * as Theory from "../hearsight/webui/theory.js";
import { pianoKeys, keyLooks, beyond, BLACK_PCS } from "../hearsight/webui/piano_keys.js";
import "../hearsight/webui/instrument_panel.js";

const C_MAJOR = { tonic: 0, scale: [0, 2, 4, 5, 7, 9, 11], altered: [], names: Theory.SHARPS, label: "C major" };
const A_MINOR = { tonic: 9, scale: [9, 11, 0, 2, 4, 5, 7], altered: [], added: [[8, "leading tone"]], names: Theory.SHARPS, label: "A minor" };
const C = { name: "C", root: 0, pcs: [0, 4, 7] }, AM = { name: "Am", root: 9, pcs: [9, 0, 4] }, E = { name: "E", root: 4, pcs: [4, 8, 11] };
const settle = () => new Promise((r) => setTimeout(r, 0));
const defaults = () => ({ base: 48, bottom: 6, labels: "both", rotation: 0, auto: true, unisons: "focus", tonnetz: false, pads: "exquis" });
afterEach(() => { document.body.innerHTML = ""; });

describe("the piano's keys (piano_keys.js)", () => {
  it("lays out whole octaves from a C, the C above included, white keys first", () => {
    const keys = pianoKeys(36, 4);
    expect(keys).toHaveLength(4 * 12 + 1);
    const whites = keys.filter((k) => !k.black), blacks = keys.filter((k) => k.black);
    expect([whites.length, blacks.length]).toEqual([29, 20]);
    expect(keys.findIndex((k) => k.black)).toBe(29);   // drawn under the black keys
    expect([whites[0].midi, whites.at(-1).midi]).toEqual([36, 84]);
    expect(whites.map((k) => k.x)).toEqual([...Array(29).keys()]);
    expect(blacks.every((k) => BLACK_PCS.includes(Theory.pc(k.midi)))).toBe(true);
    const cs = blacks.find((k) => k.midi === 37);   // C♯ on the line between C and D
    expect(cs.x + cs.w / 2).toBeCloseTo(1);
    expect(blacks.find((k) => k.midi === 42).x + 0.3).toBeCloseTo(4);   // F♯ between F and G
  });

  it("shows the scale, the tonic, the chord in every octave and the exact notes sounding", () => {
    const keys = pianoKeys(48, 2);
    const looks = keyLooks(keys, { ...C_MAJOR, chord: C, levels: new Map([[60, 1], [64, 0.5]]) });
    const at = (m) => looks[keys.findIndex((k) => k.midi === m)];
    expect(at(48).classes).toEqual(["scale", "tonic", "root"]);
    expect(at(60).classes).toEqual(["scale", "tonic", "root"]);
    expect([at(52).ring, at(67).ring, at(69).ring]).toEqual(["tone", "tone", null]);
    expect(at(49).classes).toEqual([]);   // C♯: outside the scale and the chord
    expect([at(60).fill, at(64).fill, at(48).fill]).toEqual([{ level: 1, hand: null, off: false }, { level: 0.5, hand: null, off: false }, null]);
  });

  it("marks a chord pointed at over the one playing, notes outside the scale and added ones, the hands", () => {
    const keys = pianoKeys(48, 1);
    const looks = keyLooks(keys, { tonic: 9, scale: A_MINOR.scale, added: [8], chord: AM, pointed: E,
                                   levels: new Map([[56, 1], [57, 1]]), hands: new Map([[56, "R"], [57, "L"]]), byHand: true });
    const at = (m) => looks[keys.findIndex((k) => k.midi === m)];
    expect(at(56).classes).toEqual(["added", "pointed", "tone", "outside"]);   // G♯, the 3rd of E, beside A minor's scale
    expect(at(56).fill).toEqual({ level: 1, hand: "R", off: true });
    expect(at(57).classes).toEqual(["scale", "tonic", "faint", "root"]);       // A: Am's root, faint under E
    expect(at(52).classes).toEqual(["scale", "pointed", "root"]);              // E: the root pointed at
    expect(at(57).fill.hand).toBe("L");
  });

  it("counts the notes sounding beyond the keys shown, at each end", () => {
    const keys = pianoKeys(48, 2);
    expect(beyond(keys, new Map([[36, 1], [47, 1], [48, 1], [72, 1], [73, 1], [90, 0]]))).toEqual({ below: 2, above: 1 });
  });
});

function make(options = {}, kept = {}) {
  const stored = { ...kept }, events = [];
  const store = { get: (k, d) => (k in stored ? stored[k] : d), set: (k, v) => { stored[k] = v; } };
  const panel = document.createElement("instrument-panel");
  Object.assign(panel, { store, settings: defaults(), ...options });
  document.addEventListener("instrument-change", (e) => events.push(e.detail));
  document.body.append(panel);
  return { panel, stored, store, events };
}
const keysOf = (view) => [...view.shadowRoot.querySelectorAll("rect.k")];

describe("<piano-view> in the instrument panel", () => {
  it("a switch between the Exquis and the piano, kept in the store, the page's key, chord and notes handed over", async () => {
    const { panel, stored, events } = make({}, { instrument: "exquis" });
    panel.key = C_MAJOR;
    panel.chord = C;
    panel.held = { levels: new Map([[60, 1], [64, 1], [67, 1]]), hands: new Map(), byHand: false };
    expect(panel.view.tagName).toBe("EXQUIS-VIEW");
    const buttons = [...panel.shadowRoot.querySelectorAll(".choose button")];
    expect(buttons.map((b) => [b.textContent, b.getAttribute("aria-pressed")])).toEqual([["Piano", "false"], ["Exquis", "true"]]);   // the piano on the left
    buttons[0].click();
    await settle();
    const view = panel.view;
    expect(view.tagName).toBe("PIANO-VIEW");
    expect(panel.shadowRoot.querySelectorAll("exquis-view")).toHaveLength(0);
    expect(stored.instrument).toBe("piano");
    expect(events.at(-1)).toEqual({ instrument: "piano" });
    expect([view.key, view.chord]).toEqual([C_MAJOR, C]);
    expect(view.getAttribute("exportparts")).toBe("title, pads, bar, legend, gear, settings");
    view.draw();
    expect(keysOf(view)).toHaveLength(37);   // C3 to C6, the default
    expect(view.shadowRoot.querySelectorAll("rect.fill")).toHaveLength(3);
    expect(view.shadowRoot.querySelectorAll("rect.ring.root")).toHaveLength(4);   // every C
    expect(view.shadowRoot.querySelectorAll("circle.tonic-dot")).toHaveLength(4);
    panel.instrument = "exquis";
    await settle();
    expect(panel.view.tagName).toBe("EXQUIS-VIEW");
    expect(stored.instrument).toBe("exquis");
  });

  it("shows the piano on a first visit, nothing kept until a choice", async () => {
    const { panel, stored } = make();
    expect(panel.view.tagName).toBe("PIANO-VIEW");
    expect(stored.instrument).toBe(undefined);
    panel.instrument = "exquis";
    await settle();
    expect(stored.instrument).toBe("exquis");
  });

  it("opens on the instrument kept; one instrument offered: no switch", () => {
    const { panel } = make({ store: { get: (k, d) => (k === "instrument" ? "piano" : d), set() {} } });
    expect(panel.view.tagName).toBe("PIANO-VIEW");
    expect(panel.shadowRoot.querySelectorAll(".choose button")).toHaveLength(2);
    document.body.innerHTML = "";
    const one = make({ instruments: ["exquis"] }).panel;
    expect(one.shadowRoot.querySelector(".choose")).toBe(null);
  });

  it("keeps its keys where they are when the chord changes; its settings move them", async () => {
    const { panel, stored } = make();
    panel.instrument = "piano";
    panel.key = C_MAJOR;
    panel.chord = C;
    panel.draw();
    const view = panel.view, frame = () => keysOf(view).map((r) => [r.getAttribute("x"), r.getAttribute("width")]);
    const before = frame();
    panel.chord = AM;
    panel.draw();
    expect(frame()).toEqual(before);
    const lower = view.shadowRoot.querySelector('[data-move="octave"]');
    lower.click();   // the octave button: the keys move only when asked
    await settle();
    expect(stored.pianoFrom).toBe(36);
    expect(keysOf(view)).toHaveLength(37);
    const octaves = view.shadowRoot.querySelector('select[name="piano-octaves"]');
    octaves.value = "2";
    octaves.dispatchEvent(new Event("change"));
    await settle();
    expect(stored.pianoOctaves).toBe(2);
    expect(keysOf(view)).toHaveLength(25);
  });

  it("moves the keyboard's switches with the view, shown with the Exquis only", async () => {
    Object.defineProperty(navigator, "requestMIDIAccess", { configurable: true,
      value: async () => ({ outputs: new Map(), inputs: new Map(), onstatechange: null }) });
    try {
      const { panel } = make({ link: {} }, { instrument: "exquis" });
      const lights = panel.view.querySelector("#pb-device");
      panel.instrument = "piano";
      await settle();
      expect(panel.view.tagName).toBe("PIANO-VIEW");
      expect(panel.view.querySelector("#pb-device")).toBe(lights);
      await panel.view.updateComplete;
      expect(panel.view.shadowRoot.querySelector('slot[name="bar"]')).toBe(null);   // the piano has no slot for them: out of sight
      panel.instrument = "exquis";
      await settle();
      await panel.view.updateComplete;
      expect(panel.view.querySelector("#pb-device")).toBe(lights);
      expect(panel.view.shadowRoot.querySelector('slot[name="bar"]').assignedElements()).toContain(lights);
    } finally {
      delete navigator.requestMIDIAccess;
    }
  });
});
