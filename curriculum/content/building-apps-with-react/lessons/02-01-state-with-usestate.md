---
title: State with useState
module: 2
position: 1
minutes: 35
objectives:
  - Add state to components
  - Update state immutably
  - Understand renders and snapshots
skills: [react-components-state]
sources:
  - title: "React docs: State, a Component's Memory"
    url: https://react.dev/learn/state-a-components-memory
  - title: "React docs: State as a Snapshot"
    url: https://react.dev/learn/state-as-a-snapshot
  - title: "React docs: Updating Objects in State"
    url: https://react.dev/learn/updating-objects-in-state
---

## Why this matters

Props come from outside; **state** is a component's own memory: the text typed in a field, whether a menu is open, the items in a cart. Most React bugs beginners meet come from misunderstanding how state updates work: values that "don't change", updates that get lost, or objects mutated in place.

## Declaring state

```text
import { useState } from "react";

function Counter() {
  const [count, setCount] = useState(0);          // [current value, setter]
  return <button onClick={() => setCount(count + 1)}>Clicked {count} times</button>;
}
```

- `useState(initial)` returns the current value and a setter.
- Calling the setter **schedules a re-render**; React calls `Counter` again and `useState` returns the new value.
- Each component instance has its own state: two `<Counter />`s count independently.
- Hooks must be called at the top level of a component (not in loops or conditions), in the same order every render.

## State is a snapshot

Within one render, `count` is a constant. Setting state doesn't change the variable you already have; it requests a new render with a new value. That's why this increments by one, not three:

```javascript
// A tiny model of how React queues state updates for one render (React does this internally).
function simulateClick(initial, handler) {
  const queue = [];
  const setCount = update => queue.push(update);
  handler(initial, setCount);                           // the event handler sees the snapshot `initial`
  return queue.reduce((s, u) => (typeof u === "function" ? u(s) : u), initial);
}

const plus3Wrong = (count, setCount) => { setCount(count + 1); setCount(count + 1); setCount(count + 1); };
const plus3Right = (count, setCount) => { setCount(c => c + 1); setCount(c => c + 1); setCount(c => c + 1); };

console.log("setCount(count + 1) x3 from 0 ->", simulateClick(0, plus3Wrong));
console.log("setCount(c => c + 1) x3 from 0 ->", simulateClick(0, plus3Right));
```

```text
setCount(count + 1) x3 from 0 -> 1
setCount(c => c + 1) x3 from 0 -> 3
```

Each `setCount(count + 1)` replaces the value with `0 + 1`. An **updater function** (`c => c + 1`) receives the latest queued value, so updates build on each other. Use updaters when the next state depends on the previous one.

## Update objects and arrays immutably

React decides whether to re-render by comparing the old and new values with `Object.is`. Mutating an object keeps the same reference, so React may not notice, and other parts of the app holding the old object see unexpected changes. Always create **new** objects and arrays:

```javascript
const cart = { owner: "anna", items: [{ id: "react", qty: 1 }, { id: "k8s", qty: 2 }] };

// Wrong: mutation keeps the same object
const mutated = cart; mutated.items[0].qty = 5;
console.log("mutated is the same object:", mutated === cart, "| original changed too:", cart.items[0].qty);

// Right: copy what changes
const base = { owner: "anna", items: [{ id: "react", qty: 1 }, { id: "k8s", qty: 2 }] };
const add = (c, id) => c.items.some(i => i.id === id)
  ? { ...c, items: c.items.map(i => (i.id === id ? { ...i, qty: i.qty + 1 } : i)) }
  : { ...c, items: [...c.items, { id, qty: 1 }] };
const remove = (c, id) => ({ ...c, items: c.items.filter(i => i.id !== id) });

const next = remove(add(add(base, "react"), "sql"), "k8s");
console.log("new object:", next !== base, "| base untouched:", JSON.stringify(base.items));
console.log("next:", JSON.stringify(next.items));
```

```text
mutated is the same object: true | original changed too: 5
new object: true | base untouched: [{"id":"react","qty":1},{"id":"k8s","qty":2}]
next: [{"id":"react","qty":2},{"id":"sql","qty":1}]
```

Array helpers that return new arrays: `map`, `filter`, `slice`, spread `[...a, x]`, `toSorted`, `toReversed`, `with`. Avoid `push`, `splice`, `sort` and `reverse` on state arrays. For deeply nested updates, the Immer library lets you write "mutating" code that produces new objects safely.

## How much state?

Keep state **minimal**: store what can't be computed. If you have `items`, don't also store `itemCount` or `total`; compute them during render. Group related values in one object when they change together; split unrelated values into separate `useState` calls.

## Common mistakes

- **Expecting the variable to change** right after calling the setter.
- **Mutating state** objects or arrays.
- **Storing derived values** that get out of sync.
- **Calling hooks conditionally.**
- **Updating state during render** (causes infinite loops).

## Try it

A "like" button must handle very fast double clicks correctly and show the like count. Write the state update.

Possible answer: keep both values in one state object and update it with a single updater, so every click uses the latest values even if renders haven't happened yet: `const [like, setLike] = useState({ liked: false, count: post.likes });` and `const toggle = () => setLike(s => ({ liked: !s.liked, count: s.count + (s.liked ? -1 : 1) }));`, rendering `{like.count}`. Two separate setters reading `liked` from the render snapshot could go out of sync on rapid clicks.

## Summary

- `useState` gives a component memory; setters schedule a re-render with the new value.
- State is a snapshot per render; use updater functions when the next value depends on the previous one.
- Update objects and arrays immutably and keep state minimal, computing derived values during render.

## Key terms

- **State:** Data a component remembers between renders.
- **Hook:** A function like `useState` that lets components use React features.
- **Setter:** The function that requests a state change.
- **Updater function:** A function passed to a setter that computes the next state from the previous one.
- **Immutable update:** Creating new objects instead of modifying existing ones.
