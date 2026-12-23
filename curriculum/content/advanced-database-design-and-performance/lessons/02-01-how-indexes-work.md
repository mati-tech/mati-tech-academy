---
title: How indexes work
module: 2
position: 1
minutes: 30
objectives:
  - Explain B-tree structure and lookups
  - Describe index costs on writes
  - "Know when indexes are and aren't used"
skills: [query-performance-tuning]
sources:
  - title: "PostgreSQL: index types"
    url: https://www.postgresql.org/docs/current/indexes-types.html
  - title: "Use The Index, Luke: anatomy of an index"
    url: https://use-the-index-luke.com/sql/anatomy
---

## Why this matters

Indexes are the most powerful performance tool you have, and the most misused. Too few, and queries scan millions of rows; too many, and every insert slows down and memory fills with indexes nobody uses. Knowing how a B-tree works lets you predict which queries an index helps.

## The B-tree

PostgreSQL's default index is a **B-tree**: a balanced tree of pages.

- **Leaf pages** hold the indexed values in **sorted order**, each with a pointer (TID) to the row in the heap, and are linked to their neighbours.
- **Internal pages** hold separator keys pointing to lower levels.
- Every lookup goes from the root down to a leaf: the **depth** is small (3–4 levels even for hundreds of millions of rows), so finding a value takes only a few page reads.
- Because leaves are sorted and linked, a B-tree also supports **ranges** (`BETWEEN`, `<`, `>`), **prefix matches** (`LIKE 'abc%'`), and **ORDER BY** without sorting.

```sql
CREATE EXTENSION pageinspect;
DO $$ BEGIN PERFORM setseed(0.1); END $$;
CREATE TABLE users (id bigint PRIMARY KEY, email text NOT NULL, country text NOT NULL, created_at timestamptz NOT NULL);
INSERT INTO users
SELECT g, 'user' || g || '@example.com', (ARRAY['RU','RU','RU','KZ','BY','UZ','DE'])[1 + (random() * 6)::int],
       timestamptz '2024-01-01' + random() * interval '700 days'
FROM generate_series(1, 1000000) g;
CREATE INDEX users_email_idx ON users (email);
ANALYZE users;
SELECT level AS btree_levels_above_leaves, pg_size_pretty(pg_relation_size('users_email_idx')) AS index_size,
       pg_size_pretty(pg_relation_size('users')) AS table_size
FROM bt_metap('users_email_idx');
```

```text
 btree_levels_above_leaves | index_size | table_size 
---------------------------+------------+------------
                         2 | 39 MB      | 73 MB
(1 row)
```

A million emails need only a few levels: any lookup is a handful of page reads.

## When the planner uses an index

The planner compares **estimated costs**. An index helps when a condition is **selective** (returns a small fraction of rows). For conditions matching a large share of rows, jumping between index and heap is slower than scanning the table sequentially:

```sql
EXPLAIN (COSTS OFF) SELECT * FROM users WHERE email = 'user4242@example.com';
EXPLAIN (COSTS OFF) SELECT * FROM users WHERE email LIKE 'user42%';
EXPLAIN (COSTS OFF) SELECT * FROM users WHERE lower(email) = 'user4242@example.com';
CREATE INDEX users_country_idx ON users (country);
EXPLAIN (COSTS OFF) SELECT count(*) FROM users WHERE country = 'RU';
EXPLAIN (COSTS OFF) SELECT count(*) FROM users WHERE country = 'DE';
SELECT country, round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct FROM users GROUP BY country ORDER BY pct DESC;
```

```text
                      QUERY PLAN                      
------------------------------------------------------
 Index Scan using users_email_idx on users
   Index Cond: (email = 'user4242@example.com'::text)
(2 rows)

                 QUERY PLAN                 
--------------------------------------------
 Gather
   Workers Planned: 2
   ->  Parallel Seq Scan on users
         Filter: (email ~~ 'user42%'::text)
(4 rows)

                          QUERY PLAN                           
---------------------------------------------------------------
 Gather
   Workers Planned: 2
   ->  Parallel Seq Scan on users
         Filter: (lower(email) = 'user4242@example.com'::text)
(4 rows)

                     QUERY PLAN                     
----------------------------------------------------
 Finalize Aggregate
   ->  Gather
         Workers Planned: 2
         ->  Partial Aggregate
               ->  Parallel Seq Scan on users
                     Filter: (country = 'RU'::text)
(6 rows)

                     QUERY PLAN                     
----------------------------------------------------
 Aggregate
   ->  Bitmap Heap Scan on users
         Recheck Cond: (country = 'DE'::text)
         ->  Bitmap Index Scan on users_country_idx
               Index Cond: (country = 'DE'::text)
(5 rows)

 country | pct  
---------+------
 RU      | 41.6
 BY      | 16.7
 KZ      | 16.7
 UZ      | 16.7
 DE      |  8.3
(5 rows)
```

Observations:

- Equality on the indexed column uses the index.
- `LIKE 'user42%'` here is a sequential scan: the default B-tree uses the database's collation and can't do prefix matching unless built with `text_pattern_ops` (or the database uses the C collation).
- `lower(email)` can't use an index on `email`: the indexed value isn't the same expression (lesson 2.2 fixes this with an expression index).
- For the country with about 8% of rows ('DE'), the planner used the index (via a bitmap scan); for 'RU' with about 42% it chose a sequential scan, because it would read most pages anyway.

## The cost of indexes

Every index:

- **Slows writes**: each insert, and many updates, must update every index (and write more WAL).
- **Uses disk and memory**, competing with table data for cache.
- **Needs maintenance** (vacuum, occasional reindex).

Drop unused indexes. `pg_stat_user_indexes.idx_scan` shows how often each index has been used since statistics were reset.

## Other index types (preview)

Hash (equality only), **GIN** (arrays, JSONB, full-text), **GiST** (ranges, geometry, nearest-neighbour), **BRIN** (very large, naturally ordered tables such as time-series logs). Lesson 2.2 covers when to use them.

## Common mistakes

- **Indexing every column** "just in case".
- **Expecting an index to help non-selective conditions.**
- **Wrapping indexed columns in functions** in WHERE clauses.
- **Assuming `LIKE '%abc%'` can use a B-tree** (it can't; use trigram GIN indexes).
- **Never checking whether indexes are used.**

## Try it

A table has an index on `created_at`. Which of these can use it: (a) `WHERE created_at >= '2026-12-01'`; (b) `WHERE date(created_at) = '2026-12-01'`; (c) `ORDER BY created_at DESC LIMIT 10`?

Possible answer: (a) yes, a range on the indexed column; (b) no, the function hides the column (rewrite as `created_at >= '2026-12-01' AND created_at < '2026-12-02'`); (c) yes, the index is already sorted, so the database reads the last 10 entries without sorting the table.

## Summary

- B-trees keep values sorted in a shallow tree: few page reads per lookup, and support for ranges and ORDER BY.
- The planner uses an index when a condition is selective; for common values a sequential scan is cheaper.
- Indexes cost write speed, storage and memory: create them for real queries and drop unused ones.

## Key terms

- **B-tree:** A balanced, sorted tree index.
- **Leaf page:** The bottom level of an index, holding keys and row pointers.
- **Selectivity:** The fraction of rows a condition returns.
- **Bitmap scan:** Collecting matching row locations from an index, then reading heap pages in order.
- **Collation:** Rules for sorting and comparing text.
