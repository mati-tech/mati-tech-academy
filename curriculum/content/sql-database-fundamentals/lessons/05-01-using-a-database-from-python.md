---
title: Using a database from Python
module: 5
position: 1
minutes: 35
objectives:
  - Connect to a database from a Python program and run queries
  - Pass values safely with parameters, never by building SQL strings
  - Group changes into transactions in code and handle errors
  - Keep connection details out of your source code
skills: [database-performance-security, sql-data-changes]
sources:
  - title: "Python documentation: sqlite3"
    url: https://docs.python.org/3/library/sqlite3.html
  - title: "psycopg 3 documentation: Basic module usage"
    url: https://www.psycopg.org/psycopg3/docs/basic/usage.html
  - title: "psycopg 3 documentation: Passing parameters to SQL queries"
    url: https://www.psycopg.org/psycopg3/docs/basic/params.html
---

## Why this matters

People rarely type SQL into psql all day. Websites, apps and scripts send SQL from code: this Academy, for example, is a Python program that stores your progress in PostgreSQL. This lesson connects what you know from the Python course to what you know about SQL, and shows the three habits every developer needs: **parameters**, **transactions** and **keeping secrets out of code**.

## SQLite: a database in a file

Python includes **sqlite3**, a driver for **SQLite**, a small relational database that keeps everything in a single file and needs no server. It's used inside phones, browsers and countless apps, and it's perfect for learning, because the code below runs anywhere Python does. The SQL is almost the same as PostgreSQL's.

```python
import sqlite3

conn = sqlite3.connect("shop.db")
conn.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY,
        name  TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        city  TEXT
    )
""")

new_customers = [
    ("Aigerim Bekova", "aigerim@example.com", "Almaty"),
    ("Tom Fischer", "tom@example.com", "Berlin"),
    ("Elena Petrova", "elena@example.com", "Almaty"),
]
with conn:  # one transaction: commits at the end, rolls back on an error
    conn.executemany(
        "INSERT OR IGNORE INTO customers (name, email, city) VALUES (?, ?, ?)",
        new_customers,
    )

city = "Almaty"
rows = conn.execute(
    "SELECT name, email FROM customers WHERE city = ? ORDER BY name", (city,)
).fetchall()
for name, email in rows:
    print(f"{name} <{email}>")
conn.close()
```

Output:

```text
Aigerim Bekova <aigerim@example.com>
Elena Petrova <elena@example.com>
```

Step by step:

- `sqlite3.connect("shop.db")` opens the database file, creating it if needed.
- `conn.execute(sql, params)` runs one statement; `executemany` runs it once per item in a list.
- The `?` marks are **placeholders**. The values travel **separately**, as a tuple: `(city,)`. The comma matters: `(city)` is just `city` in brackets, not a tuple.
- `fetchall()` returns the rows as a list of tuples, which you can unpack in a `for` loop. `fetchone()` returns just the first row (or `None`).
- `INSERT OR IGNORE` is SQLite's version of PostgreSQL's `ON CONFLICT DO NOTHING`, so running the program twice doesn't fail on the unique emails.

## Transactions in code

`with conn:` wraps the block in a transaction: if everything succeeds, it commits; if an exception is raised, it rolls back. Here the second statement breaks the unique email rule, so the first is undone as well:

```python
import sqlite3

conn = sqlite3.connect("shop.db")
try:
    with conn:
        conn.execute("UPDATE customers SET city = ? WHERE email = ?",
                     ("Astana", "elena@example.com"))
        conn.execute("INSERT INTO customers (name, email) VALUES (?, ?)",
                     ("Copy", "tom@example.com"))
except sqlite3.IntegrityError as e:
    print("Rolled back:", e)

print(conn.execute("SELECT city FROM customers WHERE email = 'elena@example.com'").fetchone()[0])
conn.close()
```

```text
Rolled back: UNIQUE constraint failed: customers.email
Almaty
```

Elena's city is still Almaty: atomicity, exactly as in module 3, now with Python's `try`/`except` from the Python course.

## Parameters stop SQL injection

The same attack as in module 4, in real code:

```python
import sqlite3

conn = sqlite3.connect("shop.db")
attack = "' OR '1'='1"

unsafe = "SELECT name FROM customers WHERE email = '" + attack + "'"
print("Unsafe:", conn.execute(unsafe).fetchall())

safe = conn.execute("SELECT name FROM customers WHERE email = ?", (attack,)).fetchall()
print("Safe:  ", safe)
conn.close()
```

```text
Unsafe: [('Aigerim Bekova',), ('Tom Fischer',), ('Elena Petrova',)]
Safe:   []
```

The string-building version leaks every customer. The parameter version searches for the odd text as an email and finds nobody. This also applies to f-strings: `f"... WHERE email = '{email}'"` is exactly as dangerous.

> [!WARNING]
> Every value that comes from outside your program (forms, URLs, files, other systems) goes into SQL **only** through placeholders. No exceptions, even for "harmless" values like numbers.

## PostgreSQL from Python: psycopg

For PostgreSQL, the most widely used driver is **psycopg** (version 3). Install it with `pip install "psycopg[binary]"`. The pattern is the same as above; the placeholders are written `%s` instead of `?`:

```python
import os
import psycopg

# For example: postgresql://anna:secret@localhost:5432/bookshop
database_url = os.environ["DATABASE_URL"]

with psycopg.connect(database_url) as conn:
    rows = conn.execute(
        "SELECT title, price FROM books WHERE genre = %s ORDER BY price",
        ("Romance",),
    ).fetchall()
    for title, price in rows:
        print(f"{title}: {price}")
```

- `with psycopg.connect(...) as conn:` opens a connection; at the end of the block it **commits** if no error happened (or rolls back if one did) and closes the connection.
- The `%s` placeholder is used for every type of value: text, numbers and dates alike. Don't put quotes around it.
- Numbers from `numeric` columns arrive as Python `Decimal` values, which keep money exact (module 1).

## Keep secrets out of code

The connection string contains a password. Never write it into your source code, where it ends up in Git, screenshots and other people's laptops. Read it from an **environment variable**, as above with `os.environ["DATABASE_URL"]`, and set that variable outside the code:

```bash
export DATABASE_URL="postgresql://anna:secret@localhost:5432/bookshop"
python report.py
```

Hosting platforms (Render, Heroku, cloud providers) let you set environment variables in their dashboards. For local development, many projects keep them in a `.env` file that is listed in `.gitignore`.

## Try it

1. Run the three SQLite programs in order. Then open `shop.db` with the `sqlite3` command-line tool or a viewer such as DB Browser for SQLite, if you have one, and look at the table.
2. Write a program that asks for a city with `input()` and prints the customers there, using a placeholder.
3. Add an `orders` table to `shop.db` with a foreign key to customers. Write a function `place_order(conn, email, ordered_on)` that looks up the customer and inserts the order in one transaction, raising an error if the email doesn't exist.
4. If you installed PostgreSQL and psycopg: set `DATABASE_URL` for your bookshop and write a script that prints each genre with its number of books.
5. Find the bug: `conn.execute("SELECT * FROM books WHERE book_id = ?", (book_id))`.

## Summary

- Python's `sqlite3` (SQLite) and `psycopg` (PostgreSQL) send SQL from code; the patterns are the same.
- Always pass values with placeholders (`?` in sqlite3, `%s` in psycopg) and a tuple of values, never by building strings.
- `with conn:` (sqlite3) or `with psycopg.connect(...)` (psycopg) commits on success and rolls back on errors.
- Read connection details from environment variables; keep passwords out of code and Git.

## Key terms

- **Database driver:** A library that lets a program talk to a database, such as sqlite3 or psycopg.
- **SQLite:** A small relational database stored in a single file, built into Python.
- **Placeholder:** A marker in SQL text (`?` or `%s`) where a value is supplied separately.
- **Connection string:** The address, database name and credentials used to connect, often as a URL.
- **Environment variable:** A setting provided to a program from outside its code, such as DATABASE_URL.
