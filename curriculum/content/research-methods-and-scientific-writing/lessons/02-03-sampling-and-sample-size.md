---
title: Sampling and sample size
module: 2
position: 3
minutes: 30
objectives:
  - Choose a sampling strategy
  - Explain statistical power
  - Estimate the sample size needed
skills: [research-design-methods, research-data-analysis]
sources:
  - title: "Wikipedia: Sampling (statistics)"
    url: https://en.wikipedia.org/wiki/Sampling_(statistics)
  - title: "Wikipedia: Power of a test"
    url: https://en.wikipedia.org/wiki/Power_(statistics)
  - title: "Wikipedia: Sample size determination"
    url: https://en.wikipedia.org/wiki/Sample_size_determination
---

## Why this matters

You almost never study everyone, so you study a **sample** and generalise to a **population**. Who is in the sample decides whether you can generalise; how many decides whether you can detect a real effect at all. Too small a study wastes everyone's time and produces unreliable "significant" findings.

## Population and sample

- **Population**: everyone (or everything) you want to draw conclusions about: all first-year CS students in Russia, all Android apps on Google Play.
- **Sampling frame**: the list you actually draw from: students at three universities that agreed to take part.
- **Sample**: those who actually take part.

Gaps between these are where **sampling bias** enters.

## Sampling strategies

| Strategy | How | Use |
|---|---|---|
| **Simple random** | Every unit has an equal chance | Gold standard when a full list exists |
| **Stratified** | Random within groups (strata), in set proportions | Ensure subgroups (years, regions) are represented |
| **Cluster** | Randomly choose groups (schools), then study everyone in them | When individuals are hard to list |
| **Systematic** | Every k-th unit from a list | Simple, if the list has no hidden pattern |
| **Convenience** | Whoever is available | Pilots, exploratory work; weak generalisation |
| **Purposive** | Deliberately chosen for relevance | Qualitative research, expert interviews |
| **Snowball** | Participants recruit others | Hard-to-reach groups |

Qualitative studies sample for **information richness** and stop at **saturation** (new interviews add no new themes), often around 12–30 interviews.

## Statistical power

When testing a hypothesis you can make two errors:

- **Type I (false positive)**, probability **α** (usually 0.05): finding an effect that isn't there.
- **Type II (false negative)**, probability **β**: missing an effect that is there.

**Power = 1 − β**: the probability of detecting a real effect of a given size. A common target is **0.8**. Power depends on the **effect size**, the **sample size**, α and the variability of the data.

**Effect size** is how big the difference is, for example **Cohen's d** = difference in means ÷ standard deviation. Rough guides: 0.2 small, 0.5 medium, 0.8 large; but base your expected effect on prior studies or the smallest effect that would matter in practice.

## Estimating sample size

```python
import math, random, statistics
from scipy import stats

def n_per_group(d, alpha=0.05, power=0.8):           # two-sided, two independent groups, normal approximation
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    return math.ceil(2 * ((z_a + z_b) / d) ** 2)

for d in [0.2, 0.5, 0.8]:
    print(f"d = {d}: about {n_per_group(d)} per group")

def simulated_power(d, n, sims=2000, seed=1):          # check by simulation with t-tests
    rng = random.Random(seed)
    hits = 0
    for _ in range(sims):
        a = [rng.gauss(0, 1) for _ in range(n)]
        b = [rng.gauss(d, 1) for _ in range(n)]
        hits += stats.ttest_ind(a, b).pvalue < 0.05
    return hits / sims

for n in [20, 64, 100]:
    print(f"n = {n:3} per group, true d = 0.5: power = {simulated_power(0.5, n):.2f}")
```

```text
d = 0.2: about 393 per group
d = 0.5: about 63 per group
d = 0.8: about 25 per group
n =  20 per group, true d = 0.5: power = 0.34
n =  64 per group, true d = 0.5: power = 0.81
n = 100 per group, true d = 0.5: power = 0.93
```

To detect a medium effect you need about 64 people **per group** (the normal approximation gives 63; exact t-test calculations give 64); a small effect needs around 400. With 20 per group, a real medium effect is missed most of the time. Tools such as **G\*Power** or `statsmodels` do these calculations for many designs. Also plan for **dropouts** (recruit 10–20% more).

## Common mistakes

- **Choosing a sample size by habit** ("30 is enough").
- **Convenience samples generalised to whole populations.**
- **Underpowered studies** that report a surprising significant result (likely exaggerated or false).
- **Ignoring non-response**: people who answer surveys differ from those who don't.
- **Optimistic effect sizes** chosen to make the required sample small.

## Try it

You want to compare two onboarding flows on task completion time and expect an effect of d = 0.4. Roughly how many users per group do you need for 80% power at α = 0.05? What sampling approach would you use for a web app?

Possible answer: 2 × ((1.96 + 0.84) / 0.4)² ≈ 98, so about 100 per group plus extra for dropouts. Randomly assign new users to flow A or B as they sign up (an A/B test), which gives a random sample of new users over the study period.

## Summary

- Distinguish population, sampling frame and sample; choose random, stratified, cluster or purposive sampling to fit the question.
- Power is the chance of detecting a real effect; it depends on effect size, sample size, α and variability.
- Estimate sample size before collecting data, using realistic effect sizes, and plan for dropouts.

## Key terms

- **Population:** The whole group you want to generalise to.
- **Sampling frame:** The list from which a sample is drawn.
- **Type I / Type II error:** False positive / false negative.
- **Power:** Probability of detecting a real effect.
- **Effect size:** The magnitude of a difference or relationship.
- **Saturation:** The point where new qualitative data adds no new insights.
