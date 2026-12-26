---
title: Background work with WorkManager
module: 4
position: 3
minutes: 40
objectives:
  - Choose the right background API
  - Schedule reliable work
  - Respect battery and system limits
skills: [android-data-quality-release]
sources:
  - title: "Android Developers: Guide to background work"
    url: https://developer.android.com/develop/background-work/background-tasks
  - title: "Android Developers: WorkManager, define work requests"
    url: https://developer.android.com/develop/background-work/background-tasks/persistent/getting-started/define-work
  - title: "Android Developers: Foreground service types"
    url: https://developer.android.com/develop/background-work/services/fgs/service-types
---

## Why this matters

Some work must happen even if the user leaves the app or the phone restarts: uploading photos, syncing offline changes, refreshing data overnight. But Android aggressively limits background activity to save battery: Doze mode, App Standby buckets, background execution limits, and restrictions on starting foreground services. Apps that fight these limits get killed, drain batteries and receive bad reviews. **WorkManager** is the recommended way to schedule deferrable, guaranteed work that respects them.

## Choosing the right tool

| Need | Use |
|---|---|
| Work tied to the screen (load a list) | Coroutines in `viewModelScope` |
| Must complete, can wait for good conditions (sync, upload, cleanup) | **WorkManager** (one-time or periodic) |
| User-visible, ongoing, must not be interrupted (navigation, music, call, workout) | **Foreground service** with a declared type and notification |
| Large user-initiated download or upload | User-initiated data transfer jobs (Android 14+) or WorkManager with expedited/long-running work |
| Exact time (alarm clock, calendar reminder) | `AlarmManager` exact alarms (restricted permission) |

## WorkManager in Kotlin

```kotlin
class SyncWorker(ctx: Context, params: WorkerParameters, private val repo: SyncRepository) : CoroutineWorker(ctx, params) {
    override suspend fun doWork(): Result = try {
        repo.pushPendingChanges(); repo.pullUpdates(); Result.success()
    } catch (e: IOException) {
        if (runAttemptCount < 5) Result.retry() else Result.failure()
    }
}

val request = PeriodicWorkRequestBuilder<SyncWorker>(6, TimeUnit.HOURS)
    .setConstraints(Constraints(requiredNetworkType = NetworkType.UNMETERED, requiresBatteryNotLow = true))
    .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS)
    .build()
WorkManager.getInstance(context).enqueueUniquePeriodicWork("sync", ExistingPeriodicWorkPolicy.KEEP, request)
```

Work is persisted in WorkManager's own database, survives reboots, and runs when **constraints** are met. **Unique work** prevents duplicates; **chaining** (`beginWith(a).then(b)`) builds pipelines; periodic work has a minimum interval of 15 minutes.

## How constraints and backoff play out

The example simulates a day for a sync job with an unmetered-network and battery-not-low constraint and exponential backoff on failures (WorkManager's real timing also depends on Doze and the app's standby bucket):

```kotlin
data class Conditions(val hour: Int, val wifi: Boolean, val batteryOk: Boolean, val serverUp: Boolean)

fun main() {
    val day = (0 until 24).map { h -> Conditions(h, wifi = h < 8 || h >= 18, batteryOk = h !in 15..17, serverUp = h !in 6..7) }
    var nextRun = 0.0; var attempt = 0; val baseBackoffMin = 0.5; val periodH = 6.0
    var lastSuccess = -1.0; val log = mutableListOf<String>()
    var t = 0.0
    while (t < 24.0) {
        val c = day[t.toInt()]
        if (t >= nextRun) {
            if (!c.wifi || !c.batteryOk) { t += 0.25; continue }                  // waits until constraints are met
            if (c.serverUp) {
                log += "%05.2f h sync succeeded (attempt %d)".format(t, attempt + 1)
                attempt = 0; lastSuccess = t; nextRun = t + periodH
            } else {
                val backoff = minOf(baseBackoffMin * (1 shl attempt), 300.0)       // minutes; capped (WorkManager caps at 5 h)
                log += "%05.2f h sync failed (server down), retry in %.1f min".format(t, backoff)
                attempt++; nextRun = t + backoff / 60
            }
        }
        t += 0.25
    }
    log.forEach(::println)
    println("successful syncs: ${log.count { "succeeded" in it }}, failed attempts: ${log.count { "failed" in it }}")
}
```

```text
00.00 h sync succeeded (attempt 1)
06.00 h sync failed (server down), retry in 0.5 min
06.25 h sync failed (server down), retry in 1.0 min
06.50 h sync failed (server down), retry in 2.0 min
06.75 h sync failed (server down), retry in 4.0 min
07.00 h sync failed (server down), retry in 8.0 min
07.25 h sync failed (server down), retry in 16.0 min
07.75 h sync failed (server down), retry in 32.0 min
18.00 h sync succeeded (attempt 8)
successful syncs: 2, failed attempts: 7
```

The job ran when Wi-Fi was available and backed off with growing delays while the server was down at 6:00 (the simulation checks every 15 minutes, so short delays round up to the next check) instead of hammering it. By the time the server recovered, the phone had left Wi-Fi, so the retry waited for the constraint and succeeded in the evening. Without constraints and backoff, the same job would use mobile data, drain the battery and flood a struggling server with retries.

## Respecting the system

- **Doze and App Standby buckets** delay background work for apps the user rarely opens; don't try to work around them.
- **Foreground services** need a declared type (`dataSync`, `location`, `mediaPlayback`, ...) and matching permission since Android 14, and Android 15 limits `dataSync` services to about six hours per day; prefer WorkManager for sync.
- **Notifications** need the `POST_NOTIFICATIONS` runtime permission on Android 13+.
- Test with `adb shell dumpsys deviceidle force-idle` (Doze) and App Inspection's Background Task Inspector.

## Common mistakes

- **Long work in `viewModelScope`** that must survive leaving the app.
- **Foreground services for ordinary sync.**
- **Periodic work enqueued again on every app start** without unique work (duplicates).
- **Retrying instantly in a loop.**
- **No constraints**, syncing large data on mobile networks.

## Try it

A photo-backup app should upload new photos, but only on Wi-Fi and while charging, and show progress for large uploads the user started manually. How would you design it?

Possible answer: automatic backups: a unique periodic (or content-triggered) WorkManager request with `NetworkType.UNMETERED` and `requiresCharging` constraints, uploading in batches with exponential backoff and resuming where it stopped; manual uploads of large albums: a one-time expedited or long-running worker (or a user-initiated data transfer job) that shows a progress notification via `setForeground`, without the charging constraint; store upload state in Room so restarts continue cleanly.

## Summary

- Use coroutines for screen work, WorkManager for deferrable guaranteed work, foreground services for ongoing user-visible tasks.
- WorkManager persists work, applies constraints, retries with backoff and supports unique, chained and periodic work.
- Respect Doze, standby buckets, foreground service rules and notification permissions; test them.

## Key terms

- **WorkManager:** Jetpack's API for persistent, constraint-aware background work.
- **Constraint:** A condition (network, charging, battery) required before work runs.
- **Backoff policy:** How retry delays grow after failures.
- **Foreground service:** A service doing user-visible work with an ongoing notification.
- **Doze:** A power-saving mode that defers background activity.
