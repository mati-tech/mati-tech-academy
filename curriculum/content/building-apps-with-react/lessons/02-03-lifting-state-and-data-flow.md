---
title: Lifting state and data flow
module: 2
position: 3
minutes: 30
objectives:
  - Share state between components
  - Choose where state lives
  - Avoid duplicated and derived state
skills: [react-components-state]
sources:
  - title: "React docs: Sharing State Between Components"
    url: https://react.dev/learn/sharing-state-between-components
  - title: "React docs: Choosing the State Structure"
    url: https://react.dev/learn/choosing-the-state-structure
  - title: "React docs: Preserving and Resetting State"
    url: https://react.dev/learn/preserving-and-resetting-state
---

## Why this matters

When two components need the same data (a filter box and the list it filters, a cart icon and a product page) the state can't live in either one alone. Deciding where state lives, and keeping exactly one source of truth, is the core design skill in React.

## Lifting state up

Move the state to the **closest common parent**, pass the value down as props and pass **functions** down so children can request changes:

```jsx
import { renderToStaticMarkup } from "react-dom/server";

const COURSES = [
  { id: 1, title: "Python Fundamentals", tags: ["python", "beginner"] },
  { id: 2, title: "Data Analysis with pandas", tags: ["python", "data"] },
  { id: 3, title: "Building Apps with React", tags: ["javascript", "web"] },
  { id: 4, title: "Kubernetes Fundamentals", tags: ["devops"] },
];

function SearchBox({ query, onQueryChange }) {               // controlled by the parent
  return <input aria-label="Search courses" value={query} onChange={e => onQueryChange(e.target.value)} />;
}
function TagFilter({ tags, selected, onToggle }) {
  return <p>{tags.map(t => <button key={t} aria-pressed={selected.includes(t)} onClick={() => onToggle(t)}>{t}</button>)}</p>;
}
function Results({ items }) {
  return <ul>{items.map(c => <li key={c.id}>{c.title}</li>)}</ul>;
}

function Catalogue({ initialQuery = "", initialTags = [] }) {
  // In the browser: const [query, setQuery] = useState(initialQuery); const [selected, setSelected] = useState(initialTags);
  const query = initialQuery, selected = initialTags, setQuery = () => {}, toggle = () => {};
  const allTags = [...new Set(COURSES.flatMap(c => c.tags))].sort();
  const visible = COURSES.filter(c =>                         // derived during render, never stored
    c.title.toLowerCase().includes(query.toLowerCase()) && selected.every(t => c.tags.includes(t)));
  return (
    <>
      <SearchBox query={query} onQueryChange={setQuery} />
      <TagFilter tags={allTags} selected={selected} onToggle={toggle} />
      <p>{visible.length} of {COURSES.length} courses</p>
      <Results items={visible} />
    </>
  );
}

for (const [q, tags] of [["", []], ["", ["python"]], ["react", []], ["fund", ["devops"]]])
  console.log(`query=${JSON.stringify(q)} tags=${JSON.stringify(tags)}:`,
    renderToStaticMarkup(<Catalogue initialQuery={q} initialTags={tags} />).match(/<p>\d+ of \d+ courses<\/p><ul>.*<\/ul>/)[0]);
```

```text
query="" tags=[]: <p>4 of 4 courses</p><ul><li>Python Fundamentals</li><li>Data Analysis with pandas</li><li>Building Apps with React</li><li>Kubernetes Fundamentals</li></ul>
query="" tags=["python"]: <p>2 of 4 courses</p><ul><li>Python Fundamentals</li><li>Data Analysis with pandas</li></ul>
query="react" tags=[]: <p>1 of 4 courses</p><ul><li>Building Apps with React</li></ul>
query="fund" tags=["devops"]: <p>1 of 4 courses</p><ul><li>Kubernetes Fundamentals</li></ul>
```

(To run without a browser, the example renders the parent with different starting values; in a real app the `useState` line in the comment replaces the constants, and typing or clicking calls the setters.) Data flows **down** as props; changes flow **up** through callbacks.

## Choosing the state structure

React's guidelines:

1. **Group related state** that always changes together (`{x, y}` for a position).
2. **Avoid contradictions**: instead of `isSending` and `isSent` booleans that can both be true, use one `status: "idle" | "sending" | "sent" | "error"`.
3. **Avoid redundant state**: compute `visible`, `total` and `fullName` during render.
4. **Avoid duplication**: store `selectedId`, not a copy of the selected object (which goes stale when the list changes).
5. **Avoid deep nesting**: normalise (store items by ID) when nested updates get painful.

## Where state should live

| State | Typical home |
|---|---|
| UI state of one component (open menu, input text) | That component |
| State shared by siblings | Closest common parent |
| App-wide state (current user, theme, cart) | Context + reducer (lesson 3.3) or a store (Zustand, Redux Toolkit) |
| Server data (courses, orders) | A data-fetching cache (TanStack Query, lesson 3.2), not hand-copied state |
| URL-worthy state (search, filters, page) | The URL (query parameters, lesson 4.1), so it can be shared and bookmarked |

## State and identity

React keeps a component's state as long as it renders **at the same position in the tree** with the same type. Giving a component a different `key` resets its state, which is a useful trick: `<EditForm key={course.id} course={course} />` gives a fresh form whenever a different course is selected.

## Common mistakes

- **Copying props into state** and then wondering why it doesn't update.
- **Storing derived data** (filtered lists, totals).
- **Contradictory booleans** instead of a status.
- **Lifting everything to the top**, re-rendering the whole app on every keystroke.
- **Server data duplicated in local state** across components.

## Try it

A checkout page has a shipping form and an order summary that shows delivery cost based on the chosen city. Where should the city state live?

Possible answer: in the closest common parent of the form and the summary (for example `CheckoutPage`), which passes `city` and `onCityChange` to the form and `city` to the summary; the delivery cost is computed in the summary from the city and a price table (derived, not stored). If other pages need it, move it into a checkout context or store.

## Summary

- Lift shared state to the closest common parent; pass values down and callbacks up.
- Structure state to avoid contradictions, redundancy and duplication; compute derived values during render.
- Put state where it belongs: local, parent, context/store, a server-data cache, or the URL; use keys to reset state deliberately.

## Key terms

- **Lifting state up:** Moving state to a common ancestor to share it.
- **Single source of truth:** Each piece of data has one owner.
- **Derived state:** Values computed from other state or props.
- **Normalisation:** Storing entities by ID to avoid duplication and nesting.
- **Key reset:** Changing a component's key to recreate it with fresh state.
