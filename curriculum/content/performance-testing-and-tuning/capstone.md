---
title: "Capstone: performance engineering for a service"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Take a web service with a database (your own project, an open-source application, or a demo application you deploy) and run a complete performance engineering cycle: requirements, testing, diagnosis, tuning, regression protection and capacity planning.

## Requirements

**Requirements and workload (15 points)**

- Testable performance requirements tied to an SLO; a justified workload model with realistic data volumes.

**Testing (20 points)**

- Open-model load, stress and soak (at least 2 hours) tests with monitoring of the system and generators; latency percentiles, throughput, errors, the knee and usable capacity.

**Diagnosis (20 points)**

- Bottleneck identification with profiling (flame graphs), the USE method and database analysis; evidence linking symptoms to causes.

**Tuning (25 points)**

- At least three improvements (for example query and index fixes, caching, pool sizing, memory or runtime tuning, frontend optimisation), each measured separately with verified correctness, and a final re-test against the SLO.

**Keeping it fast (10 points)**

- A CI performance check (micro-benchmark, query-count guard or threshold-based load test) and a 12-month capacity plan.

**Report (10 points)**

- A report for engineers and a one-page summary for managers.

## What to hand in

A repository link with test scripts, raw results, code changes, CI configuration and both reports.

## How it's graded

| Criterion | Points |
| --- | --- |
| Requirements and workload | 15 |
| Testing | 20 |
| Diagnosis | 20 |
| Tuning | 25 |
| Keeping it fast | 10 |
| Report | 10 |
