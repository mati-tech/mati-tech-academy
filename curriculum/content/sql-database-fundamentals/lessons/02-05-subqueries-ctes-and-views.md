---
title: Subqueries, CTEs and views
module: 2
position: 5
minutes: 35
objectives:
  - Use a subquery as a value, as a list with IN, and with EXISTS
  - Write step-by-step queries with WITH (common table expressions)
  - Save a query as a view and use it like a table
  - Avoid the NOT IN and NULL trap
skills: [sql-querying]
sources:
  - title: "PostgreSQL documentation: Subquery Expressions"
    url: https://www.postgresql.org/docs/current/functions-subquery.html
  - title: "PostgreSQL documentation: WITH Queries (Common Table Expressions)"
    url: https://www.postgresql.org/docs/current/queries-with.html
  - title: "PostgreSQL documentation: Views (tutorial)"
    url: https://www.postgresql.org/docs/current/tutorial-views.html
---

## Why this matters

Some questions need an answer to another question first. "Which books cost more than the average?" needs the average before you can compare. SQL lets you put one query inside another (a **subquery**), break a long query into named steps (a **CTE**), and save a useful query under a name (a **view**). These make complex reports readable.

## A subquery as a single value

A subquery in brackets runs first, and its result is used in the outer query:

```sql
SELECT title, price
FROM books
WHERE price > (SELECT avg(price) FROM books)
ORDER BY price DESC;
```

```text
         title          | price
------------------------+-------
 War and Peace          | 15.00
 The Brothers Karamazov | 14.00
 Anna Karenina          | 12.00
 Crime and Punishment   | 11.50
```

The average is 10.55, but you didn't need to know that: the query stays correct when prices change. A subquery used as a value must return **exactly one row and one column**:

```sql
SELECT title FROM books
WHERE price > (SELECT price FROM books WHERE genre = 'Romance');
```

```text
ERROR:  more than one row returned by a subquery used as an expression
```

There are three Romance books, so "the" Romance price doesn't exist. Use an aggregate (`max(price)`) to make it one value.

## A subquery as a list: IN

`IN (subquery)` checks whether a value is in the list the subquery returns. Books that are in a `new` order:

```sql
SELECT title
FROM books
WHERE book_id IN (
  SELECT oi.book_id
  FROM order_items oi
  JOIN orders o ON o.order_id = oi.order_id
  WHERE o.status = 'new'
)
ORDER BY title;
```

```text
            title
------------------------------
 The Adventures of Tom Sawyer
 The Brothers Karamazov
 Things Fall Apart
```

Unlike a join, `IN` never duplicates rows: each book appears once, however many orders it's in.

## EXISTS and correlated subqueries

`EXISTS (subquery)` is true if the subquery returns **at least one row**. The subquery can refer to the outer row; that's called a **correlated** subquery, and conceptually it runs once per outer row. Customers with no orders:

```sql
SELECT name
FROM customers c
WHERE NOT EXISTS (
  SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id
);
```

```text
     name
--------------
 Kwame Mensah
```

(`SELECT 1` because only *whether* a row exists matters, not what's in it.) This is a third way to find rows with no match, alongside `LEFT JOIN ... IS NULL` and `NOT IN`.

Another correlated example, the most expensive book in each genre:

```sql
SELECT b.title, b.genre, b.price
FROM books b
WHERE b.price = (SELECT max(b2.price) FROM books b2 WHERE b2.genre = b.genre)
ORDER BY b.genre;
```

```text
             title              |   genre    | price
--------------------------------+------------+-------
 Adventures of Huckleberry Finn | Adventure  |  7.99
 War and Peace                  | Historical | 15.00
 Frankenstein                   | Horror     |  8.99
 The Brothers Karamazov         | Literary   | 14.00
 Anna Karenina                  | Romance    | 12.00
```

### The NOT IN and NULL trap

`NOT IN` behaves badly when the list contains a NULL:

```sql
SELECT name, city FROM customers WHERE city NOT IN ('Almaty', NULL);
```

```text
 name | city
------+------
(0 rows)
```

No rows at all! For Tom in Berlin, the database asks: is Berlin different from Almaty (yes) **and** different from NULL (unknown)? True and unknown is unknown, so `WHERE` drops him, and everyone else. The same happens when a subquery's result includes a NULL. `NOT EXISTS` doesn't have this problem.

> [!WARNING]
> Prefer `NOT EXISTS` over `NOT IN (subquery)` unless you're sure the subquery can never return NULL.

## WITH: name your steps (CTEs)

A **common table expression** (CTE) gives a subquery a name at the top of the query, so you can read it top to bottom like steps of a recipe. The average order value needs per-order totals first:

```sql
WITH order_totals AS (
  SELECT o.order_id, sum(oi.quantity * oi.unit_price) AS total
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.order_id
  WHERE o.status <> 'cancelled'
  GROUP BY o.order_id
)
SELECT round(avg(total), 2) AS avg_order,
       max(total) AS biggest_order,
       count(*) AS orders
FROM order_totals;
```

```text
 avg_order | biggest_order | orders
-----------+---------------+--------
     21.20 |         34.97 |      7
```

A CTE can be used more than once. Customers who spent more than the average customer:

```sql
WITH spent AS (
  SELECT o.customer_id, sum(oi.quantity * oi.unit_price) AS total
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.order_id
  WHERE o.status <> 'cancelled'
  GROUP BY o.customer_id
)
SELECT c.name, s.total
FROM spent s
JOIN customers c ON c.customer_id = s.customer_id
WHERE s.total > (SELECT avg(total) FROM spent)
ORDER BY s.total DESC;
```

```text
      name      | total
----------------+-------
 Tom Fischer    | 49.97
 Aigerim Bekova | 47.97
 Ravi Kumar     | 31.48
```

Several CTEs are separated by commas: `WITH a AS (...), b AS (...) SELECT ...`, and later ones can use earlier ones.

## Views: save a query under a name

A **view** is a stored query that you can select from like a table. If staff check order totals every day, save the query once:

```sql
CREATE VIEW order_summary AS
SELECT o.order_id, c.name AS customer, o.ordered_on, o.status,
       sum(oi.quantity * oi.unit_price) AS total
FROM orders o
JOIN customers c    ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY o.order_id, c.name;

SELECT * FROM order_summary WHERE status = 'new' ORDER BY order_id;
```

```text
 order_id |   customer    | ordered_on | status | total
----------+---------------+------------+--------+-------
        7 | Tom Fischer   | 2026-06-15 | new    | 34.97
        8 | Elena Petrova | 2026-06-20 | new    | 10.50
```

- A view stores the **query**, not the results: it always shows current data.
- It hides complexity: people can use `order_summary` without knowing the joins.
- It can limit access: give someone permission on a view that leaves out sensitive columns (module 4).
- `\dv` lists views in psql; `DROP VIEW order_summary;` removes one (the data in the tables isn't touched).

## Which tool when?

| Need | Use |
| --- | --- |
| Compare with one computed value (average, maximum) | Subquery as a value |
| Keep rows that appear (or don't) in another table | `IN` / `EXISTS` / `NOT EXISTS` |
| A long query with several steps | `WITH` (CTE) |
| The same query used often, by many people | A view |

## Try it

1. Books that cost less than the average price of Literary books.
2. Authors who have at least one book in stock with fewer than 3 copies (use `EXISTS`).
3. Customers whose city is also the city of another customer (correlated subquery or self-join).
4. With a CTE, list each genre's total stock value (price × stock) and show only the genres above the average genre value.
5. Create a view `book_sales` with each book's title and the copies sold in orders that weren't cancelled (0 for none). Then select the top three from it.

## Summary

- A subquery in brackets runs first; as a value, it must return one row and one column.
- `IN`, `EXISTS` and `NOT EXISTS` test membership; correlated subqueries refer to the outer row.
- `NOT IN` returns nothing if its list contains NULL; prefer `NOT EXISTS`.
- `WITH name AS (...)` breaks a query into readable, reusable steps.
- A view is a named, stored query that always shows current data.

## Key terms

- **Subquery:** A query inside another query.
- **Correlated subquery:** A subquery that refers to columns of the outer query.
- **EXISTS:** A test that is true when a subquery returns at least one row.
- **CTE (common table expression):** A named subquery defined with WITH.
- **View:** A stored query that can be queried like a table.
