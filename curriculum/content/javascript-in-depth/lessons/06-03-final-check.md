---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Read and explain unfamiliar JavaScript
  - Show the course outcomes in a final quiz
skills: [js-language-core, js-async-programming, js-professional-practice]
sources:
  - title: "MDN JavaScript Reference"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference
  - title: "Node.js Learn"
    url: https://nodejs.org/en/learn
---

## You've reached the end

You now understand how JavaScript really behaves: types and coercion, scope and closures, `this`, prototypes and classes, iteration and generators, collections and copying, errors, modules, the event loop, promises, cancellation and concurrency, the DOM and Node.js, TypeScript, testing, performance and security. The final quiz checks the ideas; the capstone asks you to build a real, tested tool.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Language core | Explain engines and runtimes; predict coercion and equality; use closures and avoid hoisting traps |
| 2. Functions and objects | Predict `this`; design classes with private fields; transform data with array methods and generators |
| 3. Data, errors, modules | Choose Map/Set/WeakMap; copy deeply; handle and wrap errors; manage ES modules and npm |
| 4. Async | Predict event-loop order; use async/await and combinators; cancel, retry and limit concurrency |
| 5. Browser and server | Use delegation and browser APIs; build Node.js servers and streaming tools; type code with TypeScript |
| 6. Professional practice | Test with node:test/Vitest; profile and fix leaks; prevent XSS and prototype pollution |

## Read this code

Explain what it does and spot the bug before reading the answer:

```text
async function loadAll(ids) {
  const results = [];
  ids.forEach(async (id) => {
    const res = await fetch(`/api/items/${id}`);
    results.push(await res.json());
  });
  return results;
}
```

Answer: it intends to fetch every item, but `forEach` doesn't wait for async callbacks, so it returns an empty array immediately; there's also no error handling, no check of `res.ok`, and no concurrency limit. Fix: `return Promise.all(ids.map(async id => { const res = await fetch(...); if (!res.ok) throw new Error(...); return res.json(); }))`, or `mapLimit` for many ids.

## Where to go next

- **Frameworks:** React (with Next.js), Vue or Svelte for front ends; Express, Fastify or NestJS for back ends.
- **Courses here:** Web APIs with FastAPI (compare back-end styles), CI/CD Pipelines, Containers with Docker, System Design.
- **Practice:** build and publish a small npm package or CLI, contribute to an open-source JavaScript project, solve exercises on Exercism's JavaScript track.

## Key terms

- **Closure:** Function plus captured variables.
- **Prototype chain:** How objects inherit.
- **Microtask:** Promise continuation run before the next task.
- **AbortController:** Cancellation for async work.
- **Type narrowing:** Refining types with checks in TypeScript.
