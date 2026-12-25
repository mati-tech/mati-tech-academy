---
title: Add and evaluate a cache
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Take an endpoint that reads from a slow source (a database query or an external API; simulate delay if needed).
2. Add cache-aside caching (in-process LRU or Redis) with a TTL and invalidation on writes.
3. Load test with a realistic, skewed key distribution (for example Zipf) at several cache sizes; measure hit ratio, latency percentiles and backend load.
4. Demonstrate a stampede (many concurrent requests when a hot key expires) and implement a mitigation (request coalescing or stale-while-revalidate); show the difference.

## What to hand in

A link to your code, and a text answer with measurements and the stampede experiment.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct cache-aside with invalidation | 4 |
| Realistic evaluation of hit ratio and latency | 4 |
| Stampede demonstration | 3 |
| Effective mitigation | 4 |
