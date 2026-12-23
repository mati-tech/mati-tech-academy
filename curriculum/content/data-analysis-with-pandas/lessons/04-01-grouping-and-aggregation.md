---
title: Grouping and aggregation
module: 4
position: 1
minutes: 35
objectives:
  - Group by one or more keys
  - Aggregate with several functions
  - Use transform and filter on groups
skills: [pandas-data-wrangling]
sources:
  - title: "pandas: Group by: split-apply-combine"
    url: https://pandas.pydata.org/docs/user_guide/groupby.html
  - title: "Hadley Wickham: The Split-Apply-Combine Strategy for Data Analysis (2011)"
    url: https://doi.org/10.18637/jss.v040.i01
  - title: "pandas: Named aggregation"
    url: https://pandas.pydata.org/docs/user_guide/groupby.html#named-aggregation
---

## Why this matters

"Revenue by month and region", "average grade per course", "customers with more than three orders" — most business questions are about **groups**. `groupby` implements the **split-apply-combine** pattern: split rows into groups, apply a calculation to each, combine the results into a table.

## A dataset for this module

```python
import numpy as np
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

rng = np.random.default_rng(42)
n = 400
orders = pd.DataFrame({
    "order_id": np.arange(1, n + 1),
    "date": pd.Timestamp("2026-09-01") + pd.to_timedelta(rng.integers(0, 120, n), unit="D"),
    "city": rng.choice(["Moscow", "Saint Petersburg", "Kazan", "Novosibirsk"], n, p=[0.45, 0.25, 0.18, 0.12]),
    "category": rng.choice(["Books", "Electronics", "Home"], n, p=[0.5, 0.2, 0.3]),
    "customer_id": rng.integers(1, 120, n),
})
base = orders["category"].map({"Books": 900, "Electronics": 6500, "Home": 2200})
orders["revenue"] = (base * rng.lognormal(0, 0.4, n)).round(-1)

by_city = orders.groupby("city")["revenue"].agg(["count", "sum", "mean", "median"]).round(0).sort_values("sum", ascending=False)
print(by_city, "\n")

summary = orders.groupby(["city", "category"]).agg(            # named aggregation: clear output column names
    orders=("order_id", "count"),
    revenue=("revenue", "sum"),
    avg_order=("revenue", "mean"),
    customers=("customer_id", "nunique"),
).round(0)
print(summary.head(6), "\n")
print(summary.reset_index().query("city == 'Kazan'").to_string(index=False))
```

```text
                  count       sum    mean  median
city                                             
Moscow              176  427980.0  2432.0  1520.0
Saint Petersburg    107  271610.0  2538.0  1350.0
Kazan                74  174570.0  2359.0  1465.0
Novosibirsk          43   88390.0  2056.0  1220.0 

                    orders   revenue  avg_order  customers
city   category                                           
Kazan  Books            39   38650.0      991.0         36
       Electronics      13   82720.0     6363.0         13
       Home             22   53200.0     2418.0         21
Moscow Books            84   82320.0      980.0         58
       Electronics      25  175540.0     7022.0         24
       Home             67  170120.0     2539.0         55 

 city    category  orders  revenue  avg_order  customers
Kazan       Books      39  38650.0      991.0         36
Kazan Electronics      13  82720.0     6363.0         13
Kazan        Home      22  53200.0     2418.0         21
```

- Grouping by several keys gives a **MultiIndex**; `reset_index()` turns it back into ordinary columns (or use `as_index=False`).
- **Named aggregation** (`new_name=("column", "function")`) gives readable results; functions can be strings (`"sum"`, `"mean"`, `"nunique"`, `"first"`) or your own.
- `size()` counts rows per group including missing values; `count()` counts non-missing values per column.

## transform: group results back on every row

`transform` returns a result **aligned with the original rows**, perfect for shares, differences from the group average or ranks:

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
orders = pd.DataFrame({"city": rng.choice(["Moscow", "Kazan", "Novosibirsk"], 12), "revenue": rng.integers(500, 8000, 12) // 10 * 10})
orders["city_total"] = orders.groupby("city")["revenue"].transform("sum")
orders["share_of_city"] = (orders["revenue"] / orders["city_total"]).round(2)
orders["vs_city_avg"] = (orders["revenue"] - orders.groupby("city")["revenue"].transform("mean")).round(0)
print(orders.sort_values(["city", "revenue"], ascending=[True, False]).to_string(index=False), "\n")

# filter: keep whole groups that meet a condition
print("city totals:", orders.groupby("city")["revenue"].sum().to_dict())
big_cities = orders.groupby("city").filter(lambda g: g["revenue"].sum() > 20000)
print("cities kept by filter (total > 20,000):", sorted(big_cities["city"].unique()))
```

```text
       city  revenue  city_total  share_of_city  vs_city_avg
      Kazan     6390       18470           0.35       1772.0
      Kazan     5880       18470           0.32       1262.0
      Kazan     4340       18470           0.23       -278.0
      Kazan     1860       18470           0.10      -2758.0
     Moscow     6790       20330           0.33       1708.0
     Moscow     6010       20330           0.30        928.0
     Moscow     4250       20330           0.21       -832.0
     Moscow     3280       20330           0.16      -1802.0
Novosibirsk     7450       18980           0.39       2705.0
Novosibirsk     6200       18980           0.33       1455.0
Novosibirsk     3870       18980           0.20       -875.0
Novosibirsk     1460       18980           0.08      -3285.0 

city totals: {'Kazan': 18470, 'Moscow': 20330, 'Novosibirsk': 18980}
cities kept by filter (total > 20,000): ['Moscow']
```

## Customer-level questions

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(3)
weights = 1 / np.arange(1, 61) ** 1.1                                # a few customers order much more often (typical of shops)
orders = pd.DataFrame({"customer_id": rng.choice(np.arange(1, 61), 300, p=weights / weights.sum()),
                       "revenue": rng.integers(300, 9000, 300),
                       "date": pd.Timestamp("2026-06-01") + pd.to_timedelta(rng.integers(0, 200, 300), unit="D")})
customers = orders.groupby("customer_id").agg(orders=("revenue", "size"), total=("revenue", "sum"),
                                              first=("date", "min"), last=("date", "max"))
customers["days_active"] = (customers["last"] - customers["first"]).dt.days
print("customers:", len(customers), "| repeat customers (3+ orders):", int((customers["orders"] >= 3).sum()))
print("top 5% of customers bring", f"{customers['total'].nlargest(int(len(customers) * 0.05)).sum() / customers['total'].sum():.0%}", "of revenue")
print(customers.sort_values("total", ascending=False).head(3))
```

```text
customers: 46 | repeat customers (3+ orders): 24
top 5% of customers bring 34% of revenue
             orders   total      first       last  days_active
customer_id                                                   
1                66  319889 2026-06-03 2026-12-12          192
2                30  148028 2026-06-01 2026-12-14          196
3                27  107970 2026-06-08 2026-12-04          179
```

## Common mistakes

- **Aggregating the wrong column** or forgetting which rows were filtered first.
- **Averages of averages** (mean of city means ≠ overall mean when group sizes differ); compute from totals.
- **`count` vs `size` confusion** with missing values.
- **Forgetting `reset_index`** before merging or exporting.
- **Using `apply` for simple aggregations** that built-in functions do faster.

## Try it

Compute, per category, the share of total revenue and the average number of items per order (assuming an `items` column).

Possible answer: `g = orders.groupby("category").agg(revenue=("revenue", "sum"), avg_items=("items", "mean"))` then `g["share"] = g["revenue"] / g["revenue"].sum()`, sorted by `share` descending.

## Summary

- `groupby` splits rows by keys, applies aggregations and combines results; use named aggregation for clear columns.
- `transform` returns group results aligned to each row (shares, differences); `filter` keeps whole groups.
- Watch out for averages of averages, `count` versus `size`, and MultiIndex results.

## Key terms

- **Split-apply-combine:** Splitting data into groups, computing on each, combining results.
- **Aggregation:** Reducing a group to summary values.
- **Named aggregation:** Specifying output names with (column, function) pairs.
- **transform:** Group computation broadcast back to original rows.
- **MultiIndex:** An index with several levels.
