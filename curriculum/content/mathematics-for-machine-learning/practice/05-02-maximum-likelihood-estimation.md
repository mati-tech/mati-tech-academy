---
title: Maximum likelihood in practice
kind: homework
submit: text
points: 15
minutes: 90
---

## Task

1. Generate 200 values from a Poisson distribution with λ = 3.5 (fixed seed). Write the log-likelihood of λ for this data, find the MLE by a grid search, and show with calculus that the MLE is the sample mean.
2. Generate 100 values from a normal distribution with mean 10 and standard deviation 2. Find the MLE of the mean **and** the standard deviation by grid search (or by minimising the negative log-likelihood with `scipy.optimize.minimize`). Compare with `np.mean` and `np.std` (which `ddof` matches the MLE?).
3. Show, in a short derivation, that minimising the negative log-likelihood of a Bernoulli model is the same as minimising binary cross-entropy.
4. Take a coin that landed heads 4 times in 4 flips. Give the MLE, then an estimate with "add-one" smoothing ((heads + 1) / (flips + 2)). Which would you trust more for predicting the next flip, and why?

## What to hand in

Code, outputs, derivations and answers.

## How it's graded

| Criterion | Points |
| --- | --- |
| Poisson log-likelihood, grid search and calculus result | 4 |
| Normal MLE for mean and standard deviation, with the ddof comparison | 4 |
| Correct Bernoulli → cross-entropy derivation | 4 |
| Sensible smoothing answer | 3 |
