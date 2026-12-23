---
title: Validating data
module: 3
position: 3
minutes: 30
objectives:
  - Check ranges and rules
  - Detect outliers
  - Document cleaning steps
skills: [data-cleaning-validation]
sources:
  - title: "Pandera: data validation for DataFrames"
    url: https://pandera.readthedocs.io/
  - title: "Great Expectations documentation"
    url: https://docs.greatexpectations.io/
  - title: "NIST/SEMATECH e-Handbook: Detection of outliers"
    url: https://www.itl.nist.gov/div898/handbook/eda/section3/eda35h.htm
---

## Why this matters

Cleaning fixes the problems you noticed; **validation** finds the ones you didn't: negative quantities, birthdays in the future, orders before the shop opened, a supplier export that suddenly changed units from roubles to thousands. Automated checks that run every time new data arrives stop bad data from silently reaching reports and decisions.

## Rule checks

Write expectations as explicit, named rules and report every violation:

```python
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

orders = pd.DataFrame({
    "order_id": [1, 2, 3, 4, 5, 6, 7, 8],
    "date": pd.to_datetime(["2026-11-02", "2026-11-05", "2027-03-01", "2026-11-09", "2026-11-12", "2026-11-14", "2026-11-15", "2026-11-15"]),
    "qty": [2, 1, 3, -1, 2, 1, 40, 1],
    "unit_price": [650, 15990, 1290, 980, 0, 4990, 450, 2490],
    "discount": [0.0, 0.1, 0.0, 0.0, 0.0, 1.2, 0.05, 0.0],
    "email": ["anna@mail.ru", "ivan@example.com", "leila@yandex.ru", "bad-email", "timur@example.com", "olga@mail.ru", "dmitry@example.com", "zarina@mail.ru"],
})
today = pd.Timestamp("2026-12-23")
rules = {
    "date not in future": orders["date"] <= today,
    "qty positive": orders["qty"] > 0,
    "price positive": orders["unit_price"] > 0,
    "discount between 0 and 1": orders["discount"].between(0, 1),
    "email looks valid": orders["email"].str.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}"),
    "order_id unique": ~orders["order_id"].duplicated(keep=False),
}
report = pd.DataFrame({name: ~ok for name, ok in rules.items()})        # True = violation
print("violations per rule:\n", report.sum().to_string(), "\n")
bad = report.any(axis=1)
print("rows failing at least one rule:")
print(orders[bad].assign(failed=report[bad].apply(lambda r: ", ".join(r.index[r]), axis=1))[["order_id", "failed"]].to_string(index=False))
```

```text
violations per rule:
 date not in future          1
qty positive                1
price positive              1
discount between 0 and 1    1
email looks valid           1
order_id unique             0 

rows failing at least one rule:
 order_id                          failed
        3              date not in future
        4 qty positive, email looks valid
        5                  price positive
        6        discount between 0 and 1
```

Then decide per rule: **fix** (known correction), **quarantine** (move bad rows aside for review), or **stop the pipeline** (a schema change that makes everything suspicious). Libraries such as **Pandera** (schemas with column types and checks) and **Great Expectations** (expectation suites with data docs) formalise this for production pipelines.

## Outliers

An outlier is a value far from the rest: an error (typo, wrong unit) or a real but rare event (a big corporate order). Detect, then investigate; don't delete automatically.

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
basket = pd.Series(np.round(rng.lognormal(mean=7.6, sigma=0.5, size=500)), name="basket_rub")
basket.iloc[[10, 200, 377]] = [185000, 0, 2_400_000]            # a corporate order, a zero, a unit mistake (kopecks?)

q1, q3 = basket.quantile([0.25, 0.75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
iqr_flags = basket[(basket < low) | (basket > high)]
median, mad = basket.median(), (basket - basket.median()).abs().median()
robust_z = 0.6745 * (basket - median) / mad
print(f"median {median:.0f}, IQR fences [{low:.0f}, {high:.0f}]")
print("IQR rule flags", len(iqr_flags), "values; largest:", iqr_flags.sort_values().tail(3).astype(int).tolist())
print("robust z > 3.5 flags", int((robust_z.abs() > 3.5).sum()), "values")
print("zero or negative baskets:", basket[basket <= 0].index.tolist())
print(f"mean with outliers {basket.mean():,.0f} vs without the 3 planted values {basket.drop([10, 200, 377]).mean():,.0f}")
```

```text
median 1907, IQR fences [-530, 4468]
IQR rule flags 15 values; largest: [7104, 185000, 2400000]
robust z > 3.5 flags 13 values
zero or negative baskets: [200]
mean with outliers 7,250 vs without the 3 planted values 2,093
```

The IQR rule flagged 15 values although only two were planted at the top: skewed data (money, durations) naturally has a long right tail, so simple rules flag many legitimate values. It also can't see the zero basket, because the lower fence is negative; a domain rule ("basket > 0") catches it. So use robust measures (median, IQR, MAD), domain limits ("no basket above 1 million roubles without a corporate flag") and investigation. One unit mistake can move the mean dramatically, which is also why medians are often better summaries for such data.

## Document what you did

Keep a **cleaning log**: each rule, how many rows it affected, and the decision. Report it with the results ("3% of orders excluded: refunds and test orders"). Store rules in code and run them on every new extract; changes in violation counts are early warnings of upstream problems.

## Common mistakes

- **No validation**, trusting that "the export is always the same".
- **Deleting outliers automatically.**
- **Checking only in the first notebook**, not on every data refresh.
- **Validation failures hidden** inside logs nobody reads.
- **Undocumented exclusions** that make results irreproducible.

## Try it

Write three validation rules for a timesheet dataset (employee, date, project, hours).

Possible answer: hours between 0 and 16 per entry; total hours per employee per day not above 16 (`df.groupby(["employee", "date"])["hours"].sum() <= 16`); date not in the future and not before the employee's start date (join with the staff table); project code in the list of active projects (`isin`). Violations are reported to the team lead and excluded from billing until fixed.

## Summary

- Express expectations as explicit rules, report violations per rule and decide to fix, quarantine or stop.
- Detect outliers with robust methods (IQR, MAD) and domain limits, then investigate rather than delete.
- Run validation on every data refresh and document all cleaning decisions with counts.

## Key terms

- **Validation rule:** An explicit expectation about data (range, format, uniqueness).
- **Quarantine:** Setting aside invalid rows for review.
- **Outlier:** A value far from most others.
- **IQR:** Interquartile range (Q3 − Q1), used for outlier fences.
- **MAD:** Median absolute deviation, a robust spread measure.
- **Cleaning log:** A record of cleaning steps and their effects.
