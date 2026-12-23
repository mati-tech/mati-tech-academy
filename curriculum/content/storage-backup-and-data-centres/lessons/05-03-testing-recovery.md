---
title: Testing recovery
module: 5
position: 3
minutes: 30
objectives:
  - Run restore tests and DR exercises
  - Write recovery runbooks
  - Learn from tests and incidents
skills: [backup-recovery]
sources:
  - title: "NIST SP 800-84: Guide to Test, Training, and Exercise Programs"
    url: https://csrc.nist.gov/pubs/sp/800/84/final
  - title: "GitLab: postmortem of database outage of January 31, 2017"
    url: https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/
  - title: "Google SRE book: Data integrity"
    url: https://sre.google/sre-book/data-integrity/
---

## Why this matters

"Nobody cares about backups; everyone cares about restores." Untested backups fail in surprising ways: jobs silently skipping files, encryption keys nobody can find, restores taking ten times longer than expected, applications that won't start because a dependency wasn't backed up. Testing turns assumptions into measured RPO and RTO.

## Kinds of tests

| Test | What | How often |
|---|---|---|
| **Automated restore checks** | Restore a sample of files or a whole database to a test environment and verify | Daily–weekly |
| **Application restore test** | Restore a full system (database + app + config), start it, run functional checks | Monthly–quarterly per critical system |
| **Tabletop exercise** | Walk through a scenario ("ransomware encrypted the file servers") with the team, step by step, without touching systems | Quarterly–yearly |
| **DR failover test** | Actually fail over to the DR site (partially or fully), measure RTO/RPO, fail back | Yearly or more for critical systems |
| **Chaos / game day** | Inject real failures in controlled ways | As maturity allows |

## An automated restore test

A test isn't just "the restore command exited 0": verify **content** and **time**, and report results.

```bash
# file: restore_test.sh
set -e
mkdir -p src/db src/files && cd src
for i in $(seq 1 200); do echo "customer $i,balance $((i * 37 % 5000))" >> db/customers.csv; done
for i in $(seq 1 30); do head -c 50000 /dev/urandom > files/scan$i.pdf; done
find . -type f -exec sha256sum {} + | sort -k2 > ../manifest.sha256          # recorded at backup time
tar -czf ../backup.tar.gz . && cd ..

start=$(date +%s%N)
mkdir restored && tar -xzf backup.tar.gz -C restored
( cd restored && sha256sum -c --quiet ../manifest.sha256 ) && echo "checksums: all $(wc -l < manifest.sha256) files verified"
rows=$(wc -l < restored/db/customers.csv)
[ "$rows" -eq 200 ] && echo "application check: customers.csv has $rows rows (expected 200)"
elapsed_ms=$(( ($(date +%s%N) - start) / 1000000 ))
echo "restore + verification took ${elapsed_ms} ms for $(du -sh backup.tar.gz | cut -f1) of backup"
echo "result: PASS $(date -u +%Y-%m-%dT%H:%MZ)"
```

```text
checksums: all 31 files verified
application check: customers.csv has 200 rows (expected 200)
restore + verification took N ms for 1.5M of backup
result: PASS 2026-12-23T11:54Z
```

(The time is replaced with N because it varies between runs.) In production, run tests like this from the scheduler, send results to monitoring, alert on failures, and record restore throughput: if 200 GB restores at 150 MB/s, you know the restore alone takes over 20 minutes, which feeds into RTO.

## Runbooks

A **recovery runbook** lets someone other than the system's expert recover it under stress:

- scope, owners and contacts (including vendors and escalation);
- prerequisites: where backups are, how to get credentials and encryption keys (break-glass procedure), required access;
- the **recovery order** and dependencies (identity and DNS before applications);
- exact commands or console steps, with expected outputs and durations;
- verification steps and who signs off;
- communication templates and decision points (when to declare a disaster, when to fail over).

Keep runbooks **available offline** (printed or in a separate system), versioned, and updated after every test.

## Learning from tests

After each test or real incident, hold a blameless review: what worked, what failed, how long each step took compared with targets, what to change (automation, documentation, architecture, training). Track actions to completion. Measured RTO and RPO from tests are the honest numbers to report to management.

## Common mistakes

- **Restore tests that only check the command succeeded.**
- **Testing only small files**, never a full system.
- **Runbooks stored on the systems that failed.**
- **The same expert always doing the tests**, so nobody else can recover.
- **Not acting on findings.**

## Try it

Design a test programme for an organisation with a critical ERP (RTO 4 h), a file server (RTO 24 h) and Microsoft 365.

Possible answer: automated nightly restore of a random sample of 100 files from the file server and of the ERP database to an isolated test VM with integrity queries, results in monitoring; monthly restore of 10 mailboxes and a SharePoint site from the M365 backup; quarterly full ERP recovery (database, application servers, configuration) in an isolated network, timed against the 4-hour RTO; a yearly ransomware tabletop with IT, management and communications; a yearly DR failover of the ERP; runbooks updated after each, with actions tracked.

## Summary

- Test restores at several levels: automated checks, full application restores, tabletop exercises and DR failovers.
- Verify content and timing, not just exit codes; measured results become your real RPO and RTO.
- Keep offline, versioned runbooks with order, dependencies, keys and decisions, and improve them after every test.

## Key terms

- **Restore test:** Recovering data to verify backups work.
- **Tabletop exercise:** A discussion-based walk-through of a disaster scenario.
- **DR test / failover test:** Actually switching to the recovery site.
- **Runbook:** Step-by-step procedure for an operational task.
- **Break-glass procedure:** Controlled emergency access to credentials or systems.
