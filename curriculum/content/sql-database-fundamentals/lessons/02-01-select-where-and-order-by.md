---
title: SELECT, WHERE and ORDER BY
module: 2
position: 1
minutes: 30
objectives:
  - Choose columns and compute new ones with SELECT and AS
  - Filter rows with WHERE using comparisons, AND, OR, NOT, IN, BETWEEN and LIKE
  - Sort results with ORDER BY and limit them with LIMIT and OFFSET
  - Remove duplicates with DISTINCT
skills: [sql-querying]
sources:
  - title: "PostgreSQL documentation: Querying a Table"
    url: https://www.postgresql.org/docs/current/tutorial-select.html
  - title: "PostgreSQL documentation: SELECT"
    url: https://www.postgresql.org/docs/current/sql-select.html
  - title: "PostgreSQL documentation: Pattern Matching"
    url: https://www.postgresql.org/docs/current/functions-matching.html
---

## Why this matters

`SELECT` is the statement you'll write most often in your career. Most real questions ("which books are almost sold out?", "who signed up this month?") are a `SELECT` with the right filter and sort order. All examples use the bookshop database: run them as you read.

## Choosing columns

```sql
SELECT title, price FROM books;
```

lists only the columns you name, in that order. `SELECT *` (all columns) is handy for exploring, but in real queries name the columns you need: it's clearer and keeps working if someone adds a column later.

You can also **compute** columns and give them names with `AS`:

```sql
SELECT title, price, stock, price * stock AS stock_value
FROM books
ORDER BY stock_value DESC
LIMIT 3;
```

```text
             title              | price | stock | stock_value
--------------------------------+-------+-------+-------------
 Pride and Prejudice            |  9.99 |    12 |      119.88
 Things Fall Apart              | 10.50 |     7 |       73.50
 Adventures of Huckleberry Finn |  7.99 |     9 |       71.91
```

That's "the three books with the most money tied up in stock". `+ - * /` work as you'd expect. Careful: dividing two integers gives an integer (`7 / 2` is `3`); write `7 / 2.0` to get `3.5`.

## Filtering rows with WHERE

`WHERE` keeps only the rows where the condition is true:

```sql
SELECT title, price
FROM books
WHERE price < 9
ORDER BY price;
```

```text
             title              | price
--------------------------------+-------
 The Adventures of Tom Sawyer   |  6.99
 Adventures of Huckleberry Finn |  7.99
 Emma                           |  8.50
 Frankenstein                   |  8.99
```

### Comparison operators

| Operator | Meaning | Example |
| --- | --- | --- |
| `=` | Equal | `genre = 'Romance'` |
| `<>` (or `!=`) | Not equal | `status <> 'cancelled'` |
| `<`, `<=`, `>`, `>=` | Less or greater | `stock <= 2` |
| `BETWEEN a AND b` | From a to b, **including** both | `published BETWEEN 1850 AND 1880` |
| `IN (list)` | Equal to any value in the list | `city IN ('Berlin', 'Milan')` |
| `LIKE pattern` | Text matches a pattern (case-sensitive) | `title LIKE 'The%'` |
| `ILIKE pattern` | Like LIKE, but ignoring case (PostgreSQL) | `title ILIKE '%adventure%'` |

Note that SQL uses a single `=` for comparison, and text comparison is case-sensitive: `'romance'` doesn't match `'Romance'`.

```sql
SELECT title, published
FROM books
WHERE published BETWEEN 1850 AND 1880
ORDER BY published DESC;
```

```text
            title             | published
------------------------------+-----------
 The Brothers Karamazov       |      1880
 Anna Karenina                |      1878
 The Adventures of Tom Sawyer |      1876
 War and Peace                |      1869
 Crime and Punishment         |      1866
```

### Patterns with LIKE

In a pattern, `%` matches any number of characters (even none) and `_` matches exactly one.

```sql
SELECT title FROM books WHERE title ILIKE '%adventure%';
```

```text
             title
--------------------------------
 Adventures of Huckleberry Finn
 The Adventures of Tom Sawyer
```

`'The%'` means "starts with The", `'%Peace'` means "ends with Peace", and `'_mma'` matches "Emma".

### Combining conditions: AND, OR, NOT

- `AND`: both must be true.
- `OR`: at least one must be true.
- `NOT`: reverses a condition.

`AND` is evaluated **before** `OR`, just as `*` comes before `+` in maths. That can surprise you. Compare:

```sql
SELECT title, genre, price
FROM books
WHERE genre = 'Romance' OR genre = 'Literary' AND price < 11;
```

```text
        title        |  genre   | price
---------------------+----------+-------
 Pride and Prejudice | Romance  |  9.99
 Emma                | Romance  |  8.50
 Anna Karenina       | Romance  | 12.00
 Things Fall Apart   | Literary | 10.50
```

Anna Karenina costs 12.00, yet it's there: PostgreSQL read this as "Romance, **or** (Literary **and** under 11)". Brackets say what you mean:

```sql
SELECT title, genre, price
FROM books
WHERE (genre = 'Romance' OR genre = 'Literary') AND price < 11;
```

```text
        title        |  genre   | price
---------------------+----------+-------
 Pride and Prejudice | Romance  |  9.99
 Emma                | Romance  |  8.50
 Things Fall Apart   | Literary | 10.50
```

> [!TIP]
> Whenever you mix `AND` and `OR`, add brackets. It costs nothing and prevents bugs.

## Sorting with ORDER BY

Without `ORDER BY`, the database returns rows in **whatever order is convenient**, and that order can change. If order matters, always say so.

- `ORDER BY price` sorts ascending (smallest first); `ORDER BY price DESC` sorts descending.
- Sort by several columns: the second only breaks ties in the first.

```sql
SELECT title, genre, price
FROM books
ORDER BY genre, price DESC;
```

This groups the books by genre (A to Z) and, within each genre, lists the most expensive first.

## LIMIT, OFFSET and DISTINCT

`LIMIT n` keeps the first n rows; `OFFSET m` skips m rows first. Together they make pages of results:

```sql
SELECT title, price
FROM books
ORDER BY price DESC
LIMIT 3 OFFSET 3;
```

```text
        title         | price
----------------------+-------
 Crime and Punishment | 11.50
 Things Fall Apart    | 10.50
 Pride and Prejudice  |  9.99
```

That's "page 2" of the most expensive books, three per page. `LIMIT` without `ORDER BY` gives you arbitrary rows: always sort first.

`DISTINCT` removes duplicate rows from the result:

```sql
SELECT DISTINCT genre FROM books ORDER BY genre;
```

```text
   genre
------------
 Adventure
 Historical
 Horror
 Literary
 Romance
```

## The order SQL runs a query in

You **write** `SELECT ... FROM ... WHERE ... ORDER BY ... LIMIT`, but the database works in a different order:

1. `FROM`: which table;
2. `WHERE`: which rows;
3. `SELECT`: which columns, and computing new ones;
4. `ORDER BY`: sorting;
5. `LIMIT` and `OFFSET`: cutting.

This explains a common error. An alias made in `SELECT` doesn't exist yet when `WHERE` runs:

```sql
SELECT title, price * stock AS stock_value
FROM books
WHERE stock_value > 70;
```

```text
ERROR:  column "stock_value" does not exist
```

Repeat the expression instead (`WHERE price * stock > 70`). In `ORDER BY`, which runs after `SELECT`, the alias works fine.

## Try it

Write queries for these questions, and check the row counts in brackets.

1. Titles and prices of books that cost 10 or more, most expensive first (5 rows).
2. Books with 3 or fewer in stock (4 rows).
3. Customers who are **not** in Almaty, sorted by name (4 rows: why not 5? You'll find out in the next lesson).
4. Books published before 1850 or after 1950 (4 rows).
5. The cheapest book whose title contains "and" in any case (`ILIKE`).
6. All orders placed in April 2026 (2 rows). Hint: `BETWEEN` works with dates.

## Summary

- `SELECT` picks and computes columns; `AS` names them.
- `WHERE` filters rows with comparisons, `IN`, `BETWEEN`, `LIKE`/`ILIKE`, and `AND`/`OR`/`NOT`; use brackets when mixing AND and OR.
- `ORDER BY` sorts (`DESC` for descending); without it, order isn't guaranteed.
- `LIMIT` and `OFFSET` cut results into pages; `DISTINCT` removes duplicates.
- Queries run FROM → WHERE → SELECT → ORDER BY → LIMIT.

## Key terms

- **Clause:** A part of a statement, such as SELECT, FROM, WHERE or ORDER BY.
- **Alias:** A name given to a column or expression with AS.
- **Predicate:** A condition that is true or false for each row.
- **Wildcard:** In LIKE patterns, % for any characters and _ for exactly one.
- **DISTINCT:** A keyword that removes duplicate rows from a result.
