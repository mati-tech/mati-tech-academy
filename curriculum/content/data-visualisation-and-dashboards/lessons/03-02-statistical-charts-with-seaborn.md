---
title: Statistical charts with seaborn
module: 3
position: 2
minutes: 30
objectives:
  - Plot distributions with histograms, box and violin plots
  - Show relationships and categories
  - Use tidy data with seaborn
skills: [charting-with-python]
sources:
  - title: "seaborn: User guide and tutorial"
    url: https://seaborn.pydata.org/tutorial.html
  - title: "Hadley Wickham: Tidy Data"
    url: https://www.jstatsoft.org/article/view/v059i10
  - title: "seaborn: Visualizing distributions of data"
    url: https://seaborn.pydata.org/tutorial/distributions.html
---

## Why this matters

Averages hide how values are spread, and comparisons between groups need more than one number. **seaborn** builds statistical charts (distributions, comparisons, relationships with trend lines and confidence intervals) from tidy data in one or two lines, on top of Matplotlib, so you can still fine-tune everything.

## Tidy data

seaborn expects **tidy (long) data**: one row per observation, one column per variable. For delivery times by courier: columns `courier`, `region`, `days`, one row per delivery. Then you map columns to visual roles: `x="courier"`, `y="days"`, `hue="region"`.

## Distributions

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

rng = np.random.default_rng(42)
df = pd.DataFrame({
    "courier": np.repeat(["FastBox", "CityPost", "NordExpress"], 200),
    "days": np.concatenate([rng.gamma(4, 0.6, 200),          # mostly quick
                            rng.gamma(9, 0.4, 200),          # slower, consistent
                            np.concatenate([rng.gamma(3, 0.6, 150), rng.gamma(20, 0.4, 50)])]),  # two groups
})

sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), layout="constrained")
sns.histplot(data=df, x="days", hue="courier", element="step", stat="density", common_norm=False, ax=axes[0])
sns.boxplot(data=df, x="courier", y="days", ax=axes[1], color="#9DB9DE")
axes[0].set_title("Delivery time distributions")
axes[1].set_title("NordExpress has a long tail of slow deliveries")
fig.savefig("delivery_distributions.png", dpi=150)

summary = df.groupby("courier")["days"].describe(percentiles=[0.5, 0.9])[["mean", "50%", "90%", "max"]]
print(summary.round(1).to_string())
```

```text
             mean  50%  90%   max
courier                          
CityPost      3.5  3.4  5.2   7.2
FastBox       2.5  2.3  4.1   7.5
NordExpress   3.3  1.9  8.2  11.9
```

NordExpress's **mean** looks acceptable, but its 90th percentile and the histogram reveal a second group of very slow deliveries: exactly what an average hides.

| Chart | Shows | Use when |
| --- | --- | --- |
| Histogram / KDE (`histplot`, `kdeplot`) | Shape of one distribution | Understanding spread, skew, groups |
| Box plot (`boxplot`) | Median, quartiles, outliers | Comparing many groups compactly |
| Violin plot (`violinplot`) | Box plot plus shape | Fewer groups, shape matters |
| Strip / swarm (`stripplot`, `swarmplot`) | Every point | Small samples; show the real data |
| ECDF (`ecdfplot`) | Share of values below each point | Precise comparisons ("80% delivered within 3 days") |

## Relationships and categories

- `sns.scatterplot(data=df, x="discount", y="order_value", hue="segment")`.
- `sns.regplot` / `sns.lmplot` add a regression line with a confidence band.
- `sns.lineplot` aggregates repeated x values and shows the mean with a confidence interval.
- `sns.barplot` shows means with error bars; prefer showing distributions when samples are small.
- `sns.heatmap` for correlation matrices or calendar patterns (annotate values).
- **Faceting**: `sns.relplot(..., col="region")` / `catplot` create small multiples automatically.

## Statistics in charts

Error bars and bands represent uncertainty (by default seaborn shows 95% confidence intervals for means using bootstrapping). Say in the caption what they show. A trend line isn't proof of cause.

## Common mistakes

- **Bar charts of means** hiding very different distributions.
- **Wide (spreadsheet-style) data** fighting seaborn; reshape with `melt` (lesson 4.1).
- **Unlabelled error bars.**
- **Overplotting** thousands of points; use transparency, hexbin or density plots.

## Try it

You have exam scores for 4 classes (about 30 students each). Which seaborn charts would you show to compare classes, and why not just a bar chart of averages?

Possible answer: a box plot or violin plot with a strip plot of all students on top, or ECDFs per class; with 30 students per class, individual points show real spread, gaps and outliers, while a bar chart of averages hides whether one class has many failing students balanced by top scorers.

## Summary

- seaborn makes statistical charts from tidy data by mapping columns to x, y, hue and facets.
- Show distributions (histograms, box, violin, strip, ECDF), not just means.
- Use regression lines, confidence intervals and faceting thoughtfully, and label what uncertainty shows.

## Key terms

- **Tidy data:** One row per observation, one column per variable.
- **Box plot:** Median, quartiles and outliers.
- **KDE:** Kernel density estimate, a smoothed distribution.
- **ECDF:** Empirical cumulative distribution function.
- **Percentile:** Value below which a given share of data falls.
