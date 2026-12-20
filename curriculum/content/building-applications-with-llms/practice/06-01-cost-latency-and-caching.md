---
title: Make it cheaper and faster
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

Using one of your assistants and its evaluation set:

1. Measure baseline quality (eval score), cost per request and latency (time to first token and total, p50 and p95) over at least 50 requests.
2. Apply at least three optimisations: a smaller model or routing, prompt restructuring for prompt caching, a response cache, shorter outputs, batching or parallel calls.
3. Re-measure after each optimisation and keep only those that don't drop the eval score below your threshold.
4. Add per-user rate limiting and a daily token budget.
5. Estimate monthly cost for 1,000 and 100,000 daily users before and after.

## What to hand in

A link to the code and a text answer with the measurement table and the cost projections.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct baseline measurements | 3 |
| Three optimisations, each measured | 6 |
| Quality protected by evals | 3 |
| Limits and cost projections | 3 |
