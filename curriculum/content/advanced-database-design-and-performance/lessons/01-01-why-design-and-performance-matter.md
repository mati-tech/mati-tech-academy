---
title: Why design and performance matter
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain how schema and query design affect performance
  - Describe how PostgreSQL stores and reads data
  - Set up a lab database
skills: [database-schema-design, query-performance-tuning]
sources:
  - title: "PostgreSQL documentation: database physical storage"
    url: https://www.postgresql.org/docs/current/storage.html
  - title: "PostgreSQL downloads"
    url: https://www.postgresql.org/download/
---

## Why this matters

Most applications are only as fast as their slowest queries, and only as correct as their data. A query that takes 5 ms with 1 000 rows can take 50 seconds with 10 million, and a missing constraint can let corrupt data in for years. The SQL Fundamentals course taught you to write queries; this course teaches you to design schemas and queries that stay correct and fast as data and traffic grow. Examples use **PostgreSQL**, and every output shown was produced by running the SQL on PostgreSQL 16.

## Where time goes

A database spends time on:

- **Reading pages** from disk or memory: PostgreSQL stores tables and indexes in 8 KB **pages**; reading fewer pages is the main way to be faster.
- **CPU** work: filtering, sorting, joining, aggregating.
- **Waiting**: for locks held by other transactions, for I/O, for network round trips.
- **Writing**: every insert or update also writes the **write-ahead log (WAL)** and updates indexes.

Good design reduces all four: fewer pages read thanks to indexes and compact rows, less work thanks to good plans, less waiting thanks to short transactions.

## How PostgreSQL stores a table

A table is a **heap**: rows in no particular order across pages. Without an index, finding rows means a **sequential scan** of every page. An **index** is a separate structure (usually a B-tree) that maps values to row locations, so the database can jump to the right pages.

```sql
CREATE TABLE orders (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id int NOT NULL,
    created_at  timestamptz NOT NULL,
    total       numeric(10, 2) NOT NULL
);
DO $$ BEGIN PERFORM setseed(0.42); END $$;   -- repeatable random data
INSERT INTO orders (customer_id, created_at, total)
SELECT (random() * 50000)::int + 1,
       timestamptz '2026-01-01' + random() * interval '365 days',
       round((100 + random() * 5000)::numeric, 2)
FROM generate_series(1, 500000);
ANALYZE orders;
SELECT pg_size_pretty(pg_relation_size('orders')) AS table_size,
       (SELECT count(*) FROM orders) AS row_count,
       pg_relation_size('orders') / 8192 AS pages;
```

```text
 table_size | row_count | pages 
------------+-----------+-------
 29 MB      |    500000 |  3677
(1 row)
```

Now compare finding one customer's orders with and without an index (`EXPLAIN (ANALYZE, BUFFERS)` runs the query and reports the plan, time and pages touched):

```sql
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF) SELECT * FROM orders WHERE customer_id = 4242;
CREATE INDEX orders_customer_idx ON orders (customer_id);
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF) SELECT * FROM orders WHERE customer_id = 4242;
```

```text
                        QUERY PLAN                         
-----------------------------------------------------------
 Gather (actual rows=9 loops=1)
   Workers Planned: 2
   Workers Launched: 2
   Buffers: shared hit=3677
   ->  Parallel Seq Scan on orders (actual rows=3 loops=3)
         Filter: (customer_id = 4242)
         Rows Removed by Filter: 166664
         Buffers: shared hit=3677
 Planning:
   Buffers: shared hit=69
 Planning Time: 0.314 ms
 Execution Time: 20.873 ms
(12 rows)

                               QUERY PLAN                               
------------------------------------------------------------------------
 Bitmap Heap Scan on orders (actual rows=9 loops=1)
   Recheck Cond: (customer_id = 4242)
   Heap Blocks: exact=9
   Buffers: shared hit=9 read=3
   ->  Bitmap Index Scan on orders_customer_idx (actual rows=9 loops=1)
         Index Cond: (customer_id = 4242)
         Buffers: shared read=3
 Planning:
   Buffers: shared hit=20 read=1
 Planning Time: 0.204 ms
 Execution Time: 0.080 ms
(11 rows)
```

Without the index, PostgreSQL reads every page of the table (the `Buffers` line shows how many) to find about ten rows; with it, it reads a handful of pages. The difference grows with the table: this is the single most important performance idea in the course.

## Setting up your lab

Install PostgreSQL 16 or 17 locally (packages or Docker: `docker run -e POSTGRES_PASSWORD=... -p 5432:5432 postgres:17`), connect with `psql` or DBeaver, and generate test data with `generate_series` as above. Always test performance with **realistic data volumes**: plans for 100 rows tell you nothing about 10 million.

## Common mistakes

- **Testing with tiny datasets.**
- **Optimising before measuring.**
- **Ignoring data integrity** in pursuit of speed.
- **Assuming the database is the problem** when the application sends thousands of queries.

## Try it

In your lab, create the `orders` table with 500 000 rows, then run `EXPLAIN (ANALYZE, BUFFERS)` for `SELECT count(*) FROM orders WHERE total > 5000;`. Does an index on `total` help? Why or why not?

Possible answer: only about 2% of rows have `total > 5000`, so an index on `total` can help. For a condition matching most rows (`total > 200`), the planner will prefer a sequential scan because reading most pages anyway is cheaper than jumping around via an index.

## Summary

- Performance is mostly about reading fewer pages, doing less work, waiting less and writing efficiently.
- Tables are heaps of 8 KB pages; without an index, lookups scan every page.
- Use EXPLAIN ANALYZE with realistic data volumes to measure, and keep correctness first.

## Key terms

- **Page:** PostgreSQL's 8 KB unit of storage.
- **Heap:** The unordered storage of a table's rows.
- **Sequential scan:** Reading every page of a table.
- **Index:** A structure for finding rows without a full scan.
- **WAL:** The write-ahead log of all changes.
- **EXPLAIN ANALYZE:** Runs a query and reports its actual plan and timing.
