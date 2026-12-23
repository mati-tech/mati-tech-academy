---
title: Monte Carlo with error bars
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

Choose one problem (or propose your own): the probability that a random chord of a circle is longer than its radius, the expected time to finish a project with uncertain task durations, or the fraction of particles passing through a shield with random scattering.

1. Write a vectorised Monte Carlo simulation using a seeded `Generator` passed into your functions.
2. Report the estimate with its standard error for N = 10³, 10⁴, 10⁵, 10⁶ and show the 1/√N behaviour.
3. Check reproducibility (same seed, same result) and independence (spawned streams for several runs).
4. Implement one variance-reduction technique (antithetic variates, stratification, importance sampling or a Sobol sequence) and measure the improvement in standard error for the same N.

## What to hand in

A repository link and a text answer with results tables and a short discussion.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct, vectorised simulation | 4 |
| Error bars and convergence | 4 |
| Reproducibility and independent streams | 3 |
| Variance reduction measured | 4 |
