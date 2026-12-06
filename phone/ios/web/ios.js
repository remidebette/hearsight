// The iPhone's browser, checked and timed (phone/ios/web/index.html).
//
// Checks: what the phone's browser gives Transcriptor. WebGPU and its limits; Web MIDI (the Exquis); the
// microphone, the only audio a phone gives a page (no other app's sound); the secure context that WebGPU and
// the microphone need; threads for WebAssembly, which need cross-origin isolation.
// Timing: the three models of one live window each, as phone/ios/mac_bench.py times them on the Mac, with its
// inputs and outputs (`--write-ref`): keys mode's piano model (the note half, 2 s), BTC (chords) and Beat This!
// (beats, 10 s), each on WebGPU and on WebAssembly: the session's creation, the first run, 3 warm-ups, then 20
// runs, and the largest difference from the Mac's outputs. Band mode's live steps (front ends included) are the
// Pixel session's bench page's.
//
// The page runs in two places, as the Pixel's does. Published as a claude.ai artifact: https, results to the
// artifact's database (`runs`); not cross-origin isolated (one WebAssembly thread), and an artifact gets no
// microphone. Served from the Mac by phone/ios/serve.py over the Wi-Fi: http, or https with a self-signed
// certificate, cross-origin isolated; results go to the Mac by POST.

import * as ort from "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/ort.webgpu.min.mjs";

const $ = (id) => document.getElementById(id);
const report = { page: "ios", origin: location.origin, started: new Date().toISOString(), ort: "1.22.0", errors: [] };
const log = (s) => { $("log").textContent += s + "\n"; console.log(s); };
const status = (s) => { $("status").textContent = s; };
addEventListener("error", (e) => report.errors.push(String(e.message)));
addEventListener("unhandledrejection", (e) => report.errors.push(String(e.reason)));
const sorted = (a) => [...a].sort((x, y) => x - y);
const median = (a) => sorted(a)[a.length >> 1];
const pct = (a, p) => { const s = sorted(a); return s[Math.min(s.length - 1, Math.floor(s.length * p))]; };
const ms = (v) => v.toFixed(1);
const FILES = { piano: "piano_notes.onnx", btc: "btc_large.onnx", beat: "beat_this_final0.onnx" };
const BUDGET = { piano: "100 ms (hop 0.1 s)", btc: "93 ms at hop 1, 279 ms at hop 3, with Beat This! and the front ends",
                 beat: "93 ms at hop 1, 279 ms at hop 3, with BTC and the front ends" };

// Artifacts serve raw bytes only as .wasm and files up to 15 MB: data/parts.json says how they were packed.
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
const floats = async (name) => new Float32Array((await bytes(name)).buffer);

let ready = null;
function setup() {
  ready ??= (async () => {
    try { packing = { ...packing, ...await (await fetch("data/parts.json")).json() }; } catch { /* served as they are */ }
    ort.env.wasm.numThreads = crossOriginIsolated ? Math.min(4, navigator.hardwareConcurrency || 4) : 1;
    ort.env.wasm.proxy = false;
    if (packing.split["ort-wasm"]) ort.env.wasm.wasmBinary = await bytes("ort-wasm");
    (report.checks ??= {}).wasmThreads = ort.env.wasm.numThreads;
    return (await fetch("data/manifest.json")).json();
  })();
  return ready;
}

// WebAssembly SIMD (ONNX Runtime Web needs it): a module with one v128 instruction validates or not.
const SIMD_PROBE = new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0, 1, 5, 1, 96, 0, 1, 123, 3, 2, 1, 0, 10, 10, 1, 8, 0, 65, 0, 253, 15, 253, 98, 11]);

async function checks() {
  const ua = navigator.userAgent, os = ua.match(/OS (\d+)_(\d+)(?:_(\d+))? like Mac OS X/);
  const c = { ua, os: os ? os.slice(1).filter(Boolean).join(".") : null, safari: ua.match(/Version\/([\d.]+)/)?.[1] ?? null,
              secure: isSecureContext, isolated: crossOriginIsolated, cores: navigator.hardwareConcurrency,
              memoryGB: navigator.deviceMemory ?? null, webMIDI: typeof navigator.requestMIDIAccess === "function",
              microphone: typeof navigator.mediaDevices?.getUserMedia === "function",
              audioWorklet: typeof AudioWorkletNode === "function", sharedMemory: typeof SharedArrayBuffer === "function",
              wasmSimd: WebAssembly.validate(SIMD_PROBE) };
  if (navigator.gpu) {
    try {
      const a = await navigator.gpu.requestAdapter();
      c.webgpu = a ? { vendor: a.info?.vendor, architecture: a.info?.architecture, f16: a.features.has("shader-f16"),
                       maxBufferMB: Math.round(a.limits.maxBufferSize / 2 ** 20),
                       maxStorageMB: Math.round(a.limits.maxStorageBufferBindingSize / 2 ** 20) }
                   : "no adapter";
    } catch (e) { c.webgpu = String(e); }
  } else c.webgpu = "absent";
  report.checks = c;
  const yes = (v) => (v ? "yes" : "no");
  const gpu = typeof c.webgpu === "string" ? c.webgpu
    : `${c.webgpu.vendor || "?"} ${c.webgpu.architecture || ""}, buffers up to ${c.webgpu.maxBufferMB} MB${c.webgpu.f16 ? ", f16" : ""}`;
  const rows = [["System", c.os ? `iOS ${c.os}${c.safari ? `, Safari ${c.safari}` : ""}` : ua.slice(0, 80)],
                ["Secure context", yes(c.secure)], ["WebGPU", gpu], ["Web MIDI", yes(c.webMIDI)],
                ["Microphone API", yes(c.microphone)], ["Audio worklets", yes(c.audioWorklet)],
                ["WebAssembly", `SIMD ${yes(c.wasmSimd)}, threads ${yes(c.isolated && c.sharedMemory)}`],
                ["CPU cores", String(c.cores)]];
  $("checks").replaceChildren(...rows.flatMap(([k, v]) => {
    const dt = document.createElement("dt"), dd = document.createElement("dd");
    dt.textContent = k; dd.textContent = v; return [dt, dd];
  }));
}

async function timeModel(name, ep, man) {
  const m = man[name];
  status(`Loading ${name} for ${ep}…`);
  let t0 = performance.now();
  const model = await bytes(FILES[name]);
  const downloadMs = performance.now() - t0;
  t0 = performance.now();
  const s = await ort.InferenceSession.create(model, { executionProviders: [ep], graphOptimizationLevel: "all" });
  const createMs = performance.now() - t0;
  try {
    const x = new ort.Tensor("float32", await floats(`${name}.in.f32`), m.shape);
    const feed = { [m.input]: x };
    status(`Timing ${name} on ${ep}…`);
    t0 = performance.now();
    const out = await s.run(feed);
    const first = performance.now() - t0;
    for (let i = 0; i < 3; i++) await s.run(feed);
    const times = [];
    for (let i = 0; i < 20; i++) { t0 = performance.now(); await s.run(feed); times.push(performance.now() - t0); }
    let diff = 0;
    for (const o of m.outputs) {
      const want = await floats(`${name}.${o.name}.f32`), got = out[o.name].data;
      for (let i = 0; i < want.length; i++) diff = Math.max(diff, Math.abs(got[i] - want[i]));
    }
    return { download_ms: downloadMs, create_ms: createMs, mb: model.length / 1e6, first_ms: first,
             median_ms: median(times), p95_ms: pct(times, 0.95), max_diff: diff };
  } finally { await s.release(); }
}

async function runModels() {
  const man = await setup();
  report.models ??= {};
  for (const name of ["piano", "btc", "beat"]) {
    for (const ep of ["webgpu", "wasm"]) {
      try {
        const r = await timeModel(name, ep, man);
        report.models[`${name}/${ep}`] = r;
        log(`${name} on ${ep}: ready in ${ms(r.create_ms)} ms (${r.mb.toFixed(1)} MB), first run ${ms(r.first_ms)} ms, ` +
            `then median ${ms(r.median_ms)} / p95 ${ms(r.p95_ms)} ms; outputs within ${r.max_diff.toExponential(1)} of the Mac's`);
      } catch (e) { report.models[`${name}/${ep}`] = { error: String(e) }; log(`${name} on ${ep}: ${e}`); }
    }
    log(`  ${name}'s budget: ${BUDGET[name]}`);
  }
}

// The piano without pauses for 30 s, as the live engine runs it: does the phone slow down when it warms up?
async function sustained(ep) {
  const man = await setup(), m = man.piano;
  const s = await ort.InferenceSession.create(await bytes(FILES.piano), { executionProviders: [ep], graphOptimizationLevel: "all" });
  try {
    const feed = { [m.input]: new ort.Tensor("float32", await floats("piano.in.f32"), m.shape) };
    const times = [], end = performance.now() + 30000;
    while (performance.now() < end) {
      const t0 = performance.now(); await s.run(feed); times.push(performance.now() - t0);
      status(`Piano on ${ep} without pauses: run ${times.length}`);
    }
    const late = times.slice(times.length >> 1);
    const r = { ep, runs: times.length, first_half_median_ms: median(times.slice(0, times.length >> 1)),
                last_half_median_ms: median(late), last_half_p95_ms: pct(late, 0.95) };
    (report.sustained ??= []).push(r);
    log(`piano on ${ep} for 30 s: ${r.runs} runs; median ${ms(r.first_half_median_ms)} ms in the first half, ` +
        `${ms(r.last_half_median_ms)} / p95 ${ms(r.last_half_p95_ms)} ms in the second (budget 100 ms)`);
  } finally { await s.release(); }
}

// The microphone: allowed or not here, its settings, and 2 s of its level (to see that sound comes in).
async function microphone() {
  if (typeof navigator.mediaDevices?.getUserMedia !== "function") {
    report.mic = { error: "no getUserMedia", secure: isSecureContext };
    log(`Microphone: this page has no getUserMedia${isSecureContext ? "" : " (not a secure context)"}`);
    return;
  }
  const ctx = new AudioContext();  // made before the first await, inside the tap, so iOS lets it play
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } });
    await ctx.resume();
    const track = stream.getAudioTracks()[0], an = ctx.createAnalyser();
    an.fftSize = 2048; ctx.createMediaStreamSource(stream).connect(an);
    const buf = new Float32Array(an.fftSize); let peak = 0;
    for (const end = performance.now() + 2000; performance.now() < end;) {
      await new Promise((r) => setTimeout(r, 50));
      an.getFloatTimeDomainData(buf); for (const v of buf) peak = Math.max(peak, Math.abs(v));
    }
    report.mic = { label: track.label, settings: track.getSettings(), context_rate: ctx.sampleRate, base_latency: ctx.baseLatency, peak };
    log(`Microphone: allowed; "${track.label}" at ${ctx.sampleRate} Hz, settings ${JSON.stringify(track.getSettings())}, peak over 2 s ${peak.toFixed(3)}`);
    for (const t of stream.getTracks()) t.stop();
  } catch (e) { report.mic = { error: String(e) }; log(`Microphone: ${e}`); }
  finally { ctx.close(); }
}

async function midi() {
  if (typeof navigator.requestMIDIAccess !== "function") { report.midi = { error: "no requestMIDIAccess" }; log("Web MIDI: absent in this browser"); return; }
  try {
    const access = await navigator.requestMIDIAccess();
    report.midi = { inputs: [...access.inputs.values()].map((p) => p.name), outputs: [...access.outputs.values()].map((p) => p.name) };
    log(`Web MIDI: inputs ${report.midi.inputs.join(", ") || "none"}; outputs ${report.midi.outputs.join(", ") || "none"}`);
  } catch (e) { report.midi = { error: String(e) }; log(`Web MIDI: ${e}`); }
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

async function guarded(name, fn) {
  for (const b of document.querySelectorAll("button")) b.disabled = true;
  try { await fn(); } catch (e) { report.errors.push(String(e)); log(`Stopped: ${e}`); }
  await save(name);
  status("Done."); for (const b of document.querySelectorAll("button")) b.disabled = false;
}

$("b-models").onclick = () => guarded("models", runModels);
$("b-sustain").onclick = () => guarded(`sustained-${$("ep").value}`, () => sustained($("ep").value));
$("b-mic").onclick = () => guarded("mic", microphone);
$("b-midi").onclick = () => guarded("midi", midi);
await checks();
if (location.hash === "#run") $("b-models").click();  // opened from the Mac (`devicectl ... --payload-url <page>#run`)
