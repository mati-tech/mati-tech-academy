---
title: Transactions and isolation levels
module: 4
position: 1
minutes: 30
objectives:
  - Explain ACID
  - Compare isolation levels and their anomalies
  - Choose an isolation level
skills: [database-concurrency-scaling]
sources:
  - title: "PostgreSQL: transaction isolation"
    url: https://www.postgresql.org/docs/current/transaction-iso.html
  - title: "PostgreSQL: dblink"
    url: https://www.postgresql.org/docs/current/dblink.html
---

## Why this matters

Real databases serve many users at once. Two people booking the last seat, two services adjusting the same balance, a report reading while orders are written: without the right transaction design, you get lost updates, double bookings and reports that don't add up. These bugs rarely appear in testing and are painful in production.

## ACID

- **Atomicity**: all statements in a transaction take effect, or none do (`ROLLBACK` undoes everything).
- **Consistency**: constraints hold before and after each transaction.
- **Isolation**: concurrent transactions don't see each other's uncommitted work, to a degree set by the isolation level.
- **Durability**: once committed, data survives crashes (thanks to the WAL).

## Isolation levels and anomalies

| Level (PostgreSQL) | Dirty read | Non-repeatable read | Phantom | Serialization anomalies (e.g. write skew) |
|---|---|---|---|---|
| Read committed (default) | No | Possible | Possible | Possible |
| Repeatable read | No | No | No (in PostgreSQL) | Possible |
| Serializable | No | No | No | No (transactions may fail and must be retried) |

PostgreSQL never allows dirty reads; "read uncommitted" behaves like read committed.

To show two concurrent sessions in one script, the examples use the **dblink** extension to open a second connection, named `b`. In practice you'd open two psql windows.

```sql
CREATE EXTENSION dblink;
CREATE TABLE accounts (id int PRIMARY KEY, owner text, balance numeric NOT NULL CHECK (balance >= 0));
INSERT INTO accounts VALUES (1, 'anna', 1000), (2, 'oleg', 1000);
SELECT dblink_connect('b', 'host=localhost port=' || current_setting('port') || ' dbname=' || current_database() || ' user=' || current_user);

-- Read committed: session A sees B's committed change in the middle of its transaction
BEGIN;
SELECT balance AS a_first_read FROM accounts WHERE id = 1;
SELECT dblink_exec('b', 'UPDATE accounts SET balance = balance - 300 WHERE id = 1');      -- B commits immediately
SELECT balance AS a_second_read FROM accounts WHERE id = 1;
COMMIT;

-- Repeatable read: A keeps one snapshot for the whole transaction
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT balance AS a_first_read FROM accounts WHERE id = 1;
SELECT dblink_exec('b', 'UPDATE accounts SET balance = balance - 100 WHERE id = 1');
SELECT balance AS a_second_read FROM accounts WHERE id = 1;
COMMIT;
SELECT balance AS after_commit FROM accounts WHERE id = 1;
```

```text
 dblink_connect 
----------------
 OK
(1 row)

 a_first_read 
--------------
         1000
(1 row)

 dblink_exec 
-------------
 UPDATE 1
(1 row)

 a_second_read 
---------------
           700
(1 row)

 a_first_read 
--------------
          700
(1 row)

 dblink_exec 
-------------
 UPDATE 1
(1 row)

 a_second_read 
---------------
           700
(1 row)

 after_commit 
--------------
          600
(1 row)
```

## Lost updates

A classic bug: read a value, compute in the application, write it back. Two concurrent requests both read 600, both write 600 − 100 = 500, and one withdrawal is lost. Fixes:

- **Atomic updates**: `UPDATE accounts SET balance = balance - 100 WHERE id = 1` (the database does the read-modify-write safely).
- **Row locks**: `SELECT … FOR UPDATE` before computing (lesson 4.2).
- **Optimistic concurrency**: a `version` column; `UPDATE … SET …, version = version + 1 WHERE id = 1 AND version = 7`, retrying if zero rows changed.
- **Repeatable read or serializable**: PostgreSQL detects the conflict and aborts one transaction with a serialization error.

## Write skew and serializable

Rule: at least one doctor must stay on call. Alice and Bob are both on call; each checks "is someone else on call?", sees yes, and goes off call. Under repeatable read both succeed, breaking the rule. **Serializable** detects that the result couldn't have happened in any serial order and aborts one:

```sql
CREATE TABLE on_call (doctor text PRIMARY KEY, on_duty boolean NOT NULL);
INSERT INTO on_call VALUES ('alice', true), ('bob', true);
SELECT dblink_connect('b', 'host=localhost port=' || current_setting('port') || ' dbname=' || current_database() || ' user=' || current_user);

BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT count(*) AS others_on_duty FROM on_call WHERE on_duty AND doctor <> 'alice';
SELECT dblink_exec('b', 'BEGIN ISOLATION LEVEL SERIALIZABLE');
SELECT * FROM dblink('b', $q$SELECT count(*) FROM on_call WHERE on_duty AND doctor <> 'bob'$q$) AS t(bob_sees_others bigint);
UPDATE on_call SET on_duty = false WHERE doctor = 'alice';
SELECT dblink_exec('b', $q$UPDATE on_call SET on_duty = false WHERE doctor = 'bob'$q$);
COMMIT;
\set ON_ERROR_STOP 0
SELECT dblink_exec('b', 'COMMIT');
\set ON_ERROR_STOP 1
SELECT * FROM on_call ORDER BY doctor;
```

```text
 dblink_connect 
----------------
 OK
(1 row)

 others_on_duty 
----------------
              1
(1 row)

 dblink_exec 
-------------
 BEGIN
(1 row)

 bob_sees_others 
-----------------
               1
(1 row)

 dblink_exec 
-------------
 UPDATE 1
(1 row)

ERROR:  could not serialize access due to read/write dependencies among transactions
DETAIL:  Reason code: Canceled on identification as a pivot, during commit attempt.
HINT:  The transaction might succeed if retried.
CONTEXT:  while executing command on dblink connection named "b"
 doctor | on_duty 
--------+---------
 alice  | f
 bob    | t
(2 rows)
```

Alice's transaction committed; Bob's was aborted with a serialization failure, so one doctor stays on call. Applications using serializable must **retry** aborted transactions (SQLSTATE 40001).

## Choosing

- **Read committed** with atomic updates, constraints and explicit locks covers most OLTP work.
- **Repeatable read** for consistent reports and multi-statement reads.
- **Serializable** for complex invariants across rows, with retry logic.
- Keep transactions **short**: never wait for user input or external API calls inside one.

## Common mistakes

- **Read-modify-write in application code** without locks or versions.
- **Long transactions** holding locks and snapshots.
- **Using serializable without retries.**
- **Assuming the default level prevents all anomalies.**
- **Autocommit surprises**: forgetting that each statement is its own transaction unless you BEGIN.

## Try it

Two API calls can add stock to the same product concurrently with code that reads `stock`, adds the delivered quantity and writes it back. Show a safe version.

Possible answer: do it atomically in the database: `UPDATE products SET stock = stock + $qty WHERE id = $id RETURNING stock;` If the logic is more complex, `SELECT stock FROM products WHERE id = $id FOR UPDATE` inside a transaction, compute, then `UPDATE`, or use a version column with a retry.

## Summary

- Transactions are atomic, consistent, isolated and durable; isolation levels trade anomalies for concurrency.
- Read committed sees other commits mid-transaction; repeatable read uses one snapshot; serializable prevents anomalies such as write skew by aborting transactions that must be retried.
- Avoid lost updates with atomic updates, locks or optimistic versions, and keep transactions short.

## Key terms

- **ACID:** Atomicity, consistency, isolation, durability.
- **Isolation level:** How much concurrent transactions can see of each other.
- **Lost update:** One concurrent update overwriting another.
- **Write skew:** Two transactions each break an invariant that depends on the other's rows.
- **Serialization failure:** An abort raised to preserve serializability.
- **Optimistic concurrency:** Detecting conflicts with version checks instead of locks.
