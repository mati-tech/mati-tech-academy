---
title: Comparing groups
module: 3
position: 3
minutes: 30
objectives:
  - Use t-tests for two groups
  - Use non-parametric tests
  - Compare several groups with ANOVA
skills: [statistical-inference]
sources:
  - title: "SciPy: ttest_ind, mannwhitneyu, f_oneway"
    url: https://docs.scipy.org/doc/scipy/reference/stats.html#hypothesis-tests-and-related-functions
  - title: "OpenIntro Statistics, chapter 7"
    url: https://www.openintro.org/book/os/
---

## Why this matters

"Is delivery slower in Kazan than in Moscow?", "Did the training improve test scores?", "Do the three pricing plans differ in retention?" These are the most common questions analysts get. Choosing the right comparison, and reporting the size of the difference, not just a p-value, is a core skill.

## Two independent groups

- **Welch's t-test** (`ttest_ind(..., equal_var=False)`): compares means; doesn't assume equal variances. Robust for moderate-to-large samples thanks to the CLT.
- **Mann–Whitney U test** (`mannwhitneyu`): non-parametric; compares whether values in one group tend to be larger. Good for small samples, ordinal data or strong skew/outliers.

Always report the **difference** with a **CI** and an **effect size** such as Cohen's d (difference ÷ pooled SD: 0.2 small, 0.5 medium, 0.8 large, as rough guides).

## Paired data

When the same units are measured twice (before and after training; two models on the same test set), use a **paired t-test** (`ttest_rel`) or **Wilcoxon signed-rank** (`wilcoxon`) on the differences. Pairing removes between-unit variation and usually gives much more power.

## More than two groups

**One-way ANOVA** (`f_oneway`) tests whether all group means are equal; **Kruskal–Wallis** (`kruskal`) is the non-parametric version. A significant result says "at least one differs"; follow up with **post-hoc** pairwise comparisons corrected for multiple testing (Tukey HSD, `scipy.stats.tukey_hsd`, or Holm-corrected tests).

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(8)
moscow = rng.gamma(shape=9, scale=4.5, size=120)       # delivery minutes, mean about 40
kazan = rng.gamma(shape=9, scale=5.2, size=90)         # mean about 47

t = stats.ttest_ind(kazan, moscow, equal_var=False)
diff = kazan.mean() - moscow.mean()
ci = t.confidence_interval(0.95)
d = diff / np.sqrt((kazan.var(ddof=1) + moscow.var(ddof=1)) / 2)
print(f"Kazan − Moscow = {diff:.1f} min, 95% CI [{ci.low:.1f}, {ci.high:.1f}], Welch p = {t.pvalue:.2g}, d = {d:.2f}")
print(f"Mann-Whitney p = {stats.mannwhitneyu(kazan, moscow).pvalue:.2g}")

before = rng.normal(62, 10, 25)                         # test scores of 25 staff before and after training
after = before + rng.normal(3, 4, 25)
print(f"paired t-test p = {stats.ttest_rel(after, before).pvalue:.4f}  vs  (wrong) independent t-test p = {stats.ttest_ind(after, before).pvalue:.2f}")

plans = {"basic": rng.normal(5.1, 2, 60), "plus": rng.normal(5.4, 2, 60), "pro": rng.normal(6.6, 2, 60)}   # months retained
print(f"ANOVA p = {stats.f_oneway(*plans.values()).pvalue:.4f}")
res = stats.tukey_hsd(*plans.values())
names = list(plans)
for i in range(3):
    for j in range(i + 1, 3):
        print(f"  {names[j]} − {names[i]}: {plans[names[j]].mean() - plans[names[i]].mean():+.2f} months, Tukey p = {res.pvalue[i, j]:.3f}")
```

```text
Kazan − Moscow = 7.8 min, 95% CI [3.4, 12.1], Welch p = 0.00063, d = 0.49
Mann-Whitney p = 0.0014
paired t-test p = 0.0001  vs  (wrong) independent t-test p = 0.13
ANOVA p = 0.0023
  plus − basic: +0.24 months, Tukey p = 0.777
  pro − basic: +1.16 months, Tukey p = 0.003
  pro − plus: +0.93 months, Tukey p = 0.022
```

Points to notice: the paired test detects the training effect clearly, while wrongly treating the data as independent hides it under person-to-person variation. ANOVA says plans differ; Tukey shows that "pro" differs from the others, while "basic" and "plus" don't detectably differ.

## Choosing a test

| Data | Two groups | Paired | Three or more |
|---|---|---|---|
| Numeric, roughly normal or large n | Welch's t-test | Paired t-test | One-way ANOVA (+ Tukey) |
| Skewed, ordinal or small n | Mann–Whitney U | Wilcoxon signed-rank | Kruskal–Wallis (+ Dunn/Holm) |
| Proportions | Two-proportion z or chi-squared | McNemar | Chi-squared (lesson 5.1) |

## Common mistakes

- **Independent tests on paired data.**
- **Many pairwise t-tests** instead of ANOVA plus corrected post-hoc tests.
- **Reporting only p-values** without the difference and CI.
- **Assuming equal variances** by default (use Welch).
- **Concluding "no difference"** from a non-significant small study.

## Try it

You compare page load times (heavily right-skewed, with outliers) for 15 users on the old site and 15 on the new. Which test and summaries would you use?

Possible answer: Mann–Whitney U (small samples, skew and outliers), reporting medians and IQRs for each group and the median difference with a bootstrap CI (lesson 5.3). Plot both groups as strip or box plots.

## Summary

- Use Welch's t-test or Mann–Whitney for two independent groups; paired tests when units are measured twice.
- Use ANOVA or Kruskal–Wallis for several groups, followed by corrected post-hoc comparisons.
- Always report the difference, its CI and an effect size, and match the test to the data's structure.

## Key terms

- **Welch's t-test:** Compares two means without assuming equal variances.
- **Paired test:** Compares two measurements on the same units.
- **Mann–Whitney U:** A non-parametric two-group test.
- **ANOVA:** Analysis of variance, comparing several means.
- **Post-hoc test:** Pairwise comparisons after ANOVA.
- **Cohen's d:** Standardised mean difference.
