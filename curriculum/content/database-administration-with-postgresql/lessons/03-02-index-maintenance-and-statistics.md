---
title: Index maintenance and statistics
module: 3
position: 2
minutes: 35
objectives:
  - Find unused and duplicate indexes
  - Rebuild indexes safely
  - Keep planner statistics accurate
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: The statistics collector views"
    url: https://www.postgresql.org/docs/16/monitoring-stats.html
  - title: "PostgreSQL 16 documentation: REINDEX"
    url: https://www.postgresql.org/docs/16/sql-reindex.html
  - title: "PostgreSQL 16 documentation: Statistics used by the planner"
    url: https://www.postgresql.org/docs/16/planner-stats.html
---

## Why this matters

Indexes make reads fast but cost disk space, memory and write time: every insert and update must maintain every index on the table. Over years, databases accumulate indexes nobody uses, duplicates added by different developers, and bloated indexes after heavy updates. Meanwhile, the query planner's decisions depend on **statistics** about data distribution; stale or too-coarse statistics lead to bad plans and sudden slowdowns. Keeping both healthy is routine DBA work with large payoffs.

## Finding unused and duplicate indexes

PostgreSQL counts index scans in `pg_stat_user_indexes` (since the last statistics reset; check on all replicas too, because counts are per server).

```sql
CREATE TABLE orders (id bigint PRIMARY KEY, customer_id int, status text, created_at timestamptz, total numeric);
INSERT INTO orders SELECT g, g % 5000, (ARRAY['new','paid','shipped','cancelled'])[1 + g % 4],
       now() - (g % 365) * interval '1 day', (g % 1000) + 0.99 FROM generate_series(1, 200000) g;
CREATE INDEX orders_customer_idx ON orders (customer_id);
CREATE INDEX orders_customer_created_idx ON orders (customer_id, created_at);   -- makes the first one redundant
CREATE INDEX orders_status_idx ON orders (status);                               -- low selectivity, rarely useful
CREATE INDEX orders_total_idx ON orders (total);                                 -- nobody queries by total
ANALYZE orders;
SELECT count(*) FROM orders WHERE customer_id = 42 AND created_at > now() - interval '30 days';
SELECT count(*) FROM orders WHERE customer_id = 77;
SELECT * FROM orders WHERE id = 12345;
```

```sql
SELECT indexrelname AS index, idx_scan AS scans, pg_size_pretty(pg_relation_size(indexrelid)) AS size
FROM pg_stat_user_indexes WHERE relname = 'orders' ORDER BY idx_scan, indexrelname;

-- indexes whose columns are a leading prefix of another index on the same table
SELECT a.indexrelid::regclass AS redundant, b.indexrelid::regclass AS covered_by
FROM pg_index a JOIN pg_index b ON a.indrelid = b.indrelid AND a.indexrelid <> b.indexrelid
WHERE a.indrelid = 'orders'::regclass
  AND b.indkey::text LIKE a.indkey::text || ' %'      -- a's columns are the leading columns of b
  AND NOT a.indisunique;
```

```text
            index            | scans |  size   
-----------------------------+-------+---------
 orders_status_idx           |     0 | 1368 kB
 orders_total_idx            |     0 | 4416 kB
 orders_customer_created_idx |     1 | 6184 kB
 orders_customer_idx         |     1 | 1400 kB
 orders_pkey                 |     1 | 4408 kB
(5 rows)

      redundant      |         covered_by          
---------------------+-----------------------------
 orders_customer_idx | orders_customer_created_idx
(1 row)
```

Two indexes were never used (`status` and `total`). The redundancy check finds that `orders_customer_idx` covers only the leading column of `orders_customer_created_idx`: the planner happened to use each once, but the composite index can serve both queries, so the single-column one only adds write cost. Before dropping anything, check over a representative period (including month-end jobs), on replicas, and whether an index enforces a constraint; drop with `DROP INDEX CONCURRENTLY` to avoid blocking writes.

## Rebuilding indexes

Indexes bloat with updates and deletes. `REINDEX INDEX CONCURRENTLY name` (PostgreSQL 12+) rebuilds without blocking reads and writes (it takes longer and needs extra space). Also rebuild after some corruption cases (verify B-trees with the `amcheck` extension) and when switching collation library versions (glibc upgrades can change text sort order and corrupt index order).

```sql
UPDATE orders SET total = total + 1 WHERE id % 2 = 0;
SELECT pg_size_pretty(pg_relation_size('orders_total_idx')) AS total_idx_after_updates;
REINDEX INDEX CONCURRENTLY orders_total_idx;
SELECT pg_size_pretty(pg_relation_size('orders_total_idx')) AS total_idx_after_reindex;
```

```text
 total_idx_after_updates 
-------------------------
 10 MB
(1 row)

 total_idx_after_reindex 
-------------------------
 4416 kB
(1 row)
```

## Planner statistics

`ANALYZE` (run by autovacuum) samples tables and stores per-column statistics: null fraction, distinct values, most common values and histograms. When estimates are wrong, plans go wrong (nested loops over millions of rows, ignored indexes).

```sql
SELECT attname, n_distinct, null_frac FROM pg_stats WHERE tablename = 'orders' AND attname IN ('status', 'customer_id') ORDER BY attname;
-- in this data, a customer's orders always have the same status: the columns are correlated
EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF, COSTS ON) SELECT * FROM orders WHERE status = 'shipped' AND customer_id = 42;
CREATE STATISTICS orders_status_customer (dependencies) ON status, customer_id FROM orders;
ANALYZE orders;
EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF, COSTS ON) SELECT * FROM orders WHERE status = 'shipped' AND customer_id = 42;
```

```text
   attname   | n_distinct | null_frac 
-------------+------------+-----------
 customer_id |       5000 |         0
 status      |          4 |         0
(2 rows)

                                                 QUERY PLAN                                                 
------------------------------------------------------------------------------------------------------------
 Bitmap Heap Scan on orders  (cost=4.60..149.75 rows=10 width=32) (actual rows=40 loops=1)
   Recheck Cond: (customer_id = 42)
   Filter: (status = 'shipped'::text)
   Heap Blocks: exact=80
   ->  Bitmap Index Scan on orders_customer_idx  (cost=0.00..4.59 rows=40 width=0) (actual rows=80 loops=1)
         Index Cond: (customer_id = 42)
(6 rows)

                                                 QUERY PLAN                                                 
------------------------------------------------------------------------------------------------------------
 Bitmap Heap Scan on orders  (cost=4.60..149.76 rows=40 width=33) (actual rows=40 loops=1)
   Recheck Cond: (customer_id = 42)
   Filter: (status = 'shipped'::text)
   Heap Blocks: exact=80
   ->  Bitmap Index Scan on orders_customer_idx  (cost=0.00..4.59 rows=40 width=0) (actual rows=80 loops=1)
         Index Cond: (customer_id = 42)
(6 rows)
```

Without extended statistics, the planner assumes the two conditions are independent: 40 rows for the customer × 1/4 for the status = an estimate of 10 rows, when 40 actually match. After `CREATE STATISTICS` and `ANALYZE`, it knows status depends on customer and estimates 40 correctly. On larger queries, a fourfold misestimate can flip join methods and turn milliseconds into minutes. (The index scan's 80 rows include old row versions from the earlier update, which the table check discards.)

Fixes for poor estimates: run `ANALYZE` after bulk loads; raise the statistics target for skewed columns (`ALTER TABLE ... ALTER COLUMN ... SET STATISTICS 1000`); use **extended statistics** for correlated columns (`CREATE STATISTICS ... (dependencies, ndistinct, mcv) ON a, b FROM t`), since the planner otherwise assumes columns are independent.

## Common mistakes

- **Dropping an "unused" index** that a monthly job or a replica relies on.
- **Many overlapping indexes** slowing writes.
- **Plain `REINDEX`** on busy tables (locks writes).
- **Skipping `ANALYZE`** after bulk loads.
- **Ignoring collation changes** during OS upgrades.

## Try it

A table has indexes on (a), (a, b), (b) and (a, b, c). Queries filter by a; by a and b; by b; and by a, b and c. Which indexes could you drop?

Possible answer: (a) and (a, b) are covered by (a, b, c) as leading prefixes, so queries on a or on a and b can use the composite index; drop both after confirming with `pg_stat_user_indexes` and `EXPLAIN` (the bigger index is a bit slower to scan, usually acceptable). Keep (b), because b isn't a leading column of the others. Keep (a, b, c).

## Summary

- Find unused and redundant indexes with `pg_stat_user_indexes` and prefix checks; verify over time and on replicas; drop concurrently.
- Rebuild bloated or suspect indexes with `REINDEX CONCURRENTLY`; check integrity with `amcheck`; watch collation changes.
- Keep statistics accurate with ANALYZE, higher statistics targets for skewed columns and extended statistics for correlated columns.

## Key terms

- **pg_stat_user_indexes:** View of index usage counters.
- **Redundant index:** One whose columns are a leading prefix of another.
- **REINDEX CONCURRENTLY:** Rebuilding an index without blocking writes.
- **ANALYZE:** Collecting planner statistics.
- **Extended statistics:** Statistics on combinations of columns.
- **amcheck:** Extension that verifies index integrity.
