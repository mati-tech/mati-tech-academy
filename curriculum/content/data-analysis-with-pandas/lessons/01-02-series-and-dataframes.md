---
title: Series and DataFrames
module: 1
position: 2
minutes: 30
objectives:
  - Create Series and DataFrames
  - Understand index, columns and dtypes
  - Inspect data quickly
skills: [pandas-data-wrangling]
sources:
  - title: "pandas: Intro to data structures"
    url: https://pandas.pydata.org/docs/user_guide/dsintro.html
  - title: "pandas: Essential basic functionality"
    url: https://pandas.pydata.org/docs/user_guide/basics.html
  - title: "pandas: dtypes"
    url: https://pandas.pydata.org/docs/user_guide/basics.html#dtypes
---

## Why this matters

Every pandas operation works on Series and DataFrames, and many surprises (a column of numbers that won't add up, a join that matches nothing, a calculation that silently aligns on the wrong rows) come from not understanding their two key features: the **index** and **dtypes**.

## Series

A Series is a one-dimensional array of values with an **index** (labels) and a **dtype** (data type):

```python
import pandas as pd

temps = pd.Series([-8.5, -11.0, -4.2, 0.5], index=["Moscow", "Novosibirsk", "Kazan", "Sochi"], name="temp_c")
print(temps, "\n")
print("Kazan:", temps["Kazan"], "| mean:", round(temps.mean(), 2), "| below zero:", (temps < 0).sum())

forecast = pd.Series([-6.0, -4.0, 2.0], index=["Moscow", "Kazan", "Yekaterinburg"])
print("\nchange (aligned by label):\n", forecast - temps)
```

```text
Moscow         -8.5
Novosibirsk   -11.0
Kazan          -4.2
Sochi           0.5
Name: temp_c, dtype: float64 

Kazan: -4.2 | mean: -5.8 | below zero: 3

change (aligned by label):
 Kazan            0.2
Moscow           2.5
Novosibirsk      NaN
Sochi            NaN
Yekaterinburg    NaN
dtype: float64
```

Arithmetic between Series **aligns on index labels**, not positions: labels present in only one Series give `NaN` (missing). This is powerful (no manual matching) and surprising if you expect position-by-position maths.

## DataFrames

A DataFrame is a set of Series sharing the same index, one per column:

```python
import pandas as pd

students = pd.DataFrame({
    "name": ["Anna", "Ivan", "Leila", "Timur", "Olga"],
    "group": ["IT-21", "IT-21", "IT-22", "IT-22", "IT-21"],
    "age": [19, 21, 20, 22, 19],
    "score": [87.5, 72.0, 91.0, None, 65.5],
    "enrolled": pd.to_datetime(["2025-09-01", "2025-09-01", "2025-09-02", "2026-02-10", "2025-09-01"]),
    "scholarship": [True, False, True, False, False],
})
print(students, "\n")
print("shape:", students.shape, "| columns:", list(students.columns))
print("\ndtypes:\n", students.dtypes, "\n")
students.info()
print("\n", students.describe().round(1))
```

```text
    name  group  age  score   enrolled  scholarship
0   Anna  IT-21   19   87.5 2025-09-01         True
1   Ivan  IT-21   21   72.0 2025-09-01        False
2  Leila  IT-22   20   91.0 2025-09-02         True
3  Timur  IT-22   22    NaN 2026-02-10        False
4   Olga  IT-21   19   65.5 2025-09-01        False 

shape: (5, 6) | columns: ['name', 'group', 'age', 'score', 'enrolled', 'scholarship']

dtypes:
 name                      str
group                     str
age                     int64
score                 float64
enrolled       datetime64[us]
scholarship              bool
dtype: object 

<class 'pandas.DataFrame'>
RangeIndex: 5 entries, 0 to 4
Data columns (total 6 columns):
 #   Column       Non-Null Count  Dtype         
---  ------       --------------  -----         
 0   name         5 non-null      str           
 1   group        5 non-null      str           
 2   age          5 non-null      int64         
 3   score        4 non-null      float64       
 4   enrolled     5 non-null      datetime64[us]
 5   scholarship  5 non-null      bool          
dtypes: bool(1), datetime64[us](1), float64(1), int64(1), str(2)
memory usage: 337.0 bytes

         age  score             enrolled
count   5.0    4.0                    5
mean   20.2   79.0  2025-10-03 14:24:00
min    19.0   65.5  2025-09-01 00:00:00
25%    19.0   70.4  2025-09-01 00:00:00
50%    20.0   79.8  2025-09-01 00:00:00
75%    21.0   88.4  2025-09-02 00:00:00
max    22.0   91.0  2026-02-10 00:00:00
std     1.3   12.2                  NaN
```

## dtypes

| dtype | Holds | Notes |
|---|---|---|
| `int64` | Whole numbers | Can't hold missing values; use `Int64` (nullable) if needed |
| `float64` | Decimals | `NaN` for missing |
| `bool` / `boolean` | True/False | `boolean` allows missing values |
| `str` (pandas 3) | Text | Dedicated string type; earlier versions used generic `object` |
| `datetime64[us]`, `timedelta64` | Dates, durations | Enables date arithmetic and resampling; pandas 3 defaults to microsecond resolution (earlier versions used `[ns]`) |
| `category` | Repeated labels (groups, cities) | Saves memory, speeds grouping |

Wrong dtypes are a top source of bugs: numbers read as text can't be summed (`"10" + "5"` gives `"105"`), and dates read as text can't be compared properly. Check `df.dtypes` after loading, every time.

## Quick inspection checklist

`df.head()`, `df.tail()`, `df.sample(5)` (look at the data), `df.shape`, `df.info()` (types and non-null counts), `df.describe()` (numeric summary; `include="all"` for everything), `df.isna().sum()` (missing per column), `df["col"].value_counts()` (category counts), `df.nunique()`.

## The index

The default index is `0, 1, 2...` (a `RangeIndex`). You can set a meaningful one (`df.set_index("name")`) for label lookups and alignment, and reset it with `reset_index()`. Many operations (grouping, pivoting) produce indexes; knowing that is half the battle when results "look strange".

## Common mistakes

- **Ignoring index alignment** in arithmetic between Series or DataFrames.
- **Not checking dtypes** after loading.
- **Using `int64` columns with missing values** (they become floats).
- **Confusing `len(df)` (rows) with `df.size` (cells).**

## Try it

In the `students` DataFrame, which inspection tells you that one score is missing, and what is Leila's age?

Possible answer: `students.info()` shows `score` with 4 non-null values out of 5 (or `students.isna().sum()` shows 1 for score); Leila's age is `students.loc[students["name"] == "Leila", "age"]`, which is 20.

## Summary

- A Series is a labelled column with a dtype; a DataFrame is a table of Series sharing an index.
- Operations align on index labels; unmatched labels produce `NaN`.
- Inspect every new dataset: head, shape, info, describe, missing values and dtypes.

## Key terms

- **Index:** Row labels of a Series or DataFrame.
- **dtype:** The data type of a column.
- **Alignment:** Matching values by index label in operations.
- **NaN:** "Not a number", used for missing floating-point values.
- **Nullable dtype:** A type such as `Int64` that supports missing values.
