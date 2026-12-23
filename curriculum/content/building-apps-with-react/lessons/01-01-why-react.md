---
title: Why React
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain declarative UI and the component model
  - Set up a project with Vite
  - Describe how React renders
skills: [react-components-state]
sources:
  - title: "React docs: Quick Start"
    url: https://react.dev/learn
  - title: "React docs: Render and Commit"
    url: https://react.dev/learn/render-and-commit
  - title: "Vite: Getting Started"
    url: https://vite.dev/guide/
---

## Why this matters

Plain JavaScript can build any interface, but as an app grows, keeping the page in sync with the data gets hard: every change means finding the right elements and updating them by hand, and forgetting one leaves the screen showing something that isn't true. React lets you describe **what the UI should look like for the current data**, and it works out the DOM changes. It's the most widely used library for building web front ends, and the same ideas carry over to React Native for mobile apps.

## Imperative versus declarative

Imperative code says **how** to change the page step by step:

```text
const badge = document.querySelector("#cart-count");
badge.textContent = String(items.length);
badge.hidden = items.length === 0;
if (items.length > 9) badge.classList.add("wide"); else badge.classList.remove("wide");
```

Declarative React code says **what** the page should be, given the data:

```text
function CartBadge({ count }) {
  if (count === 0) return null;
  return <span className={count > 9 ? "badge wide" : "badge"}>{count}</span>;
}
```

When `count` changes, React calls the component again and updates only what changed in the DOM.

## Components

A React app is a tree of **components**: JavaScript functions that take inputs (**props**) and return UI described in **JSX** (lesson 1.2). Components are reusable (`<Button>`, `<ProductCard>`), composable (a `<ProductList>` renders many `<ProductCard>`s) and encapsulated (each owns its markup, logic and often styles).

## How React renders

1. **Trigger**: the first render, or a state update (lesson 2.1).
2. **Render**: React calls your component functions to get a description of the UI (React elements). This must be **pure**: no changing the DOM, no network calls during rendering.
3. **Commit**: React compares the new description with the previous one and applies the minimal DOM changes.

Here's the rendering step on its own, running in Node with `react-dom/server`, which turns components into HTML (the same API powers server-side rendering, lesson 6.1). In this course, examples that can run without a browser use it:

```jsx
import { renderToStaticMarkup } from "react-dom/server";

function CartBadge({ count }) {
  if (count === 0) return null;
  return <span className={count > 9 ? "badge wide" : "badge"}>{count}</span>;
}

function Header({ cartCount }) {
  return (
    <header>
      <h1>mati-tech shop</h1>
      <CartBadge count={cartCount} />
    </header>
  );
}

for (const n of [0, 3, 12]) console.log(`cart=${n}:`, renderToStaticMarkup(<Header cartCount={n} />));
```

```text
cart=0: <header><h1>mati-tech shop</h1></header>
cart=3: <header><h1>mati-tech shop</h1><span class="badge">3</span></header>
cart=12: <header><h1>mati-tech shop</h1><span class="badge wide">12</span></header>
```

## Setting up a project

The usual starting point is **Vite**, a fast build tool and dev server:

```text
npm create vite@latest shop -- --template react-ts   # or "react" for plain JavaScript
cd shop
npm install
npm run dev                                          # http://localhost:5173 with hot reload
```

The generated project has `index.html` with a `<div id="root">`, and `src/main.tsx`, which mounts the app:

```text
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";

createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>);
```

`StrictMode` renders components twice in development to expose impure code. Frameworks such as Next.js and React Router (lesson 6.1) are recommended by the React team for full applications; Vite is ideal for learning and for single-page apps.

## Common mistakes

- **Manipulating the DOM directly** inside React components (`document.querySelector`) instead of describing UI from data.
- **Side effects during render** (fetching data, changing variables outside the component).
- **One giant component** instead of a tree of small ones.
- **Using `create-react-app`**, which is deprecated; use Vite or a framework.

## Try it

Sketch the component tree for a product page with a header (logo and cart badge), a product gallery, a description, a price with an "Add to cart" button and a list of reviews.

Possible answer: `<ProductPage>` containing `<Header>` (`<Logo>`, `<CartBadge>`), `<Gallery>` (several `<Thumbnail>`s and a `<MainImage>`), `<ProductInfo>` (`<Title>`, `<Description>`, `<Price>`, `<AddToCartButton>`), and `<ReviewList>` (many `<ReviewCard>`s). Data such as the product and the cart count flows down as props.

## Summary

- React builds UIs declaratively: you describe the UI for the current data and React updates the DOM.
- Apps are trees of components: functions that take props and return JSX.
- Rendering is trigger → render (pure) → commit; start projects with Vite or a React framework.

## Key terms

- **Declarative UI:** Describing what the interface should look like, not how to change it.
- **Component:** A reusable function returning UI.
- **JSX:** A syntax extension for describing UI in JavaScript.
- **Render / commit:** Calculating the UI / applying changes to the DOM.
- **Vite:** A fast development server and build tool.
