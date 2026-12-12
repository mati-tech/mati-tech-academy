---
title: "Capstone: a production-quality JavaScript tool"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Build a complete, useful application in modern JavaScript or TypeScript, written to professional standards. Choose one:

- **Price watcher:** a Node.js service that monitors product pages or a public API, stores history and serves a small web dashboard.
- **Study planner:** a browser app with offline support (IndexedDB) and a Node.js sync API.
- **Repository health reporter:** a CLI that analyses GitHub repositories through the public API and produces HTML and JSON reports.
- Your own idea of similar size (agree it with a mentor if possible).

## Requirements

**Language and design (25 points)**

- ES modules, clear module boundaries, classes or functions with closures where they fit, no `var` or `==`.
- Data modelled clearly (TypeScript strongly recommended with `strict`), immutable updates where state is shared.
- Custom errors with causes, input validated at boundaries.

**Asynchronous behaviour (25 points)**

- Network calls with timeouts, retries with backoff for transient errors, cancellation and a concurrency limit.
- No blocking of the event loop for large data (streams, chunking or workers).

**Runtime features (15 points)**

- Node.js: configuration through environment variables, graceful shutdown, correct exit codes. Browser: event delegation, efficient DOM updates, accessible controls.

**Quality (25 points)**

- Unit tests (node:test or Vitest) for core logic including async paths and failures, with coverage report; ESLint and Prettier configured; CI running lint, type-check and tests.
- A short performance check (profile or benchmark) and a security review (dependencies audited, no secrets in code, XSS/prototype-pollution safe).

**Documentation (10 points)**

- README with setup, usage, architecture diagram and known limitations.

## What to hand in

A link to the repository (and a deployed demo if it has a web part) and a text summary of design decisions, test results and what you'd improve.

## How it's graded

| Criterion | Points |
| --- | --- |
| Language use and design | 25 |
| Asynchronous correctness and robustness | 25 |
| Runtime features | 15 |
| Testing, tooling, performance and security | 25 |
| Documentation | 10 |
