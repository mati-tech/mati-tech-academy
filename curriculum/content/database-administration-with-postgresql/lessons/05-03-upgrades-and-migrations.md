---
title: Upgrades and migrations
module: 5
position: 3
minutes: 40
objectives:
  - Upgrade major versions with pg_upgrade
  - Migrate with logical replication
  - Change schemas without downtime
skills: [database-high-availability]
sources:
  - title: "PostgreSQL 16 documentation: Upgrading a PostgreSQL cluster"
    url: https://www.postgresql.org/docs/16/upgrading.html
  - title: "PostgreSQL 16 documentation: pg_upgrade"
    url: https://www.postgresql.org/docs/16/pgupgrade.html
  - title: "PostgreSQL versioning policy"
    url: https://www.postgresql.org/support/versioning/
---

## Why this matters

PostgreSQL releases a major version every year and supports each for five years; minor releases with security and bug fixes come every quarter. Running unsupported versions means unpatched vulnerabilities and missed performance improvements, but upgrades and schema changes are where many outages happen: a migration that locks a busy table for ten minutes, an upgrade that takes longer than planned, extensions that don't exist for the new version. Planning these changes is a core DBA responsibility.

## Version types

- **Minor upgrades** (16.4 → 16.5): replace binaries and restart; no data format change. Apply promptly (read the release notes: sometimes a reindex is recommended).
- **Major upgrades** (15 → 16 → 17): the on-disk format may change, so data must be converted or copied.

```sql
SELECT current_setting('server_version') AS version, current_setting('server_version_num')::int / 10000 AS major;
```

```text
                version                | major 
---------------------------------------+-------
 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1) |    16
(1 row)
```

## Major upgrade methods

| Method | Downtime | Notes |
|---|---|---|
| **pg_dump / pg_restore** | Long (proportional to size) | Simplest, works across any versions and platforms |
| **pg_upgrade** (`--link` or `--clone`) | Minutes, even for large databases | In place; run `--check` first; re-run `ANALYZE` (vacuumdb --analyze-in-stages) afterwards; standbys need re-cloning or rsync procedure |
| **Logical replication** | Seconds (switchover) | Replicate from old to new version, then switch applications; sequences and DDL need care |
| Managed services | Varies | Provider tooling, often pg_upgrade or blue/green based on logical replication |

A typical `pg_upgrade` run (on the database server, as the postgres OS user):

```text
pg_upgrade --check  -b /usr/lib/postgresql/16/bin -B /usr/lib/postgresql/17/bin \
           -d /var/lib/postgresql/16/main -D /var/lib/postgresql/17/main
pg_upgrade --link   -b ... -B ... -d ... -D ...          # after stopping both servers
vacuumdb --all --analyze-in-stages                         # rebuild planner statistics
```

Always: take a backup, rehearse on a copy of production, check extensions (`pg_available_extensions` on the new version), test the application, and have a rollback plan (with `--link`, the old cluster can't be used after the new one starts; keep backups or use `--clone`/copy mode).

## Zero-downtime schema changes

Schema migrations take locks (lesson 3.3). Safer patterns:

```sql
CREATE TABLE customers (id int PRIMARY KEY, email text);
INSERT INTO customers SELECT g, 'user' || g || '@example.com' FROM generate_series(1, 200000) g;

SET lock_timeout = '2s';                                    -- fail fast instead of queueing behind long transactions
\timing on
ALTER TABLE customers ADD COLUMN status text NOT NULL DEFAULT 'active';   -- instant since PostgreSQL 11 (no rewrite)
\timing off
SELECT attname, atthasmissing FROM pg_attribute WHERE attrelid = 'customers'::regclass AND attname = 'status';

CREATE INDEX CONCURRENTLY customers_email_idx ON customers (email);       -- doesn't block writes
ALTER TABLE customers ADD CONSTRAINT email_has_at CHECK (email LIKE '%@%') NOT VALID;   -- instant: checks new rows only
ALTER TABLE customers VALIDATE CONSTRAINT email_has_at;                  -- checks old rows without blocking writes
SELECT conname, convalidated FROM pg_constraint WHERE conrelid = 'customers'::regclass AND contype = 'c';
```

```text
Time: 0.658 ms
 attname | atthasmissing 
---------+---------------
 status  | t
(1 row)

   conname    | convalidated 
--------------+--------------
 email_has_at | t
(1 row)
```

Adding a column with a constant default didn't rewrite 200,000 rows (`atthasmissing` means the default is stored once in the catalogue); the index was built concurrently; the constraint was added instantly and validated separately. Other patterns: add new columns, backfill in batches, switch reads and writes in application releases, and drop old columns later (**expand and contract**); rename via views or two-phase changes; never run a long `UPDATE` of a whole big table in one transaction.

## Common mistakes

- **Staying on unsupported versions.**
- **Upgrading without a rehearsal** on production-sized data.
- **Forgetting `ANALYZE` after pg_upgrade** (bad plans until statistics return).
- **Migrations without `lock_timeout`**, causing pile-ups.
- **Changing types or adding volatile defaults** that rewrite large tables during peak hours.

## Try it

You must rename the column `users.fullname` to `display_name` in a service deployed continuously with zero downtime. How?

Possible answer: expand and contract: (1) add `display_name`, and write to both columns (application or trigger); (2) backfill `display_name` from `fullname` in batches; (3) deploy code reading `display_name`; (4) stop writing `fullname`; (5) after a safe period, drop `fullname`. Each step is backwards compatible, so old and new application versions work during rolling deploys. (A plain `RENAME COLUMN` is instant for the database but breaks running application versions.)

## Summary

- Apply minor releases promptly; plan major upgrades with pg_dump/restore, pg_upgrade or logical replication, rehearsed with backups and rollback plans.
- After pg_upgrade, rebuild statistics; check extensions and standbys.
- Change schemas safely with lock timeouts, instant column defaults, concurrent index builds, NOT VALID constraints and expand-and-contract migrations.

## Key terms

- **Major / minor version:** Format-changing annual release / quarterly bug-fix release.
- **pg_upgrade:** Tool for fast in-place major upgrades.
- **Logical replication:** Row-level replication between versions or databases.
- **Expand and contract:** Backwards-compatible multi-step schema changes.
- **NOT VALID constraint:** A constraint enforced for new rows before validating old ones.
- **CREATE INDEX CONCURRENTLY:** Building an index without blocking writes.
