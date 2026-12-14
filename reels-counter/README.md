# Reels Counter (Android)

Counts the Instagram Reels you watch, how long you watch them, and shows a small floating
counter over Instagram while you're on the Reels tab.

## Features

- **Automatic counting.** Each swipe to a new reel counts as one.
- **Watch time.** Time from when a reel appears until your next swipe. A reel with no swipe
  for 3 minutes stops its timer, so idle time doesn't count.
- **Time views.** Today (reels and minutes), the last 7 days (reels per day, average watch
  time per reel), and today by hour.
- **Daily limit.** Set a number of reels per day. A notification appears once per day when
  you reach it.
- **Floating counter.** A "Reels today" badge over Instagram. Drag it anywhere; the position
  is remembered. It can be switched off in the app.
- **Interruptions don't inflate the count.** Pulling down the notification shade, switching
  apps briefly, or the keyboard appearing does not count a reel again. Returning to Reels within
  10 minutes resumes the same session.
- **Private.** Data is stored on the phone in a local database. Nothing is uploaded. Records
  older than 60 days are deleted.

## Build and install

Requirements: Android Studio (Koala or newer), or JDK 17 and the Android SDK for command line.

```
./gradlew testDebugUnitTest assembleDebug     # tests + debug APK
```

The APK is in `app/build/outputs/apk/debug/`. Android 8.0 (API 26) or newer.

A GitHub Actions workflow (`.github/workflows/reels-counter.yml`) runs the same two commands
on every change to this folder and uploads the APK as a build artifact.

## First-time setup

1. Open the app and tap **Turn on accessibility access**, then enable **Reels Counter**.
   Android needs this to see which screen Instagram is showing. The app reads no messages,
   photos or passwords and sends nothing anywhere.
2. Allow notifications when asked (Android 13+), for the daily-limit alert.
3. Optionally set a daily limit.
4. Open Instagram's Reels tab. The app shows "Reels last seen" once it detects the tab, which
   is the quickest way to confirm detection works on your phone.

## How it works

`ReelAccessibilityService` receives Instagram's screen events and asks `ReelTracker` what
happened. The tracker is a pure state machine, with no Android code, and holds the rules:

| Situation | Result |
|---|---|
| Reels tab opens (not seen in the last 10 min) | +1 reel |
| Reels tab reopens within 10 min | no change (same session) |
| Swipe to a different item | +1 reel, previous reel's time saved |
| Shade, keyboard or app switch shorter than 2 s | no change |
| Tab bar missing for longer than 2 s | session ends, time saved |
| No swipe for 3 min | reel's timer stops |
| Leaving Instagram | session ends, time saved |

Reels tab detection looks for an element labelled exactly "Reels" in the bottom bar that is
selected. This avoids matching captions or other text.

`ReelRepository` stores the data in Room (SQLite). All writes go through one ordered queue on a
background thread. `StatsCalc` builds the statistics with `java.time`, so day boundaries follow
the phone's time zone, including daylight-saving changes.

## Known limitations

- **Instagram's layout isn't a public API.** Updates can rename or move the Reels tab. If
  "Reels last seen" stops updating, the detection is in `isReelsTabSelected()` in
  `ReelAccessibilityService.kt`. This is the biggest risk and must be checked on your phone.
- **Full-screen Reels may hide the bottom bar.** If Instagram hides the tab bar while you
  watch, the session ends after 2 seconds and counting stops until the bar returns. Test this
  on your Instagram version.
- **Reels opened outside the Reels tab** (from a profile or Explore) are not counted.
- **Watch time is an estimate**: time from one swipe to the next, not video playback time.
- **The badge intercepts touches in its own small area** because it can be dragged.
- **Android only.** iPhone does not allow apps to observe other apps, so it cannot count
  Instagram Reels automatically.
- **Google Play policy.** Play allows accessibility services only for assistive purposes, so
  usage tracking like this would likely be rejected. It is intended for personal use or
  sideloading.

## Tests

`app/src/test/` holds 19 JVM unit tests for the counting rules (`ReelTrackerTest`) and the
statistics (`StatsCalcTest`). They cover shade flicker, returning to Reels, tab-bar flicker,
repeated scroll events during one swipe, idle timeout, midnight, and daylight-saving changes.

## Project layout

```
app/src/main/java/com/example/reelscounter/
  ReelAccessibilityService.kt  Instagram screen events -> tracker; tab detection
  ReelTracker.kt               pure counting rules (state machine)
  ReelRepository.kt            Room storage, ordered write queue, daily-limit notification
  ReelDatabase.kt              Room entity, DAO and database
  StatsCalc.kt                 pure statistics (day buckets, weekly averages, hourly)
  ReelBadge.kt                 floating draggable counter
  AppSettings.kt               SharedPreferences settings
  MainActivity.kt              setup, statistics, daily limit
app/src/test/java/...          unit tests for ReelTracker and StatsCalc
```

## Status

- **Verified here:** the counting rules and statistics, using the same Kotlin compiler as the
  build, and all 19 unit tests pass.
- **Not yet verified:** the Android code (service, Room, badge, UI). This environment can't
  reach Google's Maven repository, so the Android build has not been run. The first CI run
  or local build will show any compile errors.
- **Not yet verified on a device:** Instagram's Reels detection. Test on a real phone before
  relying on the numbers.
