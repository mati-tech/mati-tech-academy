---
title: Reproducible analysis
module: 6
position: 2
minutes: 35
objectives:
  - Structure notebooks and scripts
  - Test data pipelines
  - Report findings clearly
skills: [exploratory-data-analysis]
sources:
  - title: "pandas: DataFrame.pipe"
    url: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.pipe.html
  - title: "pytest documentation"
    url: https://docs.pytest.org/
  - title: "The Turing Way: Guide for reproducible research"
    url: https://book.the-turing-way.org/reproducible-research/reproducible-research
---

## Why this matters

An analysis that only works on one laptop, after running notebook cells in a remembered order, can't be trusted, reviewed or repeated next month. Reproducible analysis means anyone (including you in six months) can get the same results from the same data with one command, and see exactly what was done.

## Structure

```text
sales-analysis/
├── data/raw/            # original files, never edited (or a documented download script)
├── data/processed/      # outputs of the pipeline (Parquet)
├── notebooks/           # exploration, numbered: 01-explore.ipynb, 02-report.ipynb
├── src/sales/           # reusable functions: load.py, clean.py, features.py
├── tests/               # pytest tests for those functions
├── reports/             # generated figures and tables
├── pyproject.toml       # pinned dependencies (or requirements.txt / uv.lock)
└── README.md            # what, how to run, data sources, decisions
```

Rules: raw data is read-only; every derived file is produced by code; notebooks call functions from `src/` and run top to bottom ("Restart and run all" must work); dependencies and versions are pinned; random seeds are fixed.

## Pipelines as functions

Write each step as a function from DataFrame to DataFrame and chain them with `pipe`, so the whole pipeline reads like a recipe and each step can be tested:

```python
# file: pipeline.py
import pandas as pd

def load(csv_text: str) -> pd.DataFrame:
    import io
    return pd.read_csv(io.StringIO(csv_text), parse_dates=["date"], dtype={"city": "str"})

def clean(df: pd.DataFrame) -> pd.DataFrame:
    return (df.assign(city=df["city"].str.strip().str.title())
              .query("status != 'test'")
              .drop_duplicates("order_id", keep="last"))

def add_revenue(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(revenue=df["qty"] * df["unit_price"])

def monthly_by_city(df: pd.DataFrame) -> pd.DataFrame:
    return (df.assign(month=df["date"].dt.to_period("M").astype(str))
              .groupby(["month", "city"], as_index=False)["revenue"].sum())

RAW = """order_id,date,city,qty,unit_price,status
1,2026-11-02, moscow,2,650,paid
2,2026-11-03,Kazan,1,15990,paid
2,2026-11-03,Kazan,1,15990,paid
3,2026-11-20,Moscow,1,980,test
4,2026-12-01,MOSCOW,3,1290,paid
"""

if __name__ == "__main__":
    result = load(RAW).pipe(clean).pipe(add_revenue).pipe(monthly_by_city)
    print(result.to_string(index=False))
```

```python
# file: test_pipeline.py
import pandas as pd
from pipeline import RAW, load, clean, add_revenue, monthly_by_city

def test_clean_normalises_cities_and_removes_test_and_duplicate_orders():
    df = clean(load(RAW))
    assert sorted(df["city"].unique()) == ["Kazan", "Moscow"]
    assert df["order_id"].is_unique and 3 not in df["order_id"].values

def test_revenue_is_qty_times_price():
    df = add_revenue(pd.DataFrame({"qty": [2, 3], "unit_price": [650, 1290]}))
    assert df["revenue"].tolist() == [1300, 3870]

def test_monthly_totals_match_row_totals():
    df = add_revenue(clean(load(RAW)))
    assert monthly_by_city(df)["revenue"].sum() == df["revenue"].sum()
```

```text
  month   city  revenue
2026-11  Kazan    15990
2026-11 Moscow     1300
2026-12 Moscow     3870
3 passed
```

Tests check the **rules** (duplicates removed, test orders excluded) and **invariants** (totals preserved by aggregation). Add validation checks (lesson 3.3) at the start of the pipeline for incoming data.

## Reporting findings

- Lead with the **answer to the question**, then the evidence: "Revenue grew 14% in November, driven by Electronics in Kazan; Moscow was flat."
- Give numbers with context: period, comparison, sample size, uncertainty.
- State **data limitations and cleaning decisions** (exclusions, missing data).
- Use a few clear charts (lesson 5.2) and tables formatted for readers (thousands separators, units).
- Make the report regenerate from code: notebooks exported to HTML (`jupyter nbconvert --execute`), Quarto documents, or a dashboard (see the Data Visualisation and Dashboards course).
- Keep the code in Git; review analyses like code.

## Common mistakes

- **Editing raw data by hand.**
- **Notebooks that only work in a remembered cell order.**
- **Unpinned dependencies** producing different results later.
- **No tests**, so a "small fix" silently changes results.
- **Reports full of numbers without a conclusion.**

## Try it

Your manager asks for the same sales report every Monday. How do you make it a one-command job?

Possible answer: move the notebook logic into functions in `src/` with tests; write a `make report` or `python -m sales.report` entry point that downloads or reads the latest export, validates it, runs the pipeline, writes Parquet outputs and renders an HTML report (Quarto or nbconvert) with charts; pin dependencies; and schedule it (cron, CI scheduled workflow) to email or publish the report, alerting if validation fails.

## Summary

- Organise projects with read-only raw data, code-generated outputs, functions in modules and notebooks that run top to bottom.
- Build pipelines from small DataFrame functions chained with `pipe`, and test rules and invariants with pytest.
- Report the answer first with context and limitations, generated from code and versioned in Git.

## Key terms

- **Reproducibility:** Getting the same results from the same data and code.
- **Pipeline:** A sequence of data processing steps.
- **pipe:** Chains functions that take and return DataFrames.
- **Invariant:** A property that must always hold (totals preserved).
- **Pinned dependencies:** Exact package versions recorded for the project.
