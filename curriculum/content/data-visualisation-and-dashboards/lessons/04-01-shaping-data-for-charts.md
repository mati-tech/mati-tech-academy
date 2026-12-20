---
title: Shaping data for charts
module: 4
position: 1
minutes: 30
objectives:
  - Aggregate, pivot and reshape data with pandas
  - Prepare tidy (long) data
  - Check data quality before charting
skills: [charting-with-python, dashboard-development]
sources:
  - title: "pandas: Reshaping and pivot tables"
    url: https://pandas.pydata.org/docs/user_guide/reshaping.html
  - title: "pandas: Group by: split-apply-combine"
    url: https://pandas.pydata.org/docs/user_guide/groupby.html
  - title: "Hadley Wickham: Tidy Data"
    url: https://www.jstatsoft.org/article/view/v059i10
---

## Why this matters

Most charting time goes into getting the data into the right shape: one row per order needs to become revenue per month per region; a wide spreadsheet with a column per month needs to become long data. And charts of dirty data (duplicates, missing days, wrong units) mislead with confidence. Shaping and checking data is part of visualisation.

## Aggregating and reshaping

```python
import pandas as pd

orders = pd.DataFrame({
    "order_id": [1, 2, 3, 4, 5, 6, 7, 7],                      # note the duplicate 7
    "date": pd.to_datetime(["2026-10-03", "2026-10-15", "2026-10-28", "2026-11-02",
                            "2026-11-09", "2026-11-20", "2026-11-25", "2026-11-25"]),
    "region": ["North", "South", "South", "North", "South", None, "North", "North"],
    "amount": [1200, 3400, 2100, 1800, 2600, 900, 1500, 1500],
})

# 1. Check quality first
print("duplicate order ids:", orders["order_id"].duplicated().sum())
print("missing regions:", orders["region"].isna().sum())
clean = orders.drop_duplicates("order_id").fillna({"region": "Unknown"})

# 2. Aggregate: revenue per month and region (tidy / long result)
clean["month"] = clean["date"].dt.to_period("M").astype(str)
long = clean.groupby(["month", "region"], as_index=False)["amount"].sum()
print(long.to_string(index=False))

# 3. Pivot to wide (handy for tables and some chart tools)
wide = long.pivot(index="month", columns="region", values="amount").fillna(0)
print(wide.to_string())

# 4. Melt wide back to long (what seaborn and Plotly prefer)
back = wide.reset_index().melt(id_vars="month", var_name="region", value_name="amount")
print(len(back), "rows in long format")
```

```text
duplicate order ids: 1
missing regions: 1
  month  region  amount
2026-10   North    1200
2026-10   South    5500
2026-11   North    3300
2026-11   South    2600
2026-11 Unknown     900
region    North   South  Unknown
month                           
2026-10  1200.0  5500.0      0.0
2026-11  3300.0  2600.0    900.0
6 rows in long format
```

Key tools: `groupby(...).agg(...)` (sum, mean, count, median, quantiles), `pivot` / `pivot_table` (long → wide, with aggregation), `melt` (wide → long), `merge` (join tables), `resample` (time periods, next lesson), `cut` / `qcut` (bins).

## Data-quality checks before charting

| Check | Why |
| --- | --- |
| Duplicates | Double-counted revenue |
| Missing values | Gaps, wrong averages; decide: drop, fill, or label "Unknown" |
| Units and currency | Rubles vs thousands vs dollars mixed |
| Date coverage | Missing days or an incomplete current month |
| Outliers and impossible values | Negative ages, test orders, 10,000% growth |
| Category spelling | "Moscow", "moscow ", "Москва" counted separately |
| Definitions | What exactly counts as an "active user" or "order"? |

Document every cleaning decision in the notebook or pipeline so others can reproduce and question it.

## Where to shape data

- Small to medium data: pandas (or Polars) in a notebook or script.
- Large data: aggregate in **SQL** in the database first (`GROUP BY month, region`) and bring only the summary to Python or the BI tool; this keeps dashboards fast.
- In BI tools: the data model (lesson 5.2) or a prepared view/table.

## Common mistakes

- **Charting raw data** without checking duplicates and gaps.
- **Silently dropping missing values.**
- **Aggregating in the chart tool** on millions of rows instead of in SQL.
- **Mixing units** in one series.

## Try it

A spreadsheet has one row per product and columns `Jan`, `Feb`, …, `Dec` with units sold. Write the pandas steps to make a line chart of total units per month and a chart of the top 5 products.

Possible answer: `long = df.melt(id_vars="product", var_name="month", value_name="units")`; make `month` an ordered categorical in calendar order; `long.groupby("month")["units"].sum().plot()` for the total; for the top 5, `top = long.groupby("product")["units"].sum().nlargest(5).index` then filter `long[long["product"].isin(top)]` and plot with `hue="product"` or small multiples.

## Summary

- Aggregate with groupby, reshape with pivot and melt; most chart libraries prefer long data.
- Check duplicates, missing values, units, coverage, outliers, spellings and definitions before charting.
- Aggregate large data in SQL first and document cleaning decisions.

## Key terms

- **Aggregation:** Summarising many rows into fewer (sum, mean, count).
- **Pivot:** Reshaping long data into wide.
- **Melt:** Reshaping wide data into long.
- **Data quality:** Accuracy, completeness and consistency of data.
- **Long format:** One row per observation and variable value.
