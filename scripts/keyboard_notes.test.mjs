// "play from my keyboard" (hearsight/webui/exquis_link.js, link.hear): with a stand-in Web MIDI, the notes held on
// every input reach onNotes on each Note On and Note Off (a Note On at velocity 0 is a release), a keyboard plugged in
// later is heard too, nothing is heard once switched off, the switch is kept, and a page that takes no notes has no
// such switch (state().hear.reachable).
import { afterEach, describe, expect, test, vi } from "vitest";
import { ExquisLink } from "../hearsight/webui/exquis_link.js";

// A MIDI input: its listeners, and play(bytes) to send them a message
function input(name) {
  const heard = [];
  return { name, state: "connected", type: "input", addEventListener: (t, f) => { if (t === "midimessage") heard.push(f); },
           play: (data) => heard.forEach((f) => f({ data: Uint8Array.from(data) })) };
}
function midi(inputs) {
  const changes = [];
  const access = { inputs: new Map(inputs.map((i) => [i.name, i])), outputs: new Map(), onstatechange: null,
                   addEventListener: (t, f) => { if (t === "statechange") changes.push(f); },
                   plug(i) { this.inputs.set(i.name, i); changes.forEach((f) => f({ port: i })); } };
  const asks = [];
  vi.stubGlobal("navigator", { requestMIDIAccess: async (o) => { asks.push(o); return access; } });
  return { access, asks };
}
const memory = () => { const kept = {}; return { kept, get: (k, d) => (k in kept ? kept[k] : d), set: (k, v) => { kept[k] = v; } }; };
const tick = () => new Promise((r) => setTimeout(r, 0));

afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

describe("the notes played on a keyboard", () => {
  test("held notes, releases, a keyboard plugged in later, off", async () => {
    vi.useFakeTimers({ toFake: ["setInterval"] });
    const a = input("Exquis"), { access, asks } = midi([a]);
    const got = [], store = memory();
    const link = ExquisLink({ store, onNotes: (notes, struck) => got.push([notes, struck]) });
    await tick();
    expect(link.state().hear).toMatchObject({ on: false, reachable: true });
    await link.hear(true);
    expect(asks).toEqual([{ sysex: false }]);
    expect(store.kept.keyboardNotes).toBe(true);
    expect(link.state().hear).toMatchObject({ on: true, ready: true });
    a.play([0x90, 64, 100]);
    a.play([0x91, 60, 90]);         // another channel: still a note
    a.play([0x90, 64, 0]);          // velocity 0: a release
    a.play([0xB0, 64, 127]);        // a controller: nothing
    const b = input("Piano");
    access.plug(b);
    b.play([0x90, 67, 80]);
    a.play([0x80, 60, 0]);
    expect(got).toEqual([[[64], 64], [[60, 64], 60], [[60], null], [[60, 67], 67], [[67], null]]);
    await link.hear(false);
    expect(got.at(-1)).toEqual([[], null]);
    a.play([0x90, 62, 100]);
    expect(got.length).toBe(6);
    expect(store.kept.keyboardNotes).toBe(false);
  });
  test("a page that takes no notes has no switch", async () => {
    vi.useFakeTimers({ toFake: ["setInterval"] });
    midi([input("Exquis")]);
    const link = ExquisLink({ store: memory() });
    await tick();
    expect(link.state().hear.reachable).toBe(false);
  });
});
