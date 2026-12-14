package com.example.reelscounter

import android.accessibilityservice.AccessibilityService
import android.app.NotificationChannel
import android.app.NotificationManager
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.drawable.GradientDrawable
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.WindowManager
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo
import android.widget.TextView
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat

/**
 * Watches Instagram's screen through the Android accessibility API.
 *
 * - When the Reels tab is selected, each swipe to a new reel is counted.
 * - Watch time for a reel runs from the moment it is shown until the next swipe
 *   (capped at 10 minutes, and stopped after 3 minutes without a swipe).
 * - Leaving Instagram ends the current reel.
 * - A small floating counter is shown while Reels is open.
 *
 * Instagram's layout is not a public API, so detection is heuristic. See README.md.
 */
class ReelAccessibilityService : AccessibilityService() {

    companion object {
        const val INSTAGRAM_PACKAGE = "com.instagram.android"
        private const val MAX_REEL_MS = 10 * 60_000L
        private const val IDLE_END_MS = 3 * 60_000L
        private const val SWIPE_GAP_MS = 600L
        private const val TAB_CHECK_THROTTLE_MS = 700L
        private const val CHANNEL_ID = "daily_limit"
        private const val LIMIT_NOTIFICATION_ID = 1001
    }

    private val handler = Handler(Looper.getMainLooper())
    private val idleEnd = Runnable { endReel(System.currentTimeMillis()) }

    private lateinit var stats: ReelStats
    private val windowManager by lazy { getSystemService(WINDOW_SERVICE) as WindowManager }

    private var inInstagram = false
    private var onReels = false
    private var reelOpen = false
    private var reelStartMs = 0L
    private var lastIndex = -1
    private var lastScrollMs = 0L
    private var lastTabCheckMs = 0L
    private var bubble: TextView? = null

    override fun onServiceConnected() {
        super.onServiceConnected()
        stats = ReelStats(this)
        createNotificationChannel()
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent) {
        val now = System.currentTimeMillis()
        val pkg = event.packageName?.toString()

        if (pkg != INSTAGRAM_PACKAGE) {
            if (inInstagram) leaveInstagram(now)
            return
        }
        inInstagram = true

        when (event.eventType) {
            AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED,
            AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED -> {
                if (now - lastTabCheckMs >= TAB_CHECK_THROTTLE_MS) {
                    lastTabCheckMs = now
                    updateReelsState(isOnReelsTab(), now)
                }
            }
            AccessibilityEvent.TYPE_VIEW_SCROLLED -> {
                if (onReels) onScrolled(event, now)
            }
        }
    }

    override fun onInterrupt() {
        endReel(System.currentTimeMillis())
        hideBubble()
    }

    override fun onDestroy() {
        handler.removeCallbacks(idleEnd)
        endReel(System.currentTimeMillis())
        hideBubble()
        super.onDestroy()
    }

    private fun updateReelsState(reelsNow: Boolean, now: Long) {
        if (reelsNow == onReels) return
        onReels = reelsNow
        lastIndex = -1
        if (onReels) {
            countReel(now)
            showBubble()
        } else {
            endReel(now)
            hideBubble()
        }
    }

    private fun onScrolled(event: AccessibilityEvent, now: Long) {
        val index = event.toIndex
        val isNewReel = if (index >= 0) {
            val changed = lastIndex >= 0 && index != lastIndex
            lastIndex = index
            changed
        } else {
            // No item index from Instagram: a burst of scroll events is one swipe.
            now - lastScrollMs > SWIPE_GAP_MS
        }
        lastScrollMs = now
        if (isNewReel) countReel(now)
        scheduleIdleEnd()
    }

    private fun countReel(now: Long) {
        endReel(now)
        stats.addReel(now)
        reelOpen = true
        reelStartMs = now

        val today = stats.summary(now).todayCount
        updateBubble(today)
        val limit = stats.dailyLimit
        if (limit > 0 && today == limit) notifyLimitReached(today)
    }

    private fun endReel(now: Long) {
        handler.removeCallbacks(idleEnd)
        if (!reelOpen) return
        reelOpen = false
        val watched = (now - reelStartMs).coerceIn(0L, MAX_REEL_MS)
        stats.closeLastReel(watched)
    }

    private fun scheduleIdleEnd() {
        handler.removeCallbacks(idleEnd)
        handler.postDelayed(idleEnd, IDLE_END_MS)
    }

    private fun leaveInstagram(now: Long) {
        endReel(now)
        inInstagram = false
        onReels = false
        lastIndex = -1
        hideBubble()
    }

    /** True when Instagram's bottom "Reels" tab is the selected one. */
    @Suppress("DEPRECATION")
    private fun isOnReelsTab(): Boolean {
        val root = rootInActiveWindow ?: return false
        return try {
            val matches: List<AccessibilityNodeInfo> =
                root.findAccessibilityNodeInfosByText("Reels").orEmpty()
            matches.any { node ->
                val parent = node.parent
                val selected = node.isSelected || parent?.isSelected == true
                parent?.recycle()
                node.recycle()
                selected
            }
        } finally {
            root.recycle()
        }
    }

    // ---- Floating counter -------------------------------------------------

    private fun showBubble() {
        if (!stats.bubbleEnabled || bubble != null) {
            updateBubble(stats.summary().todayCount)
            return
        }
        val view = TextView(this).apply {
            setTextColor(Color.WHITE)
            textSize = 13f
            setPadding(28, 14, 28, 14)
            background = GradientDrawable().apply {
                shape = GradientDrawable.RECTANGLE
                cornerRadius = 60f
                setColor(0xCC111111.toInt())
            }
        }
        val params = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT,
        ).apply {
            gravity = Gravity.TOP or Gravity.END
            x = 24
            y = 300
        }
        try {
            windowManager.addView(view, params)
            bubble = view
            updateBubble(stats.summary().todayCount)
        } catch (e: Exception) {
            bubble = null
        }
    }

    private fun updateBubble(todayCount: Int) {
        bubble?.text = "Reels today: $todayCount"
    }

    private fun hideBubble() {
        bubble?.let {
            try {
                windowManager.removeView(it)
            } catch (e: Exception) {
                // View was already removed by the system.
            }
        }
        bubble = null
    }

    // ---- Daily limit notification -----------------------------------------

    private fun createNotificationChannel() {
        val channel = NotificationChannel(
            CHANNEL_ID,
            getString(R.string.app_name),
            NotificationManager.IMPORTANCE_DEFAULT,
        )
        getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
    }

    private fun notifyLimitReached(count: Int) {
        val notification = NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_reel)
            .setContentTitle("Daily reel limit reached")
            .setContentText("You have watched $count reels today.")
            .setAutoCancel(true)
            .build()
        try {
            NotificationManagerCompat.from(this).notify(LIMIT_NOTIFICATION_ID, notification)
        } catch (e: SecurityException) {
            // Notification permission not granted; the counter still works.
        }
    }
}
