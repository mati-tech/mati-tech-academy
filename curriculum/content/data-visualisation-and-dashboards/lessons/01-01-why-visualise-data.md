---
title: Why visualise data
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain what charts reveal that tables and summaries hide
  - Distinguish exploratory and explanatory visualisation
  - Start every chart from a question
skills: [data-visualisation-design]
sources:
  - title: "Anscombe, F. J. (1973): Graphs in Statistical Analysis"
    url: https://www.jstor.org/stable/2682899
  - title: "Datawrapper Academy"
    url: https://academy.datawrapper.de/
  - title: "Matejka & Fitzmaurice: Same Stats, Different Graphs (Datasaurus Dozen)"
    url: https://www.research.autodesk.com/publications/same-stats-different-graphs/
---

## Why this matters

People make decisions from data every day: which product to stock, where to send ambulances, whether a policy works. A table of thousands of numbers hides the patterns; a single average can mislead. A good chart shows the pattern, the outliers and the shape of the data at a glance. A bad chart confuses or misleads. Visualisation is one of the most useful skills an analyst or developer can have.

## Summaries can hide the story

In 1973 the statistician Francis Anscombe published four small datasets with almost identical summary statistics but completely different shapes. Run the numbers:

```python
import numpy as np

x = [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5]
x4 = [8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8]
sets = {
    "I":   (x,  [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]),
    "II":  (x,  [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]),
    "III": (x,  [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]),
    "IV":  (x4, [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]),
}
print("set   mean x  mean y  var y  corr   fitted line")
for name, (xs, ys) in sets.items():
    xs, ys = np.array(xs), np.array(ys)
    slope, intercept = np.polyfit(xs, ys, 1)
    print(f"{name:4} {xs.mean():7.2f} {ys.mean():7.2f} {ys.var(ddof=1):6.2f} {np.corrcoef(xs, ys)[0, 1]:5.2f}"
          f"   y = {intercept:.2f} + {slope:.2f}x")
```

```text
set   mean x  mean y  var y  corr   fitted line
I       9.00    7.50   4.13  0.82   y = 3.00 + 0.50x
II      9.00    7.50   4.13  0.82   y = 3.00 + 0.50x
III     9.00    7.50   4.12  0.82   y = 3.00 + 0.50x
IV      9.00    7.50   4.12  0.82   y = 3.00 + 0.50x
```

The statistics are practically the same, yet plotted, set I is a noisy straight line, II is a smooth curve, III is a perfect line with one outlier, and IV is a vertical stack with one extreme point driving everything. Only a chart shows that. (The "Datasaurus Dozen" makes the same point with a dinosaur.)

## Exploratory and explanatory

| | Exploratory | Explanatory |
| --- | --- | --- |
| Audience | You | Others: managers, clients, the public |
| Goal | Find patterns, problems, questions | Communicate one clear message |
| Style | Quick, many charts, defaults fine | Polished, few charts, designed |
| Tools | Notebooks, pandas `.plot()`, BI exploration | Designed charts, dashboards, slides, articles |

Most work starts exploratory (look at many views, find the insight) and ends explanatory (show the one chart that makes the point). Don't send exploratory charts to decision-makers.

## Start from a question

Before choosing any chart, write down:

1. **Question**: "Did delivery times improve after we changed courier?"
2. **Audience and decision**: operations manager; decide whether to keep the new courier.
3. **Data needed**: delivery times per order, before and after the change, by region.
4. **Message** (for explanatory work): "Delivery times fell from 4.1 to 2.9 days, except in the north."

The question decides the chart (next lessons), not the other way round.

## What makes a good visualisation

- **Truthful**: represents the data accurately (lesson 2.3).
- **Functional**: the reader can extract the answer quickly (lesson 1.2).
- **Clear**: nothing distracts from the message (lesson 2.2).
- **Accessible**: readable by people with different vision and devices (lesson 2.1).
- **Purposeful**: tied to a question and a decision.

## Common mistakes

- **Relying only on averages** without looking at distributions.
- **Starting with a chart type** ("let's do a pie chart") instead of a question.
- **Showing exploratory charts** to decision-makers.
- **Charting everything** instead of what answers the question.

## Try it

For a small online shop's order data, write three questions a manager might ask, the decision behind each, and the data you'd need.

Possible answer: "Which products drive most revenue?" (decide what to promote; revenue by product); "Are customers coming back?" (decide on a loyalty programme; orders per customer over time); "Do weekend orders ship more slowly?" (decide on weekend staffing; ship time by order weekday).

## Summary

- Charts reveal shapes, outliers and patterns that summary statistics hide (Anscombe's quartet).
- Exploratory charts help you find insights; explanatory charts communicate one message to others.
- Start from a question, an audience and a decision; good charts are truthful, functional, clear, accessible and purposeful.

## Key terms

- **Exploratory visualisation:** Charts made to discover patterns.
- **Explanatory visualisation:** Charts designed to communicate a message.
- **Outlier:** A value far from the rest.
- **Distribution:** How values are spread.
- **Anscombe's quartet:** Four datasets with equal statistics but different shapes.
