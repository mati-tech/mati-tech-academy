---
title: Normalisation and denormalisation
module: 1
position: 2
minutes: 30
objectives:
  - Apply normal forms up to BCNF
  - Recognise update anomalies
  - Denormalise deliberately for performance
skills: [database-schema-design]
sources:
  - title: "Wikipedia: Database normalization"
    url: https://en.wikipedia.org/wiki/Database_normalization
  - title: "PostgreSQL: materialized views"
    url: https://www.postgresql.org/docs/current/rules-materializedviews.html
---

## Why this matters

Schema design decisions last for years: they're expensive to change once data and code depend on them. A poorly normalised schema leads to contradictory data ("the customer has two different addresses"), while an over-normalised one can make common queries slow and complicated. Good designers normalise by default and denormalise **deliberately**, knowing the cost.

## Anomalies

Consider one wide table of orders that repeats customer and product details on every row:

| order_id | customer_email | customer_city | product_sku | product_name | price | qty |
|---|---|---|---|---|---|---|

Problems:

- **Update anomaly**: a customer moves city, and you must update every one of their order rows; miss one and the data contradicts itself.
- **Insertion anomaly**: you can't record a new product until someone orders it.
- **Deletion anomaly**: deleting a customer's only order deletes the fact that the customer exists.

## Normal forms in practice

- **1NF**: atomic values, no repeating groups (no "products: A, B, C" in one column).
- **2NF**: every non-key column depends on the **whole** key (in an `order_items(order_id, sku, …)` table, `product_name` depends only on `sku`, so it belongs in `products`).
- **3NF**: no non-key column depends on another non-key column (`customer_city` depends on the customer, not the order).
- **BCNF**: every determinant is a candidate key; it fixes rare cases 3NF misses.

The practical rule: **each fact stored once, in the table about the thing it describes**.

```sql
CREATE TABLE customers (id int PRIMARY KEY, email text UNIQUE NOT NULL, city text NOT NULL);
CREATE TABLE products  (sku text PRIMARY KEY, name text NOT NULL, price numeric(10,2) NOT NULL);
CREATE TABLE orders    (id int PRIMARY KEY, customer_id int NOT NULL REFERENCES customers, created_at date NOT NULL);
CREATE TABLE order_items (
    order_id   int REFERENCES orders,
    sku        text REFERENCES products,
    qty        int NOT NULL CHECK (qty > 0),
    unit_price numeric(10,2) NOT NULL,         -- price at the time of the order: a fact about the order, not a copy
    PRIMARY KEY (order_id, sku)
);
INSERT INTO customers VALUES (1, 'anna@example.com', 'Kazan'), (2, 'oleg@example.com', 'Moscow');
INSERT INTO products VALUES ('KB-1', 'Keyboard', 3500), ('MS-2', 'Mouse', 1200);
INSERT INTO orders VALUES (10, 1, '2026-12-01'), (11, 1, '2026-12-15'), (12, 2, '2026-12-16');
INSERT INTO order_items VALUES (10, 'KB-1', 1, 3300), (10, 'MS-2', 2, 1200), (11, 'MS-2', 1, 1200), (12, 'KB-1', 1, 3500);

UPDATE customers SET city = 'Moscow' WHERE id = 1;         -- one row changes, every order "moves" with it
SELECT o.id, c.email, c.city, sum(i.qty * i.unit_price) AS order_total
FROM orders o JOIN customers c ON c.id = o.customer_id JOIN order_items i ON i.order_id = o.id
GROUP BY o.id, c.email, c.city ORDER BY o.id;
```

```text
 id |      email       |  city  | order_total 
----+------------------+--------+-------------
 10 | anna@example.com | Moscow |     5700.00
 11 | anna@example.com | Moscow |     1200.00
 12 | oleg@example.com | Moscow |     3500.00
(3 rows)
```

Note `unit_price` in `order_items`: it looks like a duplicate of `products.price`, but it isn't. It's the historical price the customer actually paid, a different fact. Distinguishing **current** from **historical** values is a common design subtlety.

## Deliberate denormalisation

Sometimes you trade redundancy for read speed:

- **Precomputed aggregates**: store `orders.total` or a daily sales table instead of summing items on every read.
- **Materialised views**: a stored query result you refresh (`REFRESH MATERIALIZED VIEW CONCURRENTLY`).
- **Copies for reporting**: a star schema in a data warehouse.
- **Caching columns**: `posts.comment_count` updated by triggers or application code.

Every denormalisation needs a **single source of truth** and a defined way to keep the copy consistent (trigger, transaction, scheduled refresh), plus acceptance that it can be briefly stale.

```sql
CREATE MATERIALIZED VIEW customer_spend AS
SELECT c.id, c.email, count(DISTINCT o.id) AS orders, sum(i.qty * i.unit_price) AS spent
FROM customers c JOIN orders o ON o.customer_id = c.id JOIN order_items i ON i.order_id = o.id
GROUP BY c.id, c.email;
CREATE UNIQUE INDEX ON customer_spend (id);
SELECT * FROM customer_spend ORDER BY spent DESC;
```

```text
 id |      email       | orders |  spent  
----+------------------+--------+---------
  1 | anna@example.com |      2 | 6900.00
  2 | oleg@example.com |      1 | 3500.00
(2 rows)
```

## Common mistakes

- **Storing lists in a column** (comma-separated IDs).
- **Copying data "for convenience"** with no plan to keep it in sync.
- **Over-normalising lookup values** that never change into many tiny joins.
- **Losing history** by overwriting values that orders or invoices depend on.
- **Denormalising before measuring** a real performance problem.

## Try it

A `employees` table has columns `id, name, department_name, department_manager, salary`. What's wrong and how would you fix it?

Possible answer: `department_manager` depends on the department, not the employee (a 3NF violation), so changing a manager means updating every employee in that department. Create `departments(id, name, manager_id)` and give `employees` a `department_id` foreign key.

## Summary

- Normalisation removes update, insertion and deletion anomalies: store each fact once, in the table it describes.
- Distinguish current values from historical facts such as the price paid.
- Denormalise deliberately (aggregates, materialised views, reporting copies) with a single source of truth and a sync mechanism.

## Key terms

- **Normal form:** A rule for removing redundancy (1NF, 2NF, 3NF, BCNF).
- **Update anomaly:** Inconsistency from updating duplicated data.
- **Functional dependency:** One column's value determining another's.
- **Denormalisation:** Deliberately adding redundancy for performance.
- **Materialised view:** A stored, refreshable query result.
