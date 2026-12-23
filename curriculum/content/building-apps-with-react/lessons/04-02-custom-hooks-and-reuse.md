---
title: Custom hooks and reuse
module: 4
position: 2
minutes: 30
objectives:
  - Extract custom hooks
  - Share logic without sharing state
  - Follow the rules of hooks
skills: [react-data-effects]
sources:
  - title: "React docs: Reusing Logic with Custom Hooks"
    url: https://react.dev/learn/reusing-logic-with-custom-hooks
  - title: "React docs: Rules of Hooks"
    url: https://react.dev/reference/rules/rules-of-hooks
  - title: "React docs: useSyncExternalStore"
    url: https://react.dev/reference/react/useSyncExternalStore
---

## Why this matters

When several components need the same stateful logic (online status, window size, debounced input, form handling, data fetching), copying the code everywhere spreads bugs. **Custom hooks** package such logic behind a clear name, the main way to reuse behaviour in React.

## Writing a custom hook

A custom hook is a function whose name starts with `use` and that calls other hooks:

```text
import { useEffect, useState } from "react";

export function useDebouncedValue(value, delayMs = 300) {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), delayMs);
    return () => clearTimeout(t);                 // a new value cancels the pending update
  }, [value, delayMs]);
  return debounced;
}

function SearchPage() {
  const [query, setQuery] = useState("");
  const debouncedQuery = useDebouncedValue(query, 300);
  const results = useCourseSearch(debouncedQuery);      // another custom hook (e.g. built on TanStack Query)
  ...
}
```

The timing behaviour of that debounce, reproduced with plain timers (same set/clear pattern as the effect):

```javascript
const start = Date.now();
let debounced = "", timer = null;
const emitted = [];
function onValueChange(value, delay = 300) {                 // what the effect does when `value` changes
  clearTimeout(timer);
  timer = setTimeout(() => { debounced = value; emitted.push(`${Date.now() - start}ms -> "${value}"`); }, delay);
}
const keystrokes = [[0, "r"], [80, "re"], [160, "rea"], [240, "reac"], [320, "react"], [900, "react h"], [980, "react ho"]];
for (const [t, v] of keystrokes) setTimeout(() => onValueChange(v), t);
setTimeout(() => {
  console.log(`${keystrokes.length} keystrokes, ${emitted.length} debounced updates:`);
  for (const e of emitted) console.log("  ", e.replace(/^\d+ms/, m => `~${Math.round(parseInt(m) / 50) * 50}ms`));
}, 1500);
```

```text
7 keystrokes, 2 debounced updates:
   ~600ms -> "react"
   ~1300ms -> "react ho"
```

Seven keystrokes produce two searches (times rounded because timers vary slightly).

## Logic is shared, state is not

Each component calling a custom hook gets **its own** state. Two components using `useDebouncedValue` don't share the value; to share state, lift it up or use context (lessons 2.3 and 3.3). Custom hooks can also be rendered and checked on the server:

```jsx
import { useState, useId } from "react";
import { renderToStaticMarkup } from "react-dom/server";

function useToggle(initial = false) {
  const [on, setOn] = useState(initial);
  return { on, toggle: () => setOn(v => !v), setOn };
}
function useField(label, initial = "") {
  const id = useId();                                        // unique, stable IDs for label/input pairs
  const [value, setValue] = useState(initial);
  return { label: { htmlFor: id, children: label }, input: { id, value, onChange: e => setValue(e.target.value) } };
}

function Settings() {
  const email = useField("Email", "mati@example.com");
  const name = useField("Display name", "Mati");
  const advanced = useToggle(false);
  return (
    <form>
      <label {...name.label} /><input {...name.input} />
      <label {...email.label} /><input {...email.input} />
      <button type="button" aria-expanded={advanced.on}>Advanced</button>
    </form>
  );
}
console.log(renderToStaticMarkup(<Settings />).replaceAll("><", ">\n<"));
```

```text
<form>
<label for="_R_0H1_">Display name</label>
<input id="_R_0H1_" value="Mati"/>
<label for="_R_0_">Email</label>
<input id="_R_0_" value="mati@example.com"/>
<button type="button" aria-expanded="false">Advanced</button>
</form>
```

Each `useField` call got its own ID and value.

## Rules of hooks

1. Call hooks **only at the top level** of components or custom hooks: not in conditions, loops, nested functions or after an early return. React identifies hooks by call order.
2. Call hooks **only from React functions** (components and custom hooks).
3. Name custom hooks `useSomething` so the linter (`eslint-plugin-react-hooks`) can check them.

## Good custom hooks

- Have a **clear, specific purpose** and name (`useOnlineStatus`, `useCourse(courseId)`), not vague lifecycle wrappers (`useMount`).
- Hide implementation details (event listeners, timers, fetch details) and expose a small API.
- For subscribing to external stores (browser APIs, third-party stores), `useSyncExternalStore` is the robust built-in.

## Common mistakes

- **Conditional hook calls.**
- **Expecting shared state** between components using the same hook.
- **Hooks named without `use`**, hiding them from the linter.
- **Over-abstracting** one-off logic into hooks.
- **Returning unstable objects** that break memoisation downstream (lesson 5.2).

## Try it

Write `useLocalStorage(key, initial)`.

Possible answer: `function useLocalStorage(key, initial) { const [value, setValue] = useState(() => { try { const raw = localStorage.getItem(key); return raw === null ? initial : JSON.parse(raw); } catch { return initial; } }); useEffect(() => { try { localStorage.setItem(key, JSON.stringify(value)); } catch {} }, [key, value]); return [value, setValue]; }`. The lazy initial state reads storage once; try/catch handles private mode and invalid JSON.

## Summary

- Custom hooks extract reusable stateful logic into `use...` functions built from other hooks.
- They share logic, not state: each caller gets its own state.
- Follow the rules of hooks, keep hooks focused, and use `useSyncExternalStore` for external stores.

## Key terms

- **Custom hook:** A reusable function that uses React hooks.
- **Debounce:** Waiting for a pause before acting on rapid changes.
- **Rules of hooks:** Call hooks unconditionally at the top level of React functions.
- **useId:** A hook generating unique IDs stable across server and client.
- **useSyncExternalStore:** A hook for subscribing to external data sources.
