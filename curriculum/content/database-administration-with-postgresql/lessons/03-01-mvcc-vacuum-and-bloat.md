---
title: MVCC, vacuum and bloat
module: 3
position: 1
minutes: 40
objectives:
  - Explain MVCC and dead tuples
  - Tune autovacuum
  - Prevent transaction ID wraparound
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: Routine vacuuming"
    url: https://www.postgresql.org/docs/16/routine-vacuuming.html
  - title: "PostgreSQL 16 documentation: Concurrency control (MVCC)"
    url: https://www.postgresql.org/docs/16/mvcc-intro.html
  - title: "Sentry (2015): Transaction ID wraparound in Postgres"
    url: https://blog.sentry.io/transaction-id-wraparound-in-postgres/
---

## Why this matters

PostgreSQL lets readers and writers work at the same time without blocking each other by keeping multiple versions of rows (**MVCC**). The price is that updates and deletes leave old row versions behind; **VACUUM** cleans them up. When vacuuming falls behind, tables and indexes **bloat** (wasting disk and slowing queries), and in the worst case the database approaches **transaction ID wraparound** and stops accepting writes to protect data, as Sentry and other companies have experienced in production outages. Understanding vacuum is one of the most PostgreSQL-specific DBA skills.

## MVCC in brief

- Every row version (tuple) records the transaction that created it (`xmin`) and the one that deleted or replaced it (`xmax`).
- An `UPDATE` writes a **new version** and marks the old one dead; a `DELETE` just marks it.
- Each transaction sees the versions visible to its snapshot; old versions can be removed only when no transaction might still need them.

```sql
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE TABLE accounts (id int PRIMARY KEY, balance numeric, note text) WITH (autovacuum_enabled = false);
INSERT INTO accounts SELECT g, 1000, repeat('x', 80) FROM generate_series(1, 100000) g;
SELECT xmin, xmax, id, balance FROM accounts WHERE id = 1;
UPDATE accounts SET balance = balance + 1 WHERE id = 1;
SELECT xmin, xmax, id, balance FROM accounts WHERE id = 1;     -- a new version with a new xmin
```

```text
 xmin | xmax | id | balance 
------+------+----+---------
 1137 |    0 |  1 |    1000
(1 row)

 xmin | xmax | id | balance 
------+------+----+---------
 1138 |    0 |  1 |    1001
(1 row)
```

Now simulate a busy day: update every row three times, check dead tuples and size, then vacuum:

```sql
UPDATE accounts SET balance = balance + 1;
UPDATE accounts SET balance = balance + 1;
UPDATE accounts SET balance = balance + 1;
SELECT pg_size_pretty(pg_relation_size('accounts')) AS table_size,
       (pgstattuple('accounts')).dead_tuple_count AS dead_tuples,
       round((pgstattuple('accounts')).dead_tuple_percent) AS dead_pct;
VACUUM accounts;
SELECT pg_size_pretty(pg_relation_size('accounts')) AS size_after_vacuum,
       (pgstattuple('accounts')).dead_tuple_count AS dead_tuples,
       round((pgstattuple('accounts')).free_percent) AS free_space_pct;
VACUUM FULL accounts;
SELECT pg_size_pretty(pg_relation_size('accounts')) AS size_after_vacuum_full;
```

```text
 table_size | dead_tuples | dead_pct 
------------+-------------+----------
 48 MB      |      100001 |       23
(1 row)

 size_after_vacuum | dead_tuples | free_space_pct 
-------------------+-------------+----------------
 48 MB             |           0 |             75
(1 row)

 size_after_vacuum_full 
------------------------
 12 MB
(1 row)
```

Three full-table updates quadrupled the table (48 MB, against 12 MB when compact). At the moment of measurement, 100,001 tuples were dead; much of the rest of the file was free space left by earlier versions that PostgreSQL had already pruned during the updates (page-level "HOT" pruning), but that space still belongs to the table. Plain `VACUUM` removes dead tuples and makes the space reusable for future rows (the file stays the same size but is mostly free); `VACUUM FULL` rewrites the table compactly, but it takes an exclusive lock that blocks all reads and writes for the duration, so it's rarely used on busy production tables (online alternatives: `pg_repack`, `pg_squeeze`).

## Autovacuum

The autovacuum daemon vacuums and analyses tables automatically when dead tuples exceed `autovacuum_vacuum_threshold + autovacuum_vacuum_scale_factor × rows` (by default 50 + 20% of the table). For big tables, 20% is far too late; tune per table:

```text
ALTER TABLE orders SET (autovacuum_vacuum_scale_factor = 0.01, autovacuum_analyze_scale_factor = 0.02);
```

Other levers: more `autovacuum_max_workers`, higher `autovacuum_vacuum_cost_limit` (let vacuum work faster on modern disks), and avoiding long-running transactions, which prevent cleanup of anything newer than their snapshot (check `pg_stat_activity.backend_xmin` and `idle in transaction` sessions).

## Transaction ID wraparound

Transaction IDs are 32-bit; to keep comparisons valid, old rows must be **frozen** before IDs wrap around (about 2 billion transactions). Autovacuum does this, but if it can't keep up (blocked by long transactions, disabled, or too slow), PostgreSQL warns and eventually refuses new transactions until a vacuum completes. Monitor the age of the oldest unfrozen transaction:

```sql
SELECT datname, age(datfrozenxid) AS xid_age,
       round(100.0 * age(datfrozenxid) / 2000000000, 2) AS pct_towards_wraparound_limit
FROM pg_database ORDER BY xid_age DESC;
```

```text
    datname     | xid_age | pct_towards_wraparound_limit 
----------------+---------+------------------------------
 postgres       |     421 |                         0.00
 template1      |     421 |                         0.00
 template0      |     421 |                         0.00
 lesson_scratch |     421 |                         0.00
(4 rows)
```

Alert well before trouble (for example at 500 million–1 billion), and investigate why freezing isn't happening.

## Common mistakes

- **Disabling autovacuum** to "improve performance".
- **Default scale factors on huge tables.**
- **Long-running or idle-in-transaction sessions** holding back cleanup.
- **Running `VACUUM FULL` on busy tables** during business hours.
- **Ignoring wraparound warnings** in the logs.

## Try it

A 500-million-row `events` table receives constant updates. Users report it getting slower and the disk keeps filling, yet autovacuum "is enabled". What would you check and change?

Possible answer: check `pg_stat_user_tables` for `n_dead_tup` and `last_autovacuum`; with the default 20% scale factor, autovacuum waits for 100 million dead tuples, so lower `autovacuum_vacuum_scale_factor` for this table (for example 0.005) or set a fixed threshold; raise `autovacuum_vacuum_cost_limit`; look for long-running or idle-in-transaction sessions blocking cleanup; consider partitioning by time so old partitions can be dropped; reclaim existing bloat online with `pg_repack`.

## Summary

- MVCC keeps row versions so readers and writers don't block; updates and deletes leave dead tuples.
- VACUUM makes dead space reusable; VACUUM FULL compacts but locks the table; autovacuum needs tuning for large, busy tables and is blocked by long transactions.
- Monitor transaction ID age and keep freezing on track to avoid wraparound shutdowns.

## Key terms

- **MVCC:** Multi-version concurrency control.
- **Dead tuple:** A row version no longer visible to any transaction.
- **VACUUM:** Removes dead tuples and freezes old rows.
- **Bloat:** Wasted space from dead tuples in tables or indexes.
- **Autovacuum:** The background process that vacuums automatically.
- **Transaction ID wraparound:** Exhaustion of 32-bit transaction IDs without freezing.
