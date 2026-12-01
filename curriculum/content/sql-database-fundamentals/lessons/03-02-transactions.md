---
title: Transactions
module: 3
position: 2
minutes: 30
objectives:
  - Group changes into a transaction with BEGIN, COMMIT and ROLLBACK
  - Explain atomicity and what happens when a step inside a transaction fails
  - Describe the ACID properties
  - Explain what other users see while a transaction is in progress
skills: [sql-data-changes]
sources:
  - title: "PostgreSQL documentation: Transactions (tutorial)"
    url: https://www.postgresql.org/docs/current/tutorial-transactions.html
  - title: "PostgreSQL documentation: Transaction Isolation"
    url: https://www.postgresql.org/docs/current/transaction-iso.html
  - title: "Wikipedia: ACID"
    url: https://en.wikipedia.org/wiki/ACID
---

## Why this matters

Placing an order in the bookshop takes three changes: create the order, add its items, and reduce the stock. What if the power fails after the second step? You'd have an order for books that were never taken out of stock. Or a bank transfer that takes money from one account and crashes before adding it to the other. A **transaction** makes several changes behave as **one**: either all of them happen, or none do.

## BEGIN, COMMIT, ROLLBACK

```text
BEGIN;
  ... changes ...
COMMIT;      -- make them all permanent
```

or

```text
BEGIN;
  ... changes ...
ROLLBACK;    -- undo them all
```

Until you `COMMIT`, your changes are provisional: you can see them, but nobody else can, and `ROLLBACK` throws them away. Outside `BEGIN ... COMMIT`, psql runs each statement as its own little transaction that commits immediately (**autocommit**).

## Placing an order, all or nothing

Kwame orders two copies of War and Peace (there are 3 in stock):

```sql
BEGIN;
INSERT INTO orders (customer_id, ordered_on, status)
VALUES (6, '2026-07-01', 'new') RETURNING order_id;
INSERT INTO order_items (order_id, book_id, quantity, unit_price)
VALUES (9, 3, 2, 15.00);
UPDATE books SET stock = stock - 2 WHERE book_id = 3;
COMMIT;
```

The three changes are now permanent together. (The new order got ID 9; an app would use the value from `RETURNING` instead of typing it.)

### When a step fails

Now reset the bookshop (`\i bookshop.sql`) and try an order for **4** copies, one more than in stock:

```sql
BEGIN;
INSERT INTO orders (customer_id, ordered_on, status)
VALUES (6, '2026-07-01', 'new') RETURNING order_id;
INSERT INTO order_items (order_id, book_id, quantity, unit_price)
VALUES (9, 3, 4, 15.00);
UPDATE books SET stock = stock - 4 WHERE book_id = 3;
SELECT count(*) FROM orders;
COMMIT;
```

```text
INSERT 0 1
INSERT 0 1
ERROR:  new row for relation "books" violates check constraint "books_stock_check"
ERROR:  current transaction is aborted, commands ignored until end of transaction block
ROLLBACK
```

Three things to notice:

1. The `UPDATE` breaks the stock rule, so it fails.
2. After an error, PostgreSQL **refuses every further statement** in the transaction ("current transaction is aborted") until it ends.
3. Even though we typed `COMMIT`, psql answers `ROLLBACK`: a failed transaction can only be rolled back.

Check: the order and its item are **gone** too, although their inserts had succeeded.

```sql
SELECT count(*) AS orders FROM orders;
SELECT * FROM order_items WHERE order_id = 9;
```

```text
 orders
--------
      8
```

and no item rows. That's **atomicity**: the order was never half-placed.

## ROLLBACK as a safety net

Transactions are also your undo button while working by hand. Do a risky change, look at the result, and only then decide:

```sql
BEGIN;
DELETE FROM order_items;
SELECT count(*) FROM order_items;
ROLLBACK;
SELECT count(*) FROM order_items;
```

Inside the transaction the count is 0; after `ROLLBACK` it's 12 again. Combine this with the routine from the last lesson: `BEGIN`, run the change, check the row count and the data, then `COMMIT` or `ROLLBACK`.

> [!WARNING]
> Don't leave a transaction open while you go for lunch. Open transactions hold locks that can block other users' changes. Finish with COMMIT or ROLLBACK promptly. If psql's prompt shows `bookshop=*#`, you're inside an open transaction (and `bookshop=!#` means it has failed and needs a ROLLBACK).

## ACID

Database transactions promise four properties, known as **ACID**:

| Property | Meaning | In the bookshop |
| --- | --- | --- |
| **Atomicity** | All of the transaction happens, or none of it | No order without its stock update |
| **Consistency** | Each transaction takes the database from one valid state to another; constraints hold | Stock never goes below 0 |
| **Isolation** | Transactions running at the same time don't see each other's unfinished work | A customer browsing doesn't see a half-placed order |
| **Durability** | Once committed, changes survive crashes and power cuts | A confirmed order isn't lost if the server restarts |

## What other users see

Open two psql windows connected to the bookshop, and try this:

| Window A | Window B |
| --- | --- |
| `BEGIN;` | |
| `UPDATE books SET price = 1 WHERE book_id = 1;` | |
| | `SELECT price FROM books WHERE book_id = 1;` shows **9.99** |
| `COMMIT;` | |
| | The same `SELECT` now shows **1.00** |

Window B never sees A's uncommitted change. PostgreSQL's default **isolation level**, called **Read Committed**, means each statement sees only data committed before it began. If B tries to **update** the same row while A's transaction is open, B waits until A commits or rolls back: that's a **lock** preventing two people from overwriting each other.

Stricter levels (`REPEATABLE READ`, `SERIALIZABLE`) exist for cases where a whole transaction must see one consistent snapshot; you'll meet them in advanced courses. Reset the price afterwards with `\i bookshop.sql`.

## Try it

Reset the bookshop first.

1. In a transaction, add a new customer and an order for them with one item, reduce the stock, and commit. Check all four tables.
2. Start a transaction, set every book's price to 1, look at the books, then roll back. Check the prices.
3. Start a transaction and insert an order for a customer who doesn't exist. What happens to the statements you type next? How do you get out?
4. With two psql windows, show that an uncommitted insert in one is invisible in the other.
5. In your own words: why must "take money from account A" and "add money to account B" be in one transaction?

## Summary

- `BEGIN` ... `COMMIT` makes several changes permanent together; `ROLLBACK` undoes them all.
- If any statement fails, the transaction is aborted: further statements are ignored and it can only be rolled back.
- ACID: atomicity, consistency, isolation, durability.
- Other sessions don't see uncommitted changes (Read Committed); updates to the same row wait for each other.
- Keep transactions short, and use them as a safety net for manual changes.

## Key terms

- **Transaction:** A group of statements that succeeds or fails as one unit.
- **COMMIT:** Makes a transaction's changes permanent and visible to others.
- **ROLLBACK:** Undoes all changes made in the current transaction.
- **Atomicity:** The all-or-nothing property of a transaction.
- **Isolation level:** How much transactions running at the same time can see of each other's work.
- **Lock:** A mechanism that stops two transactions from changing the same data at the same time.
