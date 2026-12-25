---
title: PostgreSQL architecture
module: 1
position: 2
minutes: 35
objectives:
  - Describe processes, memory and storage
  - Explain the write-ahead log
  - Inspect a running server
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: Reliability and the write-ahead log"
    url: https://www.postgresql.org/docs/16/wal-intro.html
  - title: "PostgreSQL 16 documentation: Database physical storage"
    url: https://www.postgresql.org/docs/16/storage.html
  - title: "Hironobu Suzuki: The Internals of PostgreSQL"
    url: https://www.interdb.jp/pg/
---

## Why this matters

Every operational decision (how much memory to give, why a server needs vacuuming, how backups and replication work, why too many connections hurt) follows from how PostgreSQL is built. A DBA who understands the processes, memory areas, files and write-ahead log can reason about problems instead of guessing, and can predict the effect of a configuration change before making it.

## Processes

PostgreSQL uses a **process per connection**: the **postmaster** listens for connections and forks a **backend** process for each client. Background processes include the **checkpointer**, **background writer**, **WAL writer**, **autovacuum launcher and workers**, **WAL sender/receiver** (replication), **archiver** and **logical replication launcher**. Because each connection is a process with its own memory, thousands of connections are expensive, which is why connection pooling matters (lesson 5.2).

```sql
SELECT backend_type, count(*)
FROM pg_stat_activity
GROUP BY backend_type
ORDER BY count(*) DESC, backend_type;
```

```text
         backend_type         | count 
------------------------------+-------
 autovacuum launcher          |     1
 background writer            |     1
 checkpointer                 |     1
 client backend               |     1
 logical replication launcher |     1
 walwriter                    |     1
(6 rows)
```

## Memory

- **Shared buffers**: the shared cache of table and index pages (8 KB each); a common starting point is about 25% of RAM on a dedicated server.
- **WAL buffers**: recent WAL before it's written to disk.
- **Per-backend memory**: `work_mem` for each sort or hash operation (a complex query can use several), `maintenance_work_mem` for VACUUM and CREATE INDEX, temporary buffers.
- The **operating system page cache** also caches files, so PostgreSQL relies on both (`effective_cache_size` tells the planner how much to expect).

```sql
SELECT name, setting, unit, short_desc
FROM pg_settings
WHERE name IN ('shared_buffers', 'work_mem', 'maintenance_work_mem', 'effective_cache_size', 'max_connections', 'wal_buffers')
ORDER BY name;
```

```text
         name         | setting | unit |                               short_desc                               
----------------------+---------+------+------------------------------------------------------------------------
 effective_cache_size | 524288  | 8kB  | Sets the planner's assumption about the total size of the data caches.
 maintenance_work_mem | 65536   | kB   | Sets the maximum memory to be used for maintenance operations.
 max_connections      | 100     |      | Sets the maximum number of concurrent connections.
 shared_buffers       | 16384   | 8kB  | Sets the number of shared memory buffers used by the server.
 wal_buffers          | 512     | 8kB  | Sets the number of disk-page buffers in shared memory for WAL.
 work_mem             | 4096    | kB   | Sets the maximum memory to be used for query workspaces.
(6 rows)
```

(Values in `setting` are in the listed units: 16,384 pages of 8 KB is 128 MB of shared buffers, and `work_mem` is 4 MB. These are PostgreSQL's deliberately conservative defaults; production servers usually raise them, lesson 1.3.)

## Storage

- A **cluster** (one server instance) contains several **databases**; each has **schemas** containing tables, indexes and other objects.
- Each table and index is stored as files of 8 KB **pages** in the data directory, split into 1 GB segments; large values are moved to **TOAST** tables.
- Rows (tuples) carry visibility information (`xmin`, `xmax`) used by **MVCC** (lesson 3.1).

## The write-ahead log (WAL)

Before changing data pages, PostgreSQL writes a description of the change to the **WAL**, and a transaction is committed once its WAL record is safely on disk (`fsync`). Data pages are written later, at **checkpoints**. After a crash, PostgreSQL replays WAL from the last checkpoint to restore a consistent state. The same WAL stream powers **replication** (lesson 5.1) and **point-in-time recovery** (lesson 4.2).

```sql
CREATE TABLE wal_demo (id int, note text);
SELECT pg_current_wal_lsn() AS before \gset
INSERT INTO wal_demo SELECT g, repeat('x', 100) FROM generate_series(1, 10000) g;
SELECT pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), :'before')) AS wal_written_for_10000_rows,
       pg_size_pretty(pg_relation_size('wal_demo')) AS table_size;
```

```text
 wal_written_for_10000_rows | table_size 
----------------------------+------------
 1567 kB                    | 1384 kB
(1 row)
```

Inserting about a megabyte of rows generated a comparable amount of WAL: every change is written twice (once to WAL, later to the table files), which is why WAL volume, disk speed and archiving capacity matter for busy servers.

## Common mistakes

- **Too many direct connections** (process per connection).
- **Huge `work_mem` with many connections**, risking out-of-memory.
- **Turning off `fsync`** for speed (risking corruption after a crash).
- **Putting WAL on slow or nearly full disks.**
- **Editing files in the data directory** by hand.

## Try it

A server has 64 GB of RAM, `max_connections = 500` and `work_mem = 256MB`. What's the risk?

Possible answer: each sort or hash in each query can use up to 256 MB, and a single query may use several; with hundreds of active connections, potential memory use far exceeds 64 GB, risking the OOM killer terminating PostgreSQL. Lower `work_mem` globally (for example 16–64 MB), raise it only for specific sessions or roles running large reports, and use a connection pooler so far fewer backends are active.

## Summary

- PostgreSQL runs a process per connection plus background processes (checkpointer, writers, autovacuum, replication, archiver).
- Memory splits into shared buffers, WAL buffers and per-backend memory (`work_mem`), alongside the OS page cache.
- Data lives in 8 KB pages; the write-ahead log makes commits durable and drives crash recovery, replication and PITR.

## Key terms

- **Postmaster:** The main server process that accepts connections.
- **Backend:** The process serving one client connection.
- **Shared buffers:** PostgreSQL's shared page cache.
- **WAL:** Write-ahead log recording changes before data files.
- **Checkpoint:** Flushing dirty pages so WAL before it isn't needed for crash recovery.
- **LSN:** Log sequence number, a position in the WAL.
