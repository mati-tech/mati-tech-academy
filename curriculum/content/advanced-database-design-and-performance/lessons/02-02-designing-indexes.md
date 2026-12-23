---
title: Designing indexes
module: 2
position: 2
minutes: 30
objectives:
  - Design composite indexes with the right column order
  - Use covering, partial and expression indexes
  - Choose GIN, GiST and BRIN indexes
skills: [query-performance-tuning]
sources:
  - title: "PostgreSQL: multicolumn, partial and expression indexes"
    url: https://www.postgresql.org/docs/current/indexes-multicolumn.html
  - title: "PostgreSQL: index-only scans and covering indexes"
    url: https://www.postgresql.org/docs/current/indexes-index-only-scans.html
  - title: "Use The Index, Luke: concatenated indexes"
    url: https://use-the-index-luke.com/sql/where-clause/the-equals-operator/concatenated-keys
---

## Why this matters

One well-designed index can serve several important queries; ten poorly designed ones slow writes and still miss the slow query. Index design starts from the **queries** you actually run: their filters, joins, sort orders and selected columns.

## Composite indexes and column order

An index on `(a, b)` is sorted by `a`, then by `b` within each `a`. So it helps queries that filter on `a`, or on `a` and `b`, or filter on `a` and sort by `b`; it mostly doesn't help a filter on `b` alone. Rules of thumb:

1. Put columns used with **equality** first.
2. Then the column used for a **range** or **ORDER BY**.
3. Among equality columns, order by how queries use them (a column used alone in other queries goes first).

## Covering, partial and expression indexes

- **Covering index**: `INCLUDE` extra columns so the query can be answered from the index alone (**index-only scan**) without visiting the table.
- **Partial index**: index only rows matching a condition (`WHERE status = 'pending'`), small and fast when queries target that subset.
- **Expression index**: index a computed value (`lower(email)`, `date_trunc('day', created_at)`) so queries using the same expression can use it.

```sql
DO $$ BEGIN PERFORM setseed(0.2); END $$;
CREATE TABLE orders (id bigint PRIMARY KEY, customer_id int NOT NULL, status text NOT NULL,
                     created_at timestamptz NOT NULL, total numeric(10,2) NOT NULL);
INSERT INTO orders
SELECT g, 1 + (random() * 50000)::int,
       CASE WHEN random() < 0.02 THEN 'pending' WHEN random() < 0.05 THEN 'cancelled' ELSE 'delivered' END,
       timestamptz '2025-01-01' + random() * interval '700 days', round((100 + random() * 9000)::numeric, 2)
FROM generate_series(1, 1000000) g;
VACUUM ANALYZE orders;

-- "a customer's latest orders": equality on customer_id, sort on created_at
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT id, created_at, total FROM orders WHERE customer_id = 777 ORDER BY created_at DESC LIMIT 5;
CREATE INDEX orders_cust_created_idx ON orders (customer_id, created_at DESC) INCLUDE (total);
VACUUM ANALYZE orders;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT id, created_at, total FROM orders WHERE customer_id = 777 ORDER BY created_at DESC LIMIT 5;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT created_at, total FROM orders WHERE customer_id = 777 ORDER BY created_at DESC LIMIT 5;
```

```text
                              QUERY PLAN                               
-----------------------------------------------------------------------
 Limit (actual rows=5 loops=1)
   ->  Gather Merge (actual rows=5 loops=1)
         Workers Planned: 2
         Workers Launched: 2
         ->  Sort (actual rows=4 loops=3)
               Sort Key: created_at DESC
               Sort Method: quicksort  Memory: 25kB
               Worker 0:  Sort Method: quicksort  Memory: 25kB
               Worker 1:  Sort Method: quicksort  Memory: 25kB
               ->  Parallel Seq Scan on orders (actual rows=6 loops=3)
                     Filter: (customer_id = 777)
                     Rows Removed by Filter: 333328
(12 rows)

                                    QUERY PLAN                                    
----------------------------------------------------------------------------------
 Limit (actual rows=5 loops=1)
   ->  Index Scan using orders_cust_created_idx on orders (actual rows=5 loops=1)
         Index Cond: (customer_id = 777)
(3 rows)

                                      QUERY PLAN                                       
---------------------------------------------------------------------------------------
 Limit (actual rows=5 loops=1)
   ->  Index Only Scan using orders_cust_created_idx on orders (actual rows=5 loops=1)
         Index Cond: (customer_id = 777)
         Heap Fetches: 0
(4 rows)
```

Without a suitable index, PostgreSQL scans all million rows and sorts. With `(customer_id, created_at DESC)` it walks straight to the five newest entries for customer 777. When the query selects only indexed or included columns, it becomes an **Index Only Scan** with no heap fetches.

```sql
CREATE INDEX orders_pending_idx ON orders (created_at) WHERE status = 'pending';
CREATE INDEX orders_all_status_idx ON orders (status, created_at);
SELECT relname AS index, pg_size_pretty(pg_relation_size(oid)) AS size FROM pg_class
WHERE relname IN ('orders_pending_idx', 'orders_all_status_idx', 'orders_cust_created_idx') ORDER BY pg_relation_size(oid);
EXPLAIN (COSTS OFF) SELECT id FROM orders WHERE status = 'pending' AND created_at < now() - interval '2 days';
```

```text
          index          |  size  
-------------------------+--------
 orders_pending_idx      | 464 kB
 orders_all_status_idx   | 39 MB
 orders_cust_created_idx | 39 MB
(3 rows)

                                          QUERY PLAN                                          
----------------------------------------------------------------------------------------------
 Bitmap Heap Scan on orders
   Recheck Cond: ((created_at < (now() - '2 days'::interval)) AND (status = 'pending'::text))
   ->  Bitmap Index Scan on orders_pending_idx
         Index Cond: (created_at < (now() - '2 days'::interval))
(4 rows)
```

The partial index is a fraction of the size of the full `(status, created_at)` index, because it holds only pending orders, and the planner picks it for the "stuck pending orders" query.

## Specialised index types

| Type | Use for | Example |
|---|---|---|
| **GIN** | Many values per row: arrays, JSONB keys, full-text, trigrams (`pg_trgm` for `LIKE '%abc%'`) | `CREATE INDEX ON products USING gin (attributes jsonb_path_ops)` |
| **GiST** | Ranges, geometry, nearest-neighbour, exclusion constraints | `CREATE INDEX ON bookings USING gist (during)` |
| **BRIN** | Huge tables where values follow physical order (append-only logs by time) | `CREATE INDEX ON events USING brin (created_at)`: tiny, good for ranges |
| **Hash** | Equality only | Rarely better than B-tree |

## A process for index design

1. Find the most expensive queries (lesson 6.1).
2. For each, look at WHERE, JOIN, ORDER BY and selected columns.
3. Design one index that serves several queries if possible.
4. Check the plan with EXPLAIN ANALYZE on realistic data.
5. Measure write impact, and remove indexes that aren't used or are made redundant (an index on `(a)` is redundant next to `(a, b)`).

## Common mistakes

- **Wrong column order** in composite indexes.
- **Separate single-column indexes** where one composite index is needed.
- **Duplicate and redundant indexes.**
- **Huge full indexes** where a partial index would do.
- **Creating indexes on production without `CONCURRENTLY`**, blocking writes (`CREATE INDEX CONCURRENTLY` avoids the long lock).

## Try it

Design an index for: `SELECT id, title FROM tickets WHERE project_id = $1 AND status = 'open' ORDER BY priority DESC, created_at LIMIT 20;` where most tickets are closed.

Possible answer: a partial composite index: `CREATE INDEX CONCURRENTLY ON tickets (project_id, priority DESC, created_at) INCLUDE (title) WHERE status = 'open';` Equality column first, then the sort columns in query order, only open tickets, and the selected column included for an index-only scan.

## Summary

- Design indexes from real queries: equality columns first, then range or sort columns.
- Covering (INCLUDE), partial and expression indexes make indexes smaller and more useful.
- Use GIN, GiST and BRIN for special data; verify with EXPLAIN ANALYZE, build with CONCURRENTLY and remove redundant indexes.

## Key terms

- **Composite index:** An index on several columns.
- **Covering index:** An index containing all columns a query needs.
- **Index-only scan:** Answering a query from the index without reading the table.
- **Partial index:** An index over a subset of rows.
- **Expression index:** An index on a computed value.
- **GIN / GiST / BRIN:** Specialised PostgreSQL index types.
