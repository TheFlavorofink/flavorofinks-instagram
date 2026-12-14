package com.example.reelscounter

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale

/**
 * Stores one record per watched reel (start time + how long it was watched) in
 * SharedPreferences as JSON, and turns those records into the numbers the screen shows.
 * Nothing leaves the device. Records older than 60 days are dropped.
 */
class ReelStats(context: Context) {

    data class Reel(val startMs: Long, val durationMs: Long)

    data class Summary(
        val todayCount: Int,
        val todayMinutes: Long,
        /** Label (e.g. "Mon") and reel count, oldest day first, today last. */
        val last7Days: List<Pair<String, Int>>,
        /** Reels started per hour of the day, index 0 = midnight. */
        val hourly: IntArray,
    )

    private val prefs = context.applicationContext
        .getSharedPreferences("reels", Context.MODE_PRIVATE)

    /** Daily reel goal. 0 means no limit. */
    var dailyLimit: Int
        get() = prefs.getInt("limit", 0)
        set(value) = prefs.edit().putInt("limit", value.coerceAtLeast(0)).apply()

    /** Whether the floating counter is shown over Instagram. */
    var bubbleEnabled: Boolean
        get() = prefs.getBoolean("bubble", true)
        set(value) = prefs.edit().putBoolean("bubble", value).apply()

    fun addReel(startMs: Long) {
        val list = prune(load())
        list.add(Reel(startMs, 0L))
        save(list)
    }

    /** Sets the watch time of the most recent reel. */
    fun closeLastReel(durationMs: Long) {
        val list = load()
        if (list.isEmpty()) return
        val last = list.removeAt(list.lastIndex)
        list.add(last.copy(durationMs = durationMs.coerceAtLeast(0L)))
        save(list)
    }

    fun summary(now: Long = System.currentTimeMillis()): Summary {
        val reels = load()
        val todayStart = startOfDay(now)
        val hourly = IntArray(24)
        val dayCounts = IntArray(7)
        var todayCount = 0
        var todayMs = 0L

        for (reel in reels) {
            val daysAgo = Math.round((todayStart - startOfDay(reel.startMs)).toDouble() / DAY_MS).toInt()
            if (daysAgo in 0..6) dayCounts[6 - daysAgo]++
            if (daysAgo == 0) {
                todayCount++
                todayMs += reel.durationMs
                hourly[hourOf(reel.startMs)]++
            }
        }

        val formatter = SimpleDateFormat("EEE", Locale.getDefault())
        val last7 = (0..6).map { i ->
            val dayStart = startOfDay(now - (6 - i) * DAY_MS)
            formatter.format(Date(dayStart)) to dayCounts[i]
        }

        return Summary(
            todayCount = todayCount,
            todayMinutes = todayMs / 60_000L,
            last7Days = last7,
            hourly = hourly,
        )
    }

    private fun load(): MutableList<Reel> {
        val result = mutableListOf<Reel>()
        val array = try {
            JSONArray(prefs.getString(KEY_REELS, "[]"))
        } catch (e: org.json.JSONException) {
            JSONArray()
        }
        for (i in 0 until array.length()) {
            val o = array.getJSONObject(i)
            result.add(Reel(o.getLong("s"), o.getLong("d")))
        }
        return result
    }

    private fun save(list: List<Reel>) {
        val array = JSONArray()
        list.forEach { reel ->
            array.put(JSONObject().put("s", reel.startMs).put("d", reel.durationMs))
        }
        prefs.edit().putString(KEY_REELS, array.toString()).apply()
    }

    private fun prune(list: MutableList<Reel>): MutableList<Reel> {
        val cutoff = System.currentTimeMillis() - KEEP_DAYS * DAY_MS
        list.removeAll { it.startMs < cutoff }
        return list
    }

    private fun startOfDay(ms: Long): Long = Calendar.getInstance().apply {
        timeInMillis = ms
        set(Calendar.HOUR_OF_DAY, 0)
        set(Calendar.MINUTE, 0)
        set(Calendar.SECOND, 0)
        set(Calendar.MILLISECOND, 0)
    }.timeInMillis

    private fun hourOf(ms: Long): Int = Calendar.getInstance().apply {
        timeInMillis = ms
    }.get(Calendar.HOUR_OF_DAY)

    companion object {
        private const val KEY_REELS = "reels_json"
        private const val KEEP_DAYS = 60L
        private const val DAY_MS = 24L * 60L * 60L * 1000L
    }
}
