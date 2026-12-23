---
title: Backup tools and methods
module: 4
position: 2
minutes: 35
objectives:
  - Back up files, databases and virtual machines consistently
  - Use deduplicating backup tools
  - Encrypt and verify backups
skills: [backup-recovery]
sources:
  - title: "restic documentation"
    url: https://restic.readthedocs.io/
  - title: "PostgreSQL documentation: Backup and Restore"
    url: https://www.postgresql.org/docs/current/backup.html
  - title: "GNU tar manual: incremental dumps"
    url: https://www.gnu.org/software/tar/manual/html_node/Incremental-Dumps.html
---

## Why this matters

A backup is only useful if it's **consistent** (restorable into a working state), **complete**, **protected** (encrypted, out of reach of attackers) and **verified**. Copying the files of a running database, for example, may produce a backup that won't start. Different kinds of data need different methods.

## Files: incremental archives with verification

GNU tar can make incremental backups using a snapshot file that records what was already saved:

```bash
# file: tar_incremental.sh
set -e
mkdir -p data/projects backup
echo "contract v1" > data/projects/contract.txt
echo "logo" > data/projects/logo.svg
tar --listed-incremental=backup/state.snar -czf backup/full.tar.gz -C data .          # level 0 (full)
echo "contract v2" > data/projects/contract.txt                                       # changes during the week
echo "invoice 1043" > data/projects/invoice-1043.txt
rm data/projects/logo.svg
cp backup/state.snar backup/state-1.snar
tar --listed-incremental=backup/state-1.snar -czf backup/incr1.tar.gz -C data .       # level 1 (changes only)
echo "--- contents of the incremental:"; tar -tzf backup/incr1.tar.gz | grep -v '/$'
( cd backup && sha256sum full.tar.gz incr1.tar.gz > SHA256SUMS && sha256sum -c SHA256SUMS )
echo "--- restore full, then incremental, into a clean directory:"
mkdir restore
tar --listed-incremental=/dev/null -xzf backup/full.tar.gz -C restore
tar --listed-incremental=/dev/null -xzf backup/incr1.tar.gz -C restore
find restore -type f | sort; echo "contract: $(cat restore/projects/contract.txt)"
diff -r data restore && echo "restore matches the live data"
```

```text
--- contents of the incremental:
./projects/contract.txt
./projects/invoice-1043.txt
full.tar.gz: OK
incr1.tar.gz: OK
--- restore full, then incremental, into a clean directory:
restore/projects/contract.txt
restore/projects/invoice-1043.txt
contract: contract v2
restore matches the live data
```

The incremental contains only the changed and new files, and on restore it also **removes** the file deleted during the week (tar records directory contents), giving an exact copy of the state at backup time. Checksums detect corruption of the backup files themselves.

## Deduplicating backup tools

Modern tools such as **restic**, **BorgBackup**, **Kopia** and commercial products (Veeam, Commvault, Bacula Enterprise, Cyber Backup) split data into content-defined chunks, store each unique chunk once (lesson 3.2), **encrypt** everything client-side, and make every snapshot a full restore point while transferring only changes:

```text
export RESTIC_REPOSITORY=s3:https://storage.yandexcloud.net/academy-backups/files
export RESTIC_PASSWORD_FILE=/etc/restic/password       # store the key safely, and a copy off-site
restic init
restic backup /srv/projects --exclude-caches --tag nightly
restic forget --keep-daily 7 --keep-weekly 4 --keep-monthly 12 --prune
restic check --read-data-subset=5%                     # verify repository integrity and sample data
restic restore latest --target /tmp/restore-test --include /srv/projects/contracts
```

**Lose the encryption key and the backups are useless**: keep it in a password manager or secret store and an offline copy (sealed envelope in a safe).

## Databases

| Method | Example | Pros | Cons |
|---|---|---|---|
| Logical dump | `pg_dump -Fc`, `mysqldump --single-transaction` | Portable, selective restore | Slow for large databases |
| Physical base backup + log archiving | `pg_basebackup` + WAL archiving, pgBackRest, Barman, Percona XtraBackup | Fast, point-in-time recovery | Same major version, more setup |
| Storage snapshots | LVM/ZFS/cloud snapshot after `pg_backup_start` or with crash-consistent guarantees | Very fast | Must follow database rules; same storage |
| Managed services | Automated backups and PITR in RDS, Cloud SQL, Neon, Yandex Managed PostgreSQL | Little effort | Check retention, region and account separation |

Never just copy the data directory of a running database without the database's backup procedure.

## Virtual machines and applications

Hypervisor-level backups (Veeam, Proxmox Backup Server, vSphere APIs) use snapshots and **changed block tracking** for fast incrementals. For applications inside (databases, Active Directory, Exchange), use **application-aware** processing (VSS on Windows, pre/post scripts on Linux) so backups are application-consistent, not just crash-consistent.

## Verification

- **Monitor job results** and alert on failures and on missing runs.
- **Integrity checks** (checksums, `restic check`, backup software verification).
- **Restore tests**: automated restores of files and databases to a test environment, with application-level checks (does the database start and pass a few queries?), on a schedule (module 5).

## Common mistakes

- **Copying live database files** without the database's backup method.
- **Unencrypted backups** in third-party storage.
- **Losing the encryption key** or storing it only on the system being backed up.
- **Never restoring**, so broken backups go unnoticed.
- **Crash-consistent VM backups** of transactional applications without application awareness.

## Try it

Plan backups for a Linux server running a 300 GB PostgreSQL database and a 2 TB `/srv/files` directory, with an RPO of 15 minutes for the database and 24 hours for files.

Possible answer: database: pgBackRest with a weekly full and daily incremental base backups plus continuous WAL archiving (RPO of minutes, point-in-time recovery), repository on a separate backup server and an encrypted S3-compatible bucket with Object Lock; files: nightly restic backups to the same two destinations with GFS retention; client-side encryption keys in the secret store with an offline copy; alerts on failed jobs or WAL archiving lag above 10 minutes; monthly automated restore of the database to a test VM with a data check, and a weekly sample file restore.

## Summary

- Use methods that produce consistent backups: incremental archives for files, database-native tools with log archiving, application-aware VM backups.
- Deduplicating tools (restic, Borg, Kopia and commercial products) give efficient, encrypted, forever-incremental backups; guard their keys.
- Verify with monitoring, integrity checks and regular restore tests.

## Key terms

- **Application-consistent backup:** A backup taken in a state the application can cleanly start from.
- **Logical / physical backup:** Exported data / copied data files with logs.
- **WAL archiving:** Saving PostgreSQL write-ahead logs for point-in-time recovery.
- **Changed block tracking:** Recording which disk blocks changed since the last backup.
- **Client-side encryption:** Encrypting backups before they leave the source.
