---
title: Scope, closures and hoisting
module: 1
position: 3
minutes: 30
objectives:
  - Explain lexical scope and block scope
  - Use closures to keep private state
  - Avoid hoisting and temporal dead zone surprises
skills: [js-language-core]
sources:
  - title: "MDN: Closures"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Closures
  - title: "MDN: let (temporal dead zone)"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/let
  - title: "MDN: Hoisting"
    url: https://developer.mozilla.org/en-US/docs/Glossary/Hoisting
---

## Why this matters

Closures are everywhere in JavaScript: event handlers, callbacks, React hooks, module patterns, debounce functions. Understanding how functions remember the variables around them explains many "why is this value wrong?" bugs and lets you write cleaner code.

## Scope

**Scope** decides where a variable is visible. JavaScript uses **lexical** scope: what matters is where code is *written*, not where it's called from.

- **Global/module scope:** top level of a file (in ES modules, top-level variables are private to the module).
- **Function scope:** variables declared inside a function.
- **Block scope:** `let` and `const` inside `{ }` (if, for, while blocks). `var` ignores blocks and is function-scoped.

Lookup walks outward: the current scope, then the enclosing one, up to the global scope; if not found, `ReferenceError`.

## Closures

A **closure** is a function together with the variables from the scope where it was created. The function keeps access to them even after the outer function has returned.

```javascript
function makeCounter(start = 0) {
  let count = start;                 // private: nothing outside can change it directly
  return {
    increment: () => ++count,
    reset: () => { count = start; },
    get value() { return count; },
  };
}
const a = makeCounter(), b = makeCounter(10);
a.increment(); a.increment(); b.increment();
console.log(a.value, b.value);       // each closure has its own count
```

```text
2 11
```

Practical uses: private state, function factories, memoisation, partial application, callbacks that remember context.

```javascript
function debounce(fn, ms) {
  let timer;                         // remembered between calls
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}
const save = debounce((text) => console.log("saved:", text), 50);
save("H"); save("He"); save("Hello");   // only the last call runs
```

```text
saved: Hello
```

## The classic loop bug

```javascript
const withVar = [], withLet = [];
for (var i = 0; i < 3; i++) withVar.push(() => i);
for (let j = 0; j < 3; j++) withLet.push(() => j);
console.log(withVar.map(f => f()), withLet.map(f => f()));
```

```text
[ 3, 3, 3 ] [ 0, 1, 2 ]
```

`var i` is one variable shared by all three closures (3 at the end); `let j` creates a new binding for every iteration.

## Hoisting and the temporal dead zone

Declarations are processed before code runs ("hoisted"):

- `function` declarations are hoisted completely: you can call them before the line they're defined on.
- `var` is hoisted and initialised to `undefined`: reading it early gives `undefined`, not an error.
- `let`, `const` and `class` are hoisted but **not initialised**: using them before the declaration throws `ReferenceError` (the **temporal dead zone**).

```javascript
console.log(typeof hoisted, early);
function hoisted() {}
var early = 1;
try { console.log(late); } catch (e) { console.log(e.name + ": " + e.message); }
let late = 2;
```

```text
function undefined
ReferenceError: Cannot access 'late' before initialization
```

## Guidelines

- Use `const` by default, `let` when you reassign, never `var`.
- Keep scopes small; declare variables close to where they're used.
- Be aware that closures keep variables alive: a closure capturing a huge array keeps it in memory (lesson 6.2).

## Common mistakes

- **`var` in loops with callbacks.**
- **Accidental globals** in sloppy mode.
- **Shadowing** an outer variable with the same name and changing the wrong one.
- **Expecting a closure to capture a value**: it captures the *variable*, which can change later.

## Try it

Write `once(fn)` returning a function that calls `fn` only the first time and returns the same result on later calls.

Possible answer:

```javascript
function once(fn) {
  let called = false, result;
  return (...args) => {
    if (!called) { called = true; result = fn(...args); }
    return result;
  };
}
const init = once(() => { console.log("initialising"); return 42; });
console.log(init(), init());
```

```text
initialising
42 42
```

## Summary

- Lexical scope: functions see variables where they're written; `let`/`const` are block-scoped.
- Closures keep access to outer variables, enabling private state, factories and debouncing.
- Hoisting: functions fully, `var` as undefined, `let`/`const`/`class` in a temporal dead zone; use `const`/`let`.

## Key terms

- **Lexical scope:** Visibility determined by where code is written.
- **Closure:** A function plus the variables it captured.
- **Hoisting:** Processing declarations before execution.
- **Temporal dead zone:** Period before a let/const declaration when access throws.
- **Debounce:** Delaying a function until calls stop for a period.
