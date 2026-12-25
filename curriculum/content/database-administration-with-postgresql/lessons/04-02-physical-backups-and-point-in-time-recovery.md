---
title: Physical backups and point-in-time recovery
module: 4
position: 2
minutes: 45
objectives:
  - Take base backups
  - Archive WAL for PITR
  - Recover to a point in time
skills: [database-backup-recovery]
sources:
  - title: "PostgreSQL 16 documentation: Continuous archiving and point-in-time recovery"
    url: https://www.postgresql.org/docs/16/continuous-archiving.html
  - title: "pgBackRest user guide"
    url: https://pgbackrest.org/user-guide.html
  - title: "Barman documentation"
    url: https://docs.pgbarman.org/
---

## Why this matters

A nightly dump can lose a whole day of data and can take hours to restore. **Physical backups** copy the database files themselves, and combined with **continuous WAL archiving** they let you restore the database to **any moment**: "just before 15:20, when the table was dropped". This is how serious production systems are protected, and what managed services do behind their "point-in-time restore" buttons.

## How it works

1. **Base backup**: a copy of the data directory taken while the server runs (`pg_basebackup`, or tools like pgBackRest, Barman, WAL-G), consistent thanks to WAL.
2. **WAL archiving**: every completed WAL segment (16 MB by default) is copied to safe storage by `archive_command` (or `archive_library`).
3. **Recovery**: restore the base backup, give PostgreSQL a `restore_command` to fetch archived WAL and a **recovery target** (time, transaction, LSN or named restore point), and start it; it replays WAL up to the target and then opens for use on a new **timeline**.

The **recovery point objective (RPO)** is determined by how quickly WAL reaches the archive (seconds, or set `archive_timeout`); the **recovery time objective (RTO)** by base backup restore time plus WAL replay time.

## A complete point-in-time recovery

The script below builds a throwaway PostgreSQL cluster with archiving on, takes a base backup, adds data, notes the time, then "accidentally" drops a table, and recovers a new server to the moment before the drop:

```python
import subprocess, time, os, textwrap
B = "/usr/lib/postgresql/16/bin"
def sh(cmd, check=True):
    r = subprocess.run(["su", "pgrun", "-s", "/bin/bash", "-c", cmd], capture_output=True, text=True)
    if check and r.returncode: raise SystemExit(r.stdout + r.stderr)
    return r.stdout.strip()
W = "/home/pgrun/pitr"
sh(f"rm -rf {W}; mkdir -p {W}/archive")
sh(f"{B}/initdb -D {W}/primary -U postgres --auth=trust >/dev/null")
sh(f"""cat >> {W}/primary/postgresql.conf <<'X'
port = 5440
unix_socket_directories = '{W}'
wal_level = replica
archive_mode = on
archive_command = 'test ! -f {W}/archive/%f && cp %p {W}/archive/%f'
X""")
sh(f"{B}/pg_ctl -D {W}/primary -l {W}/primary.log -w start >/dev/null")
psql = lambda sql, port=5440: sh(f"{B}/psql -X -q -t -A -h {W} -p {port} -U postgres -d postgres -c \"{sql}\"")
psql("CREATE TABLE payments (id int PRIMARY KEY, amount numeric)")
psql("INSERT INTO payments SELECT g, g * 10 FROM generate_series(1, 1000) g")
sh(f"{B}/pg_basebackup -h {W} -p 5440 -U postgres -D {W}/base -Ft -z -X fetch")
print("base backup files:", ", ".join(sh(f"ls {W}/base").split()))
psql("INSERT INTO payments SELECT g, g * 10 FROM generate_series(1001, 1500) g")
good_time = psql("SELECT now()")
time.sleep(1)
psql("DROP TABLE payments")
psql("SELECT pg_switch_wal()")
time.sleep(2)
print("archived WAL segments:", len(os.listdir(f"{W}/archive")))
sh(f"{B}/pg_ctl -D {W}/primary -m fast stop >/dev/null")
sh(f"mkdir -p {W}/restored && chmod 700 {W}/restored && tar -xzf {W}/base/base.tar.gz -C {W}/restored")
sh(f"""cat >> {W}/restored/postgresql.conf <<'X'
port = 5441
restore_command = 'cp {W}/archive/%f %p'
recovery_target_time = '{good_time}'
recovery_target_action = 'promote'
X
touch {W}/restored/recovery.signal""")
sh(f"{B}/pg_ctl -D {W}/restored -l {W}/restored.log -w start >/dev/null")
time.sleep(2)
print("rows after point-in-time recovery:", psql("SELECT count(*) FROM payments", 5441))
print(sh(f"grep -E 'recovery stopping|redo done|selected new timeline' {W}/restored.log | sed 's/^.*LOG: *//'"))
sh(f"{B}/pg_ctl -D {W}/restored -m fast stop >/dev/null; rm -rf {W}")
```

```text
base backup files: backup_manifest, base.tar.gz
archived WAL segments: 4
rows after point-in-time recovery: 1500
recovery stopping before commit of transaction 733, time 2026-12-25 11:49:44.820099+03
redo done at 0/301F430 system usage: CPU: user: 0.00 s, system: 0.00 s, elapsed: 0.02 s
selected new timeline ID: 2
```

The recovered server has all 1,500 rows: the 1,000 in the base backup plus the 500 inserted afterwards, replayed from archived WAL, and recovery stopped just before the transaction that dropped the table. It then started a new timeline (2), so its future WAL can't be confused with the original server's history.

## Production tooling

Hand-written `archive_command`s are fragile (no retries, compression, encryption or verification). Use a dedicated tool:

| Tool | Highlights |
|---|---|
| **pgBackRest** | Full, differential and incremental backups, parallelism, compression, encryption, S3/GCS/Azure, verification, async archiving |
| **Barman** | Centralised backup server for many PostgreSQL servers, streaming WAL |
| **WAL-G** | Cloud-native archiving and backups, delta backups |
| **Managed services** | Built-in PITR within a retention window (check how long and test it) |

Back up to storage in a different location or account (ransomware and region failures), with immutability where available, and monitor `pg_stat_archiver` for failures: an archive that silently stopped two weeks ago means no PITR beyond that point.

## Common mistakes

- **No WAL archiving**, so recovery is only to the last base backup.
- **Archive failures not monitored** (WAL then piles up in `pg_wal` and fills the disk).
- **Archives on the same server or account** as the database.
- **Never practising recovery** (lesson 4.3).
- **Wrong recovery target**, replaying past the mistake.

## Try it

Your base backups run every Sunday and WAL is archived continuously. On Thursday at 11:42 a bad deployment corrupts customer records. What's your recovery plan and how long might it take?

Possible answer: restore Sunday's base backup to a new server, configure `restore_command` and `recovery_target_time = '... 11:41:00'` (just before the deployment, confirmed from deployment logs), and replay four days of WAL. Restore time ≈ base backup copy time plus WAL replay (which can be hours for busy databases): more frequent base backups (daily, or incremental with pgBackRest) shorten this. Then extract the correct customer records (or switch over if the whole database must go back) and reconcile changes made after 11:42.

## Summary

- Physical backups copy data files; continuous WAL archiving enables point-in-time recovery to any moment.
- Recovery restores a base backup, replays archived WAL to a target and opens on a new timeline.
- Use pgBackRest, Barman, WAL-G or managed PITR, store archives off-site, monitor archiving and practise recovery.

## Key terms

- **Physical backup:** A copy of the database files.
- **Base backup:** A consistent physical backup taken while running.
- **WAL archiving:** Continuously copying completed WAL segments.
- **Point-in-time recovery (PITR):** Restoring to a specific moment.
- **Recovery target:** The time, transaction or LSN where replay stops.
- **Timeline:** A branch of WAL history created by recovery.
