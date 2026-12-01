---
title: Indexes and performance basics
module: 4
position: 3
minutes: 30
objectives:
  - Explain what an index is and how it speeds up lookups
  - Read a simple query plan with EXPLAIN and EXPLAIN ANALYZE
  - Decide which columns to index, and when an index won't help
  - Describe the costs of indexes
skills: [database-performance-security]
sources:
  - title: "PostgreSQL documentation: Indexes"
    url: https://www.postgresql.org/docs/current/indexes.html
  - title: "PostgreSQL documentation: Using EXPLAIN"
    url: https://www.postgresql.org/docs/current/using-explain.html
  - title: "PostgreSQL documentation: Indexes and ORDER BY"
    url: https://www.postgresql.org/docs/current/indexes-ordering.html
---

## Why this matters

With ten books, every query is instant. With ten million orders, a query that reads the whole table can take seconds, and a busy website runs that query hundreds of times a minute. An **index** is usually the single biggest performance fix in a database, and choosing indexes is part of every developer's job.

## What an index is

Think of the index at the back of a textbook. To find "photosynthesis", you don't read all 400 pages: you look it up in the sorted index, which points to page 212.

A database index works the same way. It's a separate, sorted structure (by default a **B-tree**) that maps a column's values to the rows that contain them. Without an index, the database must read every row and check it: a **sequential scan**. With one, it jumps almost straight to the matching rows.

## A million rows to experiment with

Make a big table in the bookshop database. `generate_series` creates rows for testing; this takes a few seconds:

```sql
CREATE TABLE big_orders AS
SELECT g AS id,
       (g % 50000) + 1 AS customer_id,
       DATE '2020-01-01' + (g % 2000) AS ordered_on,
       round((random() * 100)::numeric, 2) AS total
FROM generate_series(1, 1000000) AS g;
ANALYZE big_orders;
```

One million orders from 50,000 customers. `ANALYZE` collects statistics that PostgreSQL uses to plan queries.

## EXPLAIN: how will the query run?

Put `EXPLAIN` before a query to see the **plan**, without running it. `EXPLAIN ANALYZE` actually runs the query and adds real timings:

```sql
EXPLAIN ANALYZE SELECT * FROM big_orders WHERE customer_id = 4242;
```

```text
 Gather  (cost=1000.00..12610.33 rows=20 width=18) (actual time=0.451..26.626 rows=20 loops=1)
   Workers Planned: 2
   ->  Parallel Seq Scan on big_orders  (cost=0.00..11608.33 rows=8 width=18) (actual time=1.850..21.003 rows=7 loops=3)
         Filter: (customer_id = 4242)
         Rows Removed by Filter: 333327
 Execution Time: 26.680 ms
```

How to read it:

- **Seq Scan** means reading every row. Here PostgreSQL even used three processes in parallel to do it faster.
- **Rows Removed by Filter: 333327** (per process): almost a million rows were read and thrown away to find 20.
- **cost** is PostgreSQL's estimate in its own units; **actual time** is in milliseconds. Your numbers will differ by computer; compare them before and after a change on the same machine.

Now add an index on the column we search by:

```sql
CREATE INDEX big_orders_customer_idx ON big_orders (customer_id);
EXPLAIN ANALYZE SELECT * FROM big_orders WHERE customer_id = 4242;
```

```text
 Bitmap Heap Scan on big_orders  (cost=4.58..81.48 rows=20 width=18) (actual time=0.030..0.102 rows=20 loops=1)
   Recheck Cond: (customer_id = 4242)
   ->  Bitmap Index Scan on big_orders_customer_idx  (cost=0.00..4.58 rows=20 width=0) (actual time=0.020..0.020 rows=20 loops=1)
         Index Cond: (customer_id = 4242)
 Execution Time: 0.120 ms
```

From about 27 ms to about 0.1 ms: roughly 200 times faster, and the gap grows as the table grows. The plan now uses the index (**Index Scan** or **Bitmap Index Scan**) instead of reading everything.

## When an index doesn't help

Indexes help when a query needs a **small part** of the table. If it needs most of it, reading the table straight through is cheaper, and PostgreSQL's planner knows that:

```sql
EXPLAIN SELECT * FROM big_orders WHERE customer_id > 100;
```

```text
 Seq Scan on big_orders  (cost=0.00..18900.00 rows=997855 width=18)
   Filter: (customer_id > 100)
```

Almost every row matches, so the index is ignored. Other situations where an index on a column usually isn't used:

- a function or calculation is applied to the column: `WHERE lower(email) = '...'` can't use a plain index on `email` (you'd need an index on `lower(email)`);
- a pattern starts with a wildcard: `WHERE title LIKE '%peace'`;
- the table is tiny: scanning 10 rows is faster than using an index.

## What to index

| Index this | Why |
| --- | --- |
| Primary keys and UNIQUE columns | Done for you: PostgreSQL creates these indexes automatically |
| Foreign key columns used in joins (`orders.customer_id`) | PostgreSQL does **not** index foreign keys automatically, and joins and "orders of customer X" use them constantly |
| Columns you often filter on with `=` or ranges, when the filter is selective (`email`, `ordered_on`) | Turns a full scan into a quick lookup |
| Columns you sort by with `LIMIT` (`ORDER BY ordered_on DESC LIMIT 20`) | The index is already sorted, so the newest 20 can be read directly |

An index can cover several columns, for example `CREATE INDEX ON orders (customer_id, ordered_on);` for "this customer's orders by date". Column order matters: it helps queries that filter on the first column.

`\di` in psql lists indexes; `\d big_orders` shows the indexes of one table. In the bookshop you'll see `books_pkey`, `customers_email_key` and others, all created automatically by primary key and unique constraints.

## Indexes aren't free

```sql
SELECT pg_size_pretty(pg_relation_size('big_orders')) AS table_size,
       pg_size_pretty(pg_relation_size('big_orders_customer_idx')) AS index_size;
```

```text
 table_size | index_size
------------+------------
 50 MB      | 7600 kB
```

- **Space:** every index is stored on disk alongside the table.
- **Slower writes:** every `INSERT`, `UPDATE` and `DELETE` must also update every index on the table.

So don't index every column "just in case". Index for the queries you actually run, check with `EXPLAIN ANALYZE` that the index is used and helps, and drop indexes nobody uses (`DROP INDEX big_orders_customer_idx;`).

## Other performance basics

- **Select only the columns you need**, instead of `SELECT *`, especially with large text columns.
- **Use LIMIT** for pages of results instead of fetching thousands of rows.
- **Avoid running a query per row in a loop** in your application code: one join that returns 100 rows beats 100 separate queries.

When you've finished experimenting, remove the test table: `DROP TABLE big_orders;`

## Try it

1. Create `big_orders` and time `SELECT count(*) FROM big_orders WHERE ordered_on = DATE '2024-06-01';` with `EXPLAIN ANALYZE`. Add an index on `ordered_on` and compare.
2. Does your index help `WHERE ordered_on >= DATE '2020-01-01'`? Check the plan and explain why.
3. Run `EXPLAIN ANALYZE SELECT * FROM big_orders ORDER BY total DESC LIMIT 10;`, add an index on `total`, and compare.
4. In the bookshop, which foreign key columns would you index if the shop had millions of orders?
5. Drop `big_orders`.

## Summary

- An index is a sorted structure that lets the database find rows without reading the whole table.
- `EXPLAIN` shows the plan; `EXPLAIN ANALYZE` runs it with real timings. Look for Seq Scan versus Index Scan.
- Indexes help selective lookups, joins on foreign keys and sorted LIMIT queries; not queries that read most rows.
- Primary keys and unique constraints are indexed automatically; foreign keys aren't.
- Indexes cost disk space and slow down writes: add them for real queries and verify they help.

## Key terms

- **Index:** A data structure that speeds up finding rows by the values of one or more columns.
- **B-tree:** The default, sorted index type in PostgreSQL.
- **Sequential scan:** Reading every row of a table.
- **Query plan:** The steps the database chooses to execute a query, shown by EXPLAIN.
- **Selectivity:** How small a fraction of rows a condition matches; selective conditions benefit most from indexes.
