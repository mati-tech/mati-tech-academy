---
title: Build a robust data fetcher
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Use a free public API (for example https://jsonplaceholder.typicode.com or the GitHub REST API without authentication) from Node.js.

1. Write `fetchJson(url, { signal, timeoutMs })` that throws on non-2xx responses and times out with AbortSignal.
2. Add `retry` with exponential backoff and jitter for 429/5xx and network errors only.
3. Fetch 50 resources with a concurrency limit of 5, collecting successes and failures (allSettled-style).
4. Allow the whole operation to be cancelled with Ctrl+C (SIGINT → abort), printing a partial summary.
5. Measure and report the total time with concurrency 1, 5 and 20, and explain the results.

## What to hand in

A link to your code and a text answer with sample output, the timing table and your explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Timeouts and error handling | 4 |
| Correct retry logic | 4 |
| Concurrency limit working | 5 |
| Cancellation with partial results | 4 |
| Timing analysis | 3 |
