---
title: MVCC, vacuum and bloat
module: 4
position: 3
minutes: 30
objectives:
  - Explain multiversion concurrency control
  - Understand vacuum and autovacuum
  - Detect and fix bloat
skills: [database-concurrency-scaling]
sources:
  - title: "PostgreSQL: MVCC introduction"
    url: https://www.postgresql.org/docs/current/mvcc-intro.html
  - title: "PostgreSQL: routine vacuuming"
    url: https://www.postgresql.org/docs/current/routine-vacuuming.html
---

## Why this matters

PostgreSQL's concurrency model is why readers never wait for writers. It also means updates leave old row versions behind, and if they aren't cleaned up, tables and indexes **bloat**, queries slow down, and in extreme cases the database stops accepting writes to protect itself (transaction ID wraparound). Every production PostgreSQL needs healthy vacuuming.

## Multiversion concurrency control

PostgreSQL never overwrites a row in place. An `UPDATE` writes a **new row version** (tuple) and marks the old one as expired; a `DELETE` just marks the row as expired. Each tuple carries:

- `xmin`: the transaction that created it,
- `xmax`: the transaction that deleted or replaced it (0 if still current).

Each transaction sees the versions that were committed when its **snapshot** was taken. That's how readers see a consistent picture while writers carry on. Old versions no transaction can see any more are **dead tuples**.

```sql
CREATE TABLE counters (id int PRIMARY KEY, value int NOT NULL) WITH (autovacuum_enabled = false);
INSERT INTO counters SELECT g, 0 FROM generate_series(1, 100000) g;
SELECT xmin, xmax, id, value FROM counters WHERE id = 1;
UPDATE counters SET value = value + 1 WHERE id = 1;
SELECT xmin, xmax, id, value FROM counters WHERE id = 1;          -- a new version with a new xmin
SELECT pg_size_pretty(pg_relation_size('counters')) AS size_before_updates;
UPDATE counters SET value = value + 1;                              -- every row gets a new version
UPDATE counters SET value = value + 1;
SELECT pg_stat_force_next_flush();
SELECT n_live_tup, n_dead_tup, pg_size_pretty(pg_relation_size('counters')) AS size_after_updates
FROM pg_stat_user_tables WHERE relname = 'counters';
VACUUM counters;
SELECT pg_stat_force_next_flush();
SELECT n_live_tup, n_dead_tup, pg_size_pretty(pg_relation_size('counters')) AS size_after_vacuum
FROM pg_stat_user_tables WHERE relname = 'counters';
UPDATE counters SET value = value + 1;
SELECT pg_size_pretty(pg_relation_size('counters')) AS size_after_another_update;
```

```text
 xmin | xmax | id | value 
------+------+----+-------
  912 |    0 |  1 |     0
(1 row)

 xmin | xmax | id | value 
------+------+----+-------
  913 |    0 |  1 |     1
(1 row)

 size_before_updates 
---------------------
 3544 kB
(1 row)

 pg_stat_force_next_flush 
--------------------------
 
(1 row)

 n_live_tup | n_dead_tup | size_after_updates 
------------+------------+--------------------
     100000 |     200000 | 10 MB
(1 row)

 pg_stat_force_next_flush 
--------------------------
 
(1 row)

 n_live_tup | n_dead_tup | size_after_vacuum 
------------+------------+-------------------
     100000 |          0 | 10 MB
(1 row)

 size_after_another_update 
---------------------------
 10 MB
(1 row)
```

Two full-table updates tripled the table: one live and two dead versions of every row. `VACUUM` marked the dead space as reusable (the file didn't shrink), so the next full update reused it instead of growing the table again. Only `VACUUM FULL` (or tools such as `pg_repack`) rewrites the table to return space to the operating system, and `VACUUM FULL` locks the table exclusively while doing it.

## Autovacuum

**Autovacuum** runs `VACUUM` and `ANALYZE` automatically when enough rows change (by default when about 20% of a table's rows are dead, plus a small base threshold). It also **freezes** old transaction IDs so the 32-bit transaction counter can wrap around safely.

Tuning for busy or large tables:

- Lower `autovacuum_vacuum_scale_factor` per table (for example 0.02) so huge tables are vacuumed before millions of dead rows accumulate.
- Allow more workers and more I/O (`autovacuum_max_workers`, `autovacuum_vacuum_cost_limit`) on capable hardware.
- **Never disable autovacuum** globally (the example above disables it on one table only to make the effect visible).

## What blocks vacuum

Vacuum can only remove versions no transaction might still need. These hold it back:

- **Long-running transactions** and sessions `idle in transaction` (their snapshot keeps old versions alive).
- **Abandoned replication slots** and replicas with `hot_standby_feedback` and long queries.
- **Prepared transactions** left open.

The cleanup horizon is visible as the oldest `backend_xmin` in `pg_stat_activity`. One forgotten transaction from last week can bloat every table in the database.

## Monitoring bloat

- `pg_stat_user_tables`: `n_dead_tup`, `last_autovacuum`, `last_autoanalyze`.
- Table and index size trends over time.
- The `pgstattuple` extension for exact dead space.
- `age(datfrozenxid)` in `pg_database` to watch wraparound risk (alert well before 2 billion; autovacuum acts at 200 million by default).

**HOT updates** (heap-only tuples) reduce bloat and index work: if an update changes no indexed column and the new version fits on the same page, indexes aren't touched. Leaving free space with `fillfactor` (for example 90) on frequently updated tables helps.

## Common mistakes

- **Disabling autovacuum** because it "uses resources".
- **Long transactions** in reporting jobs or forgotten psql sessions.
- **Running `VACUUM FULL` on a live production table.**
- **Updating every row repeatedly** in batch jobs without vacuum between batches.
- **Ignoring wraparound warnings** in the logs.

## Try it

A 200-million-row `events` table gets 5 million updates a day and keeps growing even though the row count is stable. What do you check and change?

Possible answer: check `n_dead_tup` and `last_autovacuum` for the table, and look for long-running or idle-in-transaction sessions and stale replication slots holding back cleanup. With the default 20% scale factor, autovacuum waits for about 40 million dead rows; lower `autovacuum_vacuum_scale_factor` for this table (say 0.01), raise the cost limit, and consider a lower fillfactor for HOT updates. To reclaim space already lost, use `pg_repack` rather than `VACUUM FULL`.

## Summary

- MVCC writes new row versions instead of overwriting, so readers and writers don't block each other.
- Vacuum makes dead versions reusable and freezes old transaction IDs; autovacuum does it automatically and must stay on, tuned for big tables.
- Long transactions and abandoned slots block cleanup and cause bloat; monitor dead tuples, sizes and wraparound age.

## Key terms

- **MVCC:** Multiversion concurrency control.
- **Tuple:** A version of a row.
- **Dead tuple:** A row version no transaction can see.
- **VACUUM:** Reclaims dead tuples for reuse and freezes old IDs.
- **Bloat:** Wasted space in tables and indexes from dead tuples.
- **Transaction ID wraparound:** The risk when the 32-bit transaction counter cycles.
