---
title: Database tuning exercise
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Using PostgreSQL (or SQLite if PostgreSQL isn't available), create a schema for an application you know with realistic data volumes (at least a million rows in the largest table).

1. Write five representative queries, including one that the application would naturally run in an N+1 loop.
2. Measure each with `EXPLAIN ANALYZE` (or `EXPLAIN QUERY PLAN` and timing) and record plans and times.
3. Fix problems: indexes (including a composite index), rewriting the N+1 as a join or batch, keyset pagination.
4. Measure again; report improvements and the write cost of the indexes you added (time to insert 100,000 rows before and after).

## What to hand in

A link to your SQL and scripts, and a text answer with plans, timings and conclusions.

## How it's graded

| Criterion | Points |
| --- | --- |
| Realistic schema and data | 3 |
| Correct plan analysis | 4 |
| Effective fixes | 5 |
| Honest trade-off measurement | 3 |
