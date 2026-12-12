---
title: A fast, trustworthy test pipeline
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Extend your pipeline from the previous task (or use an API project with a database):

1. Add integration tests that run against a real database in a service container (or Testcontainers), applying migrations first.
2. Order stages so lint and unit tests give feedback first; fail fast.
3. Add test reports (JUnit XML) and diff coverage on pull requests.
4. Add dependency caching and measure the pipeline time before and after; shard the slowest test job if it takes over 3 minutes.
5. Add dependency scanning, secret scanning and one SAST tool, in report-only mode first, then blocking for new high/critical findings.
6. Write a deliberately flaky test, show it failing intermittently, explain the cause and fix it.

## What to hand in

A link to the repository and a text answer with: pipeline durations before/after, a screenshot of the test report on a PR, scanner results, and your flaky-test explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Integration tests with a real database and migrations | 5 |
| Stage ordering and reporting | 3 |
| Caching/sharding with measured improvement | 4 |
| Security scans with sensible gating | 5 |
| Flaky test diagnosed and fixed | 3 |
