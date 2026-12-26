---
title: Test and schedule background work
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Add a WorkManager worker that syncs your data periodically with network constraints and backoff, as unique work; verify it in the Background Task Inspector.
2. Write unit tests for the worker's logic and the repository with fakes.
3. Write at least two Compose UI tests for key flows (for example showing an error and retrying).
4. Run your tests in CI (GitHub Actions or similar) and attach the passing run.

## What to hand in

A link to your code and CI run, and a text answer describing what each test covers.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct WorkManager setup | 4 |
| Unit tests with fakes | 4 |
| Compose UI tests | 4 |
| Tests running in CI | 3 |
