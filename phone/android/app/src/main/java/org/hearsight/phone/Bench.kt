// The phone bench in the app, as phone/bench.js runs it in the browser: each model's speed (3 warm-up
// runs, then 20), then band mode's live steps on a rendered clip fed as it would arrive (6,144 samples
// a step), compared with the PC's live run of the same clip (<song>.ref.json from phone/export.py).
// The step is 3 BTC frames (~0.28 s) or 1 (~0.09 s, live.py's command line). Beat This! can run every Nth step (phone/beat_options.py: no accuracy lost, its beats up to N-1 steps
// later); the steps between then only do the chords.
// The live run also feeds band mode's display (Display.kt) with the phone's chords and beats, and compares the
// chords it decides and the key it shows with the PC's (<song>.display.json, live.py's dump from phone/display_ref.py).
// Writes bench-<time>.json next to the models and logs a summary (logcat tag "Transcriptor").
package org.hearsight.phone

import android.os.Build
import android.util.Log
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class Bench(private val dir: File, private val say: (String) -> Unit) {
    private val report = JSONObject()

    private fun log(s: String) { Log.i("Transcriptor", s); say(s) }
    private fun ms(ns: Long) = ns / 1e6

    private fun stats(xs: List<Double>): JSONObject {
        val s = xs.sorted()
        return JSONObject().put("median", s[s.size / 2]).put("p95", s[minOf(s.size - 1, (s.size * 0.95).toInt())]).put("max", s.last())
    }

    private fun fmt(o: JSONObject, k: String = "median") = "%.1f".format(o.getDouble(k))

    fun models(runtimes: List<Runtime>) {
        val out = JSONArray()
        for (rt in runtimes) for (name in listOf("btc_large", "beat_this_final0")) {
            val t0 = System.nanoTime()
            val m = Model(dir, name, rt)
            val load = ms(System.nanoTime() - t0)
            val x = FloatArray(m.shape.fold(1L) { a, b -> a * b }.toInt()) { ((it * 7919) % 1000) / 1000f - 0.5f }
            val first = System.nanoTime().also { m.run(x) }.let { ms(System.nanoTime() - it) }
            repeat(2) { m.run(x) }
            val times = List(20) { val t = System.nanoTime(); m.run(x); ms(System.nanoTime() - t) }
            m.close()
            val st = stats(times)
            out.put(JSONObject().put("model", name).put("runtime", rt.name).put("load_ms", load).put("first_ms", first).put("run", st))
            log("$name, ${rt.label}: median ${fmt(st)} ms, p95 ${fmt(st, "p95")} ms (first run ${"%.0f".format(first)} ms)")
        }
        report.put("models", out)
    }

    fun live(song: String, rt: Runtime, every: Int, hop: Int = 3) {
        val fe = Frontend(dir)
        val bytes = File(dir, "$song.f32").readBytes()
        val audio = FloatArray(bytes.size / 4).also { ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN).asFloatBuffer().get(it) }
        // The PC's live answers at the same step (phone/export.py --hop-frames), else at 3 frames
        val refFile = File(dir, "$song.ref-hop$hop.json").takeIf { hop != 3 && it.exists() } ?: File(dir, "$song.ref.json")
        val ref = JSONObject(refFile.readText())
        val btc = Model(dir, "btc_large", rt)
        val beat = Model(dir, "beat_this_final0", rt)
        val live = LiveBand(fe, hop)
        val buf = FloatArray(live.win + audio.size).also { System.arraycopy(audio, 0, it, live.win, audio.size) }
        // Band mode's display on the phone's own chords and beats, a block a step, as CaptureService feeds it
        val display = Display(DisplayTables.read(File(dir, "display_tables.json").readText()), fe.sr.toDouble() / fe.cqtHop)
        val decisions = ArrayList<Decision>()
        val keys = listOf("cqt", "mel", "btc", "beat", "chords", "total")
        val parts = keys.associateWith { ArrayList<Double>() }
        val ffts = ArrayList<Double>()
        val wall = System.nanoTime()
        var step = 0
        var r = live.hopS
        while (r <= audio.size) {
            val t0 = System.nanoTime()
            val win = buf.copyOfRange(r, r + live.win)
            val (x, n) = live.chordInput(win, r)
            val t1 = System.nanoTime()
            val newest = live.commitChords(btc.run(x)[0], r)
            val t2 = System.nanoTime()
            parts["cqt"]!!.add(ms(t1 - t0)); parts["btc"]!!.add(ms(t2 - t1)); parts["chords"]!!.add(ms(t2 - t0)); ffts.add(n.toDouble())
            var beats = emptyList<Beat>()
            var downbeats = emptyMap<Int, Float>()
            if (step % every == 0) {
                val spect = live.beatInput(win)
                val t3 = System.nanoTime()
                val (b, d) = beat.run(spect)
                downbeats = live.downbeats(live.commitBeats(b, d, r, if (step == 0) 1 else every))
                beats = live.pickBeats(r, if (step == 0) 1 else every)
                val t4 = System.nanoTime()
                parts["mel"]!!.add(ms(t3 - t2)); parts["beat"]!!.add(ms(t4 - t3))
            }
            parts["total"]!!.add(ms(System.nanoTime() - t0))
            var loudest = 0f
            for (i in win.size - live.hopS until win.size) loudest = maxOf(loudest, kotlin.math.abs(win[i]))
            display.block(r.toDouble() / fe.sr, live.hopS, loudest.toDouble(), beats, live.stepFrames(newest),
                live.stepProbs(newest), downbeats)
            decisions += display.take()
            step++
            if (step % 20 == 0) say("Live run: $song, ${rt.label}, beats every $every: step $step")
            r += live.hopS
        }
        btc.close(); beat.close()
        val res = JSONObject().put("song", song).put("runtime", rt.name).put("beat_every", every).put("hop_frames", hop).put("reference", refFile.name).put("step_budget_ms", 1000.0 * live.hopS / fe.sr).put("steps", step)
            .put("wall_s", (System.nanoTime() - wall) / 1e9).put("song_s", audio.size.toDouble() / fe.sr).put("ffts", stats(ffts))
        for (k in keys) res.put(k, stats(parts[k]!!))
        res.put("step_ms", JSONArray(parts["total"]!!.map { Math.round(it) }))
        for (kind in listOf("full_rate", "librosa")) {
            val want = ref.getJSONObject(kind).getJSONObject("labels")
            val ks = want.keys().asSequence().toList()
            res.put("chords_same_as_pc_$kind", ks.count { live.labels[it.toInt()] == want.getInt(it) }.toDouble() / ks.size)
        }
        val wantBeat = ref.getJSONObject("full_rate").getJSONObject("beat")
        val bk = wantBeat.keys().asSequence().toList()
        res.put("beat_sign_same", bk.count { k -> live.beat[k.toInt()]?.let { (it > 0) == (wantBeat.getDouble(k) > 0) } ?: false }.toDouble() / bk.size)
        displayAgainstPC(song, decisions, display, res)
        // The cost of a step on average: the chords every step, the beats every `every` steps
        val chords = res.getJSONObject("chords").getDouble("median")
        val beats = res.getJSONObject("beat").getDouble("median") + res.getJSONObject("mel").getDouble("median")
        res.put("mean_step_ms", chords + beats / every)
        val budget = 1000.0 * live.hopS / fe.sr
        (report.optJSONArray("live") ?: JSONArray().also { report.put("live", it) }).put(res)
        log("live $song, ${rt.label}, step $hop frames, beats every $every: $step steps in ${"%.1f".format(res.getDouble("wall_s"))} s for ${"%.1f".format(res.getDouble("song_s"))} s of music")
        log("  chords: ${fmt(res.getJSONObject("chords"))} ms a step (constant-Q ${fmt(res.getJSONObject("cqt"))}, BTC ${fmt(res.getJSONObject("btc"))}); " +
            "beats: log-mel ${fmt(res.getJSONObject("mel"))} + Beat This! ${fmt(res.getJSONObject("beat"))} ms; on average ${"%.0f".format(chords + beats / every)} ms a step (budget ${"%.0f".format(budget)})")
        log("  against ${refFile.name}: chords as on the PC: ${"%.1f".format(100 * res.getDouble("chords_same_as_pc_full_rate"))}% (same features), " +
            "${"%.1f".format(100 * res.getDouble("chords_same_as_pc_librosa"))}% (librosa's); beat or not as on the PC: ${"%.1f".format(100 * res.getDouble("beat_sign_same"))}%")
    }

    /** The chords the phone's display decided against the PC's (<song>.display.json: live.py's dump with the phone's
     *  settings, from phone/display_ref.py): the share of the PC's beats whose decided chord is the same, read at
     *  the middle of each beat (the phone's beats can be a frame or two off the PC's), and the share of the song's
     *  time with the same decided chord on screen (from the stream time each was shown; ▷ guesses left out); and the
     *  key: each change on the phone and on the PC (key_log), and the share of the PC's beats with the same key shown
     *  (tonic and scale). */
    private fun displayAgainstPC(song: String, decisions: List<Decision>, display: Display, res: JSONObject) {
        val file = File(dir, "$song.display.json")
        if (!file.exists()) { log("  (no ${file.name}: the display is not compared with the PC's)"); return }
        val dump = JSONObject(file.readText())
        val pc = dump.getJSONArray("decisions").let { a -> List(a.length()) { a.getJSONObject(it) } }
            .filter { !it.getBoolean("provisional") }
        fun at(ds: List<Pair<Double, String>>, t: Double) = ds.lastOrNull { it.first <= t }?.second
        val phone = decisions.filter { !it.provisional }
        val pcBeat = pc.map { it.getDouble("time") to it.getString("label") }
        val phoneBeat = phone.map { it.time to it.label }
        val beats = dump.getJSONArray("beat_labels").let { a -> List(a.length()) { a.getJSONArray(it) } }
        val sameBeats = beats.count { b -> val mid = (b.getDouble(0) + b.getDouble(1)) / 2; at(pcBeat, mid) == at(phoneBeat, mid) }
        val pcShown = pc.map { it.getDouble("shown") to it.getString("label") }.sortedBy { it.first }
        val phoneShown = phone.map { it.shown to it.label }
        val end = maxOf(pcShown.lastOrNull()?.first ?: 0.0, phoneShown.lastOrNull()?.first ?: 0.0)
        val ticks = (0 until (end / 0.05).toInt()).map { it * 0.05 }
        val sameTime = ticks.count { at(pcShown, it) == at(phoneShown, it) }
        res.put("display_beats_same", sameBeats.toDouble() / maxOf(1, beats.size)).put("display_time_same", sameTime.toDouble() / maxOf(1, ticks.size))
            .put("display_decisions", JSONArray(decisions.map { JSONObject().put("time", it.time).put("label", it.label)
                .put("new_line", it.newLine).put("shown", it.shown).put("provisional", it.provisional) }))
        log("  display against the PC's (${file.name}): chord decided the same on ${"%.1f".format(100.0 * sameBeats / maxOf(1, beats.size))}% " +
            "of ${beats.size} beats, on screen the same ${"%.1f".format(100.0 * sameTime / maxOf(1, ticks.size))}% of the time " +
            "(${phone.size} chords decided on the phone, ${pc.size} on the PC)")
        val pcKeys = dump.getJSONArray("key_log").let { a -> List(a.length()) { a.getJSONArray(it) } }
            .map { it.getDouble(0) to "${it.getInt(1)} ${it.getString(2)}" }
        val phoneKeys = display.keyLog.map { it.time to "${it.tonic} ${it.scale}" }
        val sameKey = beats.count { b -> val mid = (b.getDouble(0) + b.getDouble(1)) / 2; at(pcKeys, mid) == at(phoneKeys, mid) }
        fun changes(ks: List<Pair<Double, String>>) = ks.joinToString { "%s from %.2f s".format(it.second, it.first) }.ifEmpty { "none" }
        res.put("display_key_same", sameKey.toDouble() / maxOf(1, beats.size))
            .put("display_keys", JSONArray(display.keyLog.map { JSONArray().put(it.time).put(it.tonic).put(it.scale).put(JSONArray(it.notes)) }))
        log("  key (tonic, scale): on the phone ${changes(phoneKeys)} (${display.key.tonality() ?: "none"}); on the PC ${changes(pcKeys)}; " +
            "the same on ${"%.1f".format(100.0 * sameKey / maxOf(1, beats.size))}% of the beats")
    }

    fun save(name: String): File {
        report.put("device", JSONObject().put("model", Build.MODEL).put("soc", if (Build.VERSION.SDK_INT >= 31) Build.SOC_MODEL else "")
            .put("android", Build.VERSION.RELEASE).put("cores", java.lang.Runtime.getRuntime().availableProcessors()))
        val f = File(dir, "bench-${SimpleDateFormat("yyyyMMdd-HHmmss", Locale.ROOT).format(Date())}-$name.json")
        f.writeText(report.toString(1))
        log("Saved ${f.name}")
        return f
    }
}
