package com.example.reelscounter

import org.junit.Assert.assertEquals
import org.junit.Test

class ReelTrackerTest {

    private class Recorder : ReelTracker.Listener {
        var counted = 0
        val watched = mutableListOf<Long>()
        val visibility = mutableListOf<Boolean>()

        override fun onReelCounted(atMs: Long) { counted++ }
        override fun onReelWatched(watchedMs: Long) { watched.add(watchedMs) }
        override fun onReelsVisibilityChanged(visible: Boolean, atMs: Long) { visibility.add(visible) }
    }

    private val rec = Recorder()
    private val t = ReelTracker(rec)

    /** Opens Instagram on the Reels tab at [at]. */
    private fun openReelsAt(at: Long) {
        t.onInstagramEvent(at)
        t.onReelsObserved(true, at)
    }

    @Test
    fun entering_reels_counts_one_reel() {
        openReelsAt(0)
        assertEquals(1, rec.counted)
        assertEquals(listOf(true), rec.visibility)
    }

    @Test
    fun each_swipe_to_new_item_counts_once() {
        openReelsAt(0)
        t.onScroll(0, 1, 1_000)
        t.onScroll(1, 2, 20_000)
        assertEquals(3, rec.counted)
    }

    @Test
    fun repeated_scroll_events_during_one_swipe_count_once() {
        openReelsAt(0)
        // One swipe emits several events while the animation runs, with the same from/to.
        t.onScroll(0, 1, 1_000)
        t.onScroll(0, 1, 1_050)
        t.onScroll(0, 1, 1_100)
        assertEquals(2, rec.counted)
    }

    @Test
    fun scroll_without_index_counts_a_burst_once() {
        openReelsAt(0)
        // Instagram gives no item index: 5 events in 100 ms is one swipe.
        for (ms in 1_000L..1_400L step 100L) t.onScroll(-1, -1, ms)
        assertEquals(2, rec.counted)
    }

    @Test
    fun notification_shade_flicker_does_not_count_again() {
        openReelsAt(0)
        t.onOtherAppEvent(5_000)           // shade pulled down
        t.onInstagramEvent(5_500)          // back in Instagram 0.5 s later
        t.onReelsObserved(true, 5_600)
        t.tick(10_000)
        assertEquals(1, rec.counted)
        assertEquals(listOf(true), rec.visibility)
    }

    @Test
    fun returning_within_resume_window_does_not_count_again() {
        openReelsAt(0)
        t.onOtherAppEvent(60_000)
        t.tick(63_000)                     // left for 3 s, session ends
        assertEquals(listOf(true, false), rec.visibility)
        openReelsAt(120_000)               // back 1 min later, same reel
        assertEquals(1, rec.counted)
    }

    @Test
    fun returning_after_resume_window_counts_a_reel() {
        openReelsAt(0)
        t.onOtherAppEvent(60_000)
        t.tick(63_000)
        openReelsAt(60_000 + 11 * 60_000L) // 11 min later, new session
        assertEquals(2, rec.counted)
    }

    @Test
    fun tab_bar_flicker_shorter_than_grace_keeps_session() {
        openReelsAt(0)
        t.onReelsObserved(false, 10_000)   // nav bar briefly hidden
        t.onReelsObserved(true, 11_000)    // visible again after 1 s
        t.tick(20_000)
        assertEquals(1, rec.counted)
        assertEquals(listOf(true), rec.visibility)
    }

    @Test
    fun tab_bar_gone_longer_than_grace_ends_session() {
        openReelsAt(0)
        t.onReelsObserved(false, 10_000)
        t.tick(13_000)                     // 3 s, longer than the 2 s grace
        assertEquals(listOf(true, false), rec.visibility)
        assertEquals(1, rec.watched.size)
    }

    @Test
    fun watch_time_runs_until_next_swipe() {
        openReelsAt(0)
        t.onScroll(0, 1, 40_000)           // 40 s on first reel
        t.onScroll(1, 2, 70_000)           // 30 s on second reel
        t.onReelsObserved(false, 80_000)
        t.tick(83_000)
        assertEquals(listOf(40_000L, 30_000L, 10_000L), rec.watched)
    }

    @Test
    fun idle_reel_stops_timing_after_idle_limit() {
        openReelsAt(0)
        t.tick(10 * 60_000L)               // nothing for 10 min
        // Timer stops at the idle limit (3 min), not 10 min.
        assertEquals(listOf(3 * 60_000L), rec.watched)
    }

    @Test
    fun leaving_instagram_ends_the_reel() {
        openReelsAt(0)
        t.onOtherAppEvent(30_000)
        t.tick(33_000)
        assertEquals(listOf(30_000L), rec.watched)
        assertEquals(false, t.inInstagram)
    }

    @Test
    fun swipes_are_ignored_outside_reels() {
        t.onInstagramEvent(0)
        t.onScroll(0, 1, 1_000)            // feed scrolling, not Reels
        assertEquals(0, rec.counted)
    }

    @Test
    fun shutdown_closes_open_reel() {
        openReelsAt(0)
        t.onScroll(0, 1, 5_000)            // first reel ends after 5 s
        t.shutdown(9_000)                  // second reel open for 4 s when shut down
        assertEquals(listOf(5_000L, 4_000L), rec.watched)
    }
}
