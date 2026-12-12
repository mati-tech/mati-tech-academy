---
title: Query Prometheus
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

1. Run Prometheus, node_exporter and Grafana with Docker Compose (lesson 2.1 and 2.3), plus one instrumented demo application (your own from lesson 2.2, or an example app that exposes `/metrics`).
2. Show the **Targets** page with all targets up.
3. Write and run PromQL queries for: CPU utilisation per host; available memory percentage; requests per second by route; error percentage; p50/p95/p99 latency; a prediction of whether the root filesystem fills within 24 hours.
4. Explain, for one query, why `rate()` comes before `sum()`, and what happens if you drop `le` from `histogram_quantile`.
5. Build a small Grafana dashboard with the RED panels and a `$service` (or `$job`) variable, with units set. Export it as JSON.

## What to hand in

A link to a repository with your Compose files, Prometheus configuration and dashboard JSON, and a text answer with each query, a screenshot or value of its result, and your explanations for step 4.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working stack with all targets up | 4 |
| Correct queries for all six questions | 8 |
| Clear explanation of rate/sum and le | 3 |
| Dashboard with variable and units, exported | 5 |
