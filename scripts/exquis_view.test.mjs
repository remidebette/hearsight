// @vitest-environment happy-dom
// The element <exquis-view> (hearsight/webui/exquis_view.js) in happy-dom: it renders the drawing of exquis_pads.js in
// its shadow root (the same pads as the drawing's padNotes, by note name), takes its properties (the key, the chord,
// the chord pointed at, the notes held, the legend's hands), sends its events (settings-change with or without place,
// pad0-move by hand, page and keyboard, shape-change), keeps the settings under the live page's keys, redraws once
// after several properties change, exposes its parts and slots, and sets none of its colours (tokens.css does). scripts/page_test.js
// checks the drawing itself against the Python; this checks the element around it.
import { describe, expect, it } from "vitest";
import * as Theory from "../hearsight/webui/theory.js";
import "../hearsight/webui/exquis_view.js";

const defaults = () => ({ base: 48, bottom: 6, labels: "both", rotation: 0, auto: true, unisons: "focus", tonnetz: false, pads: "exquis" });
function make(options = {}) {
  const stored = {}, events = [];
  const store = { get: (k, d) => (k in stored ? stored[k] : d), set: (k, v) => { stored[k] = v; } };
  const view = document.createElement("exquis-view");
  Object.assign(view, { store, settings: defaults(), ...options });
  for (const type of ["settings-change", "pad0-move", "shape-change"]) view.addEventListener(type, (e) => events.push([type, e.detail]));
  document.body.append(view);
  const $ = (sel) => view.shadowRoot.querySelector(sel);
  return { view, stored, events, $ };
}
const settle = () => new Promise((r) => setTimeout(r, 0));
const C_MAJOR = { tonic: 0, scale: [0, 2, 4, 5, 7, 9, 11], altered: [], names: Theory.SHARPS, label: "C major" };

describe("<exquis-view>", () => {
  it("renders at once, the same pads as its drawing's padNotes", () => {
    const { view, $ } = make();
    view.draw();
    const titles = [...view.shadowRoot.querySelectorAll("path.pad title")].map((t) => t.textContent);
    expect(titles).toHaveLength(61);
    expect(titles).toEqual(view.padNotes().map((p) => Theory.noteName(p.note)));
    expect($("svg.exquis-pads").getAttribute("viewBox")).toMatch(/^0 0 \d+ \d+$/);
    for (const set of [{ pads: "tonnetz", base: 38, bottom: 6 }, { pads: "exquis", base: 40, bottom: 5 }]) {
      Object.assign(view.settings, set);
      view.draw();
      const again = [...view.shadowRoot.querySelectorAll("path.pad title")].map((t) => t.textContent);
      expect(again).toEqual(view.padNotes().map((p) => Theory.noteName(p.note)));
    }
    view.remove();
  });

  it("takes the key, the chord, the chord pointed at and the notes held", async () => {
    const { view, $, events } = make();
    events.length = 0;
    view.key = C_MAJOR;
    view.chord = { name: "C", root: 0, pcs: [0, 4, 7] };
    view.pointed = { name: "Am", root: 9, pcs: [9, 0, 4] };
    await settle();
    expect(events.filter(([t]) => t === "shape-change")).toHaveLength(1);   // one drawing for the three
    expect(view.shadowRoot.querySelectorAll("path.pad.tonic").length).toBeGreaterThan(0);
    expect(view.shadowRoot.querySelectorAll("path.ring.hover").length).toBeGreaterThan(0);   // the chord pointed at
    expect(view.shadowRoot.querySelectorAll("path.ring.faint").length).toBeGreaterThan(0);   // the chord playing under it
    expect($(".lg-tonic").textContent).toBe("tonic C");
    view.held = { levels: new Map([[60, 1]]), hands: new Map([[60, "L"]]), byHand: true };
    const fill = [...view.shadowRoot.querySelectorAll("path.fill")].find((f) => f.dataset.note === "60" && f.style.opacity === "1.00");
    expect(fill).toBeTruthy();
    expect(fill.style.fill).toBe("var(--left)");
    view.hands = true;
    expect($(".legend").classList.contains("hands-on")).toBe(true);
    view.reset();
    view.draw();
    expect(view.shadowRoot.querySelectorAll("path.pad.tonic")).toHaveLength(0);
    view.remove();
  });

  it("sends its events and keeps the settings under the live page's keys", () => {
    const { view, $, events, stored } = make();
    view.draw();
    events.length = 0;
    const rotation = $('[name="rotation"]');
    rotation.value = "90";
    rotation.onchange();
    expect(events.find(([t]) => t === "settings-change")[1]).toMatchObject({ place: false });
    expect(stored).toMatchObject({ base: 48, bottom: 6, labels: "both", rotation: 90, unisons: "focus", padLayout: "exquis", baseAuto: true });
    events.length = 0;
    $('[data-move="base"][data-by="12"]').click();   // an octave up: pad 0 moved by hand, following stopped
    expect(events.find(([t]) => t === "pad0-move")[1]).toEqual({ base: 60, by: "hand" });
    expect(view.settings.auto).toBe(false);
    events.length = 0;
    $('[data-move="follow"]').click();   // following again: the page places pad 0
    expect(events.find(([t]) => t === "settings-change")[1]).toMatchObject({ place: true });
    events.length = 0;
    view.setBase(43);
    expect(events.find(([t]) => t === "pad0-move")[1]).toEqual({ base: 43, by: "page" });
    expect(stored.base).toBe(43);
    events.length = 0;
    $('[data-move="tonnetz"]').click();
    expect(stored.tonnetz).toBe(true);
    expect(events.find(([t]) => t === "settings-change")[1]).toMatchObject({ place: false });
    // The keyboard's own layout: pad 0 on its note, by the keyboard; the user's settings back after
    events.length = 0;
    const notes = view.padNotes({ pads: "tonnetz", base: 38, bottom: 6 }).map((p) => p.note);
    view.followDevice(notes);
    expect(events.find(([t]) => t === "pad0-move")[1]).toEqual({ base: 38, by: "keyboard" });
    expect(view.settings.pads).toBe("tonnetz");
    expect($(".device-note").hidden).toBe(false);
    view.followDevice(null);
    expect(view.settings.pads).toBe("exquis");
    expect($(".device-note").hidden).toBe(true);
    view.remove();
  });

  it("without following the song, has no follow button or checkbox", () => {
    const { view, $ } = make({ follow: false });
    view.draw();
    expect($('[data-move="follow"]')).toBeNull();
    expect($('[name="base-auto"]')).toBeNull();
    view.remove();
  });

  it("has its parts and slots, and reads its colours from the page's tokens", async () => {
    const { view } = make();
    view.draw();
    const parts = [...view.shadowRoot.querySelectorAll("[part]")].map((e) => e.getAttribute("part"));
    expect(parts).toEqual(["title", "pads", "bar", "legend", "gear", "settings"]);
    const slots = [...view.shadowRoot.querySelectorAll("slot")].map((s) => s.name);
    expect(slots).toEqual(["caption", "bar", "below-bar", "settings"]);
    expect(view.padArea).toBe(view.shadowRoot.querySelector(".exquis-pads"));
    // its styles set no custom property (tokens.css sets them on the element), and the page's theme is not its business
    const own = customElements.get("exquis-view").styles.cssText;
    expect(own.match(/(^|[{;\s])--[a-z-]+\s*:/g)).toBeNull();
    document.documentElement.dataset.theme = "dark";
    await settle();
    expect(view.dataset.theme).toBeUndefined();
    delete document.documentElement.dataset.theme;
    view.remove();
  });
});
