---
title: Decluttering and annotation
module: 2
position: 2
minutes: 30
objectives:
  - Remove chart junk and unnecessary ink
  - Write titles that state the message
  - Add annotations and direct labels
skills: [data-visualisation-design, charting-with-python]
sources:
  - title: "Edward Tufte: The Visual Display of Quantitative Information"
    url: https://www.edwardtufte.com/book/the-visual-display-of-quantitative-information/
  - title: "Datawrapper Academy: How to write a good chart title"
    url: https://academy.datawrapper.de/
  - title: "Matplotlib: Annotations"
    url: https://matplotlib.org/stable/users/explain/text/annotations.html
---

## Why this matters

Default charts from spreadsheets and libraries are full of things that don't help: heavy gridlines, borders, legends, tick marks, decimals, backgrounds. Each one competes with the data for attention. Removing clutter and adding a message title and a few annotations often turns a confusing chart into one people understand in five seconds.

## Declutter

Edward Tufte called non-essential decoration **chart junk** and recommended maximising the share of ink that shows data. Typical removals:

- Borders around the chart and the plotting area.
- Heavy or dense gridlines (keep light ones only if readers need to read values).
- Tick marks, extra decimals ("1,240,000.00" → "1.24M").
- Legends, when direct labels work.
- Backgrounds, shadows, gradients, 3-D.
- Redundant axis labels ("Month" under month names).

## Titles that say something

Replace descriptive titles with **message titles**:

- Descriptive: "Revenue by month, 2026"
- Message: "Revenue grew every month after the new website launched in April"

Use a subtitle for what's measured and units ("Monthly revenue, millions of rubles"), and a source note at the bottom ("Source: company sales system, Jan–Nov 2026").

## Annotate

Point readers to what matters: label the key data points, mark events ("New website, April"), shade periods, and add short explanations near the data. Direct labels at line ends replace legends.

## Before and after in Matplotlib

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
revenue = [1.10, 1.05, 1.12, 1.30, 1.42, 1.55, 1.61, 1.72, 1.80, 1.86, 1.95]

fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(months, revenue, color="#1F5AA6", linewidth=2.5)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)             # remove the box
ax.grid(axis="y", color="#E5E5E5", linewidth=0.8)  # light horizontal guides only
ax.set_axisbelow(True)
ax.tick_params(length=0)
ax.set_ylim(0, 2.2)
ax.axvline(3, color="#999999", linestyle="--", linewidth=1)
ax.annotate("New website\nlaunched", xy=(3, 1.30), xytext=(4.1, 0.65),
            arrowprops=dict(arrowstyle="-", color="#999999"), fontsize=9, color="#555555")
ax.annotate(f"{revenue[-1]:.2f}M", xy=(10, revenue[-1]), xytext=(10.2, revenue[-1]), va="center",
            fontsize=10, color="#1F5AA6", fontweight="bold")
ax.set_title("Revenue grew every month after the new website launched", loc="left", fontsize=12, fontweight="bold")
ax.text(0, 2.12, "Monthly revenue, millions of rubles, 2026", fontsize=9, color="#555555")
fig.text(0.01, -0.02, "Source: sales system, January–November 2026", fontsize=8, color="#777777")
fig.savefig("revenue_clean.png", dpi=150, bbox_inches="tight")

growth = (revenue[-1] - revenue[3]) / revenue[3]
print(f"chart saved; growth since April: {growth:.0%}")
```

```text
chart saved; growth since April: 50%
```

Check the claim before publishing: revenue rose every month **from** April onwards (the dip was in February, before the launch), so the title is accurate.

## How much to remove

Declutter until removing anything else would lose information. Some context helps readers: a light axis, a target line, comparison series in grey. The aim is clarity, not minimalism for its own sake.

## Common mistakes

- **Descriptive titles** that leave readers guessing the point.
- **Legends** where direct labels would work.
- **Too many annotations**, recreating clutter.
- **No units or source.**

## Try it

Rewrite these titles as message titles: (a) "Support tickets per week"; (b) "Conversion rate by device"; (c) "Average delivery time by region".

Possible answer: (a) "Support tickets doubled after the November price change"; (b) "Mobile visitors convert half as often as desktop visitors"; (c) "Northern deliveries take twice as long as the national average" (each only if the data shows it).

## Summary

- Remove chart junk: borders, heavy grids, ticks, extra decimals, legends where labels work, 3-D.
- Use message titles, subtitles with units, and source notes.
- Annotate key points and events; keep enough context and verify every claim.

## Key terms

- **Chart junk:** Decoration that doesn't convey data.
- **Data-ink ratio:** Share of ink used for data.
- **Message title:** A title stating the takeaway.
- **Annotation:** Text or marks explaining part of a chart.
- **Source note:** Where the data comes from.
