---
title: Matplotlib fundamentals
module: 3
position: 1
minutes: 30
objectives:
  - Create figures and axes with the object-oriented API
  - Style, label and save charts
  - Build small multiples
skills: [charting-with-python]
sources:
  - title: "Matplotlib: Quick start guide"
    url: https://matplotlib.org/stable/users/explain/quick_start.html
  - title: "Matplotlib: Customizing with style sheets and rcParams"
    url: https://matplotlib.org/stable/users/explain/customizing.html
  - title: "pandas: Chart visualization"
    url: https://pandas.pydata.org/docs/user_guide/visualization.html
---

## Why this matters

Matplotlib is Python's foundational charting library: pandas plotting, seaborn and many scientific tools are built on it. Charts made in code are reproducible (rerun them when data changes), version-controlled and automatable for reports. Knowing the object-oriented API gives you full control over every element.

## Figures and axes

A **Figure** is the whole image; it contains one or more **Axes** (individual plots). Use the object-oriented style: create them with `plt.subplots()` and call methods on `ax`.

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(7)
days = np.arange(1, 31)
orders = 120 + days * 2 + rng.normal(0, 10, size=days.size)

fig, ax = plt.subplots(figsize=(7, 3.5), layout="constrained")
ax.plot(days, orders, color="#1F5AA6", linewidth=2, label="Orders")
ax.axhline(orders.mean(), color="#999999", linestyle="--", linewidth=1)
ax.text(30.5, orders.mean(), "average", va="center", fontsize=8, color="#666666")
ax.set(title="Orders grew steadily in November", xlabel="Day of month", ylabel="Orders per day",
       xlim=(1, 30), ylim=(0, None))
ax.spines[["top", "right"]].set_visible(False)
fig.savefig("orders.png", dpi=150)          # PNG for reports; use .svg or .pdf for print quality
print(f"mean {orders.mean():.1f}, first week {orders[:7].mean():.1f}, last week {orders[-7:].mean():.1f}")
```

```text
mean 146.9, first week 124.8, last week 170.1
```

Core methods: `ax.plot` (lines), `ax.bar` / `ax.barh`, `ax.scatter`, `ax.hist`, `ax.fill_between` (bands), `ax.set_title`, `ax.set_xlabel`, `ax.legend`, `ax.annotate`, `ax.set_xticks`. `layout="constrained"` prevents overlapping labels.

## Styling once

Set consistent defaults with **rcParams** or a style sheet instead of styling every chart:

```text
import matplotlib.pyplot as plt
plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#E5E5E5", "axes.axisbelow": True,
    "axes.prop_cycle": plt.cycler(color=["#1F5AA6", "#E07B39", "#5B8C5A", "#8E6BB5"]),
})
# or: plt.style.use("company.mplstyle")
```

## Small multiples

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

regions = {"North": [30, 32, 31, 35, 37, 40], "South": [55, 58, 60, 59, 63, 66],
           "East": [42, 41, 39, 38, 36, 35], "West": [25, 27, 30, 34, 38, 41]}
months = ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]

fig, axes = plt.subplots(1, 4, figsize=(10, 2.6), sharey=True, layout="constrained")
for ax, (name, values) in zip(axes, regions.items()):
    change = values[-1] / values[0] - 1
    ax.plot(months, values, color="#C0392B" if change < 0 else "#1F5AA6", linewidth=2)
    ax.set_title(f"{name} ({change:+.0%})", fontsize=10)
    ax.tick_params(axis="x", labelsize=8)
fig.suptitle("Sales rose in every region except East (thousand rubles)", fontsize=11)
fig.savefig("regions_small_multiples.png", dpi=150)
print({name: f"{v[-1] / v[0] - 1:+.0%}" for name, v in regions.items()})
```

```text
{'North': '+33%', 'South': '+20%', 'East': '-17%', 'West': '+64%'}
```

`sharey=True` keeps the scales identical so panels compare honestly.

## pandas shortcuts

`df.plot(...)`, `df.plot.bar()`, `df.plot.hist()` call Matplotlib and return an `ax` you can then refine; great for exploration.

## Saving and exporting

PNG at 150–300 dpi for documents and web; SVG for crisp web graphics; PDF for print. Use `bbox_inches="tight"` or constrained layout to avoid cut-off labels. Close figures in loops (`plt.close(fig)`) to free memory.

## Common mistakes

- **Mixing `plt.` state calls and `ax.` methods** confusingly.
- **Different y-scales** in small multiples without saying so.
- **Low-resolution exports** in reports.
- **Styling every chart by hand** instead of using a style.

## Try it

Plot daily website visitors for 60 days as a line with a 7-day rolling average (pandas `rolling(7).mean()`), annotate the highest day, and save it as SVG.

Possible answer: build a DataFrame with a date index, compute `df["avg7"] = df["visitors"].rolling(7).mean()`, plot visitors in light grey and avg7 in a strong colour with `ax.plot`, find `df["visitors"].idxmax()` and annotate it, set a message title, remove top/right spines and save with `fig.savefig("visitors.svg")`.

## Summary

- Use the object-oriented API: a Figure with Axes, methods on `ax`.
- Set styles once with rcParams or style sheets; label, annotate and save at suitable resolution.
- Build small multiples with shared axes for honest comparisons; pandas plotting speeds exploration.

## Key terms

- **Figure:** The whole Matplotlib image.
- **Axes:** One plot area within a figure.
- **rcParams:** Matplotlib's default settings.
- **Constrained layout:** Automatic spacing to avoid overlaps.
- **SVG:** A scalable vector image format.
