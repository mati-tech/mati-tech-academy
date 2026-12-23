---
title: Effects
module: 3
position: 1
minutes: 35
objectives:
  - Use useEffect to synchronise with external systems
  - Clean up effects
  - Know when you don't need an effect
skills: [react-data-effects]
sources:
  - title: "React docs: Synchronizing with Effects"
    url: https://react.dev/learn/synchronizing-with-effects
  - title: "React docs: You Might Not Need an Effect"
    url: https://react.dev/learn/you-might-not-need-an-effect
  - title: "React docs: Lifecycle of Reactive Effects"
    url: https://react.dev/learn/lifecycle-of-reactive-effects
---

## Why this matters

Rendering must be pure, but apps must talk to the outside world: connect to a chat server, subscribe to browser events, start a timer, integrate a map widget. **Effects** run after React commits the UI and keep components in sync with such external systems. They're also the most overused hook: many effects in real code shouldn't exist.

## The shape of an effect

```text
import { useEffect, useState } from "react";

function OnlineStatus() {
  const [online, setOnline] = useState(navigator.onLine);
  useEffect(() => {
    const update = () => setOnline(navigator.onLine);
    window.addEventListener("online", update);           // start synchronising
    window.addEventListener("offline", update);
    return () => {                                         // cleanup: stop synchronising
      window.removeEventListener("online", update);
      window.removeEventListener("offline", update);
    };
  }, []);                                                  // dependencies
  return <span>{online ? "Online" : "Offline"}</span>;
}
```

- The function runs **after** the commit, so the DOM exists.
- The **cleanup** runs before the effect runs again and when the component unmounts.
- The **dependency array** lists every reactive value (props, state, values derived from them) the effect uses. React re-runs the effect when any of them change. `[]` means "only after mounting"; no array means "after every render". The ESLint rule `react-hooks/exhaustive-deps` checks the list for you.

## Effects as synchronisation

Think of an effect as "while this component is on screen with these values, keep X in sync", not as lifecycle events. A chat room connection depending on `roomId` connects to the new room and disconnects from the old one whenever `roomId` changes:

```javascript
// Model of React's effect lifecycle for a component whose roomId prop changes over time.
const log = [];
const connect = roomId => { log.push(`connect ${roomId}`); return () => log.push(`disconnect ${roomId}`); };

function simulate(propsOverTime, deps) {
  let cleanup = null, prevDeps = null;
  for (const props of propsOverTime) {
    log.push(`render roomId=${props.roomId}`);
    const d = deps(props);
    const changed = prevDeps === null || d.some((v, i) => !Object.is(v, prevDeps[i]));
    if (changed) { if (cleanup) cleanup(); cleanup = connect(props.roomId); prevDeps = d; }
  }
  if (cleanup) cleanup();                                   // unmount
}

simulate([{ roomId: "general" }, { roomId: "general" }, { roomId: "react-help" }], p => [p.roomId]);
console.log(log.join("\n"));
```

```text
render roomId=general
connect general
render roomId=general
render roomId=react-help
disconnect general
connect react-help
disconnect react-help
```

The second render with the same `roomId` doesn't reconnect; changing the room disconnects first. In development, **StrictMode** deliberately mounts, unmounts and remounts components once, so effects run twice: if that breaks your app, the cleanup is missing.

## You might not need an effect

Effects are for **external systems**. Common unnecessary effects:

| Instead of an effect that... | Do this |
|---|---|
| computes `fullName` from `first` and `last` into state | compute it during render |
| filters a list when `query` changes | filter during render (`useMemo` if expensive, lesson 5.2) |
| resets state when a prop changes | pass a different `key` |
| reacts to a button click (sends a request, shows a toast) | do it in the event handler |
| notifies a parent when state changes | call the parent's callback in the same handler |
| fetches data on every page | use a framework loader or a data library (lesson 3.2) |

Unnecessary effects cause extra renders, flashes of wrong content and chains of updates that are hard to follow.

## Refs for escaping React

`useRef` holds a mutable value that doesn't trigger re-renders, and gives access to DOM nodes (`ref={inputRef}` then `inputRef.current.focus()` in a handler or effect). Use refs sparingly for focus, measurements, timers and third-party widgets.

## Common mistakes

- **Missing dependencies** (stale values) or **lying to the linter** with `[]`.
- **No cleanup** for subscriptions, timers and connections.
- **Effects that set state from props**, causing extra renders.
- **Effects for event-specific logic** that belongs in handlers.
- **Infinite loops**: setting state the effect depends on without a condition.

## Try it

A component shows the browser window width and should update when it changes. Write the effect.

Possible answer: `const [width, setWidth] = useState(window.innerWidth); useEffect(() => { const onResize = () => setWidth(window.innerWidth); window.addEventListener("resize", onResize); return () => window.removeEventListener("resize", onResize); }, []);`. The empty array is correct because the effect uses no reactive values; the cleanup removes the listener on unmount. (A custom hook `useWindowWidth`, lesson 4.2, or `useSyncExternalStore` makes it reusable.)

## Summary

- Effects synchronise components with external systems after commit; list every reactive dependency and clean up.
- Think in terms of synchronisation per value, not lifecycle; StrictMode double-runs effects to reveal missing cleanup.
- Most derived values, resets and user-triggered actions don't need effects.

## Key terms

- **Effect:** Code that runs after render to synchronise with external systems.
- **Cleanup function:** Returned by an effect to undo its work.
- **Dependency array:** Reactive values that cause the effect to re-run.
- **External system:** Something outside React (network, browser APIs, widgets).
- **Ref:** A mutable container that persists across renders without causing them.
