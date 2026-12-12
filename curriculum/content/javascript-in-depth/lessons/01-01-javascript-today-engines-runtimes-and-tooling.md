---
title: "JavaScript today: engines, runtimes and tooling"
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain how engines and runtimes run JavaScript
  - Run code in Node.js and the browser console
  - Set up a project with npm and ES modules
skills: [js-language-core, js-professional-practice]
sources:
  - title: "MDN: JavaScript technologies overview"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/JavaScript_technologies_overview
  - title: "Node.js: Introduction to Node.js"
    url: https://nodejs.org/en/learn/getting-started/introduction-to-nodejs
  - title: "TC39 proposals process"
    url: https://tc39.es/process-document/
---

## Why this matters

JavaScript runs in every browser, on servers (Node.js, Deno, Bun), in mobile and desktop apps, and at the edge (Cloudflare Workers). Web Foundations showed you how to use it on a page. This course explains how the language actually behaves, so you can predict tricky code, debug faster and write programs other developers trust.

## Language, engine, runtime

- **ECMAScript** is the language standard, updated every year by the TC39 committee (ES2015 brought classes, modules, `let`/`const`, arrow functions, promises; later years added `async`/`await`, optional chaining `?.`, `??`, top-level `await` and more).
- An **engine** parses, compiles and runs the code: **V8** (Chrome, Edge, Node.js, Deno), **SpiderMonkey** (Firefox), **JavaScriptCore** (Safari, Bun). Engines compile hot code to fast machine code with a just-in-time (JIT) compiler.
- A **runtime** gives the engine an environment: the browser adds the DOM, `fetch`, `localStorage`; Node.js adds files, networking and processes. The **event loop** (module 4) belongs to the runtime.

So `Array.prototype.map` is the language, `document.querySelector` is the browser, and `fs.readFile` is Node.js.

## Running code

- **Browser console** (F12): quick experiments with the DOM.
- **Node.js REPL:** type `node`; exit with Ctrl+D.
- **Files:** `node app.js`; `node --watch app.js` reruns on change.

Install the current **LTS** (long-term support) version of Node.js from nodejs.org, or with a version manager (nvm, fnm, Volta) so each project can pin its version.

## A modern project

```text
mkdir todo-cli && cd todo-cli
npm init -y                      # creates package.json
npm pkg set type=module          # treat .js files as ES modules
npm install --save-dev vitest    # a dev dependency
```

```json
{
  "name": "todo-cli",
  "type": "module",
  "scripts": { "start": "node src/index.js", "test": "vitest" },
  "devDependencies": { "vitest": "^3.0.0" }
}
```

`npm run start` and `npm test` run scripts; `package-lock.json` records exact installed versions (commit it); `node_modules` is never committed.

Useful tools: **ESLint** (finds bugs and bad patterns), **Prettier** (formatting), **TypeScript** (types, lesson 5.3), and bundlers such as **Vite** for browser apps.

## Strictness

ES modules and classes run in **strict mode** automatically, which turns silent mistakes into errors (assigning to an undeclared variable throws instead of creating a global). In old-style scripts, add `"use strict";` at the top.

```javascript
const add = (a, b) => a + b;
console.log(add(2, 3));
console.log(typeof add, typeof globalThis);
```

```text
5
function object
```

## Common mistakes

- **Confusing language features with runtime APIs** ("JavaScript can't read files": Node.js can; browsers can't, for security).
- **Using `var` and sloppy-mode scripts** in new code.
- **Committing `node_modules`** or not committing the lockfile.
- **Copying Stack Overflow code from 2012** that predates modern syntax.

## Try it

1. Which of these come from the language, the browser or Node.js: `JSON.parse`, `setTimeout`, `process.argv`, `document.body`, `Promise`?
2. Create a project with `"type": "module"`, add a script `hello` that prints the Node.js version with `console.log(process.version)`, and run it.

Possible answers: 1. Language: `JSON.parse`, `Promise`. Browser: `document.body`. Node.js: `process.argv`. `setTimeout` is provided by both runtimes (not the ECMAScript language itself). 2. `npm init -y`, `npm pkg set type=module`, create `hello.js` with the line, add `"hello": "node hello.js"` to scripts, then `npm run hello`.

## Summary

- ECMAScript is the language; engines like V8 run it; runtimes (browser, Node.js) add APIs and the event loop.
- Use Node.js LTS, npm projects with `"type": "module"`, a committed lockfile, and tools like ESLint and Prettier.
- Modules run in strict mode, which catches common mistakes.

## Key terms

- **ECMAScript:** The JavaScript language standard.
- **Engine:** Software that executes JavaScript (V8, SpiderMonkey, JavaScriptCore).
- **Runtime:** The environment providing APIs (browser, Node.js).
- **npm:** Node's package manager and registry.
- **Strict mode:** A stricter variant of JavaScript that throws on common mistakes.
