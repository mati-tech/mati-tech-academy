---
title: Automation and operational excellence
module: 6
position: 2
minutes: 40
objectives:
  - Automate routine DBA tasks
  - Write runbooks and checklists
  - Work with developers on database health
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: Routine database maintenance tasks"
    url: https://www.postgresql.org/docs/16/maintenance.html
  - title: "Ansible community.postgresql collection"
    url: https://docs.ansible.com/ansible/latest/collections/community/postgresql/index.html
  - title: "Google SRE book: Eliminating toil"
    url: https://sre.google/sre-book/eliminating-toil/
---

## Why this matters

A DBA who checks every server by hand each morning can look after a handful of databases; one who automates checks, provisioning and routine fixes can look after hundreds, more reliably. Google's SRE book calls manual, repetitive, automatable work **toil** and recommends keeping it well below half of an engineer's time. Automation also makes operations **consistent**: every new database gets the same settings, roles, backups and monitoring, rather than whatever someone remembered that day.

## What to automate

| Area | Examples |
|---|---|
| Provisioning | Servers and configuration with Terraform and Ansible, or Kubernetes operators (CloudNativePG); standard `postgresql.conf`, roles and extensions |
| Backups and restore tests | pgBackRest schedules, daily restore verification (lesson 4.3) |
| Health checks | Scheduled queries that flag problems and open tickets |
| Maintenance | Partition creation and retention (pg_partman), `REINDEX CONCURRENTLY` of bloated indexes, statistics checks |
| Access | Role creation via code review, expiring temporary access, credential rotation |
| Schema changes | Migration tools (Flyway, Liquibase, Alembic, sqitch) in CI with lint rules (`lock_timeout`, concurrent indexes) |

Everything as code, reviewed in pull requests, so changes are visible and repeatable.

## A health-check report

A single query set like this, run every morning by a scheduler, turns "look at everything" into "look at what's flagged":

```sql
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
CREATE TABLE IF NOT EXISTS big_events AS SELECT g AS id, md5(g::text) AS payload FROM generate_series(1, 100000) g;
DELETE FROM big_events WHERE id % 3 = 0;          -- create dead rows for the check to find
CREATE INDEX IF NOT EXISTS big_events_payload_idx ON big_events (payload);
SELECT pg_stat_force_next_flush() AS flushed \gset

WITH checks AS (
  SELECT 'transaction ID age' AS item, max(age(datfrozenxid))::text AS value,
         CASE WHEN max(age(datfrozenxid)) > 1000000000 THEN 'ALERT' ELSE 'ok' END AS status FROM pg_database
  UNION ALL
  SELECT 'oldest open transaction', coalesce(max(now() - xact_start)::text, 'none'),
         CASE WHEN max(now() - xact_start) > interval '1 hour' THEN 'WARN' ELSE 'ok' END
  FROM pg_stat_activity WHERE xact_start IS NOT NULL AND pid <> pg_backend_pid()
  UNION ALL
  SELECT 'connections used', count(*) || ' of ' || current_setting('max_connections'),
         CASE WHEN count(*) > 0.8 * current_setting('max_connections')::int THEN 'WARN' ELSE 'ok' END FROM pg_stat_activity
  UNION ALL
  SELECT 'inactive replication slots', count(*)::text, CASE WHEN count(*) > 0 THEN 'WARN' ELSE 'ok' END
  FROM pg_replication_slots WHERE NOT active
  UNION ALL
  SELECT 'tables with >20% dead rows', coalesce(string_agg(relname, ', '), 'none'),
         CASE WHEN count(*) > 0 THEN 'WARN' ELSE 'ok' END
  FROM pg_stat_user_tables WHERE n_dead_tup > 0.2 * greatest(n_live_tup, 1) AND n_dead_tup > 1000
  UNION ALL
  SELECT 'unused indexes (no scans)', coalesce(string_agg(indexrelname, ', '), 'none'),
         CASE WHEN count(*) > 0 THEN 'INFO' ELSE 'ok' END
  FROM pg_stat_user_indexes s JOIN pg_index i USING (indexrelid) WHERE idx_scan = 0 AND NOT i.indisunique
  UNION ALL
  SELECT 'failed WAL archive attempts', failed_count::text, CASE WHEN failed_count > 0 THEN 'ALERT' ELSE 'ok' END FROM pg_stat_archiver
)
SELECT status, item, value FROM checks ORDER BY CASE status WHEN 'ALERT' THEN 1 WHEN 'WARN' THEN 2 WHEN 'INFO' THEN 3 ELSE 4 END, item;
```

```text
 status |            item             |         value          
--------+-----------------------------+------------------------
 WARN   | tables with >20% dead rows  | big_events
 INFO   | unused indexes (no scans)   | big_events_payload_idx
 ok     | connections used            | 6 of 100
 ok     | failed WAL archive attempts | 0
 ok     | inactive replication slots  | 0
 ok     | oldest open transaction     | none
 ok     | transaction ID age          | 620
(7 rows)
```

The report flags the table with many dead rows and the unused index, and confirms the rest is healthy. In production, send results to monitoring (export as metrics with postgres_exporter custom queries) or a ticket queue, and tune the thresholds to your systems. Note that "unused" is only meaningful after statistics have accumulated for weeks, including month-end jobs.

## Runbooks and checklists

A **runbook** describes how to handle a known situation: symptoms, diagnosis queries, safe actions, escalation, verification. Write them for: lock chains (lesson 6.1), disk filling with WAL, replica lag, failover, point-in-time recovery, credential rotation, and major upgrades. Keep them next to alerts (each alert links to its runbook), test them in game days and update them after every incident. **Checklists** cover repeated procedures where skipping a step is dangerous: new database launch (backups, monitoring, roles, `pg_hba.conf`, parameter review), major upgrade, decommissioning.

## Working with developers

Most database problems start in application code and schema design, so the best DBAs work upstream:

- Review migrations and new queries (with `EXPLAIN`) before release; provide lint rules in CI.
- Give developers safe access: read-only replicas, `pg_stat_statements` dashboards, query plan tools.
- Teach patterns: indexes for foreign keys, batching, avoiding long transactions, connection pooling.
- Agree on standards (naming, data types, timestamps with time zone) and service level objectives.

## Common mistakes

- **Manual, undocumented procedures** that only one person knows.
- **Scripts nobody reviews or tests.**
- **Alerts without runbooks**, or runbooks never updated.
- **Health checks that report everything as noise**, so they get ignored.
- **Treating developers as the problem** instead of partners.

## Try it

Your team manages 40 PostgreSQL databases; each morning someone spends an hour checking dashboards. Propose an automation plan for the next quarter.

Possible answer: (1) a scheduled health-check job (like the query above) for all databases, posting only WARN and ALERT items to the team channel and tickets; (2) alerts with linked runbooks for critical items (archive failures, replication lag, disk, wraparound); (3) Ansible or operator-based configuration so all 40 servers share reviewed settings; (4) daily automated restore tests for the most critical databases, weekly for the rest; (5) migration linting in CI. Measure success by the time saved and incidents caught earlier.

## Summary

- Automate provisioning, backups, restore tests, health checks, maintenance, access and schema changes as reviewed code.
- Scheduled health checks focus attention on what's flagged; tune thresholds to avoid noise.
- Runbooks and checklists capture safe procedures; working with developers prevents most problems.

## Key terms

- **Toil:** Manual, repetitive work that can be automated.
- **Health check:** A scheduled set of checks for common problems.
- **Runbook:** Step-by-step guidance for a known situation.
- **Checklist:** A list of required steps for a procedure.
- **Infrastructure as code:** Managing servers and configuration through reviewed code.
