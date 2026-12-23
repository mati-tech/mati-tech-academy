---
title: Creating and transforming columns
module: 2
position: 2
minutes: 35
objectives:
  - Compute new columns with vectorised operations
  - Use string and category methods
  - Apply functions and map values
skills: [pandas-data-wrangling]
sources:
  - title: "pandas: Working with text data"
    url: https://pandas.pydata.org/docs/user_guide/text.html
  - title: "pandas: Categorical data"
    url: https://pandas.pydata.org/docs/user_guide/categorical.html
  - title: "pandas: DataFrame.assign"
    url: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.assign.html
---

## Why this matters

Raw data rarely has the columns you need: revenue must be computed, VAT added, names split, emails normalised, ages turned into age bands, codes mapped to names. Doing this with **vectorised** column operations is short, fast and readable; doing it with row loops is slow and error-prone.

## Arithmetic and conditions

```python
import numpy as np
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

items = pd.DataFrame({
    "sku": ["bk-001", "EL-204", "el-310", "hm-077", "BK-019"],
    "title": ["  Dead Souls ", "USB-C Charger 65W", "Wireless Mouse", "Ceramic Mug", "War and Peace (2 vols)"],
    "price": [650.0, 2490.0, 1190.0, 390.0, 1450.0],
    "qty": [3, 1, 2, 6, 1],
    "customer_email": ["Anna.P@Mail.RU", "ivan@example.com ", "LEILA@yandex.ru", "timur@example.com", "anna.p@mail.ru"],
})

items = items.assign(
    revenue=items["price"] * items["qty"],
    vat=lambda d: (d["revenue"] * 20 / 120).round(2),              # VAT included in price at 20%
    size=lambda d: np.where(d["revenue"] >= 2000, "large", "small"),
)
items["band"] = pd.cut(items["price"], bins=[0, 500, 1500, np.inf], labels=["budget", "mid", "premium"])
print(items[["sku", "revenue", "vat", "size", "band"]], "\n")

# Strings: the .str accessor works on whole columns
items["sku"] = items["sku"].str.upper()
items["category"] = items["sku"].str[:2].map({"BK": "Books", "EL": "Electronics", "HM": "Home"})
items["title"] = items["title"].str.strip()
items["email"] = items["customer_email"].str.strip().str.lower()
items["domain"] = items["email"].str.split("@").str[1]
items["volumes"] = items["title"].str.extract(r"\((\d+) vols?\)", expand=False).astype("Int64")
print(items[["sku", "category", "title", "email", "domain", "volumes"]])
print("\ndistinct customers:", items["email"].nunique(), "of", len(items), "rows")
```

```text
      sku  revenue     vat   size     band
0  bk-001   1950.0  325.00  small      mid
1  EL-204   2490.0  415.00  large  premium
2  el-310   2380.0  396.67  large      mid
3  hm-077   2340.0  390.00  large   budget
4  BK-019   1450.0  241.67  small      mid 

      sku     category                   title              email       domain  volumes
0  BK-001        Books              Dead Souls     anna.p@mail.ru      mail.ru     <NA>
1  EL-204  Electronics       USB-C Charger 65W   ivan@example.com  example.com     <NA>
2  EL-310  Electronics          Wireless Mouse    leila@yandex.ru    yandex.ru     <NA>
3  HM-077         Home             Ceramic Mug  timur@example.com  example.com     <NA>
4  BK-019        Books  War and Peace (2 vols)     anna.p@mail.ru      mail.ru        2

distinct customers: 4 of 5 rows
```

- `assign` adds several columns in one chainable step; a `lambda d:` sees columns created earlier in the same call.
- `np.where(cond, a, b)` for two outcomes; `np.select([conds], [choices], default)` for several; `pd.cut` for numeric bins (and `pd.qcut` for quantile bins).
- `.str` methods: `strip`, `lower`, `upper`, `contains`, `startswith`, `replace` (with regex), `split`, `extract`, `len`, `slice`.
- `map` with a dictionary translates codes; unmapped values become missing, which is a useful signal of unexpected codes.

## apply, and when to avoid it

`df.apply(func, axis=1)` runs a Python function for **each row**. It's flexible but slow (a Python loop in disguise). Use vectorised operations whenever possible and keep `apply` for genuinely row-wise logic that can't be expressed with columns:

```python
import time
import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
df = pd.DataFrame({"price": rng.uniform(100, 5000, 200_000).round(2), "qty": rng.integers(1, 10, 200_000)})

t = time.perf_counter(); a = df.apply(lambda r: r["price"] * r["qty"], axis=1); slow = time.perf_counter() - t
t = time.perf_counter(); b = df["price"] * df["qty"]; fast = time.perf_counter() - t
print(f"apply row by row: {slow:.2f} s | vectorised: {fast * 1000:.1f} ms | same result: {np.allclose(a, b)} | {slow / fast:,.0f}x faster")
```

```text
apply row by row: 0.82 s | vectorised: 1.2 ms | same result: True | 695x faster
```

## Categories

Columns with few distinct values (city, status, category) can use the `category` dtype: less memory and faster grouping, plus an optional **order** (`pd.CategoricalDtype(["low", "medium", "high"], ordered=True)`) so sorting and comparisons follow business meaning rather than alphabetical order.

## Common mistakes

- **Row loops or `apply`** for simple arithmetic.
- **Forgetting `.str`** (`df["email"].lower()` fails).
- **Unmapped codes** silently becoming missing without checking.
- **Overwriting raw columns** before you're sure the transformation is right (keep the original, add a new column).
- **Integer division and rounding surprises** with money (round at the end; consider integer kopecks for exact sums).

## Try it

Add a column `delivery` that is "free" for revenue of 3,000 or more, "reduced" from 1,000 to 2,999 and "standard" otherwise.

Possible answer: `items["delivery"] = np.select([items["revenue"] >= 3000, items["revenue"] >= 1000], ["free", "reduced"], default="standard")`, since conditions are checked in order; or `pd.cut(items["revenue"], [0, 1000, 3000, np.inf], right=False, labels=["standard", "reduced", "free"])`.

## Summary

- Create columns with vectorised arithmetic, `assign`, `np.where`/`np.select` and `pd.cut`.
- Clean and parse text with `.str` methods and translate codes with `map`.
- Avoid `apply(axis=1)` for anything vectorisable; use categories for repeated labels.

## Key terms

- **Vectorisation:** Operating on whole arrays at once.
- **assign:** Adds or replaces columns, returning a new DataFrame.
- **.str accessor:** String methods for text columns.
- **map:** Replaces values using a dictionary or function.
- **pd.cut:** Converts numbers into labelled intervals.
