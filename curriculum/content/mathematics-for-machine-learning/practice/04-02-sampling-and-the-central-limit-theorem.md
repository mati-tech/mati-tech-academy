---
title: How sure is your accuracy?
kind: homework
submit: text
points: 20
minutes: 120
---

## Task

1. Simulate the central limit theorem: choose a clearly non-normal distribution (exponential, or a uniform over 1–6 like a die). For sample sizes n = 2, 10 and 50, draw 10,000 samples and compute their means. Report the mean and standard deviation of the sample means and compare with μ and σ/√n. Describe (or plot) how the shape changes with n.
2. Train two classifiers of your choice on a dataset of your choice (for example `load_breast_cancer` with logistic regression and a decision tree), using the same test set of at least 100 examples.
3. For each model, compute the test accuracy with a 95% confidence interval using the formula, and with the bootstrap (5,000 resamples).
4. Bootstrap the **difference** in accuracy between the models (resample test indices, compute both accuracies on the same resample, take the difference). Give its 95% interval. Can you say one model is better?
5. Explain your conclusion in a short paragraph that a non-technical manager would understand.

## What to hand in

Code, outputs and your explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| CLT simulation with correct comparison to σ/√n | 5 |
| Two models trained and evaluated correctly | 3 |
| Formula and bootstrap intervals for each model | 5 |
| Paired bootstrap of the difference and correct conclusion | 4 |
| Clear explanation for a non-technical reader | 3 |
