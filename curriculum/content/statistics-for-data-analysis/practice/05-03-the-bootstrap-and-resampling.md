---
title: Uncertainty without formulas
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

Using a skewed numeric variable (response times, incomes, order values) split into two groups:

1. Bootstrap 95% CIs (with a fixed seed) for each group's median and 90th percentile.
2. Bootstrap a CI for the difference in medians, and run a permutation test on it.
3. Compare with Welch's t-test on the means and explain any differences in conclusions.
4. If the data has a natural cluster (users, stores, days), repeat the bootstrap resampling clusters and compare the CI widths.

## What to hand in

A link to your notebook and a text answer with results and interpretation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct bootstrap CIs | 5 |
| Permutation test | 3 |
| Comparison with formula-based test | 3 |
| Cluster bootstrap and discussion | 4 |
