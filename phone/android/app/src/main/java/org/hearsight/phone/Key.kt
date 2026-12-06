// The key band mode shows, in Kotlin: a copy of the estimation in hearsight's KeyTracker (harmony.py) as live.py
// runs it (Display.on_beat feeds it each beat's chord), checked against the PC's key_log by the JVM test.
//
// It holds no music theory of its own: what the keys, scales and chords are comes from display_tables.json's
// "key" (KeyTables, written by phone/display_ref.py from hearsight's own code): the key profiles, which chords count
// for each key, which chord can be the music's home, the scales weighed on a tonic and what they cost, the notes,
// spelling and tonality text of each scale shown, and the numerals. What is here is the estimation: the decaying
// counts, the scores and the timers.
//
// Each beat: the notes of its chord add to a decaying histogram (and to the session's total), its root and kind
// to a decaying count of chords. Every key is scored: the correlation of the histogram with its Krumhansl-Kessler
// profile, plus the share of the chords it has (a chord counts once per role: in the key, its tonic chord, its
// dominant), plus 0.15 when the first chord was its tonic chord. The best is the estimate. The first key is shown
// once 8 s of music agree on an estimate for 3 s; another replaces it once it leads by 0.1 for 15 s in a row. With
// the key, a scale is chosen on its tonic (or on the music's home chord when the first chord dwells: E Phrygian
// dominant, not A minor): the one that best covers the session's notes once the noise is taken off (inside less
// outside, less each scale note not heard as evidence grows, less the scale's cost); a better one replaces it after
// 15 s. Before a key, the notes are named from the major scale that best covers them.
//
// Exact to the bit, as the test needs: NumPy's sums (Display.npSum) and np.corrcoef's dot products, which OpenBLAS
// runs on the PC as fused multiply-adds in order (an exact product added each time: Math.fma, or BigDecimal
// where the phone's Android has no Math.fma).
package org.hearsight.phone

import org.json.JSONArray
import org.json.JSONObject
import java.math.BigDecimal
import kotlin.math.exp
import kotlin.math.sqrt

/** What the key tracker reads from music theory: display_tables.json's "key" (phone/display_ref.py, key_tables). */
class KeyTables(val keys: List<Key>, val choices: List<Choice>, val parents: List<Parent>, val names: List<String>,
                private val numerals: Map<String, List<Map<String, String>>>, val floor: Double, val unused: Double,
                val fullEvidenceS: Double) {
    /** A key, in the order the tracker scores them: its tonic, minor or not, key profile; per chord kind and root,
     *  how many times that chord counts for the key; its tonic chord (root, kind); per chord kind and root, null if
     *  the chord can't be the music's home in this key, else whether that home is minor; the scales weighed on this
     *  tonic and quality, in order. */
    class Key(val tonic: Int, val minor: Boolean, val profile: DoubleArray, val fit: Map<String, IntArray>,
              val tonicChord: Pair<Int, String>, val home: Map<String, List<Boolean?>>, val choose: List<Candidate>)
    /** A scale weighed: the choice it would be, its cost, the notes that must both be heard, whether it is the
     *  key's own scale (it wins a tie). */
    class Candidate(val choice: Int, val cost: Double, val both: IntArray, val own: Boolean)
    /** A scale that can be chosen: tonic, name, notes (rising from the lowest note), the choice whose notes are
     *  shown when it is chosen for a minor key (scales.shown: the natural minor for the minor family, else itself),
     *  the roots whose major chord minor_from_probs keeps major when the scale is minor (♭III, V, ♭VI, ♭VII; none
     *  for a major one), and its spelling with each key (an index per key). */
    class Choice(val tonic: Int, val name: String, val notes: IntArray, val shownMinor: Int, val keepsMajor: IntArray,
                 val byKey: IntArray, val spellings: List<Spelling>)
    /** The names of the notes and the tonality text ("A minor"). */
    class Spelling(val names: List<String>, val tonality: String)
    /** The major scale on a note: its notes, accidentals, the names it spells. */
    class Parent(val notes: IntArray, val accidentals: Int, val names: List<String>)

    fun key(tonic: Int, minor: Boolean): Int = keys.indexOfFirst { it.tonic == tonic && it.minor == minor }

    /** The numeral of a chord of `quality` whose root is `distance` above the tonic of scale `name`. */
    fun numeral(name: String, distance: Int, quality: String): String = numerals.getValue(name)[distance].getValue(quality)

    companion object {
        private fun ints(a: JSONArray) = IntArray(a.length()) { a.getInt(it) }
        private fun strings(a: JSONArray) = List(a.length()) { a.getString(it) }

        fun read(o: JSONObject): KeyTables {
            val keys = o.getJSONArray("keys").let { a ->
                List(a.length()) { i ->
                    val k = a.getJSONObject(i)
                    val fit = k.getJSONObject("fit").let { f -> f.keys().asSequence().associateWith { ints(f.getJSONArray(it)) } }
                    val home = k.getJSONObject("home").let { h ->
                        h.keys().asSequence().associateWith { kind ->
                            h.getJSONArray(kind).let { r -> List(r.length()) { if (r.isNull(it)) null else r.getBoolean(it) } }
                        }
                    }
                    val tc = k.getJSONArray("tonic_chord")
                    val choose = k.getJSONArray("choose").let { c ->
                        List(c.length()) {
                            val x = c.getJSONObject(it)
                            Candidate(x.getInt("choice"), x.getDouble("cost"), ints(x.getJSONArray("both")), x.getBoolean("own"))
                        }
                    }
                    val p = k.getJSONArray("profile")
                    Key(k.getInt("tonic"), k.getBoolean("minor"), DoubleArray(p.length()) { p.getDouble(it) }, fit,
                        tc.getInt(0) to tc.getString(1), home, choose)
                }
            }
            val choices = o.getJSONArray("choices").let { a ->
                List(a.length()) { i ->
                    val c = a.getJSONObject(i)
                    val sp = c.getJSONArray("spellings").let { s ->
                        List(s.length()) { Spelling(strings(s.getJSONObject(it).getJSONArray("names")), s.getJSONObject(it).getString("tonality")) }
                    }
                    Choice(c.getInt("tonic"), c.getString("name"), ints(c.getJSONArray("notes")), c.getInt("shown_minor"),
                        ints(c.getJSONArray("keeps_major")), ints(c.getJSONArray("by_key")), sp)
                }
            }
            val parents = o.getJSONArray("parents").let { a ->
                List(a.length()) {
                    val p = a.getJSONObject(it)
                    Parent(ints(p.getJSONArray("notes")), p.getInt("accidentals"), strings(p.getJSONArray("names")))
                }
            }
            val numerals = o.getJSONObject("numerals").let { n ->
                n.keys().asSequence().associateWith { name ->
                    n.getJSONArray(name).let { rows ->
                        List(rows.length()) { d -> rows.getJSONObject(d).let { q -> q.keys().asSequence().associateWith { q.getString(it) } } }
                    }
                }
            }
            val s = o.getJSONObject("scale_score")
            return KeyTables(keys, choices, parents, strings(o.getJSONArray("names")), numerals, s.getDouble("floor"),
                s.getDouble("unused"), s.getDouble("full_evidence_s"))
        }
    }
}

/** A change of the key shown, as live.py's key_log: the beat's time, the scale's tonic, name and notes. */
data class KeyShown(val time: Double, val tonic: Int, val scale: String, val notes: List<Int>)

/** harmony.KeyTracker's estimation with its defaults: notes and chords decay with `tau` (s); the first key after
 *  `settle` s of music whose estimate held `agree` s; another once it leads by `switchMargin` for `switch` s, and a
 *  better scale for the key after `switch` s too. */
class KeyTracker(private val tables: KeyTables, private val tau: Double = 60.0, private val settle: Double = 8.0,
                 private val agree: Double = 3.0, private val switch: Double = 15.0,
                 private val switchMargin: Double = 0.1) {
    private val size = tables.parents.size  // notes on the clock
    private val hist = DoubleArray(size)  // decaying, for the key
    private val total = DoubleArray(size)  // the whole session, for the scale
    private val chords = LinkedHashMap<Pair<Int, String>, Double>()  // (root, kind) -> decaying beat count, in order first heard
    private var firstChord: Pair<Int, String>? = null  // music often starts on its tonic chord
    private var time = 0.0
    private var start: Double? = null  // the first beat with music
    private var estimate: Int? = null
    private var estimateSince: Double? = null
    /** The key shown (an index of KeyTables.keys), or null before one is. */
    var key: Int? = null; private set
    private var challenger: Int? = null
    private var challengerSince: Double? = null
    /** Changes of the key after the first. */
    var changes = 0; private set
    /** The scale shown with the key (an index of KeyTables.choices), and its spelling: fixed with the key. */
    var choice: Int? = null; private set
    /** The choice whose notes are shown (scales.shown): the natural minor for one of the minor family chosen for a
     *  minor key (KeyTracker.choice_minor: the key's, or the home chord's), else the choice itself. */
    var shown: Int? = null; private set
    private var spelling: KeyTables.Spelling? = null
    private var setChallenger: Int? = null
    private var setChallengerSince: Double? = null
    // np.corrcoef's view of each key profile: its values less their mean, and the sum of their squares / (n - 1)
    private val profiles = tables.keys.map { centred(it.profile) }
    private val spread = profiles.map { dot(it, it) * (1.0 / (size - 1)) }

    /** One beat: the notes of its chord, its root and kind (null: no say on the key, as an augmented triad), at `t`. */
    fun addBeat(notes: Collection<Int>, root: Int, kind: String?, t: Double) {
        decay(t)
        for (pc in notes) { hist[pc] += 1.0; total[pc] += 1.0 }
        if (kind != null) {
            val c = root to kind
            chords[c] = (chords[c] ?: 0.0) + 1.0
            if (firstChord == null) firstChord = c
        }
        if (start == null && notes.isNotEmpty()) start = t
        update(t)
    }

    /** The scale's tonic and name as shown: "A minor", "E Phrygian dominant"; null before a key. */
    fun tonality(): String? = if (key != null) spelling?.tonality else null

    /** The names of the notes: the shown scale's spelling; before a key, from the major scale that best covers the
     *  notes heard (fewer accidentals on a tie). */
    val names: List<String> get() = spelling?.names ?: bestParent()?.names ?: tables.names

    /** The shown scale's notes (a minor key's family as the natural minor's seven), or none before a key. */
    val scale: List<Int> get() = shown?.let { tables.choices[it].notes.toList() } ?: emptyList()

    private fun decay(t: Double) {
        if (t <= time) return
        val f = exp(-(t - time) / tau)
        for (i in hist.indices) hist[i] *= f
        for (e in chords.entries) e.setValue(e.value * f)
        time = t
    }

    private fun update(t: Double) {
        if (Display.npSum(hist) < 3) return
        val mine = centred(hist)
        val own = dot(mine, mine) * (1.0 / (size - 1))
        val scores = DoubleArray(tables.keys.size) { correlation(mine, own, it) + chordFit(it) }
        var best = 0
        for (k in scores.indices) if (scores[k] > scores[best]) best = k
        if (best != estimate) { estimate = best; estimateSince = t }
        val shown = key
        if (shown == null) {
            // The first key: enough music, and the estimate has held for a while
            if (t - start!! >= settle && t - estimateSince!! >= agree) commit(best)
            return
        }
        if (best != shown && scores[best] - scores[shown] > switchMargin) {
            val since = challengerSince
            if (best != challenger) { challenger = best; challengerSince = t }
            else if (since != null && t - since >= switch) { commit(best); challenger = null; changes++ }
            return
        }
        challenger = null
        // The same key: its scale may still be corrected, by the same rule
        val better = choose(shown)
        if (better != choice) {
            val since = setChallengerSince
            if (better != setChallenger) { setChallenger = better; setChallengerSince = t }
            else if (since != null && t - since >= switch) { show(better); setChallenger = null }
        } else setChallenger = null
    }

    /** np.corrcoef(hist, profile)[0, 1], clipped to [-1, 1]. */
    private fun correlation(mine: DoubleArray, own: Double, k: Int): Double {
        val c = dot(mine, profiles[k]) * (1.0 / (size - 1))
        return minOf(maxOf(c / sqrt(own) / sqrt(spread[k]), -1.0), 1.0)
    }

    /** The share of the chords heard that the key has (each once per role it has), plus the first chord's bonus. */
    private fun chordFit(k: Int): Double {
        var sum = 0.0
        for (w in chords.values) sum += w
        if (sum < 2) return 0.0
        val key = tables.keys[k]
        var fit = 0.0
        for ((c, w) in chords) repeat(key.fit.getValue(c.second)[c.first]) { fit += w }
        fit /= sum
        if (firstChord == key.tonicChord) fit += FIRST_CHORD
        return fit
    }

    private fun commit(k: Int) {
        key = k
        show(choose(k))
        setChallenger = null
    }

    /** (root, minor) of the chord the music rests on when it is not the key's tonic: the first chord, heard HOME_SHARE
     *  times more than any other, if the tables let it be a home in this key. */
    private fun home(): Pair<Int, Boolean>? {
        val k = key ?: return null
        val first = firstChord ?: return null
        var top: Map.Entry<Pair<Int, String>, Double>? = null
        for (e in chords.entries) if (top == null || e.value > top.value) top = e  // the first heard of the most heard
        top ?: return null
        var runnerUp = 0.0
        var any = false
        for (e in chords.entries) if (e !== top && (!any || e.value > runnerUp)) { runnerUp = e.value; any = true }
        if (top.key != first) return null
        val minor = tables.keys[k].home[top.key.second]?.get(top.key.first) ?: return null
        return if (top.value >= HOME_SHARE * runnerUp) top.key.first to minor else null
    }

    /** The scale shown with key `k`: on its tonic (or the home chord's root), the one that best covers the session's
     *  notes (scales.choose). */
    private fun choose(k: Int): Int {
        val share = shares()
        val (tonic, minor) = home() ?: (tables.keys[k].tonic to tables.keys[k].minor)
        val heard = start?.let { time - it } ?: 0.0
        val clean = denoise(share)
        var best = -1; var bestScore = 0.0; var bestOwn = false
        for (c in tables.keys[tables.key(tonic, minor)].choose) {
            if (!c.both.all { clean[it] >= tables.floor }) continue
            val s = score(clean, c, heard)
            if (best < 0 || s > bestScore || (s == bestScore && c.own && !bestOwn)) { best = c.choice; bestScore = s; bestOwn = c.own }
        }
        return best
    }

    /** scales.score: share inside less share outside, less UNUSED per scale note not heard (weighed by how much music
     *  was heard), less the scale's cost. */
    private fun score(clean: DoubleArray, c: KeyTables.Candidate, heard: Double): Double {
        val notes = tables.choices[c.choice].notes
        var inside = 0.0
        var unused = 0
        for (pc in notes) inside += clean[pc]
        for (pc in notes) if (clean[pc] < tables.floor) unused++
        val evidence = minOf(1.0, heard / tables.fullEvidenceS)
        return inside - (1 - inside) - tables.unused * evidence * unused - c.cost
    }

    /** scales.denoise: every note less the mean of the NOISE_NOTES least heard (the transcription's noise),
     *  normalised. */
    private fun denoise(share: DoubleArray): DoubleArray {
        val least = share.sorted()
        var noise = 0.0
        for (i in 0 until NOISE_NOTES) noise += least[i]
        noise /= NOISE_NOTES
        val clean = DoubleArray(share.size) { maxOf(share[it] - noise, 0.0) }
        val sum = maxOf(Display.npSum(clean), 1e-9)
        return DoubleArray(clean.size) { clean[it] / sum }
    }

    private fun shares(): DoubleArray {
        val sum = maxOf(Display.npSum(total), 1e-9)
        return DoubleArray(total.size) { total[it] / sum }
    }

    private fun show(c: Int) {
        choice = c
        val k = key!!
        val ch = tables.choices[c]
        val minor = home()?.second ?: tables.keys[k].minor  // as choose() reads it
        shown = if (minor) ch.shownMinor else c
        spelling = ch.spellings[ch.byKey[k]]
    }

    /** The major scale whose notes best cover the notes heard (fewer accidentals on a tie), or null. */
    private fun bestParent(): KeyTables.Parent? {
        val share = shares()
        if (Display.npSum(share) == 0.0) return null
        var best: KeyTables.Parent? = null; var bestFit = 0.0
        for (p in tables.parents) {
            var inside = 0.0
            var outside = 0.0
            for (pc in p.notes) inside += share[pc]
            for (pc in share.indices) if (pc !in p.notes) outside += share[pc]
            val fit = inside - outside
            if (best == null || fit > bestFit || (fit == bestFit && p.accidentals < best.accidentals)) { best = p; bestFit = fit }
        }
        return best
    }

    companion object {
        const val FIRST_CHORD = 0.15  // the key whose tonic chord came first gets this much more
        const val HOME_SHARE = 1.5  // the home chord: the first chord, heard this many times more than any other
        const val NOISE_NOTES = 3  // scales.denoise: the notes least heard give the noise

        private fun centred(x: DoubleArray): DoubleArray {
            val mean = Display.npSum(x) / x.size
            return DoubleArray(x.size) { x[it] - mean }
        }

        // OpenBLAS's dot product on the PC: one fused multiply-add per term, in order
        private val hasFma = try { Math::class.java.getMethod("fma", Double::class.java, Double::class.java, Double::class.java); true }
            catch (e: NoSuchMethodException) { false }

        @Suppress("NewApi")
        private fun fma(a: Double, b: Double, c: Double): Double =
            if (hasFma) Math.fma(a, b, c) else BigDecimal(a).multiply(BigDecimal(b)).add(BigDecimal(c)).toDouble()

        private fun dot(a: DoubleArray, b: DoubleArray): Double {
            var s = 0.0
            for (i in a.indices) s = fma(a[i], b[i], s)
            return s
        }
    }
}
