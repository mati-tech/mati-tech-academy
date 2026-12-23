---
title: Visualising distributions
module: 1
position: 3
minutes: 30
objectives:
  - Plot histograms, box plots and density plots
  - Describe shape, skew and outliers
  - Compare groups visually
skills: [descriptive-statistics-probability]
sources:
  - title: "seaborn: visualising distributions"
    url: https://seaborn.pydata.org/tutorial/distributions.html
  - title: "Anscombe's quartet"
    url: https://en.wikipedia.org/wiki/Anscombe%27s_quartet
---

## Why this matters

Summaries hide things. Two datasets can have the same mean and SD but completely different shapes: one bell-shaped, one with two peaks, one with a long tail. Plotting the **distribution** first is the cheapest way to avoid wrong conclusions. (The **Data Visualisation and Dashboards** course covers chart design in depth.)

## The main distribution plots

| Plot | Shows | Use for |
|---|---|---|
| **Histogram** | Counts in bins | Shape of one numeric variable |
| **Density plot (KDE)** | Smoothed histogram | Comparing shapes of a few groups |
| **Box plot** | Median, quartiles, whiskers, outliers | Comparing many groups compactly |
| **Violin / strip plot** | Box plot plus shape / individual points | Small or multi-modal data |
| **ECDF** | Share of values ≤ x | Percentiles; comparing groups exactly |

In Python with seaborn:

```text
import seaborn as sns
sns.histplot(data=orders, x="delivery_min", bins=20)
sns.boxplot(data=orders, x="city", y="delivery_min")
sns.kdeplot(data=orders, x="delivery_min", hue="city", common_norm=False)
sns.ecdfplot(data=orders, x="delivery_min", hue="city")
```

## Reading shape

- **Symmetric** (bell-shaped): mean ≈ median.
- **Right-skewed** (long tail of large values: incomes, response times, order amounts): mean > median.
- **Left-skewed** (tail of small values: exam scores near a ceiling): mean < median.
- **Bimodal** (two peaks): often two different groups mixed together, such as weekday and weekend orders. Split them.
- **Outliers**: isolated points far from the rest.

A text histogram shows the idea without a plotting library:

```python
import random, statistics

random.seed(3)
times = [random.lognormvariate(3.6, 0.35) for _ in range(400)]        # right-skewed delivery times
mixed = [random.gauss(30, 4) for _ in range(200)] + [random.gauss(55, 5) for _ in range(200)]   # two groups

def text_hist(data, lo, hi, width=5):
    for start in range(lo, hi, width):
        n = sum(start <= x < start + width for x in data)
        print(f"{start:3}-{start + width:<3} {'#' * (n // 4)}")

print(f"skewed: mean {statistics.mean(times):.1f}, median {statistics.median(times):.1f}")
text_hist(times, 10, 90, 10)
print(f"\nbimodal: mean {statistics.mean(mixed):.1f} (a value almost nobody has), median {statistics.median(mixed):.1f}")
text_hist(mixed, 15, 75, 5)
```

```text
skewed: mean 39.3, median 36.5
 10-20  ##
 20-30  ########################
 30-40  #################################
 40-50  ####################
 50-60  ##########
 60-70  #####
 70-80  #
 80-90  

bimodal: mean 42.6 (a value almost nobody has), median 40.2
 15-20  
 20-25  ####
 25-30  ###################
 30-35  ####################
 35-40  #####
 40-45  #
 45-50  ######
 50-55  ##################
 55-60  #################
 60-65  ######
 65-70  #
 70-75
```

For the bimodal data, the mean of about 42 describes almost no one: half the orders take about 30 minutes and half about 55. The right response is to find what separates the groups (city, courier type, time of day) and summarise them separately.

## Comparing groups

Put groups on the **same axis scale**, side by side (box plots or ECDFs), and show sample sizes. With few points, show the points themselves (strip or swarm plot) instead of a box plot that implies more data than exists.

## Anscombe's quartet

Anscombe's four small datasets have the same means, variances, correlation and regression line, yet look completely different when plotted: one linear, one curved, one with an outlier, one driven by a single point. The lesson: **always plot your data.**

## Common mistakes

- **Summarising without plotting.**
- **Too few or too many histogram bins** (try several).
- **Different axis scales** when comparing groups.
- **Box plots for tiny samples** or bimodal data, hiding the shape.
- **Ignoring a second peak.**

## Try it

A histogram of daily orders shows two clear peaks, around 120 and 300. What would you check?

Possible answer: whether two kinds of days are mixed, for example weekdays and weekends, or days with and without a promotion. Plot the histogram split by day of week or promotion flag, and summarise the groups separately.

## Summary

- Histograms, density plots, box plots, violins and ECDFs show distributions; always plot before summarising.
- Read shape: symmetric, skewed, bimodal, outliers; skew separates mean and median, and bimodality signals mixed groups.
- Compare groups on the same scale with sample sizes shown.

## Key terms

- **Distribution:** How values of a variable are spread.
- **Histogram:** Counts of values in bins.
- **Box plot:** A plot of median, quartiles and outliers.
- **Bimodal:** Having two peaks.
- **ECDF:** Empirical cumulative distribution function.
