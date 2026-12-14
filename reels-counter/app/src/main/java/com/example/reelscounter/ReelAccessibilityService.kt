package com.example.reelscounter

import android.accessibilityservice.AccessibilityService
import android.graphics.Rect
import android.os.Handler
import android.os.Looper
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch

/**
 * Connects Instagram's screen events to [ReelTracker] (what happened) and [ReelRepository]
 * (what is stored). All tracker state is touched on the main thread only.
 */
class ReelAccessibilityService : AccessibilityService() {

    companion object {
        const val INSTAGRAM_PACKAGE = "com.instagram.android"
        private const val TAB_CHECK_THROTTLE_MS = 500L
        private const val TICK_MS = 1_000L
        private const val MAX_NODES_TO_SEARCH = 1_500
        private const val BOTTOM_BAR_FRACTION = 0.75f
    }

    private val main = Handler(Looper.getMainLooper())
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)

    private lateinit var repo: ReelRepository
    private lateinit var settings: AppSettings
    private lateinit var badge: ReelBadge
    private lateinit var tracker: ReelTracker

    private var lastTabCheckMs = 0L
    private var tickScheduled = false

    private val listener = object : ReelTracker.Listener {
        override fun onReelCounted(atMs: Long) {
            repo.recordReel(atMs) { count -> main.post { badge.setCount(count) } }
        }

        override fun onReelWatched(watchedMs: Long) {
            repo.addWatchTime(watchedMs)
        }

        override fun onReelsVisibilityChanged(visible: Boolean, atMs: Long) {
            if (visible) {
                settings.reelsLastSeenMs = atMs
                if (settings.badgeEnabled) {
                    scope.launch { badge.show(repo.todayCount(atMs)) }
                }
            } else {
                badge.hide()
            }
        }
    }

    private val ticker = Runnable {
        tickScheduled = false
        tracker.tick(System.currentTimeMillis())
        if (badge.isShowing && !settings.badgeEnabled) badge.hide()
        ensureTicking()
    }

    override fun onServiceConnected() {
        super.onServiceConnected()
        repo = ReelRepository.get(this)
        settings = AppSettings(this)
        badge = ReelBadge(this, settings)
        tracker = ReelTracker(listener)
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent) {
        val now = System.currentTimeMillis()

        if (event.packageName?.toString() != INSTAGRAM_PACKAGE) {
            // Notification shade, keyboard, other apps: may be a brief interruption.
            tracker.onOtherAppEvent(now)
            ensureTicking()
            return
        }

        tracker.onInstagramEvent(now)
        when (event.eventType) {
            AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED,
            AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED -> checkReelsTab(now)

            AccessibilityEvent.TYPE_VIEW_SCROLLED -> {
                if (tracker.onReels) {
                    tracker.onScroll(event.fromIndex, event.toIndex, now)
                } else {
                    checkReelsTab(now)
                }
            }
        }
        ensureTicking()
    }

    override fun onInterrupt() {
        // Nothing to stop: timers keep running and are ended by the tracker on leave.
    }

    override fun onDestroy() {
        if (::tracker.isInitialized) tracker.shutdown(System.currentTimeMillis())
        if (::badge.isInitialized) badge.hide()
        main.removeCallbacks(ticker)
        scope.cancel()
        super.onDestroy()
    }

    private fun checkReelsTab(now: Long) {
        if (now - lastTabCheckMs < TAB_CHECK_THROTTLE_MS) return
        lastTabCheckMs = now
        tracker.onReelsObserved(isReelsTabSelected(), now)
    }

    private fun ensureTicking() {
        if (!tickScheduled && tracker.needsTick) {
            tickScheduled = true
            main.postDelayed(ticker, TICK_MS)
        }
    }

    /**
     * True when Instagram's bottom "Reels" tab is the selected tab.
     * Matches the exact label, only in the bottom bar, and only when that tab is selected,
     * which avoids the captions and other text that contain the word "Reels".
     */
    @Suppress("DEPRECATION") // recycle() is required below API 33 and is a no-op above
    private fun isReelsTabSelected(): Boolean {
        val root = rootInActiveWindow ?: return false
        val screenHeight = resources.displayMetrics.heightPixels
        val bounds = Rect()
        val queue = ArrayDeque<AccessibilityNodeInfo>()
        val toRecycle = mutableListOf(root)
        queue.add(root)
        var visited = 0
        var found = false
        try {
            while (queue.isNotEmpty() && !found && visited < MAX_NODES_TO_SEARCH) {
                val node = queue.removeFirst()
                visited++
                if (isReelsTabLabel(node, screenHeight, bounds) &&
                    (node.isSelected || parentIsSelected(node))
                ) {
                    found = true
                } else {
                    for (i in 0 until node.childCount) {
                        val child = node.getChild(i) ?: continue
                        toRecycle.add(child)
                        queue.add(child)
                    }
                }
            }
        } finally {
            toRecycle.forEach { it.recycle() }
        }
        return found
    }

    private fun isReelsTabLabel(node: AccessibilityNodeInfo, screenHeight: Int, bounds: Rect): Boolean {
        val raw = node.contentDescription ?: node.text ?: return false
        if (!raw.toString().trim().equals("Reels", ignoreCase = true)) return false
        node.getBoundsInScreen(bounds)
        return bounds.top >= screenHeight * BOTTOM_BAR_FRACTION
    }

    @Suppress("DEPRECATION")
    private fun parentIsSelected(node: AccessibilityNodeInfo): Boolean {
        val parent = node.parent ?: return false
        val selected = parent.isSelected
        parent.recycle()
        return selected
    }
}
