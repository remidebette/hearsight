// The page's front ends (phone/frontend.js) against Python's, on one window of each song
// (data/phone/<song>.check.f32, written by phone/export.py), and their time in Node.
//
// Usage: node phone/frontend_test.mjs [DATA_DIR] [SONG...]   (DATA_DIR default: data/phone)

import { readFileSync } from "node:fs";
import { BTCFeatures, MelFeatures, RealFFT, loadFrontend } from "./frontend.js";

const dir = process.argv[2] ?? "data/phone";
const songs = process.argv.length > 3 ? process.argv.slice(3) : ["rock-C", "jazz-iiVI"];
const readF32 = (p) => { const b = readFileSync(p); return new Float32Array(b.buffer, b.byteOffset, b.length / 4); };
const fetcher = async (url) => {
  const b = readFileSync(url);
  return { json: async () => JSON.parse(b.toString()), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) };
};

function stats(a, b) {
  const d = Array.from(a, (v, i) => Math.abs(v - b[i])).sort((x, y) => x - y);
  return `median ${d[d.length >> 1].toExponential(1)}, p99 ${d[Math.floor(d.length * 0.99)].toExponential(1)}, max ${d[d.length - 1].toExponential(1)}`;
}

// The FFT against a plain DFT
{
  const n = 64, fft = new RealFFT(n), x = Float64Array.from({ length: n }, () => Math.random() - 0.5);
  const re = new Float64Array(n / 2 + 1), im = new Float64Array(n / 2 + 1);
  fft.forward(x, re, im);
  let err = 0;
  for (let k = 0; k <= n / 2; k++) {
    let r = 0, i = 0;
    for (let t = 0; t < n; t++) { r += x[t] * Math.cos(-2 * Math.PI * k * t / n); i += x[t] * Math.sin(-2 * Math.PI * k * t / n); }
    err = Math.max(err, Math.abs(r - re[k]), Math.abs(i - im[k]));
  }
  console.log(`FFT vs DFT (64 points): max |diff| ${err.toExponential(1)}`);
  if (err > 1e-9) process.exitCode = 1;
}

const fe = await loadFrontend(dir, fetcher);
const m = fe.meta, win = m.btc_steps * m.cqt_hop, nb = m.btc_steps * m.cqt_bins;
for (const song of songs) {
  const audio = readF32(`${dir}/${song}.f32`), check = readF32(`${dir}/${song}.check.f32`);
  const start = Math.floor(audio.length / 2) - Math.floor(win / 2), w = audio.subarray(start, start + win);
  const btc = new BTCFeatures(fe), mel = new MelFeatures(fe);
  let t0 = performance.now();
  const { x } = btc.features(w);
  const cqtMs = performance.now() - t0;
  t0 = performance.now();
  const spect = mel.features(w.subarray(win - Math.floor(500 / m.beat_fps * m.sr)));
  const melMs = performance.now() - t0;
  const librosa = check.subarray(0, nb), numpy = check.subarray(nb, 2 * nb), torch = check.subarray(2 * nb);
  console.log(`${song}: BTC features vs numpy (same method): ${stats(x, numpy)}`);
  console.log(`${song}: BTC features vs librosa: ${stats(x, librosa)}`);
  console.log(`${song}: Beat This! log-mel vs torchaudio: ${stats(spect, torch)} (${spect.length / 128} frames)`);
  console.log(`${song}: Node time, all 108 constant-Q frames ${cqtMs.toFixed(0)} ms, log-mel ${melMs.toFixed(0)} ms`);
  const worst = (a, b) => a.reduce((w, v, i) => Math.max(w, Math.abs(v - b[i])), 0);
  if (worst(x, numpy) > 1e-3 || worst(spect, torch) > 1e-3) process.exitCode = 1;
}
