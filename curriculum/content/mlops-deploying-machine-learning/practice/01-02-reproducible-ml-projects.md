---
title: Make a model reproducible
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Take a model you trained in a notebook (or train a simple one on a public dataset) and move the code into a small Python package with a training script.
2. Version the data (DVC, or dated immutable files with hashes) and pin the environment (a lock file or container image).
3. Log runs with MLflow (or a JSON tracker): parameters, metrics with cross-validation variance, data hash and Git commit.
4. Show that a colleague (or a fresh environment) can reproduce your best run within a small tolerance.

## What to hand in

A repository link, and a text answer with the run comparison and your reproduction evidence.

## How it's graded

| Criterion | Points |
| --- | --- |
| Clean project structure | 3 |
| Data and environment versioning | 4 |
| Experiment tracking | 4 |
| Successful reproduction | 4 |
