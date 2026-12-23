---
title: Confidence intervals
module: 3
position: 1
minutes: 30
objectives:
  - Construct confidence intervals for means and proportions
  - Interpret confidence intervals correctly
  - Relate interval width to sample size
skills: [statistical-inference]
sources:
  - title: "Seeing Theory: confidence intervals"
    url: https://seeing-theory.brown.edu/frequentist-inference/index.html#section2
  - title: "SciPy: scipy.stats.t"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.t.html
---

## Why this matters

"The average order is 1 050 roubles" sounds precise, but it's an estimate from a sample. A **confidence interval (CI)** says how precise: "1 050 roubles, 95% CI 991 to 1 109". It's the most useful way to report almost any estimate, because it shows both the value and the uncertainty.

## The idea

Estimate ± margin of error, where margin = critical value × standard error.

- For a **mean**: x̄ ± t* × s/√n, using the t distribution with n − 1 degrees of freedom (close to 1.96 for 95% with large n).
- For a **proportion**: p̂ ± 1.96 × √(p̂(1 − p̂)/n) for large samples; the **Wilson** interval is better for small samples or proportions near 0 or 1.

```python
import math
import numpy as np
from scipy import stats

rng = np.random.default_rng(4)
orders = rng.lognormal(mean=6.85, sigma=0.5, size=400)          # order values in roubles
m, s, n = orders.mean(), orders.std(ddof=1), len(orders)
t_crit = stats.t.ppf(0.975, df=n - 1)
print(f"mean {m:.0f}, 95% CI {m - t_crit * s / math.sqrt(n):.0f} to {m + t_crit * s / math.sqrt(n):.0f} (t* = {t_crit:.3f})")
ci = stats.t.interval(0.95, df=n - 1, loc=m, scale=stats.sem(orders))
print(f"same with scipy: {ci[0]:.0f} to {ci[1]:.0f}")

def wilson(successes, n, z=1.96):
    p = successes / n
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return centre - half, centre + half

for buyers, visitors in [(36, 1200), (3, 40)]:
    p = buyers / visitors
    lo, hi = wilson(buyers, visitors)
    print(f"conversion {buyers}/{visitors} = {p:.1%}, Wilson 95% CI {lo:.1%} to {hi:.1%}")

# What "95%" means: repeat the study many times
true_mean = np.exp(6.85 + 0.5**2 / 2)
hits = 0
for _ in range(2000):
    x = rng.lognormal(6.85, 0.5, 400)
    lo, hi = stats.t.interval(0.95, df=399, loc=x.mean(), scale=stats.sem(x))
    hits += lo <= true_mean <= hi
print(f"intervals containing the true mean: {hits / 2000:.1%}")
```

```text
mean 1088, 95% CI 1033 to 1144 (t* = 1.966)
same with scipy: 1033 to 1144
conversion 36/1200 = 3.0%, Wilson 95% CI 2.2% to 4.1%
conversion 3/40 = 7.5%, Wilson 95% CI 2.6% to 19.9%
intervals containing the true mean: 94.7%
```

## Interpreting a 95% CI

Correct: if we repeated the sampling many times, about 95% of the intervals built this way would contain the true value (the simulation shows this). Informally, it's the range of values consistent with the data.

Not correct: "there's a 95% probability the true mean is in this particular interval" (in the frequentist view the true mean is fixed; Bayesian credible intervals, lesson 6.1, do say that), or "95% of orders fall in this range" (that's a different thing: a prediction or reference range).

## Width

The interval is narrower when:

- **n is larger** (width shrinks with √n),
- the data is **less variable**,
- you accept **lower confidence** (90% is narrower than 99%).

The small sample above (3 of 40) gives a very wide interval: from about 3% to about 20%. That's an honest statement that 40 visitors can't tell you much.

## Planning sample size

To estimate a proportion within ±m with 95% confidence: n ≈ 1.96² × p(1 − p) ÷ m². For p around 0.5 and m = 0.03 (±3 points, like many opinion polls): n ≈ 1 067.

## Common mistakes

- **Reporting estimates without intervals.**
- **Normal-approximation intervals for tiny counts** (they can go below 0%).
- **Confusing a CI for the mean with the spread of individual values.**
- **Saying "95% probability the true value is in this interval"** in a frequentist analysis.
- **Ignoring that the CI only covers sampling error**, not bias or measurement problems.

## Try it

A survey of 250 students finds 160 use AI tools weekly. Compute the 95% CI for the proportion (normal approximation is fine here).

Possible answer: p̂ = 0.64; SE = √(0.64 × 0.36 / 250) ≈ 0.0304; margin = 1.96 × 0.0304 ≈ 0.060; CI ≈ 58% to 70%.

## Summary

- A CI is estimate ± critical value × SE: use t for means, Wilson for proportions (especially small samples).
- 95% describes the method: about 95% of such intervals contain the true value.
- Width depends on sample size, variability and confidence level; plan n for the precision you need.

## Key terms

- **Confidence interval:** A range of plausible values for a parameter.
- **Margin of error:** Half the width of a CI.
- **t distribution:** Used for means when the SD is estimated.
- **Degrees of freedom:** For a one-sample t interval, n − 1.
- **Wilson interval:** A reliable CI for proportions.
