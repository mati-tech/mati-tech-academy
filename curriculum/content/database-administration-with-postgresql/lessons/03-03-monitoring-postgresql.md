---
title: Monitoring PostgreSQL
module: 3
position: 3
minutes: 40
objectives:
  - Monitor activity, locks and waits
  - Find expensive queries with pg_stat_statements
  - Set up alerts
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: Monitoring database activity"
    url: https://www.postgresql.org/docs/16/monitoring.html
  - title: "PostgreSQL 16 documentation: pg_stat_statements"
    url: https://www.postgresql.org/docs/16/pgstatstatements.html
  - title: "Prometheus postgres_exporter"
    url: https://github.com/prometheus-community/postgres_exporter
---

## Why this matters

Most database incidents announce themselves before they become outages: connections creeping towards the limit, replication lag growing, a query that suddenly takes ten times longer, disk filling with WAL, sessions stuck "idle in transaction" holding locks. Monitoring turns PostgreSQL's rich internal statistics into dashboards and alerts so you see these early, and gives you the data to diagnose problems when they happen.

## What's happening now: pg_stat_activity

Each row is a backend: user, application, client address, state (`active`, `idle`, `idle in transaction`), current query, when the transaction and query started, and what it's **waiting** for (`wait_event_type`, `wait_event`: locks, I/O, client, etc.).

```sql
SELECT pid, usename, application_name, state, wait_event_type, wait_event,
       left(query, 50) AS query
FROM pg_stat_activity
WHERE backend_type = 'client backend';
```

```text
  pid  | usename  | application_name | state  | wait_event_type | wait_event |                       query                        
-------+----------+------------------+--------+-----------------+------------+----------------------------------------------------
 30352 | postgres | psql             | active |                 |            | SELECT pid, usename, application_name, state, wait
(1 row)
```

Typical checks: long-running queries (`now() - query_start`), long transactions (`now() - xact_start`), `idle in transaction` sessions (they hold locks and block vacuum), and lock waits. `pg_blocking_pids(pid)` shows who blocks whom; `pg_cancel_backend(pid)` cancels a query, `pg_terminate_backend(pid)` ends a session (use with care). Settings like `idle_in_transaction_session_timeout` and `statement_timeout` limit damage automatically.

## Locks

Every statement takes locks; most are harmless, but some (ALTER TABLE, VACUUM FULL, long transactions holding row locks) block others, and a lock queue forms behind them. `pg_locks` joined with `pg_stat_activity` shows them:

```sql
CREATE TABLE stock (sku text PRIMARY KEY, qty int);
INSERT INTO stock VALUES ('A-1', 10);
BEGIN;
UPDATE stock SET qty = qty - 1 WHERE sku = 'A-1';
SELECT l.locktype, l.relation::regclass AS relation, l.mode, l.granted
FROM pg_locks l
WHERE l.pid = pg_backend_pid() AND l.relation IS NOT NULL AND l.relation::regclass::text NOT LIKE 'pg_%'
ORDER BY relation::text, mode;
COMMIT;
```

```text
 locktype |  relation  |       mode       | granted 
----------+------------+------------------+---------
 relation | stock      | RowExclusiveLock | t
 relation | stock_pkey | RowExclusiveLock | t
(2 rows)
```

An `UPDATE` holds a `RowExclusiveLock` on the table (compatible with other updates and reads) plus row-level locks; a schema change needs an `AccessExclusiveLock`, which conflicts with everything, so a migration waiting behind a long transaction blocks every new query on that table. Use `lock_timeout` in migrations to fail fast instead of causing a pile-up.

## Expensive queries: pg_stat_statements

The `pg_stat_statements` extension (preloaded via `shared_preload_libraries`) aggregates statistics per normalised query: calls, total and mean time, rows, buffer hits and reads.

```sql
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
SELECT pg_stat_statements_reset() IS NOT NULL AS stats_reset;
CREATE TABLE events (id bigserial PRIMARY KEY, user_id int, kind text, at timestamptz DEFAULT now());
INSERT INTO events (user_id, kind) SELECT g % 2000, 'click' FROM generate_series(1, 100000) g;
SELECT count(*) FROM events WHERE user_id = 7;
SELECT count(*) FROM events WHERE user_id = 8;
SELECT count(*) FROM events WHERE user_id = 9;
SELECT * FROM events WHERE id = 500;
SELECT calls, round(total_exec_time::numeric, 2) AS total_ms, round(mean_exec_time::numeric, 2) AS mean_ms,
       rows, shared_blks_hit + shared_blks_read AS blocks, left(query, 60) AS query
FROM pg_stat_statements WHERE query ILIKE '%events%' AND query NOT ILIKE '%pg_stat_statements%'
ORDER BY total_exec_time DESC LIMIT 4;
```

```text
 stats_reset 
-------------
 t
(1 row)

 count 
-------
    50
(1 row)

 count 
-------
    50
(1 row)

 count 
-------
    50
(1 row)

 id  | user_id | kind  |              at               
-----+---------+-------+-------------------------------
 500 |     500 | click | 2026-12-25 11:47:00.348499+03
(1 row)

 calls | total_ms | mean_ms |  rows  | blocks |                            query                             
-------+----------+---------+--------+--------+--------------------------------------------------------------
     1 |   127.40 |  127.40 | 100000 | 401361 | INSERT INTO events (user_id, kind) SELECT g % $1, $2 FROM ge
     3 |    11.82 |    3.94 |      3 |   2208 | SELECT count(*) FROM events WHERE user_id = $1
     1 |     2.17 |    2.17 |      0 |    721 | CREATE TABLE events (id bigserial PRIMARY KEY, user_id int, 
     1 |     0.02 |    0.02 |      1 |      6 | SELECT * FROM events WHERE id = $1
(4 rows)
```

The three per-user counts appear as **one** normalised statement (`user_id = $1`) with three calls, each reading many blocks: a candidate for an index on `user_id`. Sorting by `total_exec_time` finds what costs the server most overall; by `mean_exec_time`, what's slowest per call.

## Key metrics and alerts

| Metric | Source | Example alert |
|---|---|---|
| Connections used | `pg_stat_activity` vs `max_connections` | > 80% |
| Long transactions / idle in transaction | `pg_stat_activity` | > 5 minutes |
| Replication lag | `pg_stat_replication` | > 30 s or > 1 GB of WAL |
| Cache hit ratio | `pg_stat_database` | Sudden drop |
| Deadlocks, rollbacks, temp files | `pg_stat_database` | Increase |
| Dead tuples, last autovacuum | `pg_stat_user_tables` | Large tables not vacuumed for days |
| Transaction ID age | `age(datfrozenxid)` | > 1 billion |
| Disk, WAL directory, archive failures | OS, `pg_stat_archiver` | Disk > 80%, any archive failure |
| Query latency | `pg_stat_statements`, application | p95 above SLO |

Collect with Prometheus `postgres_exporter`, Zabbix, Datadog, pgwatch, or managed-service dashboards; log slow queries and analyse with pgBadger.

## Common mistakes

- **Monitoring only CPU and disk**, not database internals.
- **No alert on idle-in-transaction sessions.**
- **Killing sessions without understanding them.**
- **Not resetting or snapshotting pg_stat_statements**, so old data hides new problems.
- **Migrations without `lock_timeout`.**

## Try it

At 10:05 every query on `orders` hangs. `pg_stat_activity` shows an `ALTER TABLE orders ADD COLUMN ...` waiting on a lock, a session `idle in transaction` since 09:12, and hundreds of queries waiting. What happened and what do you do?

Possible answer: the 09:12 session holds a lock on `orders` (it read or updated it and never committed); the `ALTER TABLE` needs an `AccessExclusiveLock` and waits for it; all new queries queue behind the `ALTER TABLE`. Immediately cancel the `ALTER TABLE` (unblocking the queue), then investigate and, if appropriate, terminate the idle-in-transaction session. Prevent recurrence: `idle_in_transaction_session_timeout`, `lock_timeout` for migrations, and fixing the application bug that leaves transactions open.

## Summary

- `pg_stat_activity` shows sessions, states, waits and queries; use timeouts to limit long and idle transactions.
- Locks are normal, but strong locks (schema changes) queue behind long transactions and block everyone; use `lock_timeout`.
- `pg_stat_statements` finds the costliest queries; monitor connections, lag, vacuum, XID age, disk, archiving and latency with alerts.

## Key terms

- **pg_stat_activity:** View of current sessions.
- **Wait event:** What a backend is waiting for.
- **Idle in transaction:** A session with an open transaction doing nothing.
- **AccessExclusiveLock:** The strongest table lock.
- **pg_stat_statements:** Extension aggregating query statistics.
- **lock_timeout:** Maximum time to wait for a lock.
