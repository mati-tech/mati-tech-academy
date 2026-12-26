---
title: Hunt and fix flaky tests
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Take an existing test suite (yours or an open-source project's) and run it at least 30 times, recording results per test.
2. Identify flaky tests by their pass/fail flips; if none exist, introduce three realistic flaky tests (timing, shared state, time dependence).
3. Find the root cause of each and fix it properly (no added sleeps or blind retries).
4. Rerun 30 times to show the fixes and describe a policy to prevent new flaky tests.

## What to hand in

A link to your code and results, and a text answer with root causes, fixes and the prevention policy.

## How it's graded

| Criterion | Points |
| --- | --- |
| Measurement method | 3 |
| Correct root causes | 5 |
| Proper fixes and evidence | 4 |
| Prevention policy | 3 |
