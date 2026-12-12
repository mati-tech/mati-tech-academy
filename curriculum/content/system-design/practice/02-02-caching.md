---
title: Design a caching layer
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

1. For the system from your previous task (or a news site with 2 million daily readers), decide what to cache at each layer (browser, CDN, application, Redis) with a TTL and an invalidation strategy for each item, and which data must never be cached.
2. Implement cache-aside in a small API (any language) in front of a database with Redis, including TTL with jitter and invalidation on update. Show cache hits and misses in logs or metrics.
3. Simulate a cache stampede (expire a hot key while many concurrent requests arrive, for example with a load tool) and show the database load; then add protection (a lock / single-flight or early refresh) and show the difference.
4. Write `Cache-Control` headers for three of your endpoints and explain them.

## What to hand in

A link to your code and a text answer with your caching plan, the hit/miss evidence, the stampede before/after results and the headers.

## How it's graded

| Criterion | Points |
| --- | --- |
| Sensible caching plan with TTLs, invalidation and no-cache data | 6 |
| Working cache-aside with jitter and invalidation | 5 |
| Stampede demonstrated and mitigated | 6 |
| Correct, explained HTTP cache headers | 3 |
