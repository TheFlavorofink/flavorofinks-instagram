package com.example.reelscounter

import android.content.Context

/** Small user settings, kept in SharedPreferences. */
class AppSettings(context: Context) {

    private val prefs = context.applicationContext
        .getSharedPreferences("settings", Context.MODE_PRIVATE)

    /** Daily reel goal. 0 means no limit. */
    var dailyLimit: Int
        get() = prefs.getInt("daily_limit", 0)
        set(value) = prefs.edit().putInt("daily_limit", value.coerceAtLeast(0)).apply()

    /** Whether the floating counter is shown over Instagram. */
    var badgeEnabled: Boolean
        get() = prefs.getBoolean("badge_enabled", true)
        set(value) = prefs.edit().putBoolean("badge_enabled", value).apply()

    /** Last saved badge position, in pixels. */
    var badgeX: Int
        get() = prefs.getInt("badge_x", 24)
        set(value) = prefs.edit().putInt("badge_x", value).apply()

    var badgeY: Int
        get() = prefs.getInt("badge_y", 240)
        set(value) = prefs.edit().putInt("badge_y", value).apply()

    /** Day (yyyy-MM-dd) on which the limit notification was last shown, so it fires once a day. */
    var limitNotifiedDay: String
        get() = prefs.getString("limit_notified_day", "") ?: ""
        set(value) = prefs.edit().putString("limit_notified_day", value).apply()

    /** When Reels was last seen on screen, in epoch milliseconds. 0 if never. */
    var reelsLastSeenMs: Long
        get() = prefs.getLong("reels_last_seen", 0L)
        set(value) = prefs.edit().putLong("reels_last_seen", value).apply()

    /** Whether the notification permission has already been requested once. */
    var notificationsAsked: Boolean
        get() = prefs.getBoolean("notifications_asked", false)
        set(value) = prefs.edit().putBoolean("notifications_asked", value).apply()
}
