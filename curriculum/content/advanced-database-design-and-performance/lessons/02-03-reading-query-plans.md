---
title: Reading query plans
module: 2
position: 3
minutes: 30
objectives:
  - Read EXPLAIN and EXPLAIN ANALYZE output
  - Recognise scan and join types
  - Spot bad row estimates
skills: [query-performance-tuning]
sources:
  - title: "PostgreSQL: using EXPLAIN"
    url: https://www.postgresql.org/docs/current/using-explain.html
  - title: "PostgreSQL: extended statistics"
    url: https://www.postgresql.org/docs/current/planner-stats.html#PLANNER-STATS-EXTENDED
  - title: "explain.dalibo.com: plan visualiser"
    url: https://explain.dalibo.com/
---

## Why this matters

When a query is slow, the plan tells you why: which tables it scanned, which indexes it used, how it joined, and where the time went. Reading plans is the core diagnostic skill of database performance work, and it's what separates guessing from fixing.

## Plan anatomy

A plan is a tree of **nodes**; each node gets rows from its children. Read it from the **innermost** (most indented) nodes outwards. With `EXPLAIN ANALYZE`, each node shows:

- `cost=start..total`: the planner's **estimate** in arbitrary units.
- `rows=`: **estimated** rows (in the cost part) and **actual** rows (in the actual part).
- `actual time=start..total`: milliseconds, **per loop**.
- `loops=`: how many times the node ran (multiply time and rows by loops).
- `Buffers: shared hit / read`: pages from cache / from disk (with `BUFFERS`).

Common nodes:

| Node | Meaning |
|---|---|
| Seq Scan | Reads the whole table |
| Index Scan | Walks an index and fetches rows from the table |
| Index Only Scan | Answers from the index alone |
| Bitmap Index/Heap Scan | Collects matches from an index, then reads table pages in physical order |
| Nested Loop, Hash Join, Merge Join | Join strategies (lesson 3.1) |
| Sort, Hash, Aggregate, Limit | As named; watch for sorts spilling to disk ("external merge") |

## Estimates versus reality

The planner chooses plans from **statistics** (row counts, distinct values, common values, histograms) gathered by `ANALYZE`. When estimates are far from actual rows, it can choose a bad plan. A classic cause is **correlated columns**: the planner assumes conditions are independent.

```sql
DO $$ BEGIN PERFORM setseed(0.3); END $$;
CREATE TABLE addresses (id bigint PRIMARY KEY, city text NOT NULL, region text NOT NULL, street text NOT NULL);
INSERT INTO addresses
SELECT g, x.city, c.region, 'street ' || (random() * 500)::int
FROM generate_series(1, 300000) g
CROSS JOIN LATERAL (SELECT (ARRAY['Kazan','Naberezhnye Chelny','Moscow','Zelenograd','Perm','Berezniki'])[1 + (g % 6)] AS city) x
CROSS JOIN LATERAL (SELECT CASE WHEN x.city IN ('Kazan','Naberezhnye Chelny') THEN 'Tatarstan'
                                WHEN x.city IN ('Moscow','Zelenograd') THEN 'Moscow' ELSE 'Perm Krai' END AS region) c;
ANALYZE addresses;
EXPLAIN (ANALYZE, COSTS ON, TIMING OFF, SUMMARY OFF)
SELECT count(*) FROM addresses WHERE city = 'Kazan' AND region = 'Tatarstan';
CREATE STATISTICS addr_city_region (dependencies) ON city, region FROM addresses;
ANALYZE addresses;
EXPLAIN (ANALYZE, COSTS ON, TIMING OFF, SUMMARY OFF)
SELECT count(*) FROM addresses WHERE city = 'Kazan' AND region = 'Tatarstan';
```

```text
                                                      QUERY PLAN                                                      
----------------------------------------------------------------------------------------------------------------------
 Finalize Aggregate  (cost=6214.98..6214.99 rows=1 width=8) (actual rows=1 loops=1)
   ->  Gather  (cost=6214.87..6214.98 rows=1 width=8) (actual rows=2 loops=1)
         Workers Planned: 1
         Workers Launched: 1
         ->  Partial Aggregate  (cost=5214.87..5214.88 rows=1 width=8) (actual rows=1 loops=2)
               ->  Parallel Seq Scan on addresses  (cost=0.00..5190.06 rows=9925 width=0) (actual rows=25000 loops=2)
                     Filter: ((city = 'Kazan'::text) AND (region = 'Tatarstan'::text))
                     Rows Removed by Filter: 125000
(8 rows)

                                                      QUERY PLAN                                                       
-----------------------------------------------------------------------------------------------------------------------
 Finalize Aggregate  (cost=6263.54..6263.55 rows=1 width=8) (actual rows=1 loops=1)
   ->  Gather  (cost=6263.43..6263.54 rows=1 width=8) (actual rows=2 loops=1)
         Workers Planned: 1
         Workers Launched: 1
         ->  Partial Aggregate  (cost=5263.43..5263.44 rows=1 width=8) (actual rows=1 loops=2)
               ->  Parallel Seq Scan on addresses  (cost=0.00..5190.06 rows=29347 width=0) (actual rows=25000 loops=2)
                     Filter: ((city = 'Kazan'::text) AND (region = 'Tatarstan'::text))
                     Rows Removed by Filter: 125000
(8 rows)
```

Before extended statistics, the planner multiplies the two selectivities (1/6 × 1/3) and estimates only about 40% of the real row count (9 925 rows per worker instead of 25 000); after `CREATE STATISTICS` it knows city determines region and the estimate is close (29 347). On a bigger query, such a misestimate can lead to a nested loop over far more rows than expected.

## A plan-reading checklist

1. Where is the **time**? Find the node with the largest actual time × loops.
2. **Estimated vs actual rows**: a large mismatch (10× or more) points to stale or insufficient statistics, correlated columns, or functions the planner can't see through.
3. **Seq Scans on large tables** with selective filters: missing or unusable index?
4. **Rows Removed by Filter** large: the index or join isn't selective enough.
5. **Sorts and hashes spilling to disk**: raise `work_mem` for that query or avoid the sort with an index.
6. **High loops** on inner nodes of nested loops: often a misestimate upstream.
7. **Buffers read** (from disk) vs hit (cache): cold cache or a too-large working set.

Paste long plans into a visualiser such as explain.dalibo.com to see the tree and hot spots.

## Fixes for bad estimates

- Run `ANALYZE` (autovacuum usually does, but not after big bulk loads in a transaction).
- Increase the statistics target for skewed columns: `ALTER TABLE t ALTER COLUMN c SET STATISTICS 1000`.
- Extended statistics for correlated columns (`dependencies`, `ndistinct`, `mcv`).
- Rewrite conditions the planner can't estimate (functions on columns, complex expressions).

## Common mistakes

- **Reading only the top line** of a plan.
- **Forgetting to multiply by loops.**
- **Running EXPLAIN ANALYZE on writes in production** (it executes them; wrap in a transaction and roll back).
- **Benchmarking on a cold or tiny dataset.**
- **Blaming the planner** before checking statistics.

## Try it

A plan shows `Nested Loop (actual rows=850000)` whose outer node estimated `rows=12` but returned `rows=85000`. What's likely wrong and what do you try?

Possible answer: the planner badly underestimated the outer rows (12 vs 85 000), so it chose a nested loop that runs the inner side 85 000 times. Check whether statistics are stale (run ANALYZE), whether the filter involves correlated columns (create extended statistics) or a function on a column (rewrite or add an expression index); with good estimates it would likely choose a hash join.

## Summary

- Plans are trees: read inside-out, compare estimated with actual rows, and multiply time by loops.
- Know the scan and join nodes and spot sequential scans, big filters, disk sorts and misestimates.
- Fix estimates with ANALYZE, higher statistics targets, extended statistics and rewrites.

## Key terms

- **Query plan:** The steps the database uses to run a query.
- **Cost:** The planner's estimate of work, in arbitrary units.
- **Statistics:** Data about column distributions used for estimates.
- **Misestimate:** A large gap between estimated and actual rows.
- **Extended statistics:** Statistics on combinations of columns.
