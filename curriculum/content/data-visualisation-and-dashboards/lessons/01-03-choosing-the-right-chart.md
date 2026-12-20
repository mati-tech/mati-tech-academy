---
title: Choosing the right chart
module: 1
position: 3
minutes: 30
objectives:
  - Match chart types to comparisons, trends, distributions, relationships and parts of a whole
  - Avoid chart types that are hard to read
  - Pick between a chart, a table and a single number
skills: [data-visualisation-design]
sources:
  - title: "Financial Times: Visual Vocabulary"
    url: https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary
  - title: "Datawrapper Academy: Chart types"
    url: https://academy.datawrapper.de/article/133-what-chart-types-are-available-in-datawrapper
  - title: "From Data to Viz"
    url: https://www.data-to-viz.com/
---

## Why this matters

The same data can answer different questions, and each question has chart types that make the answer obvious. Picking the chart by habit ("we always use pie charts") is the most common reason charts fail. A small decision table covers most business needs.

## Chart choice by question

| Question type | Good charts | Notes |
| --- | --- | --- |
| **Compare categories** ("Which region sells most?") | Bar chart (horizontal for long names), dot plot, lollipop | Sort by value; start bars at zero |
| **Change over time** ("How have sales changed?") | Line chart, area chart (one series), column chart for few periods | Time on the x-axis, left to right |
| **Part of a whole** ("What share does each channel have?") | Stacked bar (100%), single bar, waffle; pie or donut only for 2–4 parts | Parts must add up to a meaningful total |
| **Distribution** ("How are delivery times spread?") | Histogram, box plot, violin, strip/beeswarm | Show spread and outliers, not just averages |
| **Relationship** ("Do discounts increase order size?") | Scatter plot, bubble chart, connected scatter | Correlation isn't causation |
| **Ranking** ("Top 10 products") | Sorted bar chart, slope chart for change in rank | |
| **Deviation** ("Above or below target?") | Diverging bar, bullet chart | Clear zero or target line |
| **Geography** ("Where are customers?") | Choropleth, symbol map (lesson 4.3) | Only when location matters |
| **Flow** ("Where do visitors go next?") | Sankey, funnel | Keep few nodes |
| **Many series** | Small multiples (a grid of small charts with shared axes) | Better than one chart with 10 lines |

The Financial Times *Visual Vocabulary* poster is a good reference to keep nearby.

## Chart, table or number?

- **A single number** (a KPI tile: "Revenue: 1.24M ₽, +8% vs last month") when one value matters.
- **A table** when readers need exact values or will look up specific items, especially with mixed units; use alignment, thousands separators and light highlighting.
- **A chart** when the pattern, trend or comparison matters more than exact numbers.

## Charts to use with care

- **Pie and donut** charts with many slices: use bars.
- **Dual-axis charts**: two y-axes invite false correlations because scales are arbitrary; prefer two aligned charts or indexed values.
- **Radar charts**: hard to read; use small multiples or bars.
- **Word clouds**: size reflects word length as much as frequency; use a bar chart of top terms.
- **Stacked area/bars with many layers**: only the bottom layer has a common baseline.

## Quick check with code

pandas makes trying chart types quick during exploration:

```python
import matplotlib
matplotlib.use("Agg")                        # draw without a screen
import pandas as pd

sales = pd.DataFrame({
    "region": ["North", "South", "East", "West", "Centre"],
    "revenue": [420, 910, 650, 380, 1200],
})
ax = sales.sort_values("revenue").plot.barh(x="region", y="revenue", legend=False)
ax.set_title("Centre and South bring two thirds of revenue")
ax.figure.savefig("regions.png", dpi=120, bbox_inches="tight")
share = sales.set_index("region")["revenue"] / sales["revenue"].sum()
print(share.sort_values(ascending=False).round(2).to_string())
print("top two share:", round(share.nlargest(2).sum(), 2))
```

```text
region
Centre    0.34
South     0.26
East      0.18
North     0.12
West      0.11
top two share: 0.59
```

Check that your title's claim matches the numbers: here the top two regions are 59% of revenue, so "almost two thirds" is the honest wording. Fix the title before publishing.

## Common mistakes

- **Choosing the chart first.**
- **Unsorted bars** for nominal categories.
- **Pie charts for time trends** or many categories.
- **Titles that overstate** what the data shows.

## Try it

Choose a chart for each: (a) monthly active users over two years; (b) how long support tickets take to close; (c) the share of mobile vs desktop visitors; (d) whether higher prices are linked to lower ratings across 300 products; (e) sales by 12 product categories in 4 regions.

Possible answer: (a) line chart; (b) histogram or box plot; (c) a single 100% bar or a simple donut (2 parts); (d) scatter plot with a trend line; (e) small multiples of bar charts (one per region) or a heatmap table.

## Summary

- Choose charts by question type: comparison, change, part-to-whole, distribution, relationship, ranking, deviation, geography, flow.
- Use a single number for one key value, a table for exact lookups, a chart for patterns.
- Be careful with pies, dual axes, radar charts, word clouds and many-layer stacks; make titles match the data.

## Key terms

- **Small multiples:** A grid of similar small charts with shared scales.
- **Dot plot:** Values shown as dots on a common scale.
- **Box plot:** Summary of a distribution with median, quartiles and outliers.
- **Dual-axis chart:** A chart with two different y-axes.
- **KPI tile:** A single highlighted number with context.
