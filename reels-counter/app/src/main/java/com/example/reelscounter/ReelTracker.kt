package com.example.reelscounter

/**
 * Pure state machine that turns raw Instagram screen observations into reel counts
 * and watch times. It has no Android dependencies so it can be unit tested on the JVM.
 *
 * All methods must be called from one thread (the accessibility service's main thread).
 *
 * Rules, in short:
 * - Entering the Reels tab counts one reel, unless Reels was seen within [Config.resumeWindowMs]
 *   (then it is a resume of the same session and nothing is counted).
 * - A swipe to a different item counts one reel.
 * - Brief interruptions (notification shade, keyboard, a momentary tab-bar change) do not
 *   end the session: a state change must persist for [Config.exitGraceMs] before it counts.
 * - A reel with no swipe for [Config.idleEndMs] stops its timer, so idle time is not watched time.
 */
class ReelTracker(
    private val listener: Listener,
    private val config: Config = Config(),
) {

    interface Listener {
        /** A reel should be counted (new reel reached). */
        fun onReelCounted(atMs: Long)

        /** The open reel ended. [watchedMs] is capped at [Config.maxReelMs]. */
        fun onReelWatched(watchedMs: Long)

        /** The Reels session became visible or hidden. */
        fun onReelsVisibilityChanged(visible: Boolean, atMs: Long)
    }

    data class Config(
        val maxReelMs: Long = 10 * 60_000L,
        val idleEndMs: Long = 3 * 60_000L,
        val swipeGapMs: Long = 600L,
        val exitGraceMs: Long = 2_000L,
        val resumeWindowMs: Long = 10 * 60_000L,
    )

    var inInstagram: Boolean = false
        private set

    var onReels: Boolean = false
        private set

    private var reelOpen = false
    private var reelStartMs = 0L
    private var lastScrollMs = 0L
    private var lastCountedMs = Long.MIN_VALUE / 2
    private var reelsMissingSinceMs: Long? = null
    private var leftAppSinceMs: Long? = null
    private var lastReelsSeenMs = -1L

    /** True while a timer needs [tick] calls (grace periods or an open reel). */
    val needsTick: Boolean
        get() = leftAppSinceMs != null || reelsMissingSinceMs != null || reelOpen

    fun onInstagramEvent(now: Long) {
        inInstagram = true
        // Back in Instagram within the grace period: it was only an interruption.
        leftAppSinceMs = null
    }

    fun onOtherAppEvent(now: Long) {
        if (inInstagram && leftAppSinceMs == null) leftAppSinceMs = now
    }

    /** Called when the Reels tab check ran inside Instagram. */
    fun onReelsObserved(visible: Boolean, now: Long) {
        if (!inInstagram) return
        if (visible) {
            reelsMissingSinceMs = null
            if (!onReels) enterReels(now)
            lastReelsSeenMs = now
        } else if (onReels && reelsMissingSinceMs == null) {
            reelsMissingSinceMs = now
        }
    }

    /**
     * A scroll event inside Instagram while Reels is open.
     * [fromIndex] and [toIndex] are the item positions, or -1 when Instagram does not report them.
     */
    fun onScroll(fromIndex: Int, toIndex: Int, now: Long) {
        if (!onReels) return
        val hasIndex = fromIndex >= 0 && toIndex >= 0
        val isSwipe = if (hasIndex) {
            fromIndex != toIndex
        } else {
            // No item index: a burst of scroll events is one swipe.
            now - lastScrollMs > config.swipeGapMs
        }
        lastScrollMs = now
        if (isSwipe && now - lastCountedMs > config.swipeGapMs) {
            endReel(now)
            openReel(now)
            listener.onReelCounted(now)
        }
    }

    /** Runs the timers. Call about once a second while [needsTick] is true. */
    fun tick(now: Long) {
        leftAppSinceMs?.let { since ->
            if (now - since >= config.exitGraceMs) leaveInstagram(since)
        }
        reelsMissingSinceMs?.let { since ->
            if (now - since >= config.exitGraceMs) exitReels(since)
        }
        if (reelOpen && now - lastScrollMs >= config.idleEndMs) {
            endReel(lastScrollMs + config.idleEndMs)
        }
    }

    /** Ends everything, e.g. when the service is shutting down. */
    fun shutdown(now: Long) {
        if (inInstagram) leaveInstagram(now)
    }

    private fun enterReels(now: Long) {
        val fresh = lastReelsSeenMs < 0 || now - lastReelsSeenMs > config.resumeWindowMs
        onReels = true
        listener.onReelsVisibilityChanged(true, now)
        openReel(now)
        if (fresh) listener.onReelCounted(now)
    }

    private fun exitReels(endMs: Long) {
        endReel(endMs)
        reelsMissingSinceMs = null
        if (onReels) {
            onReels = false
            listener.onReelsVisibilityChanged(false, endMs)
        }
    }

    private fun leaveInstagram(endMs: Long) {
        exitReels(endMs)
        inInstagram = false
        leftAppSinceMs = null
    }

    private fun openReel(now: Long) {
        reelOpen = true
        reelStartMs = now
        lastScrollMs = now
        lastCountedMs = now
    }

    private fun endReel(endMs: Long) {
        if (!reelOpen) return
        reelOpen = false
        val watched = (endMs - reelStartMs).coerceIn(0L, config.maxReelMs)
        listener.onReelWatched(watched)
    }
}
