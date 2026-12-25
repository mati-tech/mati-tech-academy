---
title: Parallelise a C program with OpenMP
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Write (or take) a C program with a compute-heavy loop: Mandelbrot set rendering, an N-body force calculation (O(n²)), a matrix–vector product, or a Monte Carlo integration.

1. Write a clean serial version with a verification output (checksum or image).
2. Parallelise with OpenMP: correct sharing clauses, reductions where needed.
3. Measure strong scaling for 1, 2, 4, … up to your core count, with repetitions; plot speed-up and efficiency.
4. Try different schedules (static, dynamic, guided) and explain the differences.
5. Run ThreadSanitizer on a small input and report the result.

## What to hand in

A link to your code, and a text answer with scaling results, schedule comparison and sanitizer output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct parallelisation, verified | 5 |
| Careful scaling measurements | 4 |
| Insightful schedule comparison | 3 |
| Race checking | 3 |
