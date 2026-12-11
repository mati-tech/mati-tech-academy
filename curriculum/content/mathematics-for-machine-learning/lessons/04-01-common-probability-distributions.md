---
title: Common probability distributions
module: 4
position: 1
minutes: 30
objectives:
  - Describe the Bernoulli, binomial, uniform, normal and Poisson distributions
  - Compute probabilities with scipy.stats
  - Apply the 68–95–99.7 rule for normal data
  - Choose a suitable distribution for a situation
skills: [probability-for-ml]
sources:
  - title: "OpenStax: Introductory Statistics, Chapters 4–6"
    url: https://openstax.org/books/introductory-statistics-2e/pages/6-introduction
  - title: "SciPy documentation: scipy.stats"
    url: https://docs.scipy.org/doc/scipy/reference/stats.html
---

## Why this matters

A handful of distributions describe a surprising amount of the world, and they're built into ML: logistic regression assumes a **Bernoulli** outcome, linear regression's MSE loss corresponds to **normal** noise, count models use the **Poisson**, and neural networks start from weights drawn from **uniform** or **normal** distributions. Knowing their shapes helps you pick models and spot when data doesn't fit.

## The main distributions

| Distribution | Describes | Parameters | Mean | Variance |
| --- | --- | --- | --- | --- |
| **Bernoulli** | One yes/no trial (click or not) | p | p | p(1 − p) |
| **Binomial** | Number of successes in n independent trials | n, p | np | np(1 − p) |
| **Poisson** | Count of events in a fixed interval (calls per hour) | λ (rate) | λ | λ |
| **Uniform** | Any value in [a, b] equally likely | a, b | (a + b)/2 | (b − a)²/12 |
| **Normal (Gaussian)** | Measurements affected by many small effects (heights, errors) | μ (mean), σ (std) | μ | σ² |

The **normal distribution** is the bell curve. The **standard normal** has μ = 0 and σ = 1. Any normal variable can be standardised with z = (x − μ)/σ.

## Computing with scipy.stats

```python
from scipy import stats

# Binomial: 10 emails, each opened with probability 0.3. P(exactly 3 opened)? P(at most 2)?
print("P(X = 3):", round(stats.binom.pmf(3, n=10, p=0.3), 4))
print("P(X <= 2):", round(stats.binom.cdf(2, n=10, p=0.3), 4))

# Poisson: on average 4 support calls per hour. P(more than 6 in an hour)?
print("P(calls > 6):", round(1 - stats.poisson.cdf(6, mu=4), 4))

# Normal: heights with mean 170 cm and std 8 cm. P(height > 186)?
print("P(height > 186):", round(1 - stats.norm.cdf(186, loc=170, scale=8), 4))
```

Output:

```text
P(X = 3): 0.2668
P(X <= 2): 0.3828
P(calls > 6): 0.1107
P(height > 186): 0.0228
```

- `pmf` gives P(X = k) for discrete distributions; `pdf` gives density for continuous ones.
- `cdf(x)` is the **cumulative distribution function**: P(X ≤ x).
- `1 − cdf(x)` (or `sf(x)`) is P(X > x).

## The 68–95–99.7 rule

For a normal distribution, about 68% of values lie within 1σ of the mean, 95% within 2σ, and 99.7% within 3σ. Heights of 186 cm are 2σ above 170, so about 2.5% of people are taller (the output above gives 0.0228; "95% within 2σ" is a rounded rule).

This rule is behind simple **anomaly detection**: flag values more than 3σ from the mean. Be careful: it only works if the data really is roughly normal.

## Sampling from distributions

```python
import numpy as np

rng = np.random.default_rng(7)
clicks = rng.binomial(n=1, p=0.3, size=10)       # Bernoulli trials
weights = rng.normal(loc=0, scale=0.1, size=5)    # e.g. initial network weights
print(clicks)
print(weights.round(3))
```

Output:

```text
[0 1 1 0 0 1 0 1 1 0]
[ 0.049  0.036  0.011 -0.093 -0.003]
```

## Choosing a distribution

- Yes/no outcome → Bernoulli; number of yeses out of n → binomial.
- Counts per time or space with no fixed maximum → Poisson.
- Continuous, symmetric, many small influences → normal.
- Positive and right-skewed (incomes, response times) → often **log-normal**: the logarithm is roughly normal.

Always **plot your data** (a histogram) before assuming a distribution.

## Common mistakes

- **Assuming everything is normal.** Incomes, waiting times and counts often aren't.
- **Using pdf values as probabilities** for continuous variables: a density can be larger than 1.
- **Confusing σ and σ²** in function arguments (`scale` in SciPy is the standard deviation).
- **Off-by-one with cdf:** P(X < 3) for a discrete variable is `cdf(2)`, not `cdf(3)`.

## Try it

1. A coin is flipped 20 times. What's the probability of 15 or more heads? (Hint: `1 - stats.binom.cdf(14, 20, 0.5)`.)
2. Exam scores are normal with mean 65 and standard deviation 10. What fraction score above 80? Between 55 and 75?

Possible answers: 1. About 0.0207. 2. Above 80: about 0.0668. Between 55 and 75 (within 1σ): about 0.6827.

## Summary

- Bernoulli and binomial for yes/no outcomes; Poisson for counts; uniform for equal chances; normal for many small effects.
- `pmf`/`pdf`, `cdf` and sampling functions in SciPy and NumPy do the calculations.
- 68–95–99.7: the share of normal data within 1, 2 and 3 standard deviations.
- Check the shape of real data before choosing a distribution.

## Key terms

- **Distribution:** A description of how likely each value of a random variable is.
- **CDF:** Cumulative distribution function, P(X ≤ x).
- **Normal distribution:** The symmetric bell-shaped distribution with mean μ and standard deviation σ.
- **Poisson distribution:** A distribution for counts of events at a constant average rate.
- **z-score:** The number of standard deviations a value is from the mean.
