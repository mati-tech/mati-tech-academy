---
title: Aggregation
module: 2
position: 4
minutes: 35
objectives:
  - Summarise data with COUNT, SUM, AVG, MIN and MAX
  - Group rows with GROUP BY and filter groups with HAVING
  - Combine joins and aggregation to answer business questions
  - Explain how aggregates treat NULL and empty groups
skills: [sql-querying]
sources:
  - title: "PostgreSQL documentation: Aggregate Functions (tutorial)"
    url: https://www.postgresql.org/docs/current/tutorial-agg.html
  - title: "PostgreSQL documentation: Aggregate Functions"
    url: https://www.postgresql.org/docs/current/functions-aggregate.html
  - title: "PostgreSQL documentation: The GROUP BY and HAVING Clauses"
    url: https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-GROUP
---

## Why this matters

Managers rarely ask for rows; they ask for **numbers**: total sales per month, the best-selling books, average order value, customers who spent more than 25. **Aggregation** turns many rows into a few summary rows. With joins and aggregation together, you can answer most reporting questions a business has.

## Aggregate functions

An **aggregate function** takes many values and returns one:

| Function | Returns |
| --- | --- |
| `count(*)` | Number of rows |
| `count(column)` | Number of non-NULL values in the column |
| `count(DISTINCT column)` | Number of different non-NULL values |
| `sum(column)` | Total |
| `avg(column)` | Average |
| `min(column)`, `max(column)` | Smallest and largest (also works for text and dates) |

```sql
SELECT count(*) AS books,
       sum(stock) AS copies,
       round(avg(price), 2) AS avg_price,
       min(price) AS cheapest,
       max(price) AS dearest
FROM books;
```

```text
 books | copies | avg_price | cheapest | dearest
-------+--------+-----------+----------+---------
    10 |     49 |     10.55 |     6.99 |   15.00
```

### Aggregates and NULL

Aggregates **skip NULLs** (except `count(*)`, which counts rows):

```sql
SELECT count(*) AS customers,
       count(city) AS with_city,
       count(DISTINCT city) AS cities
FROM customers;
```

```text
 customers | with_city | cities
-----------+-----------+--------
         7 |         6 |      5
```

Seven customers, six with a known city, five different cities (two in Almaty). And when there are **no rows at all**, `count` gives 0 but `sum`, `avg`, `min` and `max` give NULL: `SELECT sum(price) FROM books WHERE genre = 'Poetry'` returns NULL, not 0. Use `COALESCE(sum(price), 0)` when you need a zero.

## GROUP BY: one summary row per group

`GROUP BY` splits the rows into groups with the same value, then computes the aggregates **per group**:

```sql
SELECT genre, count(*) AS books, round(avg(price), 2) AS avg_price
FROM books
GROUP BY genre
ORDER BY books DESC, genre;
```

```text
   genre    | books | avg_price
------------+-------+-----------
 Literary   |     3 |     12.00
 Romance    |     3 |     10.16
 Adventure  |     2 |      7.49
 Historical |     1 |     15.00
 Horror     |     1 |      8.99
```

The golden rule: every column in `SELECT` must either be **in the GROUP BY** or **inside an aggregate**. Otherwise, which of the three Romance titles should PostgreSQL show?

```sql
SELECT genre, title FROM books GROUP BY genre;
```

```text
ERROR:  column "books.title" must appear in the GROUP BY clause or be used in an aggregate function
```

You can group by an expression, too. Monthly revenue from orders that weren't cancelled:

```sql
SELECT date_trunc('month', o.ordered_on)::date AS month,
       count(DISTINCT o.order_id) AS orders,
       sum(oi.quantity * oi.unit_price) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status <> 'cancelled'
GROUP BY month
ORDER BY month;
```

```text
   month    | orders | revenue
------------+--------+---------
 2026-03-01 |      2 |   45.99
 2026-04-01 |      1 |   16.98
 2026-05-01 |      1 |   31.48
 2026-06-01 |      3 |   53.97
```

Why `count(DISTINCT o.order_id)` and not `count(*)`? After the join there's one row per **order item**, and order 1 has two items. `count(*)` would count items, not orders.

## Joins and aggregation together

How many orders has each customer placed, including customers with none?

```sql
SELECT c.name, count(o.order_id) AS orders
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
ORDER BY orders DESC, c.name;
```

```text
      name      | orders
----------------+--------
 Aigerim Bekova |      2
 Tom Fischer    |      2
 Elena Petrova  |      1
 Lina Haddad    |      1
 Ravi Kumar     |      1
 Sofia Rossi    |      1
 Kwame Mensah   |      0
```

Two details make this correct:

- `LEFT JOIN` keeps Kwame, and `count(o.order_id)` counts his NULL as 0. With `count(*)`, he'd get 1, because his row exists.
- We group by `c.customer_id` as well as the name: two different customers could share a name.

The value of each order:

```sql
SELECT o.order_id, sum(oi.quantity * oi.unit_price) AS total
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY o.order_id
ORDER BY total DESC;
```

```text
 order_id | total
----------+-------
        7 | 34.97
        5 | 31.48
        1 | 30.99
        3 | 16.98
        2 | 15.00
        4 | 12.00
        8 | 10.50
        6 |  8.50
```

## HAVING: filter the groups

`WHERE` filters **rows before** grouping; `HAVING` filters **groups after** grouping, so it can use aggregates. Customers who spent more than 25 on orders that weren't cancelled:

```sql
SELECT c.name, sum(oi.quantity * oi.unit_price) AS spent
FROM customers c
JOIN orders o       ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status <> 'cancelled'
GROUP BY c.customer_id, c.name
HAVING sum(oi.quantity * oi.unit_price) > 25
ORDER BY spent DESC;
```

```text
      name      | spent
----------------+-------
 Tom Fischer    | 49.97
 Aigerim Bekova | 47.97
 Ravi Kumar     | 31.48
```

`WHERE sum(...) > 25` would be an error: when `WHERE` runs, the groups don't exist yet. The full order in which a query runs is now:

1. `FROM` and `JOIN`
2. `WHERE` (rows)
3. `GROUP BY`
4. `HAVING` (groups)
5. `SELECT`
6. `ORDER BY`
7. `LIMIT`

## Try it

1. How many books does each author have? Include authors with none, and show the author's name (7 rows).
2. Total copies in stock per genre, largest first.
3. The three best-selling books by copies sold, ignoring cancelled orders. (There's a three-way tie.)
4. The average order value of orders that weren't cancelled. Hint: you can't average a sum directly; group per order first in your head, or divide total revenue by the number of orders.
5. Cities with more than one customer.
6. The number of orders per status (`new`, `shipped`, `cancelled`).

## Summary

- `count`, `sum`, `avg`, `min`, `max` summarise many rows; they skip NULLs, and most return NULL for no rows.
- `GROUP BY` makes one row per group; every selected column must be grouped or aggregated.
- `HAVING` filters groups using aggregates; `WHERE` filters rows before grouping.
- After joins, rows can multiply: use `count(DISTINCT ...)` and LEFT JOIN with `count(column)` where needed.

## Key terms

- **Aggregate function:** A function that turns many values into one, such as count or sum.
- **GROUP BY:** A clause that groups rows with equal values for aggregation.
- **HAVING:** A clause that filters groups after aggregation.
- **count(*) versus count(column):** Counting rows versus counting non-NULL values.
