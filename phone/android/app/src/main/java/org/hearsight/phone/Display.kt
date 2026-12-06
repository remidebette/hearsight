// Band mode's display rules in Kotlin: what decides the chord shown each beat, a copy of models/band/live.py
// (Display, BeatGrid, Meter, StreamingBand's beat peak-picking, beat_probs, down_prob, vote and label_at) with
// live.py's command-line options. Pure logic, no Android: the JVM test (src/test, DisplayTest.kt) feeds it the PC's
// steps and the models' scores from phone/display_ref.py and checks every decision against live.py's dump.
//
// It holds no music theory of its own: what it reads from BTC's labels (root, notes, kind of triad, the quality
// shown and for the numeral), the distances between notes, the loop's pull of each root move and the key's tables
// come from display_tables.json, which phone/display_ref.py writes from hearsight and live.py (DisplayTables).
//
// Each block of audio (Display.block, live.py's feed()): the models' new scores (each committed BTC frame's 8
// likeliest labels with their probabilities, float16 as live.py keeps them; Beat This!'s downbeat logits), the
// tracker's new beats through BeatGrid (one steady tempo) to on_beat, which counts the bar (Meter, from the
// downbeat probabilities) and decides the chord of the beat that just ended (vote): the mean of its frames'
// probabilities, a label on another root weighed by the loop's pull of that move, grouped by root and triad; an
// unsure beat takes the chord the song's history predicts; a major chord turned minor where BTC gives the minor
// one weight (minor_from_probs). A new chord shows at a bar start, on beat 3 of a 4/4 bar, or once it has won 2
// beats in a row. A ▷ guess comes before that: on a model step, BTC's newest frame naming a new chord, or at a beat,
// the chord that followed the last two times the decided roots of the last 16 beats came. A beat BTC calls no chord
// keeps the chord shown (throughNone; noChordHold = false: live.py --no-chord show); after a second of silence the
// chord is "N" (no chord) at once. Bars count from the first beat, taken as beat 1 until the downbeats place the bar
// (firstIsOne = false: live.py --bars-wait). With probs = false: live.py --no-probs (the label most frames say,
// bars from the yes/no downbeat flags), the earlier display.
//
// The key (Key.kt, hearsight's KeyTracker): each beat's voted chord feeds it, before the beat's chord is decided.
// minor_from_probs turns no chord minor before a key is shown, and keeps the V of a minor key major. Shown: the
// tonality ("A minor"), the chord names spelled in its scale, the shown chord's numeral (live.py's degree), and
// each change of the key (keyLog, live.py's key_log).
//
// Not ported, because the defaults don't use them or the phone has no use for them: the scale's text, the
// loop (find_loop, the loop shape: --predict "loop" is not the default), extensions from the notes, the
// corrector, the web page, a tempo set by hand (BeatGrid.fixed, tick), --minor-habit, and the options that are
// off by default (--beat-guess, --hold-guess, --new-root-guess, --second-beat, --no-provisional).
package org.hearsight.phone

import org.json.JSONObject
import kotlin.math.exp
import kotlin.math.ln
import kotlin.math.log2
import kotlin.math.pow
import kotlin.math.sqrt

/** A beat: (time, downbeat). */
typealias Beat = Pair<Double, Boolean>

/** A chord decision, as live.py --dump writes it: the beat it is for, the BTC label, whether it opens a line,
 *  the stream time it appeared, whether it is a ▷ guess, and the quality as shown. */
data class Decision(val time: Double, val label: String, val newLine: Boolean, val shown: Double,
                    val provisional: Boolean, val name: String?)

/** A BTC frame's likeliest labels (indices, likeliest first) and their probabilities. */
class TopLabels(val index: IntArray, val prob: FloatArray)

/** The key as the display shows it after a beat, for the test: the tonality (null before a key), the note names,
 *  the shown chord's numeral ("" without). */
data class KeyTrace(val time: Double, val tonality: String?, val names: List<String>, val numeral: String)

/** What the display reads from BTC's labels and from music theory: display_tables.json (phone/display_ref.py). */
class DisplayTables(val labels: List<Label>, private val between: List<IntArray>, private val motion: List<String>,
                    private val pull: Map<String, Map<String, Double>>, val key: KeyTables) {
    /** A BTC label: root (null for no chord), number of tones (richer), kind (same_triad, the key's chords), triad
     *  (vote, minor chords), notes (label_notes, the key's notes), quality shown and for the numeral (null for no
     *  chord). */
    class Label(val name: String, val root: Int?, val tones: Int, val kind: String?, val triad: String?,
                val notes: Set<Int>, val shown: String?, val quality: String?)

    private val byName = labels.associateBy { it.name }

    fun of(label: String?): Label? = label?.let { byName[it] }
    /** The distance up from note `a` to note `b` (pitch.between). */
    fun between(a: Int, b: Int): Int = between[a][b]
    /** The motion of the root move a -> b ("fourth or fifth", "step", "weak", "held"; live.py's root_motion). */
    fun motion(a: Int, b: Int): String = motion[Math.floorMod(b - a, motion.size)]
    /** The loop's pull of each motion after a change of motion `last` (null: none yet; live.py's LOOP_PULL). */
    fun pull(last: String?): Map<String, Double> = pull[last ?: "any"]!!

    companion object {
        fun read(text: String): DisplayTables {
            val o = JSONObject(text)
            fun str(j: JSONObject, k: String) = if (j.isNull(k)) null else j.getString(k)
            val ls = o.getJSONArray("labels").let { a ->
                List(a.length()) {
                    val l = a.getJSONObject(it)
                    val notes = l.getJSONArray("notes").let { n -> (0 until n.length()).map { i -> n.getInt(i) }.toSet() }
                    Label(l.getString("label"), if (l.isNull("root")) null else l.getInt("root"), l.getInt("tones"),
                        str(l, "kind"), str(l, "triad"), notes, str(l, "shown"), str(l, "quality"))
                }
            }
            val motion = o.getJSONArray("motion").let { a -> List(a.length()) { a.getString(it) } }
            val between = o.getJSONArray("between").let { a ->
                List(a.length()) { a.getJSONArray(it).let { r -> IntArray(r.length()) { r.getInt(it) } } }
            }
            val p = o.getJSONObject("loop_pull")
            val pull = p.keys().asSequence().associateWith { last ->
                p.getJSONObject(last).let { row -> row.keys().asSequence().associateWith { row.getDouble(it) } }
            }
            return DisplayTables(ls, between, motion, pull, KeyTables.read(o.getJSONObject("key")))
        }

        /** live.py's top_labels: a frame's `n` likeliest labels (ties: the lower index first, as a stable sort) and
         *  their probabilities rounded to float16, as live.py keeps and save_probs writes them. */
        fun topLabels(p: FloatArray, n: Int = 8): TopLabels {
            val index = p.indices.sortedWith(compareByDescending<Int> { p[it] }.thenBy { it }).take(n).toIntArray()
            return TopLabels(index, FloatArray(index.size) { toHalf(p[index[it]]) })
        }

        /** `x` rounded to the nearest float16 (ties to even), as NumPy's astype(np.float16). */
        fun toHalf(x: Float): Float {
            val a = Math.abs(x)
            if (a.isNaN() || a.isInfinite()) return x
            if (a >= 65520f) return Math.copySign(Float.POSITIVE_INFINITY, x)
            // float16's spacing at this size: 2^(e-10) for its normal numbers (e >= -14), 2^-24 below
            val ulp = Math.scalb(1.0, maxOf(Math.getExponent(a), -14) - 10)
            return Math.copySign((Math.rint(a / ulp) * ulp).toFloat(), x)
        }
    }
}

/** live.py's StreamingBand._step, its beats: the committed beat logits' local maxima (±3 frames) above 0, more
 *  than 0.1 s after the last beat; a downbeat if a downbeat logit within ±3 frames is above 0. `fps`: Beat This!'s
 *  frames a second (50); `look`: frames before the newest audio not committed yet (15, 0.3 s). */
class BeatPicker(private val fps: Int, private val look: Int) {
    private var last: Double? = null

    /** The new beats once the logits up to frame `end` - `look` are committed; `hopB`: frames committed a step
     *  plus one (live.py's hop_b: round(hops * hop / sr * fps) + 1 for the steps since the last pick). */
    fun pick(beat: Map<Int, Float>, down: Map<Int, Float>, end: Int, hopB: Int): List<Beat> {
        val committed = end - look
        val out = ArrayList<Beat>()
        for (g in committed - 3 * hopB until committed - 3) {
            val v = beat[g] ?: continue
            if (v <= 0f || !(-3..3).all { v >= (beat[g + it] ?: -1e9f) }) continue
            val t = g / fps.toDouble()
            val l = last
            if (l == null || t - l > 0.1) {
                last = t
                out += t to ((-3..3).maxOf { down[g + it] ?: -1e9f } > 0f)
            }
        }
        return out
    }

    companion object {
        /** live.py's hop_b for `samples` of audio since the last pick. */
        fun hopB(samples: Int, sr: Int, fps: Int): Int = Math.rint(samples.toDouble() / sr * fps).toInt() + 1
    }
}

/** live.py's BeatGrid without a set tempo: the beats at one steady tempo. Model habit (Beat This!): it sometimes
 *  switches to double or half tempo for a while. The beat period is the gap with the most time so far (within
 *  ±10%, leaning towards 120 bpm); a beat less than 0.7 of it after the last is dropped (its downbeat flag moves
 *  to the next beat kept), a gap of 1.5 or more gets the missing beats added. The first 8 beats pass as they are. */
class BeatGrid {
    private val gaps = LinkedHashMap<Int, Int>()  // tracker gaps in 2% bins (log scale) -> count, in order first seen
    private var last: Double? = null
    private var rawLast: Double? = null
    private var carry = false
    private var seen = 0

    fun period(): Double? {
        if (seen < 8) return null
        fun weight(b: Int): Double {
            var spent = 0.0
            for (d in -5..5) spent += (gaps[b + d] ?: 0) * 1.02.pow(b + d)
            return spent * exp(-0.5 * (log2(60 / 1.02.pow(b) / USUAL_BPM) / SPREAD).pow(2))
        }
        var best: Int? = null; var bw = 0.0
        for ((b, n) in gaps) {  // the first largest (weight, count), as Python's max
            val w = weight(b)
            if (best == null || w > bw || (w == bw && n > gaps[best]!!)) { best = b; bw = w }
        }
        return 1.02.pow(best!!)
    }

    /** One beat from the tracker -> the beats to show. */
    fun push(t: Double, down: Boolean): List<Beat> {
        val raw = rawLast
        if (raw != null && t > raw) {
            val bin = Math.rint(ln(t - raw) / ln(1.02)).toInt()
            gaps[bin] = (gaps[bin] ?: 0) + 1
        }
        rawLast = t
        seen++
        val p = period()
        val l = last
        if (l == null || p == null) { last = t; return listOf(t to down) }
        val gap = t - l
        if (gap < 0.7 * p) { carry = carry || down; return emptyList() }
        val out = ArrayList<Beat>()
        val missing = if (gap >= 1.5 * p) Math.rint(gap / p).toInt() - 1 else 0
        for (k in 1..missing) out += (l + k * gap / (missing + 1)) to false
        out += t to (down || carry)
        last = t; carry = false
        return out
    }

    companion object { const val USUAL_BPM = 120.0; const val SPREAD = 0.5 }
}

/** live.py's Meter: bar positions from Beat This!'s downbeats, kept steady. Model habit (Beat This!): its flags
 *  come and go. The meter (3 or 4 beats; 4 gets a head start of 0.6) and phase are those that explain the recent
 *  beats best (older beats weighing less: ×`decay` a beat); another takes over after leading by `margin` for 4 beats
 *  in a row (another meter: 8), or at once when two flags a bar apart agree and the bar start was not flagged.
 *  With `probs`, each beat's downbeat probability p scores: log(q / 0.25) on a bar start, log((1 - q) / 0.75)
 *  elsewhere (q: p kept within 0.02-0.98); without, its flag: +1 on the phase, −0.5 elsewhere. Model habit
 *  (Beat This!): a bar start fewer than `minBar` beats after the last one counted is not counted. With
 *  `firstIsOne`, before the flags say where bars start the first beat is taken as beat 1 of a 4/4 bar, so beats
 *  count from the start; the flags then set the phase. */
class Meter(private val window: Int = 32, private val margin: Double = 1.0, private val hold: Int = 4,
            private val decay: Double = 0.9, private val four: Double = 0.6, probs: Boolean = false,
            private val minBar: Int = 1, private val firstIsOne: Boolean = false) {
    private val flags = ArrayList<Boolean>()
    private val probs: ArrayList<Double>? = if (probs) ArrayList() else null  // each beat's downbeat probability
    private var flagged = 0
    private var probSum = 0.0  // Python's sum(self.probs): the same order, one beat at a time
    var length = 4; private set
    private var phase: Int? = null
    private var challenger: Pair<Int, Int>? = null
    private var challengerBeats = 0
    private var lastStart: Int? = null  // the last beat counted as a bar start

    private fun score(len: Int, ph: Int): Double {
        val n = flags.size
        var s = 0.0
        val ps = probs
        for (i in maxOf(0, n - window) until n) {
            if (ps != null) {
                val q = minOf(maxOf(ps[i], 0.02), 0.98)
                s += (if (i % len == ph) ln(q / BAR_SHARE) else ln((1 - q) / (1 - BAR_SHARE))) * decay.pow(n - 1 - i)
            } else if (flags[i]) s += (if (i % len == ph) 1.0 else -0.5) * decay.pow(n - 1 - i)
        }
        return s + if (len == 4) four else 0.0
    }

    /** One beat (`p`: its downbeat probability, with `probs`): (starts a bar?, beat in bar), or (false, 0) before
     *  the meter is known (without `firstIsOne`). */
    fun add(downbeat: Boolean, p: Double = 0.0): Pair<Boolean, Int> {
        flags += downbeat
        if (downbeat) flagged++
        probs?.let { it += p; probSum += p }
        val i = flags.size - 1
        val ph = phase
        val off = if (ph != null) Math.floorMod(i - ph, length) else 0
        if (downbeat && off != 0 && i >= length && flags[i - length] && !flags[i - off]) {
            phase = i % length; challenger = null  // re-sync on this flag
        } else if (flagged >= 2 || (probs != null && probSum >= 1.0)) {
            var best = 4 to 0; var bs = Double.NEGATIVE_INFINITY; var currentScore = 0.0
            for (n in 3..4) for (q in 0 until n) {
                val s = score(n, q)
                if (s > bs) { best = n to q; bs = s }
                if (n == length && q == ph) currentScore = s
            }
            if (ph == null) { length = best.first; phase = best.second }
            else if (best != (length to ph) && bs - currentScore >= margin) {
                if (best == challenger) challengerBeats++ else { challenger = best; challengerBeats = 1 }
                if (challengerBeats >= hold * (if (best.first != length) 2 else 1)) {  // a new meter: 2× longer
                    length = best.first; phase = best.second; challenger = null
                }
            } else challenger = null
        }
        val start = phase ?: if (firstIsOne) 0 else return false to 0
        val beat = Math.floorMod(i - start, if (phase != null) length else 4) + 1
        if (beat != 1) return false to beat
        lastStart?.let { if (i - it < minBar) return false to beat }  // a bar of one beat: not a new bar
        lastStart = i
        return true to beat
    }

    companion object { const val BAR_SHARE = 0.25 }  // a bar start's share of the beats in 4/4
}

/** live.py's Display with its command-line defaults (`probs` false: --no-probs). `fps`: BTC's frames a second. */
class Display(private val tables: DisplayTables, private val fps: Double, private val probs: Boolean = true,
              private val beatFps: Int = 50,
              private val holdBeats: Int = 2, private val halfBar: Boolean = true, private val earlyFrames: Int = 1,
              private val replaceGuess: Boolean = true, private val predict: Int = 16, private val predictAgree: Int = 2,
              private val predictWins: Boolean = true, private val trace: Boolean = false,
              private val noChordHold: Boolean = true, firstIsOne: Boolean = true) {
    private val names = tables.labels.map { it.name }
    private val labels = HashMap<Int, Int>()  // BTC frame -> label index, as committed
    private val top = HashMap<Int, TopLabels>()  // BTC frame -> its likeliest labels, at its latest write
    private val downs = HashMap<Int, Float>()  // Beat This! frame -> downbeat logit
    private val grid = BeatGrid()
    // bar positions from the downbeats (with probs: decay and margin tuned on its probabilities), and from the
    // first beat, taken as beat 1 until they say where bars start (`firstIsOne`, live.py's default; --bars-wait)
    private val meter = if (probs) Meter(decay = 0.8, margin = 0.5, probs = true, minBar = 2, firstIsOne = firstIsOne)
                        else Meter()
    private var heldNone = false  // the last beat was BTC's no chord, the shown chord held through it (throughNone)
    private val rootMoves = ArrayList<Int>()  // the last two roots shown that differ, oldest first (pullWeights)
    private val beatTimes = ArrayList<Double>()
    private var candidate: String? = null
    private var candidateBeats = 0
    private var candidateStart: Double? = null
    private var newSince: Double? = null
    private var early = false  // the guess came mid-beat (on_step), before its beat was over
    private var guessBeat: Double? = null  // a predicted guess's beat: a beat ending before it doesn't settle it
    private var predictedGuess = false
    private class Past(val start: Double, var label: String?, var root: Int?)
    private val history = ArrayList<Past>()  // the decided chord of each beat (predict)
    private var due: Pair<Double, String?>? = null  // a predicted chord to show at this stream time (on_step)
    private var prev: Double? = null  // the last beat shown
    private var quiet: Double? = null  // stream time the audio went silent
    private var trimmed = 0.0

    /** The decisions since last taken (take), in order. */
    val decisions = ArrayList<Decision>()
    /** The chord on screen (a BTC label), the pending ▷ guess, the last chords decided (oldest first). */
    var shown: String? = null; private set
    var guess: String? = null; private set
    val recent = ArrayList<String>()
    /** Bar and beat in the bar of the newest beat (0 before the meter is known), tempo shown (null: not steady). */
    var bar = 0; private set
    var beatInBar = 0; private set
    var bpm: Double? = null; private set
    /** The key, and each change of the key shown (live.py's key_log). */
    val key = KeyTracker(tables.key)
    val keyLog = ArrayList<KeyShown>()
    /** With `trace` (for the test): each beat's position [time, bar, beat in bar] once bars are counted, and the
     *  chord voted for each beat [start, end, label] before decide(): live.py's dump, its beats and beat_labels; the
     *  key as shown after each beat, where it changed. */
    val bars = ArrayList<Triple<Double, Int, Int>>()
    val votes = ArrayList<Triple<Double, Double, String>>()
    val keyTrace = ArrayList<KeyTrace>()
    /** With `trace`: the beats whose major chord minor_from_probs turned minor, and kept major as a minor key's own major chord. */
    var turnedMinor = 0; private set
    var keptMajor = 0; private set

    fun take(): List<Decision> = decisions.toList().also { decisions.clear() }

    /** The chord as written on screen, its root spelled in the key's scale: "F♯m7", "N.C.". */
    fun pretty(label: String?): String = tables.of(label)?.let { l -> l.root?.let { key.names[it] + l.shown } } ?: "N.C."

    /** The chord's numeral in the key shown (ii7, V7, ♭VII), or "" without a key or a chord (live.py's degree). */
    fun numeral(label: String?): String {
        val l = tables.of(label) ?: return ""
        val root = l.root ?: return ""
        val c = tables.key.choices[key.shown ?: return ""]  // in the scale shown (theory.numeral on key.scale)
        return tables.key.numeral(c.name, tables.between(c.tonic, root), l.quality!!)
    }

    /** One block of audio, as live.py's feed() takes it: `now` the stream time at its end, `samples` its length,
     *  `loudest` its loudest sample, the tracker's new beats, the BTC frames the model step set (null: no step in
     *  this block), and the models' scores written since the last block: BTC frames' likeliest labels
     *  (TopLabels), Beat This!'s downbeat logits by frame. */
    fun block(now: Double, samples: Int, loudest: Double, beats: List<Beat>, frames: Map<Int, Int>?,
              probs: Map<Int, TopLabels> = emptyMap(), downbeats: Map<Int, Float> = emptyMap()) {
        top.putAll(probs)
        downs.putAll(downbeats)
        if (frames != null) labels.putAll(frames)
        for ((bt, down) in beats) for ((t, d) in grid.push(bt, down)) { onBeat(t, d, prev, now); prev = t }
        if (frames != null && earlyFrames > 0) onStep(prev, now, earlyFrames)
        val q = quiet
        if (loudest >= SILENCE) quiet = null
        else if (q == null) quiet = now - samples / SR
        else if (now - q >= QUIET_S) silence(q, now)
        if (now - trimmed >= 10) {  // scores older than 30 s are never read again (live.py's trim)
            labels.keys.removeIf { it < (now - 30) * fps }
            top.keys.removeIf { it < (now - 30) * fps }
            downs.keys.removeIf { it < (now - 30) * beatFps }
            trimmed = now
        }
    }

    private fun record(d: Decision) {
        decisions += d
        if (d.provisional) return
        if (d.newLine || recent.isEmpty()) recent += d.label else recent[recent.size - 1] = d.label
        if (recent.size > 8) recent.removeAt(0)
    }

    private fun labelAt(t: Double): String {
        val g = (t * fps).toInt()
        for (k in g downTo g - 2) labels[k]?.let { return names[it] }  // nearest committed frame at or before t
        return "N"
    }

    /** The first most common value, as Python's Counter.most_common(1). */
    private fun mostCommon(xs: List<Int>): Pair<Int, Int> {
        val counts = LinkedHashMap<Int, Int>()
        for (x in xs) counts[x] = (counts[x] ?: 0) + 1
        var best = xs[0]; var n = 0
        for ((x, c) in counts) if (c > n) { best = x; n = c }
        return best to n
    }

    /** The committed frames over [t0, t1), as live.py's StreamingBand counts them. */
    private fun beatFrames(t0: Double, t1: Double) = ((t0 * fps).toInt()..(t1 * fps).toInt()).filter { it in labels }

    /** The label most frames say over [t0, t1), else label_at (StreamingBand.vote). */
    private fun frameVote(t0: Double, t1: Double): String {
        val got = beatFrames(t0, t1).map { labels[it]!! }
        return if (got.isEmpty()) labelAt((t0 + t1) / 2) else names[mostCommon(got).first]
    }

    /** BTC's probability of each label over [t0, t1): the mean over its frames of their likeliest labels'
     *  probabilities (0 for the others), or null without frames or scores (StreamingBand.beat_probs). */
    private fun beatProbs(t0: Double, t1: Double): DoubleArray? {
        val frames = beatFrames(t0, t1)
        if (frames.isEmpty() || frames.any { it !in top }) return null
        val acc = DoubleArray(names.size)
        for (g in frames) top[g]!!.let { tl -> for (k in tl.index.indices) acc[tl.index[k]] += tl.prob[k].toDouble() }
        for (j in acc.indices) acc[j] /= frames.size
        return acc
    }

    /** Beat This!'s probability that the beat at `t` starts a bar: the sigmoid of its largest downbeat logit within
     *  ±3 frames, 0 without any (StreamingBand.down_prob). */
    private fun downProb(t: Double): Double {
        val g = Math.rint(t * beatFps).toInt()
        val near = (-3..3).mapNotNull { downs[g + it] }
        return if (near.isEmpty()) 0.0 else 1 / (1 + exp(-near.max().toDouble()))
    }

    /** Per label: 1 on the shown chord's root (and for no chord), else the loop's pull of the move from it given the
     *  last change's motion; not on a chord whose notes the shown chord holds (pull_weights). */
    private fun pullWeights(): DoubleArray {
        val w = DoubleArray(names.size) { 1.0 }
        val s = tables.of(shown)
        val from = s?.root ?: return w
        val pull = tables.pull(if (rootMoves.size == 2) tables.motion(rootMoves[0], rootMoves[1]) else null)
        for ((j, l) in tables.labels.withIndex()) {
            val r = l.root ?: continue
            if (r != from && !s.notes.containsAll(l.notes)) w[j] = pull[tables.motion(from, r)]!!
        }
        return w
    }

    /** BTC's chord for the beat [t0, t1) (Display.vote). With `probs`, from the mean of its frames' probabilities: a
     *  label on another root than the shown chord's weighs by the loop's pull; Model habit (BTC): it spreads a
     *  chord's probability over its 7ths and 6ths, so the labels are grouped by root and triad, the group with the
     *  most wins, and its likeliest label is the beat's; an unsure beat (the runner-up has half the winner's
     *  probability or more) takes the predicted chord's root and triad. Else the label most frames say. */
    private fun vote(t0: Double, t1: Double): String {
        val acc = (if (probs) beatProbs(t0, t1) else null) ?: return frameVote(t0, t1)
        val ls = tables.labels
        val w = pullWeights()
        val score = DoubleArray(acc.size) { acc[it] * w[it] }
        fun group(j: Int): Any = ls[j].root?.let { it to ls[j].triad } ?: j  // no chord (N, X): each label alone
        val heard = score.indices.filter { score[it] != 0.0 }
        val sums = LinkedHashMap<Any, Double>()
        for (j in heard) sums[group(j)] = (sums[group(j)] ?: 0.0) + score[j]
        var best: Any? = null; var bs = 0.0
        for ((g, s) in sums) if (best == null || s > bs) { best = g; bs = s }
        var pick = -1
        for (j in heard) if (group(j) == best && (pick < 0 || score[j] > score[pick])) pick = j
        if (predict > 0) {
            val sorted = acc.sortedDescending()
            val got = if (sorted[1] >= UNSURE * sorted[0]) predicted() else null
            val k = got?.second?.let { names.indexOf(it) } ?: -1
            if (k >= 0) {
                val same = acc.indices.filter { ls[it].root != null && ls[it].root == ls[k].root && ls[it].triad == ls[k].triad }
                if (k != pick && same.isNotEmpty()) pick = same.reduce { a, b -> if (acc[b] > acc[a]) b else a }
            }
        }
        return names[pick]
    }

    /** Model habit (BTC): its major chord for the beat [t0, t1) shown as the minor chord on its root when its
     *  probability of the minor labels there is at least MINOR_SHARE of the major ones' (its likeliest minor
     *  label); only once a key is shown, and not a chord major in a minor key's own scales (minor_from_probs:
     *  its ♭III, V, ♭VI and ♭VII). */
    private fun minorFromProbs(label: String, t0: Double, t1: Double): String {
        val l = tables.of(label)
        val root = l?.root ?: return label
        val scale = tables.key.choices[key.choice ?: return label]
        if (l.triad != "maj") return label
        if (root in scale.keepsMajor) { if (trace) keptMajor++; return label }
        val acc = beatProbs(t0, t1) ?: return label
        val ls = tables.labels
        val minors = acc.indices.filter { ls[it].root == root && ls[it].triad == "min" }
        val majors = acc.indices.filter { ls[it].root == root && ls[it].triad == "maj" }
        val pMinor = npSum(minors.map { acc[it] }); val pMajor = npSum(majors.map { acc[it] })
        if (pMinor <= 0 || pMinor / maxOf(pMajor, 1e-9) < MINOR_SHARE) return label
        if (trace) turnedMinor++
        return names[minors.reduce { a, b -> if (acc[b] > acc[a]) b else a }]
    }

    /** Same root and triad kind (C, Cmaj7, C6...). */
    private fun sameTriad(a: String?, b: String?): Boolean {
        val pa = tables.of(a); val pb = tables.of(b)
        return pa?.root != null && pb?.root != null && pa.root == pb.root && pa.kind == pb.kind
    }

    /** `a` has more chord tones than `b` (Cmaj7 than C). */
    private fun richer(a: String?, b: String?) = (tables.of(a)?.tones ?: 0) > (tables.of(b)?.tones ?: 0)

    /** The chord shown after this beat (starting at `t`): a new chord replaces the shown one at a bar start (or
     *  beat 3 of 4/4), or once it has won holdBeats beats in a row. Model habit (BTC): it hears the 7th or 6th on
     *  some beats and not others, so the same chord without the shown one, or with another, keeps the shown name. */
    private fun decide(l: String, barStart: Boolean, t: Double): String {
        var label = l
        val s = shown
        if (s != null && sameTriad(label, s) && !richer(label, s)) label = s
        if (label == s) { candidate = null; candidateBeats = 0; return s }
        if (label == candidate) candidateBeats++ else { candidate = label; candidateBeats = 1; candidateStart = t }
        if (s == null || barStart || candidateBeats >= holdBeats) {
            newSince = candidateStart  // the new chord began on its first beat
            candidate = null; candidateBeats = 0
            return label
        }
        return s
    }

    private fun steadyBpm(): Double? {
        // Tempo once the last 8 beats are steady (spread under 10% of the median gap); above 200 bpm it is almost
        // always eighth notes taken as beats, so it is shown halved
        val gaps = beatTimes.takeLast(9).zipWithNext { a, b -> b - a }
        if (gaps.size < 8) return null
        val mean = npSum(gaps) / gaps.size
        val std = sqrt(npSum(gaps.map { (it - mean) * (it - mean) }) / gaps.size)
        val med = median(gaps)
        if (std >= 0.1 * med) return null
        val bpm = 60 / med
        return if (bpm > 200) bpm / 2 else bpm
    }

    /** A beat at `t` from BeatGrid; `prevT` the one before; `now` the stream time. The chord decided is that of
     *  the beat that just ended ([prevT, t)), with that beat's bar position. */
    private fun onBeat(t: Double, downbeat: Boolean, prevT: Double?, now: Double) {
        val endedInBar = beatInBar
        val (starts, inBar) = meter.add(downbeat, if (probs) downProb(t) else 0.0)
        beatInBar = inBar
        if (starts || (beatInBar != 0 && bar == 0)) bar++
        if (trace && bar != 0) bars += Triple(t, bar, beatInBar)
        val label = if (prevT == null) labelAt(t) else vote(prevT, t)
        tables.of(label)?.let { l -> l.root?.let { key.addBeat(l.notes, it, l.kind, t) } }
        key.choice?.let { c ->
            val ch = tables.key.choices[c]
            val change = KeyShown(t, ch.tonic, ch.name, key.scale.sorted())  // the scale chosen, the notes shown
            if (keyLog.lastOrNull()?.copy(time = t) != change) keyLog += change
        }
        beatTimes += t
        if (beatTimes.size > 64) beatTimes.removeAt(0)
        bpm = steadyBpm()
        if (prevT != null) {
            if (trace) votes += Triple(prevT, t, label)
            val held = throughNone(label)
            decideBeat(if (probs) minorFromProbs(held, prevT, t) else held, endedInBar, prevT, t, now)
            if (predict > 0) predictNext(t, now)
        }
        val root = tables.of(shown)?.root
        if (probs && root != null && rootMoves.lastOrNull() != root) {
            rootMoves += root
            if (rootMoves.size > 2) rootMoves.removeAt(0)
        }
        if (trace) {
            val k = KeyTrace(t, key.tonality(), key.names, numeral(shown))
            if (keyTrace.lastOrNull()?.copy(time = t) != k) keyTrace += k
        }
    }

    /** The chord to decide for a beat whose vote is `label` (through_none). Model habit (BTC): it says no chord on
     *  beats where instruments clearly play. With `noChordHold` the shown chord stays until a new one wins, and only
     *  silence shows N.C.; the key keeps BTC's label, and the history the predictions read takes the beat as no
     *  chord (heldNone). */
    private fun throughNone(label: String): String {
        val s = shown
        heldNone = noChordHold && tables.of(label)?.root == null && s != null && tables.of(s)?.root != null
        return if (heldNone) s!! else label
    }

    /** on_beat's decision for the beat [prevT, t), whose position in the bar was `endedInBar`. */
    private fun decideBeat(label: String, endedInBar: Int, prevT: Double, t: Double, now: Double) {
        val old = shown
        val half = halfBar && endedInBar == 3 && meter.length == 4
        val decided = decide(label, endedInBar == 1 || half, prevT)
        // A guess about a later beat than this one (a predicted chord): this beat's vote doesn't settle it
        val later = guessBeat.let { it != null && it > (prevT + t) / 2 }
        var change: Triple<String, Boolean, Boolean>? = null  // (label, provisional, new line) shown this beat
        if (decided != old) {
            shown = decided
            change = Triple(decided, false, !(old != null && sameTriad(old, decided)))  // a 7th added rewrites the line
            clearGuess()
        } else if (later) {
            // the guess stays
        } else if (early && candidate == guess) {
            early = false  // the beat of a mid-beat guess agrees: still a guess until the next one
        } else if (guess != null && replaceGuess && candidate != guess && guessable(candidate)) {
            change = Triple(candidate!!, true, false)  // another new chord: the newer guess
            guess = candidate; early = false; guessBeat = null; predictedGuess = false
        } else if (guess != null) {  // the guess was not confirmed: back to the shown chord
            change = Triple(decided, false, false)
            clearGuess()
        } else if (guessable(candidate)) {
            change = Triple(candidate!!, true, false)  // a new chord's first beat: a guess
            guess = candidate
        }
        if (predict > 0) {
            val root = tables.of(shown)?.root
            // a chord held through no chord (throughNone) goes in as heard: no chord
            history += if (heldNone) Past(prevT, "N", null) else Past(prevT, shown, root)
            if (history.size > 2048) history.removeAt(0)
            val since = newSince
            if (decided != old && since != null) {  // the new chord from its first beat
                for (h in history.asReversed()) {
                    if (h.start < since - 1e-6) break
                    h.label = decided; h.root = root
                }
            }
        }
        change?.let { (name, provisional, new) -> record(Decision(prevT, name, new, now, provisional, tables.of(name)?.shown)) }
    }

    private fun clearGuess() { guess = null; early = false; guessBeat = null; predictedGuess = false }

    /** A new chord a ▷ guess may show (guessable): not no chord while it is held (the beat won't show it). */
    private fun guessable(label: String?) = label != null && !(noChordHold && tables.of(label)?.root == null)

    /** Each model step: a ▷ guess before the beat in progress is over, once BTC's newest `frames` committed
     *  frames mostly (75%) say a new chord; or a predicted chord whose beat has come. */
    private fun onStep(lastBeat: Double?, now: Double, frames: Int) {
        val s = shown
        if (lastBeat == null || s == null) return
        due?.let { (beat, predicted) -> if (now >= beat) { due = null; offerPrediction(predicted, beat, now) } }
        if (guess != null && (if (predictedGuess) predictWins else !replaceGuess)) return
        val newest = labels.keys.maxOrNull() ?: return
        val got = (newest - frames + 1..newest).mapNotNull { labels[it] }
        if (got.size < frames) return
        val (index, count) = mostCommon(got)
        val label = names[index]
        if (count < 0.75 * got.size || tables.of(label)?.root == null) return
        if (sameTriad(label, s) && !richer(label, s)) return  // the shown chord, as decide() would keep it
        if (label == s || label == guess) return
        showGuess(label, lastBeat, now, false)
    }

    private fun showGuess(label: String, beat: Double, now: Double, predicted: Boolean) {
        guess = label; early = true; predictedGuess = predicted
        guessBeat = if (predicted) beat else null
        record(Decision(beat, label, false, now, true, tables.of(label)?.shown))
    }

    /** The chords that followed the last `predictAgree` times the decided roots of the last `predict` beats came,
     *  if they agree: (the beat just decided, the beat in progress, the next), or null. */
    private fun predicted(): Triple<String?, String?, String?>? {
        val n = predict
        val roots = history.map { it.root }
        if (roots.size < n + 2) return null
        val context = roots.subList(roots.size - n, roots.size)
        if (null in context) return null
        val found = ArrayList<Int>()  // where the matches end, latest first
        for (m in roots.size - 2 downTo n) {
            if (roots.subList(m - n, m) == context) { found += m; if (found.size == predictAgree) break }
        }
        if (found.size < predictAgree || found.map { roots[it] to roots[it + 1] }.toSet().size > 1) return null
        val m = found[0]
        return Triple(history[m - 1].label, history[m].label, history[m + 1].label)
    }

    /** A predicted chord for the beat starting at `beat`, shown as a guess if it is another root than the shown
     *  chord's; a pending guess from BTC's frames stays unless predictWins. */
    private fun offerPrediction(label: String?, beat: Double, now: Double) {
        val a = tables.of(label)?.root ?: return
        if (label == guess || tables.of(shown)?.root == a) return
        if (guess != null && !predictedGuess && !predictWins) return
        showGuess(label!!, beat, now, true)
    }

    /** At the beat starting at `t`: show the chord predicted for it, and schedule the next one a period on. */
    private fun predictNext(t: Double, now: Double) {
        due = null
        val (before, current, following) = predicted() ?: return
        fun root(x: String?) = tables.of(x)?.root
        if (root(current) != root(before)) offerPrediction(current, t, now)
        val period = grid.period() ?: if (beatTimes.size > 1) median(beatTimes.takeLast(9).zipWithNext { a, b -> b - a }) else null
        if (period != null && period != 0.0 && root(following) != root(current)) due = (t + period) to following
    }

    /** Silent since `since`: no chord from then, without waiting for a beat (there are none in silence). */
    private fun silence(since: Double, now: Double) {
        if (tables.of(shown)?.root == null) return
        shown = "N"; candidate = null; candidateBeats = 0
        clearGuess()
        due = null
        record(Decision(since, "N", true, now, false, null))
    }

    companion object {
        const val SR = 22050.0
        // live.py's SILENCE, QUIET_S: audio whose loudest sample stays under -80 dB for a second is a pause
        const val SILENCE = 1e-4
        const val QUIET_S = 1.0
        const val UNSURE = 0.5  // vote: a beat whose runner-up label has this share of the winner's probability
        const val MINOR_SHARE = 0.15  // minor_from_probs: the minor labels' share of the major ones' that turns it

        fun median(xs: List<Double>): Double {
            val s = xs.sorted()
            return if (s.size % 2 == 1) s[s.size / 2] else (s[s.size / 2 - 1] + s[s.size / 2]) / 2
        }

        /** A sum in NumPy's order (pairwise: 8 running sums from 8 values on), so that np.std is matched exactly. */
        fun npSum(xs: List<Double>): Double = npSum(xs.toDoubleArray())

        fun npSum(xs: DoubleArray): Double {
            if (xs.size < 8) return xs.fold(0.0) { a, b -> a + b }
            val r = DoubleArray(8) { xs[it] }
            var i = 8
            while (i + 8 <= xs.size) { for (k in 0 until 8) r[k] += xs[i + k]; i += 8 }
            var s = ((r[0] + r[1]) + (r[2] + r[3])) + ((r[4] + r[5]) + (r[6] + r[7]))
            while (i < xs.size) s += xs[i++]
            return s
        }
    }
}
