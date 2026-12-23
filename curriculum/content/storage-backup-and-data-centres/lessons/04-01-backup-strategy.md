---
title: Backup strategy
module: 4
position: 1
minutes: 30
objectives:
  - Apply the 3-2-1 rule
  - Choose full, incremental and differential backups
  - Design retention schedules
skills: [backup-recovery]
sources:
  - title: "Wikipedia: Backup"
    url: https://en.wikipedia.org/wiki/Backup
  - title: "NIST SP 800-34 Rev. 1: Contingency Planning Guide"
    url: https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final
  - title: "Wikipedia: Backup rotation scheme (grandfather-father-son)"
    url: https://en.wikipedia.org/wiki/Backup_rotation_scheme
---

## Why this matters

A backup strategy answers: what is backed up, how often, where the copies go, how long they're kept, and how you know they work. Without explicit answers, organisations discover gaps during a crisis: the database wasn't included, backups stopped months ago, or all copies were in the same building as the fire.

## The 3-2-1 rule (and 3-2-1-1-0)

- **3** copies of the data (the original plus two backups),
- on **2** different types of media or systems,
- with **1** copy off-site.

The modern extension **3-2-1-1-0** adds **1** copy that is offline, air-gapped or immutable (lesson 4.3) and **0** errors in verified restore tests.

## What to back up

Inventory everything that would hurt to lose: databases, file shares, VMs, configurations (network devices, firewalls, infrastructure as code), identity systems (Active Directory, Keycloak), secrets stores (with care), SaaS data (Microsoft 365, Google Workspace, CRM), source code repositories and CI configuration, and documentation needed during recovery (runbooks, contacts, licence keys) kept somewhere reachable when primary systems are down.

## Backup types

| Type | Contains | Backup speed and size | Restore |
|---|---|---|---|
| **Full** | Everything | Slowest, largest | Simplest: one set |
| **Incremental** | Changes since the **last backup of any type** | Fastest, smallest | Needs the full plus every incremental since |
| **Differential** | Changes since the **last full** | Grows each day until the next full | Needs the full plus the latest differential |
| **Synthetic full** | A full assembled from previous full + incrementals on the backup system | No load on the source | Simple |
| **Forever incremental** (deduplicating tools) | Only new chunks, every backup is a restorable point | Small | Any point, tool reassembles |

Databases add **continuous** options: transaction log/WAL archiving enables **point-in-time recovery** (restore to 14:32:05 just before the bad `DELETE`).

## Retention

A common scheme is **grandfather–father–son** (GFS): keep daily backups for some days, weekly for some weeks, monthly for some months, and yearly as required:

```python
from datetime import date, timedelta

def gfs_keep(backups, today, daily=7, weekly=4, monthly=12):
    keep = set()
    keep |= {b for b in backups if (today - b).days < daily}
    sundays = sorted({b for b in backups if b.weekday() == 6}, reverse=True)
    keep |= set(sundays[:weekly])
    month_ends = sorted({max(x for x in backups if (x.year, x.month) == (b.year, b.month)) for b in backups}, reverse=True)
    keep |= set(month_ends[:monthly])
    return sorted(keep)

today = date(2026, 12, 23)
backups = [today - timedelta(days=i) for i in range(400)]          # one nightly backup for 400 days
kept = gfs_keep(backups, today)
print(f"{len(backups)} nightly backups -> keep {len(kept)}")
print("oldest kept:", kept[0], "| most recent 10 kept:", ", ".join(d.strftime('%m-%d') for d in kept[-10:]))
```

```text
400 nightly backups -> keep 21
oldest kept: 2026-01-31 | most recent 10 kept: 11-30, 12-06, 12-13, 12-17, 12-18, 12-19, 12-20, 12-21, 12-22, 12-23
```

Retention depends on **business and legal needs**: how far back might you discover a problem (corruption noticed after three weeks needs backups older than three weeks), legal holds, accounting and tax rules, and privacy law (personal data should not be kept longer than necessary; deletion requests may need to be honoured in backups by expiry).

## Documenting the strategy

For each system record: owner, data classification, backup type and frequency, destination(s), encryption, retention, RPO/RTO (module 5), monitoring, and the last successful restore test. Review when systems change.

## Common mistakes

- **All copies in one place** (same building, same cloud account).
- **Unknown coverage**: new systems never added to backups.
- **Retention too short** to recover from slowly discovered corruption or ransomware dwell time.
- **Long incremental chains** that fail if one link is damaged.
- **Backups of data but not of the knowledge to restore** (runbooks, keys, licences).

## Try it

Design a backup strategy for a 20-person design studio: a NAS with 6 TB of project files, a PostgreSQL database for their project tracking app, and Microsoft 365 mailboxes.

Possible answer: NAS: hourly snapshots kept 48 hours (fast undo), nightly backups to a second local NAS or USB rotation, and nightly encrypted off-site backups to S3-compatible storage with Object Lock (35 days daily, 12 weekly, 12 monthly). PostgreSQL: nightly `pg_dump` plus WAL archiving for point-in-time recovery, copied off-site with the same retention. Microsoft 365: a third-party M365 backup service with its own retention. Document owners, retention and restore steps; monitor all jobs; test a file restore monthly and a full database restore quarterly. That meets 3-2-1-1-0.

## Summary

- Follow 3-2-1 (and 3-2-1-1-0): three copies, two media, one off-site, one immutable/offline, zero restore errors.
- Choose full, incremental, differential, synthetic or forever-incremental backups, plus log archiving for databases.
- Set retention (GFS and legal needs), inventory everything including SaaS and recovery knowledge, and document the strategy.

## Key terms

- **3-2-1 rule:** Three copies, two media types, one off-site.
- **Full / incremental / differential backup:** Everything / changes since last backup / changes since last full.
- **Point-in-time recovery:** Restoring a database to a specific moment using logs.
- **Retention:** How long backups are kept.
- **GFS:** Grandfather–father–son retention scheme.
