---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan operations for a new database
  - Show the course outcomes in a final quiz
skills: [postgresql-administration, database-backup-recovery, database-high-availability]
sources:
  - title: "PostgreSQL 16 documentation: Server administration"
    url: https://www.postgresql.org/docs/16/admin.html
  - title: "PostgreSQL wiki: Tuning your PostgreSQL server"
    url: https://wiki.postgresql.org/wiki/Tuning_Your_PostgreSQL_Server
  - title: "PostgreSQL security information"
    url: https://www.postgresql.org/support/security/
---

## Why this matters

You've now covered the full life of a production PostgreSQL database: how it works inside, how to secure it, keep it healthy, back it up and recover it, keep it available and scale it, upgrade it and run it day to day. This lesson pulls those ideas together into one operations plan, the kind of document a DBA writes before a new database goes live, and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | DBA responsibilities; processes, shared buffers, WAL and checkpoints; configuration contexts and tuning |
| 2. Security | Least-privilege roles and default privileges; row-level security; SCRAM authentication, TLS, auditing |
| 3. Health | MVCC, vacuum, bloat and wraparound; index maintenance and statistics; monitoring with statistics views and pg_stat_statements |
| 4. Backup and recovery | pg_dump and selective restore; base backups and WAL archiving for PITR; restore testing, RPO and RTO |
| 5. Availability and scale | Streaming replication and failover; pooling, partitioning and replicas; upgrades and zero-downtime migrations |
| 6. Operations | Incident diagnosis and blameless reviews; automation, runbooks and working with developers |

## Worked example: an operations plan

**Situation:** a learning platform is launching a PostgreSQL 16 database for course enrolments and payments. Expected size 200 GB in the first year, 2,000 requests per second at peak, business requirement: lose at most 1 minute of data, back within 15 minutes after a server failure, and 1 hour for a full disaster.

1. **Architecture:** primary plus one synchronous-quorum standby in another zone and one asynchronous standby in another region; Patroni with etcd for failover; PgBouncer in transaction mode (lessons 5.1, 5.2).
2. **Configuration:** `shared_buffers` about 25% of RAM, `effective_cache_size` about 70%, `work_mem` sized from concurrency, `max_connections` modest behind the pooler, autovacuum tuned for large tables, logging of slow statements, lock waits and autovacuum (lessons 1.3, 3.1).
3. **Security:** owner, application and read-only roles; no superuser for applications; RLS for multi-tenant tables; SCRAM, TLS everywhere, `pg_hba.conf` limited to application subnets; audit logging for privileged actions; secrets in a secret manager (module 2).
4. **Backup and recovery:** pgBackRest full weekly and incremental daily backups to object storage in a separate account with immutability; continuous WAL archiving (`archive_timeout = 60s`); daily automated restore tests with timings; quarterly PITR and failover drills (module 4).
5. **Monitoring:** postgres_exporter with alerts on replication lag, archive failures, disk, connections, long transactions, lock waits, wraparound age and slow queries; pg_stat_statements dashboards for developers (lessons 3.3, 6.2).
6. **Change management:** migrations through CI with lint rules (`lock_timeout`, concurrent indexes, expand and contract); minor releases within a month; major upgrades yearly via rehearsed pg_upgrade (lesson 5.3).
7. **Operations:** runbooks for each alert, on-call rotation, blameless reviews, partition retention for event tables (lessons 5.2, 6.1).

## Common mistakes

- **Launching without tested backups and monitoring.**
- **High availability without backups**, or backups without restore tests.
- **Default configuration on large servers.**
- **Applications connecting as superuser.**
- **No plan for upgrades and growth.**

## Try it

Pick a database you know (or imagine one for a small online shop). Write its operations plan in seven lines, one for each section above, with concrete numbers for RPO and RTO.

Possible answer: for a small shop (20 GB, RPO 5 minutes, RTO 1 hour): (1) one primary and one async standby, or a managed service with Multi-AZ; (2) tuned memory settings and slow-query logging; (3) separate owner and app roles, TLS, SCRAM; (4) daily base backups and WAL archiving to another account, weekly restore tests; (5) alerts on disk, lag, archiving and connections; (6) migrations in CI with `lock_timeout`; (7) three runbooks: failover, PITR, lock chain.

## Where to go next

- Courses here: Advanced Database Design and Performance (schema design and query tuning in depth), Performance Testing and Tuning (load tests and capacity planning), Kubernetes Fundamentals (running PostgreSQL with operators), Cloud Architecture and Design (managed databases and resilience), Security Operations and Incident Response (incident handling across systems).
- Practice: run a lab with a primary, a standby and pgBackRest; break it on purpose and recover; read the PostgreSQL release notes each quarter.

## Summary

- Production PostgreSQL needs internals knowledge, security, health maintenance, tested backups, high availability, careful change management and good operations together.
- An operations plan ties these to concrete business requirements (RPO, RTO, load, growth).
- The best DBAs automate, document, rehearse and work closely with developers.

## Key terms

- **Operations plan:** A document describing how a database will be run and protected.
- **RPO / RTO:** Acceptable data loss / downtime.
- **Quorum commit:** Synchronous replication requiring confirmation from any N of several standbys.
- **Change management:** Controlled, reviewed process for changes.
- **On-call rotation:** A schedule of engineers responding to incidents.
