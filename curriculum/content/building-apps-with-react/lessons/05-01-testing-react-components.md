---
title: Testing React components
module: 5
position: 1
minutes: 35
objectives:
  - Test components with React Testing Library
  - Test user behaviour, not implementation
  - Mock network requests
skills: [react-app-quality]
sources:
  - title: "Testing Library: React Testing Library"
    url: https://testing-library.com/docs/react-testing-library/intro/
  - title: "Vitest documentation"
    url: https://vitest.dev/guide/
  - title: "Mock Service Worker (MSW)"
    url: https://mswjs.io/docs/
---

## Why this matters

React apps change constantly. Without tests, every refactor risks breaking a checkout button or a form nobody clicks until a customer does. Good front-end tests check what **users** experience (they see a label, type, click, and see a result), so they survive refactoring and catch real regressions.

## What to test where

| Level | Tool | Tests |
|---|---|---|
| Pure logic | Vitest / Jest / `node:test` | Reducers, validation, formatting, hooks' calculations |
| Components | Vitest + React Testing Library (RTL) in jsdom | Rendering, user interaction, state changes, accessibility roles |
| Network | MSW (Mock Service Worker) | Realistic API responses, errors, delays |
| End to end | Playwright, Cypress | Full flows in real browsers against a running app |

## Testing pure logic first

Reducers and validators (lessons 2.2 and 3.3) are pure functions: the fastest, most reliable tests. Here with Node's built-in test runner:

```javascript
// file: cart.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";

function cartReducer(cart, action) {
  switch (action.type) {
    case "added": {
      const found = cart.items.find(i => i.id === action.id);
      return { ...cart, items: found ? cart.items.map(i => i.id === action.id ? { ...i, qty: i.qty + 1 } : i)
                                     : [...cart.items, { id: action.id, price: action.price, qty: 1 }] };
    }
    case "removed": return { ...cart, items: cart.items.filter(i => i.id !== action.id) };
    default: throw new Error(`Unknown action: ${action.type}`);
  }
}

test("adding the same course twice increases quantity", () => {
  const s = [{ type: "added", id: "react", price: 4900 }, { type: "added", id: "react", price: 4900 }].reduce(cartReducer, { items: [] });
  assert.deepEqual(s.items, [{ id: "react", price: 4900, qty: 2 }]);
});
test("removing leaves other items and doesn't mutate state", () => {
  const before = { items: [{ id: "a", price: 1, qty: 1 }, { id: "b", price: 2, qty: 1 }] };
  const after = cartReducer(before, { type: "removed", id: "a" });
  assert.deepEqual(after.items.map(i => i.id), ["b"]);
  assert.equal(before.items.length, 2);
});
test("unknown actions throw", () => {
  assert.throws(() => cartReducer({ items: [] }, { type: "aded" }), /Unknown action/);
});
```

```text
✔ adding the same course twice increases quantity
✔ removing leaves other items and doesn't mutate state
✔ unknown actions throw
ℹ tests 3
ℹ pass 3
ℹ fail 0
```

## Component tests with React Testing Library

RTL renders components into a simulated DOM (jsdom) and queries them **the way users find things**: by role, label and text. A typical Vitest test (run with `npx vitest` in a Vite project with `jsdom`, `@testing-library/react`, `@testing-library/user-event` and `@testing-library/jest-dom` installed):

```text
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { SignUpForm } from "./SignUpForm";

test("shows an error for an invalid email and submits a valid form", async () => {
  const user = userEvent.setup();
  const onSubmit = vi.fn();
  render(<SignUpForm onSubmit={onSubmit} />);

  await user.type(screen.getByLabelText(/email/i), "anna@example");
  await user.click(screen.getByRole("button", { name: /create account/i }));
  expect(screen.getByRole("alert")).toHaveTextContent(/name@example.com/);
  expect(onSubmit).not.toHaveBeenCalled();

  await user.clear(screen.getByLabelText(/email/i));
  await user.type(screen.getByLabelText(/email/i), "anna@example.com");
  await user.type(screen.getByLabelText(/password/i), "correct horse battery");
  await user.click(screen.getByLabelText(/accept the terms/i));
  await user.click(screen.getByRole("button", { name: /create account/i }));
  expect(onSubmit).toHaveBeenCalledWith({ email: "anna@example.com", password: "correct horse battery", terms: true });
});
```

Principles:

- Query by **role and accessible name** first (`getByRole("button", { name: /save/i })`), then label, then text; `data-testid` only as a last resort. If you can't find an element by role, users of assistive technology may not either.
- Interact with **userEvent** (real typing and clicking sequences), not by calling handlers or setting state.
- Assert on **visible output**, not internal state or which hooks ran.
- Use `findBy...` (async) for things that appear after loading.

## Mocking the network

**MSW** intercepts `fetch` at the network level with request handlers, so components use their real data-fetching code:

```text
const server = setupServer(
  http.get("/api/courses/:id", ({ params }) =>
    params.id === "missing" ? new HttpResponse(null, { status: 404 }) : HttpResponse.json({ id: params.id, title: "React" }))
);
beforeAll(() => server.listen()); afterEach(() => server.resetHandlers()); afterAll(() => server.close());
```

Test the success, error and loading paths. Mocking your own data hooks instead hides bugs in them.

## Common mistakes

- **Testing implementation details** (state values, class names, internal functions), so refactors break tests.
- **`getByTestId` everywhere**, missing accessibility problems.
- **No async handling**, causing flaky tests (`act` warnings).
- **Mocking too much**, so tests pass while the app is broken.
- **Only end-to-end tests**, which are slow and flaky as the main safety net.

## Try it

Write the test cases (names only) for a `CourseDetails` component that fetches a course.

Possible answer: "shows a loading indicator while fetching"; "shows the course title and lessons after loading"; "shows an error message with a retry button when the API returns 500"; "retrying after an error loads the course"; "shows 'Course not found' for 404"; "switching courseId quickly shows the latest course" (race condition); each using MSW handlers and RTL queries by role and text.

## Summary

- Test pure logic with fast unit tests; components with React Testing Library; network with MSW; key flows end to end.
- Query by role, label and text and interact through userEvent, asserting what users see.
- Mock at the network level and cover loading, success and error paths.

## Key terms

- **React Testing Library:** A library for testing components through the user's perspective.
- **jsdom:** A JavaScript implementation of the DOM for Node.
- **userEvent:** Simulates realistic user interactions.
- **MSW:** Mock Service Worker, network-level API mocking.
- **Implementation detail:** Internal code structure users don't see.
