---
title: Performance
module: 5
position: 2
minutes: 35
objectives:
  - Find unnecessary renders
  - Use memo, useMemo and useCallback wisely
  - Split code and lazy-load
skills: [react-app-quality]
sources:
  - title: "React docs: memo"
    url: https://react.dev/reference/react/memo
  - title: "React docs: React Compiler"
    url: https://react.dev/learn/react-compiler
  - title: "web.dev: Core Web Vitals"
    url: https://web.dev/articles/vitals
---

## Why this matters

Most React apps are fast enough by default, and premature optimisation adds complexity. But some patterns (big lists, expensive calculations on every keystroke, huge bundles) make apps feel sluggish, especially on cheap phones. Knowing how to **measure** and which tools fix which problem keeps apps fast without clutter.

## Measure first

- **React DevTools Profiler**: records which components rendered, why and how long they took.
- **Browser Performance panel** and **Lighthouse**: long tasks, layout work, bundle size, Core Web Vitals (LCP, INP, CLS).
- Test with CPU throttling and on real low-end devices.

## When React re-renders

A component re-renders when its **state** changes, its **parent** re-renders, or a **context** it uses changes. Re-rendering isn't a problem in itself (React only commits real DOM changes); it's a problem when rendering is **expensive** or happens **very often** in a big tree.

Fixes in order of preference:

1. **Move state down** closer to where it's used, so typing in a search box doesn't re-render the whole page.
2. **Pass children** (`<Layout><ExpensiveTree /></Layout>`): children created by the parent don't re-render when the layout's own state changes.
3. **Memoise** where measurement shows it helps.

## memo, useMemo, useCallback

- `memo(Component)`: skips re-rendering when props are **shallowly equal** to last time.
- `useMemo(() => compute(a, b), [a, b])`: caches an expensive calculation until dependencies change.
- `useCallback(fn, deps)`: caches a function so a memoised child doesn't see a "new" prop each render.

They only work if props are **referentially stable**. Shallow equality compares references, so a new object or arrow function created during each render defeats `memo`:

```javascript
const shallowEqual = (a, b) => Object.keys(a).length === Object.keys(b).length && Object.keys(a).every(k => Object.is(a[k], b[k]));

const filters = { level: "beginner" };
const onSelect = id => id;
const renders = [
  ["inline object and arrow each render", () => ({ filters: { level: "beginner" }, onSelect: id => id })],
  ["stable references (useMemo/useCallback)", () => ({ filters, onSelect })],
];
for (const [label, makeProps] of renders) {
  const prev = makeProps(), next = makeProps();
  console.log(`${label.padEnd(42)} memo can skip re-render: ${shallowEqual(prev, next)}`);
}

// Is the calculation expensive enough to memoise? Measure it.
const courses = Array.from({ length: 20000 }, (_, i) => ({ id: i, title: `Course ${i} ${i % 7 ? "python" : "react"}` }));
const t0 = performance.now();
for (let k = 0; k < 100; k++) courses.filter(c => c.title.includes("react")).sort((a, b) => b.id - a.id);
console.log(`filter + sort of 20,000 items: ${((performance.now() - t0) / 100).toFixed(2)} ms per render`);
```

```text
inline object and arrow each render        memo can skip re-render: false
stable references (useMemo/useCallback)    memo can skip re-render: true
filter + sort of 20,000 items: 0.42 ms per render
```

(Times depend on the machine.) Here it takes well under a millisecond on a fast server, so memoising it wouldn't matter much; on a low-end phone (often 5–10× slower) with bigger data or heavier work it might. A calculation over 50 items never needs `useMemo`. The **React Compiler** (stable since 2025) can add memoisation automatically at build time, removing most manual `useMemo`/`useCallback` in projects that adopt it.

## Big lists

Rendering thousands of rows is slow regardless of memoisation. **Virtualise**: render only visible rows (TanStack Virtual, react-window), or paginate. Also give list items stable keys (lesson 1.2).

## Responsiveness

`useTransition` and `useDeferredValue` mark updates as **non-urgent**, so typing stays responsive while an expensive result list updates slightly later:

```text
const [query, setQuery] = useState("");
const deferredQuery = useDeferredValue(query);              // the list uses the deferred value
const results = useMemo(() => search(courses, deferredQuery), [deferredQuery]);
```

## Bundle size and code splitting

Large JavaScript bundles delay the first render. Split rarely used parts so they load on demand:

```text
const AdminPanel = lazy(() => import("./AdminPanel"));
<Suspense fallback={<p>Loading…</p>}><AdminPanel /></Suspense>
```

Routers and frameworks split by route automatically. Also check bundles with `vite build` output or `rollup-plugin-visualizer`, avoid heavy libraries for small tasks, and optimise images (sizes, modern formats, lazy loading).

## Common mistakes

- **Memoising everything** without measurement.
- **New objects/functions as props** to memoised children.
- **State too high** in the tree.
- **Rendering huge lists** without virtualisation.
- **Shipping all code upfront** for rarely used features.

## Try it

Typing in a dashboard's search box feels laggy; the page also renders a chart and a table of 5,000 rows. What would you check and change?

Possible answer: profile with React DevTools to see what re-renders per keystroke; move the search state into the search/table area so the chart doesn't re-render (or pass the chart as children); memoise the chart with stable props; virtualise the table; compute filtered rows with `useMemo` on a `useDeferredValue` of the query so typing stays responsive; consider server-side filtering for very large data.

## Summary

- Measure with the Profiler and browser tools before optimising.
- Prefer moving state down and passing children; memoise expensive parts with stable references where it helps (or use the React Compiler).
- Virtualise long lists, defer non-urgent updates, and split code to keep bundles small.

## Key terms

- **Re-render:** React calling a component again to compute its UI.
- **memo:** Skips re-rendering when props are shallowly equal.
- **Referential stability:** Keeping the same object/function reference across renders.
- **Virtualisation:** Rendering only visible items of a long list.
- **Code splitting:** Loading parts of the bundle on demand.
