---
title: Kotlin essentials for Android
module: 1
position: 2
minutes: 45
objectives:
  - Use null safety, data classes and sealed types
  - Write idiomatic collection code
  - Use lambdas and extension functions
skills: [android-ui-development, android-app-architecture]
sources:
  - title: "Kotlin documentation: Null safety"
    url: https://kotlinlang.org/docs/null-safety.html
  - title: "Kotlin documentation: Sealed classes and interfaces"
    url: https://kotlinlang.org/docs/sealed-classes.html
  - title: "Android Developers: Kotlin style guide"
    url: https://developer.android.com/kotlin/style-guide
---

## Why this matters

Kotlin has been Google's preferred language for Android since 2019, and Jetpack Compose, coroutines and most new libraries are Kotlin-first. Kotlin removes whole classes of bugs that plagued Java Android apps (above all `NullPointerException`) and lets you model app state precisely with data classes and sealed types. You'll write Kotlin in every lesson from now on, so this lesson covers the features Android code uses most.

## The essentials

- **`val` and `var`**: read-only and mutable references; prefer `val`.
- **Null safety**: `String` can't be null, `String?` can; use `?.` (safe call), `?:` (Elvis, default), `let`, and avoid `!!`.
- **Data classes**: `equals`, `hashCode`, `toString` and `copy` generated; ideal for UI state and models.
- **Sealed interfaces/classes**: a closed set of subtypes; `when` over them is checked for exhaustiveness. Perfect for "loading / success / error" states and events.
- **Lambdas and higher-order functions**: functions as values; Compose and collection APIs are built on them.
- **Extension functions**: add functions to existing types without inheritance.
- **Collections**: `map`, `filter`, `groupBy`, `sumOf`, `sortedBy`, `associateBy`; read-only `List` vs `MutableList`.

## A small model in Kotlin

The example models a shopping-list screen's state with data classes and a sealed interface, uses null safety for an optional discount, an extension function for formatting prices, and collection functions for totals. It's compiled and run with the Kotlin compiler:

```kotlin
data class Item(val name: String, val priceCents: Int, val quantity: Int = 1, val category: String = "other")

sealed interface ListState {
    data object Loading : ListState
    data class Ready(val items: List<Item>, val discountPercent: Int? = null) : ListState
    data class Error(val message: String) : ListState
}

fun Int.asMoney(): String = "%d.%02d".format(this / 100, this % 100)

fun describe(state: ListState): String = when (state) {          // the compiler checks that every case is handled
    ListState.Loading -> "Loading..."
    is ListState.Error -> "Something went wrong: ${state.message}"
    is ListState.Ready -> {
        val subtotal = state.items.sumOf { it.priceCents * it.quantity }
        val discount = state.discountPercent?.let { subtotal * it / 100 } ?: 0
        val byCategory = state.items.groupBy { it.category }.mapValues { (_, v) -> v.sumOf { it.quantity } }
        "${state.items.size} items, subtotal ${subtotal.asMoney()}, discount ${discount.asMoney()}, " +
            "total ${(subtotal - discount).asMoney()}, units per category $byCategory"
    }
}

fun main() {
    val items = listOf(Item("Milk", 129, 2, "dairy"), Item("Bread", 249), Item("Cheese", 459, category = "dairy"))
    println(describe(ListState.Loading))
    println(describe(ListState.Ready(items)))
    println(describe(ListState.Ready(items, discountPercent = 10)))
    println(describe(ListState.Error("no connection")))
    val updated = items[0].copy(quantity = 3)
    println("copy keeps the original unchanged: ${items[0]} -> $updated, equal? ${items[0] == updated}")
    val maybeNote: String? = null
    println("note length: ${maybeNote?.length ?: 0}")
    println("most expensive: ${items.maxBy { it.priceCents }.name}, sorted: ${items.sortedBy { it.priceCents }.map { it.name }}")
}
```

```text
Loading...
3 items, subtotal 9.66, discount 0.00, total 9.66, units per category {dairy=3, other=1}
3 items, subtotal 9.66, discount 0.96, total 8.70, units per category {dairy=3, other=1}
Something went wrong: no connection
copy keeps the original unchanged: Item(name=Milk, priceCents=129, quantity=2, category=dairy) -> Item(name=Milk, priceCents=129, quantity=3, category=dairy), equal? false
note length: 0
most expensive: Cheese, sorted: [Milk, Bread, Cheese]
```

The `when` over the sealed interface has no `else` branch: add a new state later and every `when` that doesn't handle it fails to compile, which is exactly what you want for UI states. `copy` creates modified versions of immutable objects, which is how state updates work in Compose and ViewModels. The safe call and Elvis operator turn "might be null" into explicit defaults instead of crashes.

## Kotlin habits for Android

- Make UI state classes immutable (`val` properties, read-only lists) and update with `copy`.
- Use sealed types for state, events and results instead of nullable flags (`isLoading`, `error?`, `data?` all at once).
- Prefer expression bodies and `when` over long `if` chains.
- Use scope functions (`let`, `apply`, `also`, `run`, `with`) sparingly and readably.
- Avoid `!!` and `lateinit` except where the framework guarantees initialisation.
- Use `object` for singletons and `companion object` for factory functions and constants.

## Common mistakes

- **`!!` everywhere**, reintroducing null crashes.
- **Mutable state in data classes** (`var` properties, `MutableList`), causing missed UI updates.
- **Boolean flag soup** instead of sealed states.
- **Java-style getters and setters** instead of properties.
- **Huge scope-function chains** that are hard to read.

## Try it

Model the state of a login screen in Kotlin: it can be idle with the entered email, submitting, failed with a message, or succeeded with a user name. Write the type and a `when` that returns the text for the button.

Possible answer: `sealed interface LoginState { data class Idle(val email: String = "") : LoginState; data class Submitting(val email: String) : LoginState; data class Failed(val email: String, val message: String) : LoginState; data class Success(val userName: String) : LoginState }` and `fun buttonText(s: LoginState) = when (s) { is LoginState.Idle -> "Sign in"; is LoginState.Submitting -> "Signing in..."; is LoginState.Failed -> "Try again"; is LoginState.Success -> "Continue as ${s.userName}" }`.

## Summary

- Kotlin's null safety, data classes and sealed types prevent common bugs and model UI state precisely.
- Lambdas, extension functions and collection operations make code concise and readable.
- Prefer immutable state updated with `copy`, exhaustive `when` over sealed types, and no `!!`.

## Key terms

- **Nullable type:** A type marked with `?` that may hold null.
- **Elvis operator:** `?:`, providing a default when an expression is null.
- **Data class:** A class whose main purpose is holding data, with generated methods.
- **Sealed interface:** An interface whose implementations are all known at compile time.
- **Extension function:** A function added to an existing type from outside it.
