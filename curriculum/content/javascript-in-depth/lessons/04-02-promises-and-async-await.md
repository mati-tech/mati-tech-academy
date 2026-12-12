---
title: Promises and async/await
module: 4
position: 2
minutes: 30
objectives:
  - Create and chain promises
  - Write async functions with proper error handling
  - Run tasks concurrently with Promise.all, allSettled, race and any
skills: [js-async-programming]
sources:
  - title: "MDN: Using promises"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Using_promises
  - title: "MDN: async function"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/async_function
  - title: "MDN: Promise.allSettled()"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/allSettled
---

## Why this matters

Almost every real program waits for something: network requests, databases, files, timers. Promises and `async`/`await` let you write that code clearly. The most common async bugs are forgotten `await`s, unhandled rejections and doing things one by one that could run at the same time.

## Promises

A **promise** represents a future result. It's **pending**, then settles once: **fulfilled** with a value or **rejected** with an error.

```text
const p = new Promise((resolve, reject) => {
  setTimeout(() => resolve("done"), 100);
});
p.then(value => ...).catch(err => ...).finally(() => ...);
```

`.then` returns a new promise, so steps chain; returning a promise inside `.then` waits for it; a thrown error skips to the next `.catch`. You'll rarely write `new Promise` yourself except to wrap callback APIs (`util.promisify` does it in Node.js).

## async / await

An `async` function always returns a promise. `await` pauses the function (not the whole program) until the promise settles, then gives its value or throws its error.

```javascript
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
async function fetchUser(id) {                       // fake API
  await sleep(50);
  if (id === 3) throw new Error(`user ${id} not found`);
  return { id, name: ["Ada", "Bob", "Cy"][id - 1] };
}

async function main() {
  try {
    const ada = await fetchUser(1);
    console.log("got", ada.name);
    await fetchUser(3);
  } catch (err) {
    console.log("caught:", err.message);
  }

  let t = Date.now();
  for (const id of [1, 2]) await fetchUser(id);               // sequential
  console.log(`sequential: ~${Math.round((Date.now() - t) / 50) * 50} ms`);

  t = Date.now();
  const users = await Promise.all([1, 2].map(fetchUser));      // concurrent
  console.log(`concurrent: ~${Math.round((Date.now() - t) / 50) * 50} ms`, users.map(u => u.name));

  const results = await Promise.allSettled([1, 2, 3].map(fetchUser));
  console.log(results.map(r => r.status === "fulfilled" ? r.value.name : `failed (${r.reason.message})`));

  const fastest = await Promise.race([sleep(30).then(() => "cache"), sleep(80).then(() => "network")]);
  console.log("race winner:", fastest);
}
main();
```

```text
got Ada
caught: user 3 not found
sequential: ~100 ms
concurrent: ~50 ms [ 'Ada', 'Bob' ]
[ 'Ada', 'Bob', 'failed (user 3 not found)' ]
race winner: cache
```

## The combinators

| Method | Resolves when | Rejects when |
| --- | --- | --- |
| `Promise.all` | all fulfil (array of values, same order) | **any** rejects (first error) |
| `Promise.allSettled` | all settle (array of `{status, value/reason}`) | never |
| `Promise.race` | the first settles (either way) | the first settles with rejection |
| `Promise.any` | the first fulfils | all reject (`AggregateError`) |

Use `all` when you need everything and failure of one means failure; `allSettled` for independent jobs (send 50 emails, report which failed); `race` for timeouts; `any` for "first working mirror".

`Promise.withResolvers()` returns `{ promise, resolve, reject }` for cases where you resolve from outside.

## Async pitfalls

```javascript
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const saved = [];
async function save(item) { await sleep(10); saved.push(item); }

async function wrong(items) { items.forEach(async (i) => { await save(i); }); return saved.length; }
async function right(items) { await Promise.all(items.map(save)); return saved.length; }

console.log("forEach returns before saving:", await wrong(["a", "b"]));
await sleep(20); console.log("...and later:", saved.length);   // the saves finished afterwards
saved.length = 0;
console.log("Promise.all waits:", await right(["a", "b"]));
```

```text
forEach returns before saving: 0
...and later: 2
Promise.all waits: 2
```

- **`forEach` doesn't await** async callbacks; use `for...of` (sequential) or `Promise.all(map(...))` (concurrent).
- **Forgotten `await`**: you get a promise instead of a value, and errors become unhandled rejections. ESLint rules (`no-floating-promises` with TypeScript) catch this.
- **Unhandled rejections** crash Node.js; every promise chain needs a handler somewhere.
- **Unnecessary sequential awaits** for independent work: start both, then await (`const [a, b] = await Promise.all([getA(), getB()])`).
- **Unlimited concurrency** (`Promise.all` on 10,000 URLs) overloads servers; limit it (next lesson).

## Common mistakes

See the pitfalls above; also mixing `.then` chains and `await` in confusing ways, and `try/catch` around a promise you didn't `await` (it won't catch).

## Try it

Rewrite to run concurrently and keep partial results if one fails: `const a = await getWeather(); const b = await getNews(); const c = await getStocks();`

Possible answer: `const [a, b, c] = await Promise.allSettled([getWeather(), getNews(), getStocks()]);` then use `x.status === "fulfilled" ? x.value : fallback` for each, logging rejected reasons.

## Summary

- Promises represent future results; `.then`/`.catch`/`.finally` chain them.
- `async`/`await` makes async code read sequentially; use try/catch for errors.
- Run independent work concurrently with `all`, `allSettled`, `race`, `any`; avoid forEach with async and forgotten awaits.

## Key terms

- **Promise:** An object representing a future value or error.
- **Fulfilled / rejected:** Successful / failed promise states.
- **async function:** A function that returns a promise and can use await.
- **Promise.all / allSettled:** Wait for several promises.
- **Unhandled rejection:** A rejected promise with no error handler.
