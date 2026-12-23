---
title: Group, join and reshape
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Using at least two related tables (orders and customers, students and grades, or your own):

1. Answer four questions with `groupby` and named aggregation, including one with `transform` (share of group total) and one with `filter`.
2. Join the tables with the appropriate join type, using `validate=` and `indicator=True`; report unmatched rows and row counts before and after.
3. Deliberately create a many-to-many join, show how it inflates totals, and fix it.
4. Combine several files with `concat`, recording the source.
5. Produce one wide report table with `pivot_table` (with margins) and convert a wide table to long with `melt`.

## What to hand in

A link to the notebook and a text answer with results and join checks.

## How it's graded

| Criterion | Points |
| --- | --- |
| Grouping with transform and filter | 6 |
| Validated joins | 6 |
| Many-to-many demonstration | 3 |
| Concat with sources | 2 |
| Pivot and melt | 3 |
