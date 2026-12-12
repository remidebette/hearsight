// The app's icons (the site as an installable app: scripts/build_guides.mjs, writeApp), drawn here as PNG files, so
// that the repository holds no picture: a piece of the Tonnetz on the game's dark ground, a major triangle (amber,
// pointing up) beside a minor one (blue, pointing down) sharing a side, their four notes as rings. Each pixel is the
// mean of 4 × 4 samples (smooth edges); the PNG is written with node:zlib alone.
//
// Usage: import { iconPng, ICONS } from "./app_icons.mjs"; ICONS lists [file, size, pad] (pad: the share of the size
// kept empty round the drawing, wider for the maskable icon, which a phone may cut to a circle).
import { deflateSync } from "node:zlib";

export const ICONS = [["icon-192.png", 192, 0.06], ["icon-512.png", 512, 0.06], ["maskable-512.png", 512, 0.16],
  ["apple-touch-icon.png", 180, 0.08]];
const BG = [14, 15, 19], MAJOR = [240, 180, 90], MINOR = [110, 168, 254], RING = [236, 230, 218], DOT = [23, 24, 30];

// The drawing on a square of side 1 (pad 0): the corners A B (low) and C D (high), centred
const A = [136, 368], B = [296, 368], C = [216, 144], D = [376, 144];
function colourAt(x, y, pad) {
  const k = (1 - 2 * pad) / 512, at = ([px, py]) => [0.5 + (px - 256) * k, 0.5 + (py - 256) * k];
  const [a, b, c, d] = [A, B, C, D].map(at), r = 30 * k, w = 8 * k;
  for (const p of [a, b, c, d]) {
    const dist = Math.hypot(x - p[0], y - p[1]);
    if (dist <= r - w / 2) return DOT;
    if (dist <= r + w / 2) return RING;
  }
  const side = (p, q, s) => (q[0] - p[0]) * (s[1] - p[1]) - (q[1] - p[1]) * (s[0] - p[0]);
  const inside = (p, q, s) => { const z = [side(p, q, [x, y]), side(q, s, [x, y]), side(s, p, [x, y])]; return z.every((v) => v >= 0) || z.every((v) => v <= 0); };
  const mix = (f, t) => f.map((v, i) => Math.round(v * t + BG[i] * (1 - t)));
  if (inside(a, b, c)) return mix(MAJOR, 0.9);
  if (inside(c, d, b)) return mix(MINOR, 0.85);
  return BG;
}
const CRC = new Int32Array(256).map((_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c; });
const crc = (buf) => { let c = -1; for (const v of buf) c = CRC[(c ^ v) & 255] ^ (c >>> 8); return (c ^ -1) >>> 0; };
function chunk(type, data) {
  const head = Buffer.alloc(8), tail = Buffer.alloc(4), body = Buffer.concat([Buffer.from(type), data]);
  head.writeUInt32BE(data.length, 0); head.write(type, 4); tail.writeUInt32BE(crc(body), 0);
  return Buffer.concat([head.subarray(0, 4), body, tail]);
}
// The PNG of one icon: size pixels square, RGB
export function iconPng(size, pad) {
  const raw = Buffer.alloc(size * (1 + 3 * size)), S = 4;
  for (let j = 0; j < size; j++) {
    raw[j * (1 + 3 * size)] = 0;   // no filter
    for (let i = 0; i < size; i++) {
      const sum = [0, 0, 0];
      for (let u = 0; u < S; u++) for (let v = 0; v < S; v++) {
        const c = colourAt((i + (u + 0.5) / S) / size, (j + (v + 0.5) / S) / size, pad);
        sum[0] += c[0]; sum[1] += c[1]; sum[2] += c[2];
      }
      sum.forEach((s, q) => { raw[j * (1 + 3 * size) + 1 + 3 * i + q] = Math.round(s / (S * S)); });
    }
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(size, 0); ihdr.writeUInt32BE(size, 4); ihdr[8] = 8; ihdr[9] = 2;   // 8 bits, RGB
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", ihdr), chunk("IDAT", deflateSync(raw)), chunk("IEND", Buffer.alloc(0))]);
}
