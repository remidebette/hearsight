// A small floating window over other apps (Android's "Display over other apps"), so the chord shows
// while the music app stays in front: a YouTube video keeps playing, which it stops doing in the
// background without a subscription. Shown by the listening service while it runs, if the user
// allowed it; it takes touches only on its own area. Drag it to move it (the place is kept); tap it
// to open Transcriptor.
package org.hearsight.phone

import android.content.Context
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.MotionEvent
import android.view.ViewConfiguration
import android.view.WindowManager
import android.widget.LinearLayout
import android.widget.TextView
import kotlin.math.abs

class Overlay(private val ctx: Context, private val onTap: () -> Unit) {
    private val wm = ctx.getSystemService(WindowManager::class.java)
    private val prefs = ctx.getSharedPreferences("overlay", Context.MODE_PRIVATE)
    private val dp = ctx.resources.displayMetrics.density
    private val chord = TextView(ctx).apply {
        textSize = 34f; typeface = Typeface.DEFAULT_BOLD; setTextColor(Color.WHITE); text = "–"
    }
    private val line = TextView(ctx).apply { textSize = 13f; setTextColor(0xFFD0D0D0.toInt()) }
    private val box = LinearLayout(ctx).apply {
        orientation = LinearLayout.VERTICAL
        setPadding((14 * dp).toInt(), (6 * dp).toInt(), (14 * dp).toInt(), (8 * dp).toInt())
        background = GradientDrawable().apply { cornerRadius = 14 * dp; setColor(0xD9202024.toInt()) }
        addView(chord); addView(line)
    }
    private val lp = WindowManager.LayoutParams(
        WindowManager.LayoutParams.WRAP_CONTENT, WindowManager.LayoutParams.WRAP_CONTENT,
        WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
        WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,  // the keyboard and back button stay with the app below
        PixelFormat.TRANSLUCENT,
    ).apply {
        gravity = Gravity.TOP or Gravity.START
        x = prefs.getInt("x", (16 * dp).toInt()); y = prefs.getInt("y", (120 * dp).toInt())
    }
    private var shown = false

    fun show() {
        if (shown) return
        val slop = ViewConfiguration.get(ctx).scaledTouchSlop
        var x0 = 0; var y0 = 0; var rx = 0f; var ry = 0f; var moved = false
        box.setOnTouchListener { v, e ->
            when (e.action) {
                MotionEvent.ACTION_DOWN -> { x0 = lp.x; y0 = lp.y; rx = e.rawX; ry = e.rawY; moved = false }
                MotionEvent.ACTION_MOVE -> {
                    val dx = e.rawX - rx; val dy = e.rawY - ry
                    if (moved || abs(dx) > slop || abs(dy) > slop) {
                        moved = true
                        lp.x = x0 + dx.toInt(); lp.y = y0 + dy.toInt()
                        wm.updateViewLayout(box, lp)
                    }
                }
                MotionEvent.ACTION_UP -> {
                    if (moved) prefs.edit().putInt("x", lp.x).putInt("y", lp.y).apply()
                    else { v.performClick(); onTap() }
                }
            }
            true
        }
        wm.addView(box, lp)
        shown = true
    }

    fun update(s: LiveStatus) {
        chord.text = s.styled()
        line.text = (listOf(s.history.takeLast(4).joinToString("  "), s.key ?: "", s.where, s.bpm?.let { "%.0f bpm".format(it) } ?: "")
            .filter { it.isNotEmpty() }.joinToString("  ·  "))
            .ifBlank { if (s.level < 0.001f) "silence" else "listening" }
    }

    fun hide() {
        if (shown) wm.removeView(box)
        shown = false
    }
}
