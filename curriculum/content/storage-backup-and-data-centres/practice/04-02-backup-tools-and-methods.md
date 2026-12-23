---
title: Implement backups for a server
kind: homework
submit: [link, text]
points: 20
minutes: 300
---

## Task

For a Linux VM running PostgreSQL (or MySQL) and a directory of files:

1. Configure database backups with a native tool (pgBackRest, Barman or `pg_basebackup` + WAL archiving; or XtraBackup for MySQL) enabling point-in-time recovery.
2. Configure file backups with restic, BorgBackup or Kopia to two destinations: a local repository and an S3-compatible bucket with Object Lock.
3. Encrypt backups, store keys safely (and document where the offline copy lives), and apply a GFS retention policy.
4. Monitor backup jobs and alert on failure or missing runs.
5. Demonstrate point-in-time recovery to just before an accidental `DELETE`, and a file restore, with verification.

## What to hand in

A link to scripts and configuration (no secrets) and a text answer with restore evidence and timings.

## How it's graded

| Criterion | Points |
| --- | --- |
| Database backup with PITR | 5 |
| File backups to two destinations with immutability | 5 |
| Encryption, keys and retention | 4 |
| Monitoring | 2 |
| Verified restores with timings | 4 |
