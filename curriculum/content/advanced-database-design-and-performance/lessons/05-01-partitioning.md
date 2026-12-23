---
title: Partitioning
module: 5
position: 1
minutes: 30
objectives:
  - Partition tables by range, list or hash
  - Use partition pruning
  - Manage partitions over time
skills: [database-concurrency-scaling]
sources:
  - title: "PostgreSQL: table partitioning"
    url: https://www.postgresql.org/docs/current/ddl-partitioning.html
  - title: "pg_partman extension"
    url: https://github.com/pgpartman/pg_partman
---

## Why this matters

Some tables grow without limit: events, logs, payments, sensor readings. At billions of rows, even indexed queries, vacuuming and deleting old data become slow and risky. **Partitioning** splits one logical table into smaller physical pieces, so queries touch only relevant pieces and old data can be dropped in a second.

## Declarative partitioning

You create a **partitioned table** with a partition key, then **partitions** that hold ranges or lists of key values:

- **Range**: by time (one partition per month) or ID ranges. The most common.
- **List**: by discrete values (country, tenant, region).
- **Hash**: spread rows evenly across N partitions by a hash of the key, when there's no natural range.

Queries go to the parent table; PostgreSQL routes inserts and **prunes** partitions that can't contain matching rows.

```sql
CREATE TABLE events (
    id         bigint GENERATED ALWAYS AS IDENTITY,
    created_at timestamptz NOT NULL,
    user_id    int NOT NULL,
    kind       text NOT NULL,
    PRIMARY KEY (id, created_at)                       -- the partition key must be part of unique keys
) PARTITION BY RANGE (created_at);

DO $$
DECLARE m date;
BEGIN
  FOR m IN SELECT generate_series(date '2026-01-01', date '2026-12-01', interval '1 month')::date LOOP
    EXECUTE format('CREATE TABLE events_%s PARTITION OF events FOR VALUES FROM (%L) TO (%L)',
                   to_char(m, 'YYYY_MM'), m, m + interval '1 month');
  END LOOP;
  PERFORM setseed(0.6);
END $$;
CREATE TABLE events_default PARTITION OF events DEFAULT;
CREATE INDEX ON events (user_id, created_at);           -- created on every partition

INSERT INTO events (created_at, user_id, kind)
SELECT timestamptz '2026-01-01' + random() * interval '364 days', (random() * 10000)::int,
       (ARRAY['view','click','purchase'])[1 + (random() * 2)::int]
FROM generate_series(1, 600000);
ANALYZE events;

SELECT tableoid::regclass AS partition, count(*) FROM events GROUP BY 1 ORDER BY 1 LIMIT 3;
EXPLAIN (COSTS OFF) SELECT count(*) FROM events WHERE created_at >= '2026-11-01' AND created_at < '2026-12-01';
EXPLAIN (COSTS OFF) SELECT count(*) FROM events WHERE user_id = 42;
```

```text
   partition    | count 
----------------+-------
 events_2026_01 | 51390
 events_2026_02 | 45852
 events_2026_03 | 51052
(3 rows)

                                                                         QUERY PLAN                                                                         
------------------------------------------------------------------------------------------------------------------------------------------------------------
 Aggregate
   ->  Seq Scan on events_2026_11 events
         Filter: ((created_at >= '2026-11-01 00:00:00+03'::timestamp with time zone) AND (created_at < '2026-12-01 00:00:00+03'::timestamp with time zone))
(3 rows)

                                  QUERY PLAN                                  
------------------------------------------------------------------------------
 Aggregate
   ->  Append
         ->  Bitmap Heap Scan on events_2026_01 events_1
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_01_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_02 events_2
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_02_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_03 events_3
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_03_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_04 events_4
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_04_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_05 events_5
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_05_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_06 events_6
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_06_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_07 events_7
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_07_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_08 events_8
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_08_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_09 events_9
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_09_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_10 events_10
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_10_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_11 events_11
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_11_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Bitmap Heap Scan on events_2026_12 events_12
               Recheck Cond: (user_id = 42)
               ->  Bitmap Index Scan on events_2026_12_user_id_created_at_idx
                     Index Cond: (user_id = 42)
         ->  Seq Scan on events_default events_13
               Filter: (user_id = 42)
(52 rows)
```

The November query scans only the November partition (pruning); the query by `user_id` alone must check every partition, because the key isn't in the condition. Choose a partition key that your **important queries filter on**.

## Managing partitions over time

- **Create future partitions in advance** (a scheduled job, or the `pg_partman` extension); otherwise rows land in the default partition or inserts fail.
- **Drop or detach old partitions** instead of `DELETE`: `ALTER TABLE events DETACH PARTITION events_2026_01 CONCURRENTLY; DROP TABLE events_2026_01;` is instant and leaves no bloat. Detached partitions can also be archived.
- Indexes and vacuum work per partition, so maintenance is smaller and faster.

## When not to partition

Partitioning adds complexity: more tables, unique constraints must include the partition key, queries without the key touch all partitions, and too many partitions (thousands) slow planning. A well-indexed table of tens of millions of rows usually doesn't need it. Partition when you have a clear key used by most queries and a real need: very large tables, time-based retention, or maintenance windows that no longer fit.

## Common mistakes

- **Partitioning by a column queries don't filter on.**
- **Forgetting to create future partitions.**
- **Thousands of tiny partitions.**
- **Deleting old rows instead of dropping partitions.**
- **Partitioning small tables** for no benefit.

## Try it

A payments table grows by 30 million rows a month; reports query the last 3 months; regulations require keeping 5 years, after which data must be deleted. Design the partitioning.

Possible answer: range partitioning by `created_at`, one partition per month (60 live partitions for 5 years), created in advance by a scheduled job or pg_partman, with indexes per partition; reports filter on `created_at` so they touch three partitions; each month, detach and drop (or archive) the partition older than 5 years.

## Summary

- Partitioning splits a large table by range, list or hash; queries on the parent are routed and pruned.
- Choose a key that most queries filter on; include it in unique keys.
- Create future partitions in advance and drop old ones instead of deleting; don't partition without a real need.

## Key terms

- **Partitioned table:** A logical table made of physical partitions.
- **Partition key:** The column(s) that decide a row's partition.
- **Partition pruning:** Skipping partitions that can't match a query.
- **Range / list / hash partitioning:** Ways of splitting rows.
- **Detach partition:** Removing a partition from the parent table.
