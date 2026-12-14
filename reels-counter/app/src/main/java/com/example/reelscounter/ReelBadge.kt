package com.example.reelscounter

import android.content.Context
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.drawable.GradientDrawable
import android.util.Log
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.widget.TextView

/**
 * The small "Reels today" badge drawn over Instagram. Uses the accessibility overlay type,
 * so no extra "draw over other apps" permission is needed. The user can drag it;
 * its position is remembered.
 */
class ReelBadge(
    private val context: Context,
    private val settings: AppSettings,
) {
    private val windowManager = context.getSystemService(Context.WINDOW_SERVICE) as WindowManager
    private var view: TextView? = null
    private var params: WindowManager.LayoutParams? = null

    val isShowing: Boolean get() = view != null

    fun show(count: Int) {
        if (view != null) {
            setCount(count)
            return
        }
        val label = TextView(context).apply {
            setTextColor(Color.WHITE)
            textSize = 13f
            setPadding(28, 14, 28, 14)
            background = GradientDrawable().apply {
                shape = GradientDrawable.RECTANGLE
                cornerRadius = 60f
                setColor(0xCC111111.toInt())
            }
            setOnTouchListener(DragListener())
        }
        val layout = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT,
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = settings.badgeX
            y = settings.badgeY
        }
        try {
            windowManager.addView(label, layout)
            view = label
            params = layout
            setCount(count)
        } catch (e: RuntimeException) {
            Log.w(TAG, "Could not show badge", e)
        }
    }

    fun setCount(count: Int) {
        view?.text = "Reels today: $count"
    }

    fun hide() {
        val current = view ?: return
        try {
            windowManager.removeView(current)
        } catch (e: IllegalArgumentException) {
            // The system already removed it.
        }
        view = null
        params = null
    }

    private inner class DragListener : View.OnTouchListener {
        private var touchX = 0f
        private var touchY = 0f
        private var startX = 0
        private var startY = 0

        override fun onTouch(v: View, event: MotionEvent): Boolean {
            val lp = params ?: return false
            when (event.actionMasked) {
                MotionEvent.ACTION_DOWN -> {
                    touchX = event.rawX
                    touchY = event.rawY
                    startX = lp.x
                    startY = lp.y
                    return true
                }
                MotionEvent.ACTION_MOVE -> {
                    val metrics = context.resources.displayMetrics
                    lp.x = (startX + (event.rawX - touchX).toInt())
                        .coerceIn(0, (metrics.widthPixels - v.width).coerceAtLeast(0))
                    lp.y = (startY + (event.rawY - touchY).toInt())
                        .coerceIn(0, (metrics.heightPixels - v.height).coerceAtLeast(0))
                    try {
                        windowManager.updateViewLayout(v, lp)
                    } catch (e: IllegalArgumentException) {
                        // View was removed while dragging.
                    }
                    return true
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                    settings.badgeX = lp.x
                    settings.badgeY = lp.y
                    return true
                }
            }
            return false
        }
    }

    companion object {
        private const val TAG = "ReelBadge"
    }
}
