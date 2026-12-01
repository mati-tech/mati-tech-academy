---
title: Joins
module: 2
position: 3
minutes: 40
objectives:
  - Combine rows from related tables with INNER JOIN using foreign keys
  - Keep unmatched rows with LEFT, RIGHT and FULL OUTER JOIN
  - Join three or more tables and use table aliases
  - Find rows with no match, and avoid the ON versus WHERE trap
skills: [sql-querying]
sources:
  - title: "PostgreSQL documentation: Joins Between Tables"
    url: https://www.postgresql.org/docs/current/tutorial-join.html
  - title: "PostgreSQL documentation: Table Expressions (joined tables)"
    url: https://www.postgresql.org/docs/current/queries-table-expressions.html
---

## Why this matters

In module 1 you split the bookshop into separate tables so each fact is stored once. The price of that is that one question often needs several tables: "which books did Aigerim order?" needs customers, orders, order items **and** books. A **join** puts them back together for a query, using the keys that link them. Joins are the heart of SQL.

## INNER JOIN: matching rows

The `books` table only stores `author_id`. To show the author's name:

```sql
SELECT b.title, a.name AS author
FROM books AS b
JOIN authors AS a ON a.author_id = b.author_id
ORDER BY a.name, b.title;
```

```text
             title              |      author
--------------------------------+-------------------
 Things Fall Apart              | Chinua Achebe
 Crime and Punishment           | Fyodor Dostoevsky
 The Brothers Karamazov         | Fyodor Dostoevsky
 Emma                           | Jane Austen
 Pride and Prejudice            | Jane Austen
 Anna Karenina                  | Leo Tolstoy
 War and Peace                  | Leo Tolstoy
 Adventures of Huckleberry Finn | Mark Twain
 The Adventures of Tom Sawyer   | Mark Twain
 Frankenstein                   | Mary Shelley
```

How to read it:

- `FROM books AS b JOIN authors AS a`: use both tables; `b` and `a` are short **aliases** (the `AS` is optional).
- `ON a.author_id = b.author_id`: the **join condition**. For each book, find the author whose ID matches. This is almost always "foreign key = primary key".
- `b.title` and `a.name` say which table each column comes from.

`JOIN` on its own means `INNER JOIN`: only rows **with a match** in both tables appear. Rabindranath Tagore has no books in our shop, so he's not in the result.

When both tables have a column with the same name, you **must** say which one you mean:

```sql
SELECT title FROM books JOIN authors ON author_id = author_id;
```

```text
ERROR:  column reference "author_id" is ambiguous
```

## LEFT JOIN: keep everything on the left

A `LEFT JOIN` keeps **every** row from the left (first) table. Where there's no match, the right table's columns are NULL:

```sql
SELECT a.name, b.title
FROM authors a
LEFT JOIN books b ON b.author_id = a.author_id
WHERE a.country IN ('India', 'Nigeria')
ORDER BY a.name;
```

```text
        name         |       title
---------------------+-------------------
 Chinua Achebe       | Things Fall Apart
 Rabindranath Tagore |
```

Tagore now appears, with a NULL title. That gives a classic pattern for finding rows with **no match**: left join, then keep the rows where the right side is NULL.

```sql
SELECT a.name
FROM authors a
LEFT JOIN books b ON b.author_id = a.author_id
WHERE b.book_id IS NULL;
```

```text
        name
---------------------
 Rabindranath Tagore
```

"Customers who never ordered", "products never sold" and "students who didn't submit" are all this pattern.

## All the join types

| Join | Keeps |
| --- | --- |
| `INNER JOIN` (or just `JOIN`) | Only rows that match in both tables |
| `LEFT JOIN` | All rows from the left table, plus matches (NULLs where none) |
| `RIGHT JOIN` | All rows from the right table, plus matches; the mirror of LEFT |
| `FULL JOIN` | All rows from both tables, matched where possible |
| `CROSS JOIN` | Every row combined with every row (no condition): 10 books × 7 authors = 70 rows |

In practice, `INNER` and `LEFT` cover almost everything. A `RIGHT JOIN` can always be written as a `LEFT JOIN` with the tables swapped, which most people find easier to read.

## One row per match

A join produces **one row for each matching pair**. Tom Fischer has two orders, so he appears twice; Kwame has none, so with a `LEFT JOIN` he appears once with NULLs:

```sql
SELECT c.name, o.order_id, o.ordered_on, o.status
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
ORDER BY c.name, o.ordered_on;
```

```text
      name      | order_id | ordered_on |  status
----------------+----------+------------+-----------
 Aigerim Bekova |        1 | 2026-03-01 | shipped
 Aigerim Bekova |        3 | 2026-04-10 | shipped
 Elena Petrova  |        8 | 2026-06-20 | new
 Kwame Mensah   |          |            |
 Lina Haddad    |        4 | 2026-04-12 | cancelled
 Ravi Kumar     |        5 | 2026-05-05 | shipped
 Sofia Rossi    |        6 | 2026-06-01 | shipped
 Tom Fischer    |        2 | 2026-03-04 | shipped
 Tom Fischer    |        7 | 2026-06-15 | new
```

Keep this in mind: if a result has more rows than you expected, a join has probably multiplied them.

## Joining many tables

Each extra table is one more `JOIN ... ON`. Follow the keys from table to table: orders → customers, orders → order_items → books.

```sql
SELECT o.order_id, c.name AS customer, b.title,
       oi.quantity, oi.unit_price,
       oi.quantity * oi.unit_price AS line_total
FROM orders o
JOIN customers c    ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN books b        ON b.book_id = oi.book_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id, b.title;
```

```text
 order_id |    customer    |            title             | quantity | unit_price | line_total
----------+----------------+------------------------------+----------+------------+------------
        1 | Aigerim Bekova | Pride and Prejudice          |        1 |       9.99 |       9.99
        1 | Aigerim Bekova | Things Fall Apart            |        2 |      10.50 |      21.00
        7 | Tom Fischer    | The Adventures of Tom Sawyer |        3 |       6.99 |      20.97
        7 | Tom Fischer    | The Brothers Karamazov       |        1 |      14.00 |      14.00
```

> [!TIP]
> Sketch the tables and their keys on paper (or use `\d table`) before writing a big join. Every table you add needs a condition that connects it; a forgotten condition silently produces a cross join with far too many rows.

When the key columns have the same name in both tables, `USING` is a shorter way to write the condition: `JOIN customers USING (customer_id)`.

## The ON versus WHERE trap

With a `LEFT JOIN`, *where* you put a condition matters. Suppose you want every customer, with their **new** orders if they have any.

Condition in `ON`: it decides what counts as a match, and every customer stays:

```sql
SELECT c.name, o.order_id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.status = 'new'
ORDER BY c.name;
```

This returns all 7 customers; only Elena and Tom have an order number.

Condition in `WHERE`: it filters **after** the join, and throws away the NULL rows:

```sql
SELECT c.name, o.order_id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.status = 'new'
ORDER BY c.name;
```

```text
     name      | order_id
---------------+----------
 Elena Petrova |        8
 Tom Fischer   |        7
```

Only 2 rows: the `LEFT JOIN` has effectively become an inner join. Rule of thumb: conditions about the **right-hand table** of a LEFT JOIN go in `ON`, unless you're testing `IS NULL` to find missing matches.

## Try it

1. Show each book's title, its author's name and the author's country, sorted by country.
2. List all authors with the titles of their books, including authors with no books (11 rows).
3. Which customers have never placed an order?
4. Show every book bought by Aigerim Bekova (4 books across 2 orders).
5. For order 5, show each title, quantity, unit price and line total.
6. List the customers who ordered a book by Jane Austen, without duplicates (`SELECT DISTINCT`).

## Summary

- `JOIN ... ON fk = pk` combines related tables; aliases keep queries short and clear.
- INNER JOIN keeps matches only; LEFT JOIN keeps every left row, with NULLs where there's no match.
- LEFT JOIN plus `WHERE right.key IS NULL` finds rows with no match.
- Joins produce one row per match, so rows can multiply; every added table needs its own condition.
- With LEFT JOIN, put conditions on the right table in ON, not WHERE.

## Key terms

- **Join:** Combining rows from two tables based on a condition.
- **Join condition:** The ON expression that decides which rows match, usually foreign key = primary key.
- **INNER JOIN:** A join that returns only matching rows.
- **LEFT (OUTER) JOIN:** A join that keeps all rows of the left table.
- **Table alias:** A short name for a table within a query.
- **Cross join:** Every row of one table combined with every row of another.
