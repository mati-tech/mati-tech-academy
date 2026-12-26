---
title: Add CI/CD to an ML project
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Write unit tests for feature code, data tests on a sample, and model tests (quality gate on a fixed evaluation set, one directional and one invariance test).
2. Add a CI workflow (GitHub Actions or GitLab CI) that runs the tests and builds the container image on every push.
3. Make a deliberate bad change (a feature bug) and show CI failing, then fix it.
4. Describe how your pipeline would promote a new model to production.

## What to hand in

A repository link, and a text answer with links to the failing and passing CI runs and your promotion description.

## How it's graded

| Criterion | Points |
| --- | --- |
| Meaningful tests | 5 |
| Working CI workflow | 4 |
| Failure demonstration | 3 |
| Promotion process | 3 |
