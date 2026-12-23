---
title: Selecting and filtering
module: 2
position: 1
minutes: 35
objectives:
  - Select columns and rows with loc and iloc
  - Filter with boolean conditions and query
  - Avoid chained assignment problems
skills: [pandas-data-wrangling]
sources:
  - title: "pandas: Indexing and selecting data"
    url: https://pandas.pydata.org/docs/user_guide/indexing.html
  - title: "pandas: Copy-on-Write"
    url: https://pandas.pydata.org/docs/user_guide/copy_on_write.html
  - title: "pandas: DataFrame.query"
    url: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.query.html
---

## Why this matters

Most analysis questions start with "only the rows where..." and "just these columns". pandas has several ways to select data, and mixing them up gives wrong rows, confusing errors or (in older code) the infamous `SettingWithCopyWarning`. Learn the explicit tools, `loc` and `iloc`, and boolean masks.

## Columns

```python
import pandas as pd

orders = pd.DataFrame({
    "order_id": [1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008],
    "city": ["Moscow", "Kazan", "Moscow", "Novosibirsk", "Kazan", "Moscow", "Moscow", "Novosibirsk"],
    "category": ["Books", "Electronics", "Electronics", "Books", "Home", "Home", "Books", "Electronics"],
    "quantity": [2, 1, 1, 5, 3, 1, 1, 2],
    "revenue": [1300, 15990, 4990, 2100, 3870, 7800, 980, 4980],
    "status": ["paid", "paid", "refunded", "paid", "paid", "pending", "paid", "paid"],
}).set_index("order_id")

print(orders["revenue"].head(3), "\n")              # one column -> Series
print(orders[["city", "revenue"]].head(3), "\n")    # list of columns -> DataFrame

# loc: by LABEL (index labels and column names), slices include the end
print(orders.loc[1003, "city"], "|", orders.loc[1002:1004, ["city", "status"]].to_dict("index"))
# iloc: by POSITION, slices exclude the end like Python lists
print(orders.iloc[0, 0], "|", orders.iloc[-2:, :2].to_dict("index"))
```

```text
order_id
1001     1300
1002    15990
1003     4990
Name: revenue, dtype: int64 

            city  revenue
order_id                 
1001      Moscow     1300
1002       Kazan    15990
1003      Moscow     4990 

Moscow | {1002: {'city': 'Kazan', 'status': 'paid'}, 1003: {'city': 'Moscow', 'status': 'refunded'}, 1004: {'city': 'Novosibirsk', 'status': 'paid'}}
Moscow | {1007: {'city': 'Moscow', 'category': 'Books'}, 1008: {'city': 'Novosibirsk', 'category': 'Electronics'}}
```

## Boolean filtering

A comparison on a column produces a **boolean mask**; indexing with it keeps rows where it's `True`. Combine conditions with `&` (and), `|` (or) and `~` (not), each condition in parentheses:

```python
import pandas as pd

orders = pd.DataFrame({
    "order_id": [1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008],
    "city": ["Moscow", "Kazan", "Moscow", "Novosibirsk", "Kazan", "Moscow", "Moscow", "Novosibirsk"],
    "category": ["Books", "Electronics", "Electronics", "Books", "Home", "Home", "Books", "Electronics"],
    "revenue": [1300, 15990, 4990, 2100, 3870, 7800, 980, 4980],
    "status": ["paid", "paid", "refunded", "paid", "paid", "pending", "paid", "paid"],
})

paid = orders["status"] == "paid"
print("mask:", paid.tolist())
big_paid = orders[paid & (orders["revenue"] > 3000)]
print(big_paid[["order_id", "city", "revenue"]], "\n")

print(orders[orders["city"].isin(["Kazan", "Novosibirsk"]) & ~orders["category"].eq("Home")]["order_id"].tolist())
print(orders.query("status == 'paid' and revenue.between(2000, 6000)")["order_id"].tolist())
min_rev = 5000
print(orders.query("revenue >= @min_rev")["order_id"].tolist(), "\n")      # @ refers to Python variables

# Select rows AND columns in one loc call
print(orders.loc[orders["category"] == "Books", ["order_id", "revenue"]])
```

```text
mask: [True, True, False, True, True, False, True, True]
   order_id         city  revenue
1      1002        Kazan    15990
4      1005        Kazan     3870
7      1008  Novosibirsk     4980 

[1002, 1004, 1008]
[1004, 1005, 1008]
[1002, 1006] 

   order_id  revenue
0      1001     1300
3      1004     2100
6      1007      980
```

Python's `and`/`or` don't work element-wise on Series (they raise "truth value of a Series is ambiguous"); use `&`, `|`, `~`. Useful helpers: `isin`, `between`, `str.contains`, `isna`/`notna`.

## Changing values safely: copy-on-write

In pandas 3, **copy-on-write** is always on: every selection behaves like a copy, so modifying it never silently changes the original, and **chained assignment** (`df[mask]["col"] = value`) does nothing. Modify the original with a single `loc`:

```python
import pandas as pd

df = pd.DataFrame({"city": ["Moscow", "Kazan", "Moscow"], "discount": [0, 0, 0]})
df[df["city"] == "Moscow"]["discount"] = 10            # chained assignment: has no effect in pandas 3
print("after chained assignment:", df["discount"].tolist())
df.loc[df["city"] == "Moscow", "discount"] = 10         # one loc call: updates the original
print("after loc assignment:    ", df["discount"].tolist())

subset = df[df["city"] == "Kazan"]
subset.loc[:, "discount"] = 5                           # changes only the subset (a separate object)
print("original unchanged:      ", df["discount"].tolist(), "| subset:", subset["discount"].tolist())
```

```text
after chained assignment: [0, 0, 0]
after loc assignment:     [10, 0, 10]
original unchanged:       [10, 0, 10] | subset: [5]
```

## Common mistakes

- **`and`/`or` instead of `&`/`|`**, or missing parentheses around conditions.
- **Chained assignment** expecting the original to change.
- **Mixing `loc` (labels) and `iloc` (positions)**, especially after filtering, when labels are no longer 0..n.
- **`loc` slice ends** being inclusive, unlike Python.
- **Comparing to the wrong type** (`df["year"] == "2026"` when the column is numeric).

## Try it

Select order IDs and revenue for paid electronics orders outside Moscow with revenue over 4,000.

Possible answer: `orders.loc[(orders["status"] == "paid") & (orders["category"] == "Electronics") & (orders["city"] != "Moscow") & (orders["revenue"] > 4000), ["order_id", "revenue"]]`, which returns orders 1002 (15,990) and 1008 (4,980); or the same with `query("status == 'paid' and category == 'Electronics' and city != 'Moscow' and revenue > 4000")`.

## Summary

- Select columns with `df["col"]` or `df[["a", "b"]]`; rows and columns with `loc` (labels) and `iloc` (positions).
- Filter with boolean masks combined by `&`, `|`, `~`, or with `query`.
- With copy-on-write, assign through one `loc` call; selections never modify the original.

## Key terms

- **loc / iloc:** Label-based / position-based selection.
- **Boolean mask:** A Series of True/False used to filter rows.
- **query:** Filtering with a string expression.
- **Copy-on-write:** Selections behave as copies until modified, protecting the original.
- **Chained assignment:** Assigning through two indexing steps, which doesn't modify the original.
