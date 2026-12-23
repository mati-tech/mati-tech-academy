---
title: Partition a time-series table
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Create a 20-million-row `events` table partitioned by month over two years, with indexes, plus an identical unpartitioned table for comparison.
2. Compare plans and timings for: the last 7 days of events for one user; a monthly count; a query without the partition key.
3. Automate creation of next month's partition (a function plus a scheduled job, or pg_partman) and show it working.
4. Compare deleting the oldest month with `DELETE` versus detaching and dropping the partition (time, bloat, locks).
5. Write a short recommendation on when partitioning is and isn't worth it for this workload.

## What to hand in

A link to the scripts and a text answer with plans, timings and the recommendation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct partitioned schema | 4 |
| Plan and timing comparison | 4 |
| Partition automation | 3 |
| Retention comparison and recommendation | 4 |
