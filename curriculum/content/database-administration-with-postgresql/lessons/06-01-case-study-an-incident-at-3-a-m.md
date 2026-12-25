---
title: "Case study: an incident at 3 a.m."
module: 6
position: 1
minutes: 45
objectives:
  - Diagnose a production incident
  - Resolve locks, bloat and disk issues
  - Write a post-incident review
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: pg_stat_activity and pg_blocking_pids"
    url: https://www.postgresql.org/docs/16/monitoring-stats.html#MONITORING-PG-STAT-ACTIVITY-VIEW
  - title: "PostgreSQL 16 documentation: Server signaling functions"
    url: https://www.postgresql.org/docs/16/functions-admin.html#FUNCTIONS-ADMIN-SIGNAL
  - title: "Google SRE book: Postmortem culture"
    url: https://sre.google/sre-book/postmortem-culture/
---

## Why this matters

At 03:02 the on-call DBA's phone rings: the checkout API is timing out and the error rate is 40%. Knowing PostgreSQL's internals (modules 1–5) matters most in moments like this, under pressure, when the right three queries find the cause in two minutes and the wrong instinct (restarting the database) loses data in flight and doesn't fix the cause. This lesson walks through a realistic incident, reproduces it, and ends with the post-incident review that stops it happening again.

## The incident

The timeline (reconstructed afterwards):

- **02:58** An engineer investigating a support ticket opens `psql` on production, starts a transaction, updates one row, and is pulled away. The session stays **idle in transaction**, holding a row lock and a lock on the table.
- **03:00** An automatic deployment runs a migration: `ALTER TABLE orders ADD COLUMN note text`. It needs an `ACCESS EXCLUSIVE` lock, so it **waits** for the admin's transaction.
- **03:01** Every new query on `orders`, even simple `SELECT`s, queues **behind the waiting migration** (lock requests are granted in order). Connection pools fill up; the API times out.

## Reproducing and diagnosing it

The script recreates the situation in a lab database and follows the diagnosis an on-call DBA would run:

```python
import subprocess, os, time
env = dict(os.environ, PGHOST="/home/pgrun/db", PGPORT="5433", PGUSER="postgres")
def psql(sql, db="incident_lab"):
    return subprocess.run(["psql", "-X", "-q", "-t", "-A", "-F", " | ", "-d", db, "-c", sql],
                          env=env, capture_output=True, text=True).stdout.strip()
def session(name):   # a long-lived psql session we can feed statements to
    e = dict(env, PGAPPNAME=name)
    return subprocess.Popen(["psql", "-X", "-q", "-d", "incident_lab"], env=e, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True)

psql("DROP DATABASE IF EXISTS incident_lab", "postgres"); psql("CREATE DATABASE incident_lab", "postgres")
psql("CREATE TABLE orders (id int PRIMARY KEY, status text); INSERT INTO orders SELECT g, 'new' FROM generate_series(1, 1000) g;")

# 02:58 a forgotten admin session opens a transaction, touches a row, and goes idle
admin = session("adhoc_admin"); admin.stdin.write("BEGIN; UPDATE orders SET status = 'checked' WHERE id = 1;\n"); admin.stdin.flush()
time.sleep(0.5)
# 03:00 a deployment's migration needs an ACCESS EXCLUSIVE lock and queues behind it
migr = session("deploy_migration"); migr.stdin.write("ALTER TABLE orders ADD COLUMN note text;\n"); migr.stdin.flush()
time.sleep(0.5)
# 03:01 ordinary application queries now queue behind the migration
apps = [session(f"web_{i}") for i in range(3)]
for a in apps: a.stdin.write("SELECT count(*) FROM orders;\n"); a.stdin.flush()
time.sleep(1)

print("step 1: who is waiting?")
print(psql("""SELECT application_name, state, wait_event_type, left(query, 45)
              FROM pg_stat_activity WHERE datname = 'incident_lab' AND application_name <> 'psql' ORDER BY application_name"""))
print("\nstep 2: who blocks whom?")
print(psql("""SELECT a.application_name AS waiting, b.application_name AS blocked_by, b.state AS blocker_state
              FROM pg_stat_activity a CROSS JOIN LATERAL unnest(pg_blocking_pids(a.pid)) AS bp(pid)
              JOIN pg_stat_activity b ON b.pid = bp.pid WHERE a.datname = 'incident_lab' ORDER BY 1, 2"""))
print("\nstep 3: terminate the root blocker (idle in transaction):")
print(psql("""SELECT application_name, pg_terminate_backend(pid) FROM pg_stat_activity
              WHERE datname = 'incident_lab' AND state = 'idle in transaction'"""))
time.sleep(1)
print("\nstep 4: still waiting:", psql("SELECT count(*) FROM pg_stat_activity WHERE datname = 'incident_lab' AND wait_event_type = 'Lock'"))
print("migration applied:", psql("SELECT count(*) FROM information_schema.columns WHERE table_name = 'orders' AND column_name = 'note'") == "1")
for p in [admin, migr] + apps: p.stdin.close(); p.wait()
psql("DROP DATABASE incident_lab", "postgres")
```

```text
step 1: who is waiting?
adhoc_admin | idle in transaction | Client | UPDATE orders SET status = 'checked' WHERE id
deploy_migration | active | Lock | ALTER TABLE orders ADD COLUMN note text;
web_0 | active | Lock | SELECT count(*) FROM orders;
web_1 | active | Lock | SELECT count(*) FROM orders;
web_2 | active | Lock | SELECT count(*) FROM orders;

step 2: who blocks whom?
deploy_migration | adhoc_admin | idle in transaction
web_0 | deploy_migration | active
web_1 | deploy_migration | active
web_2 | deploy_migration | active

step 3: terminate the root blocker (idle in transaction):
adhoc_admin | t

step 4: still waiting: 0
migration applied: True
```

Step 1 shows many sessions waiting on `Lock`; step 2 (`pg_blocking_pids`) reveals the chain: web queries wait for the migration, which waits for an idle-in-transaction session. Terminating that **root blocker** (not the migration, not the web sessions, and not the whole server) released everything within a second, and the migration completed. The engineer's uncommitted update was rolled back, which is acceptable for an abandoned ad hoc change but worth telling them.

## Other common 3 a.m. causes

| Symptom | Likely cause | First checks |
|---|---|---|
| Many sessions waiting on `Lock` | Lock chain, long transaction, migration | `pg_blocking_pids`, `pg_locks` |
| `too many connections` / pool exhaustion | Connection leak, slow queries holding connections | `pg_stat_activity` grouped by state and app |
| Disk full | WAL piling up (failed archiving, inactive slot), bloat, logs | `pg_stat_archiver`, `pg_replication_slots`, `pg_wal` size |
| CPU 100% | New query plan, missing index, runaway report | `pg_stat_statements`, `EXPLAIN` |
| Writes fail with wraparound warnings | Vacuum blocked by old transactions or slots | `age(datfrozenxid)`, oldest `xact_start`, `backend_xmin` |
| Replica lagging | Heavy writes, long standby queries, network | `pg_stat_replication`, `replay_lag` |

Golden rules during an incident: stabilise first (stop the bleeding), change one thing at a time, write down what you do with timestamps, communicate status regularly, and prefer targeted actions (`pg_cancel_backend`, then `pg_terminate_backend` on specific PIDs) over restarts.

## The post-incident review

A **blameless** review focuses on how the system allowed the failure, not on who to blame:

- **Summary and impact**: 11 minutes of checkout errors, about 40% of requests failed.
- **Timeline** with detection and resolution times.
- **Root cause and contributing factors**: ad hoc writes on production; no `idle_in_transaction_session_timeout`; migration without `lock_timeout`; no alert for lock waits.
- **Action items** with owners and dates: set `idle_in_transaction_session_timeout = '5min'` for human roles; require `lock_timeout` in migrations (with retries); read-only roles for investigation; alert on lock waits over 30 seconds; runbook entry "lock chain".

## Common mistakes

- **Restarting PostgreSQL** before diagnosing.
- **Killing the wrong sessions** (the waiters rather than the root blocker).
- **No timeline or notes** during the incident.
- **Blame-focused reviews**, which hide information next time.
- **Action items without owners**, so nothing changes.

## Try it

At 14:00 the database disk alert fires at 92% and rising 1% every 10 minutes. `pg_wal` is 180 GB. What do you check, and what must you not do?

Possible answer: check `pg_stat_archiver` (failing archive command?) and `pg_replication_slots` (an inactive slot retaining WAL, for example from a decommissioned replica or CDC tool). Fix the cause: repair archiving, or after confirming the consumer is gone, drop the inactive slot; consider temporarily extending the disk. Never delete files from `pg_wal` by hand: it corrupts the cluster. Afterwards: alerts on slot lag and archive failures, and `max_slot_wal_keep_size` to cap retention.

## Summary

- Diagnose incidents with `pg_stat_activity`, `pg_blocking_pids`, `pg_locks` and statistics views; find and act on the root cause precisely.
- Lock chains behind waiting DDL, connection exhaustion, disk filled by WAL, plan regressions and wraparound are classic causes.
- Finish with a blameless post-incident review whose action items (timeouts, alerts, permissions, runbooks) prevent a repeat.

## Key terms

- **Idle in transaction:** A session with an open transaction that isn't running a statement.
- **Lock chain:** Sessions waiting on sessions that are themselves waiting.
- **Root blocker:** The session at the head of a lock chain.
- **pg_terminate_backend:** Function ending a session and rolling back its transaction.
- **Blameless post-incident review:** Analysis focused on systems and improvements, not blame.
