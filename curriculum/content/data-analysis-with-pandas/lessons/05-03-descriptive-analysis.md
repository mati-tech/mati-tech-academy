---
title: Descriptive analysis
module: 5
position: 3
minutes: 35
objectives:
  - Summarise distributions
  - Compare groups
  - Compute correlations carefully
skills: [exploratory-data-analysis]
sources:
  - title: "pandas: DataFrame.describe"
    url: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.describe.html
  - title: "pandas: DataFrame.corr"
    url: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.corr.html
  - title: "Wikipedia: Simpson's paradox"
    url: https://en.wikipedia.org/wiki/Simpson%27s_paradox
---

## Why this matters

Before any modelling, analysts **describe**: what's typical, how spread out, how groups differ, which variables move together. Done well, descriptive analysis answers most business questions directly. Done carelessly, it produces misleading averages and false relationships. (The Statistics for Data Analysis course covers the theory; here we apply it with pandas.)

## Distributions: centre and spread

```python
import numpy as np
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

rng = np.random.default_rng(11)
n = 3000
df = pd.DataFrame({
    "channel": rng.choice(["web", "app"], n, p=[0.6, 0.4]),
    "new_customer": rng.random(n) < 0.35,
    "items": rng.poisson(2.2, n) + 1,
})
df["basket"] = (df["items"] * rng.lognormal(6.5, 0.45, n) * np.where(df["channel"] == "app", 1.12, 1.0)).round(-1)
df["delivery_days"] = rng.gamma(2.0, 1.2, n).round(1) + np.where(df["new_customer"], 0.4, 0)

print(df[["basket", "items", "delivery_days"]].describe(percentiles=[0.1, 0.5, 0.9]).round(1), "\n")
print(f"basket: mean {df['basket'].mean():,.0f} vs median {df['basket'].median():,.0f} ₽ (skew {df['basket'].skew():.2f})")
print(f"share of baskets over 5,000 ₽: {(df['basket'] > 5000).mean():.1%}")
```

```text
        basket   items  delivery_days
count   3000.0  3000.0         3000.0
mean    2413.4     3.1            2.5
std     1690.8     1.5            1.6
min      200.0     1.0            0.0
10%      740.0     1.0            0.8
50%     2000.0     3.0            2.2
90%     4461.0     5.0            4.7
max    15010.0    11.0           11.7 

basket: mean 2,413 vs median 2,000 ₽ (skew 1.79)
share of baskets over 5,000 ₽: 7.3%
```

For skewed data like money, the **mean** is pulled up by large values; report the **median** and percentiles (P10, P90) alongside it. `std` describes spread but is also sensitive to the tail; the interquartile range is more robust.

## Comparing groups

```python
import numpy as np
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

rng = np.random.default_rng(11)
n = 3000
df = pd.DataFrame({"channel": rng.choice(["web", "app"], n, p=[0.6, 0.4]), "new_customer": rng.random(n) < 0.35,
                   "items": rng.poisson(2.2, n) + 1})
df["basket"] = (df["items"] * rng.lognormal(6.5, 0.45, n) * np.where(df["channel"] == "app", 1.12, 1.0)).round(-1)

g = df.groupby("channel")["basket"].agg(orders="size", mean="mean", median="median", p90=lambda s: s.quantile(0.9)).round(0)
print(g, "\n")
lift = g.loc["app", "median"] / g.loc["web", "median"] - 1
print(f"app median basket is {lift:+.1%} vs web")
print("\nby channel and customer type (median basket):\n", df.pivot_table(index="new_customer", columns="channel", values="basket", aggfunc="median").round(0))
```

```text
         orders    mean  median     p90
channel                                
app        1171  2595.0  2110.0  4980.0
web        1829  2297.0  1930.0  4242.0 

app median basket is +9.3% vs web

by channel and customer type (median basket):
 channel          app     web
new_customer                
False         2110.0  1950.0
True          2100.0  1900.0
```

Before claiming a difference matters, check **group sizes**, look at the distributions (not only means), and test whether it could be noise (confidence intervals or tests from the Statistics course). Differences can also come from **composition**: if app users buy more items, the app "effect" may really be about item counts.

## Correlation, carefully

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(2)
n = 400
temp = rng.normal(5, 10, n)                                              # daily temperature, °C
icecream = 50 + 4 * temp + rng.normal(0, 25, n)
heating_calls = 80 - 3 * temp + rng.normal(0, 20, n)
noise = rng.normal(0, 1, n)
df = pd.DataFrame({"temp_c": temp, "icecream_sales": icecream, "heating_calls": heating_calls, "noise": noise})
print(df.corr().round(2), "\n")
print("ice cream vs heating calls:", round(df["icecream_sales"].corr(df["heating_calls"]), 2), "(both driven by temperature, not by each other)")

# Correlation only measures LINEAR association
x = np.linspace(-3, 3, 200)
print("y = x^2: Pearson", round(pd.Series(x).corr(pd.Series(x ** 2)), 2), "| Spearman on |x| vs y:", round(pd.Series(np.abs(x)).corr(pd.Series(x ** 2), method="spearman"), 2))
```

```text
                temp_c  icecream_sales  heating_calls  noise
temp_c            1.00            0.85          -0.84  -0.06
icecream_sales    0.85            1.00          -0.71  -0.09
heating_calls    -0.84           -0.71           1.00   0.04
noise            -0.06           -0.09           0.04   1.00 

ice cream vs heating calls: -0.71 (both driven by temperature, not by each other)
y = x^2: Pearson -0.0 | Spearman on |x| vs y: 1.0
```

- `df.corr()` gives Pearson correlations (linear); `method="spearman"` measures monotonic relationships and is robust to outliers.
- Correlation is **not causation**: ice cream sales and heating calls are strongly (negatively) correlated because temperature drives both.
- A perfect relationship can have zero correlation if it isn't linear (`y = x²`). Always plot.
- Aggregated data can reverse relationships (**Simpson's paradox**): compare within relevant subgroups.

## Common mistakes

- **Reporting only means** of skewed data.
- **Comparing groups of very different sizes** without saying so.
- **Causal language** from correlations ("app usage increases spending").
- **Not plotting** before computing correlations.
- **Ignoring composition effects** (mix of products, customer types).

## Try it

Average delivery time rose from 2.6 to 3.1 days this month. What would you check before reporting "delivery got slower"?

Possible answer: whether the mix changed (more orders to distant cities or more new customers, who take longer), by comparing medians and percentiles per city and customer type; whether a few extreme delays drive the mean (look at P90 and the distribution); whether the month is complete and comparable (holidays, partial data); and the number of orders behind each figure.

## Summary

- Describe distributions with median, percentiles and spread; means mislead for skewed data.
- Compare groups with sizes, medians and distributions, and watch composition effects.
- Use correlation (Pearson or Spearman) carefully: plot first, beware confounders and Simpson's paradox, and never infer causation from correlation alone.

## Key terms

- **Median / percentile:** Middle value / value below which a given percent of data falls.
- **Skewness:** Asymmetry of a distribution.
- **Pearson / Spearman correlation:** Linear / rank-based association.
- **Confounder:** A variable that influences both variables being compared.
- **Simpson's paradox:** A trend that reverses when data is split into groups.
