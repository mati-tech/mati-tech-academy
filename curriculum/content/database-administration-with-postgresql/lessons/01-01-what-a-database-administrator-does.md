---
title: What a database administrator does
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe the DBA's responsibilities
  - Explain why databases need operations care
  - Distinguish self-managed and managed PostgreSQL
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: Server administration"
    url: https://www.postgresql.org/docs/16/admin.html
  - title: "GitLab (2017): Postmortem of database outage of January 31"
    url: https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/
  - title: "Stack Overflow Developer Survey 2024: databases"
    url: https://survey.stackoverflow.co/2024/technology#most-popular-technologies-database
---

## Why this matters

Applications come and go, but the data in the database is usually the most valuable asset a company has: orders, accounts, medical records, payments. When a database is slow, everything built on it is slow; when it's down, the business stops; when data is lost, it may never come back. In 2017 GitLab lost six hours of production data when an engineer deleted a database directory during an incident, and discovered that several of their backup methods hadn't been working. Database administration is the discipline that prevents such days, and PostgreSQL, consistently among the most used and most admired databases in developer surveys, is an excellent system to learn it on.

## What DBAs do

| Area | Responsibilities |
|---|---|
| **Availability** | Installation, configuration, replication, failover, upgrades |
| **Data safety** | Backups, restore testing, point-in-time recovery, disaster plans |
| **Security** | Roles and privileges, authentication, encryption, auditing, compliance (152-FZ, GDPR, PCI DSS) |
| **Performance** | Monitoring, query and index tuning, capacity planning, vacuum and statistics |
| **Change management** | Schema migrations, version upgrades, configuration changes with review and rollback |
| **Support** | Helping developers design schemas and queries, incident response, documentation |

Titles vary: DBA, database reliability engineer (DBRE), platform engineer. In many teams, developers and SREs share these duties, so the knowledge matters beyond dedicated DBAs.

## Self-managed versus managed

| | Self-managed (VMs, bare metal, Kubernetes operators) | Managed (Amazon RDS/Aurora, Google Cloud SQL, Azure, Yandex Managed PostgreSQL, VK Cloud, Supabase, Neon) |
|---|---|---|
| Control | Full: versions, extensions, OS, configuration | Limited: provider's versions, extensions and settings |
| Work | You do backups, replication, patching, monitoring | Provider automates much of it |
| Cost | Infrastructure plus your time | Higher per resource, less staff time |
| Still your job either way | Schema design, queries, indexes, access control, data protection, restore testing, capacity |

Even with a managed service, the DBA's judgement is needed: managed backups don't help if nobody knows how long a restore takes, and automatic failover can't fix a missing index.

## A first look at a server

```sql
SELECT version();
SELECT current_setting('data_directory') IS NOT NULL AS has_data_directory,
       pg_size_pretty(pg_database_size(current_database())) AS this_database_size,
       now() - pg_postmaster_start_time() < interval '1 year' AS started_this_year;
SELECT count(*) AS databases FROM pg_database WHERE NOT datistemplate;
```

```text
                                                                 version                                                                  
------------------------------------------------------------------------------------------------------------------------------------------
 PostgreSQL 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1) on x86_64-pc-linux-gnu, compiled by gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0, 64-bit
(1 row)

 has_data_directory | this_database_size | started_this_year 
--------------------+--------------------+-------------------
 t                  | 7567 kB            | t
(1 row)

 databases 
-----------
         2
(1 row)
```

Each lesson in this course runs real SQL against a PostgreSQL 16 server, so the outputs you see are what PostgreSQL actually returned.

## Principles of good database operations

- **Backups are worthless until a restore has been tested** (lesson 4.3).
- **Change carefully**: review, test on staging, have a rollback plan, change one thing at a time.
- **Least privilege**: applications and people get only the access they need.
- **Measure**: monitoring before problems, not after.
- **Automate** repetitive tasks and write **runbooks** for the rest.
- **Communicate**: maintenance windows, incidents and capacity risks.

## Common mistakes

- **Untested backups.**
- **Applications connecting as superuser.**
- **Production changes without review** or rollback plans.
- **No monitoring** until users complain.
- **Assuming the managed service handles everything.**

## Try it

A start-up runs PostgreSQL on a single cloud VM, with a nightly `pg_dump` to the same disk. List the three biggest risks and what you'd do first.

Possible answer: (1) the backup sits on the same disk as the database, so a disk failure or deletion loses both: copy backups off the machine (object storage, another region); (2) nightly dumps mean up to 24 hours of data loss and a slow restore: add WAL archiving or a managed service with point-in-time recovery, and measure restore time; (3) a single VM is a single point of failure: add a replica or use a managed service with failover. First: off-site backups and a test restore.

## Summary

- DBAs keep databases available, safe, secure and fast, and manage change; many developers and SREs share these duties.
- Managed services automate infrastructure tasks, but schema, queries, access control, restore testing and capacity remain your job.
- Good operations rest on tested backups, careful change, least privilege, measurement, automation and communication.

## Key terms

- **DBA:** Database administrator.
- **Managed database:** A database service operated by a cloud provider.
- **Runbook:** Step-by-step instructions for an operational task.
- **Restore test:** Proving a backup can be restored.
- **Least privilege:** Granting only necessary access.
