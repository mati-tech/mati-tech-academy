---
title: Tables, rows and columns
module: 1
position: 3
minutes: 25
objectives:
  - Read a table definition and explain rows, columns, types and NULL
  - Choose suitable PostgreSQL data types for numbers, money, text, dates and true/false values
  - Create, change and remove a table with CREATE TABLE, ALTER TABLE and DROP TABLE
skills: [relational-modeling]
sources:
  - title: "PostgreSQL documentation: Creating a New Table"
    url: https://www.postgresql.org/docs/current/tutorial-table.html
  - title: "PostgreSQL documentation: Data Types"
    url: https://www.postgresql.org/docs/current/datatype.html
  - title: "PostgreSQL documentation: Modifying Tables"
    url: https://www.postgresql.org/docs/current/ddl-alter.html
---

## Why this matters

A table is the basic building block of a relational database. Choosing the right columns and types up front decides what data you can store, which mistakes the database can catch for you, and how easy your queries will be later.

## Tables, rows and columns

A **table** stores one kind of thing: books, customers, orders.

- Each **column** is one property, with a name and a **data type**: `title` is text, `price` is a number with two decimals.
- Each **row** is one item: one book.
- The same column always holds the same type in every row.

Here's what `\d books` shows for the bookshop:

```text
  Column   |     Type     | Nullable |           Default
-----------+--------------+----------+------------------------------
 book_id   | integer      | not null | generated always as identity
 title     | text         | not null |
 author_id | integer      | not null |
 genre     | text         | not null |
 price     | numeric(6,2) | not null |
 published | integer      |          |
 stock     | integer      | not null | 0
```

Reading it: every book has a whole-number ID that the database generates, a title, an author, a genre and a price that can't be empty; the publication year **may** be empty; and the stock is 0 unless you say otherwise.

## NULL: "unknown"

An empty value in SQL is **NULL**. It means "unknown" or "not applicable", and it is **not** the same as 0 or an empty text `''`. Customer Kwame Mensah has no city in our data: his `city` is NULL. You'll see in module 2 that NULL needs special care in queries. `NOT NULL` on a column forbids it.

## Common data types

| Type | Stores | Example values | Use for |
| --- | --- | --- | --- |
| `integer` | Whole numbers up to about 2.1 billion | `42`, `-7` | IDs, counts, years |
| `bigint` | Much larger whole numbers | `9000000000` | IDs of very large tables |
| `numeric(p,s)` | Exact decimals: p digits in total, s after the point | `9.99` in `numeric(6,2)` | **Money**, measurements that must be exact |
| `double precision` | Approximate decimals (floating point) | `3.14159` | Scientific values where tiny errors are fine |
| `text` | Text of any length | `'Emma'` | Names, titles, descriptions |
| `varchar(n)` | Text up to n characters | `'KZ'` in `varchar(2)` | When a maximum length is a real rule |
| `boolean` | `true`, `false` (or NULL) | `true` | Yes/no flags |
| `date` | A calendar date | `'2026-03-01'` | Birthdays, order dates |
| `timestamptz` | A moment in time, with time zone | `'2026-03-01 14:30:00+05'` | When something happened |

Why not floating point for money? Floats store numbers in binary, and most decimal fractions can't be stored exactly:

```sql
SELECT 0.1::double precision + 0.2::double precision AS float_sum,
       0.1::numeric + 0.2::numeric AS numeric_sum;
```

```text
      float_sum      | numeric_sum
---------------------+-------------
 0.30000000000000004 |         0.3
```

(`::` converts a value to a type.) Tiny errors like this add up over thousands of payments, so money uses `numeric`. Dates are written as text in `'YYYY-MM-DD'` form, which is unambiguous in every country.

## Creating a table

Let's add a table for book **reviews**:

```sql
CREATE TABLE reviews (
  review_id  integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  book_id    integer NOT NULL,
  rating     integer NOT NULL,
  comment    text,
  created_at timestamptz NOT NULL DEFAULT now()
);
```

- Column definitions are separated by commas: name, type, then options.
- `GENERATED ALWAYS AS IDENTITY` makes PostgreSQL number the rows 1, 2, 3… automatically.
- `DEFAULT now()` fills in the current time when you don't give one.
- Names are lowercase with underscores (`created_at`), a common convention that avoids quoting problems.

Add a row and look at it (you'll learn `INSERT` properly in module 3):

```sql
INSERT INTO reviews (book_id, rating, comment) VALUES (1, 5, 'A classic for a reason.');
SELECT review_id, book_id, rating, comment FROM reviews;
```

```text
 review_id | book_id | rating |         comment
-----------+---------+--------+-------------------------
         1 |       1 |      5 | A classic for a reason.
```

We didn't give `review_id` or `created_at`: the database filled them in.

## Types protect your data

The database refuses values that don't fit the column's type:

```sql
INSERT INTO reviews (book_id, rating) VALUES (1, 'great');
```

```text
ERROR:  invalid input syntax for type integer: "great"
```

Nothing is inserted. That's a feature: bad data never gets in.

## Changing and removing tables

`ALTER TABLE` changes an existing table:

```sql
ALTER TABLE reviews ADD COLUMN helpful_votes integer NOT NULL DEFAULT 0;
ALTER TABLE reviews RENAME COLUMN comment TO review_text;
SELECT review_id, rating, review_text, helpful_votes FROM reviews;
```

Existing rows get the default value (0) for the new column.

`DROP TABLE` deletes a table **and all its rows**, with no undo:

```sql
DROP TABLE reviews;
```

> [!WARNING]
> `DROP TABLE` and `DROP DATABASE` are permanent. On real systems, make sure you're connected to the right database (the psql prompt shows its name) and that a backup exists.

Commands that define structure (`CREATE`, `ALTER`, `DROP`) are called **DDL**, data definition language. Commands that work with the rows (`SELECT`, `INSERT`, `UPDATE`, `DELETE`) are **DML**, data manipulation language.

## Try it

1. Run `\d customers` and `\d orders`. For each column, say in words what it may contain.
2. Create a table `events` with an ID, a `title` (required), a `starts_at` moment, a `price` in money and an `is_online` yes/no flag that's `false` by default. Insert one row and select it.
3. Add a `city` column with `ALTER TABLE`, then drop the table.

## Summary

- A table has columns (name and type) and rows (one item each); NULL means unknown, not zero.
- Use `integer` for counts and IDs, `numeric` for money, `text` for text, `date` and `timestamptz` for time, `boolean` for flags.
- `CREATE TABLE` defines columns, identity IDs and defaults; `ALTER TABLE` changes a table; `DROP TABLE` deletes it for good.
- Types reject values that don't fit, keeping bad data out.

## Key terms

- **Column:** A named property of a table with a fixed data type.
- **Row:** One item stored in a table.
- **Data type:** The kind of values a column accepts, such as integer, numeric, text or date.
- **NULL:** A missing or unknown value.
- **Identity column:** A column whose values the database generates automatically.
- **DDL and DML:** Statements that define structure (CREATE, ALTER, DROP) and that work with rows (SELECT, INSERT, UPDATE, DELETE).
