---
title: Activity and app lifecycle
module: 3
position: 1
minutes: 45
objectives:
  - Explain lifecycle states
  - Survive configuration changes and process death
  - Use lifecycle-aware components
skills: [android-app-architecture]
sources:
  - title: "Android Developers: The activity lifecycle"
    url: https://developer.android.com/guide/components/activities/activity-lifecycle
  - title: "Android Developers: Save UI states"
    url: https://developer.android.com/topic/libraries/architecture/saving-states
  - title: "Android Developers: Processes and app lifecycle"
    url: https://developer.android.com/guide/components/activities/process-lifecycle
---

## Why this matters

Android apps don't control their own lifetime. The system creates and destroys activities when the screen rotates, the language or theme changes, or the window resizes, and it kills background processes whenever it needs memory. Users don't care: they expect to come back to exactly what they were doing. Apps that ignore the lifecycle lose form input on rotation, leak resources, crash when restored, or drain the battery by working in the background. Understanding the lifecycle is how you avoid all of that.

## Lifecycle states

An activity moves through **CREATED → STARTED (visible) → RESUMED (in focus)** and back down through **onPause → onStop → onDestroy**. Key events:

- **Configuration change** (rotation, dark mode, locale, window resize): the activity is destroyed and recreated by default; `ViewModel`s survive, `remember` state doesn't.
- **Going to the background** (home button, another app): `onPause`, `onStop`; the process stays alive for a while.
- **Process death**: the system kills a background process to reclaim memory, without calling `onDestroy`. When the user returns, Android recreates the activity and restores **saved instance state** (a small `Bundle`), but ViewModels and all in-memory data are gone.

## What survives what

The example models where different kinds of state live and runs three scenarios, printing what the user sees afterwards:

```kotlin
class Process {                                          // everything in memory dies with the process
    val viewModels = mutableMapOf<String, MutableMap<String, String>>()
}
class SavedState(val bundle: MutableMap<String, String> = mutableMapOf())   // kept by the system across process death
class Screen(val process: Process, val saved: SavedState) {
    var rememberState = "draft (remember)"                                  // lives in the composition only
    val vm = process.viewModels.getOrPut("orders") { mutableMapOf("filter" to "all") }
    fun userEdits() { rememberState = "half-typed note"; saved.bundle["query"] = "pizza"; vm["filter"] = "open orders"; vm["list"] = "loaded 50 orders" }
    fun show(label: String) = println("%-34s remember='%s' saveable='%s' viewModel filter='%s' list='%s'".format(
        label, rememberState, saved.bundle["query"] ?: "", vm["filter"], vm["list"] ?: "(reload from repository)"))
}
fun main() {
    val p = Process(); val s = SavedState()
    val first = Screen(p, s); first.userEdits(); first.show("before anything happens:")
    Screen(p, s).show("after rotation (activity recreated):")
    Screen(Process(), s).show("after process death and return:")
    Screen(Process(), SavedState()).show("after the user swipes the app away:")
}
```

```text
before anything happens:           remember='half-typed note' saveable='pizza' viewModel filter='open orders' list='loaded 50 orders'
after rotation (activity recreated): remember='draft (remember)' saveable='pizza' viewModel filter='open orders' list='loaded 50 orders'
after process death and return:    remember='draft (remember)' saveable='pizza' viewModel filter='all' list='(reload from repository)'
after the user swipes the app away: remember='draft (remember)' saveable='' viewModel filter='all' list='(reload from repository)'
```

Rotation keeps ViewModel state and saved state but loses plain `remember` state. Process death keeps only saved instance state: the ViewModel is new, so it must reload data from the repository (database or network) and restore small UI state such as filters from `SavedStateHandle`. When the user swipes the app away from recents, they've chosen to leave, so nothing is restored. That's why the rule is: **persistent data in a database, screen state in a ViewModel, small essential UI state in saved state** (`rememberSaveable` or `SavedStateHandle`), and never large objects in the bundle (it's limited in size).

## Testing process death

Use **Don't keep activities** in Developer options (destroys activities when leaving them), or put the app in the background and run `adb shell am kill com.example.app`, then return to it. Many crashes found in production ("lateinit property has not been initialized") come from code that assumed in-memory state still exists.

## Lifecycle-aware code

- Collect flows with **`collectAsStateWithLifecycle()`** (Compose) or `repeatOnLifecycle(Lifecycle.State.STARTED)` so collection stops when the app isn't visible.
- Use **`LifecycleEventObserver`** or `DisposableEffect` to start and stop resources such as camera, location and sensors.
- Do work that must finish even if the user leaves with **WorkManager** (lesson 4.3), not in an activity.
- Since Android 15, apps targeting API 35 draw **edge-to-edge** by default; handle window insets.

## Common mistakes

- **Large data in saved instance state** (`TransactionTooLargeException`).
- **Assuming the ViewModel survives process death.**
- **Collecting flows in the background**, wasting battery.
- **Holding an Activity reference** in a ViewModel or singleton (memory leak).
- **Disabling configuration changes in the manifest** to avoid handling them.

## Try it

A long checkout form loses everything the user typed when they switch to their banking app to copy a code, but only sometimes. Explain and fix.

Possible answer: while the user is in the banking app, the system sometimes kills the checkout app's process to free memory; on return, the activity is recreated but form fields held in `remember` or only in the ViewModel are gone. Keep the form's input in the ViewModel backed by `SavedStateHandle` (or `rememberSaveable` for each field), save drafts of long forms to local storage, and test with "Don't keep activities" or `adb shell am kill`.

## Summary

- Activities move through created, started and resumed states; configuration changes recreate them; the system can kill background processes at any time.
- ViewModels survive configuration changes but not process death; saved instance state survives process death; databases survive everything.
- Use lifecycle-aware collection and observers, and test process death deliberately.

## Key terms

- **Lifecycle:** The states an activity or other component moves through.
- **Configuration change:** A change such as rotation that recreates activities by default.
- **Process death:** The system killing an app's process to reclaim memory.
- **SavedStateHandle:** A ViewModel API for state that survives process death.
- **Lifecycle-aware component:** Code that reacts to lifecycle changes automatically.
