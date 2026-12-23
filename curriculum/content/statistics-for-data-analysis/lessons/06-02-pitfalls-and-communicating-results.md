---
title: Pitfalls and communicating results
module: 6
position: 2
minutes: 30
objectives:
  - "Recognise Simpson's paradox, survivorship and regression to the mean"
  - Correct for multiple comparisons
  - Report results honestly and clearly
skills: [statistical-inference, regression-modelling]
sources:
  - title: "Wikipedia: Simpson's paradox"
    url: https://en.wikipedia.org/wiki/Simpson%27s_paradox
  - title: "SciPy: false discovery rate (false_discovery_control)"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.false_discovery_control.html
  - title: "Huff: How to Lie with Statistics (summary)"
    url: https://en.wikipedia.org/wiki/How_to_Lie_with_Statistics
---

## Why this matters

Most statistical errors in practice aren't wrong formulas; they're traps in reasoning that make correct calculations misleading. Knowing the classic traps, and reporting results so others can judge them, is what makes an analyst trustworthy.

## Simpson's paradox

A trend in combined data can reverse inside every subgroup, when a third variable differs between groups.

```python
import pandas as pd

d = pd.DataFrame([
    ("A", "simple", 90, 100), ("A", "complex", 140, 200),
    ("B", "simple", 290, 340), ("B", "complex", 15, 30),
], columns=["courier", "route", "on_time", "deliveries"])
total = d.groupby("courier")[["on_time", "deliveries"]].sum()
print("overall on-time rate:", (total.on_time / total.deliveries).round(3).to_dict())
d["rate"] = (d.on_time / d.deliveries).round(3)
print(d.pivot(index="route", columns="courier", values="rate"))
```

```text
overall on-time rate: {'A': 0.767, 'B': 0.824}
courier    A      B
route              
complex  0.7  0.500
simple   0.9  0.853
```

Courier B looks better overall, yet A is better on **both** simple and complex routes. A does far more complex routes, which are slower for everyone. Before comparing groups, ask what else differs between them, and stratify or adjust (lesson 4.3).

## Multiple comparisons

At α = 0.05, each test of a true null has a 5% chance of a false positive. Test 20 metrics and you expect one "significant" result by luck alone.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(9)
pvals = np.array([stats.ttest_ind(rng.normal(0, 1, 50), rng.normal(0, 1, 50)).pvalue for _ in range(19)]
                 + [stats.ttest_ind(rng.normal(0, 1, 50), rng.normal(0.8, 1, 50)).pvalue])   # only the last effect is real
print("uncorrected 'significant':", int((pvals < 0.05).sum()))
print("Bonferroni (p < 0.05/20):", int((pvals < 0.05 / 20).sum()))
print("Benjamini-Hochberg FDR 5%:", int((stats.false_discovery_control(pvals) < 0.05).sum()))
```

```text
uncorrected 'significant': 2
Bonferroni (p < 0.05/20): 1
Benjamini-Hochberg FDR 5%: 1
```

Corrections: **Bonferroni** (α ÷ number of tests; simple and strict), **Holm** (less conservative), **Benjamini–Hochberg** (controls the false discovery rate; good for screening many metrics). Better still: choose a primary question in advance, and treat the rest as exploratory.

## Other classic traps

- **Regression to the mean**: extreme results tend to be followed by less extreme ones. The worst-performing store this month will probably improve next month whatever you do, so "the intervention worked" needs a control group.
- **Survivorship bias**: analysing only what survived (successful start-ups, customers still active) hides what was filtered out.
- **Base-rate neglect** (lesson 2.1) and **confusing correlation with causation** (lesson 4.1).
- **Misleading charts**: truncated axes, cherry-picked time windows, dual axes.
- **Percentages without bases**: "a 50% increase" from 2 to 3 cases.
- **Relative versus absolute risk**: "doubles the risk" from 1 in 10 000 to 2 in 10 000.

## Communicating results

- Lead with the **answer** to the question, in plain language: "Courier A is on time more often on both route types."
- Give the **size** and **uncertainty**: "about 4 percentage points (95% CI 1 to 7)".
- State **what the data can't show**: limitations, possible confounders, how the sample was collected.
- Use **absolute numbers** alongside percentages, and natural frequencies for risks ("3 in 1 000").
- Show a **clear chart** with honest axes.
- Separate **planned** from **exploratory** findings, and say how many things you tested.
- Make the analysis **reproducible**: code, data source, versions.

## Common mistakes

- **Comparing groups without asking what else differs.**
- **Reporting the one significant result out of many.**
- **Attributing natural improvement after a bad period** to an intervention.
- **Hiding uncertainty** to sound confident.
- **Jargon-heavy summaries** decision-makers can't use.

## Try it

A manager says: "We sent the 10 worst-rated branches on a training course and their ratings went up next quarter, so the course works." What's your response?

Possible answer: that's what regression to the mean predicts even if the course did nothing: branches selected for being at their worst tend to look better next time. To evaluate the course, compare with similar low-rated branches that didn't attend (ideally randomly chosen), and report the difference in improvement with a CI.

## Summary

- Simpson's paradox, regression to the mean, survivorship and base-rate neglect produce wrong conclusions from correct numbers.
- Correct for multiple comparisons (Bonferroni, Holm, Benjamini–Hochberg) or pre-specify the primary question.
- Communicate the answer, effect size, uncertainty and limitations clearly and honestly, with reproducible analysis.

## Key terms

- **Simpson's paradox:** A trend that reverses when data is split into groups.
- **Regression to the mean:** Extreme values tending to be followed by less extreme ones.
- **Multiple comparisons problem:** More tests, more false positives.
- **False discovery rate:** The expected share of false positives among significant results.
- **Absolute vs relative risk:** Risk differences in percentage points vs ratios.
