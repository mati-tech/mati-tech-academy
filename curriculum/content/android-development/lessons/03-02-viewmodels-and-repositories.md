---
title: ViewModels and repositories
module: 3
position: 2
minutes: 45
objectives:
  - Structure apps in layers
  - Expose UI state from ViewModels
  - Use dependency injection
skills: [android-app-architecture]
sources:
  - title: "Android Developers: Guide to app architecture"
    url: https://developer.android.com/topic/architecture
  - title: "Android Developers: UI layer and state holders"
    url: https://developer.android.com/topic/architecture/ui-layer/stateholders
  - title: "Android Developers: Dependency injection with Hilt"
    url: https://developer.android.com/training/dependency-injection/hilt-android
---

## Why this matters

Putting everything in the screen (network calls, database queries, business rules, UI) works for a demo and collapses in a real app: rotation restarts requests, logic can't be tested without a device, and every feature becomes tangled with every other. Google's recommended architecture separates **UI**, **domain** (optional) and **data** layers, with **ViewModels** holding screen state and **repositories** owning data. Almost every professional Android codebase follows a version of it, so it's also what interviewers and teammates expect.

## The layers

- **UI layer**: composables render **UI state** and send **events**; a **ViewModel** per screen turns events into state changes and exposes state as a `StateFlow`.
- **Domain layer** (optional): use cases with reusable business logic (`PlaceOrderUseCase`).
- **Data layer**: **repositories** expose data (as `Flow`s and `suspend` functions) and hide where it comes from: local database, network, cache. They're the single source of truth.

Dependencies point inward: UI depends on the ViewModel, the ViewModel on repositories, repositories on data sources. Nothing in the data layer knows about screens.

## A ViewModel and repository in Kotlin

The example (plain Kotlin with kotlinx.coroutines, so it runs without Android; in an app the class extends `ViewModel` and uses `viewModelScope`) builds a repository with a fake data source, a ViewModel exposing a sealed UI state through `StateFlow`, and constructor injection, then drives it as a screen would:

```kotlin
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.*

data class Order(val id: Int, val customer: String, val totalCents: Int, val open: Boolean)
interface OrderDataSource { suspend fun fetchOrders(): List<Order> }
class FakeNetwork(private var failNext: Boolean = false) : OrderDataSource {
    override suspend fun fetchOrders(): List<Order> {
        delay(100)
        if (failNext) { failNext = false; error("timeout") }
        return listOf(Order(1, "Ana", 2350, true), Order(2, "Bo", 990, false), Order(3, "Chen", 4120, true))
    }
}
class OrderRepository(private val network: OrderDataSource) {
    private val cache = MutableStateFlow<List<Order>>(emptyList())
    val orders: StateFlow<List<Order>> = cache
    suspend fun refresh() { cache.value = network.fetchOrders() }
}
sealed interface OrdersUiState {
    data object Loading : OrdersUiState
    data class Ready(val visible: List<Order>, val onlyOpen: Boolean) : OrdersUiState
    data class Error(val message: String) : OrdersUiState
}
class OrdersViewModel(private val repo: OrderRepository, private val scope: CoroutineScope) {
    private val onlyOpen = MutableStateFlow(false)
    private val error = MutableStateFlow<String?>(null)
    private val loading = MutableStateFlow(true)
    val uiState: StateFlow<OrdersUiState> = combine(repo.orders, onlyOpen, error, loading) { orders, open, err, isLoading ->
        when {
            err != null -> OrdersUiState.Error(err)
            isLoading -> OrdersUiState.Loading
            else -> OrdersUiState.Ready(if (open) orders.filter { it.open } else orders, open)
        }
    }.stateIn(scope, SharingStarted.Eagerly, OrdersUiState.Loading)
    fun refresh() = scope.launch {
        loading.value = true; error.value = null
        try { repo.refresh() } catch (e: Exception) { error.value = "Couldn't load orders (${e.message}). Tap to retry." }
        loading.value = false
    }
    fun toggleOnlyOpen() { onlyOpen.value = !onlyOpen.value }
}
fun render(s: OrdersUiState) = when (s) {
    OrdersUiState.Loading -> "spinner"
    is OrdersUiState.Error -> "error: ${s.message}"
    is OrdersUiState.Ready -> "list ${s.visible.map { it.customer }} (only open: ${s.onlyOpen})"
}
fun main() = runBlocking {
    val vmScope = CoroutineScope(coroutineContext + Job())                         // plays the role of viewModelScope
    val vm = OrdersViewModel(OrderRepository(FakeNetwork(failNext = true)), vmScope) // dependencies passed in: easy to fake
    val seen = mutableListOf<String>()
    val job = launch { vm.uiState.collect { seen += render(it) } }
    vm.refresh().join(); delay(10)
    vm.refresh().join(); delay(10)
    vm.toggleOnlyOpen(); delay(10)
    job.cancel(); vmScope.cancel()                                                  // like onCleared() cancelling viewModelScope
    seen.distinct().forEachIndexed { i, s -> println("${i + 1}. $s") }
}
```

```text
1. spinner
2. error: Couldn't load orders (timeout). Tap to retry.
3. list [Ana, Bo, Chen] (only open: false)
4. list [Ana, Chen] (only open: true)
```

The distinct states the screen received were a spinner (shown again during the retry), an error with a retry message (the fake network failed once), the full list after retrying, and the filtered list after toggling. The UI never calls the network or decides what to show: it renders whatever state arrives. Because the data source is passed in, the same ViewModel can be tested with fakes (lesson 5.1) and used with a real Retrofit service and Room database in the app.

## Dependency injection

Constructing everything by hand gets tedious as apps grow. **Hilt** (built on Dagger) generates the wiring: annotate classes with `@Inject constructor`, provide interfaces in `@Module`s, and get ViewModels with `hiltViewModel()`. **Koin** is a popular lightweight alternative; small apps can use a manual "app container". Whatever you choose, keep constructors explicit so tests can pass fakes.

```kotlin
@HiltViewModel
class OrdersViewModel @Inject constructor(private val repo: OrderRepository) : ViewModel() { /* uses viewModelScope */ }
```

## Common mistakes

- **Network or database calls in composables or activities.**
- **ViewModels holding Context, Views or Activities** (leaks; use application context via the repository if needed).
- **Exposing `MutableStateFlow`** to the UI instead of a read-only `StateFlow`.
- **Several sources of truth** (the screen keeps its own copy of data).
- **God ViewModels** for many screens.

## Try it

An order detail screen needs to show the order, let the user cancel it, and show a message if cancellation fails. Sketch the ViewModel's public API and UI state.

Possible answer: `data class OrderDetailUiState(val order: Order? = null, val isLoading: Boolean = true, val isCancelling: Boolean = false, val message: String? = null)` (or a sealed type for loading/ready/error with a message field), `val uiState: StateFlow<OrderDetailUiState>`, `fun cancel()`, `fun messageShown()`; the ViewModel gets the order ID from `SavedStateHandle`, observes `repository.order(id)` as a Flow, and on cancel sets `isCancelling`, calls `repository.cancel(id)` in `viewModelScope`, and sets `message` on failure.

## Summary

- Separate UI, optional domain and data layers; repositories are the single source of truth.
- ViewModels turn events into immutable UI state exposed as read-only `StateFlow`.
- Inject dependencies (Hilt, Koin or manual containers) so components can be tested with fakes.

## Key terms

- **ViewModel:** A screen-level state holder that survives configuration changes.
- **Repository:** A data-layer class that exposes and owns data.
- **UI state:** An immutable description of everything a screen shows.
- **StateFlow:** A flow that always has a current value.
- **Dependency injection:** Supplying a class's dependencies from outside.
