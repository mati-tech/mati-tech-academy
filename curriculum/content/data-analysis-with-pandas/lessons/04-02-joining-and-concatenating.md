---
title: Joining and concatenating
module: 4
position: 2
minutes: 35
objectives:
  - Merge DataFrames with different join types
  - Validate joins
  - Concatenate datasets
skills: [pandas-data-wrangling]
sources:
  - title: "pandas: Merge, join, concatenate and compare"
    url: https://pandas.pydata.org/docs/user_guide/merging.html
  - title: "pandas: merge_asof"
    url: https://pandas.pydata.org/docs/reference/api/pandas.merge_asof.html
  - title: "pandas: comparison with SQL"
    url: https://pandas.pydata.org/docs/getting_started/comparison/comparison_with_sql.html
---

## Why this matters

Useful answers usually need several tables: orders with customer details, sales with product categories, this month's file with last month's. Joins are also where analyses most often go silently wrong: duplicated rows inflate totals, unmatched keys drop data, and nobody notices.

## merge

`pd.merge` (or `df.merge`) joins tables on key columns, like SQL `JOIN`:

```python
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

orders = pd.DataFrame({"order_id": [1, 2, 3, 4, 5], "customer_id": [10, 11, 10, 13, 14], "total": [1300, 4990, 980, 2100, 750]})
customers = pd.DataFrame({"customer_id": [10, 11, 12, 13], "name": ["Anna", "Ivan", "Leila", "Timur"],
                          "city": ["Moscow", "Kazan", "Moscow", "Novosibirsk"]})

for how in ["inner", "left", "right", "outer"]:
    m = orders.merge(customers, on="customer_id", how=how, indicator=True)
    print(f"{how:5}: {len(m)} rows, total revenue {m['total'].sum():>6,.0f}, match status {m['_merge'].value_counts().to_dict()}")

print("\n", orders.merge(customers, on="customer_id", how="left").to_string(index=False))
print("\norders with unknown customers:", orders.loc[~orders["customer_id"].isin(customers["customer_id"]), "order_id"].tolist())
print("customers without orders:", customers.loc[~customers["customer_id"].isin(orders["customer_id"]), "name"].tolist())
```

```text
inner: 4 rows, total revenue  9,370, match status {'both': 4, 'left_only': 0, 'right_only': 0}
left : 5 rows, total revenue 10,120, match status {'both': 4, 'left_only': 1, 'right_only': 0}
right: 5 rows, total revenue  9,370, match status {'both': 4, 'right_only': 1, 'left_only': 0}
outer: 6 rows, total revenue 10,120, match status {'both': 4, 'left_only': 1, 'right_only': 1}

  order_id  customer_id  total  name        city
        1           10   1300  Anna      Moscow
        2           11   4990  Ivan       Kazan
        3           10    980  Anna      Moscow
        4           13   2100 Timur Novosibirsk
        5           14    750   NaN         NaN

orders with unknown customers: [5]
customers without orders: ['Leila']
```

| `how` | Keeps |
|---|---|
| `inner` | Only keys present in both (order 5 disappears) |
| `left` | All rows of the left table (usually your facts: orders); missing matches become NaN |
| `right` | All rows of the right table |
| `outer` | Everything from both |

`indicator=True` adds `_merge` (`both`, `left_only`, `right_only`), the quickest way to see what matched. Use `left_on`/`right_on` when key names differ, and `suffixes=("_order", "_customer")` for overlapping column names.

## Validate joins

A join on a key that isn't unique where you expect it to be **multiplies rows**:

```python
import pandas as pd

orders = pd.DataFrame({"order_id": [1, 2, 3], "sku": ["A", "B", "A"], "qty": [2, 1, 1]})
prices = pd.DataFrame({"sku": ["A", "A", "B"], "price": [650, 690, 1290], "valid_from": ["2026-01-01", "2026-11-01", "2026-01-01"]})

wrong = orders.merge(prices, on="sku")
print(f"orders: {len(orders)} rows -> after merge: {len(wrong)} rows; 'revenue' {(wrong['qty'] * wrong['price']).sum()} (inflated)")
try:
    orders.merge(prices, on="sku", validate="many_to_one")
except pd.errors.MergeError as e:
    print("validate caught it:", e)

current = prices.sort_values("valid_from").drop_duplicates("sku", keep="last")       # fix: one current price per SKU
right = orders.merge(current, on="sku", validate="many_to_one")
print(f"fixed: {len(right)} rows, revenue {(right['qty'] * right['price']).sum()}")
```

```text
orders: 3 rows -> after merge: 5 rows; 'revenue' 5310 (inflated)
validate caught it: Merge keys are not unique in right dataset; not a many-to-one merge

Duplicates in right:
 sku
  A ...
fixed: 3 rows, revenue 3360
```

Habits: check row counts before and after every merge, use `validate=` (`"one_to_one"`, `"one_to_many"`, `"many_to_one"`), check `_merge` counts, make sure key dtypes match (an `int` key won't match a `str` key), and normalise keys (case, spaces) first. For "price valid at the time of the order", `pd.merge_asof` joins each row to the most recent earlier match.

## Concatenating

`pd.concat` stacks tables with the same columns (monthly files) or puts tables side by side:

```python
import pandas as pd

nov = pd.DataFrame({"order_id": [1, 2], "total": [1300, 4990]})
dec = pd.DataFrame({"order_id": [3, 4], "total": [980, 2100], "coupon": ["WINTER", None]})
allm = pd.concat({"2026-11": nov, "2026-12": dec}, names=["month", None]).reset_index(level=0)
print(allm.reset_index(drop=True))
```

```text
     month  order_id  total  coupon
0  2026-11         1   1300     NaN
1  2026-11         2   4990     NaN
2  2026-12         3    980  WINTER
3  2026-12         4   2100     NaN
```

Columns missing in some inputs become NaN; passing a dictionary records the source of each row. Reading many files: `pd.concat((pd.read_csv(f).assign(source=f.name) for f in Path("exports").glob("*.csv")), ignore_index=True)`.

## Common mistakes

- **Many-to-many joins** silently multiplying rows and totals.
- **Inner joins dropping unmatched rows** without anyone checking.
- **Mismatched key types or formats** ("010" vs 10, trailing spaces).
- **Overlapping column names** creating `_x`/`_y` confusion.
- **Appending in a loop** (`df = pd.concat([df, new])` repeatedly) instead of one concat of a list.

## Try it

You join 10,000 orders to a product table and get 10,412 rows. What happened and how do you fix it?

Possible answer: the product table has duplicate keys (some SKUs appear more than once, for example several price versions or a bad export), so those orders were duplicated. Find them with `products["sku"].duplicated(keep=False)`, decide which row is correct (current version, de-duplicate or `merge_asof` by date), and re-run the merge with `validate="many_to_one"` and a row-count check.

## Summary

- `merge` joins on keys with inner, left, right or outer logic; `indicator=True` shows what matched.
- Validate joins with `validate=`, row counts and key checks to avoid multiplied or lost rows.
- `concat` stacks or aligns tables; record sources and concatenate lists in one call.

## Key terms

- **Join / merge:** Combining tables by matching key columns.
- **Left join:** Keeps all rows of the left table.
- **Many-to-many join:** Duplicate keys on both sides, multiplying rows.
- **merge_asof:** Joins to the nearest earlier key, useful for time-based lookups.
- **concat:** Stacking or aligning DataFrames.
