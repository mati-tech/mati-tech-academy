---
title: Cache experiments
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Measure memory access time versus working-set size: sum an array of increasing size (from 4 KB to 1 GB) many times and plot nanoseconds per element; identify the L1, L2, L3 and main-memory plateaus on your machine.
2. Compare row-wise and column-wise traversal of a 2-D array in C (and in NumPy) for several sizes.
3. Implement naive and blocked matrix multiplication in C for n = 1024; try three block sizes; compare with a BLAS call (OpenBLAS or NumPy).
4. Demonstrate false sharing with per-thread counters and fix it.

## What to hand in

A link to your code, and a text answer with plots, timings and explanations tied to cache sizes.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working-set experiment with correct interpretation | 4 |
| Traversal comparison | 3 |
| Blocked versus naive versus BLAS | 5 |
| False sharing demonstration and fix | 3 |
