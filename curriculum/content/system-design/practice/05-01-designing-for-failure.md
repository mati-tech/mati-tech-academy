---
title: Survive a failing dependency
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Create two small services: `shop` (product page) calls `recommendations`. Make `recommendations` able to become slow or fail on demand (an environment variable or admin endpoint).

1. Without protection, run a load test (k6 or similar) while `recommendations` is slow (3 s) and show what happens to `shop` latency, errors and resources.
2. Add, step by step: a timeout, retries with exponential backoff and jitter (and a limit), a circuit breaker, and graceful degradation (the page renders without recommendations or from cache).
3. Repeat the load test after each step and record p50/p95/p99 latency and error rate.
4. Add a token-bucket rate limit to `shop` and show 429 responses with `Retry-After` when exceeded.
5. Write a one-page reliability review of your design: remaining single points of failure and what RPO/RTO your setup could achieve.

## What to hand in

A link to your code and a text answer with the results table, explanations of each improvement and your review.

## How it's graded

| Criterion | Points |
| --- | --- |
| Baseline failure demonstrated and explained | 3 |
| Timeout, retries with jitter and circuit breaker implemented correctly | 7 |
| Graceful degradation | 3 |
| Measured results after each step | 3 |
| Rate limiting and reliability review | 4 |
