---
title: Reshaping data
module: 4
position: 3
minutes: 30
objectives:
  - Pivot and pivot tables
  - Melt wide data to long
  - Use crosstab
skills: [pandas-data-wrangling]
sources:
  - title: "pandas: Reshaping and pivot tables"
    url: https://pandas.pydata.org/docs/user_guide/reshaping.html
  - title: "Hadley Wickham: Tidy Data (2014)"
    url: https://doi.org/10.18637/jss.v059.i10
  - title: "pandas: crosstab"
    url: https://pandas.pydata.org/docs/reference/api/pandas.crosstab.html
---

## Why this matters

The same data can be **long** (one row per observation: city, month, revenue) or **wide** (one row per city, one column per month). Analysis and plotting tools mostly want long, "tidy" data; reports and humans often prefer wide tables. Moving between them is a daily task.

## Tidy data

In **tidy** data (Hadley Wickham): each variable is a column, each observation is a row, each value is a cell. Exports from spreadsheets are often wide ("Jan", "Feb", "Mar" columns), which makes "revenue by month" hard to compute until you **melt** it.

## melt: wide to long

```python
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

wide = pd.DataFrame({"city": ["Moscow", "Kazan", "Novosibirsk"],
                     "2026-09": [410, 160, 95], "2026-10": [455, 171, 102], "2026-11": [520, 190, 99]})   # thousand roubles
long = wide.melt(id_vars="city", var_name="month", value_name="revenue_k")
long["month"] = pd.to_datetime(long["month"])
print(long.sort_values(["city", "month"]).to_string(index=False), "\n")
print("monthly totals:", long.groupby(long["month"].dt.strftime("%Y-%m"))["revenue_k"].sum().to_dict())
print("growth Sep->Nov:", (long.pivot(index="city", columns="month", values="revenue_k").pipe(lambda t: t.iloc[:, -1] / t.iloc[:, 0] - 1) * 100).round(1).to_dict())
```

```text
       city      month  revenue_k
      Kazan 2026-09-01        160
      Kazan 2026-10-01        171
      Kazan 2026-11-01        190
     Moscow 2026-09-01        410
     Moscow 2026-10-01        455
     Moscow 2026-11-01        520
Novosibirsk 2026-09-01         95
Novosibirsk 2026-10-01        102
Novosibirsk 2026-11-01         99 

monthly totals: {'2026-09': 665, '2026-10': 728, '2026-11': 809}
growth Sep->Nov: {'Kazan': 18.8, 'Moscow': 26.8, 'Novosibirsk': 4.2}
```

## pivot and pivot_table: long to wide

`pivot` reshapes when each (index, column) pair is unique; `pivot_table` **aggregates** duplicates (like an Excel pivot table):

```python
import numpy as np
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

rng = np.random.default_rng(42)
sales = pd.DataFrame({"city": rng.choice(["Moscow", "Kazan", "Novosibirsk"], 300, p=[0.5, 0.3, 0.2]),
                      "category": rng.choice(["Books", "Electronics", "Home"], 300, p=[0.5, 0.2, 0.3]),
                      "channel": rng.choice(["web", "app"], 300), "revenue": rng.integers(300, 9000, 300)})
table = pd.pivot_table(sales, index="city", columns="category", values="revenue", aggfunc="sum", margins=True, margins_name="Total")
print(table, "\n")
print(pd.pivot_table(sales, index=["city", "channel"], columns="category", values="revenue", aggfunc="mean").round(0), "\n")

# crosstab: counts (or shares) of combinations
print(pd.crosstab(sales["city"], sales["channel"], normalize="index").round(2))
```

```text
category      Books  Electronics    Home    Total
city                                             
Kazan        174636        79919  162767   417322
Moscow       358033       166856  181801   706690
Novosibirsk  143791        45124   65336   254251
Total        676460       291899  409904  1378263 

category              Books  Electronics    Home
city        channel                             
Kazan       app      5479.0       5500.0  4738.0
            web      4149.0       2769.0  5166.0
Moscow      app      5022.0       4821.0  4746.0
            web      4248.0       4167.0  4396.0
Novosibirsk app      3905.0       4254.0  4640.0
            web      5082.0       6839.0  4107.0 

channel       app   web
city                   
Kazan        0.53  0.47
Moscow       0.45  0.55
Novosibirsk  0.56  0.44
```

`stack()` and `unstack()` move index levels to columns and back, useful after multi-key `groupby` (`orders.groupby(["city", "category"])["revenue"].sum().unstack()` gives the same wide table as `pivot_table`).

## Which shape when?

| Task | Shape |
|---|---|
| Grouping, filtering, joining, plotting with seaborn | Long |
| Reports, comparisons across columns, heatmaps | Wide |
| Machine learning features (one row per entity) | Wide per entity |
| Storing in databases | Long (normalised) |

## Common mistakes

- **`pivot` on duplicate pairs** ("Index contains duplicate entries"): use `pivot_table` with an aggregation.
- **Month columns as text** after melting, sorting "2026-10" correctly by accident but "Oct" wrongly.
- **Forgetting margins** in report tables, or including them in further calculations.
- **Analysing wide data with loops** over columns instead of melting.

## Try it

A file has columns `student, math_2025, math_2026, physics_2025, physics_2026`. Reshape it to `student, subject, year, score`.

Possible answer: `long = df.melt(id_vars="student", var_name="subject_year", value_name="score")`, then `long[["subject", "year"]] = long["subject_year"].str.split("_", expand=True)` and `long["year"] = long["year"].astype(int)`, dropping `subject_year`. (`pd.wide_to_long` can also do this.)

## Summary

- Tidy (long) data has one observation per row and suits analysis; wide data suits reports.
- `melt` goes wide to long; `pivot` and `pivot_table` (with aggregation and margins) go long to wide; `crosstab` counts combinations.
- `stack`/`unstack` move index levels; choose the shape that fits the task.

## Key terms

- **Tidy data:** Variables in columns, observations in rows.
- **melt:** Unpivots wide columns into rows.
- **pivot / pivot_table:** Reshapes long data into a wide table (with aggregation for pivot_table).
- **crosstab:** A frequency table of two or more factors.
- **stack / unstack:** Moving levels between index and columns.
