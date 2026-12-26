---
title: Performance and app quality
module: 5
position: 2
minutes: 45
objectives:
  - Measure startup and jank
  - Use baseline profiles
  - Find memory leaks
skills: [android-data-quality-release]
sources:
  - title: "Android Developers: App startup time"
    url: https://developer.android.com/topic/performance/vitals/launch-time
  - title: "Android Developers: Baseline Profiles overview"
    url: https://developer.android.com/topic/performance/baselineprofiles/overview
  - title: "Android Developers: Android vitals"
    url: https://developer.android.com/topic/performance/vitals
---

## Why this matters

Users judge apps in the first seconds: slow start-up, stuttering scrolling and crashes lead to uninstalls and bad reviews. Google Play measures these too: **Android vitals** tracks crash rate, ANR (app not responding) rate, slow start-up, excessive wake-ups and more, and apps that exceed the "bad behaviour" thresholds can get less visibility in the store and warnings on their listing. Performance work on Android is about measuring the right things on real (often modest) devices and fixing the biggest causes.

## What to measure

- **Startup**: time to initial display (TTID) and to full display (TTFD) for cold, warm and hot starts. Play flags cold starts of 5 seconds or more as excessive.
- **Jank**: frames that miss their deadline (16.7 ms at 60 Hz, 8.3 ms at 120 Hz); measure with JankStats, Macrobenchmark and Perfetto traces.
- **ANRs**: the main thread blocked for about 5 seconds when handling input.
- **Memory**: leaks (objects kept alive after their screen is gone), large bitmaps, out-of-memory crashes.
- **Battery and network**: wake-ups, background work, data usage.

Use **Macrobenchmark** for start-up and scrolling on a real device in release mode, the **Android Studio profilers** for CPU, memory and energy, and **Perfetto** system traces for the details. Debug builds are much slower than release builds (no R8, debuggable ART), so never judge performance on them.

## Frame statistics

The example analyses frame durations from a scrolling session (simulated values as JankStats would record) on a 120 Hz device before and after moving image decoding off the main thread:

```python
import numpy as np
rng = np.random.default_rng(21)
def session(heavy_every, heavy_ms):
    frames = rng.gamma(9, 0.6, 3000)                         # typical frame work in ms
    frames[::heavy_every] += rng.uniform(*heavy_ms, frames[::heavy_every].size)   # image decoding on the main thread
    return frames
for label, f in [("before: decoding on main thread", session(12, (8, 30))), ("after: decoding in background, cached", session(200, (2, 6)))]:
    for hz in (60, 120):
        deadline = 1000 / hz
        janky = (f > deadline).mean(); long = (f > 50).sum()
        print(f"{label:40} {hz:3d} Hz: median {np.median(f):4.1f} ms, p95 {np.percentile(f, 95):5.1f} ms, janky {janky:5.1%}, frames over 50 ms: {long}")
```

```text
before: decoding on main thread           60 Hz: median  5.4 ms, p95  22.6 ms, janky  7.2%, frames over 50 ms: 0
before: decoding on main thread          120 Hz: median  5.4 ms, p95  22.6 ms, janky 13.7%, frames over 50 ms: 0
after: decoding in background, cached     60 Hz: median  5.2 ms, p95   8.7 ms, janky  0.0%, frames over 50 ms: 0
after: decoding in background, cached    120 Hz: median  5.2 ms, p95   8.7 ms, janky  6.9%, frames over 50 ms: 0
```

The median frame was fast in both sessions; the problem was the regular spikes from decoding images on the main thread, which pushed the 95th percentile to about 23 ms and made 7% of frames janky at 60 Hz and 14% at 120 Hz. Decoding in the background with caching (image libraries such as Coil do this) removed the spikes: no janky frames at 60 Hz. At 120 Hz about 7% are still late, because ordinary frame work is close to the 8.3 ms budget there, so the next step would be to profile that work itself. Look at percentiles and janky-frame percentages, never averages, and test at the device's real refresh rate.

## Start-up and baseline profiles

- Do less in `Application.onCreate`: initialise libraries lazily (App Startup library), defer non-essential work.
- Show useful content quickly; call `reportFullyDrawn()` when the screen is really ready.
- **Baseline Profiles** list the classes and methods used during start-up and key journeys; Play and ART compile them ahead of time, so they don't run interpreted or JIT-compiled at first launch. Google reports roughly 30% faster code execution from the first launch with them. Generate them with the Baseline Profile Gradle plug-in and Macrobenchmark.
- Keep R8 enabled with full mode optimisation in release builds.

## Memory leaks

A leak keeps a screen's objects alive after it's gone, often through a long-lived object (a singleton, a static listener list, a running coroutine) holding a reference. The example reproduces the classic pattern in plain Kotlin, checking with weak references which "screens" survive garbage collection:

```kotlin
import java.lang.ref.WeakReference

class Screen(val name: String) { val bitmap = ByteArray(5_000_000) }       // pretend each screen holds a 5 MB image
object LocationTracker {                                                   // a singleton living as long as the app
    private val listeners = mutableListOf<(Double) -> Unit>()
    fun addListener(l: (Double) -> Unit) { listeners += l }
    fun removeListener(l: (Double) -> Unit) { listeners -= l }
}
fun openAndCloseScreen(name: String, unregister: Boolean): WeakReference<Screen> {
    val screen = Screen(name)
    val listener: (Double) -> Unit = { speed -> println("${screen.name}: $speed") }   // the lambda captures the screen
    LocationTracker.addListener(listener)
    if (unregister) LocationTracker.removeListener(listener)                 // what onStop/onDispose should do
    return WeakReference(screen)
}
fun main() {
    val leaky = (1..5).map { openAndCloseScreen("leaky screen $it", unregister = false) }
    val clean = (1..5).map { openAndCloseScreen("clean screen $it", unregister = true) }
    repeat(3) { System.gc(); Thread.sleep(100) }
    println("leaky screens still in memory after GC: ${leaky.count { it.get() != null }} of 5 (about ${leaky.count { it.get() != null } * 5} MB)")
    println("clean screens still in memory after GC: ${clean.count { it.get() != null }} of 5")
}
```

```text
leaky screens still in memory after GC: 5 of 5 (about 25 MB)
clean screens still in memory after GC: 0 of 5
```

Every screen whose listener wasn't removed stayed in memory, together with its image, because the singleton still referenced the lambda that captured it; properly unregistered screens were collected. In apps, use lifecycle-aware APIs (`DisposableEffect`, `repeatOnLifecycle`, `viewModelScope`) so cleanup happens automatically, and run **LeakCanary** in debug builds, which detects such leaks and shows the reference chain.

## Common mistakes

- **Measuring debug builds.**
- **Heavy work in `Application.onCreate`.**
- **Main-thread I/O and image decoding.**
- **Listeners and callbacks never unregistered.**
- **Ignoring Android vitals** in Play Console.

## Try it

Play Console shows your app's ANR rate above the bad-behaviour threshold, mostly on low-end devices during start-up. What do you investigate and change?

Possible answer: read the ANR traces in Play Console to find what the main thread was doing (often disk or network I/O, database migrations, SharedPreferences commits, large JSON parsing, or library initialisation in `Application.onCreate`); move that work off the main thread or make it lazy, use App Startup to order initialisers, add a baseline profile, test on a low-end device with Macrobenchmark and StrictMode in debug builds, and watch the ANR rate after a staged rollout.

## Summary

- Measure start-up, jank, ANRs, memory and battery on real devices in release builds; Play's Android vitals reports them from users.
- Look at percentiles and janky-frame rates; remove main-thread spikes such as I/O and image decoding.
- Use baseline profiles and lazy initialisation for start-up, lifecycle-aware cleanup and LeakCanary for leaks.

## Key terms

- **Jank:** Visible stutter from frames missing their deadline.
- **ANR:** App Not Responding, when the main thread is blocked too long.
- **Baseline Profile:** A list of code paths compiled ahead of time for faster start-up.
- **Memory leak:** Memory kept alive by references that should have been released.
- **Android vitals:** Play Console's quality metrics from real users.
