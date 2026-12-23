---
title: Joins and the query optimiser
module: 3
position: 1
minutes: 30
objectives:
  - Explain nested loop, hash and merge joins
  - Understand statistics and the planner
  - Rewrite queries for better plans
skills: [query-performance-tuning]
sources:
  - title: "PostgreSQL: planner/optimizer"
    url: https://www.postgresql.org/docs/current/planner-optimizer.html
  - title: "PostgreSQL: controlling the planner with explicit JOIN clauses"
    url: https://www.postgresql.org/docs/current/explicit-joins.html
---

## Why this matters

Most real queries join several tables, and the join strategy often decides whether a query takes milliseconds or minutes. The optimiser picks strategies automatically, but it can only choose well if the schema, indexes and statistics give it good options, and if the query is written so that it can see them.

## Three join algorithms

| Algorithm | How it works | Good when |
|---|---|---|
| **Nested loop** | For each outer row, look up matching inner rows (ideally via an index) | The outer side is small and the inner side is indexed |
| **Hash join** | Build a hash table from the smaller input, probe it with the larger | Large unsorted inputs, equality joins |
| **Merge join** | Walk two inputs sorted on the join key in step | Both inputs already sorted (indexes) or large sorted ranges |

```sql
DO $$ BEGIN PERFORM setseed(0.4); END $$;
CREATE TABLE customers (id int PRIMARY KEY, city text NOT NULL, vip boolean NOT NULL);
INSERT INTO customers SELECT g, (ARRAY['Moscow','Kazan','Perm','Omsk'])[1 + g % 4], random() < 0.01 FROM generate_series(1, 100000) g;
CREATE TABLE orders (id bigint PRIMARY KEY, customer_id int NOT NULL REFERENCES customers, total numeric(10,2) NOT NULL);
INSERT INTO orders SELECT g, 1 + (random() * 99999)::int, round((random() * 5000)::numeric, 2) FROM generate_series(1, 1000000) g;
CREATE INDEX orders_customer_idx ON orders (customer_id);
ANALYZE customers; ANALYZE orders;

-- few outer rows (one customer): nested loop with index lookups
EXPLAIN (COSTS OFF) SELECT o.* FROM customers c JOIN orders o ON o.customer_id = c.id WHERE c.id = 42;
-- all orders per city: hash join
EXPLAIN (COSTS OFF) SELECT c.city, sum(o.total) FROM customers c JOIN orders o ON o.customer_id = c.id GROUP BY c.city;
-- VIP customers (about 1%): the planner weighs index lookups against hashing
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF) SELECT count(*) FROM customers c JOIN orders o ON o.customer_id = c.id WHERE c.vip;
```

```text
                        QUERY PLAN                         
-----------------------------------------------------------
 Nested Loop
   ->  Index Only Scan using customers_pkey on customers c
         Index Cond: (id = 42)
   ->  Bitmap Heap Scan on orders o
         Recheck Cond: (customer_id = 42)
         ->  Bitmap Index Scan on orders_customer_idx
               Index Cond: (customer_id = 42)
(7 rows)

                         QUERY PLAN                          
-------------------------------------------------------------
 Finalize GroupAggregate
   Group Key: c.city
   ->  Gather Merge
         Workers Planned: 2
         ->  Sort
               Sort Key: c.city
               ->  Partial HashAggregate
                     Group Key: c.city
                     ->  Hash Join
                           Hash Cond: (o.customer_id = c.id)
                           ->  Parallel Seq Scan on orders o
                           ->  Hash
                                 ->  Seq Scan on customers c
(13 rows)

                                     QUERY PLAN                                     
------------------------------------------------------------------------------------
 Finalize Aggregate (actual rows=1 loops=1)
   ->  Gather (actual rows=3 loops=1)
         Workers Planned: 2
         Workers Launched: 2
         ->  Partial Aggregate (actual rows=1 loops=3)
               ->  Hash Join (actual rows=3347 loops=3)
                     Hash Cond: (o.customer_id = c.id)
                     ->  Parallel Seq Scan on orders o (actual rows=333333 loops=3)
                     ->  Hash (actual rows=991 loops=3)
                           Buckets: 1024  Batches: 1  Memory Usage: 43kB
                           ->  Seq Scan on customers c (actual rows=991 loops=3)
                                 Filter: vip
                                 Rows Removed by Filter: 99009
(13 rows)
```

The planner picks a nested loop for one customer, a hash join for an aggregate over everything, and decides between the two for the VIP subset based on estimated row counts. Your job is to give it good indexes and accurate statistics, not to force a strategy.

## How the planner chooses

For each query, the planner considers join orders and algorithms and estimates costs from statistics and settings such as `random_page_cost` (cost of random I/O; lower it on SSDs, for example to 1.1) and `effective_cache_size` (how much data is likely cached). For many tables, it searches a subset of orders (above `join_collapse_limit` and `geqo_threshold` it uses heuristics).

## Rewriting for better plans

- **Filter early**: put selective conditions where the planner can apply them before joins (it usually pushes them down automatically, but not through every construct).
- **EXISTS instead of IN or DISTINCT joins** for "has any": `WHERE EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id)` lets the planner stop at the first match (a semi-join).
- **Avoid joining then de-duplicating** (`SELECT DISTINCT` after a one-to-many join) when you only need one row per parent.
- **Aggregate before joining** when joining a large detail table only to sum it.
- **Index join keys** on the inner side of likely nested loops, especially foreign keys.
- **Use the same data types** on both sides of a join (comparing `int` with `text` blocks index use).

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT DISTINCT c.id FROM customers c JOIN orders o ON o.customer_id = c.id WHERE c.city = 'Perm';
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT c.id FROM customers c WHERE c.city = 'Perm' AND EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);
```

```text
                                     QUERY PLAN                                     
------------------------------------------------------------------------------------
 HashAggregate (actual rows=25000 loops=1)
   Group Key: c.id
   Batches: 1  Memory Usage: 1809kB
   ->  Gather (actual rows=70439 loops=1)
         Workers Planned: 2
         Workers Launched: 2
         ->  HashAggregate (actual rows=23480 loops=3)
               Group Key: c.id
               Batches: 1  Memory Usage: 1809kB
               Worker 0:  Batches: 1  Memory Usage: 1809kB
               Worker 1:  Batches: 1  Memory Usage: 1809kB
               ->  Hash Join (actual rows=83424 loops=3)
                     Hash Cond: (o.customer_id = c.id)
                     ->  Parallel Seq Scan on orders o (actual rows=333333 loops=3)
                     ->  Hash (actual rows=25000 loops=3)
                           Buckets: 32768  Batches: 1  Memory Usage: 1135kB
                           ->  Seq Scan on customers c (actual rows=25000 loops=3)
                                 Filter: (city = 'Perm'::text)
                                 Rows Removed by Filter: 75000
 Planning Time: 0.426 ms
 Execution Time: 144.321 ms
(21 rows)

                                       QUERY PLAN                                        
-----------------------------------------------------------------------------------------
 Nested Loop Semi Join (actual rows=25000 loops=1)
   ->  Seq Scan on customers c (actual rows=25000 loops=1)
         Filter: (city = 'Perm'::text)
         Rows Removed by Filter: 75000
   ->  Index Only Scan using orders_customer_idx on orders o (actual rows=1 loops=25000)
         Index Cond: (customer_id = c.id)
         Heap Fetches: 25000
 Planning Time: 0.204 ms
 Execution Time: 35.215 ms
(9 rows)
```

Both return the same customers, but the `EXISTS` version is a semi-join: it doesn't build and de-duplicate every order row first. Compare the execution times at the bottom of each plan.

## Common mistakes

- **Forcing plans with planner settings** globally instead of fixing indexes or statistics.
- **`SELECT DISTINCT` to hide duplicate rows** caused by a wrong join.
- **Joining on columns of different types.**
- **Missing indexes on foreign keys** used in joins.
- **Default `random_page_cost` (4) on SSD storage**, which overstates index costs.

## Try it

A report sums order totals per customer for customers in Kazan, joining `customers` (100 000 rows) to `orders` (10 million). How could you rewrite it to aggregate first, and why might that help?

Possible answer: `SELECT c.id, s.total FROM customers c JOIN (SELECT customer_id, sum(total) AS total FROM orders GROUP BY customer_id) s ON s.customer_id = c.id WHERE c.city = 'Kazan'`, or filter customers first and aggregate only their orders. Aggregating reduces 10 million rows to at most 100 000 before the join, so the join and any sort work on far fewer rows. Check both with EXPLAIN ANALYZE: the planner sometimes does this itself.

## Summary

- Nested loops suit small outer inputs with indexed inner lookups; hash joins suit large equality joins; merge joins suit sorted inputs.
- The planner chooses from statistics and cost settings; give it good indexes, statistics and settings rather than forcing plans.
- Rewrite with EXISTS, early filtering and pre-aggregation, matching types and indexed join keys.

## Key terms

- **Nested loop join:** Looks up inner rows for each outer row.
- **Hash join:** Joins by building and probing a hash table.
- **Merge join:** Joins two sorted inputs in step.
- **Semi-join:** Returns outer rows that have at least one match.
- **random_page_cost:** Planner setting for the cost of random I/O.
