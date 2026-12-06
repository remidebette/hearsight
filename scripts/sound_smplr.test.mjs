// The notes' player's smplr trial (hearsight/webui/sound.js, engine "smplr"), in Node with stand-ins for Web Audio, the
// Cache API and fetch: the local copy of smplr (vendor/smplr.min.js) loads the soundfont file the page names (Fluid R3
// GM here, never smplr's own default kit) under our cache's name, decodes it on the page's context, and plays each note
// at the time ours would (now plus `ahead`, at once on the live page) through our chain, at the level asked (its
// velocity), released over our fade; our own engine stays the default and never loads smplr.
import { describe, expect, test, beforeEach } from "vitest";
import { SoundPlayer } from "../hearsight/webui/sound.js";

const FLUID = SoundPlayer.SOUNDFONTS.fluid + "electric_piano_1-mp3.js";
// A soundfont file with C4 and E4, each mp3 made-up bytes naming it
const FONT = 'MIDI.Soundfont.electric_piano_1 = {\n"C4": "data:audio/mp3;base64,' + btoa("C4") + '",\n"E4": "data:audio/mp3;base64,'
  + btoa("E4") + '",\n}\n';

// Web Audio stand-ins that record what is made: every node, its connections, its parameters' events, its start and stop
function world() {
  const log = { fetched: [], cacheNames: [], matched: [], decoded: [], contexts: [], wall: [] };
  class Param {
    constructor(v) { this.value = v; this.events = []; }
    setValueAtTime(v, t) { this.events.push(["set", v, t]); return this; }
    linearRampToValueAtTime(v, t) { this.events.push(["lin", v, t]); return this; }
    exponentialRampToValueAtTime(v, t) { this.events.push(["exp", v, t]); return this; }
    setTargetAtTime(v, t, c) { this.events.push(["target", v, t, c]); return this; }
    cancelScheduledValues(t) { this.events.push(["cancel", t]); return this; }
    cancelAndHoldAtTime(t) { this.events.push(["hold", t]); return this; }
  }
  class Ctx {
    constructor() { this.currentTime = 10; this.state = "suspended"; this.nodes = []; this.destination = { kind: "destination" }; this.sampleRate = 48000; log.contexts.push(this); }
    resume() { this.state = "running"; return Promise.resolve(); }
    node(kind, params) {
      const n = { kind, to: [], connect(x) { this.to.push(x.input || x); return x; },
        disconnect(x) { this.to = x === undefined ? [] : this.to.filter((t) => t !== (x.input || x)); } };
      for (const [k, v] of Object.entries(params)) n[k] = new Param(v);
      this.nodes.push(n);
      return n;
    }
    createGain() { return this.node("gain", { gain: 1 }); }
    createStereoPanner() { return this.node("panner", { pan: 0 }); }
    createDynamicsCompressor() { return this.node("compressor", { threshold: -24, knee: 30, ratio: 12, attack: 0.003, release: 0.25 }); }
    createOscillator() { const n = this.node("oscillator", { frequency: 440 }); n.start = (t) => { n.started = t; }; n.stop = (t) => { n.stopped = t; }; return n; }
    createBufferSource() {
      const n = this.node("source", { detune: 0, playbackRate: 1 });
      n.start = (t) => { n.started = t; log.wall.push(performance.now()); };
      n.stop = (t) => { n.stopped = t; };
      return n;
    }
    decodeAudioData(bytes) {
      const name = Buffer.from(bytes).toString("latin1");
      log.decoded.push(name);
      return Promise.resolve({ name, duration: 2, numberOfChannels: 1, length: 96000, sampleRate: 48000 });
    }
  }
  const kept = new Map();
  const caches = { open: async (name) => {
    log.cacheNames.push(name);
    return { match: async (req) => { const url = req.url || req; log.matched.push(url); return kept.has(url) ? new Response(kept.get(url)) : undefined; },
             put: async (req, r) => { kept.set(req.url || req, await r.text()); } };
  } };
  const fetch = async (req) => {
    const url = req.url || req;
    log.fetched.push(url);
    return url === FLUID ? new Response(FONT) : new Response("", { status: 404 });
  };
  return { log, window: { AudioContext: Ctx, caches }, caches, fetch, kept };
}
function enter(w) {   // the world's window, Cache API and fetch as the globals smplr and the player read
  Object.assign(globalThis, { window: w.window, caches: w.caches, fetch: w.fetch });
}
const settle = async (n = 20) => { for (let i = 0; i < n; i++) await new Promise((r) => setImmediate(r)); };

describe("the smplr trial behind the player", () => {
  let w;
  beforeEach(() => { w = world(); enter(w); });

  test("our own engine by default: the soundfont read and decoded as before, no context made to load", async () => {
    const p = SoundPlayer({});
    const s = p.instrument(FLUID, "electric piano");
    await s.ready;
    expect(s.state).toBe("ready");
    expect(s.sf).toBe(null);
    expect(w.log.contexts.length).toBe(0);   // ours decodes on an offline context, or once start() made the page's
  });

  test("smplr loads the page's soundfont file (Fluid R3 GM), under our cache's name, every note decoded at once", async () => {
    const p = SoundPlayer({ engine: "smplr" });
    const s = p.instrument(FLUID, "electric piano");
    expect(s.state).toBe("loading");
    expect(p.play(s, 60, 1, { sample: 0.5, synth: 0.1 })).toBe("silent");
    await s.ready;
    expect(s.state).toBe("ready");
    expect(w.log.fetched).toEqual([FLUID]);
    expect(w.log.fetched.some((u) => u.includes("MusyngKite"))).toBe(false);
    expect(new Set(w.log.cacheNames)).toEqual(new Set([SoundPlayer.CACHE]));
    expect(w.log.decoded.sort()).toEqual(["C4", "E4"]);
    expect(p.has(s, [60, 64])).toBe(true);
    expect(await p.load(s, [60])).toBe(true);
    // a second player of the same page finds the file kept, not fetched again
    const q = SoundPlayer({ engine: "smplr" }), again = q.instrument(FLUID, "electric piano");
    await again.ready;
    expect(again.state).toBe("ready");
    expect(w.log.fetched).toEqual([FLUID]);
  });

  test("a note starts when ours would, at its level, into our chain, released over our fade", async () => {
    const p = SoundPlayer({ engine: "smplr", ahead: 0.02, fade: 0.25 });
    const s = p.instrument(FLUID, "electric piano");
    await s.ready;
    const ctx = w.log.contexts[0], chain = ctx.nodes[0];   // the compressor: our chain's input
    expect(p.start()).toBe(true);
    const at = ctx.nodes.length, asked = performance.now();
    expect(p.play(s, 60, 1, { sample: 0.75, synth: 0.2 })).toBe("sample");
    const made = ctx.nodes.slice(at), src = made.find((n) => n.kind === "source");
    expect(w.log.wall.length).toBe(1);
    expect(w.log.wall[0] - asked).toBeLessThan(50);   // started within the call, not on a later tick of its scheduler
    expect(src.started).toBeCloseTo(10.02, 9);         // the context's time now plus `ahead`, as ours
    // its gain on the way to our chain (the note's velocity², / 127², smplr's extra gain 2, its channel at 1) = the level asked
    const path = (n) => (n === chain ? [] : n.to.length ? [n, ...path(n.to[0])] : null);
    const way = path(src);
    expect(way).not.toBe(null);   // into our chain: the instrument's own nodes end in our compressor
    expect(way.filter((n) => n.kind === "gain").reduce((g, n) => g * n.gain.value, 1)).toBeCloseTo(0.75, 6);
    // released at the note's end over the fade, then stopped
    const gains = made.filter((n) => n.kind === "gain");
    expect(gains[1].gain.events).toEqual([["cancel", 11.02], ["set", 1, 11.02], ["lin", 0, 11.27]]);
    expect(src.stopped).toBeCloseTo(11.27, 9);
    // the synth and the MIDI output stay ours
    expect(p.play(null, 60, 1, { sample: 0, synth: 0.2 })).toBe("synth");
  });

  test("on the live page (ahead 0) a note starts at the context's time now", async () => {
    const p = SoundPlayer({ engine: "smplr", ahead: 0 });
    const s = p.instrument(FLUID, "piano");
    await s.ready;
    p.start();
    const ctx = w.log.contexts[0], at = ctx.nodes.length;
    p.play(s, 64, 0.5, { sample: 0.25, synth: 0.1 });
    expect(ctx.nodes.slice(at).find((n) => n.kind === "source").started).toBe(10);
  });

  test("stop() stops smplr's notes too", async () => {
    const p = SoundPlayer({ engine: "smplr", ahead: 0, fade: 0.25 });
    const s = p.instrument(FLUID, "electric piano");
    await s.ready;
    p.start();
    const ctx = w.log.contexts[0], at = ctx.nodes.length;
    p.play(s, 60, 4, { sample: 0.5, synth: 0.1 });
    const src = ctx.nodes.slice(at).find((n) => n.kind === "source");
    expect(src.stopped).toBeCloseTo(14.25, 9);   // its own end, 4 s on
    ctx.currentTime = 11;
    p.stop();
    expect(src.stopped).toBeLessThan(12);          // brought forward: released now over its fade
  });

  test("a file it cannot load: failed, and the synth plays", async () => {
    const p = SoundPlayer({ engine: "smplr" });
    const s = p.instrument(SoundPlayer.SOUNDFONTS.fluid + "nothing-mp3.js", "nothing");
    await s.ready;
    await settle();
    expect(s.state).toBe("failed");
    p.start();
    expect(p.play(s, 60, 1, { sample: 0.5, synth: 0.1 })).toBe("synth");
  });
});
