---
title: A/B testing
module: 5
position: 2
minutes: 30
objectives:
  - Design an A/B test with a sample size
  - Analyse conversion experiments
  - Avoid peeking and other A/B mistakes
skills: [statistical-inference]
sources:
  - title: "Kohavi, Tang and Xu: Trustworthy Online Controlled Experiments"
    url: https://experimentguide.com/
  - title: "Evan Miller: How not to run an A/B test"
    url: https://www.evanmiller.org/how-not-to-run-an-ab-test.html
---

## Why this matters

A/B tests are how product teams decide what to ship: a new checkout button, a price, a recommendation algorithm. They're randomised experiments, so they can show **causation**. But many A/B tests are run badly, and the result is confident decisions based on noise.

## Designing the test

1. **Hypothesis and primary metric**: "The one-page checkout increases conversion (orders ÷ visitors)." Choose **one** primary metric in advance, plus **guardrail** metrics that must not get worse (revenue per visitor, page load time, refunds).
2. **Randomisation unit**: usually the user (not the page view), so each user sees one version consistently.
3. **Minimum detectable effect (MDE)**: the smallest improvement worth detecting, for example from 4.0% to 4.4% (a 10% relative lift).
4. **Sample size** for chosen power (80%) and α (0.05), computed **before** starting.
5. **Duration**: at least one or two full weekly cycles, even if the sample is reached sooner, because behaviour differs by day.

```python
import math
import numpy as np
from scipy import stats

def n_per_group(p1, p2, alpha=0.05, power=0.8):
    z_a, z_b = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    p_bar = (p1 + p2) / 2
    num = (z_a * math.sqrt(2 * p_bar * (1 - p_bar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(num / (p2 - p1) ** 2)

print(f"4.0% -> 4.4%: {n_per_group(0.040, 0.044):,} users per group")
print(f"4.0% -> 5.0%: {n_per_group(0.040, 0.050):,} users per group")

# Analysis after the planned sample
rng = np.random.default_rng(21)
n = 40_000
conv_a = rng.binomial(n, 0.040)
conv_b = rng.binomial(n, 0.044)
pa, pb = conv_a / n, conv_b / n
pooled = (conv_a + conv_b) / (2 * n)
z = (pb - pa) / math.sqrt(pooled * (1 - pooled) * 2 / n)
p_value = 2 * stats.norm.sf(abs(z))
se = math.sqrt(pa * (1 - pa) / n + pb * (1 - pb) / n)
print(f"A {pa:.2%}, B {pb:.2%}, lift {(pb - pa) / pa:+.1%}, diff 95% CI {pb - pa - 1.96 * se:+.2%} to {pb - pa + 1.96 * se:+.2%}, p = {p_value:.4f}")
print(f"sample ratio check: {stats.chisquare([n, n]).pvalue:.2f} (a low p would signal a broken split)")

# Why peeking is dangerous: no real difference, but we check every 1000 users and stop at p < 0.05
false_wins = 0
for _ in range(1000):
    a = rng.random(20_000) < 0.04
    b = rng.random(20_000) < 0.04
    for k in range(1000, 20_001, 1000):
        ca, cb = a[:k].sum(), b[:k].sum()
        pool = (ca + cb) / (2 * k)
        if pool > 0 and 2 * stats.norm.sf(abs((cb - ca) / k / math.sqrt(pool * (1 - pool) * 2 / k))) < 0.05:
            false_wins += 1
            break
print(f"A/A tests declared 'significant' when peeking 20 times: {false_wins / 1000:.0%} (should be 5%)")
```

```text
4.0% -> 4.4%: 39,475 users per group
4.0% -> 5.0%: 6,745 users per group
A 4.18%, B 4.37%, lift +4.7%, diff 95% CI -0.09% to +0.48%, p = 0.1728
sample ratio check: 1.00 (a low p would signal a broken split)
A/A tests declared 'significant' when peeking 20 times: 25% (should be 5%)
```

Detecting a 10% relative lift on a 4% conversion needs about 40 000 users per group; a 25% lift needs about 6 700. Small sites often can't detect small effects, which is useful to know before investing in a test.

The simulated analysis is instructive too: the true lift was 10%, but this run measured 4.7% with a CI that includes zero (p = 0.17). With 80% power, about one in five well-designed tests misses a real effect of the planned size; the CI honestly shows that the effect could be anywhere from slightly negative to about +0.5 points.

## Peeking and stopping rules

Checking results daily and stopping as soon as p < 0.05 inflates false positives dramatically: in the simulation, about a quarter of tests with **no real difference** are declared winners. Fix the sample size and analyse once, or use methods designed for continuous monitoring (sequential tests, always-valid p-values, or Bayesian approaches with sensible decision rules).

## Other common problems

- **Sample ratio mismatch (SRM)**: if a 50/50 split produces 50 600 vs 49 400 users, something is broken (bots, redirects, tracking). Check with a chi-squared test before trusting results.
- **Multiple metrics and segments**: testing 20 metrics or slicing by 15 segments will find "wins" by chance. Pre-register the primary metric; treat segment findings as hypotheses.
- **Novelty and primacy effects**: users react to change itself; run long enough to see stable behaviour.
- **Interference**: users influencing each other (marketplaces, social features) breaks independence; randomise by cluster or region.
- **Winner's curse**: the measured lift of a "winning" test tends to overestimate the true lift.

## Common mistakes

- **No sample size calculation.**
- **Stopping early** on a significant result.
- **Changing the primary metric** after seeing data.
- **Ignoring guardrails** (conversion up, revenue down).
- **Randomising page views instead of users.**

## Try it

Your shop's conversion is 2%. You'd like to detect an improvement to 2.2% with 80% power at α = 0.05, and you get 5 000 visitors per day. How long would the test take? What would you do?

Possible answer: `n_per_group(0.02, 0.022)` ≈ 81 000 per group, so about 162 000 visitors, roughly 33 days. That's long; options are to test bolder changes with bigger expected effects, use a more sensitive metric, accept lower power, or decide without an A/B test for low-risk changes.

## Summary

- Design A/B tests with one primary metric, guardrails, user-level randomisation, an MDE and a precomputed sample size, run over full weeks.
- Analyse once at the planned size, with the difference, its CI and the p-value, after an SRM check.
- Avoid peeking, metric and segment fishing, novelty effects, interference and the winner's curse.

## Key terms

- **A/B test:** A randomised experiment comparing two versions.
- **Minimum detectable effect:** The smallest effect a test is designed to detect.
- **Guardrail metric:** A metric that must not get worse.
- **Peeking:** Checking results repeatedly and stopping early.
- **Sample ratio mismatch:** An unexpected imbalance in group sizes.
- **A/A test:** A test with no difference between groups, used to check the system.
