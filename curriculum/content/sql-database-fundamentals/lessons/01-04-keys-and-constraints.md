---
title: Keys and constraints
module: 1
position: 4
minutes: 30
objectives:
  - Explain primary keys, including natural, surrogate and composite keys
  - Link tables with foreign keys and choose what happens on delete
  - Use NOT NULL, UNIQUE, CHECK and DEFAULT to keep data valid
  - Read constraint error messages and fix the cause
skills: [relational-modeling]
sources:
  - title: "PostgreSQL documentation: Constraints"
    url: https://www.postgresql.org/docs/current/ddl-constraints.html
  - title: "PostgreSQL documentation: Foreign Keys (tutorial)"
    url: https://www.postgresql.org/docs/current/tutorial-fk.html
---

## Why this matters

Applications have bugs, and people make typos. **Constraints** are rules the database checks on every single change, whoever makes it: your app, a script, or a colleague in psql. They're the last line of defence that keeps the data trustworthy, and **keys** are what connect tables into one database.

## Primary keys

A **primary key** identifies each row uniquely. It must be **unique** and **never NULL**, and each table has one.

```text
customer_id integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY
```

Two kinds of primary key:

- A **surrogate key** is a meaningless number made up by the database, like `customer_id`. It never needs to change.
- A **natural key** is real data that's already unique, like a country code `'KZ'` or an ISBN. Natural keys look attractive, but real-world "unique" data can change (people change emails) or turn out not to be unique after all. Surrogate keys are the safe default.

A **composite key** uses several columns together. In `order_items`, one order can contain many books and one book can be in many orders, but each book appears **once per order**:

```text
PRIMARY KEY (order_id, book_id)
```

> [!NOTE]
> IDs can have gaps: if an insert fails or is rolled back, the number it took is not reused. That's normal. Never rely on IDs being continuous, and never reuse them.

## Foreign keys

A **foreign key** says "this value must exist as a key in that other table":

```text
customer_id integer NOT NULL REFERENCES customers (customer_id)
```

Every order must belong to a real customer. Try to break the rule:

```sql
INSERT INTO orders (customer_id, ordered_on, status) VALUES (99, '2026-07-01', 'new');
```

```text
ERROR:  insert or update on table "orders" violates foreign key constraint "orders_customer_id_fkey"
DETAIL:  Key (customer_id)=(99) is not present in table "customers".
```

The rule works in the other direction too. Customer 1 has orders, so they can't simply be deleted:

```sql
DELETE FROM customers WHERE customer_id = 1;
```

```text
ERROR:  update or delete on table "customers" violates foreign key constraint "orders_customer_id_fkey" on table "orders"
DETAIL:  Key (customer_id)=(1) is still referenced from table "orders".
```

This protects **referential integrity**: no order ever points to a customer who isn't there.

### What should happen on delete?

You choose when you define the foreign key:

| Option | When the referenced row is deleted | Example use |
| --- | --- | --- |
| (default) `NO ACTION` or `RESTRICT` | The delete is refused | Customers with orders: keep the history |
| `ON DELETE CASCADE` | The referencing rows are deleted too | Reviews of a book that's removed |
| `ON DELETE SET NULL` | The reference becomes NULL | A task whose assigned employee leaves |

Use `CASCADE` carefully: one delete can quietly remove many rows in other tables.

## Other constraints

| Constraint | Rule | From the bookshop |
| --- | --- | --- |
| `NOT NULL` | A value is required | `title text NOT NULL` |
| `UNIQUE` | No two rows may share the value | `email text NOT NULL UNIQUE` |
| `CHECK (condition)` | The condition must be true | `CHECK (price > 0)`, `CHECK (status IN ('new', 'shipped', 'cancelled'))` |
| `DEFAULT value` | Used when no value is given (not a rule, but often listed with them) | `stock integer NOT NULL DEFAULT 0` |

Each one, broken on purpose:

```sql
INSERT INTO customers (name, email) VALUES ('Tom Copy', 'tom@example.com');
```

```text
ERROR:  duplicate key value violates unique constraint "customers_email_key"
DETAIL:  Key (email)=(tom@example.com) already exists.
```

```sql
INSERT INTO books (title, author_id, genre, price) VALUES ('Cheap Book', 1, 'Romance', -5);
```

```text
ERROR:  new row for relation "books" violates check constraint "books_price_check"
```

```sql
INSERT INTO orders (customer_id, ordered_on, status) VALUES (1, '2026-07-01', 'lost');
```

```text
ERROR:  new row for relation "orders" violates check constraint "orders_status_check"
```

Error messages name the **constraint** and usually show the offending value in `DETAIL`. Read them: they tell you exactly what's wrong.

## Putting it together: a reviews table done properly

In the last lesson's `reviews` table, nothing stopped a rating of 99 or a review of a book that doesn't exist. Here it is with constraints:

```sql
CREATE TABLE reviews (
  review_id   integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  book_id     integer NOT NULL REFERENCES books (book_id) ON DELETE CASCADE,
  customer_id integer NOT NULL REFERENCES customers (customer_id),
  rating      integer NOT NULL CHECK (rating BETWEEN 1 AND 5),
  review_text text,
  created_at  timestamptz NOT NULL DEFAULT now(),
  UNIQUE (book_id, customer_id)
);

INSERT INTO reviews (book_id, customer_id, rating, review_text)
VALUES (1, 1, 5, 'A classic for a reason.');
```

- `CHECK (rating BETWEEN 1 AND 5)` allows only 1 to 5 stars.
- `UNIQUE (book_id, customer_id)` lets each customer review each book only once.
- `ON DELETE CASCADE` removes a book's reviews if the book is deleted.

Test the rules:

```sql
INSERT INTO reviews (book_id, customer_id, rating) VALUES (1, 1, 4);
```

```text
ERROR:  duplicate key value violates unique constraint "reviews_book_id_customer_id_key"
DETAIL:  Key (book_id, customer_id)=(1, 1) already exists.
```

You can also add a constraint to an existing table, as long as the current data already follows it:

```sql
ALTER TABLE authors ADD CONSTRAINT authors_name_unique UNIQUE (name);
```

## Try it

1. Try to insert a review with a rating of 6, and one for book 999. Read the errors.
2. Try to give two customers the same email. Then give a new customer a unique email and no city: does it work? Why?
3. Look at `order_items` with `\d order_items`. What stops the same book appearing twice in one order? What stops a quantity of 0?
4. Which `ON DELETE` option would you choose for `order_items.order_id`, and why?

## Summary

- A primary key uniquely identifies rows; surrogate (generated) keys are the safe default; composite keys combine columns.
- Foreign keys keep references valid in both directions; choose RESTRICT, CASCADE or SET NULL for deletes.
- NOT NULL, UNIQUE and CHECK reject bad data on every change; DEFAULT fills in missing values.
- Constraint errors name the rule and the offending value.

## Key terms

- **Primary key:** The column or columns that uniquely identify each row.
- **Surrogate key:** A generated identifier with no business meaning.
- **Composite key:** A key made of more than one column.
- **Foreign key:** A column whose values must exist as a key in another table.
- **Referential integrity:** The guarantee that every reference points to a row that exists.
- **CHECK constraint:** A condition every row must satisfy.
