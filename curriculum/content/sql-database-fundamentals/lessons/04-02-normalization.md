---
title: Normalization
module: 4
position: 2
minutes: 40
objectives:
  - Recognise update, insert and delete anomalies caused by redundant data
  - Apply first, second and third normal form to a table design
  - Normalize a flat spreadsheet import into related tables with INSERT ... SELECT
  - Explain when deliberate denormalization can be acceptable
skills: [database-design]
sources:
  - title: "Wikipedia: Database normalization"
    url: https://en.wikipedia.org/wiki/Database_normalization
  - title: "Wikipedia: Third normal form"
    url: https://en.wikipedia.org/wiki/Third_normal_form
  - title: "PostgreSQL documentation: INSERT (INSERT ... SELECT)"
    url: https://www.postgresql.org/docs/current/sql-insert.html
---

## Why this matters

Data often arrives as one big spreadsheet: every row repeats the customer's details, the book, the author. **Normalization** is the method for splitting such data into tables so that **each fact is stored exactly once**. It's the theory behind the bookshop's design, and a routine practical job: cleaning up and importing exported data.

## A flat import

The shop's old system exported sales as one sheet. Load it into PostgreSQL as a table (in the bookshop database; it doesn't touch the other tables):

```sql
CREATE TABLE sales_import (
  order_no   integer,
  ordered_on date,
  customer   text,
  email      text,
  city       text,
  book       text,
  author     text,
  author_country text,
  price      numeric(6,2),
  quantity   integer
);

INSERT INTO sales_import VALUES
  (101, '2026-03-01', 'Aigerim Bekova', 'aigerim@example.com', 'Almaty', 'Pride and Prejudice', 'Jane Austen', 'United Kingdom', 9.99, 1),
  (101, '2026-03-01', 'Aigerim Bekova', 'aigerim@example.com', 'Almaty', 'Things Fall Apart', 'Chinua Achebe', 'Nigeria', 10.50, 2),
  (102, '2026-03-04', 'Tom Fischer', 'tom@example.com', 'Berlin', 'War and Peace', 'Leo Tolstoy', 'Russia', 15.00, 1),
  (103, '2026-04-10', 'Aigerim Bekova', 'aigerim@exmaple.com', 'Almaty', 'Emma', 'Jane Austen', 'United Kingdom', 8.50, 1),
  (104, '2026-05-05', 'Ravi Kumar', 'ravi@example.com', 'Pune', 'Pride and Prejudice', 'Jane Austen', 'UK', 9.99, 2),
  (104, '2026-05-05', 'Ravi Kumar', 'ravi@example.com', 'Pune', 'Anna Karenina', 'Leo Tolstoy', 'Russia', 12.00, 1);
```

Look at what's repeated: Aigerim's name, email and city on three rows; Jane Austen's country on three rows; the price of Pride and Prejudice twice. Repetition isn't just wasteful; it causes **anomalies**.

## Three anomalies

| Anomaly | What goes wrong | In this table |
| --- | --- | --- |
| **Update** | A fact stored in many rows must be changed in all of them; miss one and the data contradicts itself | Aigerim changes her email: three rows to update |
| **Insert** | You can't store one fact without another | A new customer can't be added until they order something |
| **Delete** | Deleting one fact destroys another | Delete order 102, and Tom Fischer disappears from the database completely |

The update anomaly has already happened here. Ask for each customer's email:

```sql
SELECT DISTINCT customer, email FROM sales_import ORDER BY customer;
SELECT DISTINCT author, author_country FROM sales_import ORDER BY author;
```

```text
    customer    |        email
----------------+---------------------
 Aigerim Bekova | aigerim@exmaple.com
 Aigerim Bekova | aigerim@example.com
 Ravi Kumar     | ravi@example.com
 Tom Fischer    | tom@example.com
```

One customer, two emails (one with a typo); and Jane Austen's country is both "United Kingdom" and "UK". Which is right? The table can't tell you.

## The normal forms

Normal forms are a checklist. Each includes the ones before it. A popular summary: every non-key column must depend on **the key, the whole key, and nothing but the key**.

### First normal form (1NF): one value per cell

- Each column holds a **single value**, not a list (`'classic, russian'`) or repeating columns (`book1`, `book2`, `book3`).
- Each row can be identified by a key.

Our import is in 1NF: one book per row. The key is the pair (`order_no`, `book`).

### Second normal form (2NF): the whole key

Every non-key column must depend on the **whole** key, not just part of it. This only matters when the key has several columns.

With the key (`order_no`, `book`): `quantity` depends on both (how many of *this* book in *this* order), fine. But `ordered_on` and `customer` depend only on `order_no`, and `author` and `price` depend only on `book`. So: move order facts into an `orders` table and book facts into a `books` table.

### Third normal form (3NF): nothing but the key

No non-key column may depend on **another non-key column**. In a `books` table, `author_country` depends on the author, not on the book. That's a **transitive dependency**: book → author → country. Move it into an `authors` table. Likewise, a customer's email and city depend on the customer, not on the order.

The result is exactly the shape of the bookshop: customers, authors, books, orders, and order items.

## Normalizing with SQL

**Step 1: clean up.** Fix the inconsistencies first, or they'll become duplicate rows:

```sql
UPDATE sales_import SET email = 'aigerim@example.com' WHERE email = 'aigerim@exmaple.com';
UPDATE sales_import SET author_country = 'United Kingdom' WHERE author_country = 'UK';
```

**Step 2: tables for the independent entities.** `INSERT ... SELECT DISTINCT` fills a table from a query, one row per distinct value:

```sql
CREATE TABLE n_customers (
  customer_id integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  name  text NOT NULL,
  email text NOT NULL UNIQUE,
  city  text
);
INSERT INTO n_customers (name, email, city)
SELECT DISTINCT customer, email, city FROM sales_import;

CREATE TABLE n_authors (
  author_id integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  name    text NOT NULL UNIQUE,
  country text
);
INSERT INTO n_authors (name, country)
SELECT DISTINCT author, author_country FROM sales_import;
```

(The `n_` prefix just keeps these practice tables apart from the real bookshop tables.)

**Step 3: tables that refer to them.** Join back to the new tables to look up the generated IDs:

```sql
CREATE TABLE n_books (
  book_id   integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  title     text NOT NULL,
  author_id integer NOT NULL REFERENCES n_authors,
  price     numeric(6,2) NOT NULL
);
INSERT INTO n_books (title, author_id, price)
SELECT DISTINCT s.book, a.author_id, s.price
FROM sales_import s JOIN n_authors a ON a.name = s.author;

CREATE TABLE n_orders (
  order_no    integer PRIMARY KEY,
  customer_id integer NOT NULL REFERENCES n_customers,
  ordered_on  date NOT NULL
);
INSERT INTO n_orders (order_no, customer_id, ordered_on)
SELECT DISTINCT s.order_no, c.customer_id, s.ordered_on
FROM sales_import s JOIN n_customers c ON c.email = s.email;
```

(`REFERENCES n_authors` with no column means "its primary key".)

**Step 4: the junction table**, one row per line of the original sheet:

```sql
CREATE TABLE n_order_items (
  order_no   integer REFERENCES n_orders,
  book_id    integer REFERENCES n_books,
  quantity   integer NOT NULL CHECK (quantity > 0),
  unit_price numeric(6,2) NOT NULL,
  PRIMARY KEY (order_no, book_id)
);
INSERT INTO n_order_items (order_no, book_id, quantity, unit_price)
SELECT s.order_no, b.book_id, s.quantity, s.price
FROM sales_import s JOIN n_books b ON b.title = s.book;
```

**Step 5: check.** Six sheet rows became 3 customers, 3 authors, 5 books, 4 orders and 6 items:

```sql
SELECT (SELECT count(*) FROM n_customers) AS customers,
       (SELECT count(*) FROM n_authors) AS authors,
       (SELECT count(*) FROM n_books) AS books,
       (SELECT count(*) FROM n_orders) AS orders,
       (SELECT count(*) FROM n_order_items) AS items;
```

```text
 customers | authors | books | orders | items
-----------+---------+-------+--------+-------
         3 |       3 |     5 |      4 |     6
```

And joins rebuild the original sheet whenever you need it, without storing anything twice:

```sql
SELECT o.order_no, o.ordered_on, c.name AS customer, b.title AS book,
       a.name AS author, oi.quantity
FROM n_orders o
JOIN n_customers c    ON c.customer_id = o.customer_id
JOIN n_order_items oi ON oi.order_no = o.order_no
JOIN n_books b        ON b.book_id = oi.book_id
JOIN n_authors a      ON a.author_id = b.author_id
ORDER BY o.order_no, b.title;
```

Now Aigerim's email lives in one row: change it once and every order "sees" the new value. A customer can exist without orders, and deleting an order doesn't delete the customer.

> [!NOTE]
> Notice `unit_price` in `n_order_items`. Isn't that the book's price stored twice? No: it's a **different fact**, the price *paid on that day*. When the book's price changes next month, old orders must keep their original price. Normalization is about facts, not about column names.

## Denormalization

Sometimes designers **deliberately** store a calculated or repeated value, for example a monthly sales summary table for a dashboard that would otherwise run a heavy query every second. That's **denormalization**: a trade of storage and extra update work for read speed. Do it only when you've measured a real need, and keep one normalized source of truth that the copy can be rebuilt from. For a beginner's projects: normalize to 3NF.

## Try it

For questions 1 to 3, say which normal form the table breaks and how you'd fix it.

1. `students(student_id, name, phones)`, where `phones` holds `'555-1234, 555-9876'`.
2. `enrollments(student_id, course_id, grade, course_title)`, with the key (`student_id`, `course_id`).
3. `employees(employee_id, name, department_id, department_name)`.
4. In `sales_import`, which facts would be lost by deleting order 102?
5. Add a sale to `sales_import` for a new customer, then write the statements to move just that sale into the `n_` tables.
6. Drop the `n_` tables and `sales_import` when you're done (drop the tables with foreign keys first, or list them all in one `DROP TABLE`).

## Summary

- Redundant data causes update, insert and delete anomalies.
- 1NF: one value per cell. 2NF: non-key columns depend on the whole key. 3NF: no dependencies between non-key columns.
- Normalize an import by cleaning it, then `INSERT ... SELECT DISTINCT` into entity tables, then joining back for the IDs.
- Normalized tables store each fact once; joins rebuild any combined view.
- Denormalize only deliberately, for measured performance needs.

## Key terms

- **Normalization:** Organising tables so that each fact is stored once.
- **Anomaly:** An inconsistency or loss of data caused by redundancy (update, insert or delete anomaly).
- **Functional dependency:** When one column's value determines another's, such as author → country.
- **Transitive dependency:** A non-key column depending on another non-key column.
- **Denormalization:** Deliberately adding redundancy, usually for read performance.
