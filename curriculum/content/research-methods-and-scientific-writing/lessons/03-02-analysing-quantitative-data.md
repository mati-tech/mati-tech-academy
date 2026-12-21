---
title: Analysing quantitative data
module: 3
position: 2
minutes: 30
objectives:
  - Summarise data with descriptive statistics
  - Run and interpret significance tests and confidence intervals
  - Report effect sizes
skills: [research-data-analysis]
sources:
  - title: "SciPy statistics reference"
    url: https://docs.scipy.org/doc/scipy/reference/stats.html
  - title: "ASA statement on p-values (2016)"
    url: https://doi.org/10.1080/00031305.2016.1154108
  - title: "Wikipedia: Effect size"
    url: https://en.wikipedia.org/wiki/Effect_size
---

## Why this matters

Numbers don't speak for themselves. The same data can be summarised honestly or misleadingly, and a "statistically significant" result can be trivially small. Researchers must choose suitable analyses, report **how big** and **how certain** effects are, and avoid over-reading p-values. (The **Statistics for Data Analysis** course goes deeper.)

## Describe first

Before any test, **look** at the data: plots (histograms, box plots), counts, missing values, outliers.

- **Centre**: mean (sensitive to outliers), median (robust).
- **Spread**: standard deviation, interquartile range (IQR).
- **Shape**: skewed data (response times, incomes) is often better summarised by the median and IQR.

## Tests, p-values and confidence intervals

A **significance test** asks: if the null hypothesis were true, how surprising would data like ours be? The **p-value** is that probability. p < 0.05 is a convention, not a law.

A **confidence interval (CI)** gives a range of plausible values for the effect. It shows both size and uncertainty, so it's more informative than p alone.

```python
import random, statistics
from scipy import stats

rng = random.Random(42)
immediate = [max(0, round(rng.gauss(24, 6))) for _ in range(60)]   # exercises completed, immediate feedback
delayed   = [max(0, round(rng.gauss(20, 6))) for _ in range(60)]   # feedback after 24 hours

for name, g in [("immediate", immediate), ("delayed", delayed)]:
    q1, med, q3 = statistics.quantiles(g, n=4)
    print(f"{name:9} n={len(g)} mean={statistics.mean(g):.1f} sd={statistics.stdev(g):.1f} median={med:.0f} IQR={q1:.0f}-{q3:.0f}")

t = stats.ttest_ind(immediate, delayed, equal_var=False)          # Welch's t-test
diff = statistics.mean(immediate) - statistics.mean(delayed)
se = (statistics.variance(immediate) / 60 + statistics.variance(delayed) / 60) ** 0.5
ci = t.confidence_interval(0.95)
pooled_sd = ((statistics.variance(immediate) + statistics.variance(delayed)) / 2) ** 0.5
d = diff / pooled_sd
print(f"difference = {diff:.1f} exercises, 95% CI [{ci.low:.1f}, {ci.high:.1f}], t = {t.statistic:.2f}, p = {t.pvalue:.4f}, Cohen's d = {d:.2f}")

u = stats.mannwhitneyu(immediate, delayed)                         # non-parametric alternative
print(f"Mann-Whitney U p = {u.pvalue:.4f}")

big = [x + rng.gauss(0, 0.01) for x in immediate * 200]            # a trivial effect becomes 'significant' with huge n
tiny = [x + 0.2 for x in big]
print(f"huge sample, 0.2-exercise difference: p = {stats.ttest_ind(big, tiny).pvalue:.2g}, d = {0.2 / statistics.stdev(big):.2f}")
```

```text
immediate n=60 mean=24.0 sd=5.2 median=25 IQR=20-28
delayed   n=60 mean=20.6 sd=5.8 median=20 IQR=17-25
difference = 3.4 exercises, 95% CI [1.4, 5.4], t = 3.39, p = 0.0010, Cohen's d = 0.62
Mann-Whitney U p = 0.0009
huge sample, 0.2-exercise difference: p = 0.0026, d = 0.04
```

A write-up would say: "Students with immediate feedback completed more exercises (M = 24.0, SD = 5.2) than students with delayed feedback (M = 20.6, SD = 5.8), a difference of 3.4 exercises, 95% CI [1.4, 5.4], Welch's t = 3.39, p = .001, d = 0.62." The last line of output shows why effect sizes matter: with an enormous sample, a negligible difference (d = 0.04) is still "statistically significant".

## Choosing a test

| Question | Data | Test |
|---|---|---|
| Two independent groups differ? | Roughly normal | Welch's t-test |
| | Skewed or ordinal | Mann–Whitney U |
| Same people measured twice? | Differences roughly normal | Paired t-test (or Wilcoxon signed-rank) |
| Three or more groups? | | ANOVA (or Kruskal–Wallis), then post-hoc tests |
| Two categorical variables related? | Counts | Chi-squared (or Fisher's exact) |
| Relationship between two numeric variables? | | Correlation (Pearson or Spearman), regression |
| Outcome predicted by several variables? | | Linear or logistic regression |

Check assumptions, and **decide the test before seeing the results** (ideally in a preregistration).

## What p-values don't tell you

The American Statistical Association's 2016 statement stresses: a p-value doesn't measure the probability that the hypothesis is true, doesn't measure effect size or importance, and p > 0.05 doesn't prove there's no effect. Report effect sizes with CIs, and interpret in context.

## Common mistakes

- **Reporting only p-values.**
- **Saying "no effect"** when p > 0.05 in a small study (absence of evidence isn't evidence of absence).
- **Multiple tests without correction** (Bonferroni, Holm or false discovery rate).
- **Using the mean for heavily skewed data.**
- **Choosing the test after seeing which one gives p < 0.05.**

## Try it

A study of 10 000 users reports that a new font increases reading speed, p = 0.001, with a mean difference of 0.3 words per minute (SD 40). How would you interpret it?

Possible answer: the effect is statistically significant because the sample is huge, but tiny: d ≈ 0.3 / 40 ≈ 0.008, practically negligible. The paper should report the CI and say the effect is unlikely to matter.

## Summary

- Explore and describe data first, using robust measures for skewed data.
- Use tests matched to the question and data, decided in advance; report effect sizes and confidence intervals, not just p-values.
- p-values don't measure truth or importance; correct for multiple comparisons.

## Key terms

- **p-value:** Probability of data at least this extreme if the null hypothesis were true.
- **Confidence interval:** A range of plausible values for an effect.
- **Effect size:** The magnitude of an effect, such as Cohen's d.
- **Welch's t-test:** A t-test not assuming equal variances.
- **Non-parametric test:** A test not assuming a particular distribution.
- **Multiple comparisons:** Running many tests, raising the false-positive rate.
