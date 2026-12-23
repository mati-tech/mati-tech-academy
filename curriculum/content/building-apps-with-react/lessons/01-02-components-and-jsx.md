---
title: Components and JSX
module: 1
position: 2
minutes: 30
objectives:
  - Write function components with JSX
  - Compose components
  - Render lists and conditional content
skills: [react-components-state]
sources:
  - title: "React docs: Writing Markup with JSX"
    url: https://react.dev/learn/writing-markup-with-jsx
  - title: "React docs: Conditional Rendering"
    url: https://react.dev/learn/conditional-rendering
  - title: "React docs: Rendering Lists"
    url: https://react.dev/learn/rendering-lists
---

## Why this matters

JSX is how you describe UI in React, and it looks almost like HTML, which makes it easy to start and easy to get subtly wrong. Knowing its rules, and the patterns for lists and conditions, covers most of the markup you'll write.

## JSX rules

JSX compiles to function calls (`jsx("h1", {className: "title"}, "Hi")`), so a few rules differ from HTML:

- Return **one root element**; use a fragment `<>...</>` to group without an extra `div`.
- **Close every tag**: `<img />`, `<br />`, `<input />`.
- Attributes are **camelCase** and some are renamed: `className`, `htmlFor`, `onClick`, `tabIndex`; `style` takes an object: `style={{ fontSize: 18 }}`.
- **Curly braces** embed any JavaScript expression: `{user.name}`, `{price * qty}`, `{formatDate(d)}`. Statements (`if`, `for`) don't fit inside braces; use expressions or compute values before `return`.
- Component names start with a **capital letter** (`<ProductCard />`); lower-case names are HTML tags.

## Composing components

```jsx
import { renderToStaticMarkup } from "react-dom/server";

const courses = [
  { id: "py-101", title: "Python Fundamentals", level: "beginner", lessons: 18, price: 0 },
  { id: "react", title: "Building Apps with React", level: "intermediate", lessons: 18, price: 4900 },
  { id: "k8s", title: "Kubernetes Fundamentals", level: "intermediate", lessons: 18, price: 5900, soldOut: true },
];

function Price({ amount }) {
  return amount === 0 ? <strong>Free</strong> : <span>{amount.toLocaleString("ru-RU")} ₽</span>;
}

function CourseCard({ course }) {
  return (
    <li className="card">
      <h3>{course.title}</h3>
      <p>{course.level} · {course.lessons} lessons · <Price amount={course.price} /></p>
      {course.soldOut && <em>Enrolment closed</em>}
    </li>
  );
}

function CourseList({ items }) {
  if (items.length === 0) return <p>No courses yet.</p>;
  return <ul>{items.map(c => <CourseCard key={c.id} course={c} />)}</ul>;
}

console.log(renderToStaticMarkup(<CourseList items={courses} />).replaceAll("<li", "\n  <li").replace("</ul>", "\n</ul>"));
console.log(renderToStaticMarkup(<CourseList items={[]} />));
```

```text
<ul>
  <li class="card"><h3>Python Fundamentals</h3><p>beginner · 18 lessons · <strong>Free</strong></p></li>
  <li class="card"><h3>Building Apps with React</h3><p>intermediate · 18 lessons · <span>4 900 ₽</span></p></li>
  <li class="card"><h3>Kubernetes Fundamentals</h3><p>intermediate · 18 lessons · <span>5 900 ₽</span></p><em>Enrolment closed</em></li>
</ul>
<p>No courses yet.</p>
```

(The `replaceAll` calls only add line breaks to make the printed HTML readable.)

## Conditional rendering

| Pattern | Use |
|---|---|
| `if (...) return ...` before the main `return` | Whole alternative outputs (empty states, loading) |
| `cond ? <A /> : <B />` | Choose between two pieces |
| `cond && <A />` | Show or nothing |
| `return null` | Render nothing |

Beware `count && <Badge />` when `count` is `0`: React renders the `0`. Use `count > 0 && ...`.

## Lists and keys

`array.map()` turns data into elements. Each item needs a **key** that is **stable and unique among siblings**, usually an ID from the data. Keys let React match items between renders when the list is reordered, filtered or edited. Using the array **index** as a key causes bugs (wrong item keeps its input text or state) when items are inserted, removed or reordered.

## Common mistakes

- **Missing or index-based keys** in dynamic lists.
- **`class` instead of `className`**, `for` instead of `htmlFor`.
- **`0 &&` rendering a stray zero.**
- **Defining components inside other components**, which recreates them (and resets their state) every render.
- **Putting statements inside JSX braces.**

## Try it

Write a `NotificationList` that shows "You're all caught up" when empty, otherwise a list where unread items are bold and each shows its time.

Possible answer: `function NotificationList({ items }) { if (!items.length) return <p>You're all caught up</p>; return <ul>{items.map(n => <li key={n.id} style={{ fontWeight: n.read ? "normal" : "bold" }}>{n.text} <time dateTime={n.at}>{formatTime(n.at)}</time></li>)}</ul>; }`, with IDs as keys and the time formatting done by a helper outside JSX.

## Summary

- JSX looks like HTML but has rules: one root, closed tags, camelCase attributes, curly-brace expressions, capitalised components.
- Compose small components; use early returns, ternaries and `&&` for conditions (careful with `0`).
- Render lists with `map` and stable unique keys from the data.

## Key terms

- **JSX:** JavaScript syntax extension compiled to React element calls.
- **Fragment:** A wrapper that groups elements without adding DOM nodes.
- **Conditional rendering:** Choosing what to render based on data.
- **Key:** A stable identifier for list items.
