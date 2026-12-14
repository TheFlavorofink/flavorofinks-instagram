package com.example.reelscounter

import android.Manifest
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.room.Room
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.launch
import java.time.LocalDate
import java.time.ZoneId
import java.time.format.DateTimeFormatter

/**
 * Single access point to the reel data.
 *
 * Writes go through one queue, processed in order on a background thread, so an insert
 * is always applied before the watch-time update that follows it. Nothing runs on the UI thread.
 */
class ReelRepository private constructor(private val appContext: Context) {

    private val dao = Room.databaseBuilder(appContext, ReelDatabase::class.java, "reels.db")
        .build()
        .reelDao()
    private val settings = AppSettings(appContext)
    private val zone: ZoneId = ZoneId.systemDefault()

    private val writes = Channel<suspend () -> Unit>(Channel.UNLIMITED)
    private val writer = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    init {
        writer.launch {
            for (job in writes) {
                try {
                    job()
                } catch (e: Exception) {
                    Log.w(TAG, "Database write failed", e)
                }
            }
        }
        writes.trySend { dao.deleteBefore(System.currentTimeMillis() - KEEP_MS) }
    }

    /**
     * Records one counted reel. [onCounted] gets today's total, on a background thread.
     * Also shows the daily-limit notification once per day when the limit is reached.
     */
    fun recordReel(atMs: Long, onCounted: (Int) -> Unit = {}) {
        writes.trySend {
            dao.insert(ReelEntity(startMs = atMs))
            val today = countToday(atMs)
            val limit = settings.dailyLimit
            val day = dayOf(atMs)
            if (limit > 0 && today >= limit && settings.limitNotifiedDay != day) {
                settings.limitNotifiedDay = day
                notifyLimitReached(today)
            }
            onCounted(today)
        }
    }

    /** Adds watch time to the most recent reel. */
    fun addWatchTime(ms: Long) {
        if (ms <= 0) return
        writes.trySend { dao.addWatchToLatest(ms) }
    }

    /** Full statistics for [nowMs]. Suspends; call from a coroutine. */
    suspend fun summary(nowMs: Long = System.currentTimeMillis()): StatsCalc.Summary {
        val rows = dao.since(nowMs - 8 * DAY_MS).map { StatsCalc.Row(it.startMs, it.durationMs) }
        return StatsCalc.summarize(rows, nowMs, zone)
    }

    suspend fun todayCount(nowMs: Long = System.currentTimeMillis()): Int = countToday(nowMs)

    private suspend fun countToday(nowMs: Long): Int {
        val today = LocalDate.ofInstant(java.time.Instant.ofEpochMilli(nowMs), zone)
        val from = today.atStartOfDay(zone).toInstant().toEpochMilli()
        val to = today.plusDays(1).atStartOfDay(zone).toInstant().toEpochMilli()
        return dao.countBetween(from, to)
    }

    private fun dayOf(ms: Long): String =
        java.time.Instant.ofEpochMilli(ms).atZone(zone).toLocalDate()
            .format(DateTimeFormatter.ISO_LOCAL_DATE)

    private fun notifyLimitReached(count: Int) {
        ensureChannel()
        if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(
                appContext, Manifest.permission.POST_NOTIFICATIONS
            ) != PackageManager.PERMISSION_GRANTED
        ) return
        val notification: Notification = NotificationCompat.Builder(appContext, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_reel)
            .setContentTitle("Daily reel limit reached")
            .setContentText("You have watched $count reels today.")
            .setAutoCancel(true)
            .build()
        try {
            NotificationManagerCompat.from(appContext).notify(NOTIFICATION_ID, notification)
        } catch (e: SecurityException) {
            Log.w(TAG, "Notification permission missing", e)
        }
    }

    private fun ensureChannel() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val manager = appContext.getSystemService(NotificationManager::class.java)
        if (manager.getNotificationChannel(CHANNEL_ID) == null) {
            manager.createNotificationChannel(
                NotificationChannel(CHANNEL_ID, "Daily reel limit", NotificationManager.IMPORTANCE_DEFAULT)
            )
        }
    }

    companion object {
        private const val TAG = "ReelRepository"
        private const val CHANNEL_ID = "daily_limit"
        private const val NOTIFICATION_ID = 1001
        private const val DAY_MS = 24L * 60L * 60L * 1000L
        private const val KEEP_MS = 60L * DAY_MS

        @Volatile
        private var instance: ReelRepository? = null

        fun get(context: Context): ReelRepository =
            instance ?: synchronized(this) {
                instance ?: ReelRepository(context.applicationContext).also { instance = it }
            }
    }
}
