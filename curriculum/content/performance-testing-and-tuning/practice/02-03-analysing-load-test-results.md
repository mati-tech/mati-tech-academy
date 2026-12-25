---
title: Find a service's usable capacity
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Choose a service you can run locally or in a test environment (your own API, or an open-source app such as a demo shop) with a database.

1. Write a workload model (mix, data, think times or arrival rates) and justify it.
2. Script it in k6, Gatling or Locust with an open model; run a step test with at least six levels, each held long enough to stabilise.
3. Monitor the server (CPU, memory, database metrics, pool usage) during the test.
4. Plot throughput and latency percentiles against offered load; identify the knee, saturation point and usable capacity for a stated SLO.
5. Identify the bottleneck resource with evidence.

## What to hand in

A link to scripts and raw results, and a text report with graphs, capacity figures and bottleneck analysis.

## How it's graded

| Criterion | Points |
| --- | --- |
| Justified workload model | 3 |
| Correct step test execution and monitoring | 4 |
| Accurate capacity analysis | 4 |
| Evidence-based bottleneck identification | 4 |
