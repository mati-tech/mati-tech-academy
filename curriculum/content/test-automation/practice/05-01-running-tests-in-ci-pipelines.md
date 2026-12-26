---
title: Build a test pipeline
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Create a CI workflow (GitHub Actions or GitLab CI) for your project with stages: lint and unit, API/integration, UI (sharded across at least two jobs), and a nightly job.
2. Run tests in parallel within jobs and publish JUnit and HTML reports as artefacts.
3. Make the first two stages required checks for merging.
4. Measure pipeline duration before and after your optimisations and explain the changes.

## What to hand in

A repository link with the workflow files, and a text answer with links to runs and the timing comparison.

## How it's graded

| Criterion | Points |
| --- | --- |
| Sensible stages and gates | 4 |
| Parallelism and sharding | 4 |
| Reports | 3 |
| Measured improvements | 4 |
