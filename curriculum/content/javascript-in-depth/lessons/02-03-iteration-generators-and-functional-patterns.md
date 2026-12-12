---
title: Iteration, generators and functional patterns
module: 2
position: 3
minutes: 30
objectives:
  - Use map, filter, reduce and friends
  - Implement the iteration protocol
  - Write generators for lazy sequences
skills: [js-language-core]
sources:
  - title: "MDN: Array"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array
  - title: "MDN: Iteration protocols"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Iteration_protocols
  - title: "MDN: function*"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/function*
---

## Why this matters

Most programs transform lists of data: orders, users, log lines. JavaScript's array methods express these transformations clearly, and iterators and generators let you process data step by step, even infinite or very large sequences, without building huge arrays.

## Array methods

| Method | Returns | Use |
| --- | --- | --- |
| `map(fn)` | new array | transform each item |
| `filter(fn)` | new array | keep matching items |
| `reduce(fn, init)` | one value | combine into a total, object or map |
| `find(fn)` / `findLast` / `findIndex` | item / index | first match |
| `some(fn)` / `every(fn)` | boolean | any / all match |
| `flatMap(fn)` | new array | map then flatten one level |
| `toSorted`, `toReversed`, `with`, `toSpliced` | new array | non-mutating versions (ES2023) |
| `sort`, `reverse`, `splice`, `push` | mutate! | in-place changes |
| `Object.groupBy(items, fn)` | object | group items by key (ES2024) |

```javascript
const orders = [
  { id: 1, customer: "Ada", total: 120, status: "paid" },
  { id: 2, customer: "Bob", total: 40, status: "refunded" },
  { id: 3, customer: "Ada", total: 75, status: "paid" },
  { id: 4, customer: "Cy", total: 300, status: "paid" },
];
const paid = orders.filter(o => o.status === "paid");
const revenue = paid.reduce((sum, o) => sum + o.total, 0);
const byCustomer = paid.reduce((acc, o) => ({ ...acc, [o.customer]: (acc[o.customer] ?? 0) + o.total }), {});
const top = paid.toSorted((a, b) => b.total - a.total).map(o => o.id);
console.log(revenue, byCustomer, top);
console.log(Object.keys(Object.groupBy(orders, o => o.status)));
console.log(orders.some(o => o.total > 250), orders.every(o => o.total > 50));
```

```text
495 { Ada: 195, Cy: 300 } [ 4, 1, 3 ]
[ 'paid', 'refunded' ]
true false
```

Chains read top to bottom like a recipe. For very large data or hot loops, a plain `for...of` loop can be faster and is still fine to use.

## The iteration protocol

`for...of`, spread `[...x]`, destructuring and `Array.from` work with any **iterable**: an object with a `[Symbol.iterator]()` method returning an **iterator** whose `next()` returns `{ value, done }`. Arrays, strings, Maps, Sets and many DOM collections are iterable.

```javascript
class Range {
  constructor(start, end, step = 1) { Object.assign(this, { start, end, step }); }
  [Symbol.iterator]() {
    let current = this.start;
    const { end, step } = this;
    return { next: () => current < end
      ? { value: (current += step) - step, done: false }
      : { value: undefined, done: true } };
  }
}
console.log([...new Range(0, 10, 3)], Math.max(...new Range(1, 5)));
```

```text
[ 0, 3, 6, 9 ] 4
```

## Generators

A **generator function** (`function*`) returns an iterator automatically. `yield` pauses the function and hands out a value; the next `next()` resumes it. Values are produced **lazily**, only when asked for.

```javascript
function* naturals() { let n = 1; while (true) yield n++; }    // infinite, but lazy
function* take(iter, n) { for (const x of iter) { if (n-- <= 0) return; yield x; } }
function* mapIter(iter, fn) { for (const x of iter) yield fn(x); }
function* filterIter(iter, fn) { for (const x of iter) if (fn(x)) yield x; }

const squaresOfOdds = take(mapIter(filterIter(naturals(), n => n % 2), n => n * n), 5);
console.log([...squaresOfOdds]);

function* idGenerator(prefix) { let i = 0; while (true) yield `${prefix}-${String(++i).padStart(3, "0")}`; }
const ids = idGenerator("INV");
console.log(ids.next().value, ids.next().value);
```

```text
[ 1, 9, 25, 49, 81 ]
INV-001 INV-002
```

Modern engines also provide **iterator helpers** (`naturals().filter(...).map(...).take(5).toArray()`), now part of the language. **Async generators** (`async function*`, `for await...of`) handle streams of data arriving over time (lesson 4.3).

## Functional style, practically

- Prefer **non-mutating** operations and return new values; it avoids "who changed this array?" bugs.
- Keep callbacks small and named when they grow: `orders.filter(isPaid)`.
- Don't use `map` for side effects (use `forEach` or `for...of`); don't force everything into `reduce` when a loop is clearer.

## Common mistakes

- **`sort()` mutating the original** array (use `toSorted`).
- **Forgetting the initial value in `reduce`**, which breaks on empty arrays.
- **Default `sort()` on numbers** (sorts as strings).
- **`forEach` with `async` callbacks**, which doesn't wait (lesson 4.2).

## Try it

Given `words = ["apple", "Avocado", "banana", "blueberry", "cherry"]`, produce an object mapping each first letter (lowercase) to the count of words starting with it.

Possible answer: `words.reduce((acc, w) => { const k = w[0].toLowerCase(); acc[k] = (acc[k] ?? 0) + 1; return acc; }, {})` gives `{ a: 2, b: 2, c: 1 }`; or `Object.fromEntries(Object.entries(Object.groupBy(words, w => w[0].toLowerCase())).map(([k, v]) => [k, v.length]))`.

## Summary

- `map`, `filter`, `reduce`, `find`, `some`, `every`, `flatMap`, `groupBy` and the non-mutating `toSorted` family express data transformations.
- Iterables power `for...of` and spread; implement `[Symbol.iterator]` for your own collections.
- Generators produce lazy sequences, even infinite ones, with `yield`.

## Key terms

- **Iterable / iterator:** Objects that can be looped over / that produce values with next().
- **Generator:** A function that can pause with yield.
- **Lazy evaluation:** Computing values only when needed.
- **reduce:** Combining an array into one value.
- **Non-mutating method:** Returns a new array instead of changing the original.
