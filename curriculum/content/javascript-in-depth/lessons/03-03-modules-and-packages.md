---
title: Modules and packages
module: 3
position: 3
minutes: 25
objectives:
  - Write and import ES modules
  - Explain the differences between ESM and CommonJS
  - Manage dependencies with npm and semantic versioning
skills: [js-language-core, js-professional-practice]
sources:
  - title: "MDN: JavaScript modules"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules
  - title: "Node.js: Modules: ECMAScript modules"
    url: https://nodejs.org/api/esm.html
  - title: "npm Docs: About semantic versioning"
    url: https://docs.npmjs.com/about-semantic-versioning
---

## Why this matters

Real programs are split into many files and depend on packages written by others. Modules keep code organised with clear boundaries; npm brings in millions of packages, along with version conflicts and security risks. Knowing both is everyday professional work.

## ES modules (ESM)

```text
// src/money.js
export const CURRENCY = "EUR";
export function format(cents) { return `${(cents / 100).toFixed(2)} ${CURRENCY}`; }
export default class Wallet { /* ... */ }

// src/app.js
import Wallet, { format, CURRENCY as C } from "./money.js";   // file extension required in Node/browsers
import * as money from "./money.js";
const { default: Chart } = await import("./chart.js");          // dynamic import, loaded on demand
```

Properties of ES modules:

- Each file has its **own scope**; only exports are visible.
- Imports are **live bindings** and **read-only**.
- Modules run **once**, even if imported many times (a singleton cache).
- Static `import` statements are hoisted and analysed before running, which allows **tree-shaking** (bundlers drop unused exports).
- Top-level `await` works.
- In browsers: `<script type="module" src="app.js">` (deferred, strict mode, CORS rules apply).

Prefer **named exports** in most code (easier refactoring and auto-imports); keep modules focused on one job.

## CommonJS (CJS)

The original Node.js format, still common in older packages:

```text
const fs = require("fs");
module.exports = { format };
```

| | ESM | CommonJS |
| --- | --- | --- |
| Syntax | `import`/`export` | `require`/`module.exports` |
| Loading | Static, async-capable | Synchronous, at runtime |
| Top-level await | Yes | No |
| Browser | Native | Needs a bundler |
| Node selection | `.mjs`, or `"type": "module"` | `.cjs`, or default without "type" |

ESM can import most CJS packages; recent Node.js versions can also `require()` ESM modules (without top-level await). New code should use ESM.

## npm and versions

```text
npm install express            # dependency
npm install -D vitest eslint   # dev dependency
npm outdated                   # what can be updated
npm update                     # update within allowed ranges
npm audit                      # known vulnerabilities
npm ci                         # clean install exactly from the lockfile (CI servers)
npx eslint .                   # run a package's binary
```

**Semantic versioning** `MAJOR.MINOR.PATCH`: major = breaking changes, minor = new features, patch = fixes. Ranges in package.json: `^4.18.2` allows 4.x.x ≥ 4.18.2; `~4.18.2` allows 4.18.x; `4.18.2` exact. The **lockfile** records the exact tree installed, so every machine gets the same versions.

Alternatives: **pnpm** (fast, disk-efficient), **Yarn**, **Bun**. Use one per project.

## Choosing dependencies

Each package adds code you must trust and update. Before installing, check: maintenance activity, downloads, open issues, licence, size (bundlephobia), number of transitive dependencies, and whether a built-in API already does it (`fetch`, `structuredClone`, `crypto.randomUUID`, `Intl`, `node:test`).

## Common mistakes

- **Missing file extensions** in ESM imports (`./money` instead of `./money.js`).
- **Circular imports** that lead to undefined values at load time.
- **Mixing `require` and `import`** in one file.
- **Installing packages for trivial tasks** (left-pad style).
- **Ignoring `npm audit`** and outdated majors for years.

## Try it

1. A package.json has `"lodash": "^4.17.20"`. Will `npm update` install 4.17.21? 5.0.0?
2. Split a file containing `formatPrice` and `calculateTax` into a `pricing.js` module and import both into `cart.js`.

Possible answers: 1. 4.17.21 yes (same major); 5.0.0 no (major change outside `^`). 2. In pricing.js: `export function formatPrice(...)` and `export function calculateTax(...)`; in cart.js: `import { formatPrice, calculateTax } from "./pricing.js";`.

## Summary

- ES modules give each file its own scope with explicit imports and exports; use them for new code.
- CommonJS remains in older Node.js code; know how the two interoperate.
- Manage packages with npm, semver ranges, a committed lockfile, `npm ci` and `npm audit`; add dependencies carefully.

## Key terms

- **ES module:** Standard JavaScript module with import/export.
- **CommonJS:** Node's original require-based modules.
- **Tree-shaking:** Removing unused exports when bundling.
- **Semantic versioning:** MAJOR.MINOR.PATCH version numbers.
- **Lockfile:** Records exact installed dependency versions.
