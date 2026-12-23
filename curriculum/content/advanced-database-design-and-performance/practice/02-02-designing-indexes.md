---
title: Index a realistic workload
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Generate a dataset of at least 5 million rows in two or three related tables (for example orders, customers and order items) with realistic distributions.

1. Write six queries the application would run (lookups, ranges, sorts, top-N, a text search, a "stuck items" query on a small subset).
2. Measure each with `EXPLAIN (ANALYZE, BUFFERS)` before any extra indexes.
3. Design a minimal set of indexes (composite, covering, partial, expression, GIN as appropriate) to make all six fast; build them with `CONCURRENTLY`.
4. Measure again, and report index sizes and the effect on insert speed for 100 000 new rows.
5. Explain which index serves which queries and why the column order is right.

## What to hand in

A link to the scripts and a text answer with before-and-after plans, timings, sizes and explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Realistic data and queries | 3 |
| Before measurements | 3 |
| Well-designed minimal index set | 7 |
| After measurements including write cost | 4 |
| Clear explanations | 3 |
