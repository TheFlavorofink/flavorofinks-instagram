package com.example.reelscounter

import java.time.Instant
import java.time.ZoneId
import java.time.format.TextStyle
import java.time.temporal.ChronoUnit
import java.util.Locale

/** Pure statistics over stored reel rows. No Android dependencies, so it is unit tested on the JVM. */
object StatsCalc {

    data class Row(val startMs: Long, val durationMs: Long)

    data class DayStat(val label: String, val count: Int, val watchMs: Long)

    data class Summary(
        val todayCount: Int,
        val todayWatchMs: Long,
        val weekCount: Int,
        val weekWatchMs: Long,
        /** Average watch time per reel over the last 7 days, 0 when there are no reels. */
        val weekAvgWatchMs: Long,
        /** The last 7 days, oldest first, today last. */
        val days: List<DayStat>,
        /** Reels per hour of the day for today, index 0 = midnight. */
        val hourly: IntArray,
    )

    /**
     * Builds the summary for [nowMs] in time zone [zone]. Rows older than 6 days before today
     * and rows in the future are ignored.
     */
    fun summarize(
        rows: List<Row>,
        nowMs: Long,
        zone: ZoneId,
        locale: Locale = Locale.getDefault(),
    ): Summary {
        val today = Instant.ofEpochMilli(nowMs).atZone(zone).toLocalDate()
        val dayCounts = IntArray(7)
        val dayWatch = LongArray(7)
        val hourly = IntArray(24)
        var todayCount = 0
        var todayWatch = 0L

        for (row in rows) {
            val local = Instant.ofEpochMilli(row.startMs).atZone(zone)
            val daysAgo = ChronoUnit.DAYS.between(local.toLocalDate(), today).toInt()
            if (daysAgo in 0..6) {
                val index = 6 - daysAgo
                dayCounts[index]++
                dayWatch[index] += row.durationMs
            }
            if (daysAgo == 0) {
                todayCount++
                todayWatch += row.durationMs
                hourly[local.hour]++
            }
        }

        val days = (0..6).map { i ->
            val date = today.minusDays((6 - i).toLong())
            DayStat(
                label = date.dayOfWeek.getDisplayName(TextStyle.SHORT, locale),
                count = dayCounts[i],
                watchMs = dayWatch[i],
            )
        }

        val weekCount = dayCounts.sum()
        val weekWatch = dayWatch.sum()
        return Summary(
            todayCount = todayCount,
            todayWatchMs = todayWatch,
            weekCount = weekCount,
            weekWatchMs = weekWatch,
            weekAvgWatchMs = if (weekCount > 0) weekWatch / weekCount else 0L,
            days = days,
            hourly = hourly,
        )
    }
}
