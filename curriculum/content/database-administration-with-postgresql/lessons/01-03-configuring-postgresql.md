---
title: Configuring PostgreSQL
module: 1
position: 3
minutes: 35
objectives:
  - Find and change configuration settings
  - Tune memory and connection settings
  - Control client access with pg_hba.conf
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: Server configuration"
    url: https://www.postgresql.org/docs/16/runtime-config.html
  - title: "PostgreSQL 16 documentation: The pg_hba.conf file"
    url: https://www.postgresql.org/docs/16/auth-pg-hba-conf.html
  - title: "PGTune (configuration calculator)"
    url: https://pgtune.leopard.in.ua/
---

## Why this matters

PostgreSQL ships with conservative defaults designed to start on almost any machine, not to run well on a production server. A few settings (memory, connections, WAL, checkpoints, autovacuum, logging) make a large difference to performance and reliability, and `pg_hba.conf` decides who may connect from where. Knowing where settings live, which need a restart, and how to change them safely is daily DBA work.

## Where settings come from

In order of precedence (later wins): built-in defaults → `postgresql.conf` → `postgresql.auto.conf` (written by `ALTER SYSTEM`) → command-line options → per-database and per-role settings (`ALTER DATABASE ... SET`, `ALTER ROLE ... SET`) → per-session `SET`. The **context** of a setting says when changes take effect: `postmaster` (restart), `sighup` (reload with `SELECT pg_reload_conf()`), `superuser` or `user` (can be set per session).

```sql
SELECT context, count(*) AS settings
FROM pg_settings GROUP BY context ORDER BY settings DESC;

SELECT name, setting, unit, context, source
FROM pg_settings
WHERE name IN ('max_connections', 'shared_buffers', 'work_mem', 'log_min_duration_statement',
               'checkpoint_timeout', 'max_wal_size', 'random_page_cost')
ORDER BY context, name;
```

```text
      context      | settings 
-------------------+----------
 user              |      142
 sighup            |       96
 postmaster        |       58
 superuser         |       49
 internal          |       18
 superuser-backend |        4
 backend           |        2
(7 rows)

            name            | setting | unit |  context   |       source       
----------------------------+---------+------+------------+--------------------
 max_connections            | 100     |      | postmaster | configuration file
 shared_buffers             | 16384   | 8kB  | postmaster | configuration file
 checkpoint_timeout         | 300     | s    | sighup     | default
 max_wal_size               | 1024    | MB   | sighup     | configuration file
 log_min_duration_statement | -1      | ms   | superuser  | default
 random_page_cost           | 4       |      | user       | default
 work_mem                   | 4096    | kB   | user       | default
(7 rows)
```

So `shared_buffers` and `max_connections` need a restart; checkpoint settings take effect on a reload; `log_min_duration_statement` can be set by a superuser per session (or changed in the file and reloaded); and `work_mem` and `random_page_cost` can be changed by any user for one session:

```sql
SHOW work_mem;
SET work_mem = '64MB';                    -- this session only, for example before a large report
SHOW work_mem;
RESET work_mem;
SHOW work_mem;
```

```text
 work_mem 
----------
 4MB
(1 row)

 work_mem 
----------
 64MB
(1 row)

 work_mem 
----------
 4MB
(1 row)
```

## Settings worth reviewing first

| Setting | Typical starting point (dedicated server) | Why |
|---|---|---|
| `shared_buffers` | ~25% of RAM | Main page cache |
| `effective_cache_size` | ~50–75% of RAM | Planner's estimate of total caching |
| `work_mem` | 16–64 MB (watch connections × operations) | Sorts and hashes in memory |
| `maintenance_work_mem` | 512 MB–2 GB | Faster VACUUM and index builds |
| `max_connections` | As low as practical; use a pooler | Process per connection |
| `max_wal_size`, `checkpoint_timeout` | e.g. 4–16 GB, 15 min | Fewer, smoother checkpoints |
| `random_page_cost` | 1.1–1.5 on SSDs | Planner's cost of random I/O (default 4 assumes spinning disks) |
| `log_min_duration_statement` | e.g. 500 ms | Log slow queries |
| `autovacuum` settings | Defaults plus tuning for large tables (lesson 3.1) | Prevent bloat and wraparound |

Tools like PGTune give starting values; always validate with monitoring and load tests, and change one thing at a time.

## Client authentication: pg_hba.conf

Each line matches **connection type** (`local`, `host`, `hostssl`), **database**, **user**, **client address** and an **authentication method**. The **first matching line** wins.

```text
# TYPE   DATABASE   USER         ADDRESS          METHOD
local    all        postgres                      peer           # OS user 'postgres' only, via the Unix socket
hostssl  shop       shop_app     10.20.0.0/24     scram-sha-256  # application servers, TLS required
hostssl  shop       +analysts    10.30.5.0/24     scram-sha-256  # members of the analysts group role
host     all        all          0.0.0.0/0        reject         # everything else is refused
```

Use `scram-sha-256` (not `md5` or `trust`) and `hostssl` for remote connections; restrict addresses tightly; reload after changes. The `pg_hba_file_rules` view shows how PostgreSQL parsed the file, including errors.

## Common mistakes

- **Leaving defaults** on production servers.
- **`trust` authentication** or `0.0.0.0/0` access to all databases.
- **Raising `max_connections` into the thousands** instead of pooling.
- **Changing many settings at once** without measuring.
- **Forgetting to reload or restart**, then wondering why nothing changed (check `pg_settings.pending_restart`).

## Try it

A reporting user's queries spill sorts to disk and are slow. You don't want to raise `work_mem` for everyone. What do you do?

Possible answer: set it for that role only: `ALTER ROLE reporting SET work_mem = '256MB';` (takes effect at its next login), or have the report session run `SET work_mem = '256MB'` before heavy queries. Confirm with `EXPLAIN (ANALYZE, BUFFERS)` that sorts now happen in memory, and make sure the reporting role has limited concurrent connections.

## Summary

- Settings come from defaults, configuration files, `ALTER SYSTEM`, database and role settings and sessions; their context says whether a restart, reload or session change is needed.
- Review memory, connections, WAL and checkpoints, planner costs, logging and autovacuum first; validate with measurements.
- `pg_hba.conf` controls who connects from where with which method; use SCRAM and TLS, tight address ranges and first-match ordering.

## Key terms

- **postgresql.conf:** The main configuration file.
- **ALTER SYSTEM:** Writes settings to postgresql.auto.conf.
- **Setting context:** When a setting change takes effect.
- **pg_hba.conf:** Host-based authentication rules.
- **SCRAM-SHA-256:** A secure password authentication method.
- **random_page_cost:** The planner's estimated cost of a random page read.
