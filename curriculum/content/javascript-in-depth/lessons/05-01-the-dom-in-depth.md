---
title: The DOM in depth
module: 5
position: 1
minutes: 30
objectives:
  - Use event delegation and custom events
  - Update the DOM efficiently
  - Use browser APIs such as storage, observers and workers
skills: [js-language-core, javascript-dom]
sources:
  - title: "MDN: Introduction to events"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Events
  - title: "MDN: Intersection Observer API"
    url: https://developer.mozilla.org/en-US/docs/Web/API/Intersection_Observer_API
  - title: "web.dev: Avoid large, complex layouts and layout thrashing"
    url: https://web.dev/articles/avoid-large-complex-layouts-and-layout-thrashing
---

## Why this matters

Frameworks like React and Vue sit on top of the DOM, but you still need to understand it: to debug them, to write fast interactions, to build small features without a framework, and to use the many browser APIs that frameworks don't wrap. This lesson goes beyond `querySelector` and `addEventListener` from Web Foundations.

## Events: phases and delegation

Events travel **down** from the window to the target (capture phase), then **bubble up** back to the window. Most listeners run in the bubble phase.

**Event delegation**: one listener on a parent handles events from many children, including ones added later.

```text
<ul id="todos">
  <li data-id="1">Buy milk <button class="delete">×</button></li>
  ...
</ul>

document.querySelector("#todos").addEventListener("click", (event) => {
  const button = event.target.closest("button.delete");
  if (!button) return;                                  // click wasn't on a delete button
  const item = button.closest("li");
  deleteTodo(item.dataset.id);
  item.remove();
});
```

Useful event tools: `event.preventDefault()` (stop form submit or link navigation), `event.stopPropagation()` (use rarely), listener options `{ once: true }`, `{ passive: true }` (for scroll/touch performance), `{ signal }` (remove listeners with an AbortController).

**Custom events** let components communicate without knowing each other:

```text
cart.dispatchEvent(new CustomEvent("cart:changed", { detail: { count: 3 }, bubbles: true }));
document.addEventListener("cart:changed", (e) => badge.textContent = e.detail.count);
```

## Updating the DOM efficiently

- **Batch changes:** build elements in a `DocumentFragment` or a `<template>`, then insert once.
- **Avoid layout thrashing:** reading layout (`offsetHeight`, `getBoundingClientRect`) after writing styles forces the browser to recalculate layout immediately. Read everything first, then write.
- **Animate with CSS** transforms/opacity, or `requestAnimationFrame` for JavaScript animation.
- **`textContent` instead of `innerHTML`** for user data (security: lesson 6.2).
- Use `element.replaceChildren(...nodes)` to swap content.

```text
const fragment = document.createDocumentFragment();
for (const product of products) {
  const li = document.createElement("li");
  li.textContent = `${product.name}: ${product.price}`;
  fragment.append(li);
}
list.replaceChildren(fragment);       // one DOM update
```

## Browser APIs worth knowing

| API | Use |
| --- | --- |
| `localStorage` / `sessionStorage` | Small string key-value data per origin (synchronous, ~5 MB); wrap in try/catch |
| **IndexedDB** | Larger structured data, offline apps (use a wrapper such as idb) |
| **IntersectionObserver** | Detect elements entering the viewport: lazy loading, infinite scroll, analytics |
| **ResizeObserver** / **MutationObserver** | React to size changes / DOM changes |
| **Web Workers** | Heavy computation off the main thread |
| **Service Workers** | Offline caching, push notifications (PWAs) |
| `history.pushState`, `URL`, `URLSearchParams` | Client-side routing and query strings |
| `Intl` | Formatting numbers, currencies, dates, plurals for any locale |
| Clipboard, Geolocation, Notifications | Need user permission |

```text
const observer = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    if (entry.isIntersecting) {
      entry.target.src = entry.target.dataset.src;   // lazy-load the image
      observer.unobserve(entry.target);
    }
  }
}, { rootMargin: "200px" });
document.querySelectorAll("img[data-src]").forEach(img => observer.observe(img));
```

## Accessibility reminders

Use real `<button>` and `<a>` elements (keyboard and screen-reader support for free), manage focus when opening dialogs (`<dialog>` with `showModal()` does it), and announce dynamic updates with `aria-live` regions.

## Common mistakes

- **One listener per item** in long lists instead of delegation.
- **Forgetting to remove listeners/observers**, leaking memory in single-page apps.
- **Interleaving reads and writes** of layout in loops.
- **Clickable `<div>`s** without keyboard support.

## Try it

You have a table of 1,000 rows, each with an "Edit" button, and rows are added dynamically. How do you handle clicks efficiently?

Possible answer: Event delegation: one click listener on the `<table>` (or `<tbody>`), use `event.target.closest("button.edit")` and read the row's `data-id`; it works for rows added later and uses one listener instead of 1,000.

## Summary

- Events capture down and bubble up; delegation handles many and future elements with one listener.
- Batch DOM changes, avoid layout thrashing, prefer textContent and CSS animations.
- Use storage, observers, workers, URL and Intl APIs; keep interfaces accessible.

## Key terms

- **Event bubbling:** Events propagating from the target up through ancestors.
- **Event delegation:** Handling child events on a common parent.
- **Layout thrashing:** Forced repeated layout from mixed reads and writes.
- **IntersectionObserver:** API reporting visibility of elements.
- **DocumentFragment:** A lightweight container for building DOM before insertion.
