---
title: Numerical error detective
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Investigate floating-point error in three computations, in a notebook or script.

1. Sum the series 1/k² for k = 1…10⁷ forwards, backwards, with `math.fsum` and with `np.sum`, in float64 and float32; compare with π²/6 and explain the differences.
2. Compute the sample variance of data with a large offset (for example values around 10⁹ with spread 1) using the naive formula E[x²] − E[x]², the two-pass formula and `np.var`; show when the naive one fails.
3. Evaluate f(x) = (1 − cos x)/x² for x from 10⁻¹ to 10⁻⁹; explain the failure and fix it with a stable rewrite (for example using sin²(x/2)).
4. For each case, state the source of error (rounding accumulation, cancellation, precision) and the fix.

## What to hand in

A notebook or repository link and a text summary with tables of results and explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Summation experiments explained | 4 |
| Variance cancellation shown and fixed | 4 |
| Stable rewrite of f(x) | 4 |
| Clear error diagnosis | 3 |
