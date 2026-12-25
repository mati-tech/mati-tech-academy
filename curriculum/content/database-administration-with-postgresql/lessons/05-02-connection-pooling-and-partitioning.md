---
title: Connection pooling and partitioning
module: 5
position: 2
minutes: 40
objectives:
  - Pool connections with PgBouncer
  - Partition large tables
  - Scale reads with replicas
skills: [database-high-availability]
sources:
  - title: "PgBouncer documentation"
    url: https://www.pgbouncer.org/config.html
  - title: "PostgreSQL 16 documentation: Table partitioning"
    url: https://www.postgresql.org/docs/16/ddl-partitioning.html
  - title: "pg_partman extension"
    url: https://github.com/pgpartman/pg_partman
---

## Why this matters

Two scaling problems hit almost every growing PostgreSQL system. First, **connections**: modern applications (many service instances, serverless functions, worker pools) can open thousands of connections, but each PostgreSQL connection is a process with its own memory, so performance collapses long before `max_connections`. Second, **table size**: a billion-row events table becomes slow to vacuum, index and back up, and deleting old data by `DELETE` creates massive bloat. **Connection pooling** and **partitioning** address these directly; read replicas spread query load.

## Connection pooling with PgBouncer

PgBouncer sits between applications and PostgreSQL, accepting many client connections and sharing a small pool of server connections:

| Pool mode | Server connection held for | Notes |
|---|---|---|
| **Session** | The client's whole session | Safest, least sharing |
| **Transaction** | One transaction | Most common; session state (SET, prepared statements in older versions, advisory locks, LISTEN) doesn't persist between transactions |
| **Statement** | One statement | Rare; no multi-statement transactions |

```text
[databases]
shop = host=10.0.0.10 port=5432 dbname=shop

[pgbouncer]
listen_port = 6432
auth_type = scram-sha-256
pool_mode = transaction
max_client_conn = 5000        ; clients PgBouncer accepts
default_pool_size = 40        ; server connections per database/user pair
server_idle_timeout = 600
```

Sizing: start with a pool around 2–4 × the database server's CPU cores and measure (lesson 4.2 of the Performance Testing course). Alternatives: application-side pools (HikariCP, SQLAlchemy), Odyssey, PgCat, Supavisor, managed proxies (RDS Proxy).

## Partitioning

**Declarative partitioning** splits a table into child tables by range (dates), list (regions) or hash. Queries filtering on the partition key touch only relevant partitions (**partition pruning**), and old data can be removed instantly by detaching or dropping a partition instead of deleting rows.

```sql
CREATE TABLE events (
    id bigint GENERATED ALWAYS AS IDENTITY,
    occurred_at timestamptz NOT NULL,
    user_id int, kind text,
    PRIMARY KEY (id, occurred_at)                 -- the partition key must be part of unique keys
) PARTITION BY RANGE (occurred_at);
CREATE TABLE events_2026_10 PARTITION OF events FOR VALUES FROM ('2026-10-01') TO ('2026-11-01');
CREATE TABLE events_2026_11 PARTITION OF events FOR VALUES FROM ('2026-11-01') TO ('2026-12-01');
CREATE TABLE events_2026_12 PARTITION OF events FOR VALUES FROM ('2026-12-01') TO ('2027-01-01');
CREATE INDEX ON events (user_id);                 -- created on every partition
INSERT INTO events (occurred_at, user_id, kind)
SELECT timestamptz '2026-10-01' + (g % 92) * interval '1 day' + (g % 86400) * interval '1 second', g % 1000, 'view'
FROM generate_series(1, 300000) g;
ANALYZE events;
SELECT tableoid::regclass AS partition, count(*) FROM events GROUP BY 1 ORDER BY 1;
EXPLAIN (COSTS OFF) SELECT count(*) FROM events WHERE occurred_at >= '2026-12-10' AND occurred_at < '2026-12-11';
```

```text
   partition    | count  
----------------+--------
 events_2026_10 | 101090
 events_2026_11 |  97830
 events_2026_12 | 101080
(3 rows)

                                                                          QUERY PLAN                                                                          
--------------------------------------------------------------------------------------------------------------------------------------------------------------
 Aggregate
   ->  Seq Scan on events_2026_12 events
         Filter: ((occurred_at >= '2026-12-10 00:00:00+03'::timestamp with time zone) AND (occurred_at < '2026-12-11 00:00:00+03'::timestamp with time zone))
(3 rows)
```

The query for one December day scans only the December partition. Retiring October's data is a metadata operation, not a 100,000-row delete:

```sql
\timing on
ALTER TABLE events DETACH PARTITION events_2026_10;
DROP TABLE events_2026_10;
\timing off
SELECT count(*) AS remaining_rows FROM events;
```

```text
Time: 1.045 ms
Time: 2.644 ms
 remaining_rows 
----------------
         198910
(1 row)
```

Use `pg_partman` (or a scheduled job) to create future partitions in advance and drop expired ones; keep partition counts moderate (hundreds, not tens of thousands) and always filter on the partition key in queries.

## Read replicas

Send read-only traffic (reports, dashboards, search) to standbys (lesson 5.1). Remember replicas lag: read-your-own-writes flows (a user saves a profile and immediately views it) should read from the primary or wait for the replica to catch up.

## Common mistakes

- **Thousands of direct connections** instead of pooling.
- **Transaction pooling with session-dependent features** (session `SET`, `LISTEN`, temp tables).
- **Partitioning small tables** or by a key queries don't filter on.
- **Forgetting to create future partitions**, so inserts fail at month boundaries (or land in a default partition).
- **Reading stale data from replicas** where consistency matters.

## Try it

A logging table grows by 50 million rows a month; you keep 12 months; nightly `DELETE FROM logs WHERE created < now() - interval '12 months'` runs for hours and the table keeps bloating. What would you change?

Possible answer: partition `logs` by month on `created`; create partitions ahead with pg_partman; replace the nightly delete with detaching and dropping the oldest partition once a month (seconds, no bloat); make queries filter on `created` so pruning applies; consider moving old partitions to cheaper storage or exporting them to Parquet in object storage before dropping.

## Summary

- PgBouncer (usually in transaction mode) shares a small pool of server connections among thousands of clients; size pools from measurement.
- Declarative partitioning splits big tables by range, list or hash, enabling pruning and instant removal of old data.
- Read replicas scale reads, with care for replication lag.

## Key terms

- **Connection pooler:** Middleware sharing database connections.
- **Transaction pooling:** Assigning a server connection per transaction.
- **Partitioning:** Splitting a table into child tables by a key.
- **Partition pruning:** Skipping partitions that can't match a query.
- **Detach partition:** Removing a partition from its parent table.
- **Read replica:** A standby used for read queries.
