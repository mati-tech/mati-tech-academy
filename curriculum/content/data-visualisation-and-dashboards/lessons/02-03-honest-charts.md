---
title: Honest charts
module: 2
position: 3
minutes: 30
objectives:
  - Recognise misleading axes, scales and areas
  - Show uncertainty and context
  - Choose honest baselines and comparisons
skills: [data-visualisation-design]
sources:
  - title: "Alberto Cairo: How Charts Lie"
    url: https://wwnorton.com/books/9781324001560
  - title: "Datawrapper Academy: When to start the y-axis at zero"
    url: https://academy.datawrapper.de/
  - title: "UK Government Analysis Function: Data visualisation guidance"
    url: https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/
---

## Why this matters

Charts carry authority: people trust what they see. A truncated axis, a cherry-picked time range or a map of raw counts can make small differences look huge or hide the real story, whether by accident or on purpose. Readers who catch it stop trusting you; readers who don't make bad decisions. Honest design protects both.

## Misleading techniques to avoid

| Technique | Effect | Honest alternative |
| --- | --- | --- |
| **Truncated bar axis** (bars start at 95 instead of 0) | Small differences look huge | Bars always start at zero; for small changes use a dot or line chart with a clear axis |
| **Stretched or squashed aspect ratio** | Trends look dramatic or flat | Choose a ratio where slopes are readable (around 45° for key changes) |
| **Cherry-picked time range** | Hides context (a "drop" that's normal seasonal change) | Show enough history; mark the period discussed |
| **Area or volume scaling** (icons or bubbles scaled by height) | A value twice as big looks four or eight times bigger | Scale area, not radius; prefer bars |
| **Dual axes** | Suggest correlations that depend on chosen scales | Separate panels or indexed values |
| **Raw counts on maps** | Big cities dominate everything | Rates per population (lesson 4.3) |
| **Inconsistent scales** across small multiples | Comparisons become wrong | Shared axes, or clearly say they differ |
| **Missing denominators** ("1,000 complaints!") | No sense of scale | Show rates, percentages, totals |
| **Hidden uncertainty** | Noise looks like signal | Confidence intervals, ranges, sample sizes |

## How much a truncated axis exaggerates

```python
def apparent_ratio(a, b, baseline):
    """How many times taller bar b looks than bar a when the axis starts at baseline."""
    return (b - baseline) / (a - baseline)

a, b = 96.0, 98.0      # satisfaction scores, %
print(f"real difference: {b / a:.3f}x ({b - a:.1f} points)")
for baseline in (0, 90, 95):
    print(f"axis from {baseline:>2}: bar B looks {apparent_ratio(a, b, baseline):.2f}x taller than bar A")
```

```text
real difference: 1.021x (2.0 points)
axis from  0: bar B looks 1.02x taller than bar A
axis from 90: bar B looks 1.33x taller than bar A
axis from 95: bar B looks 3.00x taller than bar A
```

A 2-point difference (about 2%) can look three times as big. Bars encode value by length, so their axis must start at zero. Line charts encode change by position and slope, so a non-zero axis is acceptable if it's clearly labelled and doesn't exaggerate.

## Context and uncertainty

- Compare with something meaningful: last year, a target, the national average, a control group.
- Show **variability**: error bars or confidence bands, ranges, all points instead of only averages, and the sample size ("n = 48").
- Distinguish **forecasts** (dashed lines, shaded ranges) from actual data.
- Say when data is **incomplete** (the current month so far) to avoid fake drops.
- Remember **correlation is not causation**; avoid titles that claim causes the data can't prove.

## Ethics

Represent people and sensitive topics carefully (aggregate small groups to protect privacy), include data that contradicts your message rather than hiding it, and keep the data and methods available so others can check.

## Common mistakes

- **Bars that don't start at zero.**
- **Showing a partial month** as a drop.
- **Averages without spread or sample size.**
- **Causal claims** from correlation.

## Try it

A chart shows "Complaints rose sharply" with bars for October (480) and November (520) on an axis starting at 450, and no information about orders. What's misleading and how would you fix it?

Possible answer: the truncated axis makes an 8% rise look like a near-doubling ((520−450)/(480−450) ≈ 2.3×), and raw counts ignore volume: if orders also rose 10%, complaints per 1,000 orders actually fell. Fix: start bars at zero or use a line of complaints per 1,000 orders over 12+ months with a clear subtitle.

## Summary

- Avoid truncated bars, distorted aspect ratios, cherry-picked ranges, area scaling errors, dual axes and raw-count maps.
- Bars start at zero; lines may not, if clearly labelled and not exaggerated.
- Give context and uncertainty: comparisons, denominators, ranges, sample sizes, forecasts marked as such.

## Key terms

- **Truncated axis:** An axis that doesn't start at zero.
- **Cherry-picking:** Choosing data that supports a point and hiding the rest.
- **Denominator:** The total a rate is based on.
- **Confidence interval:** A range showing estimate uncertainty.
- **Aspect ratio:** Width-to-height ratio of a chart.
