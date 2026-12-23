---
title: Performance and large data
module: 6
position: 1
minutes: 30
objectives:
  - Use efficient dtypes
  - Avoid slow loops
  - Know when to use Polars, DuckDB or chunks
skills: [pandas-data-wrangling]
sources:
  - title: "pandas: Scaling to large datasets"
    url: https://pandas.pydata.org/docs/user_guide/scale.html
  - title: "pandas: Enhancing performance"
    url: https://pandas.pydata.org/docs/user_guide/enhancingperf.html
  - title: "Polars user guide"
    url: https://docs.pola.rs/
---

## Why this matters

pandas holds data in memory and typically needs several times the file size in RAM. A 2 GB CSV can exhaust a laptop, and a few slow patterns make analyses take minutes instead of seconds. Knowing the cheap fixes (better dtypes, vectorisation, reading less) and when to switch tools keeps work fast.

## Memory: dtypes matter

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
n = 1_000_000
df = pd.DataFrame({
    "order_id": np.arange(n, dtype="int64"),
    "city": rng.choice(["Moscow", "Saint Petersburg", "Kazan", "Novosibirsk", "Yekaterinburg"], n).astype(object),
    "status": rng.choice(["paid", "refunded", "pending"], n, p=[0.9, 0.04, 0.06]).astype(object),
    "qty": rng.integers(1, 20, n, dtype="int64"),
    "price": rng.uniform(100, 20000, n).round(2),
})
def mb(d): return d.memory_usage(deep=True).sum() / 1e6
print(f"as loaded (object text, int64): {mb(df):6.1f} MB")

slim = df.astype({"city": "category", "status": "category", "qty": "int8", "order_id": "int32", "price": "float32"})
print(f"category + smaller numbers:     {mb(slim):6.1f} MB")
print("per column (MB):", (slim.memory_usage(deep=True) / 1e6).round(1).to_dict())

import time
for name, d in [("object", df), ("category", slim)]:
    t = time.perf_counter(); d.groupby("city", observed=True)["price"].sum(); print(f"groupby on {name:8} city: {(time.perf_counter() - t) * 1000:5.1f} ms")
```

```text
as loaded (object text, int64):  136.5 MB
category + smaller numbers:       11.0 MB
per column (MB): {'Index': 0.0, 'order_id': 4.0, 'city': 1.0, 'status': 1.0, 'qty': 1.0, 'price': 4.0}
groupby on object   city:  53.5 ms
groupby on category city:  11.3 ms
```

- Text with few distinct values → `category`.
- Integers → the smallest safe type (`int8`: −128..127, `int16`, `int32`); use `pd.to_numeric(s, downcast="integer")`.
- `float32` halves memory if the precision (about 7 significant digits) is enough; keep money calculations in `float64` or integer kopecks.
- In pandas 3, text columns already use the efficient `str` dtype (backed by PyArrow when installed), which helps a lot compared with older `object` columns.

## Read less

- `usecols=[...]` and `dtype={...}` in `read_csv`; filter in SQL before loading.
- Parquet files read only the columns you ask for and keep dtypes.
- Process files that don't fit in memory in **chunks**:

```text
totals = None
for chunk in pd.read_csv("orders_2026.csv", usecols=["city", "revenue"], dtype={"city": "category"}, chunksize=500_000):
    part = chunk.groupby("city", observed=True)["revenue"].sum()
    totals = part if totals is None else totals.add(part, fill_value=0)
```

## Speed: avoid Python loops

Order of preference: built-in vectorised methods (`sum`, `groupby`, `merge`, `.str`, `np.where`) → NumPy operations → `apply` → explicit loops (`iterrows` is the slowest). Lesson 2.2 showed `apply(axis=1)` being several hundred times slower than vectorised arithmetic. Other tips: avoid growing DataFrames row by row (collect rows in a list, build once), use `merge` instead of lookups in loops, and `query`/`eval` for big expressions.

## When to use other tools

| Situation | Option |
|---|---|
| Data much bigger than RAM, SQL-style analysis on files | **DuckDB**: SQL over CSV/Parquet, very fast, returns pandas DataFrames |
| Large data, multi-core speed, lazy query optimisation | **Polars**: DataFrame library in Rust with a similar mental model |
| Data already in a warehouse | Run SQL there (PostgreSQL, ClickHouse, BigQuery) |
| Cluster-scale data | Spark, Dask |

```text
import duckdb
df = duckdb.sql("SELECT city, SUM(revenue) AS revenue FROM 'exports/*.parquet' GROUP BY city").df()

import polars as pl
pl.scan_parquet("exports/*.parquet").group_by("city").agg(pl.col("revenue").sum()).collect()
```

## Common mistakes

- **Loading every column** of a huge file.
- **`object` dtype for repeated labels.**
- **`iterrows` and growing DataFrames in loops.**
- **`float32` for money** that must add up exactly.
- **Fighting pandas for big data** when DuckDB, Polars or the database would be simpler.

## Try it

A 6 GB CSV of web logs has 20 columns; you need daily visits per country for 2026. Plan the approach.

Possible answer: read only `timestamp` and `country` with `usecols`, `country` as `category`, in chunks, filtering 2026 per chunk and aggregating counts by date and country before combining; or, more simply, run DuckDB: `SELECT date_trunc('day', timestamp) AS day, country, COUNT(*) FROM 'logs.csv' WHERE timestamp >= '2026-01-01' GROUP BY ALL`, and convert the small result to pandas. Converting the CSV to Parquet once speeds up later analyses.

## Summary

- Choose efficient dtypes (category, smaller integers) to cut memory and speed up grouping.
- Read only what you need, use Parquet, and process huge files in chunks.
- Prefer vectorised operations; switch to DuckDB, Polars or the database for data beyond pandas' comfort zone.

## Key terms

- **Memory usage (deep):** Actual bytes including text contents.
- **Downcasting:** Converting to smaller numeric types.
- **Chunking:** Processing a file in parts.
- **DuckDB:** An in-process analytical SQL database.
- **Polars:** A fast DataFrame library with lazy execution.
