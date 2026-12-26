---
title: Coroutines and Flow
module: 3
position: 3
minutes: 45
objectives:
  - Run asynchronous work with coroutines
  - Choose dispatchers and scopes
  - Stream data with Flow
skills: [android-app-architecture]
sources:
  - title: "Android Developers: Kotlin coroutines on Android"
    url: https://developer.android.com/kotlin/coroutines
  - title: "Kotlin documentation: Coroutines guide"
    url: https://kotlinlang.org/docs/coroutines-guide.html
  - title: "Android Developers: Kotlin flows on Android"
    url: https://developer.android.com/kotlin/flow
---

## Why this matters

Android's main thread draws the UI; block it for a few hundred milliseconds and the app stutters, block it for about five seconds and the system shows an "App Not Responding" dialog. Network calls, database queries and file work must happen elsewhere, and their results must come back safely, without leaks when the user leaves the screen. **Coroutines** make asynchronous code look sequential and cancel automatically with their scope; **Flow** streams values over time (database changes, search results, sensor readings). Together they're the standard concurrency model of modern Android.

## Coroutine basics

- A `suspend` function can pause without blocking a thread (`delay`, network and database calls).
- Coroutines run in a **scope**: `viewModelScope` (cancelled when the ViewModel is cleared), `lifecycleScope`, or scopes you create. This is **structured concurrency**: children finish or are cancelled with their parent; errors propagate up.
- **Dispatchers**: `Main` for UI, `IO` for blocking I/O, `Default` for CPU work. Room, Retrofit and DataStore are main-safe already; use `withContext(Dispatchers.IO)` for your own blocking calls.
- `launch` starts work without a result; `async`/`await` for results, often in parallel.

## Parallel work, cancellation and timeouts

The example (real kotlinx.coroutines, timings rounded) loads a profile and its orders sequentially and in parallel, cancels a slow job, and applies a timeout:

```kotlin
import kotlinx.coroutines.*
import kotlin.system.measureTimeMillis

suspend fun loadProfile(): String { delay(300); return "profile" }
suspend fun loadOrders(): List<Int> { delay(400); return listOf(1, 2, 3) }

fun main() = runBlocking {
    val seq = measureTimeMillis { loadProfile(); loadOrders() }
    val par = measureTimeMillis { coroutineScope { val p = async { loadProfile() }; val o = async { loadOrders() }; p.await(); o.await() } }
    println("sequential ~${seq / 100 * 100} ms, parallel with async ~${par / 100 * 100} ms")

    val job = launch {
        try { repeat(10) { i -> delay(100); println("  syncing chunk $i") } }
        finally { println("  cleanup ran after cancellation") }
    }
    delay(350); job.cancelAndJoin()
    println("job cancelled: ${job.isCancelled}")

    val result = withTimeoutOrNull(250) { loadOrders() }
    println("orders with a 250 ms timeout: ${result ?: "timed out, show cached data"}")

    val handler = CoroutineExceptionHandler { _, e -> println("caught: ${e.message}") }
    val scope = CoroutineScope(SupervisorJob() + handler)
    val a = scope.launch { delay(50); error("image download failed") }
    val b = scope.launch { delay(100); println("  other work in the supervisor scope still finished") }
    joinAll(a, b)
}
```

```text
sequential ~700 ms, parallel with async ~400 ms
  syncing chunk 0
  syncing chunk 1
  syncing chunk 2
  cleanup ran after cancellation
job cancelled: true
orders with a 250 ms timeout: timed out, show cached data
caught: image download failed
  other work in the supervisor scope still finished
```

Running independent loads in parallel takes as long as the slowest, not the sum. Cancellation is cooperative: `delay` and other suspending calls check for it, and `finally` blocks run, so resources are cleaned up. Timeouts give a fallback instead of an endless spinner. With a `SupervisorJob` (which `viewModelScope` uses), one failing child doesn't cancel its siblings.

## Flow

A `Flow` is a cold stream: it runs when collected. `StateFlow` holds a current value (UI state); `SharedFlow` broadcasts events. Operators transform streams: `map`, `filter`, `combine`, `debounce`, `distinctUntilChanged`, `flatMapLatest`, `catch`, `retry`.

A classic use is search-as-you-type: wait until typing pauses, skip repeated queries, and cancel the previous search when a new query arrives:

```kotlin
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.*

@OptIn(FlowPreview::class, ExperimentalCoroutinesApi::class)
fun main() = runBlocking {
    var calls = 0
    suspend fun search(q: String): List<String> { calls++; delay(150); return listOf("pizza", "pasta", "paella", "pie").filter { it.startsWith(q) } }
    val typing = flow {                                    // keystrokes with the time gaps a user might leave
        for ((text, gapMs) in listOf("p" to 80L, "pi" to 90L, "piz" to 400L, "pi" to 60L, "pa" to 400L, "pa" to 400L)) { emit(text); delay(gapMs) }
    }
    typing
        .debounce(200)                                     // wait for a pause in typing
        .distinctUntilChanged()                            // ignore repeats
        .flatMapLatest { q -> flow { emit(q to search(q)) } }   // cancel the previous search if a new query arrives
        .collect { (q, r) -> println("show results for '$q': $r") }
    println("network calls made: $calls for 6 keystrokes")
}
```

```text
show results for 'piz': [pizza]
show results for 'pa': [pasta, paella]
network calls made: 2 for 6 keystrokes
```

Six keystrokes produced only the searches the user actually paused on, and repeated queries were skipped, saving network calls and avoiding results arriving out of order.

## Collecting safely in the UI

In Compose, `val state by viewModel.uiState.collectAsStateWithLifecycle()`; in other code, `repeatOnLifecycle(STARTED) { flow.collect { ... } }`. Expose `StateFlow` from ViewModels using `stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), initial)` so upstream work stops shortly after the screen is gone but survives rotation.

## Common mistakes

- **`GlobalScope`** or unscoped coroutines that leak.
- **Blocking calls on `Dispatchers.Main`.**
- **Catching `CancellationException`** and swallowing it, breaking cancellation.
- **Collecting flows without lifecycle awareness.**
- **Using `SharedFlow` for state** or `StateFlow` for one-off events without care.

## Try it

A ViewModel loads a user, then their friends, then each friend's latest post one by one, taking several seconds. How would you speed it up and keep it safe?

Possible answer: load the user first (friends depend on it), then load the friends' posts in parallel with `coroutineScope { friends.map { async { repo.latestPost(it.id) } }.awaitAll() }` (limited with a `Semaphore` or chunks if there are many), all inside `viewModelScope` so it's cancelled if the user leaves; add `withTimeoutOrNull` or per-item error handling so one slow or failing request doesn't block the whole screen; and show partial results as they arrive, perhaps via a Flow.

## Summary

- Coroutines run asynchronous work in scopes with structured concurrency, cooperative cancellation and dispatchers.
- Use `async` for parallel work, timeouts for fallbacks and supervisor scopes to isolate failures.
- Flow streams values; operators like `debounce`, `distinctUntilChanged` and `flatMapLatest` handle real UI patterns; collect with lifecycle awareness.

## Key terms

- **Coroutine:** A suspendable computation that doesn't block a thread while waiting.
- **Structured concurrency:** Coroutines tied to scopes that manage their lifetime.
- **Dispatcher:** Determines which thread or pool a coroutine runs on.
- **Flow:** A cold asynchronous stream of values.
- **flatMapLatest:** A Flow operator that cancels the previous inner flow when a new value arrives.
