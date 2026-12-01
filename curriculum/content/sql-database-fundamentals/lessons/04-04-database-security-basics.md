---
title: Database security basics
module: 4
position: 4
minutes: 30
objectives:
  - Create roles and grant only the privileges each user or application needs
  - Use views to hide sensitive columns
  - Explain SQL injection and prevent it with parameterized queries
  - List basic practices for protecting a database server and its backups
skills: [database-performance-security]
sources:
  - title: "PostgreSQL documentation: Database Roles"
    url: https://www.postgresql.org/docs/current/user-manag.html
  - title: "PostgreSQL documentation: Privileges"
    url: https://www.postgresql.org/docs/current/ddl-priv.html
  - title: "OWASP: SQL Injection Prevention Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
  - title: "psycopg 3 documentation: Passing parameters to SQL queries"
    url: https://www.psycopg.org/psycopg3/docs/basic/params.html
---

## Why this matters

A database often holds an organisation's most valuable and most sensitive data: customers' names, emails, addresses, payments. Data breaches regularly start with a database account that had too much power, or with an application that let an attacker type SQL into a login form. The basics in this lesson prevent a large share of those problems.

## Roles and the principle of least privilege

In PostgreSQL, users and groups are both **roles**. A role with `LOGIN` can connect. So far you've probably connected as a powerful role (`postgres` or your own superuser), which can do anything, including `DROP DATABASE`. Real systems follow the **principle of least privilege**: every person and every program gets **only** the permissions it needs.

Suppose an analyst needs to read the catalogue for reports, and nothing else:

```sql
CREATE ROLE reporter LOGIN PASSWORD 'choose-a-strong-password';
GRANT SELECT ON books, authors TO reporter;
```

A new role can do almost nothing until you `GRANT` privileges. The common table privileges are `SELECT`, `INSERT`, `UPDATE` and `DELETE`.

You can test a role without logging out: a superuser can switch with `SET ROLE` and switch back with `RESET ROLE`:

```sql
SET ROLE reporter;
SELECT title, price FROM books ORDER BY price DESC LIMIT 2;
SELECT name, email FROM customers;
```

```text
         title          | price
------------------------+-------
 War and Peace          | 15.00
 The Brothers Karamazov | 14.00

ERROR:  permission denied for table customers
```

And the reporter can't change anything either:

```sql
SET ROLE reporter;
UPDATE books SET price = 1;
```

```text
ERROR:  permission denied for table books
```

Take privileges away with `REVOKE`:

```sql
REVOKE SELECT ON authors FROM reporter;
```

In psql, `\du` lists roles and `\dp books` shows who has which privileges on a table (`r` means SELECT, `a` INSERT, `w` UPDATE, `d` DELETE).

A typical setup:

| Role | Privileges |
| --- | --- |
| The owner (used for migrations and admin work) | Owns the tables; can change their structure |
| The application (`shop_app`) | `SELECT`, `INSERT`, `UPDATE` on the tables it uses; `DELETE` only where the app really deletes; never ownership or `DROP` |
| Reporting (`reporter`) | `SELECT` only, and only on what reports need |

## Views to hide columns

The analyst should count customers per city, but not see their names and emails. Grant access to a **view** that leaves those columns out, not to the table:

```sql
CREATE VIEW customer_cities AS
SELECT customer_id, city FROM customers;

GRANT SELECT ON customer_cities TO reporter;

SET ROLE reporter;
SELECT city, count(*) FROM customer_cities
GROUP BY city ORDER BY count(*) DESC, city LIMIT 3;
```

```text
  city  | count
--------+-------
 Almaty |     2
 Amman  |     1
 Berlin |     1
```

The reporter can read the view, while `SELECT * FROM customers` is still denied. (PostgreSQL can also grant privileges on individual columns, and row-level security can limit which rows a role sees; both are beyond this course.)

## SQL injection

An application builds SQL queries from what users type. Imagine a "find my account" form, with code that glues the input into the SQL text:

```python
# DANGEROUS: never build SQL by joining strings
email = input("Your email: ")
query = "SELECT name, email FROM customers WHERE email = '" + email + "'"
```

A normal user types `tom@example.com`. An attacker types:

```text
' OR '1'='1
```

and the program sends this SQL to the database:

```sql
SELECT name, email FROM customers WHERE email = '' OR '1'='1';
```

`'1'='1'` is always true, so the query returns **every customer's** name and email. With other inputs, attackers can read other tables, log in without a password or delete data. This is **SQL injection**, for decades one of the most common and damaging web vulnerabilities.

### The fix: parameters

Never put user input into the SQL text. Send the query with **placeholders**, and the values **separately**. The database then treats the value only as data, never as SQL. In Python with psycopg (the most common PostgreSQL driver), placeholders are written `%s`:

```python
import psycopg

email = input("Your email: ")
with psycopg.connect("dbname=bookshop") as conn:
    rows = conn.execute(
        "SELECT name, email FROM customers WHERE email = %s",
        (email,),
    ).fetchall()
print(rows)
```

You can see the same idea in plain SQL with a prepared statement, where `$1` is the placeholder:

```sql
PREPARE find_customer(text) AS
  SELECT name, email FROM customers WHERE email = $1;

EXECUTE find_customer('tom@example.com');
EXECUTE find_customer(''' OR ''1''=''1');
```

The first `EXECUTE` finds Tom. The second searches for a customer whose email is literally the text `' OR '1'='1` (inside SQL text, `''` writes one quote character), and finds nobody:

```text
 name | email
------+-------
(0 rows)
```

> [!WARNING]
> Parameters replace **values**, not table or column names. If users must choose a column (for example, to sort by), compare their choice against a fixed list of allowed names in your code. And remember least privilege: if the application's role can't `DROP` or read the `payments` table, even a successful injection does less damage.

## Protecting the server and the data

- **Strong, unique passwords** for every role, stored in a password manager or a secrets store, never in code or Git (a `.gitignore` file keeps them out of Git).
- **Don't expose the database to the internet.** Only the application servers should reach port 5432; use a firewall (in `postgresql.conf`, `listen_addresses`, and `pg_hba.conf` control who may connect from where).
- **Encrypt connections** with TLS when the database is on another machine; cloud providers usually require it.
- **Back up regularly, and test restores**, as in the Linux course. `pg_dump bookshop > bookshop.sql` makes a logical backup of one database; `psql -d newdb -f bookshop.sql` restores it.
- **Protect backups** as carefully as the database itself: they contain the same data.
- **Keep PostgreSQL updated** with security releases.
- **Collect only the data you need**, and know your legal duties for personal data, such as the GDPR in the EU or your country's data protection law.

## Try it

1. Create a role `shop_app` with `LOGIN` that can read all bookshop tables, insert and update orders and order items, and update book stock, but not delete anything. Test it with `SET ROLE`: one allowed action and one forbidden one.
2. Check its privileges with `\dp`.
3. Create a view `public_books` with title, author name and price only (no stock), grant `reporter` access, and test it.
4. A login form builds `"SELECT * FROM users WHERE name = '" + name + "' AND password = '" + pw + "'"`. What could an attacker type as the name to log in as `admin` without the password? How would you fix the code?
5. Drop the roles afterwards: `REVOKE` their privileges (or `DROP OWNED BY shop_app;`), then `DROP ROLE shop_app;`.

## Summary

- Roles are users and groups; grant each one only what it needs (least privilege) with `GRANT` and `REVOKE`.
- Views can expose some columns while the table stays protected.
- SQL injection happens when user input becomes part of the SQL text; prevent it with parameterized queries.
- Protect the server: strong secrets, no public exposure, TLS, updates, and tested, protected backups.

## Key terms

- **Role:** A PostgreSQL user or group that can own objects and hold privileges.
- **Privilege:** A permission such as SELECT, INSERT, UPDATE or DELETE on a database object.
- **Least privilege:** Giving each user or program only the access it needs.
- **SQL injection:** An attack that smuggles SQL into a query through user input.
- **Parameterized query:** A query that sends values separately from the SQL text, using placeholders.
