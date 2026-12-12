---
title: Measure your caches
kind: homework
submit: text
points: 20
minutes: 120
---

## Task

1. Run `lscpu` (or read `/sys/devices/system/cpu/cpu0/cache/`) and record your L1 data, L2 and L3 cache sizes and the cache line size.
2. Write a C program that walks an array of `int` with a **stride** (step) of 1, 2, 4, 8, 16, 32 and 64 elements, touching the same **number** of elements each time, and times each stride. Plot or tabulate time per access against stride. Explain the shape in terms of 64-byte cache lines.
3. Write a second experiment: sum an array repeatedly for sizes from 4 KB to 256 MB (doubling). Report the time per element for each size and point out where it jumps; relate the jumps to your cache sizes.
4. Rewrite the column-by-column traversal from lesson 5.1 using **loop tiling** (process blocks of, say, 64 × 64) and compare with the plain row and column versions.
5. Summarise your findings in a short paragraph with advice for a programmer.

Compile with `-O1` or `-O2`, repeat each measurement at least three times and report the median. Make sure the compiler can't remove your loops (use the result, for example by printing a checksum).

## What to hand in

Your code, cache sizes, tables or plots, and your explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct cache information | 2 |
| Stride experiment with sound measurement and explanation | 6 |
| Size experiment linked to cache levels | 6 |
| Tiling implemented and compared | 4 |
| Clear advice | 2 |
