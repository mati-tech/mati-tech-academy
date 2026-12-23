---
title: Context and reducers
module: 3
position: 3
minutes: 35
objectives:
  - Share data with context
  - Manage complex state with useReducer
  - Combine context and reducers
skills: [react-data-effects]
sources:
  - title: "React docs: Passing Data Deeply with Context"
    url: https://react.dev/learn/passing-data-deeply-with-context
  - title: "React docs: Extracting State Logic into a Reducer"
    url: https://react.dev/learn/extracting-state-logic-into-a-reducer
  - title: "React docs: Scaling Up with Reducer and Context"
    url: https://react.dev/learn/scaling-up-with-reducer-and-context
---

## Why this matters

As apps grow, two pains appear: passing the same props through many layers that don't use them (**prop drilling**), and state update logic scattered across many event handlers. **Context** solves the first; **reducers** solve the second; together they're a lightweight built-in alternative to state libraries.

## Context

Context lets a component provide a value to its whole subtree, and any descendant read it with `useContext`:

```jsx
import { createContext, useContext } from "react";
import { renderToStaticMarkup } from "react-dom/server";

const ThemeContext = createContext("light");              // default when there's no provider
const UserContext = createContext(null);

function Avatar() {
  const user = useContext(UserContext);
  return user ? <img alt={user.name} src={user.avatar} /> : <a href="/login">Sign in</a>;
}
function Toolbar() {                                       // doesn't need to know about user or theme
  return <nav><Avatar /><ThemeLabel /></nav>;
}
function ThemeLabel() {
  return <span className={`theme-${useContext(ThemeContext)}`}>theme: {useContext(ThemeContext)}</span>;
}

console.log(renderToStaticMarkup(<Toolbar />));
console.log(renderToStaticMarkup(
  <ThemeContext value="dark">
    <UserContext value={{ name: "Mati", avatar: "/u/mati.png" }}><Toolbar /></UserContext>
  </ThemeContext>
));
```

```text
<nav><a href="/login">Sign in</a><span class="theme-light">theme: light</span></nav>
<link rel="preload" as="image" href="/u/mati.png"/><nav><img alt="Mati" src="/u/mati.png"/><span class="theme-dark">theme: dark</span></nav>
```

(The `<link rel="preload">` in the second output is added by React 19's server renderer for images it finds, so browsers start loading them early. React 19 also allows `<ThemeContext value=...>` directly; older versions use `<ThemeContext.Provider value=...>`.) Good uses: theme, current user, language, a router, a shared store. Context is **not** a replacement for all props: passing props explicitly is clearer when only one or two levels are involved, and every consumer re-renders when the context value changes.

## Reducers

A **reducer** is a pure function `(state, action) => newState` that centralises update logic. Components **dispatch** actions describing what happened:

```javascript
function cartReducer(cart, action) {
  switch (action.type) {
    case "added": {
      const existing = cart.items.find(i => i.id === action.id);
      const items = existing
        ? cart.items.map(i => (i.id === action.id ? { ...i, qty: i.qty + 1 } : i))
        : [...cart.items, { id: action.id, price: action.price, qty: 1 }];
      return { ...cart, items };
    }
    case "removed":
      return { ...cart, items: cart.items.filter(i => i.id !== action.id) };
    case "coupon_applied":
      return action.code === "WINTER" ? { ...cart, discount: 0.1 } : { ...cart, couponError: "Unknown code" };
    default:
      throw new Error(`Unknown action: ${action.type}`);
  }
}
const total = c => Math.round(c.items.reduce((s, i) => s + i.price * i.qty, 0) * (1 - (c.discount ?? 0)));

const actions = [
  { type: "added", id: "react", price: 4900 }, { type: "added", id: "k8s", price: 5900 },
  { type: "added", id: "react", price: 4900 }, { type: "removed", id: "k8s" }, { type: "coupon_applied", code: "WINTER" },
];
let cart = { items: [] };
for (const a of actions) {
  cart = cartReducer(cart, a);
  console.log(a.type.padEnd(15), JSON.stringify(cart.items.map(i => `${i.id}x${i.qty}`)), "total", total(cart));
}
```

```text
added           ["reactx1"] total 4900
added           ["reactx1","k8sx1"] total 10800
added           ["reactx2","k8sx1"] total 15700
removed         ["reactx2"] total 9800
coupon_applied  ["reactx2"] total 8820
```

In a component: `const [cart, dispatch] = useReducer(cartReducer, { items: [] });` then `dispatch({ type: "added", id, price })` in handlers. Reducers are easy to test (pure functions), make state transitions explicit, and are named by **what happened** ("added"), not by setter names.

## Context + reducer

Put the state and `dispatch` in context so any component can read the cart or dispatch actions:

```text
const CartContext = createContext(null);
const CartDispatchContext = createContext(null);

export function CartProvider({ children }) {
  const [cart, dispatch] = useReducer(cartReducer, { items: [] });
  return (
    <CartContext value={cart}>
      <CartDispatchContext value={dispatch}>{children}</CartDispatchContext>
    </CartContext>
  );
}
export const useCart = () => useContext(CartContext);
export const useCartDispatch = () => useContext(CartDispatchContext);
```

Splitting state and dispatch into two contexts means components that only dispatch don't re-render when the cart changes. For larger apps or many frequent updates, libraries such as **Zustand**, **Redux Toolkit** or **Jotai** offer selective subscriptions and dev tools. Server data still belongs in a data cache (lesson 3.2).

## Common mistakes

- **Context for everything**, causing broad re-renders.
- **Creating a new context value object every render** (`value={{ user, setUser }}`) without need, re-rendering all consumers.
- **Impure reducers** (API calls, random IDs, mutation inside).
- **Actions named like setters** (`set_items`) instead of events.
- **Forgetting the provider**, silently getting the default value.

## Try it

Write reducer actions for a to-do list with add, toggle, edit and delete.

Possible answer: `{type: "added", id, text}` → `[...todos, {id, text, done: false}]`; `{type: "toggled", id}` → `todos.map(t => t.id === id ? {...t, done: !t.done} : t)`; `{type: "edited", id, text}` → same with `text`; `{type: "deleted", id}` → `todos.filter(t => t.id !== id)`. The ID is generated in the event handler (`crypto.randomUUID()`), not in the reducer, keeping it pure.

## Summary

- Context passes values deeply without prop drilling; use it for app-wide concerns, not every prop.
- Reducers centralise state transitions as pure functions of state and action, dispatched by components.
- Combine them for shared state with separate state and dispatch contexts; use libraries for larger needs.

## Key terms

- **Prop drilling:** Passing props through components that don't use them.
- **Context:** A way to provide values to a subtree.
- **Reducer:** A pure function computing the next state from the current state and an action.
- **Action:** An object describing what happened.
- **Dispatch:** Sending an action to a reducer.
