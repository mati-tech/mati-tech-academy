---
title: Sampling and the central limit theorem
module: 2
position: 3
minutes: 30
objectives:
  - Explain sampling distributions
  - Apply the central limit theorem
  - Compute standard errors
skills: [statistical-inference]
sources:
  - title: "Seeing Theory: central limit theorem"
    url: https://seeing-theory.brown.edu/probability-distributions/index.html#section3
  - title: "OpenIntro Statistics, chapter 5"
    url: https://www.openintro.org/book/os/
---

## Why this matters

You'll almost never know the true average order value or conversion rate: you estimate it from a sample. To know how trustworthy the estimate is, you need to know how much it would change from sample to sample. The **central limit theorem** gives that answer, and it's the reason confidence intervals and t-tests work.

## Sampling distributions

Imagine taking many samples of size n and computing the mean of each. Those means form the **sampling distribution of the mean**. Its spread is the **standard error (SE)**:

SE = σ ÷ √n, estimated by s ÷ √n (s is the sample SD).

For a proportion p̂ from n observations: SE = √(p̂(1 − p̂) ÷ n).

Larger samples give smaller SEs, but only with the square root: four times the data halves the error.

## The central limit theorem (CLT)

For large enough n, the sampling distribution of the mean is approximately **normal**, centred on the true mean with SD equal to the SE, **whatever the shape of the original data** (as long as the variance is finite). "Large enough" is often about 30 for moderately skewed data, more for very skewed data.

```python
import numpy as np

rng = np.random.default_rng(0)
population = rng.exponential(scale=40, size=1_000_000)          # very right-skewed (e.g. session lengths)
print(f"population: mean {population.mean():.1f}, SD {population.std():.1f}, median {np.median(population):.1f}")

for n in [5, 30, 200]:
    means = np.array([rng.choice(population, n).mean() for _ in range(5000)])
    skew = ((means - means.mean()) ** 3).mean() / means.std() ** 3
    print(f"n = {n:3}: mean of sample means {means.mean():5.1f}, SD of means {means.std():5.2f} "
          f"(theory σ/√n = {population.std() / np.sqrt(n):5.2f}), skewness {skew:.2f}")

sample = rng.choice(population, 200)
print(f"one sample of 200: mean {sample.mean():.1f}, estimated SE {sample.std(ddof=1) / np.sqrt(200):.2f}")
```

```text
population: mean 40.0, SD 40.1, median 27.7
n =   5: mean of sample means  39.8, SD of means 17.94 (theory σ/√n = 17.91), skewness 0.90
n =  30: mean of sample means  39.9, SD of means  7.34 (theory σ/√n =  7.31), skewness 0.32
n = 200: mean of sample means  40.0, SD of means  2.85 (theory σ/√n =  2.83), skewness 0.11
one sample of 200: mean 37.3, estimated SE 2.52
```

The original data is heavily skewed (skewness 2), but means of 200 values are almost symmetric, and their spread matches σ/√n. From **one** sample, s/√n gives a reasonable estimate of the SE (2.5 here versus the true 2.8).

## What the CLT doesn't do

- It's about the **mean** (and sums), not individual values: individual sessions are still skewed.
- It needs **independent** observations: clustered data (many orders per customer) has a larger real SE.
- It's slow for extremely skewed or heavy-tailed data (a few huge values); medians, transformations or the bootstrap (lesson 5.3) may work better.
- It says nothing about **bias**: a large unrepresentative sample gives a precise wrong answer.

## Common mistakes

- **Confusing SD and SE**: SD describes spread of data; SE describes uncertainty of an estimate.
- **Expecting 10× the data to give 10× the precision** (it gives √10 ≈ 3.2×).
- **Applying the CLT to individual values.**
- **Ignoring dependence** between observations.
- **Thinking a big sample fixes bias.**

## Try it

A sample of 400 orders has mean 1 050 roubles and SD 600. What's the standard error of the mean? How many orders would you need to halve it?

Possible answer: SE = 600 ÷ √400 = 30 roubles. To halve it you need four times the data: 1 600 orders.

## Summary

- Sample statistics vary; the standard error measures that variation: σ/√n for means, √(p(1 − p)/n) for proportions.
- The central limit theorem makes sample means approximately normal for large n, whatever the data's shape.
- The CLT needs independence, is about means not individual values, and doesn't fix biased samples.

## Key terms

- **Sampling distribution:** The distribution of a statistic over many samples.
- **Standard error:** The standard deviation of a sampling distribution.
- **Central limit theorem:** Sample means are approximately normal for large samples.
- **Bias:** Systematic error in an estimate.
- **Skewness:** A measure of asymmetry.
