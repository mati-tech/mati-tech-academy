---
title: Measure and fix bloat
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

1. Create a table with at least 500,000 rows and an index, then run a workload of updates and deletes affecting at least half the rows.
2. Measure table and index size, dead tuples (`pg_stat_user_tables`) and free space (`pgstattuple`) before and after.
3. Compare three remedies on copies of the table: plain `VACUUM`, `VACUUM FULL` and `REINDEX CONCURRENTLY` (for the index), recording size, time and the locks each needs.
4. Recommend autovacuum settings for this table and explain how you would monitor it.

## What to hand in

A link to your scripts, and a text answer with measurements and recommendations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Realistic workload and setup | 3 |
| Accurate measurements | 4 |
| Correct comparison of remedies and locks | 5 |
| Sensible autovacuum and monitoring advice | 3 |
