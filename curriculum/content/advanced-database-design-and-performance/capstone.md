---
title: "Capstone: make a database-backed application fast and correct"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Take a database-backed application, either your own, an open-source one (for example a sample e-commerce or ticketing app), or one you build for this purpose, load it with realistic data (tens of millions of rows in the largest tables) and a realistic workload, then make it fast, correct under concurrency and ready to scale. Document everything as a performance and design review.

## Requirements

**Design review (20 points)**

- Analyse the schema: normalisation issues, missing constraints, poor types; fix them with migrations that are safe to run on a live system (lock timeouts, CONCURRENTLY, NOT VALID).

**Performance (35 points)**

- Measure the baseline with pg_stat_statements and response times under load.
- Fix the top problems: indexes, query rewrites, N+1 patterns, pagination, statistics; show plans before and after.
- Add pooling and caching where justified, with numbers.

**Concurrency and integrity (20 points)**

- Identify at least two concurrency risks (lost updates, overbooking, deadlocks), demonstrate them under concurrent load and fix them.
- Check vacuum health and fix any bloat sources.

**Scaling plan (15 points)**

- A plan for 10× growth: partitioning where it fits, read replicas with lag handling, backups with point-in-time recovery, and whether any other data store is justified.

**Report (10 points)**

- A review for a technical lead with findings, changes, measured results and remaining risks.

## What to hand in

A link to the repository (migrations, scripts, load tests, configuration) and a text submission with the report.

## How it's graded

| Criterion | Points |
| --- | --- |
| Design review and safe migrations | 20 |
| Performance improvements with evidence | 35 |
| Concurrency and integrity | 20 |
| Scaling plan | 15 |
| Report | 10 |
