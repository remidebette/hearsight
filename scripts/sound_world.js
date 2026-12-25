/* Stand-ins for the browser around the notes' player (hearsight/webui/sound.js), for the tests that run it in Node:
scripts/page_test.js (the player and the live page's use of it) and scripts/guide_page_test.py (the guides' Sound
menu on it, docs/guide_sound.js).

  soundWorld({site, beside, noCache, noAudio}): a world of stand-ins. Web Audio: a context whose clock stands
      at 10 s, which records the nodes it makes and every value set on their parameters; an offline context whose
      decoding gives a buffer named by the note's bytes, and fails on the bytes "bad". The Cache API: one store per
      world, so that a second player finds what the first kept (none with noCache). fetch: the files of `site`
      ({url: text}), else 404. A document whose script elements load, a moment later, the cut files of `beside`
      ({src: [name, notes]}, setting GUIDE_SOUNDS[name]), else fail. `log`: what was fetched, kept, asked for as a
      script, decoded; the contexts made.
  soundIn(code, world): sound.js's SoundPlayer, loaded afresh in a world (its window, document, caches and fetch): the
      module's text run as a function of those (its `export` words taken out; it imports nothing).
  made(ctx, from): what a context made since node `from`: each node's kind, start and stop, wave, buffer, and its
      parameters' values, or their events as they are now.
  settle(n): n turns of the event loop.

No browser, no audio, no network. */
"use strict";

function soundWorld({ site = {}, beside = {}, noCache = false, noAudio = false } = {}) {
  const log = { fetched: [], put: [], scripts: [], cacheNames: [], decoded: [], contexts: [] };
  class Param {
    constructor(v) { this.value = v; this.events = []; }
    setValueAtTime(v, t) { this.events.push(["set", v, t]); }
    linearRampToValueAtTime(v, t) { this.events.push(["lin", v, t]); }
    exponentialRampToValueAtTime(v, t) { this.events.push(["exp", v, t]); }
    setTargetAtTime(v, t, c) { this.events.push(["target", v, t, c]); }
    cancelScheduledValues(t) { this.events.push(["cancel", t]); }
    cancelAndHoldAtTime(t) { this.events.push(["hold", t]); }
  }
  class Ctx {
    constructor() { this.currentTime = 10; this.state = "suspended"; this.nodes = []; this.destination = { kind: "destination" }; log.contexts.push(this); }
    resume() { this.state = "running"; }
    node(kind, params) {
      const n = { kind, to: [], connect(x) { this.to.push(x); return x; } };
      for (const [k, v] of Object.entries(params)) n[k] = new Param(v);
      this.nodes.push(n);
      return n;
    }
    createGain() { return this.node("gain", { gain: 1 }); }
    createDynamicsCompressor() { return this.node("compressor", { threshold: -24, knee: 30, ratio: 12, attack: 0.003, release: 0.25 }); }
    createWaveShaper() { return this.node("shaper", {}); }
    createBiquadFilter() { return this.node("filter", { frequency: 350 }); }
    createOscillator() { const n = this.node("oscillator", { frequency: 440 }); n.start = (t) => { n.started = t; }; n.stop = (t) => { n.stopped = t; }; return n; }
    createBufferSource() { const n = this.node("source", { playbackRate: 1 }); n.start = (t) => { n.started = t; }; n.stop = (t) => { n.stopped = t; }; return n; }
  }
  class Off {
    decodeAudioData(bytes, ok, fail) {
      const text = Buffer.from(bytes).toString("latin1");
      log.decoded.push(text);
      if (text === "bad") { fail(new Error("not audio")); return Promise.reject(new Error("not audio")); }
      const b = { name: text };
      ok(b);
      return Promise.resolve(b);
    }
  }
  const kept = new Map();
  const caches = noCache ? undefined : { open: async (name) => {
    log.cacheNames.push(name);
    return { match: async (url) => (kept.has(url) ? { text: async () => kept.get(url) } : undefined),
             put: async (url, r) => { log.put.push(url); kept.set(url, await r.text()); } };
  } };
  const fetch = async (url) => {
    log.fetched.push(url);
    if (!(url in site)) return { ok: false, status: 404 };
    const r = { ok: true, status: 200, text: async () => site[url], clone: () => r };
    return r;
  };
  const window = noAudio ? {} : { AudioContext: Ctx, OfflineAudioContext: Off };
  const world = { log, window, caches, fetch };
  world.document = { head: { appendChild(s) {
    log.scripts.push(s.src);
    setImmediate(() => {
      const cut = beside[s.src];
      if (cut) { window.GUIDE_SOUNDS = window.GUIDE_SOUNDS || {}; window.GUIDE_SOUNDS[cut[0]] = cut[1]; s.onload(); }
      else s.onerror();
    });
  } }, createElement: (tag) => ({ tag, remove() {} }) };
  return world;
}
function soundIn(code, w) {
  const body = "\"use strict\";\n" + code.js.replace(/^export /gm, "") + "\nreturn SoundPlayer;";
  return new Function("window", "document", "caches", "fetch", body)(w.window, w.document, w.caches, w.fetch);
}
function made(ctx, from = 0) {
  return ctx.nodes.slice(from).map((n) => {
    const o = { kind: n.kind };
    if (n.started !== undefined) o.start = n.started;
    if (n.stopped !== undefined) o.stop = n.stopped;
    if (n.type) o.type = n.type;
    if (n.buffer) o.buffer = n.buffer.name;
    if (n.playbackRate && n.playbackRate.value !== 1) o.rate = n.playbackRate.value;   // a sample played at another pitch
    for (const k of ["gain", "frequency", "threshold", "knee", "ratio", "attack", "release"]) {
      if (n[k]) o[k] = n[k].events.length ? n[k].events.slice() : n[k].value;   // as they are now
    }
    return o;
  });
}
const settle = async (n = 6) => { for (let i = 0; i < n; i++) await new Promise((r) => setImmediate(r)); };

module.exports = { soundWorld, soundIn, made, settle };
