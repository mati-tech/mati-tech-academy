---
title: Functions in depth
module: 2
position: 1
minutes: 30
objectives:
  - Predict the value of this in each kind of call
  - Use call, apply, bind and arrow functions appropriately
  - Write higher-order functions
skills: [js-language-core]
sources:
  - title: "MDN: this"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/this
  - title: "MDN: Arrow function expressions"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Functions/Arrow_functions
  - title: "MDN: Function.prototype.bind"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Function/bind
---

## Why this matters

Functions are values in JavaScript: you pass them around, return them and store them in objects. The keyword `this` behaves differently from most languages and causes classic bugs, such as a method that works when called directly but fails as an event handler. Mastering functions unlocks most of the language.

## Ways to define functions

```text
function area(w, h) { return w * h; }           // declaration (hoisted)
const area2 = function (w, h) { return w * h; };  // expression
const area3 = (w, h) => w * h;                    // arrow function
const shape = { area(w, h) { return w * h; } };   // method shorthand
```

Parameters: defaults `(size = 10)`, rest `(...items)`, destructuring `({ name, age })`. Functions return `undefined` without a `return`.

## How `this` is decided

For normal functions, `this` depends on **how the function is called**, not where it's defined:

| Call | `this` is |
| --- | --- |
| `obj.method()` | `obj` |
| `fn()` (plain call) | `undefined` in strict mode / modules |
| `new Fn()` | the new object |
| `fn.call(x, a, b)` / `fn.apply(x, [a, b])` | `x` |
| `fn.bind(x)` | returns a new function with `this` fixed to `x` |
| DOM event handler `el.addEventListener("click", fn)` | the element |
| **Arrow function** | inherited from the surrounding scope (never its own) |

```javascript
const timer = {
  seconds: 0,
  start() {
    const tick = () => { this.seconds++; };   // arrow: this = timer
    tick(); tick();
    return this.seconds;
  },
};
console.log(timer.start());

const start = timer.start;                    // method detached from its object
try { start(); } catch (e) { console.log(e.constructor.name + ": " + e.message); }

const bound = timer.start.bind(timer);
console.log(bound());
```

```text
2
TypeError: Cannot read properties of undefined (reading 'seconds')
4
```

Rules of thumb: use **arrow functions for callbacks** inside methods (they keep `this`), **methods or classes** for objects, and `bind` (or an arrow wrapper) when passing a method as a callback: `button.addEventListener("click", () => this.save())`.

## Higher-order functions

A **higher-order function** takes or returns a function. They let you separate *what* to do from *how* to repeat or control it.

```javascript
const compose = (...fns) => (x) => fns.reduceRight((acc, fn) => fn(acc), x);
const trim = s => s.trim(), lower = s => s.toLowerCase(), slug = s => s.replace(/\s+/g, "-");
const toSlug = compose(slug, lower, trim);
console.log(toSlug("  Hello World From JS "));

function memoize(fn) {
  const cache = new Map();
  return (n) => {
    if (!cache.has(n)) cache.set(n, fn(n));
    return cache.get(n);
  };
}
let calls = 0;
const slowSquare = memoize(n => { calls++; return n * n; });
slowSquare(9); slowSquare(9); slowSquare(4);
console.log("calls:", calls);
```

```text
hello-world-from-js
calls: 2
```

## Other details

- Functions are objects: they have `name` and `length` properties and can hold properties.
- `arguments` (old) vs rest parameters (use rest).
- **Pure functions** (same input → same output, no side effects) are easier to test and reason about.
- **IIFE** `(() => { ... })()` was used for private scope before modules; you'll see it in older code.

## Common mistakes

- **Passing `obj.method` as a callback** and losing `this`.
- **Arrow functions as object methods** that need `this` (arrows don't get their own).
- **Arrow functions as constructors** (not allowed).
- **Mutating arguments** passed in (side effects surprise callers).

## Try it

Why does this print `undefined` (or throw), and how do you fix it?

```text
class Greeter {
  constructor(name) { this.name = name; }
  greet() { return `Hi ${this.name}`; }
}
const g = new Greeter("Ada");
setTimeout(g.greet, 0);
```

Possible answer: `g.greet` is passed without its object, so when the timer calls it, `this` is undefined. Fix with `setTimeout(() => console.log(g.greet()), 0)`, `setTimeout(g.greet.bind(g), 0)`, or define `greet = () => ...` as a class field arrow function.

## Summary

- Functions are values; define them as declarations, expressions, arrows or methods.
- `this` depends on the call (method, plain, new, call/apply/bind); arrows inherit it.
- Higher-order functions such as compose, memoize and debounce separate behaviour from control.

## Key terms

- **this:** The context object of a function call.
- **Arrow function:** Short function syntax with lexical this.
- **bind:** Creates a function with a fixed this.
- **Higher-order function:** Takes or returns functions.
- **Pure function:** No side effects; output depends only on input.
