---
title: Replication and read scaling
module: 5
position: 2
minutes: 30
objectives:
  - Explain streaming and logical replication
  - Handle replication lag
  - Plan failover and backups
skills: [database-concurrency-scaling]
sources:
  - title: "PostgreSQL: high availability, load balancing and replication"
    url: https://www.postgresql.org/docs/current/high-availability.html
  - title: "PostgreSQL: logical replication"
    url: https://www.postgresql.org/docs/current/logical-replication.html
  - title: "Patroni documentation"
    url: https://patroni.readthedocs.io/
---

## Why this matters

A single database server is a single point of failure and has a limit on how many reads it can serve. **Replication** keeps copies of the data on other servers: for high availability (a replica takes over if the primary fails), for scaling reads, for backups and for moving data between systems. Each use brings trade-offs, mostly around **lag** and **consistency**.

## Physical (streaming) replication

The primary streams its **WAL** to one or more **standbys**, which replay it to stay byte-for-byte identical copies.

- Standbys can serve **read-only** queries (hot standby).
- **Asynchronous** (default): the primary doesn't wait for standbys; fast, but a crash can lose the last moments of committed data on failover.
- **Synchronous**: the primary waits until a standby confirms (`synchronous_commit`, `synchronous_standby_names`); no data loss on failover, at the cost of write latency.
- **Replication slots** make the primary keep WAL until the standby has received it; an abandoned slot makes WAL pile up until the disk fills, so monitor them.

Check replication health on the primary:

```text
SELECT client_addr, state, sync_state,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn)) AS replay_lag_bytes,
       replay_lag
FROM pg_stat_replication;
```

## Logical replication

**Logical replication** sends row changes (inserts, updates, deletes) for selected tables through **publications** and **subscriptions**. Use it to replicate a subset of tables, to another major PostgreSQL version (near-zero-downtime upgrades), or into other systems via change data capture (Debezium to Kafka). Subscribers are writable, schema changes aren't replicated automatically, and every replicated table needs a primary key (or replica identity).

## Read scaling and lag

Sending read queries to replicas spreads load, but replicas **lag** behind the primary (usually milliseconds, sometimes seconds or more under heavy writes or long queries). The classic bug: a user saves a profile (write to the primary), the next page reads from a replica and shows the **old** profile. Patterns:

- **Read-your-writes**: send a user's reads to the primary for a short time after they write, or route by "needs fresh data".
- **Wait for the replica**: compare LSNs before reading, for critical reads.
- Use replicas for **reporting, analytics and search indexing**, where small delays don't matter.
- Long queries on a replica can conflict with replay; settings such as `hot_standby_feedback` and `max_standby_streaming_delay` trade replica query cancellations against primary bloat.

## Failover and high availability

Automatic failover needs a manager that detects failure, promotes a standby and redirects clients without causing **split brain** (two primaries accepting writes). Common tools: **Patroni** (with etcd or Consul), managed services (AWS RDS/Aurora, Yandex Managed PostgreSQL, Neon, Cloud SQL), and connection routing through HAProxy, PgBouncer or DNS. Practise failover regularly.

## Replication isn't backup

A mistaken `DELETE` or a corrupting bug replicates instantly to every standby. You still need **backups**: base backups plus WAL archiving for **point-in-time recovery** (pgBackRest, WAL-G, Barman, or the managed service's backups), stored separately and **regularly test-restored**. (The **Storage, Backup and Data Centres** course covers backup strategy.)

## Common mistakes

- **Reading from replicas right after writes** without handling lag.
- **Abandoned replication slots** filling the primary's disk.
- **Treating replicas as backups.**
- **Failover never tested.**
- **Synchronous replication to a single standby**: if it fails, writes stop (use quorum or a fallback).

## Try it

An online shop moves all reads to a replica. Customers report that items they just added to the basket sometimes disappear when the page reloads. Explain and fix.

Possible answer: replication lag: the basket update went to the primary, but the reload read from a replica that hadn't replayed it yet. Fix by reading basket and checkout data from the primary (or for a few seconds after a write), keep replicas for catalogue browsing and reporting, and monitor replay lag.

## Summary

- Streaming replication copies WAL to read-only standbys, asynchronously or synchronously; logical replication sends row changes for selected tables.
- Replicas scale reads but lag; design for read-your-writes and use replicas where staleness is acceptable.
- Automate and practise failover, monitor slots and lag, and keep real backups with point-in-time recovery.

## Key terms

- **Streaming replication:** Shipping WAL to standbys that replay it.
- **Standby / replica:** A copy of the primary database.
- **Synchronous replication:** Commits wait for a standby's confirmation.
- **Replication lag:** How far a replica is behind the primary.
- **Logical replication:** Replicating row changes for selected tables.
- **Point-in-time recovery:** Restoring to any moment using base backups and WAL.
