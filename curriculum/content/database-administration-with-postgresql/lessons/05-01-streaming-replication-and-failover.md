---
title: Streaming replication and failover
module: 5
position: 1
minutes: 45
objectives:
  - Set up streaming replication
  - Monitor replication lag
  - Plan failover with tools like Patroni
skills: [database-high-availability]
sources:
  - title: "PostgreSQL 16 documentation: High availability, load balancing and replication"
    url: https://www.postgresql.org/docs/16/high-availability.html
  - title: "Patroni documentation"
    url: https://patroni.readthedocs.io/
  - title: "PostgreSQL 16 documentation: Monitoring replication (pg_stat_replication)"
    url: https://www.postgresql.org/docs/16/monitoring-stats.html#MONITORING-PG-STAT-REPLICATION-VIEW
---

## Why this matters

A single database server is a single point of failure: hardware dies, kernels panic, data centres lose power. **Streaming replication** keeps one or more **standby** servers continuously up to date by shipping WAL from the **primary** as it's written. If the primary fails, a standby can be **promoted** in seconds to minutes instead of restoring backups for hours. Standbys can also serve read-only queries, offloading reports and analytics. Nearly every production PostgreSQL deployment, self-managed or managed, uses it.

## How it works

- The standby starts from a base backup of the primary, then connects with a **WAL receiver**; the primary's **WAL sender** streams changes, which the standby replays continuously.
- **Asynchronous** (default): the primary commits without waiting for the standby; a failover may lose the last fraction of a second of commits.
- **Synchronous** (`synchronous_standby_names`, `synchronous_commit`): commits wait until a standby confirms; zero data loss for committed transactions, at the cost of commit latency and availability if the standby is down (configure several candidates).
- **Replication slots** stop the primary from removing WAL a standby still needs (but an abandoned slot can fill the primary's disk: monitor them).
- **Hot standby** lets standbys run read-only queries.

## Building, checking and failing over a standby

This script creates a throwaway primary, clones it into a streaming standby with `pg_basebackup -R`, checks replication, simulates a primary crash and promotes the standby:

```python
import subprocess, time
B = "/usr/lib/postgresql/16/bin"; W = "/home/pgrun/repl"
def sh(cmd, check=True):
    r = subprocess.run(["su", "pgrun", "-s", "/bin/bash", "-c", cmd], capture_output=True, text=True)
    if check and r.returncode: raise SystemExit(r.stdout + r.stderr)
    return r.stdout.strip() + r.stderr.strip()
def psql(sql, port):
    return sh(f"{B}/psql -X -q -t -A -F ' | ' -h {W} -p {port} -U postgres -d postgres -c \"{sql}\"", check=False)

sh(f"rm -rf {W}; mkdir -p {W}")
sh(f"{B}/initdb -D {W}/primary -U postgres --auth=trust >/dev/null")
sh(f"printf \"port = 5450\\nunix_socket_directories = '{W}'\\nwal_level = replica\\n\" >> {W}/primary/postgresql.conf")
sh(f"{B}/pg_ctl -D {W}/primary -l {W}/primary.log -w start >/dev/null")
psql("CREATE TABLE orders (id int PRIMARY KEY, total numeric); INSERT INTO orders SELECT g, g FROM generate_series(1, 10000) g;", 5450)

# clone the primary into a standby; -R writes primary_conninfo and standby.signal
sh(f"{B}/pg_basebackup -h {W} -p 5450 -U postgres -D {W}/standby -X stream -R")
sh(f"printf \"port = 5451\\n\" >> {W}/standby/postgresql.conf")
sh(f"{B}/pg_ctl -D {W}/standby -l {W}/standby.log -w start >/dev/null")
time.sleep(1)
print("primary sees:", psql("SELECT application_name, state, sync_state FROM pg_stat_replication", 5450))
print("standby in recovery (read-only)?", psql("SELECT pg_is_in_recovery()", 5451))

psql("INSERT INTO orders SELECT g, g FROM generate_series(10001, 60000) g", 5450)
time.sleep(1)
print("rows on standby after new inserts on primary:", psql("SELECT count(*) FROM orders", 5451))
print("lag in bytes (primary view):", psql("SELECT pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) FROM pg_stat_replication", 5450))
print("write attempt on standby:", psql("INSERT INTO orders VALUES (0, 0)", 5451).split("\n")[0])

# failover: the primary 'fails', the standby is promoted
sh(f"{B}/pg_ctl -D {W}/primary -m immediate stop >/dev/null")
sh(f"{B}/pg_ctl -D {W}/standby promote -w >/dev/null")
print("after promotion, in recovery?", psql("SELECT pg_is_in_recovery()", 5451))
print("new primary accepts writes:", psql("INSERT INTO orders VALUES (0, 0) RETURNING id", 5451))
sh(f"{B}/pg_ctl -D {W}/standby -m fast stop >/dev/null; rm -rf {W}")
```

```text
primary sees: walreceiver | streaming | async
standby in recovery (read-only)? t
rows on standby after new inserts on primary: 60000
lag in bytes (primary view): 0
write attempt on standby: ERROR:  cannot execute INSERT in a read-only transaction
after promotion, in recovery? f
new primary accepts writes: 0
```

The primary reports the standby as `streaming` and `async`; new rows appear on the standby within a second; writes are rejected there because it's read-only; after the primary "crashes", promotion turns the standby into a writable primary. In production, applications must then be pointed at the new primary (a virtual IP, DNS, a proxy such as HAProxy or PgBouncer, or multi-host connection strings with `target_session_attrs=read-write`).

## Monitoring replication

- On the primary: `pg_stat_replication` (state, sent/write/flush/replay LSNs, `write_lag`, `flush_lag`, `replay_lag`), `pg_replication_slots` (active? retained WAL?).
- On a standby: `pg_stat_wal_receiver`, `pg_last_xact_replay_timestamp()` (how far behind in time).
- Alert on lag in bytes and seconds, disconnected standbys and inactive slots.
- Long queries on standbys can conflict with replay (`max_standby_streaming_delay`, `hot_standby_feedback`): trade-offs between query cancellations, replication delay and primary bloat.

## Automatic failover

Manual promotion is fine for small systems; production clusters use a manager that detects failure, elects a new primary safely and prevents **split brain** (two primaries accepting writes):

- **Patroni** (with etcd, Consul or ZooKeeper for consensus) is the most widely used; also repmgr, pg_auto_failover, Stolon, and Kubernetes operators (CloudNativePG, Zalando, Crunchy).
- Managed services provide failover built in (Multi-AZ deployments).
- Rehearse failovers regularly; measure how long applications are affected.

Replication is **not a backup**: a `DROP TABLE` replicates to every standby within milliseconds. Keep backups and PITR (module 4).

## Common mistakes

- **Treating replicas as backups.**
- **Unmonitored replication slots** filling the primary's disk.
- **Synchronous replication with a single standby**, so the primary stops committing when it fails.
- **No fencing**, risking split brain after a network partition.
- **Applications hard-coded** to one server's address.

## Try it

An e-commerce company wants zero data loss for orders and less than a minute of downtime if a server fails, across two data centres. Sketch the setup.

Possible answer: a primary in data centre A, a synchronous standby in A (or a quorum `ANY 1 (standby_a2, standby_b1)` so one standby failure doesn't block commits), and an asynchronous or quorum standby in data centre B; Patroni with an etcd cluster spanning three locations to elect leaders and avoid split brain; applications connecting through HAProxy/PgBouncer or `target_session_attrs=read-write`; backups and WAL archiving to object storage in a third location; quarterly failover drills.

## Summary

- Streaming replication ships WAL from primary to standbys; asynchronous is fast with a small loss window, synchronous gives zero loss at a latency and availability cost.
- Monitor lag and replication slots; standbys serve reads; promotion turns a standby into a primary.
- Use Patroni or managed failover to automate safely and avoid split brain; replicas never replace backups.

## Key terms

- **Primary / standby:** The writable server / a replica replaying its WAL.
- **Streaming replication:** Continuous WAL shipping over a connection.
- **Synchronous replication:** Commits wait for standby confirmation.
- **Replication slot:** Retains WAL needed by a consumer.
- **Promotion:** Turning a standby into a primary.
- **Split brain:** Two servers acting as primary at once.
