---
title: Props
module: 1
position: 3
minutes: 30
objectives:
  - Pass data with props
  - Use children and composition
  - Keep components pure
skills: [react-components-state]
sources:
  - title: "React docs: Passing Props to a Component"
    url: https://react.dev/learn/passing-props-to-a-component
  - title: "React docs: Keeping Components Pure"
    url: https://react.dev/learn/keeping-components-pure
  - title: "React docs: Thinking in React"
    url: https://react.dev/learn/thinking-in-react
---

## Why this matters

Props are how components receive data and configuration from their parents. A component that only depends on its props is predictable: the same props always give the same output, which makes it reusable, testable and safe for React to render as often as it needs.

## Passing and reading props

Props are a single object; destructuring with defaults is idiomatic:

```jsx
import { renderToStaticMarkup } from "react-dom/server";

function Button({ variant = "primary", size = "md", disabled = false, children, ...rest }) {
  const cls = `btn btn-${variant} btn-${size}`;
  return <button className={cls} disabled={disabled} {...rest}>{children}</button>;
}

function Card({ title, footer, children }) {          // composition through children and "slot" props
  return (
    <section className="card">
      <h2>{title}</h2>
      <div className="body">{children}</div>
      {footer && <footer>{footer}</footer>}
    </section>
  );
}

const html = renderToStaticMarkup(
  <Card title="Delete course?" footer={<><Button variant="ghost">Cancel</Button><Button variant="danger" aria-label="Delete Python 101">Delete</Button></>}>
    <p>This removes 18 lessons and all student progress.</p>
  </Card>
);
console.log(html.replaceAll("><", ">\n<"));
```

```text
<section class="card">
<h2>Delete course?</h2>
<div class="body">
<p>This removes 18 lessons and all student progress.</p>
</div>
<footer>
<button class="btn btn-ghost btn-md">Cancel</button>
<button class="btn btn-danger btn-md" aria-label="Delete Python 101">Delete</button>
</footer>
</section>
```

- `children` is whatever is nested between the tags; it lets generic containers (cards, modals, layouts) wrap any content.
- Elements can be passed as props (`footer`), like named slots.
- `...rest` forwards extra props (`aria-label`, `onClick`, `type`) to the underlying element.

## Props are read-only

A component must **never modify its props**. Data flows **one way**, from parent to child; to change something, the parent changes the data and passes new props (or the child calls a function prop the parent provided, lesson 2.3).

## Pure components

A pure component:

- returns the same JSX for the same props, state and context;
- doesn't change variables, objects or the DOM that existed before rendering.

```jsx
import { renderToStaticMarkup } from "react-dom/server";

let impureCounter = 0;
function ImpureTicket() { impureCounter++; return <p>Ticket #{impureCounter}</p>; }   // changes outer state while rendering
function PureTicket({ number }) { return <p>Ticket #{number}</p>; }

const app = (Ticket, props) => renderToStaticMarkup(<div><Ticket {...props} /><Ticket {...props} /></div>);
console.log("impure, first render: ", app(ImpureTicket, {}));
console.log("impure, second render:", app(ImpureTicket, {}));
console.log("pure, both renders:   ", app(PureTicket, { number: 7 }), app(PureTicket, { number: 7 }));
```

```text
impure, first render:  <div><p>Ticket #1</p><p>Ticket #2</p></div>
impure, second render: <div><p>Ticket #3</p><p>Ticket #4</p></div>
pure, both renders:    <div><p>Ticket #7</p><p>Ticket #7</p></div> <div><p>Ticket #7</p><p>Ticket #7</p></div>
```

The impure version gives different output every time it's rendered, and StrictMode's double rendering in development would make the bug visible. Put such logic in event handlers or effects, or compute values from props.

## Thinking in props

When designing components, decide **what varies** (that becomes props) and **what's fixed**. Keep props minimal and meaningful (`user` or `userId`, not ten separate fields), and prefer composition (`children`) over many boolean flags (`showHeader`, `showFooter`, `isCompact`...).

## Common mistakes

- **Mutating props** (`props.items.push(x)`).
- **Huge prop lists** of booleans instead of composition.
- **Prop drilling** through many layers that don't use the data (context helps, lesson 3.3).
- **Impure rendering**: counters, random values or dates computed during render without care.
- **Forgetting to forward** accessibility props in wrapper components.

## Try it

Design a reusable `Modal` component's props.

Possible answer: `open` (boolean), `title`, `children` for the body, an optional `footer` element (buttons), `onClose` (function called by the close button, the Escape key and clicking the backdrop), and `...rest` forwarded to the dialog element (for example `aria-describedby`). The modal never changes `open` itself; the parent owns that state.

## Summary

- Props pass data and configuration from parent to child; destructure with defaults, forward the rest.
- `children` and element props enable flexible composition.
- Props are read-only and components should be pure: same inputs, same output, no outside changes.

## Key terms

- **Props:** Inputs passed to a component.
- **children:** The content nested inside a component's tags.
- **Composition:** Building components by combining others.
- **Pure component:** Output depends only on inputs, with no side effects.
- **One-way data flow:** Data moves from parents to children.
