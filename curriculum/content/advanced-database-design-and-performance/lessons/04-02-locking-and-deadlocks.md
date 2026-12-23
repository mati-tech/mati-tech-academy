---
title: Locking and deadlocks
module: 4
position: 2
minutes: 30
objectives:
  - Explain row and table locks
  - Use SELECT FOR UPDATE and SKIP LOCKED
  - Prevent and diagnose deadlocks
skills: [database-concurrency-scaling]
sources:
  - title: "PostgreSQL: explicit locking"
    url: https://www.postgresql.org/docs/current/explicit-locking.html
  - title: "PostgreSQL: SELECT FOR UPDATE / SKIP LOCKED"
    url: https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE
---

## Why this matters

Locks keep concurrent changes correct, but they also make transactions wait. A migration that takes an exclusive lock on a busy table can freeze a whole site; two transactions locking rows in opposite orders deadlock. Understanding locks lets you write concurrent code that's both safe and fast.

## Row locks

PostgreSQL readers don't block writers and writers don't block readers (thanks to MVCC, lesson 4.3). Writers **do** block other writers on the **same rows**: `UPDATE` and `DELETE` lock the rows they change until the transaction ends. Explicit row locks:

- `SELECT … FOR UPDATE`: lock rows you're about to change (pessimistic locking).
- `FOR NO KEY UPDATE`, `FOR SHARE`, `FOR KEY SHARE`: weaker variants.
- `NOWAIT`: fail immediately instead of waiting.
- `SKIP LOCKED`: skip rows other transactions have locked; ideal for **job queues**.

## Table locks

Most statements take light table locks that don't conflict with normal reads and writes. Some DDL takes an **ACCESS EXCLUSIVE** lock that blocks everything, including reads: `ALTER TABLE … ADD COLUMN … DEFAULT volatile()`, some type changes, `DROP`, `TRUNCATE`, `VACUUM FULL`. Worse, a waiting DDL statement blocks everyone queued behind it. Protect migrations with `SET lock_timeout = '3s'` and retry, use `CREATE INDEX CONCURRENTLY`, and add constraints as `NOT VALID` then `VALIDATE CONSTRAINT` separately.

```sql
CREATE EXTENSION dblink;
SELECT dblink_connect('b', 'host=localhost port=' || current_setting('port') || ' dbname=' || current_database() || ' user=' || current_user);
CREATE TABLE seats (id int PRIMARY KEY, booked_by text);
INSERT INTO seats SELECT g, NULL FROM generate_series(1, 5) g;

-- A locks seat 3; B, with a short lock_timeout, can't take it, but can read it
BEGIN;
SELECT id FROM seats WHERE id = 3 FOR UPDATE;
SELECT * FROM dblink('b', 'SELECT id, coalesce(booked_by, ''free'') FROM seats WHERE id = 3') AS t(id int, state text);
SELECT dblink_exec('b', 'SET lock_timeout = ''500ms''; UPDATE seats SET booked_by = ''oleg'' WHERE id = 3', false);  -- false: report B's error without aborting A
UPDATE seats SET booked_by = 'anna' WHERE id = 3;
COMMIT;

-- Job queue: two workers each take the next free jobs without blocking each other
CREATE TABLE jobs (id int PRIMARY KEY, status text NOT NULL DEFAULT 'queued');
INSERT INTO jobs SELECT g FROM generate_series(1, 6) g;
BEGIN;
SELECT id AS worker_a_took FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 2 FOR UPDATE SKIP LOCKED;
SELECT * FROM dblink('b', 'SELECT id FROM jobs WHERE status = ''queued'' ORDER BY id LIMIT 2 FOR UPDATE SKIP LOCKED') AS t(worker_b_took int);
COMMIT;
```

```text
 dblink_connect 
----------------
 OK
(1 row)

 id 
----
  3
(1 row)

 id | state 
----+-------
  3 | free
(1 row)

NOTICE:  canceling statement due to lock timeout
 dblink_exec 
-------------
 ERROR
(1 row)

 worker_a_took 
---------------
             1
             2
(2 rows)

 worker_b_took 
---------------
             3
             4
(2 rows)
```

B could still **read** seat 3 while A held the lock, but its update gave up after 500 ms instead of waiting forever. In the queue, worker B skipped the rows worker A had locked and took the next ones (in a real worker, B's query would run inside its own transaction and keep its locks until it marks the jobs done).

## Deadlocks

A **deadlock** happens when transactions wait for each other in a cycle: A holds row 1 and wants row 2; B holds row 2 and wants row 1. PostgreSQL checks for cycles after `deadlock_timeout` (1 second by default) and aborts one transaction:

```sql
SELECT dblink_connect('b', 'host=localhost port=' || current_setting('port') || ' dbname=' || current_database() || ' user=' || current_user);
CREATE TABLE stock (sku text PRIMARY KEY, qty int);
INSERT INTO stock VALUES ('KB-1', 10), ('MS-2', 10);
BEGIN;
UPDATE stock SET qty = qty - 1 WHERE sku = 'KB-1';                          -- A locks KB-1
SELECT dblink_exec('b', 'BEGIN');
SELECT dblink_exec('b', $q$UPDATE stock SET qty = qty - 1 WHERE sku = 'MS-2'$q$);       -- B locks MS-2
SELECT dblink_send_query('b', $q$UPDATE stock SET qty = qty - 1 WHERE sku = 'KB-1'$q$);  -- B now waits for A
\set ON_ERROR_STOP 0
UPDATE stock SET qty = qty - 1 WHERE sku = 'MS-2';                          -- A waits for B: a cycle
SELECT * FROM dblink_get_result('b', false) AS t(result text);
\set ON_ERROR_STOP 1
COMMIT;
SELECT * FROM stock ORDER BY sku;
```

```text
 dblink_connect 
----------------
 OK
(1 row)

 dblink_exec 
-------------
 BEGIN
(1 row)

 dblink_exec 
-------------
 UPDATE 1
(1 row)

 dblink_send_query 
-------------------
                 1
(1 row)

NOTICE:  deadlock detected
DETAIL:  Process 22226 waits for ShareLock on transaction 907; blocked by process 22225.
Process 22225 waits for ShareLock on transaction 908; blocked by process 22226.
HINT:  See server log for query details.
 result 
--------
(0 rows)

 sku  | qty 
------+-----
 KB-1 |   9
 MS-2 |   9
(2 rows)
```

PostgreSQL detected the cycle, chose B as the victim (its result is the deadlock error) and rolled it back; A's transaction then completed, so each item lost exactly one unit. Prevention:

- **Lock in a consistent order**: always update rows sorted by key (`ORDER BY sku` before `FOR UPDATE`, or sort items in the application).
- **Keep transactions short** and touch as few rows as needed.
- **Retry** transactions that fail with a deadlock error (SQLSTATE 40P01).

## Diagnosing

- `pg_stat_activity` shows sessions, their state (`idle in transaction` is suspicious) and `wait_event`.
- `pg_locks` joined with `pg_blocking_pids(pid)` shows who blocks whom.
- `log_lock_waits = on` logs waits longer than `deadlock_timeout`.

## Common mistakes

- **Migrations without `lock_timeout`** on busy tables.
- **Locking rows in different orders** in different code paths.
- **Sessions left `idle in transaction`**, holding locks.
- **Job queues with plain `FOR UPDATE`**, where workers queue up behind each other instead of using SKIP LOCKED.
- **No retry logic** for deadlocks and serialization failures.

## Try it

An order service updates stock for every item in a basket. Occasionally it deadlocks. What's the most likely cause and fix?

Possible answer: two baskets containing the same products update them in different orders (KB-1 then MS-2 vs MS-2 then KB-1). Sort the items by product ID before updating (or lock them all at once with `SELECT … WHERE sku = ANY($1) ORDER BY sku FOR UPDATE`), keep the transaction short, and retry on deadlock errors.

## Summary

- Writers block writers on the same rows; readers aren't blocked. Use FOR UPDATE for pessimistic locking, NOWAIT or lock_timeout to avoid long waits, and SKIP LOCKED for queues.
- Some DDL takes exclusive table locks: use lock_timeout, CONCURRENTLY and NOT VALID constraints in migrations.
- Prevent deadlocks with consistent lock order and short transactions, retry when they occur, and diagnose with pg_stat_activity and pg_locks.

## Key terms

- **Row lock:** A lock on individual rows held until the transaction ends.
- **ACCESS EXCLUSIVE lock:** A table lock that blocks all access.
- **SKIP LOCKED:** Skips rows locked by other transactions.
- **Deadlock:** A cycle of transactions waiting on each other.
- **lock_timeout:** Maximum time to wait for a lock.
