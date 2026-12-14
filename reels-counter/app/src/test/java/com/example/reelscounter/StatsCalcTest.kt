package com.example.reelscounter

import org.junit.Assert.assertEquals
import org.junit.Test
import java.time.ZoneId
import java.time.ZonedDateTime
import java.util.Locale

class StatsCalcTest {

    private val zone = ZoneId.of("America/New_York")
    private val locale = Locale.US

    private fun at(y: Int, mo: Int, d: Int, h: Int, mi: Int = 0): Long =
        ZonedDateTime.of(y, mo, d, h, mi, 0, 0, zone).toInstant().toEpochMilli()

    @Test
    fun counts_today_and_hours_in_local_time() {
        val now = at(2026, 12, 14, 15, 30)
        val rows = listOf(
            StatsCalc.Row(at(2026, 12, 14, 9, 5), 30_000),
            StatsCalc.Row(at(2026, 12, 14, 9, 50), 60_000),
            StatsCalc.Row(at(2026, 12, 14, 23, 59), 10_000),
        )
        val s = StatsCalc.summarize(rows, now, zone, locale)
        assertEquals(3, s.todayCount)
        assertEquals(100_000L, s.todayWatchMs)
        assertEquals(2, s.hourly[9])
        assertEquals(1, s.hourly[23])
    }

    @Test
    fun reel_just_after_midnight_belongs_to_new_day() {
        val now = at(2026, 12, 14, 0, 10)
        val rows = listOf(
            StatsCalc.Row(at(2026, 12, 13, 23, 50), 1_000), // yesterday
            StatsCalc.Row(at(2026, 12, 14, 0, 5), 1_000),   // today
        )
        val s = StatsCalc.summarize(rows, now, zone, locale)
        assertEquals(1, s.todayCount)
        assertEquals(1, s.days.last().count)
        assertEquals(1, s.days[5].count)
    }

    @Test
    fun seven_day_window_excludes_older_and_future_rows() {
        val now = at(2026, 12, 14, 12)
        val rows = listOf(
            StatsCalc.Row(at(2026, 12, 7, 12), 1_000),   // 7 days ago: outside window
            StatsCalc.Row(at(2026, 12, 8, 12), 2_000),   // 6 days ago: inside
            StatsCalc.Row(at(2026, 12, 15, 12), 5_000),  // future: ignored
        )
        val s = StatsCalc.summarize(rows, now, zone, locale)
        assertEquals(1, s.weekCount)
        assertEquals(2_000L, s.weekWatchMs)
        assertEquals(2_000L, s.weekAvgWatchMs)
        assertEquals(1, s.days.first().count)
    }

    @Test
    fun dst_change_does_not_shift_day_buckets() {
        // 8 Mar 2026 is the US spring-forward day (23-hour day).
        val now = at(2026, 3, 9, 10)
        val rows = listOf(StatsCalc.Row(at(2026, 3, 8, 23, 30), 1_000))
        val s = StatsCalc.summarize(rows, now, zone, locale)
        assertEquals(0, s.todayCount)
        assertEquals(1, s.days[5].count)
    }

    @Test
    fun empty_input_gives_zeros() {
        val s = StatsCalc.summarize(emptyList(), at(2026, 12, 14, 12), zone, locale)
        assertEquals(0, s.todayCount)
        assertEquals(0, s.weekCount)
        assertEquals(0L, s.weekAvgWatchMs)
        assertEquals(7, s.days.size)
    }
}
