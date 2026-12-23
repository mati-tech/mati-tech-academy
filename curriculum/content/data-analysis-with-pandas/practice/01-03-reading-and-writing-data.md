---
title: Load and inspect a real dataset
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Choose a public dataset with at least 10,000 rows and some messiness (for example from data.mos.ru, Rosstat, the World Bank, a government open data portal or Kaggle), ideally available in two formats or split across several files.

1. Load it with explicit options (separator, decimal, encoding, dates, dtypes); explain each option.
2. Inspect it: shape, dtypes, `info`, `describe`, missing values per column, value counts for key categories.
3. Load the same data into SQLite with `to_sql` and answer one question with `read_sql` (using parameters).
4. Save a cleaned-type version to Parquet or CSV with `index=False`.
5. Write five questions you'd like the data to answer.

## What to hand in

A link to your notebook or script and a text answer with your inspection findings and questions.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct, explained loading options | 4 |
| Thorough inspection | 4 |
| SQL round trip with parameters | 4 |
| Questions | 3 |
