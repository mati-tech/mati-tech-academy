---
title: Building UIs with Jetpack Compose
module: 2
position: 1
minutes: 45
objectives:
  - Write composable functions
  - Lay out screens with Material components
  - Preview and theme UIs
skills: [android-ui-development]
sources:
  - title: "Android Developers: Thinking in Compose"
    url: https://developer.android.com/develop/ui/compose/mental-model
  - title: "Android Developers: Compose layout basics"
    url: https://developer.android.com/develop/ui/compose/layouts/basics
  - title: "Material Design 3 for Android (Compose Material 3)"
    url: https://developer.android.com/develop/ui/compose/designsystems/material3
---

## Why this matters

Jetpack Compose is Android's modern, recommended UI toolkit. Instead of inflating XML layouts and mutating views (`textView.text = ...`), you write Kotlin functions that **describe** the UI for the current state; when the state changes, Compose re-runs the functions and updates only what changed. This declarative model leads to less code, fewer UI-state bugs and easier testing. New Android projects in Android Studio use Compose by default.

## Composable functions

A **composable** is a Kotlin function annotated with `@Composable` that emits UI. It takes data as parameters, has no return value for UI, and should be fast and free of side effects, because Compose may call it often and in any order.

```kotlin
@Composable
fun ItemRow(item: Item, onToggle: (Item) -> Unit, modifier: Modifier = Modifier) {
    Row(
        modifier = modifier
            .fillMaxWidth()
            .clickable { onToggle(item) }
            .padding(horizontal = 16.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Checkbox(checked = item.done, onCheckedChange = { onToggle(item) })
        Spacer(Modifier.width(12.dp))
        Column(Modifier.weight(1f)) {
            Text(item.name, style = MaterialTheme.typography.bodyLarge)
            Text("${item.quantity} × ${item.priceCents.asMoney()}", style = MaterialTheme.typography.bodySmall,
                 color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}
```

Notice the conventions: data in, events out (`onToggle`), and a `modifier` parameter with a default so callers can adjust layout.

## Layout

- **`Column`**, **`Row`** and **`Box`** arrange children vertically, horizontally or stacked.
- **Modifiers** (chained, order matters): size, padding, background, click handling, semantics for accessibility. `padding` then `background` differs from `background` then `padding`.
- **Lazy lists**: `LazyColumn`, `LazyRow` and lazy grids compose only visible items; give items stable **keys**.
- **`Scaffold`**: Material screen structure with top app bar, floating action button, snackbar host and correct insets.

```kotlin
@Composable
fun ShoppingListScreen(state: ShoppingUiState, onToggle: (Item) -> Unit, onAdd: () -> Unit) {
    Scaffold(
        topBar = { TopAppBar(title = { Text("Shopping list") }) },
        floatingActionButton = { FloatingActionButton(onClick = onAdd) { Icon(Icons.Default.Add, contentDescription = "Add item") } },
    ) { innerPadding ->
        LazyColumn(contentPadding = innerPadding) {
            items(state.items, key = { it.id }) { item -> ItemRow(item, onToggle) }
        }
    }
}
```

## Theming and previews

**Material 3** provides components, a colour scheme (including **dynamic colour** from the user's wallpaper on Android 12+), typography and shapes. Wrap your app in a theme and read values from `MaterialTheme` rather than hard-coding colours, so light and dark modes and dynamic colour work automatically. Use string resources (`stringResource(R.string.add_item)`) for text so the app can be translated.

**Previews** render composables in Android Studio without running the app; add several (light/dark, font scale, sizes) with sample data:

```kotlin
@Preview(name = "Light", showBackground = true)
@Preview(name = "Dark", uiMode = Configuration.UI_MODE_NIGHT_YES, showBackground = true)
@Preview(name = "Large font", fontScale = 1.5f, showBackground = true)
@Composable
fun ShoppingListPreview() {
    AppTheme { ShoppingListScreen(ShoppingUiState(sampleItems), onToggle = {}, onAdd = {}) }
}
```

## Accessibility from the start

Give icons a `contentDescription` (or `null` if decorative), make touch targets at least 48 dp (Material components do this), support large font scales (avoid fixed heights for text), ensure colour contrast, and use `Modifier.semantics` for custom components so TalkBack reads them correctly.

## Common mistakes

- **Doing work in composables** (network calls, heavy computation, logging side effects).
- **Hard-coded colours, sizes and strings.**
- **Forgetting keys in lazy lists**, causing wrong item state after reordering.
- **Not passing a `modifier` parameter**, making components hard to reuse.
- **Ignoring font scaling and TalkBack.**

## Try it

Write a composable `PriceTag(priceCents: Int, onSale: Boolean)` that shows the price, and when on sale shows a "Sale" label in the theme's error colour next to it.

Possible answer: `@Composable fun PriceTag(priceCents: Int, onSale: Boolean, modifier: Modifier = Modifier) { Row(modifier, verticalAlignment = Alignment.CenterVertically) { Text(priceCents.asMoney(), style = MaterialTheme.typography.titleMedium); if (onSale) { Spacer(Modifier.width(8.dp)); Text(stringResource(R.string.sale), color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.labelMedium) } } }`.

## Summary

- Compose describes UI as functions of state; data flows in, events flow out.
- Build layouts from `Column`, `Row`, `Box`, lazy lists and `Scaffold`, adjusted with ordered modifiers.
- Use Material 3 theming, string resources, multiple previews and accessibility semantics from the start.

## Key terms

- **Composable:** A function annotated with `@Composable` that describes UI.
- **Modifier:** An ordered chain of decorations and behaviours for a composable.
- **LazyColumn:** A vertically scrolling list that composes only visible items.
- **Material 3:** Google's design system and component library.
- **Dynamic colour:** A colour scheme derived from the user's wallpaper.
