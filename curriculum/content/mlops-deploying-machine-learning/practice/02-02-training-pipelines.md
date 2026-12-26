---
title: Build a validated training pipeline
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Write data expectations (schema, ranges, categories, nulls, volume) for your dataset and a validation step that blocks training on failure.
2. Build a scikit-learn pipeline that includes all preprocessing and the model.
3. Orchestrate the steps (validate → train → evaluate → save) with a simple orchestrator (Prefect, Airflow, Dagster or a Makefile/DVC pipeline).
4. Demonstrate that a corrupted batch is blocked and that the saved pipeline scores a single raw record correctly.

## What to hand in

A repository link, and a text answer with outputs from a passing and a blocked run.

## How it's graded

| Criterion | Points |
| --- | --- |
| Useful data expectations | 4 |
| Complete pipeline object | 4 |
| Orchestrated steps | 4 |
| Demonstrations | 3 |
