---
title: Filter, transform and rank
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Using your dataset (or a provided orders dataset):

1. Answer five filtering questions with boolean masks and `query` (each combining at least two conditions).
2. Create at least five new columns with vectorised operations: arithmetic, `np.where`/`np.select`, `pd.cut`, `.str` extraction and a `map` from a code table.
3. Show one transformation done with `apply(axis=1)` and the vectorised equivalent, with timings.
4. Produce three ranked lists (top N overall, top N within groups with `groupby().rank()`, and a ranking with explicit tie handling).
5. Demonstrate why chained assignment fails and the correct `loc` version.

## What to hand in

A link to the notebook and a text answer summarising the results.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct filtering | 3 |
| Vectorised transformations | 5 |
| apply vs vectorised comparison | 2 |
| Rankings with ties | 3 |
| Chained assignment demonstration | 2 |
