package com.example.reelscounter

import android.Manifest
import android.content.ComponentName
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.text.TextUtils
import android.view.View
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import androidx.lifecycle.lifecycleScope
import com.example.reelscounter.databinding.ActivityMainBinding
import kotlinx.coroutines.launch
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.util.Locale

class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private lateinit var settings: AppSettings
    private lateinit var repo: ReelRepository

    private val notificationPermission =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { refreshNotificationButton() }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        settings = AppSettings(this)
        repo = ReelRepository.get(this)

        binding.accessibilityButton.setOnClickListener {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
        }

        binding.limitInput.setText(settings.dailyLimit.takeIf { it > 0 }?.toString() ?: "")
        binding.saveLimitButton.setOnClickListener { saveLimit() }

        binding.badgeSwitch.isChecked = settings.badgeEnabled
        binding.badgeSwitch.setOnCheckedChangeListener { _, checked -> settings.badgeEnabled = checked }

        binding.notificationsButton.setOnClickListener { requestNotifications() }

        // Ask once, on first launch, so the daily-limit alert works without a hunt in Settings.
        if (!settings.notificationsAsked && !notificationsGranted()) {
            settings.notificationsAsked = true
            requestNotifications()
        }
    }

    override fun onResume() {
        super.onResume()
        refresh()
    }

    private fun refresh() {
        binding.statusText.text = if (isAccessibilityOn()) {
            getString(R.string.status_on)
        } else {
            getString(R.string.status_off)
        }
        refreshNotificationButton()
        lifecycleScope.launch { render(repo.summary()) }
    }

    private fun render(s: StatsCalc.Summary) {
        val limit = settings.dailyLimit
        val limitPart = if (limit > 0) " / $limit" else ""
        binding.todayText.text = getString(
            R.string.today_line, s.todayCount, limitPart, formatMinutes(s.todayWatchMs)
        )
        binding.weekText.text = getString(
            R.string.week_line, s.weekCount, formatSeconds(s.weekAvgWatchMs)
        )

        val lastSeen = settings.reelsLastSeenMs
        binding.lastSeenText.text = if (lastSeen > 0) {
            val time = DateTimeFormatter.ofPattern("EEE HH:mm", Locale.getDefault())
                .format(Instant.ofEpochMilli(lastSeen).atZone(ZoneId.systemDefault()))
            getString(R.string.last_seen_line, time)
        } else {
            getString(R.string.last_seen_never)
        }

        binding.weekBarsText.text = s.days.joinToString("\n") { day ->
            String.format(Locale.US, "%-4s %-30s %d", day.label, bar(day.count), day.count)
        }

        binding.hourBarsText.text = if (s.todayCount == 0) {
            getString(R.string.no_reels_today)
        } else {
            (0..23).filter { s.hourly[it] > 0 }.joinToString("\n") { hour ->
                String.format(Locale.US, "%02d:00 %-30s %d", hour, bar(s.hourly[hour]), s.hourly[hour])
            }
        }
    }

    private fun saveLimit() {
        val value = binding.limitInput.text?.toString()?.toIntOrNull()?.coerceIn(0, 10_000) ?: 0
        settings.dailyLimit = value
        binding.limitInput.setText(if (value > 0) value.toString() else "")
        Toast.makeText(this, R.string.limit_saved, Toast.LENGTH_SHORT).show()
        refresh()
    }

    private fun requestNotifications() {
        if (Build.VERSION.SDK_INT >= 33) {
            notificationPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
    }

    private fun notificationsGranted(): Boolean =
        Build.VERSION.SDK_INT < 33 ||
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) ==
            android.content.pm.PackageManager.PERMISSION_GRANTED

    private fun refreshNotificationButton() {
        binding.notificationsButton.visibility =
            if (notificationsGranted()) View.GONE else View.VISIBLE
    }

    private fun isAccessibilityOn(): Boolean {
        val enabled = Settings.Secure.getString(
            contentResolver,
            Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES,
        ) ?: return false
        val me = ComponentName(this, ReelAccessibilityService::class.java).flattenToString()
        val splitter = TextUtils.SimpleStringSplitter(':')
        splitter.setString(enabled)
        return splitter.any { it.equals(me, ignoreCase = true) }
    }

    private fun bar(n: Int): String = "█".repeat(n.coerceAtMost(30))

    private fun formatMinutes(ms: Long): String = String.format(Locale.US, "%.1f min", ms / 60_000.0)

    private fun formatSeconds(ms: Long): String = String.format(Locale.US, "%d s", ms / 1000)
}
