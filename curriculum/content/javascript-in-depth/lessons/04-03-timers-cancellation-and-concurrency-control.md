---
title: Timers, cancellation and concurrency control
module: 4
position: 3
minutes: 30
objectives:
  - Cancel work with AbortController
  - Add timeouts and retries with backoff
  - Limit concurrency and process async iterables
skills: [js-async-programming]
sources:
  - title: "MDN: AbortController"
    url: https://developer.mozilla.org/en-US/docs/Web/API/AbortController
  - title: "MDN: AbortSignal.timeout()"
    url: https://developer.mozilla.org/en-US/docs/Web/API/AbortSignal/timeout_static
  - title: "MDN: for await...of"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/for-await...of
---

## Why this matters

Networks are slow and unreliable. A robust program gives up after a reasonable time, retries transient failures without hammering a struggling server, cancels work the user no longer needs (they typed another search term), and doesn't open 10,000 connections at once. These patterns separate demo code from production code.

## Cancellation with AbortController

`AbortController` creates a **signal** that many APIs accept (`fetch`, Node.js streams and timers, `addEventListener`). Calling `abort()` cancels them; the promise rejects with an `AbortError`.

```text
let controller;
searchInput.addEventListener("input", async (e) => {
  controller?.abort();                         // cancel the previous search
  controller = new AbortController();
  try {
    const res = await fetch(`/api/search?q=${encodeURIComponent(e.target.value)}`, { signal: controller.signal });
    render(await res.json());
  } catch (err) {
    if (err.name !== "AbortError") showError(err);
  }
});
```

Timeouts: `fetch(url, { signal: AbortSignal.timeout(5000) })`; combine signals with `AbortSignal.any([userSignal, AbortSignal.timeout(5000)])`. Your own async functions can accept a `signal` and check `signal.throwIfAborted()` or listen for `"abort"`.

## Retries with exponential backoff

Retry only **transient** errors (timeouts, 429, 502/503/504), not 400 or 404. Wait longer each time, with random **jitter** so many clients don't retry in sync.

```javascript
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

async function retry(fn, { retries = 4, base = 20, isRetryable = () => true } = {}) {
  for (let attempt = 0; ; attempt++) {
    try {
      return await fn(attempt);
    } catch (err) {
      if (attempt >= retries || !isRetryable(err)) throw err;
      const delay = base * 2 ** attempt * (0.5 + Math.random() / 2);   // backoff with jitter
      console.log(`attempt ${attempt + 1} failed (${err.message}), retrying`);
      await sleep(delay);
    }
  }
}

let calls = 0;
const flaky = async () => { if (++calls < 3) throw new Error("503 Service Unavailable"); return "data"; };
console.log("result:", await retry(flaky, { isRetryable: e => e.message.startsWith("5") }));
```

```text
attempt 1 failed (503 Service Unavailable), retrying
attempt 2 failed (503 Service Unavailable), retrying
result: data
```

## Limiting concurrency

`Promise.all(urls.map(fetch))` starts everything at once. A pool keeps at most *n* running:

```javascript
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

async function mapLimit(items, limit, fn) {
  const results = new Array(items.length);
  let next = 0, active = 0, peak = 0;
  async function worker() {
    while (next < items.length) {
      const i = next++;
      active++; peak = Math.max(peak, active);
      try { results[i] = await fn(items[i]); } finally { active--; }
    }
  }
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, worker));
  return { results, peak };
}

const t = Date.now();
const { results, peak } = await mapLimit([1, 2, 3, 4, 5, 6, 7, 8], 3, async (n) => { await sleep(30); return n * n; });
console.log(results.join(","), "peak concurrency:", peak, `~${Math.round((Date.now() - t) / 30) * 30} ms`);
```

```text
1,4,9,16,25,36,49,64 peak concurrency: 3 ~90 ms
```

Eight 30 ms jobs, three at a time: three "rounds" of about 30 ms. Libraries such as `p-limit` and `p-queue` do this with more features (rate limits, priorities).

## Async iteration

Data that arrives over time (stream chunks, paginated APIs, messages) fits **async iterables** with `for await...of`:

```javascript
async function* fetchPages(total) {               // fake paginated API
  for (let page = 1; page <= total; page++) {
    await new Promise(r => setTimeout(r, 10));
    yield { page, items: [`item${page}a`, `item${page}b`] };
  }
}
const all = [];
for await (const { page, items } of fetchPages(3)) {
  all.push(...items);
  if (page === 2) console.log("processing while later pages are still coming");
}
console.log(all);
```

```text
processing while later pages are still coming
[ 'item1a', 'item1b', 'item2a', 'item2b', 'item3a', 'item3b' ]
```

Node.js streams, `ReadableStream` in browsers and many SDKs are async iterable.

## Timers

`setTimeout`/`clearTimeout`, `setInterval`/`clearInterval` (prefer a `setTimeout` loop for async work so runs don't overlap), and in Node.js `import { setTimeout as sleep } from "node:timers/promises"`. Always clear intervals and listeners when a component or connection is closed, or they leak.

## Common mistakes

- **No timeout** on network calls, so requests hang forever.
- **Retrying non-idempotent operations** (payments) without an idempotency key.
- **Immediate tight retries** that make an outage worse.
- **Ignoring AbortError** handling and showing it to users as a failure.

## Try it

Write `withTimeout(promise, ms)` that rejects with `new Error("timeout")` if the promise doesn't settle in time.

Possible answer: `const withTimeout = (p, ms) => Promise.race([p, new Promise((_, reject) => setTimeout(() => reject(new Error("timeout")), ms))]);` (better still, pass `AbortSignal.timeout(ms)` to the operation so it's actually cancelled, not just ignored).

## Summary

- Cancel with AbortController and signals; use AbortSignal.timeout for deadlines.
- Retry transient errors with exponential backoff and jitter; keep operations idempotent.
- Limit concurrency with a pool; process streaming data with async iterables.

## Key terms

- **AbortController / AbortSignal:** Cancellation mechanism for async operations.
- **Exponential backoff:** Increasing waits between retries.
- **Jitter:** Random variation added to retry delays.
- **Concurrency limit:** Maximum number of tasks running at once.
- **Async iterable:** Source consumed with for await...of.
