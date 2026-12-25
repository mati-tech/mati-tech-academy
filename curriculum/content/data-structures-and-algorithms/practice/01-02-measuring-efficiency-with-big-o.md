---
title: Analyse and measure growth
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

1. Write four functions solving the same problem (for example "find all pairs of numbers in a list that sum to a target"): brute force O(n²), sort + two pointers O(n log n), hash set O(n), and one deliberately slower variant with a hidden O(n) operation inside a loop.
2. Analyse each with Big-O (time and extra memory) before running anything.
3. Measure each at n = 1,000, 2,000, 4,000, … (as far as is practical), with repeated runs; compute doubling ratios and plot time against n.
4. Compare measurements with your analysis and explain any differences (constant factors, caching, noise).

## What to hand in

A link to your code, and a text answer with your analysis, measurements, plot and explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct implementations | 3 |
| Correct Big-O analysis | 4 |
| Careful measurements | 4 |
| Insightful comparison | 4 |
