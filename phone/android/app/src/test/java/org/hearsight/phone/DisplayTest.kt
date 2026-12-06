// The Kotlin copy of band mode's display (Display.kt, Key.kt) against the PC's: phone/display_ref.py runs
// models/band/live.py on the rendered clips with the phone's settings and saves its steps (per block: stream
// time, loudest sample, the tracker's new beats, the BTC frames set), the models' scores as they were written
// (BTC's 8 likeliest labels per frame, Beat This!'s logits), and what the display showed. Fed the same, the copy
// must show the same chords at the same beats and stream times, field for field, count the same bars, vote the
// same chord for every beat, show the same key from the same beat (key_log), and after every beat the same
// tonality, note names and numeral of the chord shown (replay.py's trace, <song>.keys.json).
// The display is checked as live.py shows it, with --no-probs, and on the same steps with harder scores
// (make_noisy: unsure beats, minor labels, noisy downbeats, which the clean rendered clips seldom give). Broader,
// when display_ref.py --more made them: the rendered band songs (out/phone/display/rendered, a line per song) and
// the real recordings (out/phone/display/real, totals only), replayed at the settings they were captured with.
// Also checked: live.py's top_labels (float16 rounding) and beat peak-picking.
//
//   gradle testReleaseUnitTest    (phone/android; reads out/phone/display, skipped when it is missing)
package org.hearsight.phone

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.File

class DisplayTest {
    private val dir = File(System.getProperty("displayRef") ?: "out/phone/display")
    private val songs = listOf("rock-C", "jazz-iiVI")

    private fun file(name: String) = File(dir, name).also { assumeTrue("no $it: run phone/display_ref.py", it.exists()) }
    private fun json(name: String) = file(name).readText()
    private fun opt(o: JSONObject, k: String): Any? = if (o.isNull(k)) null else o.get(k)
    private val tables by lazy { DisplayTables.read(json("display_tables.json")) }

    @Test
    fun tablesHoldBtcLabels() {
        val names = JSONObject(json("rock-C.steps.json")).getJSONArray("labels")
        assertEquals(List(names.length()) { names.getString(it) }, tables.labels.map { it.name })
        val display = Display(tables, 10.0)
        assertEquals("F♯m7", display.pretty("F#:min7"))  // no key yet: sharps
        assertEquals("N.C.", display.pretty("N"))
        assertEquals("", display.numeral("F#:min7"))
    }

    @Test
    fun topLabels() {
        val cases = JSONArray(json("top_labels.json"))
        for (i in 0 until cases.length()) {
            val c = cases.getJSONObject(i)
            val p = c.getJSONArray("p").let { a -> FloatArray(a.length()) { a.getDouble(it).toFloat() } }
            val got = DisplayTables.topLabels(p)
            assertArrayEquals("case $i", c.getJSONArray("top").let { a -> IntArray(a.length()) { a.getInt(it) } }, got.index)
            assertArrayEquals("case $i", c.getJSONArray("prob").let { a -> FloatArray(a.length()) { a.getDouble(it).toFloat() } }, got.prob, 0f)
        }
        println("top_labels: ${cases.length()} of ${cases.length()} frames as in Python")
    }

    @Test
    fun beats() {
        for (song in songs) {
            val steps = JSONObject(json("$song.steps.json")).getJSONArray("steps")
            val writes = JSONObject(json("$song.writes.json")).getJSONArray("beats")
            val beat = HashMap<Int, Float>(); val down = HashMap<Int, Float>()
            val picker = BeatPicker(50, 15)
            var w = 0; var n = 0
            for (k in 0 until steps.length()) {
                val s = steps.getJSONArray(k)
                if (s.isNull(3)) continue
                while (w < writes.length() && writes.getJSONArray(w).getInt(0) == k) {
                    val x = writes.getJSONArray(w++)
                    beat[x.getInt(1)] = x.getDouble(2).toFloat(); down[x.getInt(1)] = x.getDouble(3).toFloat()
                }
                val received = Math.rint(s.getDouble(0) * 22050).toInt()
                val got = picker.pick(beat, down, Math.rint(received / 22050.0 * 50).toInt(), BeatPicker.hopB(6144, 22050, 50))
                val want = beatsOf(s.getJSONArray(2))
                assertEquals("$song, block $k", want, got)
                n += want.size
            }
            println("$song: $n beats of $n picked as in Python")
        }
    }

    private fun beatsOf(b: JSONArray) = List(b.length()) { b.getJSONArray(it).getDouble(0) to b.getJSONArray(it).getBoolean(1) }

    /** A song's steps and scores (in `set`, a folder of the reference) fed to a Display as replay.py feeds them;
     *  returns it and the time it took (ns). */
    private fun feed(song: String, probs: Boolean, set: String = ""): Pair<Display, Long> {
        val ref = JSONObject(json("$set$song.steps.json"))
        val writes = JSONObject(json("$set$song.writes.json"))
        val display = Display(tables, ref.getDouble("fps"), probs, trace = true)
        // The inputs first, so that only the display is timed
        val steps = ref.getJSONArray("steps")
        val frameWrites = writes.getJSONArray("frames"); val beatWrites = writes.getJSONArray("beats")
        var fw = 0; var bw = 0
        val blocks = (0 until steps.length()).map { k ->
            val s = steps.getJSONArray(k)
            val top = HashMap<Int, TopLabels>(); val downs = HashMap<Int, Float>()
            while (fw < frameWrites.length() && frameWrites.getJSONArray(fw).getInt(0) <= k) {
                val x = frameWrites.getJSONArray(fw++)
                val idx = x.getJSONArray(2); val p = x.getJSONArray(3)
                top[x.getInt(1)] = TopLabels(IntArray(idx.length()) { idx.getInt(it) }, FloatArray(p.length()) { p.getDouble(it).toFloat() })
            }
            while (bw < beatWrites.length() && beatWrites.getJSONArray(bw).getInt(0) <= k) {
                val x = beatWrites.getJSONArray(bw++)
                downs[x.getInt(1)] = x.getDouble(3).toFloat()
            }
            val frames = if (s.isNull(3)) null else s.getJSONArray(3).let { c ->
                (0 until c.length()).associate { c.getJSONArray(it).getInt(0) to c.getJSONArray(it).getInt(1) } }
            listOf(s.getDouble(0), s.getDouble(1), beatsOf(s.getJSONArray(2)), frames, top, downs)
        }
        var last = 0.0
        val t0 = System.nanoTime()
        for (b in blocks) {
            val now = b[0] as Double
            @Suppress("UNCHECKED_CAST")
            display.block(now, Math.rint((now - last) * 22050).toInt(), b[1] as Double, b[2] as List<Beat>,
                b[3] as Map<Int, Int>?, b[4] as Map<Int, TopLabels>, b[5] as Map<Int, Float>)
            last = now
        }
        return display to System.nanoTime() - t0
    }

    /** What one check matched: decisions, bars, votes, key changes, key traces; minor_from_probs' turns. */
    private class Counts(val decisions: Int, val bars: Int, val votes: Int, val keys: Int, val trace: Int,
                         val turned: Int, val kept: Int) {
        operator fun plus(o: Counts) = Counts(decisions + o.decisions, bars + o.bars, votes + o.votes, keys + o.keys,
            trace + o.trace, turned + o.turned, kept + o.kept)
        override fun toString() = "decisions $decisions of $decisions, bars $bars of $bars, votes $votes of $votes, " +
            "key changes $keys of $keys, key after each beat $trace of $trace (minor_from_probs: $turned turned " +
            "minor, $kept kept major in a minor key)"
    }

    /** `song` (steps in `set`) against the dump in `dump` and the key trace in `traced`, field for field. `at` names
     *  it in a failure. */
    private fun check(song: String, dump: String, traced: String, probs: Boolean, set: String = "", at: String = song): Counts {
        val (display, _) = feed(song, probs, set)
        val ref = JSONObject(json("$dump/$song.json"))
        val got = display.take()
        val want = ref.getJSONArray("decisions")
        // The decisions they share first: the first that differs says more than a count
        for (i in 0 until minOf(want.length(), got.size)) {
            val d = want.getJSONObject(i); val g = got[i]; val where = "$at, decision $i"
            assertEquals(where, d.getDouble("time"), g.time, 1e-6)
            assertEquals(where, d.getString("label"), g.label)
            assertEquals(where, d.getBoolean("new_line"), g.newLine)
            assertEquals(where, d.getDouble("shown"), g.shown, 1e-6)
            assertEquals(where, d.getBoolean("provisional"), g.provisional)
            assertEquals(where, opt(d, "name"), g.name)
        }
        assertEquals("$at: decisions", want.length(), got.size)
        val bars = ref.getJSONArray("beats")
        assertEquals("$at: beats in bars", bars.length(), display.bars.size)
        for (i in display.bars.indices) {
            val b = bars.getJSONArray(i); val (t, bar, inBar) = display.bars[i]
            assertEquals("$at, beat $i", b.getDouble(0), t, 1e-6)
            assertEquals("$at, beat $i: bar", b.getInt(1), bar)
            assertEquals("$at, beat $i: beat in bar", b.getInt(2), inBar)
        }
        val votes = ref.getJSONArray("beat_labels")
        assertEquals("$at: votes", votes.length(), display.votes.size)
        for (i in display.votes.indices) {
            val v = votes.getJSONArray(i); val (t0, t1, label) = display.votes[i]
            assertEquals("$at, vote $i", v.getDouble(0), t0, 1e-6)
            assertEquals("$at, vote $i", v.getDouble(1), t1, 1e-6)
            assertEquals("$at, vote $i", v.getString(2), label)
        }
        val keys = ref.getJSONArray("key_log")
        assertEquals("$at: key changes", keys.length(), display.keyLog.size)
        for (i in display.keyLog.indices) {
            val k = keys.getJSONArray(i); val g = display.keyLog[i]; val where = "$at, key change $i"
            assertEquals(where, k.getDouble(0), g.time, 1e-6)
            assertEquals(where, k.getInt(1), g.tonic)
            assertEquals(where, k.getString(2), g.scale)
            assertEquals(where, k.getJSONArray(3).let { a -> List(a.length()) { a.getInt(it) } }, g.notes)
        }
        val trace = JSONArray(json("$traced/$song.keys.json"))
        assertEquals("$at: key traces", trace.length(), display.keyTrace.size)
        for (i in display.keyTrace.indices) {
            val k = trace.getJSONArray(i); val g = display.keyTrace[i]; val where = "$at, key after beat ${k.getDouble(0)}"
            assertEquals(where, k.getDouble(0), g.time, 1e-6)
            assertEquals(where, if (k.isNull(1)) null else k.getString(1), g.tonality)
            assertEquals(where, k.getJSONArray(2).let { a -> List(a.length()) { a.getString(it) } }, g.names)
            assertEquals(where, k.getString(3), g.numeral)
        }
        return Counts(got.size, display.bars.size, display.votes.size, display.keyLog.size, display.keyTrace.size,
            display.turnedMinor, display.keptMajor)
    }

    @Test
    fun decisions() { for (song in songs) println("$song: ${check(song, "live", "replay", probs = true)}") }

    @Test
    fun decisionsWithoutProbs() { for (song in songs) println("$song (no-probs): ${check(song, "noprobs", "noprobs", probs = false)}") }

    @Test
    fun decisionsHarderScores() { for (song in songs) println("$song-noisy: ${check("$song-noisy", "noisy", "noisy", probs = true)}") }

    /** Every song of a --more set; a line per song, or with `quiet` the totals only (real recordings: no names). */
    private fun songSet(set: String, quiet: Boolean) {
        val songs = File(dir, set).listFiles { f -> f.name.endsWith(".writes.json") }?.map { it.name.removeSuffix(".writes.json") }?.sorted()
        assumeTrue("no $dir/$set: run phone/display_ref.py --more $set=...", !songs.isNullOrEmpty())
        var all = Counts(0, 0, 0, 0, 0, 0, 0)
        for ((i, song) in songs!!.withIndex()) {
            val n = check(song, "$set/replay", "$set/replay", probs = true, set = "$set/", at = if (quiet) "$set song ${i + 1}" else song)
            if (!quiet) println("$set $song: $n")
            all += n
        }
        println("$set, ${songs.size} songs: $all")
    }

    @Test
    fun renderedSongs() = songSet("rendered", quiet = false)

    @Test
    fun realSongs() = songSet("real", quiet = true)

    @Test
    fun cost() {
        // The display's time per block (JIT warmed up), with and without the probabilities
        for (probs in listOf(true, false)) {
            repeat(20) { feed("jazz-iiVI", probs) }
            val runs = List(20) { feed("jazz-iiVI", probs) }
            val (display, _) = runs[0]
            val ns = runs.map { it.second }.sorted()[runs.size / 2]
            val blocks = JSONObject(json("jazz-iiVI.steps.json")).getJSONArray("steps").length()
            println("cost, ${if (probs) "probs" else "no-probs"}: %.1f µs a block (1,024 samples), %.0f µs a beat on the JVM"
                .format(ns / 1e3 / blocks, ns / 1e3 / display.votes.size))
        }
        // The key tracker alone: the chords voted for a clip's beats, fed again and again
        val (display, _) = feed("jazz-iiVI", true)
        val beats = display.votes.mapNotNull { (_, t, label) -> tables.of(label)?.takeIf { it.root != null }?.let { t to it } }
        fun run(): Long {
            val key = KeyTracker(tables.key)
            val t0 = System.nanoTime()
            for ((t, l) in beats) key.addBeat(l.notes, l.root!!, l.kind, t)
            return System.nanoTime() - t0
        }
        repeat(200) { run() }
        val ns = List(200) { run() }.sorted()[100]
        println("cost, key tracker: %.1f µs a beat on the JVM".format(ns / 1e3 / beats.size))
    }
}
