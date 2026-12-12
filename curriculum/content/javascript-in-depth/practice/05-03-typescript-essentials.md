---
title: Convert a project to TypeScript
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Take a JavaScript project of at least 200 lines (one of your earlier practice tasks is ideal).

1. Add TypeScript with `strict: true` and convert the files.
2. Model the main data with interfaces and at least one discriminated union, and use narrowing instead of type assertions.
3. Write at least one generic helper function used in two places.
4. Validate external input (JSON, API responses or arguments) at the boundary with Zod or a hand-written type guard.
5. Run `tsc --noEmit` with zero errors and no `any`; list three bugs or unclear spots TypeScript revealed.

## What to hand in

A link to the converted repository and a text answer listing the bugs found and the decisions you made.

## How it's graded

| Criterion | Points |
| --- | --- |
| Strict mode with zero errors and no any | 5 |
| Good data modelling with unions and narrowing | 6 |
| Useful generic helper | 3 |
| Boundary validation | 3 |
| Reflection on bugs found | 3 |
