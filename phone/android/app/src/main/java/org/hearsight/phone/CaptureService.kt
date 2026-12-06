// Live listening: the microphone, or what other apps play (Android's AudioPlaybackCapture, which only
// an app can use; a page gets the microphone only). Audio comes in at 22,050 Hz, mono, in 20 ms blocks.
// Every 6,144 samples (~0.28 s) band mode's chord step runs on the last 221,184 (BTC); Beat This! runs
// on its own thread every `every` steps, on the last 10 s, so a slow beat run never holds the chords up.
// What is shown is decided as band mode's live display decides it (Display.kt, a copy of models/band/live.py):
// the chord of each beat from BTC's probabilities over it, a new chord at a bar start, beat 3 or after 2 beats, a ▷
// guess before that, the bar and beat from the downbeat probabilities, and the tempo once the beats are steady. The
// beat thread peak-picks the beats from the logits it commits; the chord thread feeds them and the downbeat logits
// to the display at its next step, with the step's chord frames and their 8 likeliest labels (so a beat reaches
// the display up to `every` steps later than on the PC, which picks at every step).
// Runs as a foreground service (Android requires it for both inputs), until stopped. While it runs it
// shows the floating chord window (Overlay.kt) when the user allowed it and turned it on.
package org.hearsight.phone

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.content.pm.ServiceInfo
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioPlaybackCaptureConfiguration
import android.media.AudioRecord
import android.media.MediaRecorder
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.util.Log
import java.io.File
import java.util.concurrent.LinkedBlockingDeque
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean

/** What the screen shows: the chord decided, its numeral in the key (or ""), the ▷ guess pending (or null), the
 *  last chords decided, "bar 3 · 2" (or ""), the tempo, the key ("A minor", or null before one), and the run's
 *  numbers. */
data class LiveStatus(
    val chord: String, val numeral: String, val guess: String?, val history: List<String>, val where: String,
    val bpm: Double?, val key: String?, val chordMs: Double, val beatMs: Double, val dropped: Int, val steps: Int,
    val level: Float, val note: String,
) {
    /** The chord with its numeral, then the guess, both smaller and lighter: "Am vi ▷ G?". */
    fun styled(): CharSequence {
        val s = android.text.SpannableStringBuilder(chord)
        if (numeral.isNotEmpty()) {
            val from = s.length
            s.append("  $numeral")
            s.setSpan(android.text.style.RelativeSizeSpan(0.45f), from, s.length, 0)
            s.setSpan(android.text.style.ForegroundColorSpan(0xFFB8B8C0.toInt()), from, s.length, 0)
        }
        if (guess != null) {
            val from = s.length
            s.append("  ▷ $guess?")
            s.setSpan(android.text.style.RelativeSizeSpan(0.55f), from, s.length, 0)
            s.setSpan(android.text.style.ForegroundColorSpan(0xFF9A9AA0.toInt()), from, s.length, 0)
        }
        return s
    }
}

class CaptureService : Service() {
    companion object {
        var listener: ((LiveStatus) -> Unit)? = null
        @Volatile var running = false
        var instance: CaptureService? = null
        /** The floating window's switch, kept between runs. */
        fun floatingOn(ctx: android.content.Context) = ctx.getSharedPreferences("overlay", android.content.Context.MODE_PRIVATE).getBoolean("on", true) &&
            android.provider.Settings.canDrawOverlays(ctx)
        const val SOURCE = "source"   // "mic" or "apps"
        const val EVERY = "every"
        const val CODE = "code"
        const val DATA = "data"
    }

    private val main = Handler(Looper.getMainLooper())
    private val stop = AtomicBoolean(false)
    private var projection: MediaProjection? = null
    private val threads = ArrayList<Thread>()
    private var overlay: Overlay? = null

    /** Shows or hides the floating window (main thread). */
    fun floating(on: Boolean) {
        if (on && overlay == null) overlay = Overlay(this) {
            startActivity(Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP))
        }.also { it.show() }
        if (!on) { overlay?.hide(); overlay = null }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (running || intent == null) return START_NOT_STICKY
        val source = intent.getStringExtra(SOURCE) ?: "mic"
        val every = intent.getIntExtra(EVERY, 3)
        val nm = getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(NotificationChannel("live", "Listening", NotificationManager.IMPORTANCE_LOW))
        val n = Notification.Builder(this, "live").setContentTitle("Transcriptor is listening")
            .setSmallIcon(android.R.drawable.ic_btn_speak_now).build()
        val type = if (source == "apps") ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION else ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE
        startForeground(1, n, type)
        running = true
        instance = this
        stop.set(false)
        floating(floatingOn(this))
        try {
            val rec = record(source, intent)
            start(rec, every, source)
        } catch (e: Exception) {
            Log.e("Transcriptor", "could not start", e)
            post(LiveStatus("–", "", null, emptyList(), "", null, null, 0.0, 0.0, 0, 0, 0f, "Could not start: ${e.message}"))
            stopSelf()
        }
        return START_NOT_STICKY
    }

    private fun record(source: String, intent: Intent): AudioRecord {
        val format = AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_FLOAT).setSampleRate(22050)
            .setChannelMask(AudioFormat.CHANNEL_IN_MONO).build()
        val size = maxOf(AudioRecord.getMinBufferSize(22050, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_FLOAT), 22050 * 4)
        val b = AudioRecord.Builder().setAudioFormat(format).setBufferSizeInBytes(size)
        if (source == "apps") {
            val mpm = getSystemService(MediaProjectionManager::class.java)
            @Suppress("DEPRECATION")
            val data = intent.getParcelableExtra<Intent>(DATA)!!
            val p = mpm.getMediaProjection(intent.getIntExtra(CODE, 0), data)
            p.registerCallback(object : MediaProjection.Callback() { override fun onStop() { stop.set(true) } }, main)
            projection = p
            val cfg = AudioPlaybackCaptureConfiguration.Builder(p)
                .addMatchingUsage(AudioAttributes.USAGE_MEDIA).addMatchingUsage(AudioAttributes.USAGE_GAME)
                .addMatchingUsage(AudioAttributes.USAGE_UNKNOWN).build()
            b.setAudioPlaybackCaptureConfig(cfg)
        } else {
            b.setAudioSource(MediaRecorder.AudioSource.UNPROCESSED)  // no noise suppression or gain control
        }
        @Suppress("MissingPermission")
        return b.build()
    }

    private fun start(rec: AudioRecord, every: Int, source: String) {
        val dir = getExternalFilesDir(null)!!
        val fe = Frontend(dir)
        val live = LiveBand(fe)
        val btc = Model(dir, "btc_large", Runtime.CPU4)
        val beat = Model(dir, "beat_this_final0", Runtime.CPU4)
        val chordQ = LinkedBlockingDeque<Pair<FloatArray, Int>>(1)
        val beatQ = LinkedBlockingDeque<Pair<FloatArray, Int>>(1)
        val beatBusy = AtomicBoolean(false)
        val shared = Shared()
        val tables = DisplayTables.read(File(dir, "display_tables.json").readText())
        check(tables.labels.map { it.name } == fe.labels) { "display_tables.json is not for this BTC" }
        val display = Display(tables, fe.sr.toDouble() / fe.cqtHop)  // the chord thread's only
        // What the beat thread committed and picked, not yet given to the display (under `live`)
        val beats = ArrayList<Beat>()
        val downs = HashMap<Int, Float>()
        val note = if (source == "apps") "Listening to this phone's apps (not calls)" else "Listening to the microphone"

        threads += Thread({   // capture: 512-sample blocks (23 ms) into a sliding window; 12 make a step
            val win = FloatArray(live.win)
            val block = FloatArray(512)
            var received = 0
            rec.startRecording()
            while (!stop.get()) {
                var got = 0  // a whole block, so that steps fall on whole hops of what was received, as in live.py
                while (got < block.size && !stop.get()) {
                    val n = rec.read(block, got, block.size - got, AudioRecord.READ_BLOCKING)
                    if (n < 0) { stop.set(true); break }
                    got += n
                }
                if (got < block.size) break
                System.arraycopy(win, block.size, win, 0, win.size - block.size)
                System.arraycopy(block, 0, win, win.size - block.size, block.size)
                var peak = 0f
                for (v in block) peak = maxOf(peak, kotlin.math.abs(v))
                shared.level = maxOf(peak, shared.level * 0.9f)
                received += block.size
                if (received % live.hopS == 0) {
                    val w = win.copyOf()
                    // The chord thread takes the newest window: one still waiting is dropped
                    if (!chordQ.offerLast(w to received)) { chordQ.pollFirst(); chordQ.offerLast(w to received); shared.dropped++ }
                }
            }
            rec.stop(); rec.release()
        }, "capture")

        threads += Thread({   // chords and the display; hands every Nth window to the beat thread
            var steps = 0
            var last = 0
            var keyShown: String? = null
            while (!stop.get()) {
                val (w, at) = chordQ.pollFirst(200, TimeUnit.MILLISECONDS) ?: continue
                val t0 = System.nanoTime()
                val (x, _) = live.chordInput(w, at)
                val logits = btc.run(x)[0]
                val got = synchronized(live) {
                    val f = live.commitChords(logits, at)
                    if (at / (10 * fe.sr) != last / (10 * fe.sr)) live.trim(at)  // every 10 s of audio
                    Taken(live.stepFrames(f), live.stepProbs(f), beats.toList().also { beats.clear() },
                        HashMap(downs).also { downs.clear() })
                }
                val ms = (System.nanoTime() - t0) / 1e6
                if (steps % every == 0 && !beatBusy.get()) { beatQ.clear(); beatQ.offerLast(w to at) }
                steps++
                // The audio since the last step (more than a hop when a step was skipped): its loudest sample
                val n = minOf(at - last, w.size)
                var loudest = 0f
                for (i in w.size - n until w.size) loudest = maxOf(loudest, kotlin.math.abs(w[i]))
                display.block(at.toDouble() / fe.sr, at - last, loudest.toDouble(), got.beats, got.frames, got.probs, got.downs)
                last = at
                for (d in display.take()) Log.i("Transcriptor", "live chord %s %s for the beat at %.2f s, shown at %.2f s"
                    .format(if (d.provisional) "▷ ${display.pretty(d.label)}?" else display.pretty(d.label),
                        display.numeral(d.label), d.time, d.shown))
                val bpm = display.bpm
                val key = display.key.tonality()
                if (key != keyShown) { Log.i("Transcriptor", "live key %s at %.2f s".format(key, at.toDouble() / fe.sr)); keyShown = key }
                if (steps % 20 == 0) Log.i("Transcriptor", "live step %d: chords %.0f ms, beat run %.0f ms, %s, level %.3f, late and skipped %d"
                    .format(steps, ms, shared.beatMs, bpm?.let { "%.0f bpm".format(it) } ?: "no tempo yet", shared.level, shared.dropped))
                post(LiveStatus(display.shown?.let { display.pretty(it) } ?: "–", display.numeral(display.shown),
                    display.guess?.let { display.pretty(it) }, display.recent.map { display.pretty(it) },
                    if (display.bar > 0) "bar ${display.bar} · ${display.beatInBar}" else "", bpm, key,
                    ms, shared.beatMs, shared.dropped, steps, shared.level, note))
            }
        }, "chords")

        threads += Thread({   // beats, at their own pace
            var last = -1
            while (!stop.get()) {
                val (w, at) = beatQ.pollFirst(200, TimeUnit.MILLISECONDS) ?: continue
                beatBusy.set(true)
                val t0 = System.nanoTime()
                val (b, d) = beat.run(live.beatInput(w))
                val stepsSince = if (last < 0) 1 else maxOf(1, (at - last) / live.hopS)
                synchronized(live) {
                    downs += live.downbeats(live.commitBeats(b, d, at, stepsSince))
                    beats += live.pickBeats(at, stepsSince)
                }
                last = at
                shared.beatMs = (System.nanoTime() - t0) / 1e6
                beatBusy.set(false)
            }
        }, "beats")
        threads.forEach { it.start() }
        Thread({ threads.forEach { it.join() }; btc.close(); beat.close() }, "closer").start()
    }

    /** What a chord step hands the display: its chord frames and their likeliest labels, and the beats and
     *  downbeat logits the beat thread committed since the last step. */
    private class Taken(val frames: Map<Int, Int>, val probs: Map<Int, TopLabels>, val beats: List<Beat>, val downs: Map<Int, Float>)

    /** What the three threads share, read by the chord thread for the screen. */
    private class Shared {
        @Volatile var level = 0f
        @Volatile var beatMs = 0.0
        @Volatile var dropped = 0
    }

    private fun post(s: LiveStatus) = main.post { listener?.invoke(s); overlay?.update(s) }

    override fun onDestroy() {
        stop.set(true)
        projection?.stop()
        floating(false)
        running = false
        instance = null
        super.onDestroy()
    }
}
