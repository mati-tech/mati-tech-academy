---
title: Descriptive statistics
module: 1
position: 2
minutes: 30
objectives:
  - Compute measures of centre and spread
  - Choose robust measures for skewed data
  - Summarise data with pandas
skills: [descriptive-statistics-probability]
sources:
  - title: "pandas: descriptive statistics"
    url: https://pandas.pydata.org/docs/user_guide/basics.html#descriptive-statistics
  - title: "OpenIntro Statistics, chapter 2"
    url: https://www.openintro.org/book/os/
---

## Why this matters

Before any modelling, you need to know what the data looks like: typical values, how much they vary, and whether a few extreme values dominate. The right summary tells the truth in one line; the wrong one (an average salary pulled up by a few executives) misleads.

## Centre

- **Mean**: sum ÷ count. Uses every value; sensitive to outliers.
- **Median**: the middle value when sorted. Robust to outliers; better for skewed data such as incomes, prices and response times.
- **Mode**: the most common value; useful for categories.

## Spread

- **Range**: max − min (very sensitive to outliers).
- **Variance** and **standard deviation (SD)**: the typical squared / plain distance from the mean. The sample formula divides by n − 1.
- **Interquartile range (IQR)**: Q3 − Q1, the spread of the middle 50%. Robust.
- **Percentiles**: the 90th percentile response time means 90% of requests are faster.

For roughly bell-shaped data, about 68% of values lie within 1 SD of the mean and 95% within 2 SD.

```python
import pandas as pd

orders = pd.DataFrame({
    "city": ["Moscow", "Moscow", "Kazan", "Kazan", "Moscow", "Perm", "Kazan", "Moscow", "Perm", "Moscow"],
    "amount": [1200, 950, 780, 1100, 1350, 640, 890, 1020, 720, 48000],   # one corporate order
    "delivery_min": [35, 42, 51, 47, 38, 60, 55, 40, 58, 44],
})
a = orders["amount"]
print(f"amount: mean {a.mean():.0f}, median {a.median():.0f}, SD {a.std():.0f}, IQR {a.quantile(.75) - a.quantile(.25):.0f}")
print(f"without the corporate order: mean {a[a < 10000].mean():.0f}, median {a[a < 10000].median():.0f}")
print()
print(orders.groupby("city")["delivery_min"].agg(["count", "mean", "median", "std"]).round(1))
print()
print(orders["delivery_min"].describe().round(1).to_string())
```

```text
amount: mean 5665, median 985, SD 14877, IQR 368
without the corporate order: mean 961, median 950

        count  mean  median  std
city                            
Kazan       3  51.0    51.0  4.0
Moscow      5  39.8    40.0  3.5
Perm        2  59.0    59.0  1.4

count    10.0
mean     47.0
std       8.7
min      35.0
25%      40.5
50%      45.5
75%      54.0
max      60.0
```

One 48 000-rouble order more than quintuples the mean amount, while the median hardly moves. Reporting "average order: 5 665 roubles" would badly misdescribe typical customers. When data is skewed or has outliers, report the **median and IQR** (and investigate the outlier: an error, or a different kind of customer?).

## Outliers

A common rule flags values below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR. Never delete outliers automatically: check whether they're **errors** (a typo, a test order) or **real** (a big customer). Report what you did with them.

## Summaries for categories

For categorical variables, use **counts** and **proportions** (`value_counts(normalize=True)` in pandas), and cross-tabulations for two variables (lesson 5.1).

## Common mistakes

- **Mean for skewed data** (salaries, house prices, waiting times).
- **SD without the mean**, or summaries without the count.
- **Deleting outliers without checking.**
- **Too many decimal places** (12.3456789 minutes).
- **Averaging across groups of very different sizes** without thinking.

## Try it

Response times (ms) for an API: 110, 120, 115, 130, 125, 118, 2400. Which centre and spread would you report, and why?

Possible answer: the median (120 ms) with the IQR, plus the 95th or 99th percentile to show the slow tail. The mean (about 445 ms) is dominated by the single 2.4-second request, which should also be investigated separately.

## Summary

- Centre: mean (sensitive), median (robust), mode (categories); spread: SD and variance, IQR and percentiles.
- Skewed data and outliers call for median and IQR; investigate outliers instead of deleting them.
- pandas `describe`, `groupby().agg()` and `value_counts()` produce quick, reliable summaries.

## Key terms

- **Mean / median / mode:** Average / middle value / most common value.
- **Standard deviation:** Typical distance of values from the mean.
- **Interquartile range:** Spread of the middle 50%.
- **Percentile:** The value below which a given percentage of data falls.
- **Outlier:** A value far from the rest.
- **Skewed distribution:** One with a long tail on one side.
