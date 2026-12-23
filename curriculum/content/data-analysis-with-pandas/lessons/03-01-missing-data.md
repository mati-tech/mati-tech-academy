---
title: Missing data
module: 3
position: 1
minutes: 35
objectives:
  - Find and count missing values
  - Drop or fill missing values sensibly
  - Understand pandas missing value types
skills: [data-cleaning-validation]
sources:
  - title: "pandas: Working with missing data"
    url: https://pandas.pydata.org/docs/user_guide/missing_data.html
  - title: "Stef van Buuren: Flexible Imputation of Missing Data (open book)"
    url: https://stefvanbuuren.name/fimd/
  - title: "pandas: Nullable integer data type"
    url: https://pandas.pydata.org/docs/user_guide/integer_na.html
---

## Why this matters

Real datasets have gaps: customers skip optional fields, sensors fail, systems export blanks as "N/A" or "—". How you handle missing values can change results completely: averages shift, groups disappear, models learn from invented numbers. The right choice depends on **why** values are missing.

## Finding missing values

pandas represents missing values as `NaN` (floats), `NaT` (dates) or `pd.NA` (nullable types and strings). Text placeholders like "n/a" or "-" aren't missing until you tell pandas:

```python
import io
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

csv = """customer_id,city,age,income,last_order,segment
1,Moscow,34,120000,2026-11-28,gold
2,Kazan,,85000,2026-10-02,silver
3,n/a,29,,2026-11-30,
4,Moscow,41,150000,,gold
5,Novosibirsk,-,64000,2026-09-15,silver
6,Kazan,52,98000,2026-11-01,—
"""
df = pd.read_csv(io.StringIO(csv), na_values=["n/a", "-", "—"], parse_dates=["last_order"])
print(df, "\n")
print("missing per column:\n", df.isna().sum().to_string(), "\n")
print("share missing:", (df.isna().mean() * 100).round(0).to_dict())
print("rows with any missing:", df.isna().any(axis=1).sum(), "of", len(df))
```

```text
   customer_id         city   age    income last_order segment
0            1       Moscow  34.0  120000.0 2026-11-28    gold
1            2        Kazan   NaN   85000.0 2026-10-02  silver
2            3          NaN  29.0       NaN 2026-11-30     NaN
3            4       Moscow  41.0  150000.0        NaT    gold
4            5  Novosibirsk   NaN   64000.0 2026-09-15  silver
5            6        Kazan  52.0   98000.0 2026-11-01     NaN 

missing per column:
 customer_id    0
city           1
age            2
income         1
last_order     1
segment        2 

share missing: {'customer_id': 0.0, 'city': 17.0, 'age': 33.0, 'income': 17.0, 'last_order': 17.0, 'segment': 33.0}
rows with any missing: 5 of 6
```

## Why values are missing

- **MCAR** (missing completely at random): unrelated to anything (a random sensor glitch). Dropping rows loses data but doesn't bias results.
- **MAR** (missing at random): related to other observed columns (older customers skip the income field more often). Filling using those columns can help.
- **MNAR** (missing not at random): related to the missing value itself (high earners don't report income). Any method can bias results; report it.

Ask the data owners: a missing `last_order` may mean "never ordered", which is information, not an error.

## Strategies

```python
import io
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

df = pd.read_csv(io.StringIO("""customer_id,city,age,income,last_order,segment
1,Moscow,34,120000,2026-11-28,gold
2,Kazan,,85000,2026-10-02,silver
3,,29,,2026-11-30,
4,Moscow,41,150000,,gold
5,Novosibirsk,,64000,2026-09-15,silver
6,Kazan,52,98000,2026-11-01,
"""), parse_dates=["last_order"])

print("mean income ignoring missing:", df["income"].mean(), "| mean if missing counted as 0:", df["income"].fillna(0).mean())
print("dropna() keeps", len(df.dropna()), "rows; dropna(subset=['income']) keeps", len(df.dropna(subset=["income"])))

clean = df.assign(
    city=df["city"].fillna("Unknown"),
    segment=df["segment"].fillna("unassigned"),
    age_missing=df["age"].isna(),                                          # keep the information that it was missing
    age=df["age"].fillna(df.groupby("city")["age"].transform("median")).astype("Int64"),
    never_ordered=df["last_order"].isna(),
)
print(clean[["customer_id", "city", "age", "age_missing", "segment", "never_ordered"]])
```

```text
mean income ignoring missing: 103400.0 | mean if missing counted as 0: 86166.66666666667
dropna() keeps 1 rows; dropna(subset=['income']) keeps 5
   customer_id         city   age  age_missing     segment  never_ordered
0            1       Moscow    34        False        gold          False
1            2        Kazan    52         True      silver          False
2            3      Unknown    29        False  unassigned          False
3            4       Moscow    41        False        gold           True
4            5  Novosibirsk  <NA>         True      silver          False
5            6        Kazan    52        False  unassigned          False
```

Kazan's missing age was filled with the Kazan median (52), but Novosibirsk has no known ages, so customer 5 stays `<NA>`: group-based filling can't invent what no one in the group reported, and the `age_missing` flag records which values were filled.

| Strategy | When |
|---|---|
| Leave as missing | pandas aggregations skip NaN by default (`mean`, `sum`), often the right choice |
| Drop rows (`dropna(subset=...)`) | Few rows affected, MCAR, and the column is essential |
| Fill with a constant (`"Unknown"`, 0) | When missing **means** that value (no orders = 0 orders) |
| Fill with median/mean, per group | Simple imputation for numeric columns; add a "was missing" flag |
| Forward/backward fill (`ffill`) | Time series where the last known value persists |
| Interpolate | Smooth measurements over time |
| Model-based imputation | Machine learning pipelines (scikit-learn imputers), with care |

Never fill missing values with 0 when 0 is a real, different value (as the income example shows, it drags the mean down). Keep integer columns with gaps as nullable `Int64` instead of converting them to float.

## Common mistakes

- **Not declaring text placeholders** ("n/a", "-") as missing.
- **`dropna()` with no subset**, silently losing most rows.
- **Filling with 0 or the mean** without thinking about meaning and bias.
- **Losing the "was missing" information** that might be predictive.
- **Not reporting** how much data was missing and what you did.

## Try it

A survey has 2,000 responses; 15% didn't answer "monthly spending". How would you handle it for a report on average spending by region?

Possible answer: first check whether missingness differs by region or other answers (`df.groupby("region")["spending"].apply(lambda s: s.isna().mean())`); report averages over respondents who answered (pandas skips NaN) together with the response rate per region; don't fill with 0; if missingness is strongly related to other variables, note the possible bias or use group-based imputation with a flag for a sensitivity check.

## Summary

- Detect missing values with `isna`, after declaring placeholders with `na_values`.
- Understand why values are missing (MCAR, MAR, MNAR) and whether missing carries meaning.
- Choose to leave, drop, fill (constants, group medians, ffill, interpolation) deliberately, flag imputed values, and report what you did.

## Key terms

- **NaN / NaT / pd.NA:** Missing value markers for floats, dates and nullable types.
- **Imputation:** Filling in missing values.
- **MCAR / MAR / MNAR:** Types of missingness.
- **Forward fill:** Propagating the last known value.
- **Missing indicator:** A flag column recording that a value was missing.
