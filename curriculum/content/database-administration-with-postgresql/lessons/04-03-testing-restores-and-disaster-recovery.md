---
title: Testing restores and disaster recovery
module: 4
position: 3
minutes: 35
objectives:
  - Test restores regularly
  - Define RPO and RTO for databases
  - Plan for disasters
skills: [database-backup-recovery]
sources:
  - title: "GitLab (2017): Postmortem of database outage of January 31"
    url: https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/
  - title: "PostgreSQL 16 documentation: amcheck"
    url: https://www.postgresql.org/docs/16/amcheck.html
  - title: "pgBackRest: verify and restore commands"
    url: https://pgbackrest.org/command.html
---

## Why this matters

During GitLab's 2017 incident, the team discovered that their regular backups had been failing silently (a version mismatch meant `pg_dump` produced nothing useful), and recovery relied on a staging snapshot taken six hours earlier, by luck. The lesson is universal: **a backup you haven't restored is a hope, not a backup**. Regular, automated restore tests prove that backups exist, are complete and can be restored within the time the business needs.

## RPO and RTO for databases

- **RPO** (recovery point objective): how much data loss is acceptable. Nightly dumps: up to 24 hours. WAL archiving: seconds to minutes. Synchronous replication: zero for committed transactions (lesson 5.1).
- **RTO** (recovery time objective): how long recovery may take: restore copy time, WAL replay, verification, application reconnection.
- Agree them with the business per database (payments versus an internal wiki), then design backup frequency, tooling and replication to meet them, and **measure** actual RPO and RTO in tests.

## Automated restore verification

A restore test should: restore the latest backup to an isolated server, check it starts, compare row counts or checksums with expectations, run integrity checks (`amcheck` for indexes, application smoke queries), record timings, and alert on failure.

```python
import subprocess, os, time
env = dict(os.environ, PGHOST="/home/pgrun/db", PGPORT="5433", PGUSER="postgres")
run = lambda *a: subprocess.run(a, env=env, capture_output=True, text=True, check=True).stdout
psql = lambda db, sql: run("psql", "-X", "-q", "-t", "-A", "-d", db, "-c", sql).strip()

for db in ("prod_sim", "restore_test"): psql("postgres", f"DROP DATABASE IF EXISTS {db}")
psql("postgres", "CREATE DATABASE prod_sim")
psql("prod_sim", """CREATE TABLE accounts (id int PRIMARY KEY, owner text, balance numeric);
                    CREATE INDEX ON accounts (owner);
                    INSERT INTO accounts SELECT g, 'owner ' || (g % 5000), g % 10000 FROM generate_series(1, 300000) g;""")
expected = psql("prod_sim", "SELECT count(*) || ' rows, balance sum ' || sum(balance) FROM accounts")

t0 = time.perf_counter(); run("pg_dump", "-d", "prod_sim", "-Fc", "-f", "/tmp/nightly.dump"); t_dump = time.perf_counter() - t0
t0 = time.perf_counter()
psql("postgres", "CREATE DATABASE restore_test")
run("pg_restore", "-d", "restore_test", "-j", "2", "/tmp/nightly.dump")
t_restore = time.perf_counter() - t0
got = psql("restore_test", "SELECT count(*) || ' rows, balance sum ' || sum(balance) FROM accounts")
psql("restore_test", "CREATE EXTENSION IF NOT EXISTS amcheck")
idx_ok = psql("restore_test", "SELECT count(*) FROM (SELECT bt_index_check(c.oid) FROM pg_index i JOIN pg_class c ON c.oid = i.indexrelid "
                               "JOIN pg_am a ON a.oid = c.relam WHERE a.amname = 'btree' AND c.relnamespace = 'public'::regnamespace) s")
print(f"expected: {expected}\nrestored: {got}\nmatch: {expected == got}")
print(f"B-tree indexes verified by amcheck: {idx_ok}")
print(f"dump {t_dump:.2f} s, restore {t_restore:.2f} s -> scale with data size to estimate RTO (and test at full size)")
for db in ("prod_sim", "restore_test"): psql("postgres", f"DROP DATABASE {db}")
os.remove("/tmp/nightly.dump")
```

```text
expected: 300000 rows, balance sum 1499850000
restored: 300000 rows, balance sum 1499850000
match: True
B-tree indexes verified by amcheck: 2
dump 0.15 s, restore 0.40 s -> scale with data size to estimate RTO (and test at full size)
```

Run such a job automatically (daily or weekly) against real backups at full size, publish the result and the measured restore time, and alert when it fails or the time exceeds the RTO.

## Disaster recovery planning

Plan for different scenarios: accidental deletion (PITR to before the mistake), server failure (fail over to a replica), corruption (restore and replay WAL; verify with `amcheck`), ransomware or account compromise (immutable backups in a separate account), and region loss (backups and replicas in another region). Write a **runbook** for each: who decides, which commands, how to verify, how to switch applications, how to communicate. Rehearse in **game days** and time them.

## Common mistakes

- **Never testing restores.**
- **Tests on tiny samples** that hide full-size restore times.
- **Checking only that the restore command succeeded**, not the data.
- **Runbooks that nobody has followed.**
- **Single location for all backups.**

## Try it

The business says the order database may lose at most 1 minute of data and must be back within 30 minutes. Your current setup: nightly pg_dump (restore takes 3 hours). What do you change?

Possible answer: RPO 1 minute needs continuous WAL archiving (with `archive_timeout` ≤ 60 s) or streaming to a backup server (pgBackRest or Barman), ideally plus a replica; RTO 30 minutes rules out a 3-hour dump restore: use a streaming replica for failover (minutes), with physical backups plus WAL for PITR, and incremental base backups so restores are fast. Then prove both numbers in a timed restore and failover test.

## Summary

- Untested backups are hopes: automate restores to isolated servers, verify data and indexes, record timings and alert on failure.
- Agree RPO and RTO per database and design backups, archiving and replication to meet them; measure them in tests.
- Plan and rehearse disaster scenarios with runbooks, including deletion, failure, corruption, ransomware and region loss.

## Key terms

- **Restore test:** Restoring a backup to prove it works.
- **RPO / RTO:** Acceptable data loss / downtime.
- **amcheck:** Extension verifying index integrity.
- **Game day:** A planned exercise rehearsing failures.
- **Immutable backup:** A backup that can't be altered or deleted for a period.
