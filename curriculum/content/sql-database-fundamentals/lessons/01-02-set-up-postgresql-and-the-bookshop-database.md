---
title: "Set up PostgreSQL and the bookshop database"
module: 1
position: 2
minutes: 30
objectives:
  - Install PostgreSQL and connect with psql or pgAdmin
  - Create a database and load the course's bookshop sample data
  - Use the essential psql commands to explore a database
  - Run a first SQL query
skills: [relational-modeling]
sources:
  - title: "PostgreSQL: Downloads"
    url: https://www.postgresql.org/download/
  - title: "PostgreSQL documentation: psql"
    url: https://www.postgresql.org/docs/current/app-psql.html
  - title: "Ubuntu Server documentation: Install and configure PostgreSQL"
    url: https://ubuntu.com/server/docs/how-to/databases/install-postgresql/
---

## Why this matters

You learn SQL by typing it. In this lesson you'll install PostgreSQL, a free, open-source and very widely used database, create a database for an online **bookshop**, and fill it with sample data. Every example and exercise in this course uses this bookshop, so you can run them all yourself and compare your results.

## Step 1: Install PostgreSQL

Go to the official download page, **postgresql.org/download**, and pick your system:

| System | How to install | How to get a SQL prompt |
| --- | --- | --- |
| Windows | The interactive installer linked from the download page. Remember the password you set for the `postgres` user | Start menu: **SQL Shell (psql)**, or **pgAdmin** |
| macOS | **Postgres.app** or the installer from the download page | Open Postgres.app and double-click a database, or run `psql` |
| Ubuntu or Debian | `sudo apt install postgresql` | `sudo -u postgres psql` |

The installers include **psql**, the command-line client we use in this course. **pgAdmin** is a graphical alternative: everything in this course works there too, in its Query Tool.

> [!TIP]
> On Linux, a handy setup is a database user with the same name as your Linux user. Run `sudo -u postgres createuser --createdb $USER` once; after that, `createdb bookshop` and `psql bookshop` work without passwords.

## Step 2: Create the database

At the psql prompt (it looks like `postgres=#`), create a database and connect to it:

```text
CREATE DATABASE bookshop;
\c bookshop
```

The prompt changes to `bookshop=#`. Commands starting with a backslash, like `\c`, are **psql commands**, not SQL; they don't need a semicolon. SQL statements **end with a semicolon**: if you press Enter without one, psql waits for more (the prompt changes to `bookshop-#`).

## Step 3: Load the bookshop data

Save the script below as a file called `bookshop.sql` (in any text editor, as plain text). It creates five tables and fills them with data. Don't worry about understanding it yet: by the end of module 1 you'll be able to read every line.

```sql
-- bookshop.sql: sample database for the SQL and Database Fundamentals course
DROP TABLE IF EXISTS order_items, orders, customers, books, authors;

CREATE TABLE authors (
  author_id  integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  name       text NOT NULL,
  country    text
);

CREATE TABLE books (
  book_id    integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  title      text NOT NULL,
  author_id  integer NOT NULL REFERENCES authors (author_id),
  genre      text NOT NULL,
  price      numeric(6,2) NOT NULL CHECK (price > 0),
  published  integer,
  stock      integer NOT NULL DEFAULT 0 CHECK (stock >= 0)
);

CREATE TABLE customers (
  customer_id integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  name        text NOT NULL,
  email       text NOT NULL UNIQUE,
  city        text,
  joined_on   date NOT NULL DEFAULT current_date
);

CREATE TABLE orders (
  order_id    integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  customer_id integer NOT NULL REFERENCES customers (customer_id),
  ordered_on  date NOT NULL,
  status      text NOT NULL CHECK (status IN ('new', 'shipped', 'cancelled'))
);

CREATE TABLE order_items (
  order_id   integer REFERENCES orders (order_id),
  book_id    integer REFERENCES books (book_id),
  quantity   integer NOT NULL CHECK (quantity > 0),
  unit_price numeric(6,2) NOT NULL,
  PRIMARY KEY (order_id, book_id)
);

INSERT INTO authors (name, country) VALUES
  ('Jane Austen', 'United Kingdom'),
  ('Leo Tolstoy', 'Russia'),
  ('Chinua Achebe', 'Nigeria'),
  ('Mark Twain', 'United States'),
  ('Mary Shelley', 'United Kingdom'),
  ('Fyodor Dostoevsky', 'Russia'),
  ('Rabindranath Tagore', 'India');

INSERT INTO books (title, author_id, genre, price, published, stock) VALUES
  ('Pride and Prejudice', 1, 'Romance', 9.99, 1813, 12),
  ('Emma', 1, 'Romance', 8.50, 1815, 4),
  ('War and Peace', 2, 'Historical', 15.00, 1869, 3),
  ('Anna Karenina', 2, 'Romance', 12.00, 1878, 0),
  ('Things Fall Apart', 3, 'Literary', 10.50, 1958, 7),
  ('Adventures of Huckleberry Finn', 4, 'Adventure', 7.99, 1884, 9),
  ('The Adventures of Tom Sawyer', 4, 'Adventure', 6.99, 1876, 5),
  ('Frankenstein', 5, 'Horror', 8.99, 1818, 6),
  ('Crime and Punishment', 6, 'Literary', 11.50, 1866, 2),
  ('The Brothers Karamazov', 6, 'Literary', 14.00, 1880, 1);

INSERT INTO customers (name, email, city, joined_on) VALUES
  ('Aigerim Bekova', 'aigerim@example.com', 'Almaty', '2026-01-15'),
  ('Tom Fischer', 'tom@example.com', 'Berlin', '2026-02-03'),
  ('Lina Haddad', 'lina@example.com', 'Amman', '2026-02-20'),
  ('Ravi Kumar', 'ravi@example.com', 'Pune', '2026-03-11'),
  ('Sofia Rossi', 'sofia@example.com', 'Milan', '2026-04-02'),
  ('Kwame Mensah', 'kwame@example.com', NULL, '2026-05-19'),
  ('Elena Petrova', 'elena@example.com', 'Almaty', '2026-06-07');

INSERT INTO orders (customer_id, ordered_on, status) VALUES
  (1, '2026-03-01', 'shipped'),
  (2, '2026-03-04', 'shipped'),
  (1, '2026-04-10', 'shipped'),
  (3, '2026-04-12', 'cancelled'),
  (4, '2026-05-05', 'shipped'),
  (5, '2026-06-01', 'shipped'),
  (2, '2026-06-15', 'new'),
  (7, '2026-06-20', 'new');

INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES
  (1, 1, 1, 9.99),
  (1, 5, 2, 10.50),
  (2, 3, 1, 15.00),
  (3, 8, 1, 8.99),
  (3, 6, 1, 7.99),
  (4, 4, 1, 12.00),
  (5, 1, 2, 9.99),
  (5, 9, 1, 11.50),
  (6, 2, 1, 8.50),
  (7, 10, 1, 14.00),
  (7, 7, 3, 6.99),
  (8, 5, 1, 10.50);
```

Then load it from psql, giving the path to the file:

```text
\i bookshop.sql
```

(On Windows, use the full path with forward slashes, for example `\i C:/Users/anna/Documents/bookshop.sql`. You can also paste the whole script into psql or pgAdmin's Query Tool.) You'll see some `NOTICE: table ... does not exist, skipping` lines the first time; that's the `DROP TABLE IF EXISTS` line at the top, and it's harmless. Because of it, you can run the script again at any time to **reset** the bookshop to its original state.

## Step 4: Look around with psql commands

| Command | What it does |
| --- | --- |
| `\l` | List databases |
| `\c bookshop` | Connect to a database |
| `\dt` | List tables in the current database |
| `\d books` | Describe a table: its columns, types and constraints |
| `\i file.sql` | Run SQL from a file |
| `\x` | Toggle expanded display (one column per line, handy for wide rows) |
| `\?` | Help on psql commands |
| `\h SELECT` | Help on an SQL command |
| `\q` | Quit |

Try `\dt` now. You should see `authors`, `books`, `customers`, `order_items` and `orders`.

## Step 5: Your first queries

```sql
SELECT * FROM authors;
```

`*` means "all columns". The result:

```text
 author_id |        name         |    country
-----------+---------------------+----------------
         1 | Jane Austen         | United Kingdom
         2 | Leo Tolstoy         | Russia
         3 | Chinua Achebe       | Nigeria
         4 | Mark Twain          | United States
         5 | Mary Shelley        | United Kingdom
         6 | Fyodor Dostoevsky   | Russia
         7 | Rabindranath Tagore | India
(7 rows)
```

And the query from the last lesson:

```sql
SELECT name, city
FROM customers
WHERE city = 'Almaty';
```

```text
      name      |  city
----------------+--------
 Aigerim Bekova | Almaty
 Elena Petrova  | Almaty
(2 rows)
```

SQL keywords are not case-sensitive (`select` works too), but writing them in capitals makes queries easier to read. Text values go in **single quotes**: `'Almaty'`.

## Try it

1. Install PostgreSQL, create the `bookshop` database and load the script.
2. Run `\d books`. Which columns does it have, and which types?
3. Show all rows of `books`, then of `orders`. How many of each are there?
4. Show the names and emails of all customers.

## Summary

- Install PostgreSQL from postgresql.org; connect with psql (or pgAdmin).
- `CREATE DATABASE bookshop;` then `\c bookshop`; load the sample data with `\i bookshop.sql`, and run it again to reset.
- Backslash commands (`\dt`, `\d table`, `\q`) are psql commands; SQL statements end with `;`.
- `SELECT * FROM table;` shows a whole table; text values go in single quotes.

## Key terms

- **PostgreSQL:** A free, open-source relational DBMS.
- **psql:** PostgreSQL's command-line client.
- **pgAdmin:** A graphical tool for managing and querying PostgreSQL.
- **SQL script:** A text file of SQL statements that can be run in one go.
- **Meta-command:** A psql command starting with a backslash, such as `\dt`.
