package com.example.reelscounter

import android.Manifest
import android.app.Activity
import android.content.ComponentName
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast
import java.util.Locale

class MainActivity : Activity() {

    private lateinit var stats: ReelStats
    private lateinit var statusText: TextView
    private lateinit var statsText: TextView
    private lateinit var limitInput: EditText

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        stats = ReelStats(this)

        val pad = (16 * resources.displayMetrics.density).toInt()
        val column = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(pad, pad, pad, pad)
        }

        column.addView(TextView(this).apply {
            text = "Reels Counter"
            textSize = 24f
            setPadding(0, 0, 0, pad / 2)
        })

        statusText = TextView(this).apply { textSize = 15f }
        column.addView(statusText)

        column.addView(Button(this).apply {
            text = "Turn on accessibility access"
            setOnClickListener {
                startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
            }
        })

        column.addView(Button(this).apply {
            text = "Allow notifications"
            setOnClickListener {
                if (Build.VERSION.SDK_INT >= 33) {
                    requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 1)
                }
            }
        })

        statsText = TextView(this).apply {
            textSize = 14f
            typeface = android.graphics.Typeface.MONOSPACE
            setPadding(0, pad, 0, pad)
        }
        column.addView(statsText)

        column.addView(TextView(this).apply {
            text = "Daily reel limit (0 = no limit)"
            textSize = 15f
        })
        limitInput = EditText(this).apply {
            inputType = android.text.InputType.TYPE_CLASS_NUMBER
            setText(stats.dailyLimit.toString())
        }
        column.addView(limitInput)
        column.addView(Button(this).apply {
            text = "Save limit"
            setOnClickListener {
                val value = limitInput.text.toString().toIntOrNull()?.coerceAtLeast(0) ?: 0
                stats.dailyLimit = value
                limitInput.setText(value.toString())
                Toast.makeText(this@MainActivity, "Limit saved", Toast.LENGTH_SHORT).show()
            }
        })

        column.addView(Switch(this).apply {
            text = "Show floating counter over Instagram"
            textSize = 15f
            isChecked = stats.bubbleEnabled
            setOnCheckedChangeListener { _, checked -> stats.bubbleEnabled = checked }
            setPadding(0, pad, 0, 0)
        })

        setContentView(ScrollView(this).apply {
            addView(column, ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
            ))
        })
    }

    override fun onResume() {
        super.onResume()
        refresh()
    }

    private fun refresh() {
        statusText.text = if (isAccessibilityOn()) {
            "Status: ON. Counting Instagram Reels."
        } else {
            "Status: OFF. Turn on \"Reels Counter\" in accessibility settings."
        }

        val s = stats.summary()
        val out = StringBuilder()
        out.append("Today: ${s.todayCount} reels, ${s.todayMinutes} min watched\n")
        if (stats.dailyLimit > 0) {
            out.append("Limit: ${s.todayCount} / ${stats.dailyLimit}\n")
        }
        out.append("\nLast 7 days (reels per day)\n")
        s.last7Days.forEach { (day, n) ->
            out.append(String.format(Locale.US, "%-4s %s %d\n", day, bar(n), n))
        }
        out.append("\nToday by hour\n")
        if (s.todayCount == 0) {
            out.append("No reels yet today.\n")
        } else {
            for (hour in 0..23) {
                val n = s.hourly[hour]
                if (n > 0) out.append(String.format(Locale.US, "%02d:00 %s %d\n", hour, bar(n), n))
            }
        }
        statsText.text = out.toString()
    }

    private fun bar(n: Int): String = "█".repeat(n.coerceAtMost(30))

    private fun isAccessibilityOn(): Boolean {
        val enabled = Settings.Secure.getString(
            contentResolver,
            Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES,
        ) ?: return false
        val me = ComponentName(this, ReelAccessibilityService::class.java).flattenToString()
        return enabled.split(':').any { it.equals(me, ignoreCase = true) }
    }
}
