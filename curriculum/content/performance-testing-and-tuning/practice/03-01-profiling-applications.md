---
title: Profile and fix a hotspot
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Take a program or endpoint you own (or an open-source one) and create a repeatable workload for it.
2. Profile it with a sampling profiler (py-spy, perf, async-profiler, pprof or similar) and produce a flame graph.
3. Identify the top hotspot and explain why it's expensive.
4. Fix it, verify identical results with tests, and re-profile; produce a differential comparison (before and after timings, and flame graphs).

## What to hand in

A link to the code changes and flame graphs, and a text answer with your analysis and measurements.

## How it's graded

| Criterion | Points |
| --- | --- |
| Repeatable workload and correct profiling | 4 |
| Correct hotspot analysis | 4 |
| Effective, verified fix | 4 |
| Clear before/after evidence | 3 |
