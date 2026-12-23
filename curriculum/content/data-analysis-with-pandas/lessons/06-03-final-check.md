---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a complete analysis
  - Show the course outcomes in a final quiz
skills: [pandas-data-wrangling, data-cleaning-validation, exploratory-data-analysis]
sources:
  - title: "pandas documentation"
    url: https://pandas.pydata.org/docs/
  - title: "Wes McKinney: Python for Data Analysis, 3rd edition"
    url: https://wesmckinney.com/book/
---

## You've reached the end

You can now analyse real data with pandas from raw files to a reproducible report: load CSV, Excel, JSON and SQL correctly; select and filter with `loc`, masks and `query` under copy-on-write; transform columns with vectorised operations and `.str`; clean missing values, duplicates and inconsistent text; validate rules and outliers; group, join and reshape; work with dates, time zones and resampling; chart and describe data without misleading; keep memory and speed under control; and package the work as tested pipelines. The final quiz checks the ideas; the capstone asks you to deliver a full analysis.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Getting started | Use Series and DataFrames, index alignment and dtypes; read and write files and SQL |
| 2. Selecting and transforming | Filter with loc/iloc, masks and query; create columns; sort and rank |
| 3. Cleaning | Handle missing data, duplicates, inconsistent values; validate rules and outliers |
| 4. Aggregating and combining | groupby with named aggregation and transform; validated merges; melt and pivot |
| 5. Time and visuals | Resample and roll time series across time zones; chart; describe and compare carefully |
| 6. Practice | Optimise dtypes and loading; build tested, reproducible pipelines and reports |

## Plan a complete analysis

Before the quiz, plan an analysis of an online school's enrolments: "Which courses and channels bring students who finish?"

- **Data**: `enrolments` (student, course, date, channel, price paid), `progress` (student, course, lessons completed, last activity), `courses` (course, lessons, category), exported from PostgreSQL with `read_sql`.
- **Cleaning**: normalise channels ("VK", "vk ads" → "VK Ads"), remove test accounts, de-duplicate enrolments, parse dates in Europe/Moscow, flag missing progress as "never started".
- **Validation**: price ≥ 0, dates not in the future, every enrolment's course exists (`merge(..., validate="many_to_one", indicator=True)`).
- **Analysis**: completion rate = completed lessons / course lessons ≥ 0.9; completion by course, channel and month (`groupby`, `pivot_table`); median time to finish; cohort table of completion by enrolment month.
- **Caution**: recent cohorts haven't had time to finish (compare at equal ages), small groups, channel mix differences by course.
- **Output**: a pipeline in `src/` with tests, a notebook report with four charts and a one-paragraph conclusion, exported to HTML.

## Where to go next

- **Courses here:** Statistics for Data Analysis, Data Visualisation and Dashboards, SQL and Database Fundamentals, Machine Learning Foundations, Scientific Computing with Python.
- **Tools to learn next:** DuckDB and Polars for large data, Pandera for validation, Quarto for reports, scikit-learn for modelling.
- **Practice:** open datasets from data.mos.ru, Rosstat, Kaggle or government portals; Kaggle notebooks; recreate published analyses.

## Key terms

- **DataFrame:** A labelled table.
- **Vectorisation:** Whole-column operations.
- **groupby:** Split-apply-combine.
- **Tidy data:** One observation per row.
- **Reproducibility:** Same data + code = same results.
