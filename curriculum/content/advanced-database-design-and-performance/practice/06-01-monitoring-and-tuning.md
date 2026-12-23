---
title: Performance audit with pg_stat_statements
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

1. Enable pg_stat_statements and slow-query logging on a lab database, and run a realistic mixed workload for at least 15 minutes (pgbench with custom scripts, or your application from earlier tasks).
2. Produce a report of the top 10 queries by total time, with calls, mean time and buffer reads.
3. Optimise the top three (indexes, rewrites, caching, statistics) and rerun the workload; show before-and-after numbers.
4. Review configuration (shared_buffers, work_mem, random_page_cost, autovacuum, max_connections) for your machine and justify any changes.
5. Write a one-page performance audit for a technical lead.

## What to hand in

A link to scripts and configuration, and a text answer with the reports and audit.

## How it's graded

| Criterion | Points |
| --- | --- |
| Realistic workload and monitoring setup | 4 |
| Top-query report | 4 |
| Measured optimisations | 7 |
| Configuration review and audit | 5 |
