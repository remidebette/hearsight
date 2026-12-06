// The phone bench (phone/bench.html): band mode's models in a phone's browser, timed.
//
// "Models": BTC and Beat This! on random inputs, on WebGPU and on WebAssembly, 20 runs after 3
// warm-ups. "Live run": band mode's live steps on a rendered song as fast as the phone goes: the
// front ends (phone/frontend.js) and both models at each step; the committed chords and beats are
// compared with the PC's (data/<song>.ref.json). The live budget is one step per 6,144 samples
// (279 ms).
//
// The page runs in two places. Served by phone/serve.py (localhost through adb reverse), results go
// to the PC by POST. Published as a claude.ai artifact, data/parts.json says how the files were
// packed: those over 15 MB in parts (`split`), and binary files named with a `suffix` (".wasm",
// the only raw-bytes type an artifact serves); ONNX Runtime's WebAssembly binary is one of them, as
// the artifact may only fetch its own files. The results go to the artifact's database (`runs`),
// which Claude reads back. An artifact is not cross-origin isolated: WebAssembly runs on 1 thread.
// ?auto=1 (served locally) presses "Run everything" on load.

import * as ort from "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/ort.webgpu.min.mjs";
import { LiveBand, loadFrontend } from "./frontend.js";

const $ = (id) => document.getElementById(id);
const report = { page: "bench", started: new Date().toISOString(), errors: [] };
const log = (s) => { $("log").textContent += s + "\n"; console.log(s); };
const status = (s) => { $("status").textContent = s; };
window.addEventListener("error", (e) => report.errors.push(String(e.message)));
window.addEventListener("unhandledrejection", (e) => report.errors.push(String(e.reason)));
const median = (a) => { const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]; };
const pct = (a, p) => { const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(s.length * p))]; };
const ms = (v) => v.toFixed(1);

let packing = { split: {}, suffix: "" };
let downloadedMB = 0;
const url = (file) => `data/${file}${file.endsWith(".json") ? "" : packing.suffix}`;
async function bytes(name) {
  const n = packing.split[name];
  const urls = n ? Array.from({ length: n }, (_, i) => url(`${name}.part${i}`)) : [url(name)];
  const chunks = [];
  for (const u of urls) {
    const r = await fetch(u);
    if (!r.ok) throw new Error(`${u}: HTTP ${r.status}`);
    chunks.push(new Uint8Array(await r.arrayBuffer()));
  }
  const out = new Uint8Array(chunks.reduce((n, c) => n + c.length, 0));
  let o = 0; for (const c of chunks) { out.set(c, o); o += c.length; }
  downloadedMB += out.length / 1e6;
  return out;
}

let ready = null;
function setup() {
  ready ??= (async () => {
    try { packing = { ...packing, ...await (await fetch("data/parts.json")).json() }; } catch { /* served as they are */ }
    ort.env.wasm.numThreads = crossOriginIsolated ? Math.min(4, navigator.hardwareConcurrency || 4) : 1;
    ort.env.wasm.proxy = false;
    if (packing.split["ort-wasm"]) ort.env.wasm.wasmBinary = await bytes("ort-wasm");
    report.device.wasmThreads = ort.env.wasm.numThreads;
    return loadFrontend("data", (u) => fetch(url(u.slice("data/".length))));
  })();
  return ready;
}

async function deviceInfo() {
  const info = { ua: navigator.userAgent, cores: navigator.hardwareConcurrency, memoryGB: navigator.deviceMemory ?? null,
                 isolated: crossOriginIsolated, ort: "1.22.0" };
  if (navigator.gpu) {
    try {
      const a = await navigator.gpu.requestAdapter();
      info.gpu = a ? { vendor: a.info?.vendor, architecture: a.info?.architecture, description: a.info?.description,
                       f16: a.features.has("shader-f16") } : "no adapter";
    } catch (e) { info.gpu = String(e); }
  } else info.gpu = "no WebGPU in this browser";
  report.device = info;
  const gpu = typeof info.gpu === "string" ? info.gpu : `${info.gpu.vendor || "?"} ${info.gpu.architecture || ""}`.trim();
  $("device").textContent = `${info.cores} CPU cores · ${info.memoryGB ?? "?"} GB · GPU: ${gpu} · ${info.isolated ? "threads available" : "1 WebAssembly thread"}`;
}

const sessions = {};
async function session(name, ep) {
  const key = `${name}/${ep}`;
  if (!sessions[key]) {
    status(`Loading ${name} for ${ep}…`);
    let t0 = performance.now();
    const b = await bytes(`${name}.onnx`);
    const loadMs = performance.now() - t0;
    t0 = performance.now();
    sessions[key] = await ort.InferenceSession.create(b, { executionProviders: [ep], graphOptimizationLevel: "all" });
    (report.load ??= {})[key] = { download_ms: loadMs, session_ms: performance.now() - t0, mb: b.length / 1e6 };
    log(`${key}: downloaded ${ms(loadMs)} ms, ready ${ms(performance.now() - t0)} ms (${(b.length / 1e6).toFixed(1)} MB)`);
  }
  return sessions[key];
}

function shapes(fe) {
  const m = fe.meta;
  return { btc: [1, m.btc_steps, m.cqt_bins], beat: [1, m.beat_frames, m.mel_bins] };
}

async function timeModel(name, ep, shape, input, n = 20) {
  const s = await session(name, ep);
  status(`Timing ${name} on ${ep}…`);
  const x = new ort.Tensor("float32", Float32Array.from({ length: shape.reduce((a, b) => a * b) }, () => Math.random() - 0.5), shape);
  const times = [];
  let t0 = performance.now();
  await s.run({ [input]: x });
  const first = performance.now() - t0;
  for (let i = 0; i < 2; i++) await s.run({ [input]: x });
  for (let i = 0; i < n; i++) { t0 = performance.now(); await s.run({ [input]: x }); times.push(performance.now() - t0); }
  return { first, median: median(times), p95: pct(times, 0.95) };
}

export async function benchModels() {
  const fe = await setup(), sh = shapes(fe);
  report.models ??= {};
  for (const ep of ["webgpu", "wasm"]) {
    for (const [name, input, shape] of [["btc_large", "feats", sh.btc], ["beat_this_final0", "spect", sh.beat]]) {
      try {
        const r = await timeModel(name, ep, shape, input);
        report.models[`${name}/${ep}`] = r;
        log(`${name} on ${ep}: first run ${ms(r.first)} ms, then median ${ms(r.median)} / p95 ${ms(r.p95)} ms`);
      } catch (e) { report.models[`${name}/${ep}`] = { error: String(e) }; log(`${name} on ${ep}: ${e}`); }
    }
  }
}

export async function liveRun(song, ep) {
  const fe = await setup(), m = fe.meta, sh = shapes(fe);
  const audio = new Float32Array((await bytes(`${song}.f32`)).buffer);
  const ref = JSON.parse(new TextDecoder().decode(await bytes(`${song}.ref.json`)));
  const btc = await session("btc_large", ep), beat = await session("beat_this_final0", ep);
  const live = new LiveBand(fe);
  const buf = new Float32Array(live.win + audio.length); buf.set(audio, live.win);
  const run = async (x, spect, t) => {
    let t0 = performance.now();
    const a = await btc.run({ feats: new ort.Tensor("float32", x, sh.btc) });
    t.btc = performance.now() - t0; t0 = performance.now();
    const b = await beat.run({ spect: new ort.Tensor("float32", spect, sh.beat) });
    t.beat = performance.now() - t0;
    return { logits: a.logits.data, beat: b.beat.data, down: b.downbeat.data };
  };
  const steps = [], n = Math.floor(audio.length / live.hopS);
  const wall = performance.now();
  for (let r = live.hopS, i = 1; r <= audio.length; r += live.hopS, i++) {
    if (i % 10 === 0) status(`Live run: ${song} on ${ep}, step ${i} of ${n}`);
    const t0 = performance.now();
    const t = await live.step(buf, r, run);
    t.total = performance.now() - t0;
    steps.push(t);
  }
  const part = (k) => ({ median: median(steps.map((s) => s[k])), p95: pct(steps.map((s) => s[k]), 0.95), max: Math.max(...steps.map((s) => s[k])) });
  const res = { song, ep, steps: steps.length, wall_s: (performance.now() - wall) / 1000, song_s: audio.length / m.sr,
                cqt: part("cqt"), ffts: part("ffts"), mel: part("mel"), btc: part("btc"), beat: part("beat"), total: part("total"),
                step_ms: steps.map((s) => Math.round(s.total)) };
  for (const kind of ["full_rate", "librosa"]) {
    const want = ref[kind].labels, keys = Object.keys(want);
    res[`chords_same_as_pc_${kind}`] = keys.filter((k) => live.labels[k] === want[k]).length / keys.length;
  }
  const bk = Object.keys(ref.full_rate.beat);
  res.beat_logit_diff = { median: median(bk.map((k) => Math.abs((live.beat[k] ?? 1e9) - ref.full_rate.beat[k]))),
                          max: Math.max(...bk.map((k) => Math.abs((live.beat[k] ?? 1e9) - ref.full_rate.beat[k]))) };
  res.beat_sign_same = bk.filter((k) => (live.beat[k] > 0) === (ref.full_rate.beat[k] > 0)).length / bk.length;
  res.labels = live.labels;
  (report.live ??= []).push(res);
  log(`live ${song} on ${ep}: ${steps.length} steps in ${res.wall_s.toFixed(1)} s for ${res.song_s.toFixed(1)} s of music`);
  log(`  a step: median ${ms(res.total.median)} / p95 ${ms(res.total.p95)} / max ${ms(res.total.max)} ms (budget 279 ms)`);
  log(`  parts (median): constant-Q ${ms(res.cqt.median)} ms (${res.ffts.median} FFTs), log-mel ${ms(res.mel.median)}, BTC ${ms(res.btc.median)}, Beat This! ${ms(res.beat.median)}`);
  log(`  chord frames as on the PC: ${(100 * res.chords_same_as_pc_full_rate).toFixed(1)}% (same features), ${(100 * res.chords_same_as_pc_librosa).toFixed(1)}% (librosa's); beat or not as on the PC: ${(100 * res.beat_sign_same).toFixed(1)}%`);
}

async function save(name) {
  report.finished = new Date().toISOString();
  report.downloaded_mb = downloadedMB;
  const db = window.claude?.use ? await window.claude.use("db").catch(() => null) : null;
  try {
    if (db) await db.collection("runs").add({ name, ...JSON.parse(JSON.stringify(report)) });
    else await fetch(`/results?name=${encodeURIComponent(name)}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(report) });
    log(`Results saved (${name}).`);
  } catch (e) { log(`Could not save the results: ${e.message ?? e}`); }
}

async function guarded(fn) {
  for (const b of document.querySelectorAll("button")) b.disabled = true;
  try { await fn(); } catch (e) { report.errors.push(String(e)); log(`Stopped: ${e}`); }
  status("Done."); for (const b of document.querySelectorAll("button")) b.disabled = false;
}

$("b-all").onclick = () => guarded(async () => {
  // Saved after each part: a tab Chrome restarts midway (it happens on a phone) loses one part only
  await benchModels();
  await save("all-models");
  for (const ep of ["webgpu", "wasm"]) for (const song of ["rock-C", "jazz-iiVI"]) {
    try { await liveRun(song, ep); } catch (e) { report.errors.push(`${song}/${ep}: ${e}`); log(`live ${song} on ${ep}: ${e}`); }
    await save(`all-live-${song}-${ep}`);
  }
});
$("b-models").onclick = () => guarded(async () => { await benchModels(); await save("models"); });
$("b-live").onclick = () => guarded(async () => {
  const song = $("song").value, ep = $("ep").value;
  await liveRun(song, ep); await save(`live-${song}-${ep}`);
});
await deviceInfo();
if (new URLSearchParams(location.search).get("auto")) $("b-all").click();  // ?auto=1: run everything at once
