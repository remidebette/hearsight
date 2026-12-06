// Band mode's audio front ends and live steps in Kotlin: a copy of phone/frontend.js (checked there
// against librosa and torchaudio), so the app's answers can be compared with the browser's and the PC's.
//
// BTC's input: librosa's constant-Q transform (144 bins from C1, 24 a octave, hop 2048 at 22,050 Hz)
// with librosa's own filters at the full rate (phone/export.py writes them, sparse, in the FFT domain):
// one 32,768-point FFT per frame, zero padding at the window's edges, the tuning fixed at A440.
// Frames whose 32,768 samples are all inside the window are kept between steps; the 8 at each edge are
// made again each step.
// Beat This!'s input: torchaudio's log-mel spectrogram (1024-point periodic Hann, hop 441, 128 bands,
// reflect padding) on the last 10 s.
// The live steps are band mode's (models/band/live.py): every 3 BTC frames (6,144 samples, ~0.28 s), the beats
// peak-picked from the committed logits as live.py does (BeatPicker, in Display.kt).
package org.hearsight.phone

import org.json.JSONObject
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.ln
import kotlin.math.ln1p
import kotlin.math.roundToInt
import kotlin.math.sin
import kotlin.math.sqrt

/** Real FFT of size n (a power of 2) through a complex FFT of size n/2. */
class RealFFT(private val n: Int) {
    private val h = n / 2
    private val rev = IntArray(h)
    private val cs = DoubleArray(h / 2)
    private val sn = DoubleArray(h / 2)
    private val wr = DoubleArray(h)
    private val wi = DoubleArray(h)
    private val re = DoubleArray(h)
    private val im = DoubleArray(h)

    init {
        var bits = 0
        while ((1 shl bits) < h) bits++
        for (i in 0 until h) {
            var r = 0
            for (b in 0 until bits) r = r or (((i shr b) and 1) shl (bits - 1 - b))
            rev[i] = r
        }
        for (k in 0 until h / 2) { cs[k] = cos(-2 * PI * k / h); sn[k] = sin(-2 * PI * k / h) }
        for (k in 0 until h) { wr[k] = cos(-2 * PI * k / n); wi[k] = sin(-2 * PI * k / n) }
    }

    /** x: n real samples; fills outRe/outIm (n/2 + 1 values). */
    fun forward(x: DoubleArray, outRe: DoubleArray, outIm: DoubleArray) {
        for (k in 0 until h) { val j = rev[k]; re[j] = x[2 * k]; im[j] = x[2 * k + 1] }
        var size = 2
        while (size <= h) {
            val half = size / 2
            val step = h / size
            var start = 0
            while (start < h) {
                for (j in 0 until half) {
                    val tr = cs[j * step]; val ti = sn[j * step]
                    val a = start + j; val b = a + half
                    val xr = re[b] * tr - im[b] * ti; val xi = re[b] * ti + im[b] * tr
                    re[b] = re[a] - xr; im[b] = im[a] - xi; re[a] += xr; im[a] += xi
                }
                start += size
            }
            size *= 2
        }
        for (k in 0..h) {
            val a = k % h; val b = (h - k) % h
            val zr = re[a]; val zi = im[a]; val cr = re[b]; val ci = -im[b]  // Z[k], conj(Z[h-k])
            val er = (zr + cr) / 2; val ei = (zi + ci) / 2                    // even samples' spectrum
            val or = (zi - ci) / 2; val oi = -(zr - cr) / 2                   // odd samples' spectrum
            val c = if (k < h) wr[k] else -1.0; val s = if (k < h) wi[k] else 0.0
            outRe[k] = er + c * or - s * oi; outIm[k] = ei + c * oi + s * or
        }
    }
}

/** frontend.json and frontend.bin, as phone/export.py writes them. */
class Frontend(dir: File) {
    val meta = JSONObject(File(dir, "frontend.json").readText())
    private val bin = ByteBuffer.wrap(File(dir, "frontend.bin").readBytes()).order(ByteOrder.LITTLE_ENDIAN)
    val sr = meta.getInt("sr")
    val cqtNfft = meta.getInt("cqt_n_fft")
    val cqtHop = meta.getInt("cqt_hop")
    val cqtBins = meta.getInt("cqt_bins")
    val btcSteps = meta.getInt("btc_steps")
    val btcMean = meta.getDouble("btc_mean")
    val btcStd = meta.getDouble("btc_std")
    val labels: List<String> = meta.getJSONArray("btc_labels").let { a -> List(a.length()) { a.getString(it) } }
    val melNfft = meta.getInt("mel_n_fft")
    val melHop = meta.getInt("mel_hop")
    val melBins = meta.getInt("mel_bins")
    val melNorm = meta.getDouble("mel_norm")
    val melMult = meta.getDouble("mel_log_mult")
    val beatFrames = meta.getInt("beat_frames")
    val beatFps = meta.getInt("beat_fps")
    val hopFrames = meta.getJSONObject("live").getInt("hop_frames")
    val lookFrames = meta.getJSONObject("live").getInt("look_frames")
    val beatLook = meta.getJSONObject("live").getInt("beat_look")
    val cqtIndptr = ints("cqt_indptr")
    val cqtIndices = ints("cqt_indices")
    val cqtRe = floats("cqt_re")
    val cqtIm = floats("cqt_im")
    val melFb = floats("mel_fb")
    val melWindow = floats("mel_window")

    private fun ints(name: String): IntArray {
        val m = meta.getJSONObject(name)
        val out = IntArray(m.getInt("length"))
        bin.duplicate().order(ByteOrder.LITTLE_ENDIAN).position(m.getInt("offset")).let { it as ByteBuffer }.asIntBuffer().get(out)
        return out
    }

    private fun floats(name: String): FloatArray {
        val m = meta.getJSONObject(name)
        val out = FloatArray(m.getInt("length"))
        bin.duplicate().order(ByteOrder.LITTLE_ENDIAN).position(m.getInt("offset")).let { it as ByteBuffer }.asFloatBuffer().get(out)
        return out
    }
}

class BTCFeatures(private val fe: Frontend) {
    private val nfft = fe.cqtNfft
    private val fft = RealFFT(nfft)
    private val frame = DoubleArray(nfft)
    private val xr = DoubleArray(nfft / 2 + 1)
    private val xi = DoubleArray(nfft / 2 + 1)
    private var cache = HashMap<Int, FloatArray>()  // global frame -> features, interior frames only
    private val edge = nfft / 2 / fe.cqtHop          // 8 frames at each edge see the window's padding

    private fun frameFeatures(win: FloatArray, center: Int, out: FloatArray, off: Int) {
        val lo = center - nfft / 2
        for (i in 0 until nfft) { val j = lo + i; frame[i] = if (j >= 0 && j < win.size) win[j].toDouble() else 0.0 }
        fft.forward(frame, xr, xi)
        val ip = fe.cqtIndptr; val idx = fe.cqtIndices; val kr = fe.cqtRe; val ki = fe.cqtIm
        for (b in 0 until fe.cqtBins) {
            var ar = 0.0; var ai = 0.0
            for (p in ip[b] until ip[b + 1]) {
                val j = idx[p]
                ar += kr[p] * xr[j] - ki[p] * xi[j]; ai += kr[p] * xi[j] + ki[p] * xr[j]
            }
            out[off + b] = ((ln(sqrt(ar * ar + ai * ai) + 1e-6) - fe.btcMean) / fe.btcStd).toFloat()
        }
    }

    /** win: the last btcSteps*hop samples; firstFrame: global index of its frame 0 (null: no cache).
     *  Returns the model input (steps x bins) and how many FFTs it took. */
    fun features(win: FloatArray, firstFrame: Int?): Pair<FloatArray, Int> {
        val steps = fe.btcSteps; val bins = fe.cqtBins
        val x = FloatArray(steps * bins)
        var ffts = 0
        val keep = HashMap<Int, FloatArray>()
        for (t in 0 until steps) {
            val inner = firstFrame != null && t >= edge && t <= steps - edge
            val g = (firstFrame ?: 0) + t
            val cached = if (inner) cache[g] else null
            if (cached != null) System.arraycopy(cached, 0, x, t * bins, bins)
            else { frameFeatures(win, t * fe.cqtHop, x, t * bins); ffts++ }
            if (inner) keep[g] = x.copyOfRange(t * bins, (t + 1) * bins)
        }
        if (firstFrame != null) cache = keep
        return x to ffts
    }
}

class MelFeatures(private val fe: Frontend) {
    private val nfft = fe.melNfft
    private val fft = RealFFT(nfft)
    private val frame = DoubleArray(nfft)
    private val mag = DoubleArray(nfft / 2 + 1)
    private val re = DoubleArray(nfft / 2 + 1)
    private val im = DoubleArray(nfft / 2 + 1)
    // Each band's filter is non-zero on a few neighbouring FFT bins only: keep their range
    private val lo = IntArray(fe.melBins)
    private val hi = IntArray(fe.melBins)

    init {
        for (b in 0 until fe.melBins) {
            var l = -1; var h = -1
            for (k in 0..nfft / 2) if (fe.melFb[k * fe.melBins + b] != 0f) { if (l < 0) l = k; h = k }
            lo[b] = maxOf(l, 0); hi[b] = h
        }
    }

    /** audio[from until audio.size]: the last 10 s (220,500 samples) -> (frames x 128). */
    fun features(audio: FloatArray, from: Int): FloatArray {
        val bands = fe.melBins; val half = nfft / 2; val n = audio.size - from
        val frames = 1 + n / fe.melHop
        val x = FloatArray(frames * bands)
        for (f in 0 until frames) {
            val start = f * fe.melHop - half
            for (i in 0 until nfft) {
                var j = start + i
                if (j < 0) j = -j else if (j >= n) j = 2 * (n - 1) - j  // reflect padding
                frame[i] = audio[from + j] * fe.melWindow[i].toDouble()
            }
            fft.forward(frame, re, im)
            for (k in 0..half) mag[k] = sqrt(re[k] * re[k] + im[k] * im[k]) / fe.melNorm
            for (b in 0 until bands) {
                var v = 0.0
                for (k in lo[b]..hi[b]) v += fe.melFb[k * bands + b] * mag[k]
                x[f * bands + b] = ln1p(fe.melMult * v).toFloat()
            }
        }
        return x
    }
}

/** One live step's bookkeeping, as live.py commits it (and phone/frontend.js's LiveBand).
 *  hopFrames: BTC frames a step, 3 (~0.28 s, StreamingBand's default) or 1 (~0.09 s, live.py's command line). */
class LiveBand(val fe: Frontend, val hopFrames: Int = fe.hopFrames) {
    val btc = BTCFeatures(fe)
    val mel = MelFeatures(fe)
    val win = fe.btcSteps * fe.cqtHop                      // 221,184 samples
    val hopS = hopFrames * fe.cqtHop                       // 6,144 samples (~0.28 s) at 3 frames
    val beatWin = (500.0 / fe.beatFps * fe.sr).toInt()     // 220,500 samples
    val hopB = (hopS.toDouble() / fe.sr * fe.beatFps).roundToInt() + 1
    val labels = HashMap<Int, Int>()     // BTC frame -> chord index
    val probs = HashMap<Int, TopLabels>()  // BTC frame -> its 8 likeliest labels and probabilities (live.py's probs)
    val beat = HashMap<Int, Float>()     // 50 fps frame -> beat logit
    val down = HashMap<Int, Float>()
    private val picker = BeatPicker(fe.beatFps, fe.beatLook)

    /** win: the last `win` samples once `received` have come in. */
    fun chordInput(win: FloatArray, received: Int, useCache: Boolean = true): Pair<FloatArray, Int> =
        btc.features(win, if (useCache) (received - this.win) / fe.cqtHop else null)

    /** Commits the newest hop's chord frames from BTC's logits (steps x labels); returns the newest committed. */
    fun commitChords(logits: FloatArray, received: Int): Int? {
        val first = (received - win) / fe.cqtHop
        val nl = fe.labels.size; val nf = fe.btcSteps + 1  // 109 frames, the last never committed
        var newest: Int? = null
        for (i in nf - fe.lookFrames - hopFrames until nf - fe.lookFrames) {
            if (first + i < 0) continue
            var best = 0; var bv = Float.NEGATIVE_INFINITY
            for (c in 0 until nl) { val v = logits[i * nl + c]; if (v > bv) { bv = v; best = c } }
            labels[first + i] = best
            probs[first + i] = DisplayTables.topLabels(softmax(logits, i * nl, nl))
            newest = first + i
        }
        return newest
    }

    fun beatInput(win: FloatArray): FloatArray = mel.features(win, win.size - beatWin)

    /** Commits beat logits; `every`: steps since the last beat run (its frames since then are committed). */
    fun commitBeats(b: FloatArray, d: FloatArray, received: Int, every: Int = 1): IntRange {
        val nb = b.size
        val end = (received.toDouble() / fe.sr * fe.beatFps).roundToInt(); val start = end - nb
        val from = nb - fe.beatLook - every * (hopB - 1) - 1
        for (i in from until nb - fe.beatLook) {
            if (start + i >= 0) { beat[start + i] = b[i]; down[start + i] = d[i] }
        }
        return (start + from) until (start + nb - fe.beatLook)
    }

    /** The new beats in the committed logits once `received` samples have come (live.py's peak-picking, BeatPicker);
     *  `every`: steps since the last pick. */
    fun pickBeats(received: Int, every: Int = 1): List<Beat> =
        picker.pick(beat, down, Math.rint(received.toDouble() / fe.sr * fe.beatFps).toInt(), BeatPicker.hopB(every * hopS, fe.sr, fe.beatFps))

    /** BTC's probabilities for one frame: the softmax of its logits x[from until from + n] (as run.py's). */
    private fun softmax(x: FloatArray, from: Int, n: Int): FloatArray {
        var m = Float.NEGATIVE_INFINITY
        for (c in 0 until n) m = maxOf(m, x[from + c])
        val e = DoubleArray(n) { Math.exp((x[from + it] - m).toDouble()) }
        val sum = e.sum()
        return FloatArray(n) { (e[it] / sum).toFloat() }
    }

    private fun stepRange(newest: Int?) = if (newest == null) IntRange.EMPTY else maxOf(0, newest - hopFrames + 1)..newest

    /** The chord frames the step that committed up to `newest` set (commitChords), and their likeliest labels,
     *  for Display.block. */
    fun stepFrames(newest: Int?): Map<Int, Int> = stepRange(newest).associateWith { labels[it]!! }
    fun stepProbs(newest: Int?): Map<Int, TopLabels> = stepRange(newest).associateWith { probs[it]!! }

    /** The downbeat logits commitBeats committed over `frames`, for Display.block. */
    fun downbeats(frames: IntRange): Map<Int, Float> = frames.filter { it in down }.associateWith { down[it]!! }

    /** Drops frames older than 30 s (never read again), for long sessions (live.py's trim). */
    fun trim(received: Int) {
        val now = received.toDouble() / fe.sr
        labels.keys.removeIf { it < (now - 30) * fe.sr / fe.cqtHop }
        probs.keys.removeIf { it < (now - 30) * fe.sr / fe.cqtHop }
        beat.keys.removeIf { it < (now - 30) * fe.beatFps }
        down.keys.removeIf { it < (now - 30) * fe.beatFps }
    }
}
