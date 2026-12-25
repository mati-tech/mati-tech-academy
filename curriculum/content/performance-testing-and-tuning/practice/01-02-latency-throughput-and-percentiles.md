---
title: Measure latency properly
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

1. Write a small HTTP service (any language) with an endpoint whose latency varies (for example a random 5–50 ms delay, with 1% of requests taking 1 s).
2. Measure it with a closed-loop client (send, wait, send) and an open-loop client at a fixed rate (k6 `constant-arrival-rate`, wrk2, or your own script). Record every latency.
3. Add a 3-second stall (for example the server pauses all requests briefly) during the test and compare how each client reports it.
4. Report mean, p50, p95, p99, p99.9 and max for each, and explain the differences.

## What to hand in

A link to your code, and a text answer with results tables and your explanation of coordinated omission.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct service and clients | 4 |
| Complete percentile reporting | 4 |
| Clear demonstration of coordinated omission | 4 |
| Sound explanation | 3 |
