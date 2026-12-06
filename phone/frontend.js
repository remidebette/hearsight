// Band mode's audio front ends and live steps in JavaScript, for a phone's browser (and Node, for checks).
//
// BTC's input: librosa's constant-Q transform (144 bins from C1, 24 a octave, hop 2048 at 22,050 Hz),
// made here with librosa's own filters at the full rate (phone/export.py writes them, sparse, in the
// FFT domain): one 32,768-point FFT per frame, zero padding at the window's edges as librosa does,
// the tuning fixed at A440 (librosa estimates it on every call). Frames whose 32,768 samples are all
// inside the window are the same in every window, so they are kept between steps (`cache`); the 8 at
// each edge are made again each step.
// Beat This!'s input: torchaudio's log-mel spectrogram (1024-point periodic Hann, hop 441, 128 bands,
// reflect padding), on the last 10 s at each step.
// The live steps are band mode's (models/band/live.py): every 3 BTC frames (6,144 samples, ~0.28 s).

export class RealFFT {
  // Real FFT of size n (a power of 2) through a complex FFT of size n/2.
  constructor(n) {
    const h = n / 2;
    this.n = n; this.h = h;
    let bits = 0; while ((1 << bits) < h) bits++;
    this.rev = new Uint32Array(h);
    for (let i = 0; i < h; i++) {
      let r = 0; for (let b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b);
      this.rev[i] = r;
    }
    this.cos = new Float64Array(h / 2); this.sin = new Float64Array(h / 2);
    for (let k = 0; k < h / 2; k++) { this.cos[k] = Math.cos(-2 * Math.PI * k / h); this.sin[k] = Math.sin(-2 * Math.PI * k / h); }
    this.wr = new Float64Array(h); this.wi = new Float64Array(h);
    for (let k = 0; k < h; k++) { this.wr[k] = Math.cos(-2 * Math.PI * k / n); this.wi[k] = Math.sin(-2 * Math.PI * k / n); }
    this.re = new Float64Array(h); this.im = new Float64Array(h);
  }

  // x: n real samples; fills outRe/outIm (length n/2 + 1).
  forward(x, outRe, outIm) {
    const { h, rev, re, im, cos, sin, wr, wi } = this;
    for (let k = 0; k < h; k++) { const j = rev[k]; re[j] = x[2 * k]; im[j] = x[2 * k + 1]; }
    for (let size = 2; size <= h; size *= 2) {
      const half = size / 2, step = h / size;
      for (let start = 0; start < h; start += size) {
        for (let j = 0; j < half; j++) {
          const tr = cos[j * step], ti = sin[j * step], a = start + j, b = a + half;
          const xr = re[b] * tr - im[b] * ti, xi = re[b] * ti + im[b] * tr;
          re[b] = re[a] - xr; im[b] = im[a] - xi; re[a] += xr; im[a] += xi;
        }
      }
    }
    for (let k = 0; k <= h; k++) {
      const a = k % h, b = (h - k) % h;
      const zr = re[a], zi = im[a], cr = re[b], ci = -im[b];  // Z[k], conj(Z[h-k])
      const er = (zr + cr) / 2, ei = (zi + ci) / 2;  // even samples' spectrum
      const or = (zi - ci) / 2, oi = -(zr - cr) / 2;  // odd samples' spectrum: (Z - conj)/(2i)
      const c = k < h ? wr[k] : -1, s = k < h ? wi[k] : 0;  // W^k = exp(-2 pi i k / n)
      outRe[k] = er + c * or - s * oi; outIm[k] = ei + c * oi + s * or;
    }
  }
}

export async function loadFrontend(base, fetcher = fetch) {
  const meta = await (await fetcher(`${base}/frontend.json`)).json();
  const buf = await (await fetcher(`${base}/frontend.bin`)).arrayBuffer();
  const view = (name) => {
    const m = meta[name], T = m.dtype === "int32" ? Int32Array : Float32Array;
    return new T(buf, m.offset, m.length);
  };
  return {
    meta,
    cqt: { indptr: view("cqt_indptr"), indices: view("cqt_indices"), re: view("cqt_re"), im: view("cqt_im") },
    mel: { fb: view("mel_fb"), window: view("mel_window") },
  };
}

export class BTCFeatures {
  constructor(fe) {
    const m = fe.meta;
    this.k = fe.cqt; this.nfft = m.cqt_n_fft; this.hop = m.cqt_hop; this.bins = m.cqt_bins;
    this.steps = m.btc_steps; this.mean = m.btc_mean; this.std = m.btc_std;
    this.fft = new RealFFT(this.nfft);
    this.frame = new Float64Array(this.nfft);
    this.sr_ = new Float64Array(this.nfft / 2 + 1); this.si_ = new Float64Array(this.nfft / 2 + 1);
    this.cache = new Map();  // global frame -> Float32Array(bins), interior frames only
    this.edge = this.nfft / 2 / this.hop;  // 8 frames at each edge see the window's padding
  }

  frameFeatures(win, center, out) {
    const { nfft, frame, k, bins } = this;
    const lo = center - nfft / 2;
    for (let i = 0; i < nfft; i++) { const j = lo + i; frame[i] = j >= 0 && j < win.length ? win[j] : 0; }
    this.fft.forward(frame, this.sr_, this.si_);
    const { indptr, indices, re, im } = k, xr = this.sr_, xi = this.si_;
    for (let b = 0; b < bins; b++) {
      let ar = 0, ai = 0;
      for (let p = indptr[b]; p < indptr[b + 1]; p++) {
        const j = indices[p];
        ar += re[p] * xr[j] - im[p] * xi[j]; ai += re[p] * xi[j] + im[p] * xr[j];
      }
      out[b] = (Math.log(Math.sqrt(ar * ar + ai * ai) + 1e-6) - this.mean) / this.std;
    }
  }

  // win: the last steps*hop samples; firstFrame: global index of its frame 0 (null: no cache).
  // Returns the model input (steps x bins) and how many FFTs it took.
  features(win, firstFrame = null) {
    const { steps, bins, hop, edge } = this;
    const x = new Float32Array(steps * bins);
    let ffts = 0;
    const keep = new Map();
    for (let t = 0; t < steps; t++) {
      const inner = firstFrame !== null && t >= edge && t <= steps - edge;
      const g = firstFrame + t;
      const row = x.subarray(t * bins, (t + 1) * bins);
      if (inner && this.cache.has(g)) row.set(this.cache.get(g));
      else { this.frameFeatures(win, t * hop, row); ffts++; }
      if (inner) keep.set(g, row.slice());
    }
    if (firstFrame !== null) this.cache = keep;
    return { x, ffts };
  }
}

export class MelFeatures {
  constructor(fe) {
    const m = fe.meta;
    this.fb = fe.mel.fb; this.window = fe.mel.window; this.nfft = m.mel_n_fft; this.hop = m.mel_hop;
    this.bands = m.mel_bins; this.norm = m.mel_norm; this.mult = m.mel_log_mult; this.frames = m.beat_frames;
    this.fft = new RealFFT(this.nfft);
    this.frame = new Float64Array(this.nfft);
    this.mag = new Float64Array(this.nfft / 2 + 1);
    this.re = new Float64Array(this.nfft / 2 + 1); this.im = new Float64Array(this.nfft / 2 + 1);
    // Each band's filter is non-zero on a few neighbouring FFT bins only: keep their range
    this.lo = new Int32Array(this.bands); this.hi = new Int32Array(this.bands);
    for (let b = 0; b < this.bands; b++) {
      let lo = -1, hi = -1;
      for (let k = 0; k <= this.nfft / 2; k++) if (this.fb[k * this.bands + b] !== 0) { if (lo < 0) lo = k; hi = k; }
      this.lo[b] = Math.max(lo, 0); this.hi[b] = hi;
    }
  }

  features(audio) {  // audio: the last 10 s (220,500 samples) -> (frames x 128)
    const { nfft, hop, bands, fb, window, frame, mag, re, im } = this;
    const half = nfft / 2, n = audio.length, frames = 1 + Math.floor(n / hop);
    const x = new Float32Array(frames * bands);
    for (let f = 0; f < frames; f++) {
      const lo = f * hop - half;
      for (let i = 0; i < nfft; i++) {
        let j = lo + i;
        if (j < 0) j = -j; else if (j >= n) j = 2 * (n - 1) - j;  // reflect padding
        frame[i] = audio[j] * window[i];
      }
      this.fft.forward(frame, re, im);
      for (let k = 0; k <= half; k++) mag[k] = Math.sqrt(re[k] * re[k] + im[k] * im[k]) / this.norm;
      const row = f * bands;
      for (let b = 0; b < bands; b++) {
        let v = 0;
        for (let k = this.lo[b]; k <= this.hi[b]; k++) v += fb[k * bands + b] * mag[k];
        x[row + b] = Math.log1p(this.mult * v);
      }
    }
    return x;
  }
}

// One live step's bookkeeping, as live.py commits it. `run(feats, spect)` runs both models and
// returns {logits (steps x labels), beat, down}.
export class LiveBand {
  constructor(fe) {
    const m = fe.meta;
    this.m = m; this.btc = new BTCFeatures(fe); this.mel = new MelFeatures(fe);
    this.win = m.btc_steps * m.cqt_hop; this.hopS = m.live.hop_frames * m.cqt_hop;
    this.beatWin = Math.floor(500 / m.beat_fps * m.sr);
    this.labels = {}; this.beat = {}; this.down = {};
  }

  // buf: zeros(win) followed by the audio; received: samples so far (a multiple of hopS).
  async step(buf, received, run, useCache = true) {
    const m = this.m, t = {};
    let t0 = performance.now();
    const win = buf.subarray(received, received + this.win);
    const first = (received - this.win) / m.cqt_hop;
    const { x, ffts } = this.btc.features(win, useCache ? first : null);
    t.cqt = performance.now() - t0; t.ffts = ffts;
    t0 = performance.now();
    const spect = this.mel.features(win.subarray(this.win - this.beatWin));
    t.mel = performance.now() - t0;
    const out = await run(x, spect, t);
    const L = m.btc_labels.length, nf = m.btc_steps + 1;  // 109 frames, the last never committed
    for (let i = nf - m.live.look_frames - m.live.hop_frames; i < nf - m.live.look_frames; i++) {
      if (first + i < 0) continue;
      let best = 0, bv = -Infinity;
      for (let c = 0; c < L; c++) { const v = out.logits[i * L + c]; if (v > bv) { bv = v; best = c; } }
      this.labels[first + i] = best;
    }
    const nb = out.beat.length, end = Math.round(received / m.sr * m.beat_fps), start = end - nb;
    const hopB = Math.round(this.hopS / m.sr * m.beat_fps) + 1;
    for (let i = nb - m.live.beat_look - hopB; i < nb - m.live.beat_look; i++) {
      if (start + i >= 0) { this.beat[start + i] = out.beat[i]; this.down[start + i] = out.down[i]; }
    }
    return t;
  }
}
