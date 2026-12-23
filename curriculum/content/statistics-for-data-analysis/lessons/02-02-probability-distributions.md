---
title: Probability distributions
module: 2
position: 2
minutes: 30
objectives:
  - Use binomial, Poisson and normal distributions
  - Compute probabilities and quantiles with SciPy
  - Choose a distribution for a situation
skills: [descriptive-statistics-probability]
sources:
  - title: "SciPy: probability distributions"
    url: https://docs.scipy.org/doc/scipy/reference/stats.html#probability-distributions
  - title: "Seeing Theory: probability distributions"
    url: https://seeing-theory.brown.edu/probability-distributions/index.html
---

## Why this matters

Many real quantities follow recognisable patterns: the number of buyers among visitors, calls per hour at a support centre, measurement errors. A **probability distribution** describes those patterns, so you can answer questions such as "how many support agents do we need so that we're overloaded less than 5% of hours?"

## Discrete and continuous

- **Discrete** distributions give probabilities of exact counts: P(X = 3).
- **Continuous** distributions give probabilities of ranges via a density curve: P(40 < X < 50). P(X = exactly 45.000…) is zero.

In SciPy, each distribution has `pmf` (discrete) or `pdf` (continuous), `cdf` (P(X ≤ x)), `sf` (P(X > x)), `ppf` (quantile, the inverse of `cdf`) and `rvs` (random samples).

## Binomial: successes in n trials

n independent trials, each a success with probability p (a visitor buys, a message is delivered). Mean = np, SD = √(np(1 − p)).

## Poisson: counts of events in an interval

Events happening independently at an average rate λ per interval (orders per minute, defects per metre, errors per day). Mean = variance = λ.

## Normal: the bell curve

Defined by mean μ and SD σ. Heights, measurement errors and, crucially, **averages of many values** (next lesson) are approximately normal. A **z-score** z = (x − μ) ÷ σ says how many SDs a value is from the mean.

```python
from scipy import stats

# Binomial: 200 visitors, 3% buy
b = stats.binom(n=200, p=0.03)
print(f"binomial: expected buyers {b.mean():.1f}, P(no buyers) {b.pmf(0):.4f}, P(10 or more) {b.sf(9):.3f}")

# Poisson: support receives 12 calls per hour on average
p = stats.poisson(mu=12)
print(f"poisson: P(more than 18 calls in an hour) {p.sf(18):.3f}; capacity for 95% of hours: {int(p.ppf(0.95))} calls")

# Normal: delivery time ~ N(42, 8) minutes
n = stats.norm(loc=42, scale=8)
print(f"normal: P(delivery > 60 min) {n.sf(60):.3f}; 90% of deliveries within {n.ppf(0.9):.1f} min")
print(f"z-score of a 58-minute delivery: {(58 - 42) / 8:.1f}")

# Exponential: time between calls when calls are Poisson(12/hour)
e = stats.expon(scale=60 / 12)
print(f"exponential: P(next call within 2 minutes) {e.cdf(2):.3f}")
```

```text
binomial: expected buyers 6.0, P(no buyers) 0.0023, P(10 or more) 0.081
poisson: P(more than 18 calls in an hour) 0.037; capacity for 95% of hours: 18 calls
normal: P(delivery > 60 min) 0.012; 90% of deliveries within 52.3 min
z-score of a 58-minute delivery: 2.0
exponential: P(next call within 2 minutes) 0.330
```

## Choosing a distribution

| Situation | Distribution |
|---|---|
| Number of successes in a fixed number of yes/no trials | Binomial |
| Count of events in a time or space interval at a steady rate | Poisson |
| Time between such events | Exponential |
| Sums or averages of many independent effects; measurement error | Normal |
| Positive, right-skewed quantities (incomes, response times) | Log-normal |
| Equally likely values in a range | Uniform |

Real data rarely follows a distribution exactly. Check with a histogram or a Q–Q plot (`scipy.stats.probplot`), and remember the assumptions: Poisson counts assume a constant rate and independent events, which breaks during promotions or outages.

## Common mistakes

- **Assuming normality** for skewed data such as response times.
- **Using Poisson** when the rate varies a lot (overdispersion: variance much larger than the mean).
- **Confusing `pmf` and `cdf`**, or `cdf` and `sf`.
- **Forgetting independence**: binomial trials must be independent.
- **Asking for P(X = x) for a continuous variable.**

## Try it

A website gets on average 3 sign-ups per hour. What's the probability of an hour with no sign-ups, and of more than 6? Use SciPy.

Possible answer: `stats.poisson(3).pmf(0)` ≈ 0.050 and `stats.poisson(3).sf(6)` ≈ 0.034. So about one hour in 20 has no sign-ups, which is normal variation, not necessarily a broken form.

## Summary

- Distributions describe patterns of variation: binomial (successes in trials), Poisson (counts at a rate), exponential (waiting times), normal (averages and errors), log-normal (skewed positives).
- SciPy's `pmf/pdf`, `cdf`, `sf`, `ppf` and `rvs` answer probability and capacity questions.
- Check that the data fit and the assumptions hold before relying on a distribution.

## Key terms

- **Probability distribution:** A description of the probabilities of a variable's values.
- **Binomial distribution:** Number of successes in n independent trials.
- **Poisson distribution:** Number of events in an interval at a constant rate.
- **Normal distribution:** The symmetric bell-shaped distribution.
- **z-score:** Distance from the mean in standard deviations.
- **Quantile:** The value below which a given probability lies.
