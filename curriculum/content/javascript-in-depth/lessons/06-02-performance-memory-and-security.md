---
title: Performance, memory and security
module: 6
position: 2
minutes: 30
objectives:
  - Profile CPU and memory with developer tools
  - Find and fix memory leaks
  - Prevent XSS, prototype pollution and supply-chain risks
skills: [js-professional-practice]
sources:
  - title: "Chrome DevTools: Analyze runtime performance"
    url: https://developer.chrome.com/docs/devtools/performance
  - title: "OWASP: Cross Site Scripting Prevention Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html
  - title: "OWASP: Prototype Pollution Prevention Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Prototype_Pollution_Prevention_Cheat_Sheet.html
---

## Why this matters

Slow pages lose users; memory leaks crash long-running tabs and servers; and JavaScript's reach (every browser, many servers, a huge npm ecosystem) makes it a favourite target for attackers. Professionals measure before optimising and know the language-specific security traps.

## Measure first

- **Browser:** DevTools **Performance** panel records CPU work, layout and paint; look for long tasks (over 50 ms) that block input. **Lighthouse** and **Core Web Vitals** (LCP, INP, CLS) summarise user experience.
- **Node.js:** `node --cpu-prof` or `--inspect` with Chrome DevTools; **clinic.js**; `performance.now()` and `console.time` for quick measurements.

```javascript
const ids = Array.from({ length: 20_000 }, (_, i) => i);
const lookups = Array.from({ length: 20_000 }, (_, i) => i * 3);

let t = performance.now();
let hits = lookups.filter(x => ids.includes(x)).length;        // O(n²)
const arrayMs = performance.now() - t;

t = performance.now();
const idSet = new Set(ids);
hits = lookups.filter(x => idSet.has(x)).length;               // O(n)
const setMs = performance.now() - t;

console.log(`hits: ${hits}; array.includes is ${Math.round(arrayMs / setMs)}x slower than Set.has`);
```

```text
hits: 6667; array.includes is 109x slower than Set.has
```

The biggest wins usually come from **algorithms and data structures**, fewer network requests, smaller bundles (code splitting, dynamic `import()`), caching and not blocking the main thread, rather than micro-optimisations.

## Memory leaks

JavaScript frees memory automatically when nothing **references** an object any more. Leaks happen when references stay by mistake:

| Leak | Fix |
| --- | --- |
| Event listeners on removed elements or long-lived objects | `removeEventListener`, `{ signal }` + abort, `{ once: true }` |
| `setInterval` never cleared | `clearInterval` on cleanup |
| Ever-growing caches/Maps | Size limits (LRU), `WeakMap` for per-object data |
| Closures capturing large data | Capture only what's needed |
| Detached DOM nodes still referenced in arrays | Clear references |
| Global variables | Modules and local scope |

Find them with DevTools **Memory** panel: take heap snapshots before and after repeating an action and compare what grew; in Node.js watch `process.memoryUsage()` and use `--inspect` snapshots.

## Security traps

**Cross-site scripting (XSS):** inserting untrusted text as HTML lets attackers run scripts in your users' sessions.

```text
el.innerHTML = `<p>${comment}</p>`;        // dangerous with user input
el.textContent = comment;                   // safe: treated as text
```

Use `textContent`, framework escaping (React escapes by default; beware `dangerouslySetInnerHTML`, `v-html`), sanitise unavoidable HTML with **DOMPurify**, and set a **Content Security Policy**. Never `eval` or `new Function` with user data.

**Prototype pollution:** merging untrusted JSON into objects can set `__proto__` properties that affect *every* object:

```javascript
function naiveMerge(target, source) {
  for (const key in source) {
    if (typeof source[key] === "object" && source[key] !== null) naiveMerge(target[key] ??= {}, source[key]);
    else target[key] = source[key];
  }
  return target;
}
naiveMerge({}, JSON.parse('{"__proto__": {"isAdmin": true}}'));
console.log("every object is now admin:", ({}).isAdmin);
delete Object.prototype.isAdmin;

function safeMerge(target, source) {
  for (const key of Object.keys(source)) {
    if (key === "__proto__" || key === "constructor" || key === "prototype") continue;
    const v = source[key];
    target[key] = (typeof v === "object" && v !== null) ? safeMerge(Object.create(null), v) : v;
  }
  return target;
}
safeMerge({}, JSON.parse('{"__proto__": {"isAdmin": true}}'));
console.log("after safe merge:", ({}).isAdmin);
```

```text
every object is now admin: true
after safe merge: undefined
```

Defences: validate input with schemas, skip dangerous keys, use `Map` or `Object.create(null)` for dictionaries, keep libraries (lodash etc.) updated, `Object.freeze(Object.prototype)` in some apps.

**Other essentials:**

- **Supply chain:** commit lockfiles, `npm audit`, review new dependencies, enable 2FA on npm accounts, use `npm ci`, consider `--ignore-scripts` for untrusted installs; typosquatted and hijacked packages are common.
- **Secrets never in front-end code**: anything shipped to the browser is public.
- **Server-side:** parameterised database queries, validate all input, avoid `child_process.exec` with user input, set security headers (helmet), rate limits, and keep Node.js updated.
- **ReDoS:** badly written regular expressions can take exponential time on crafted input; keep regexes simple or use safe-regex checks.

## Common mistakes

- **Optimising without measuring.**
- **`innerHTML` with user data.**
- **API keys in browser bundles.**
- **Ignoring old dependencies with known vulnerabilities.**

## Try it

A single-page app gets slower and uses more memory each time users open and close a chart panel. What do you suspect and how do you confirm?

Possible answer: The panel adds listeners (resize, scroll), intervals or chart instances that aren't removed when it closes, and references keep detached DOM nodes alive. Confirm by taking heap snapshots before and after opening/closing it several times and comparing (look for detached elements and growing listener counts); fix by cleaning up in the close handler (removeEventListener/abort signal, clearInterval, chart.destroy()).

## Summary

- Measure with DevTools, Lighthouse and profilers; fix algorithms, network and main-thread blocking first.
- Leaks come from lingering references: listeners, intervals, caches, closures, detached nodes.
- Prevent XSS (textContent, sanitising, CSP), prototype pollution (safe merges, Map, validation), and supply-chain and secret leaks.

## Key terms

- **Long task:** Main-thread work over 50 ms that delays input.
- **Heap snapshot:** A record of objects in memory.
- **XSS:** Injecting scripts into pages viewed by others.
- **Prototype pollution:** Modifying Object.prototype through untrusted keys.
- **Supply-chain attack:** Compromise through dependencies.
