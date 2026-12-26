---
title: State and recomposition
module: 2
position: 2
minutes: 45
objectives:
  - Hoist state correctly
  - Understand recomposition
  - Avoid unnecessary work
skills: [android-ui-development]
sources:
  - title: "Android Developers: State and Jetpack Compose"
    url: https://developer.android.com/develop/ui/compose/state
  - title: "Android Developers: Stability in Compose"
    url: https://developer.android.com/develop/ui/compose/performance/stability
  - title: "Android Developers: Compose performance best practices"
    url: https://developer.android.com/develop/ui/compose/performance/bestpractices
---

## Why this matters

In Compose, the UI is a function of state, so state handling is where most bugs and most performance problems come from. Put state in the wrong place and it's lost on rotation or can't be tested; read it in the wrong place and the whole screen recomposes on every keystroke; make it mutable in the wrong way and the UI never updates. Getting state right is the core Compose skill.

## State in Compose

- **`remember { mutableStateOf(x) }`**: state that survives recomposition (but not configuration changes or process death).
- **`rememberSaveable`**: also survives rotation and process death (for small, saveable values like text input).
- **State in a ViewModel** (lesson 3.2), exposed as `StateFlow` and collected with `collectAsStateWithLifecycle()`: screen state that survives configuration changes and is testable.
- Reading a `State` value inside a composable subscribes that composable: when the value changes, it **recomposes**.

## State hoisting

**Hoist** state to the lowest common ancestor that needs it, and make components **stateless**: they receive `value` and `onValueChange`. This gives one source of truth, reusable components and easy previews and tests.

```kotlin
@Composable
fun QuantityStepper(quantity: Int, onQuantityChange: (Int) -> Unit, modifier: Modifier = Modifier) {
    Row(modifier, verticalAlignment = Alignment.CenterVertically) {
        IconButton(onClick = { onQuantityChange((quantity - 1).coerceAtLeast(0)) }) { Icon(Icons.Default.Remove, "Decrease") }
        Text("$quantity", style = MaterialTheme.typography.titleMedium)
        IconButton(onClick = { onQuantityChange(quantity + 1) }) { Icon(Icons.Default.Add, "Increase") }
    }
}
```

The parent (or ViewModel) owns the quantity; events flow up, state flows down: **unidirectional data flow**.

## How recomposition skips work

When state changes, Compose re-runs the affected composables, but it **skips** a composable whose parameters are all **stable** and **equal** to last time. Immutable data classes with `val` properties of stable types are stable; types Compose can't prove stable (for example a class with a `var` property or a plain `MutableList`) may force recomposition. With Kotlin 2.0's Compose compiler, **strong skipping** is enabled by default, so unstable parameters are compared by instance identity, which still means "a new instance with the same contents" counts as changed.

The example models this decision in plain Kotlin: a list screen where one item changes, comparing an immutable item model updated with `copy` (equality-based comparison) with a mutable wrapper that's recreated each time (identity-based comparison):

```kotlin
data class Item(val id: Int, val name: String, val done: Boolean)
class MutableItem(var id: Int, var name: String, var done: Boolean)          // no equals: compared by identity

fun <T> rowsToRecompose(old: List<T>, new: List<T>, key: (T) -> Int, same: (T, T) -> Boolean): List<Int> {
    val before = old.associateBy(key)
    return new.filter { n -> before[key(n)]?.let { o -> !same(o, n) } ?: true }.map(key)
}

fun main() {
    val items = (1..8).map { Item(it, "Item $it", done = false) }
    val toggled = items.map { if (it.id == 3) it.copy(done = true) else it }      // only item 3 changes
    println("immutable data class, compared with equals: recompose rows ${rowsToRecompose(items, toggled, { it.id }) { a, b -> a == b }}")

    val mutable = (1..8).map { MutableItem(it, "Item $it", false) }
    val rebuilt = mutable.map { MutableItem(it.id, it.name, if (it.id == 3) true else it.done) }   // new instances every time
    println("mutable class rebuilt each update, compared by identity: recompose rows ${rowsToRecompose(mutable, rebuilt, { it.id }) { a, b -> a === b }}")

    mutable[2].done = true                                                          // mutated in place: same instance
    println("mutated in place, compared by identity: recompose rows ${rowsToRecompose(mutable, mutable, { it.id }) { a, b -> a === b }} (the change is never shown!)")

    val reordered = toggled.sortedByDescending { it.done }
    println("after moving item 3 to the top with stable keys: rows needing recomposition ${rowsToRecompose(toggled, reordered, { it.id }) { a, b -> a == b }}")
    println("without keys (identity by position): rows needing recomposition ${rowsToRecompose(toggled.withIndex().toList(), reordered.withIndex().toList(), { it.index }) { a, b -> a.value == b.value }}")
}
```

```text
immutable data class, compared with equals: recompose rows [3]
mutable class rebuilt each update, compared by identity: recompose rows [1, 2, 3, 4, 5, 6, 7, 8]
mutated in place, compared by identity: recompose rows [] (the change is never shown!)
after moving item 3 to the top with stable keys: rows needing recomposition []
without keys (identity by position): rows needing recomposition [0, 1, 2]
```

With immutable data classes, only the changed row needs to recompose. Rebuilding mutable objects on every update makes every row look changed; mutating them in place is worse: nothing looks changed, so the UI shows stale data (a classic Compose bug). And in lazy lists, stable keys mean reordering only moves rows, while position-based identity makes every shifted row look different.

## Doing less work

- Read state as late (as deep in the tree) as possible; pass lambdas such as `{ scrollState.value }` instead of values that change every frame.
- Use `derivedStateOf` when a state changes more often than the UI needs (for example "show the scroll-to-top button" from the scroll position).
- Keep expensive calculations out of composition, or cache them with `remember(key) { ... }`.
- Use `key`s in lazy lists and stable, immutable models.
- Check recomposition counts in the Layout Inspector before optimising.

## Common mistakes

- **Mutating lists or objects in place** and expecting the UI to update.
- **`remember` for state that must survive rotation.**
- **State owned deep inside reusable components** (hard to test and control).
- **Reading fast-changing state high in the tree.**
- **Premature optimisation** without measuring recompositions.

## Try it

A search screen keeps the query text in `remember { mutableStateOf("") }` inside the search bar component, and the ViewModel never knows the query. What problems does this cause, and how do you fix it?

Possible answer: the query is lost on rotation or process death, the ViewModel can't run the search or restore it, and the component can't be controlled or tested from outside. Hoist it: make the search bar stateless (`query`, `onQueryChange`), keep the query in the ViewModel's UI state (or `SavedStateHandle` for process death), and let the ViewModel debounce it and run the search; for purely local UI text, `rememberSaveable` is the minimum.

## Summary

- State drives recomposition; `remember`, `rememberSaveable` and ViewModel state serve different lifetimes.
- Hoist state to make components stateless: state down, events up.
- Compose skips unchanged composables when parameters are stable and equal; use immutable models, `copy`, keys and late reads.

## Key terms

- **Recomposition:** Re-running composables when the state they read changes.
- **State hoisting:** Moving state up to a caller and passing value and callbacks down.
- **Unidirectional data flow:** State flows down, events flow up.
- **Stability:** Whether Compose can tell that a value hasn't changed.
- **derivedStateOf:** State computed from other state, updated only when its result changes.
