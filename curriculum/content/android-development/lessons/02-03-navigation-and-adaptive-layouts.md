---
title: Navigation and adaptive layouts
module: 2
position: 3
minutes: 45
objectives:
  - Navigate between screens
  - Pass arguments safely
  - Adapt layouts to screen sizes
skills: [android-ui-development]
sources:
  - title: "Android Developers: Navigation with Compose (type-safe navigation)"
    url: https://developer.android.com/develop/ui/compose/navigation
  - title: "Android Developers: Use window size classes"
    url: https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes
  - title: "Android Developers: Build adaptive navigation"
    url: https://developer.android.com/develop/ui/compose/layouts/adaptive/build-adaptive-navigation
---

## Why this matters

Real apps have many screens: a list, details, settings, sign-in. Users expect the back button and gesture to behave predictably, deep links from notifications to open the right screen, and the app to look right on a small phone, a foldable unfolded, a tablet in landscape and a desktop-sized Chromebook window. Since Android 16, large-screen devices also ignore apps' orientation and resizability restrictions for apps targeting API 36, so adaptive layout is no longer optional.

## Navigation in Compose

The Navigation library manages a **back stack** of destinations. With type-safe navigation (Navigation 2.8+), routes are serializable Kotlin types:

```kotlin
@Serializable object ListRoute
@Serializable data class DetailRoute(val itemId: Long)

@Composable
fun AppNavHost(navController: NavHostController = rememberNavController()) {
    NavHost(navController, startDestination = ListRoute) {
        composable<ListRoute> {
            ListScreen(onItemClick = { id -> navController.navigate(DetailRoute(id)) })
        }
        composable<DetailRoute> { entry ->
            val route = entry.toRoute<DetailRoute>()
            DetailScreen(itemId = route.itemId, onBack = { navController.popBackStack() })
        }
    }
}
```

Guidelines: pass **IDs**, not whole objects (the detail screen loads the item from the repository); keep navigation events out of low-level composables (they receive callbacks); configure **deep links** for notification and web entry points; use `launchSingleTop` and `popUpTo` for bottom-navigation tabs so the back stack doesn't grow endlessly. **Navigation 3**, a newer library, keeps the back stack as a list you own directly.

## How the back stack behaves

The example models a back stack in plain Kotlin with sealed route types, showing what happens with plain navigation, with single-top tab navigation, and when a deep link opens a detail screen with a synthetic back stack:

```kotlin
sealed interface Route { data object Home : Route; data object Search : Route; data object Profile : Route; data class Detail(val id: Long) : Route }

class BackStack(start: Route) {
    private val stack = ArrayDeque(listOf(start))
    fun navigate(r: Route, singleTopTab: Boolean = false) {
        if (singleTopTab) { while (stack.size > 1) stack.removeLast(); if (r != stack.first()) stack.addLast(r) }
        else stack.addLast(r)
    }
    fun back(): Boolean = if (stack.size > 1) { stack.removeLast(); true } else false
    override fun toString() = stack.joinToString(" > ") { it.toString().substringAfter("$") }
}

fun main() {
    val naive = BackStack(Route.Home)
    listOf(Route.Search, Route.Profile, Route.Search, Route.Profile, Route.Search).forEach { naive.navigate(it) }
    println("tabs tapped without single-top: $naive  (back pressed 5 times to leave)")
    val tabs = BackStack(Route.Home)
    listOf(Route.Search, Route.Profile, Route.Search, Route.Profile, Route.Search).forEach { tabs.navigate(it, singleTopTab = true) }
    println("tabs with popUpTo(start) + single-top:  $tabs")
    tabs.navigate(Route.Detail(42)); println("open a detail from Search:              $tabs")
    tabs.back(); tabs.back(); println("back twice:                              $tabs, can go back further: ${tabs.back()}")
    val deepLink = BackStack(Route.Home).apply { navigate(Route.Detail(7)) }
    println("deep link from a notification:           $deepLink  (back goes Home instead of leaving the app)")
}
```

```text
tabs tapped without single-top: Home > Search > Profile > Search > Profile > Search  (back pressed 5 times to leave)
tabs with popUpTo(start) + single-top:  Home > Search
open a detail from Search:              Home > Search > Detail(id=42)
back twice:                              Home, can go back further: false
deep link from a notification:           Home > Detail(id=7)  (back goes Home instead of leaving the app)
```

Without single-top handling, tapping tabs piles up destinations and the back button walks through every tap. Popping to the start destination and avoiding duplicates keeps one entry per tab above Home. Deep links should build a sensible back stack (Home underneath the detail), so back doesn't drop the user out of the app unexpectedly.

## Adaptive layouts

Design for **window size classes**, not devices. Width breakpoints: **compact** under 600 dp (most phones in portrait), **medium** 600–840 dp (foldables, small tablets, phones in landscape), **expanded** 840 dp and above (tablets, desktop windows), with large and extra-large classes above that in newer library versions.

The example classifies window widths and chooses navigation and content layouts:

```kotlin
enum class WidthClass { COMPACT, MEDIUM, EXPANDED }
fun widthClass(dp: Int) = when { dp < 600 -> WidthClass.COMPACT; dp < 840 -> WidthClass.MEDIUM; else -> WidthClass.EXPANDED }
fun layoutFor(c: WidthClass) = when (c) {
    WidthClass.COMPACT -> "bottom navigation bar, list OR detail (one pane)"
    WidthClass.MEDIUM -> "navigation rail, list-detail if content allows"
    WidthClass.EXPANDED -> "navigation rail or drawer, list AND detail side by side"
}
fun main() {
    val windows = listOf("small phone portrait" to 360, "large phone portrait" to 412, "phone landscape" to 892,
        "foldable unfolded" to 673, "tablet portrait" to 800, "tablet landscape" to 1280, "desktop window" to 1600)
    for ((name, dp) in windows) println("%-22s %5d dp -> %-9s %s".format(name, dp, widthClass(dp), layoutFor(widthClass(dp))))
}
```

```text
small phone portrait     360 dp -> COMPACT   bottom navigation bar, list OR detail (one pane)
large phone portrait     412 dp -> COMPACT   bottom navigation bar, list OR detail (one pane)
phone landscape          892 dp -> EXPANDED  navigation rail or drawer, list AND detail side by side
foldable unfolded        673 dp -> MEDIUM    navigation rail, list-detail if content allows
tablet portrait          800 dp -> MEDIUM    navigation rail, list-detail if content allows
tablet landscape        1280 dp -> EXPANDED  navigation rail or drawer, list AND detail side by side
desktop window          1600 dp -> EXPANDED  navigation rail or drawer, list AND detail side by side
```

A phone in landscape is wider than a tablet in portrait, which is exactly why decisions should depend on the window size rather than on "is this a tablet?". The Material 3 adaptive libraries (`NavigationSuiteScaffold`, `ListDetailPaneScaffold`) implement these patterns, and the window can change size at runtime (multi-window, folding), so layouts must react to it.

## Common mistakes

- **Passing whole objects as navigation arguments.**
- **Unbounded back stacks** from tab navigation.
- **Locking orientation** instead of adapting (ignored on large screens for apps targeting API 36).
- **Device checks** ("isTablet") instead of window size classes.
- **Stretching phone layouts** across a 1,280 dp wide window.

## Try it

A notes app opens a note from a notification. Users press back and the app closes instead of showing the notes list. How do you fix it?

Possible answer: define the note screen as a deep-link destination in the navigation graph with the note ID argument, and let the Navigation library build a synthetic back stack with the list as the parent when the app is launched from the notification (using a `PendingIntent` created for the deep link, or `TaskStackBuilder`); test by launching from the notification with the app closed and with the app already open.

## Summary

- Navigation manages a back stack of typed routes; pass IDs, use callbacks, handle tabs with single-top and popUpTo, and build back stacks for deep links.
- Window size classes (compact, medium, expanded) drive layout choices, not device types.
- Use adaptive scaffolds for navigation suites and list-detail layouts, and react to window size changes.

## Key terms

- **Back stack:** The ordered history of destinations.
- **Type-safe navigation:** Routes defined as Kotlin types instead of strings.
- **Deep link:** A URI or intent opening a specific screen.
- **Window size class:** A width or height category used for adaptive layouts.
- **List-detail layout:** Showing a list and the selected item's details side by side.
