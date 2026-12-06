// Transcriptor on a phone, the smallest working app: band mode's chords (BTC) and beats (Beat This!)
// through ONNX Runtime, live from the microphone or from what other apps play, and the phone bench
// (phone/bench.js's runs, in the app). See phone/android/README.md for building and running it.
//
// The models and front-end tables are not inside the app: they are pushed next to it, into
//   /sdcard/Android/data/org.hearsight.phone/files/
// (btc_large.onnx, beat_this_final0.onnx, frontend.json/.bin, and for the bench <song>.f32 and
// <song>.ref.json, from phone/export.py; display_tables.json, and for the bench <song>.display.json, from
// phone/display_ref.py).
//
// The bench also starts from adb:
//   adb shell am start -n org.hearsight.phone/.MainActivity --es bench all
//   --es bench models|live   --es songs rock-C,jazz-iiVI   --es runtime XNN4|CPU4|CPU1   --es every 1,3   --ei hop 1|3
package org.hearsight.phone

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Typeface
import android.media.projection.MediaProjectionManager
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import android.view.Gravity
import android.view.WindowManager
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import java.io.File

class MainActivity : Activity() {
    private lateinit var chord: TextView
    private lateinit var history: TextView
    private lateinit var status: TextView
    private lateinit var log: TextView
    private lateinit var floatButton: Button
    private val dir: File by lazy { getExternalFilesDir(null)!! }
    @Volatile private var benchRunning = false

    override fun onCreate(saved: Bundle?) {
        super.onCreate(saved)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        val pad = (16 * resources.displayMetrics.density).toInt()
        val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(pad, pad * 2, pad, pad) }
        chord = TextView(this).apply { textSize = 64f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; text = "–" }
        history = TextView(this).apply { textSize = 20f; gravity = Gravity.CENTER }
        status = TextView(this).apply { textSize = 14f; setPadding(0, pad, 0, pad) }
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        fun button(label: String, f: () -> Unit) = Button(this).apply { text = label; setOnClickListener { f() } }
            .also { row.addView(it, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)) }
        button("Microphone") { listen("mic") }
        button("This phone") { listen("apps") }
        button("Stop") { stopService(Intent(this, CaptureService::class.java)) }
        val row2 = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        floatButton = Button(this).apply { setOnClickListener { toggleFloating() } }
        row2.addView(floatButton)
        row2.addView(Button(this).apply { text = "Run the bench"; setOnClickListener { bench(Intent()) } })
        log = TextView(this).apply { textSize = 12f; typeface = Typeface.MONOSPACE }
        col.addView(chord); col.addView(history); col.addView(row); col.addView(status); col.addView(row2)
        col.addView(ScrollView(this).apply { addView(log) }, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f))
        setContentView(col)
        CaptureService.listener = { s ->
            chord.text = s.styled()
            history.text = s.history.joinToString("  ")
            status.text = "${s.note}\n" + (s.key?.let { "key $it · " } ?: "") + (if (s.where.isNotEmpty()) "${s.where} · " else "") +
                (s.bpm?.let { "%.0f beats a minute · ".format(it) } ?: "") +
                "chord step %.0f ms · beat run %.0f ms · level %.2f · steps %d · late, skipped %d".format(s.chordMs, s.beatMs, s.level, s.steps, s.dropped)
        }
        val missing = listOf("btc_large.onnx", "beat_this_final0.onnx", "frontend.json", "frontend.bin", "display_tables.json").filter { !File(dir, it).exists() }
        status.text = if (missing.isEmpty()) "Ready." else "Missing next to the app (adb push them to ${dir.path}): ${missing.joinToString()}"
        bench(intent)
    }

    override fun onNewIntent(intent: Intent) { super.onNewIntent(intent); bench(intent) }

    private val overlayPrefs by lazy { getSharedPreferences("overlay", MODE_PRIVATE) }

    // Back from Android's "Display over other apps" screen: apply what the user chose
    override fun onResume() {
        super.onResume()
        CaptureService.instance?.floating(CaptureService.floatingOn(this))
        showFloating()
    }

    private fun showFloating() {
        floatButton.text = if (CaptureService.floatingOn(this)) "Floating chord: on" else "Floating chord: off"
    }

    private fun toggleFloating() {
        if (!Settings.canDrawOverlays(this)) {
            // Android asks the user once, on its own screen, before an app may draw over others
            overlayPrefs.edit().putBoolean("on", true).apply()
            startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))
            return
        }
        val on = !CaptureService.floatingOn(this)
        overlayPrefs.edit().putBoolean("on", on).apply()
        CaptureService.instance?.floating(on)
        showFloating()
    }

    private fun say(s: String) = runOnUiThread { log.append(s + "\n") }

    private fun bench(intent: Intent) {
        val what = intent.getStringExtra("bench") ?: if (intent.action == null) "all" else return
        if (benchRunning) return
        benchRunning = true
        val songs = intent.getStringExtra("songs")?.split(",") ?: listOf("rock-C", "jazz-iiVI")
        val rts = intent.getStringExtra("runtime")?.split(",")?.map { Runtime.valueOf(it) }
        val every = intent.getStringExtra("every")?.split(",")?.map { it.toInt() }
        val hop = intent.getIntExtra("hop", 3)
        Thread {
            try {
                val b = Bench(dir, ::say)
                if (what == "all" || what == "models") b.models(rts ?: Runtime.entries)
                if (what == "all" || what == "live") {
                    for (rt in rts ?: listOf(Runtime.CPU4)) for (e in every ?: listOf(1, 3)) for (s in songs) b.live(s, rt, e, hop)
                }
                b.save(what)
            } catch (e: Throwable) {
                say("Stopped: $e")
                android.util.Log.e("Transcriptor", "bench", e)
            } finally { benchRunning = false }
        }.start()
    }

    private var pendingSource = "mic"

    private fun listen(source: String) {
        if (CaptureService.running) return
        pendingSource = source
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO, Manifest.permission.POST_NOTIFICATIONS), 1)
            return
        }
        if (source == "apps") {
            // Android asks the user each time before an app may capture what other apps play
            startActivityForResult(getSystemService(MediaProjectionManager::class.java).createScreenCaptureIntent(), 2)
        } else startForegroundService(Intent(this, CaptureService::class.java).putExtra(CaptureService.SOURCE, "mic"))
    }

    override fun onRequestPermissionsResult(code: Int, perms: Array<out String>, results: IntArray) {
        if (code == 1 && checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) listen(pendingSource)
    }

    @Deprecated("Activity's own result API: no AndroidX in this app")
    override fun onActivityResult(code: Int, result: Int, data: Intent?) {
        super.onActivityResult(code, result, data)
        if (code == 2 && result == RESULT_OK && data != null) {
            startForegroundService(Intent(this, CaptureService::class.java).putExtra(CaptureService.SOURCE, "apps")
                .putExtra(CaptureService.CODE, result).putExtra(CaptureService.DATA, data))
        }
    }
}
