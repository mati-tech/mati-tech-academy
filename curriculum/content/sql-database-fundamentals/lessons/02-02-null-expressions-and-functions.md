---
title: NULL, expressions and functions
module: 2
position: 2
minutes: 30
objectives:
  - Test for missing values with IS NULL and replace them with COALESCE
  - Explain why comparisons with NULL are neither true nor false
  - Use common text, number and date functions in queries
  - Turn values into categories with CASE
skills: [sql-querying]
sources:
  - title: "PostgreSQL documentation: Comparison Functions and Operators (IS NULL)"
    url: https://www.postgresql.org/docs/current/functions-comparison.html
  - title: "PostgreSQL documentation: String Functions and Operators"
    url: https://www.postgresql.org/docs/current/functions-string.html
  - title: "PostgreSQL documentation: Date/Time Functions and Operators"
    url: https://www.postgresql.org/docs/current/functions-datetime.html
  - title: "PostgreSQL documentation: Conditional Expressions (CASE, COALESCE)"
    url: https://www.postgresql.org/docs/current/functions-conditional.html
---

## Why this matters

Real data has gaps, messy text and dates you need to calculate with. This lesson covers the tools for that, starting with the one that trips up almost every beginner: **NULL**. In the last lesson's exercise, "customers not in Almaty" returned 4 rows out of 7, even though only 2 customers live in Almaty. Here's why.

## NULL is not a value

NULL means "unknown". Kwame Mensah's city is NULL. Is his city "not Almaty"? We don't know, so the answer to `city <> 'Almaty'` for him is not true and not false but **unknown**, and `WHERE` only keeps rows where the condition is **true**. He disappears.

Even this finds nothing:

```sql
SELECT name, city FROM customers WHERE city = NULL;
```

```text
 name | city
------+------
(0 rows)
```

Nothing is ever *equal* to unknown, not even another unknown. To test for NULL, use `IS NULL` or `IS NOT NULL`:

```sql
SELECT name, city FROM customers WHERE city IS NULL;
```

```text
     name     | city
--------------+------
 Kwame Mensah |
```

So the full answer to "customers not in Almaty", including those whose city we don't know, is:

```sql
SELECT name
FROM customers
WHERE city <> 'Almaty' OR city IS NULL
ORDER BY name;
```

That returns 5 rows. NULL spreads through calculations too: `NULL + 5` is NULL, and joining text with `'a' || NULL` gives NULL.

> [!TIP]
> psql shows NULL as an empty space, which looks the same as empty text. Run `\pset null '(null)'` once per session to make NULLs visible.

### COALESCE: a fallback value

`COALESCE(a, b, ...)` returns the first argument that isn't NULL:

```sql
SELECT name, COALESCE(city, 'unknown') AS city
FROM customers
ORDER BY name;
```

```text
      name      |  city
----------------+---------
 Aigerim Bekova | Almaty
 Elena Petrova  | Almaty
 Kwame Mensah   | unknown
 Lina Haddad    | Amman
 Ravi Kumar     | Pune
 Sofia Rossi    | Milan
 Tom Fischer    | Berlin
```

The data isn't changed; only the result shows "unknown".

## Text functions

| Function | Result | Example | Gives |
| --- | --- | --- | --- |
| `upper(t)`, `lower(t)` | Change case | `upper('Emma')` | `EMMA` |
| `length(t)` | Number of characters | `length('Emma')` | `4` |
| `trim(t)` | Remove spaces at both ends | `trim('  Emma ')` | `Emma` |
| `a ‖ b` (written with two pipe characters) | Join text | `'Mark' ‖ ' Twain'` | `Mark Twain` |
| `substr(t, start, n)` | Part of a text | `substr('Frankenstein', 1, 5)` | `Frank` |
| `replace(t, old, new)` | Replace text | `replace('2026-03-01', '-', '/')` | `2026/03/01` |
| `split_part(t, sep, n)` | The nth piece | `split_part('tom@example.com', '@', 2)` | `example.com` |

(The table shows the join operator as ‖ for display reasons; in SQL you type two vertical bars, as in the example below.)

```sql
SELECT name || ' <' || email || '>' AS contact
FROM customers
WHERE city = 'Almaty';
```

```text
               contact
--------------------------------------
 Aigerim Bekova <aigerim@example.com>
 Elena Petrova <elena@example.com>
```

A common use of `lower` is case-insensitive matching: `WHERE lower(email) = lower('Tom@Example.com')`.

## Number functions

`round(x, 2)` rounds to two decimals, `ceil` and `floor` round up and down, `abs` removes the sign. A 10% sale on adventure books:

```sql
SELECT title, price, round(price * 0.9, 2) AS sale_price
FROM books
WHERE genre = 'Adventure';
```

```text
             title              | price | sale_price
--------------------------------+-------+------------
 Adventures of Huckleberry Finn |  7.99 |       7.19
 The Adventures of Tom Sawyer   |  6.99 |       6.29
```

## Dates

PostgreSQL can calculate with dates directly:

- `current_date` is today; `now()` is the current moment.
- `date + 14` is 14 days later; `date1 - date2` is the number of days between them.
- `extract(month FROM d)` takes out a part: `year`, `month`, `day`, `dow` (day of week).
- `date_trunc('month', d)` rounds down to the start of the month, useful for monthly reports.
- `to_char(d, 'DD Mon YYYY')` formats a date as text, for example `01 Mar 2026`.

```sql
SELECT order_id, ordered_on,
       extract(month FROM ordered_on) AS month,
       ordered_on + 14 AS due_by,
       DATE '2026-07-01' - ordered_on AS days_before_july
FROM orders
WHERE order_id <= 3;
```

```text
 order_id | ordered_on | month |   due_by   | days_before_july
----------+------------+-------+------------+------------------
        1 | 2026-03-01 |     3 | 2026-03-15 |              122
        2 | 2026-03-04 |     3 | 2026-03-18 |              119
        3 | 2026-04-10 |     4 | 2026-04-24 |               82
```

`DATE '2026-07-01'` writes a date value directly. With `current_date` instead, the numbers would depend on the day you run it.

## CASE: if-then in SQL

`CASE` picks a value based on conditions, checked from the top; the first true one wins, and `ELSE` covers the rest:

```sql
SELECT title, stock,
       CASE
         WHEN stock = 0 THEN 'sold out'
         WHEN stock <= 3 THEN 'low'
         ELSE 'ok'
       END AS stock_level
FROM books
ORDER BY stock;
```

```text
             title              | stock | stock_level
--------------------------------+-------+-------------
 Anna Karenina                  |     0 | sold out
 The Brothers Karamazov         |     1 | low
 Crime and Punishment           |     2 | low
 War and Peace                  |     3 | low
 Emma                           |     4 | ok
 ...
```

Without `ELSE`, rows that match no condition get NULL.

## Try it

1. Show every customer's name and city, with `'no city'` for missing cities.
2. Show each customer's name and the part of their email before the `@`.
3. Show each book's title and how many years ago it was published (use 2026), oldest first.
4. Label each book `'budget'` (under 8), `'standard'` (8 to 12) or `'premium'` (over 12). How many of each are there?
5. List orders placed on a weekend. Hint: `extract(dow FROM ordered_on)` is 0 for Sunday and 6 for Saturday.
6. Why does `WHERE published <> 1813` not return books whose year is NULL? (In our data, none are NULL, but a new book might be.)

## Summary

- NULL means unknown; comparisons with it are unknown, and WHERE drops them.
- Use `IS NULL` / `IS NOT NULL` to test, and `COALESCE` to show a fallback.
- Text functions (`upper`, `length`, `split_part`, joining with two pipes), number functions (`round`) and date arithmetic (`date + n`, `extract`, `date_trunc`) transform values in queries.
- `CASE WHEN ... THEN ... ELSE ... END` turns values into categories.

## Key terms

- **NULL:** A marker for a missing or unknown value.
- **Three-valued logic:** SQL conditions can be true, false or unknown.
- **COALESCE:** Returns the first non-NULL argument.
- **Function:** A named operation that takes values and returns a result, such as upper or round.
- **CASE expression:** Chooses a result based on conditions.
