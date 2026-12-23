---
title: Window functions and CTEs
module: 3
position: 2
minutes: 30
objectives:
  - Use window functions for rankings and running totals
  - Write CTEs and recursive queries
  - Know CTE performance behaviour
skills: [query-performance-tuning]
sources:
  - title: "PostgreSQL: window functions tutorial"
    url: https://www.postgresql.org/docs/current/tutorial-window.html
  - title: "PostgreSQL: WITH queries (CTEs)"
    url: https://www.postgresql.org/docs/current/queries-with.html
---

## Why this matters

"Top 3 products per category", "running total of revenue", "change from last month", "all employees under a manager": these are everyday analytical questions. Window functions and CTEs answer them in one readable query that the database can optimise, instead of loops in application code or tangled self-joins.

## Window functions

A window function computes a value **across a set of rows related to the current row** without collapsing them like `GROUP BY`:

`function() OVER (PARTITION BY … ORDER BY … [frame])`

- Ranking: `row_number()`, `rank()`, `dense_rank()`, `ntile(n)`.
- Offsets: `lag()`, `lead()`, `first_value()`, `last_value()`.
- Aggregates over windows: `sum()`, `avg()`, `count()` with `ORDER BY` give running totals; frames such as `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` give moving averages.

```sql
CREATE TABLE sales (day date, city text, product text, revenue numeric(10,2));
INSERT INTO sales VALUES
 ('2026-12-01','Kazan','keyboard',12000),('2026-12-01','Kazan','mouse',4000),('2026-12-01','Kazan','monitor',30000),
 ('2026-12-01','Perm','keyboard',8000),('2026-12-01','Perm','mouse',6000),
 ('2026-12-02','Kazan','keyboard',15000),('2026-12-02','Kazan','monitor',22000),('2026-12-02','Perm','mouse',9000),
 ('2026-12-03','Kazan','mouse',5000),('2026-12-03','Perm','keyboard',11000),('2026-12-03','Perm','monitor',27000);

-- top product per city by total revenue
SELECT city, product, total FROM (
  SELECT city, product, sum(revenue) AS total,
         rank() OVER (PARTITION BY city ORDER BY sum(revenue) DESC) AS rnk
  FROM sales GROUP BY city, product) t
WHERE rnk = 1 ORDER BY city;

-- daily totals with running total and change from the previous day, per city
SELECT city, day, sum(revenue) AS daily,
       sum(sum(revenue)) OVER (PARTITION BY city ORDER BY day) AS running_total,
       sum(revenue) - lag(sum(revenue)) OVER (PARTITION BY city ORDER BY day) AS change
FROM sales GROUP BY city, day ORDER BY city, day;
```

```text
 city  | product |  total   
-------+---------+----------
 Kazan | monitor | 52000.00
 Perm  | monitor | 27000.00
(2 rows)

 city  |    day     |  daily   | running_total |  change   
-------+------------+----------+---------------+-----------
 Kazan | 2026-12-01 | 46000.00 |      46000.00 |          
 Kazan | 2026-12-02 | 37000.00 |      83000.00 |  -9000.00
 Kazan | 2026-12-03 |  5000.00 |      88000.00 | -32000.00
 Perm  | 2026-12-01 | 14000.00 |      14000.00 |          
 Perm  | 2026-12-02 |  9000.00 |      23000.00 |  -5000.00
 Perm  | 2026-12-03 | 38000.00 |      61000.00 |  29000.00
(6 rows)
```

Note `sum(sum(revenue)) OVER (…)`: window functions run **after** grouping, so they can use aggregates.

## CTEs

A **common table expression** (`WITH name AS (…)`) names a subquery, making long queries readable step by step. In PostgreSQL 12 and later, a non-recursive CTE referenced once is **inlined** into the main query, so it's optimised like a subquery. Add `MATERIALIZED` to force it to be computed once (useful when it's expensive and referenced several times, or to fence off optimisation), or `NOT MATERIALIZED` to force inlining.

## Recursive CTEs

`WITH RECURSIVE` walks hierarchies and graphs: org charts, category trees, bill of materials, dependency chains.

```sql
CREATE TABLE employees (id int PRIMARY KEY, name text, manager_id int REFERENCES employees);
INSERT INTO employees VALUES (1,'Elena (CTO)',NULL),(2,'Oleg',1),(3,'Anna',1),(4,'Ivan',2),(5,'Maria',2),(6,'Petr',4),(7,'Olga',3);
WITH RECURSIVE team AS (
    SELECT id, name, manager_id, 0 AS depth, name::text AS path FROM employees WHERE id = 2      -- start: Oleg
  UNION ALL
    SELECT e.id, e.name, e.manager_id, t.depth + 1, t.path || ' > ' || e.name
    FROM employees e JOIN team t ON e.manager_id = t.id
)
SELECT repeat('  ', depth) || name AS org_chart, path FROM team ORDER BY path;
```

```text
 org_chart |        path        
-----------+--------------------
 Oleg      | Oleg
   Ivan    | Oleg > Ivan
     Petr  | Oleg > Ivan > Petr
   Maria   | Oleg > Maria
(4 rows)
```

The query starts from one row (the **anchor**) and repeatedly joins to find children until none are left. Guard against cycles in graph data (track visited IDs, or PostgreSQL 14's `CYCLE` clause) and index the parent column (`manager_id`).

## Performance notes

- Window functions need rows **sorted by the PARTITION BY and ORDER BY columns**; an index matching them avoids a sort.
- "Top N per group" with `row_number()` scans all rows; for a few rows per group from a large table, a `LATERAL` join with `LIMIT` and an index can be much faster.
- Large recursive queries need an index on the join column.

## Common mistakes

- **Self-joins or correlated subqueries** where a window function is simpler and faster.
- **Confusing `rank` and `row_number`** with ties.
- **Using `last_value` without a frame** (the default frame ends at the current row).
- **Assuming CTEs are always materialised** (they aren't since PostgreSQL 12).
- **Recursive queries without cycle protection** on graph data.

## Try it

Write a query that returns, for each customer, their orders with a column showing the days since their previous order.

Possible answer: `SELECT customer_id, id, created_at, created_at::date - lag(created_at::date) OVER (PARTITION BY customer_id ORDER BY created_at) AS days_since_previous FROM orders ORDER BY customer_id, created_at;` An index on `(customer_id, created_at)` lets PostgreSQL avoid sorting.

## Summary

- Window functions compute rankings, offsets, running totals and moving averages across related rows without collapsing them.
- CTEs make queries readable; since PostgreSQL 12 they're inlined unless marked MATERIALIZED.
- Recursive CTEs walk hierarchies; index the parent column and protect against cycles.

## Key terms

- **Window function:** A function computed over a window of related rows.
- **PARTITION BY:** Splits rows into independent windows.
- **Frame:** The subset of the window used for a row's calculation.
- **CTE:** A named subquery in a WITH clause.
- **Recursive CTE:** A CTE that refers to itself to walk hierarchies.
