---
title: Experiments and A/B tests
module: 4
position: 3
minutes: 40
objectives:
  - Design A/B tests with enough power
  - Interpret results correctly
  - Avoid common experimentation traps
skills: [product-metrics-experimentation]
sources:
  - title: "Kohavi, Tang, Xu: Trustworthy Online Controlled Experiments"
    url: https://experimentguide.com/
  - title: "Evan Miller: How not to run an A/B test"
    url: https://www.evanmiller.org/how-not-to-run-an-ab-test.html
  - title: "SciPy: statistical functions (scipy.stats)"
    url: https://docs.scipy.org/doc/scipy/reference/stats.html
---

## Why this matters

Even good ideas often fail to move metrics: large companies running thousands of experiments (Microsoft, Booking.com, Google) report that only a minority of changes improve the metric they target. Without controlled experiments, you can't tell whether a change helped or whether something else (seasonality, a marketing campaign, a bug) moved the numbers. A/B tests are the most reliable way to know, if they're designed and read correctly.

## The basics

Randomly split users into **control** (A, current experience) and **treatment** (B, the change), measure a pre-chosen **primary metric**, and compare. Randomisation makes the groups alike in everything except the change.

Before starting, decide: the hypothesis ("showing fees per option will increase payment setup completion"), the primary metric and guardrails, the **minimum detectable effect** (the smallest improvement worth detecting), and the **sample size** needed.

## Sample size and power

```python
from statistics import NormalDist
import math

def sample_size_per_group(baseline, mde_abs, alpha=0.05, power=0.8):
    """Two-sided test of two proportions (normal approximation)."""
    z_a, z_b = NormalDist().inv_cdf(1 - alpha / 2), NormalDist().inv_cdf(power)
    p1, p2 = baseline, baseline + mde_abs
    p_bar = (p1 + p2) / 2
    num = (z_a * math.sqrt(2 * p_bar * (1 - p_bar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(num / mde_abs ** 2)

baseline = 0.40                       # 40% of shops complete payment setup today
for mde in [0.10, 0.05, 0.02, 0.01]:
    n = sample_size_per_group(baseline, mde)
    print(f"detect +{mde:.0%} points ({baseline:.0%} -> {baseline + mde:.0%}): {n:7,} shops per group, ~{2 * n / 1500:5.1f} weeks at 1,500 new shops/week")
```

```text
detect +10% points (40% -> 50%):     388 shops per group, ~  0.5 weeks at 1,500 new shops/week
detect +5% points (40% -> 45%):   1,534 shops per group, ~  2.0 weeks at 1,500 new shops/week
detect +2% points (40% -> 42%):   9,493 shops per group, ~ 12.7 weeks at 1,500 new shops/week
detect +1% points (40% -> 41%):  37,827 shops per group, ~ 50.4 weeks at 1,500 new shops/week
```

Small effects need large samples. If you can't get the sample, test bigger changes, use a more sensitive metric earlier in the funnel, or use other evidence (qualitative tests) instead.

## Reading the result

```python
from scipy import stats

# results after the planned 3 weeks
a_n, a_conv = 2250, 905     # control: 40.2%
b_n, b_conv = 2250, 1012    # treatment: 45.0%
table = [[a_conv, a_n - a_conv], [b_conv, b_n - b_conv]]
chi2, p, dof, _ = stats.chi2_contingency(table, correction=False)
pa, pb = a_conv / a_n, b_conv / b_n
se = (pa * (1 - pa) / a_n + pb * (1 - pb) / b_n) ** 0.5
lo, hi = (pb - pa) - 1.96 * se, (pb - pa) + 1.96 * se
print(f"control {pa:.1%}, treatment {pb:.1%}, difference {pb - pa:+.1%} (95% CI {lo:+.1%} to {hi:+.1%}), p = {p:.4f}")

# sample ratio mismatch check: did users split 50/50 as designed?
srm = stats.chisquare([a_n, b_n])
print(f"sample ratio check p = {srm.pvalue:.2f} (a very small p would indicate a broken split)")
```

```text
control 40.2%, treatment 45.0%, difference +4.8% (95% CI +1.9% to +7.6%), p = 0.0013
sample ratio check p = 1.00 (a very small p would indicate a broken split)
```

The treatment increased completion by about 5 percentage points, with a confidence interval comfortably above zero; check guardrails (support contacts, refund rates) before rolling out. Report the **effect size with its interval**, not just "significant".

## Common traps

- **Peeking**: checking results daily and stopping as soon as p < 0.05 inflates false positives dramatically; decide the duration in advance (or use sequential testing methods designed for it).
- **Too many metrics**: with 20 metrics, one will look significant by chance; pick one primary metric.
- **Sample ratio mismatch**: if the split isn't what you designed, something's broken (bots, redirects, logging); don't trust the result.
- **Novelty effects**: users click a new thing because it's new; run long enough (at least one or two full weekly cycles).
- **Network effects**: in marketplaces or social products, treatment users affect control users; randomise by market or cluster.
- **Ignoring practical significance**: a statistically significant 0.1% change may not be worth the complexity.

## Common mistakes

- **No hypothesis or primary metric** before starting.
- **Underpowered tests** declared "no effect".
- **Stopping early** on a good-looking day.
- **Segment fishing** after the fact ("it worked for Android users in Kazan").
- **Shipping without checking guardrails.**

## Try it

Your test of a new checkout design shows +1.5% conversion with p = 0.04 after you checked results every day and stopped on day 6 of a planned 21. What do you do?

Possible answer: don't trust it yet: stopping early after daily peeking inflates false positives, six days doesn't cover weekly cycles, and novelty may inflate the effect. Continue to the planned duration (or restart with the planned sample size), check sample ratio and guardrails, and then decide on the full result. In future, fix the duration in advance or use a sequential testing method.

## Summary

- A/B tests randomise users into control and treatment and compare a pre-chosen primary metric; define hypothesis, metric, minimum detectable effect and sample size in advance.
- Read results as effect sizes with confidence intervals, check sample ratio and guardrails.
- Avoid peeking, metric fishing, novelty and network effects, and confusing statistical with practical significance.

## Key terms

- **A/B test:** A randomised controlled experiment comparing two versions.
- **Primary metric:** The metric the experiment is designed to move.
- **Minimum detectable effect:** The smallest effect the test is sized to detect.
- **Statistical power:** Probability of detecting a real effect of a given size.
- **Peeking:** Repeatedly checking and stopping early.
- **Sample ratio mismatch:** Group sizes differing from the design.
