---
title: Predict, explain and refactor
kind: homework
submit: text
points: 15
minutes: 75
---

## Task

1. For each snippet, write your predicted output, then run it in Node.js and explain any difference:
   - `console.log([] == false, null == 0, "10" < "9", 10 < "9")`
   - a `for (var i...)` loop pushing closures, and the same with `let`
   - `console.log(typeof x); var x = 1;` and the same with `let`
   - `const o = { n: 1, f() { return () => this.n; } }; console.log(o.f()());`
2. Write `makeRateLimiter(limit, windowMs)` returning a function `allow()` that returns `true` at most `limit` times per window, using a closure (no globals).
3. Refactor a short script you wrote earlier (or one provided by a friend) to remove `var`, `==` and accidental globals, and describe each change.

## What to hand in

A text answer with predictions, actual outputs and explanations, your rate limiter code with example calls, and the refactoring notes.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct explanations of each snippet | 6 |
| Working closure-based rate limiter | 5 |
| Meaningful refactoring with reasons | 4 |
