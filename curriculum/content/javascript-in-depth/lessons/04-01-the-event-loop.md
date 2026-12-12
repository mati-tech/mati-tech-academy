---
title: The event loop
module: 4
position: 1
minutes: 30
objectives:
  - Explain the call stack, task queue and microtask queue
  - Predict the order of asynchronous output
  - Avoid blocking the event loop
skills: [js-async-programming]
sources:
  - title: "MDN: The event loop"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Event_loop
  - title: "Node.js: The Node.js event loop"
    url: https://nodejs.org/en/learn/asynchronous-work/event-loop-timers-and-nexttick
  - title: "HTML Standard: Event loops"
    url: https://html.spec.whatwg.org/multipage/webappapis.html#event-loops
---

## Why this matters

JavaScript runs your code on **one thread**, yet a browser stays responsive while downloading files and a Node.js server handles thousands of connections. The event loop makes that possible. Understanding it explains why `setTimeout(fn, 0)` doesn't run immediately, why promise callbacks run before timers, and why one slow loop freezes a whole page or server.

## The pieces

- **Call stack:** functions currently executing. JavaScript runs one thing at a time, to completion.
- **Runtime APIs:** timers, network, file system and DOM events run *outside* your JavaScript (in the browser or libuv in Node.js) and queue callbacks when done.
- **Task (macrotask) queue:** callbacks from timers, I/O, UI events, `setImmediate` (Node.js).
- **Microtask queue:** promise reactions (`.then`, code after `await`) and `queueMicrotask`.

The loop:

1. Run the current script/task until the stack is empty.
2. Run **all** microtasks (including ones added meanwhile).
3. Browser: render if needed (style, layout, paint; `requestAnimationFrame` callbacks before).
4. Take the **next task** from the queue, go to 1.

## Predicting order

```javascript
console.log("1 script start");
setTimeout(() => console.log("6 timeout"), 0);
Promise.resolve().then(() => console.log("4 microtask 1")).then(() => console.log("5 microtask 2"));
queueMicrotask(() => console.log("4b queueMicrotask"));
(async () => {
  console.log("2 inside async function (synchronous part)");
  await null;
  console.log("4c after await");
})();
console.log("3 script end");
```

```text
1 script start
2 inside async function (synchronous part)
3 script end
4 microtask 1
4b queueMicrotask
4c after await
5 microtask 2
6 timeout
```

All synchronous code first (1, 2, 3); then every microtask in the order queued (the first `.then`, `queueMicrotask`, the code after `await`, then the chained `.then`); only then the timer task. `setTimeout(fn, 0)` means "at least 0 ms, as a new task", not "now".

Node.js extras: `process.nextTick` callbacks run even before promise microtasks; `setImmediate` runs in the "check" phase after I/O.

## Blocking the loop

While your code runs, nothing else can: no clicks, no rendering, no other requests on a server.

```javascript
const start = Date.now();
setTimeout(() => console.log(`timer fired after ${Date.now() - start} ms (asked for 10)`), 10);
let x = 0;
while (Date.now() - start < 200) x++;      // 200 ms of busy work blocks everything
console.log("busy loop done");
```

```text
busy loop done
timer fired after 203 ms (asked for 10)
```

Fixes for heavy work:

- **Split** it into chunks and yield between them (`await new Promise(r => setTimeout(r))` or `scheduler.yield()` in browsers).
- Move it to a **Web Worker** (browser) or **worker thread** (Node.js `node:worker_threads`), which runs on another thread with message passing.
- Use **streaming** instead of loading huge data at once (lesson 5.2).
- In Node.js, avoid synchronous APIs like `fs.readFileSync` in request handlers.

## Common mistakes

- **Expecting `setTimeout(fn, 0)` to run before promise callbacks.**
- **CPU-heavy loops** in request handlers or UI events.
- **Infinite microtask loops** (a `.then` that keeps queueing another) starving rendering and timers.
- **Assuming timer delays are exact.**

## Try it

Predict the order of: `setTimeout(() => log("A"))`, `Promise.resolve().then(() => log("B"))`, `log("C")`, `requestAnimationFrame(() => log("D"))` in a browser.

Possible answer: C (synchronous), B (microtask), then usually D before A or A before D depending on when the next frame is due: `requestAnimationFrame` runs before the next paint, timers as tasks. Only C then B is guaranteed.

## Summary

- One thread runs JavaScript; runtime APIs work in the background and queue callbacks.
- After each task, all microtasks run; then rendering; then the next task.
- Long synchronous work blocks everything: chunk it, stream it or move it to workers.

## Key terms

- **Call stack:** Functions currently executing.
- **Task (macrotask):** A queued callback such as a timer or event.
- **Microtask:** Promise reactions and queueMicrotask callbacks, run after each task.
- **Blocking:** Long synchronous work preventing other code from running.
- **Web Worker / worker thread:** JavaScript running on another thread.
