---
title: Testing JavaScript
module: 6
position: 1
minutes: 30
objectives:
  - Write unit tests with node:test or Vitest
  - Mock dependencies and test async code
  - Measure coverage and test DOM code
skills: [js-professional-practice, testing-basics]
sources:
  - title: "Node.js: Test runner"
    url: https://nodejs.org/api/test.html
  - title: "Vitest documentation"
    url: https://vitest.dev/guide/
  - title: "Testing Library: Guiding principles"
    url: https://testing-library.com/docs/guiding-principles
---

## Why this matters

JavaScript's flexibility makes it easy to break something far from where you changed code. Tests catch those regressions in seconds, document how code should behave, and let you refactor with confidence. Employers expect developers to write them.

## Tools

- **node:test** + **node:assert**: built into Node.js, no dependencies. `node --test` finds `*.test.js` files.
- **Vitest**: fast, Jest-compatible API, great with Vite and TypeScript; **Jest** in many existing projects.
- **Testing Library** for UI components; **Playwright** or Cypress for end-to-end browser tests.

## A unit test

Code under test (`cart.js`):

```text
export function cartTotal(items, { discountCode } = {}) {
  if (!Array.isArray(items)) throw new TypeError("items must be an array");
  const subtotal = items.reduce((s, { price, qty }) => s + price * qty, 0);
  const discount = discountCode === "SAVE10" ? Math.round(subtotal * 0.1) : 0;
  return subtotal - discount;
}
```

Tests in the same style (prices in cents) run here with the built-in runner:

```javascript
import { test, describe, mock } from "node:test";
import assert from "node:assert/strict";

function cartTotal(items, { discountCode } = {}) {
  if (!Array.isArray(items)) throw new TypeError("items must be an array");
  const subtotal = items.reduce((s, { price, qty }) => s + price * qty, 0);
  const discount = discountCode === "SAVE10" ? Math.round(subtotal * 0.1) : 0;
  return subtotal - discount;
}

describe("cartTotal", () => {
  test("adds price times quantity", () => {
    assert.equal(cartTotal([{ price: 250, qty: 2 }, { price: 100, qty: 1 }]), 600);
  });
  test("empty cart is 0", () => assert.equal(cartTotal([]), 0));
  test("applies SAVE10", () => assert.equal(cartTotal([{ price: 1000, qty: 1 }], { discountCode: "SAVE10" }), 900));
  test("rejects non-arrays", () => assert.throws(() => cartTotal(null), TypeError));
});

// Async code and mocks: inject the dependency so tests can replace it
async function getUserName(id, fetchUser) {
  const user = await fetchUser(id);
  return user?.name ?? "unknown";
}

test("uses the fetched user's name", async () => {
  const fakeFetch = mock.fn(async (id) => ({ id, name: "Ada" }));
  assert.equal(await getUserName(7, fakeFetch), "Ada");
  assert.equal(fakeFetch.mock.callCount(), 1);
  assert.deepEqual(fakeFetch.mock.calls[0].arguments, [7]);
});

test("rejects are propagated", async () => {
  await assert.rejects(getUserName(1, async () => { throw new Error("down"); }), /down/);
});
```

```text
    ok 1 - adds price times quantity
    ok 2 - empty cart is 0
    ok 3 - applies SAVE10
    ok 4 - rejects non-arrays
ok 1 - cartTotal
ok 2 - uses the fetched user's name
ok 3 - rejects are propagated
# tests 6
# pass 6
# fail 0
```

(The runner prints TAP output; the lines above are its summary. In a terminal, `node --test` shows a coloured list instead.) Vitest uses the same ideas: `import { describe, it, expect, vi } from "vitest"`, `expect(x).toBe(600)`, `vi.fn()`.

## Good tests

- **Arrange, act, assert**; one behaviour per test; descriptive names.
- Test **behaviour through the public interface**, not private details.
- Cover edge cases: empty input, invalid input, boundaries, errors.
- Keep tests **fast and deterministic**: no real network, fixed time (`mock.timers` / `vi.useFakeTimers()`), seeded randomness.
- **Dependency injection** (pass collaborators in) makes mocking simple; module mocking (`vi.mock`) is the fallback.

## Coverage and DOM tests

- `node --test --experimental-test-coverage` or `vitest --coverage` show which lines run. Use coverage to find **untested areas**, not as a target to game.
- DOM code: run tests in **jsdom** or **happy-dom** environments, query elements the way users find them (by role and label text) with Testing Library, and simulate events.
- **End-to-end tests** (Playwright) check the real app in real browsers; keep them few and focused on critical flows.

## Common mistakes

- **Testing implementation details**, so every refactor breaks tests.
- **Async tests without `await`** that pass while assertions never run.
- **Tests depending on each other's order or shared state.**
- **Over-mocking** until tests only test the mocks.

## Try it

Write tests for `slugify(text)`, which lowercases, trims, replaces spaces with hyphens and removes characters other than a–z, 0–9 and hyphens. List at least five cases.

Possible answer: "Hello World" → "hello-world"; "  trim me  " → "trim-me"; "Ça va?" → "a-va" (or decide on transliteration and test it); "" → ""; "multiple   spaces" → "multiple-spaces"; "already-slugged" unchanged; numbers kept ("Top 10" → "top-10").

## Summary

- Use node:test or Vitest for unit tests, Testing Library for UI, Playwright for end-to-end.
- Test behaviour with clear, fast, deterministic tests; inject dependencies to mock them.
- Use coverage to find gaps; await async assertions.

## Key terms

- **Unit test:** A test of a small piece of code in isolation.
- **Mock:** A fake replacing a real dependency.
- **Dependency injection:** Passing collaborators in rather than creating them inside.
- **Coverage:** Which code the tests execute.
- **End-to-end test:** Testing the whole application through its UI.
