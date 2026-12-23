---
title: Why pandas
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain what pandas is for
  - Set up a notebook environment
  - Run a first analysis
skills: [pandas-data-wrangling]
sources:
  - title: "pandas: Getting started"
    url: https://pandas.pydata.org/docs/getting_started/index.html
  - title: "pandas 3.0 release notes"
    url: https://pandas.pydata.org/docs/whatsnew/v3.0.0.html
  - title: "Jupyter documentation"
    url: https://docs.jupyter.org/
---

## Why this matters

Spreadsheets are great until data has 500,000 rows, arrives every week, needs the same twenty cleaning steps each time, or must be combined with a database. **pandas** is Python's standard library for working with tables of data: it loads data from almost anywhere, cleans and reshapes it, computes summaries in one line, and makes every step repeatable. It's used by analysts, scientists, engineers and data teams worldwide, and it's the base for machine learning workflows.

## What pandas gives you

- **DataFrame**: a table with labelled columns of possibly different types (like a spreadsheet or SQL table) and an index for rows.
- **Series**: a single labelled column.
- Fast **vectorised** operations on whole columns (built on NumPy).
- Readers and writers for CSV, Excel, JSON, Parquet, SQL and more.
- Grouping, joining, reshaping, time series and plotting.

## Setting up

```text
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install pandas pyarrow matplotlib jupyterlab openpyxl
jupyter lab
```

Notebooks (JupyterLab, VS Code, Google Colab) are ideal for exploring: you run code cell by cell and see tables and charts inline. Production pipelines usually move the final code into scripts or modules (lesson 6.2). This course uses **pandas 3**, where text columns use a dedicated string type and **copy-on-write** is always on (lesson 2.1).

## A first analysis

A small shop's orders, analysed in a few lines:

```python
import io
import pandas as pd

csv = """order_id,date,city,category,quantity,unit_price
1001,2026-11-02,Moscow,Books,2,650
1002,2026-11-02,Kazan,Electronics,1,15990
1003,2026-11-03,Moscow,Electronics,1,4990
1004,2026-11-05,Novosibirsk,Books,5,420
1005,2026-11-07,Kazan,Home,3,1290
1006,2026-11-09,Moscow,Home,1,7800
1007,2026-11-12,Moscow,Books,1,980
1008,2026-11-15,Novosibirsk,Electronics,2,2490
"""
orders = pd.read_csv(io.StringIO(csv), parse_dates=["date"])   # usually pd.read_csv("orders.csv")
orders["revenue"] = orders["quantity"] * orders["unit_price"]   # a whole column at once

print(orders.head(3), "\n")
print("orders:", len(orders), "| total revenue:", f"{orders['revenue'].sum():,} ₽")
print("\nrevenue by city:\n", orders.groupby("city")["revenue"].sum().sort_values(ascending=False))
print("\naverage order value by category:\n", orders.groupby("category")["revenue"].mean().round(0))
```

```text
   order_id       date    city     category  quantity  unit_price  revenue
0      1001 2026-11-02  Moscow        Books         2         650     1300
1      1002 2026-11-02   Kazan  Electronics         1       15990    15990
2      1003 2026-11-03  Moscow  Electronics         1        4990     4990 

orders: 8 | total revenue: 42,010 ₽

revenue by city:
 city
Kazan          19860
Moscow         15070
Novosibirsk     7080
Name: revenue, dtype: int64

average order value by category:
 category
Books          1460.0
Electronics    8653.0
Home           5835.0
Name: revenue, dtype: float64
```

In a spreadsheet those summaries take several manual steps; in pandas they're code you can rerun next month on new data.

## pandas and its neighbours

- **NumPy**: arrays and numerical computing underneath pandas.
- **SQL**: databases are better for storing and querying huge shared data; pandas is better for flexible analysis in Python, often after a SQL query (lesson 1.3).
- **Polars** and **DuckDB**: newer, very fast engines for large data (lesson 6.1); the concepts you learn here transfer.
- **scikit-learn**, **statsmodels**, **matplotlib/seaborn**: modelling and charts built on DataFrames.

## Common mistakes

- **Looping over rows** with `for` instead of vectorised column operations.
- **Editing data by hand** in Excel before loading, so the analysis can't be reproduced.
- **Not checking what was loaded** (types, row counts, missing values).
- **Huge notebooks** with no structure and cells run out of order.

## Try it

Using the orders above, which pandas expression gives the number of orders per city?

Possible answer: `orders["city"].value_counts()` (Moscow 4, Kazan 2, Novosibirsk 2), or `orders.groupby("city").size()`.

## Summary

- pandas works with tables (DataFrames) and columns (Series) in Python, with fast vectorised operations.
- It loads data from many sources, cleans, transforms, aggregates and visualises it reproducibly.
- Work in notebooks to explore, then keep the final steps as rerunnable code.

## Key terms

- **pandas:** A Python library for tabular data analysis.
- **DataFrame:** A two-dimensional labelled table.
- **Series:** A one-dimensional labelled array (one column).
- **Vectorised operation:** An operation applied to a whole column at once.
- **Notebook:** An interactive document mixing code, output and text.
