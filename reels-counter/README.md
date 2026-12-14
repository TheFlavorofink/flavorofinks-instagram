# Reels Counter (Android)

A small Android app that counts the Instagram Reels you watch, how long you watch them,
and shows a floating counter over Instagram while you're on the Reels tab.

## Features

- **Automatic counting.** Each swipe to a new reel in Instagram is one reel.
- **Watch time.** Time per reel runs until your next swipe (capped at 10 minutes).
- **Time views.**
  - Today: reel count and minutes watched.
  - Last 7 days: reels per day.
  - Today by hour.
- **Daily limit.** Set a number of reels per day. A notification appears when you reach it.
- **Floating counter.** A small badge reading "Reels today: N" is shown over Instagram
  while the Reels tab is open. You can turn it off in the app.
- **Private.** All data is stored on the phone in app storage. Nothing is uploaded.
  Records older than 60 days are deleted automatically.

## Build and install

1. Open the `reels-counter/` folder in **Android Studio** (Koala or newer).
   Android Studio will create the Gradle wrapper and download the SDK for you.
2. Run the `app` configuration on an Android phone (Android 8.0 / API 26 or newer),
   or build an APK with *Build > Build APK(s)*.

## First-time setup

1. Open **Reels Counter**.
2. Tap **Turn on accessibility access**, then enable **Reels Counter** in the list.
   Android needs this to see which screen Instagram is showing. The app does not read
   messages, photos or passwords.
3. Tap **Allow notifications** (Android 13+) if you want the daily-limit alert.
4. Optionally set a daily limit and save it.

## How detection works

The accessibility service watches Instagram's screen events:

- It treats the Reels tab as open when the bottom tab labelled "Reels" is selected.
- While that tab is open, a new reel is counted each time the feed moves to a new item.
  When Instagram does not report the item position, a burst of scroll events counts as one swipe.
- Leaving Instagram, or going 3 minutes without a swipe, ends the current reel's timer.

**Limitations to know about:**

- Instagram's screen layout is not a public API. Instagram updates can change the
  labels or events this app relies on. If the count stops working after an update,
  the detection code in `ReelAccessibilityService.kt` (`isOnReelsTab` and `onScrolled`)
  is where to adjust it.
- Reels opened from a profile or the Explore page, outside the Reels tab, are not counted.
- Watch time is an estimate: time from one swipe to the next, not video playback time.
- Android only. iPhone does not allow apps to watch other apps' screens, so it cannot count
  Instagram reels automatically.

## Project layout

```
app/src/main/java/com/example/reelscounter/
  ReelAccessibilityService.kt  detects Reels, counts swipes, times watching, draws the badge
  ReelStats.kt                 stores reels (JSON in SharedPreferences) and builds the stats
  MainActivity.kt              setup screen, stats, daily limit
app/src/main/res/                icons, strings, accessibility config
```

## Status

The code has been written but not yet compiled or run on a device. Build it, then test
the accessibility detection with Instagram before relying on the numbers.
