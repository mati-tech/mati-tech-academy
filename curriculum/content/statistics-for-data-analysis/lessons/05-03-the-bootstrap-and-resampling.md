---
title: The bootstrap and resampling
module: 5
position: 3
minutes: 30
objectives:
  - Estimate uncertainty with the bootstrap
  - Run permutation tests
  - Know when resampling helps
skills: [statistical-inference]
sources:
  - title: "SciPy: scipy.stats.bootstrap"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html
  - title: "SciPy: scipy.stats.permutation_test"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html
---

## Why this matters

Formulas for standard errors exist for means and proportions, but what about the median delivery time, the 95th-percentile response time, or the ratio of revenue to visitors? **Resampling** methods use computing power instead of formulas: they work for almost any statistic and make fewer assumptions.

## The bootstrap

Idea: treat your sample as a stand-in for the population. Draw many **resamples** of the same size **with replacement** from the data, compute the statistic for each, and use the spread of those values as the uncertainty.

- **Bootstrap SE**: the SD of the resampled statistics.
- **Percentile CI**: the 2.5th and 97.5th percentiles of the resampled statistics (the BCa method, SciPy's default, corrects for bias and skew).

## Permutation tests

To test whether two groups differ, shuffle the group labels many times. If the labels don't matter (H₀), the observed difference should look typical among the shuffled differences. The p-value is the share of shuffles with a difference at least as extreme as the observed one.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(31)
old = rng.lognormal(5.0, 0.6, 40)          # page load times (ms), skewed
new = rng.lognormal(4.8, 0.6, 40)

med_diff = np.median(old) - np.median(new)
boot = [np.median(rng.choice(old, 40)) - np.median(rng.choice(new, 40)) for _ in range(10_000)]
lo, hi = np.percentile(boot, [2.5, 97.5])
print(f"median old {np.median(old):.0f} ms, new {np.median(new):.0f} ms; difference {med_diff:.0f} ms, bootstrap 95% CI [{lo:.0f}, {hi:.0f}]")

res = stats.bootstrap((old,), lambda x, axis: np.percentile(x, 95, axis=axis), n_resamples=5000, random_state=1)
print(f"95th percentile of old load times: {np.percentile(old, 95):.0f} ms, BCa 95% CI [{res.confidence_interval.low:.0f}, {res.confidence_interval.high:.0f}]")

def median_diff(x, y, axis): return np.median(x, axis=axis) - np.median(y, axis=axis)
perm = stats.permutation_test((old, new), median_diff, n_resamples=10_000, random_state=2)
print(f"permutation test on the median difference: p = {perm.pvalue:.4f}")

# by hand, to see the idea
pooled, count = np.concatenate([old, new]), 0
for _ in range(10_000):
    rng.shuffle(pooled)
    count += abs(np.median(pooled[:40]) - np.median(pooled[40:])) >= abs(med_diff)
print(f"by hand: p = {count / 10_000:.4f}")
```

```text
median old 156 ms, new 109 ms; difference 48 ms, bootstrap 95% CI [-3, 83]
95th percentile of old load times: 308 ms, BCa 95% CI [250, 431]
permutation test on the median difference: p = 0.0620
by hand: p = 0.0614
```

Without any formula for the SE of a median difference, the bootstrap gives a CI and the permutation test a p-value. They tell a consistent story: the CI only just includes zero and p ≈ 0.06, so the new page looks faster but 40 users per group isn't enough to be confident.

## When resampling helps, and when it doesn't

Good for:

- Statistics without simple formulas: medians, percentiles, ratios, trimmed means, model metrics (bootstrap a model's AUC over test cases).
- Skewed data and moderate samples.
- Checking formula-based results.

Limitations:

- It can't fix a **small or unrepresentative** sample: resampling 8 points still only knows about those 8 points.
- Observations must be **independent**; for clustered or time-series data, resample whole clusters (customers) or blocks of time.
- **Extremes** (minimum, maximum, very high percentiles in small samples) bootstrap poorly.
- It costs computation, though that's rarely a problem now.

## Common mistakes

- **Resampling without replacement** for a bootstrap (that just reshuffles the same data).
- **Resampling individual rows** when data is clustered.
- **Too few resamples** (use thousands).
- **Expecting the bootstrap to fix bias or tiny samples.**
- **Forgetting to set a random seed**, so results can't be reproduced.

## Try it

You have revenue per user for 300 users, heavily skewed by a few big spenders. How would you get a 95% CI for the median revenue per user, and for the mean?

Possible answer: use `stats.bootstrap` (BCa) with `np.median` and with `np.mean` and 10 000 resamples, with a fixed seed. Report both: the median describes the typical user; the mean (with its wide CI) matters for total revenue. If users belong to companies, resample companies rather than users.

## Summary

- The bootstrap resamples the data with replacement to estimate SEs and CIs for almost any statistic.
- Permutation tests shuffle group labels to get p-values without distributional assumptions.
- Resampling needs independence (or cluster/block resampling), enough data and many resamples; it doesn't fix bias.

## Key terms

- **Bootstrap:** Resampling with replacement to estimate uncertainty.
- **Resample:** A sample drawn from the original data.
- **Percentile / BCa interval:** Bootstrap confidence intervals.
- **Permutation test:** A test that shuffles labels to build the null distribution.
- **Block bootstrap:** Resampling contiguous blocks of time-series data.
