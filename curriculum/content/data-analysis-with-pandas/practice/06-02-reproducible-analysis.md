---
title: Turn an analysis into a pipeline
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Take one of your earlier analyses and make it reproducible:

1. Project structure with read-only raw data, `src/` functions, notebooks and pinned dependencies.
2. A pipeline of DataFrame functions chained with `pipe`, run with one command, writing Parquet or CSV outputs.
3. At least six pytest tests covering cleaning rules, calculations and one invariant.
4. Memory optimisation with appropriate dtypes, with before/after measurements.
5. A README explaining how to run it, data sources and cleaning decisions; a notebook that runs top to bottom producing the report.

## What to hand in

A link to the repository and a text answer with test output and memory measurements.

## How it's graded

| Criterion | Points |
| --- | --- |
| Structure and pinned dependencies | 3 |
| One-command pipeline | 4 |
| Tests | 4 |
| Memory optimisation | 2 |
| README and runnable notebook | 2 |
