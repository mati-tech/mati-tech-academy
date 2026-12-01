---
title: INSERT, UPDATE and DELETE
module: 3
position: 1
minutes: 30
objectives:
  - Add rows with INSERT, including several rows at once and RETURNING
  - Change rows with UPDATE and remove them with DELETE, always with a careful WHERE
  - Insert-or-update with ON CONFLICT
  - Follow a safe routine before changing data
skills: [sql-data-changes]
sources:
  - title: "PostgreSQL documentation: Data Manipulation (Inserting, Updating, Deleting)"
    url: https://www.postgresql.org/docs/current/dml.html
  - title: "PostgreSQL documentation: INSERT (including ON CONFLICT)"
    url: https://www.postgresql.org/docs/current/sql-insert.html
  - title: "PostgreSQL documentation: Returning Data from Modified Rows"
    url: https://www.postgresql.org/docs/current/dml-returning.html
---

## Why this matters

Reading data can't break anything. Changing it can: one `UPDATE` without a `WHERE` can set every price in the shop to the same value in a millisecond. This lesson covers the three statements that change rows, and a routine that keeps you safe. Reset the bookshop with `\i bookshop.sql` before you start, and again whenever you like.

## INSERT: adding rows

```sql
INSERT INTO authors (name, country) VALUES ('Toni Morrison', 'United States');
```

- List the columns you're filling, then the values in the **same order**.
- Columns you leave out get their default (an identity number, `current_date`, `0`…) or NULL.
- psql replies `INSERT 0 1`: one row inserted.

Insert several rows at once by separating them with commas. `RETURNING` shows values the database generated, such as the new IDs:

```sql
INSERT INTO books (title, author_id, genre, price, published, stock)
VALUES ('Beloved', 8, 'Literary', 13.50, 1987, 5),
       ('Song of Solomon', 8, 'Literary', 12.50, 1977, 3)
RETURNING book_id, title;
```

```text
 book_id |      title
---------+-----------------
      11 | Beloved
      12 | Song of Solomon
```

(Toni Morrison got `author_id` 8; in a real app you'd read it with `RETURNING author_id` instead of guessing.)

```sql
INSERT INTO customers (name, email, city)
VALUES ('Marta Silva', 'marta@example.com', 'Lisbon')
RETURNING customer_id, joined_on;
```

`joined_on` wasn't given, so it's today's date, from the column's `DEFAULT current_date`.

All the constraints from module 1 apply on every insert: a duplicate email, a missing title or a negative price is refused.

## UPDATE: changing rows

```text
UPDATE table SET column = new_value, other_column = ... WHERE condition;
```

A 10% price rise on adventure books:

```sql
UPDATE books SET price = price * 1.10 WHERE genre = 'Adventure';
SELECT title, price FROM books WHERE genre = 'Adventure';
```

```text
             title              | price
--------------------------------+-------
 Adventures of Huckleberry Finn |  8.79
 The Adventures of Tom Sawyer   |  7.69
```

`price * 1.10` uses each row's own current price. The column is `numeric(6,2)`, so 8.789 is rounded to 8.79. psql replies `UPDATE 2`: always check that number matches what you expected.

Update one specific row by its **primary key**, the safest way to target a row:

```sql
UPDATE customers SET city = 'Accra' WHERE customer_id = 6 RETURNING name, city;
```

```text
     name     | city
--------------+-------
 Kwame Mensah | Accra
```

Constraints protect updates too. War and Peace has 3 copies:

```sql
UPDATE books SET stock = stock - 5 WHERE book_id = 3;
```

```text
ERROR:  new row for relation "books" violates check constraint "books_stock_check"
DETAIL:  Failing row contains (3, War and Peace, 2, Historical, 15.00, 1869, -2).
```

## DELETE: removing rows

```sql
DELETE FROM customers WHERE customer_id = 8 RETURNING name;
```

```text
    name
-------------
 Marta Silva
```

Foreign keys decide whether a delete is allowed. Order 4 still has items, and `order_items.order_id` has no `ON DELETE CASCADE`:

```sql
DELETE FROM orders WHERE order_id = 4;
```

```text
ERROR:  update or delete on table "orders" violates foreign key constraint "order_items_order_id_fkey" on table "order_items"
```

You'd delete its items first (`DELETE FROM order_items WHERE order_id = 4;`), then the order. In practice, shops rarely delete orders at all: they set `status = 'cancelled'` and keep the history.

## The missing WHERE

```text
UPDATE books SET price = 5;
DELETE FROM customers;
```

Without `WHERE`, `UPDATE` changes **every row** and `DELETE` removes **every row**. There's no "Are you sure?" and no undo button (unless you used a transaction, next lesson).

> [!WARNING]
> A safe routine for every UPDATE or DELETE:
> 1. Write it as a `SELECT` with the same `WHERE` first, and check which rows and how many come back.
> 2. Change `SELECT ...` to `UPDATE ... SET ...` or `DELETE`, keeping the `WHERE` exactly as it was.
> 3. Check the row count psql reports (`UPDATE 2`).
> 4. On important data, do it inside a transaction so you can roll back.

(`TRUNCATE books;` also empties a table, faster than `DELETE`; it's for emptying test tables, never for normal changes.)

## Insert or update: ON CONFLICT

Sometimes you want "add this customer, but if the email already exists, don't fail". `ON CONFLICT` handles a unique-constraint clash:

```sql
INSERT INTO customers (name, email) VALUES ('Tom F.', 'tom@example.com')
ON CONFLICT (email) DO NOTHING;
```

psql replies `INSERT 0 0`: nothing inserted, and no error. Or update the existing row instead, often called an **upsert**:

```sql
INSERT INTO customers (name, email, city)
VALUES ('Tom Fischer', 'tom@example.com', 'Hamburg')
ON CONFLICT (email) DO UPDATE SET city = EXCLUDED.city
RETURNING customer_id, name, city;
```

```text
 customer_id |    name     |  city
-------------+-------------+---------
           2 | Tom Fischer | Hamburg
```

`EXCLUDED` means "the row you tried to insert". Tom kept his ID and orders; only his city changed.

## Try it

Reset the bookshop first.

1. Add a new author and two of their books in one `INSERT`, using `RETURNING` to see the new IDs.
2. Mark order 8 as shipped. Check the row count.
3. The shop received 10 more copies of every book with fewer than 3 in stock. Run the `SELECT` first, then the `UPDATE`. How many rows changed?
4. Try to delete book 1. What stops you, and why is that good?
5. Delete the author you added in step 1. What do you have to do first?
6. Use `ON CONFLICT` to add a customer with the email `lina@example.com`, updating her city to `Irbid` if she already exists.

## Summary

- `INSERT INTO t (cols) VALUES (...), (...)` adds rows; `RETURNING` shows generated values.
- `UPDATE t SET ... WHERE ...` changes rows; `DELETE FROM t WHERE ...` removes them; constraints and foreign keys still apply.
- Without `WHERE`, every row is changed or deleted: SELECT first, check row counts, use transactions.
- `ON CONFLICT ... DO NOTHING` or `DO UPDATE` handles duplicates gracefully.

## Key terms

- **INSERT:** A statement that adds new rows.
- **UPDATE:** A statement that changes values in existing rows.
- **DELETE:** A statement that removes rows.
- **RETURNING:** A clause that returns values from the rows just inserted, updated or deleted.
- **Upsert:** Inserting a row, or updating it if it already exists (ON CONFLICT ... DO UPDATE).
