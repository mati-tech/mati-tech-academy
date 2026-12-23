---
title: Visualising with pandas and matplotlib
module: 5
position: 2
minutes: 30
objectives:
  - Plot directly from DataFrames
  - Choose suitable charts
  - Save publication-ready figures
skills: [exploratory-data-analysis]
sources:
  - title: "pandas: Chart visualization"
    url: https://pandas.pydata.org/docs/user_guide/visualization.html
  - title: "matplotlib: Quick start guide"
    url: https://matplotlib.org/stable/users/explain/quick_start.html
  - title: "seaborn: statistical data visualization"
    url: https://seaborn.pydata.org/
---

## Why this matters

A chart shows in a second what a table hides: a trend, a seasonal dip, an outlier, a skewed distribution. During analysis, quick plots catch data problems early; in reports, clear charts carry the message. pandas plots straight from DataFrames using matplotlib, so the step from table to chart is one line. (The Data Visualisation and Dashboards course goes much deeper into design.)

## Quick plots for exploration

`df.plot(kind=...)` or `df.plot.line()`, `.bar()`, `.barh()`, `.hist()`, `.box()`, `.scatter(x, y)`, `.area()`:

```python
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")                                   # render to files (no window), as on a server or in CI
import matplotlib.pyplot as plt

rng = np.random.default_rng(5)
days = pd.date_range("2026-09-01", "2026-12-20", freq="D")
daily = pd.DataFrame({"orders": (np.linspace(100, 160, len(days)) * np.where(days.dayofweek >= 5, 1.35, 1) * rng.normal(1, 0.08, len(days))).round()}, index=days)
daily["avg7"] = daily["orders"].rolling(7).mean()
city = pd.Series({"Moscow": 428, "Saint Petersburg": 272, "Kazan": 175, "Novosibirsk": 88}, name="revenue_k")
baskets = pd.Series(rng.lognormal(7.6, 0.5, 2000), name="basket_rub")

fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
daily["orders"].plot(ax=axes[0, 0], alpha=0.35, label="daily")
daily["avg7"].plot(ax=axes[0, 0], linewidth=2, label="7-day average")
axes[0, 0].set(title="Orders per day", ylabel="orders"); axes[0, 0].legend()

city.sort_values().plot.barh(ax=axes[0, 1], color="#4C72B0")
axes[0, 1].set(title="Revenue by city, Sep–Dec 2026", xlabel="thousand ₽")
for i, v in enumerate(city.sort_values()):
    axes[0, 1].text(v + 5, i, f"{v}", va="center")

baskets.plot.hist(ax=axes[1, 0], bins=40, color="#55A868")
axes[1, 0].axvline(baskets.median(), color="black", linestyle="--", label=f"median {baskets.median():,.0f} ₽")
axes[1, 0].set(title="Basket size distribution", xlabel="₽"); axes[1, 0].legend()

pd.DataFrame({"weekday": days.day_name().str[:3], "orders": daily["orders"]}).boxplot(column="orders", by="weekday", ax=axes[1, 1])
axes[1, 1].set(title="Orders by weekday", xlabel="", ylabel="orders"); fig.suptitle("")

fig.savefig("orders_overview.png", dpi=150)
fig.savefig("orders_overview.svg")
import os
print({f: f"{os.path.getsize(f) / 1024:.0f} KiB" for f in ["orders_overview.png", "orders_overview.svg"]})
print("medians by weekday:", pd.Series(daily["orders"].values, index=days.day_name().str[:3]).groupby(level=0).median().round(0).to_dict())
```

```text
{'orders_overview.png': '164 KiB', 'orders_overview.svg': '98 KiB'}
medians by weekday: {'Fri': 130.0, 'Mon': 127.0, 'Sat': 173.0, 'Sun': 175.0, 'Thu': 125.0, 'Tue': 126.0, 'Wed': 137.0}
```

The figure has four panels: a noisy daily line with a smooth 7-day average rising from about 110 to 175 orders, horizontal bars with Moscow far ahead, a right-skewed histogram of basket sizes, and box plots showing Saturdays and Sundays clearly higher than weekdays.

## Choosing a chart

| Question | Chart |
|---|---|
| How does it change over time? | Line (add a moving average for noisy data) |
| How do categories compare? | Bar, sorted; horizontal when labels are long |
| How is a variable distributed? | Histogram, box plot |
| Are two variables related? | Scatter (with transparency for many points) |
| How do parts make up a whole? | Stacked bars (pie charts only for 2–4 parts) |

## Making figures report-ready

- A **title that states the finding** ("Weekend orders are 35% higher"), labelled axes with **units**, readable font sizes.
- Bars start at zero; sort categories; label values directly when there are few.
- Consistent colours with meaning; colour-blind-friendly palettes; no 3D effects.
- Save as **SVG/PDF** for documents (vector, sharp at any size) and **PNG at 150–300 dpi** for slides and web.
- For statistical plots by group, **seaborn** works directly with long DataFrames (`sns.boxplot(data=df, x="weekday", y="orders")`).

## Common mistakes

- **Unlabelled axes and missing units.**
- **Plotting raw noisy series** without smoothing or aggregation.
- **Truncated bar axes** exaggerating differences.
- **Too many lines or categories** in one chart.
- **Low-resolution screenshots** in reports instead of saved figures.

## Try it

Which chart shows whether larger baskets come from app or web users, and how would you build it?

Possible answer: box plots (or overlaid histograms) of basket size by channel: `df.boxplot(column="basket", by="channel")` or `sns.boxplot(data=df, x="channel", y="basket")`, possibly on a log scale because basket sizes are skewed, with the medians labelled and the number of orders per channel in the axis labels.

## Summary

- pandas `.plot` draws lines, bars, histograms, box and scatter plots directly from DataFrames via matplotlib.
- Match the chart to the question: time, comparison, distribution, relationship or composition.
- Label axes with units, state the finding in the title, avoid distortion, and save vector or high-dpi files.

## Key terms

- **matplotlib:** Python's foundational plotting library.
- **Figure / axes:** The whole image / an individual plot area.
- **Histogram:** Bars showing how often values fall in ranges.
- **Box plot:** Shows median, quartiles and outliers.
- **Vector graphics:** Images (SVG, PDF) that scale without blurring.
