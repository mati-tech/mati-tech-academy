---
title: Performance testing in CI
module: 5
position: 1
minutes: 35
objectives:
  - Run performance tests in pipelines
  - Detect regressions statistically
  - Manage noisy measurements
skills: [performance-testing, performance-tuning-capacity]
sources:
  - title: "Daly et al. (2020): The use of change point detection to identify software performance regressions in a CI system (MongoDB)"
    url: https://arxiv.org/abs/2003.00584
  - title: "pytest-benchmark documentation"
    url: https://pytest-benchmark.readthedocs.io/
  - title: "Grafana k6: Thresholds"
    url: https://grafana.com/docs/k6/latest/using-k6/thresholds/
---

## Why this matters

Performance rarely collapses in one dramatic change; it erodes: 3% here, 5% there, until the service needs twice the servers it did a year ago. Running performance checks automatically on every change (or nightly) catches regressions while the cause is still a single, recent commit, instead of months later. The challenge is noise: performance measurements vary, especially on shared CI machines, so naive thresholds either miss real regressions or fail builds randomly.

## Levels of performance testing in pipelines

| Level | When | Example |
|---|---|---|
| **Micro-benchmarks** | Every commit for critical code | pytest-benchmark, JMH, Go `testing.B`, Criterion (Rust) |
| **Component benchmarks** | Every merge | API endpoint under fixed load in an ephemeral environment |
| **Load tests with thresholds** | Nightly or before release | k6 test failing if p95 > target |
| **Production comparison** | Canary releases | Compare latency and CPU of new versus old version on real traffic |

## Detecting regressions in noisy data

Compare **distributions**, not single numbers: run the benchmark several times on the baseline and the candidate, then test whether the difference is both statistically significant and practically large:

```python
import numpy as np
from scipy.stats import mannwhitneyu
rng = np.random.default_rng(3)

def benchmark(mean_ms, runs=30, noise=0.08):                 # CI machines: ~8% run-to-run noise, occasional outliers
    x = rng.normal(mean_ms, mean_ms * noise, runs)
    x[rng.random(runs) < 0.1] *= 1.5
    return x

def verdict(base, cand, min_effect=0.03):
    change = np.median(cand) / np.median(base) - 1
    p = mannwhitneyu(cand, base, alternative="greater").pvalue
    if p < 0.01 and change > min_effect: return change, p, "REGRESSION"
    return change, p, "ok"

scenarios = {"no change": (100, 100), "2% slower (below threshold)": (100, 102),
             "6% slower": (100, 106), "15% slower": (100, 115)}
for name, (a, b) in scenarios.items():
    change, p, v = verdict(benchmark(a), benchmark(b))
    print(f"{name:30} median change {change:+6.1%}  p = {p:.4f}  -> {v}")

# a naive single-run check with a 5% threshold fires on noise alone
false_alarms = sum(benchmark(100, runs=1)[0] > benchmark(100, runs=1)[0] * 1.05 for _ in range(1000))
print(f"\nsingle-run 5% threshold, no real change: {false_alarms / 10:.0f}% of builds would fail")
```

```text
no change                      median change  +3.3%  p = 0.6359  -> ok
2% slower (below threshold)    median change  +1.2%  p = 0.3050  -> ok
6% slower                      median change  +3.2%  p = 0.2018  -> ok
15% slower                     median change +17.8%  p = 0.0000  -> REGRESSION

single-run 5% threshold, no real change: 37% of builds would fail
```

With 30 runs per side, the rank-based test flags the 15% regression clearly and never fails on noise, while a single-run 5% threshold would fail more than a third of builds with no real change (and teams quickly learn to ignore it). But it misses the real 6% slowdown: with 8% noise and outliers, even the "no change" case shows a +3% median difference by chance. Detecting small regressions needs quieter machines, many more runs, or less noisy metrics (below). **Change-point detection** over the history of nightly results (as MongoDB does) finds gradual drifts and small steps that per-commit tests miss.

## Reducing noise

- Dedicated or bare-metal runners for benchmarks; pin CPU frequency; disable turbo where possible; avoid noisy neighbours.
- Interleave baseline and candidate runs on the same machine (A/B/A/B) to cancel drifts.
- Warm up; fix random seeds and data; isolate from network variability.
- Measure counters that are less noisy than time (instructions retired, allocations, query counts) as complementary signals.
- Track results over time in a dashboard; look at trends, not just pass/fail.

## What to do when a test fails

Treat performance regressions like functional bugs: link to the commit, reproduce, profile (compare flame graphs, lesson 3.1), then fix, revert or explicitly accept (with a recorded reason, for example a security fix that costs 2%).

## Common mistakes

- **Single-run thresholds** that flake.
- **Benchmarks on shared, noisy runners** without repeated measurements.
- **Only checking per-commit**, missing slow drifts.
- **Ignoring failures** until nobody trusts the tests.
- **Benchmarks unlike production workloads.**

## Try it

Your nightly k6 test's p95 has risen from 180 ms to 230 ms over six weeks, with no single night failing the 250 ms threshold. How would you find the cause?

Possible answer: plot nightly p95 and look for change points (step changes) rather than a smooth drift; map change points to the commits deployed between those runs; re-run the test on builds before and after each suspect change to confirm; profile both builds and compare (differential flame graph, query counts); also check environment changes (data growth in the test database, dependency versions, infrastructure). Add trend-based alerts, not only absolute thresholds.

## Summary

- Run micro-benchmarks, component benchmarks, threshold-based load tests and canary comparisons at appropriate pipeline stages.
- Detect regressions by comparing distributions with statistical tests and minimum effect sizes; track trends with change-point detection.
- Reduce noise with dedicated runners, interleaving and stable inputs, and treat regressions like bugs.

## Key terms

- **Performance regression:** A change that makes software slower or more resource-hungry.
- **Micro-benchmark:** A benchmark of a small unit of code.
- **Mann–Whitney U test:** A rank-based test comparing two distributions.
- **Effect size:** The magnitude of a difference.
- **Change-point detection:** Finding times where a series' behaviour shifts.
- **Canary release:** Deploying to a small share of traffic first.
