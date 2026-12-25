---
title: "Capstone: run a production-ready PostgreSQL service"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Design, build and operate a PostgreSQL service for a realistic application (for example an online shop, a booking system or a learning platform), as if you were its DBA. Run it in containers, VMs or a cloud account, generate realistic data and load, and prove that it is secure, healthy, recoverable and highly available.

## Requirements

**Requirements and design (15 points)**

- The application, data volume and load, and agreed RPO and RTO; the architecture (primary, standbys, pooler, backups) with reasons.

**Security and configuration (20 points)**

- Tuned configuration with explanations; least-privilege roles, TLS, SCRAM, restricted `pg_hba.conf`; row-level security or auditing where appropriate. No real secrets in the repository.

**Backup and recovery (25 points)**

- Automated base backups and WAL archiving (pgBackRest, Barman, WAL-G or equivalent); an automated restore test; a demonstrated point-in-time recovery with measured RPO and RTO.

**Availability and scale (20 points)**

- A streaming standby with a demonstrated failover; connection pooling; partitioning or another scaling technique justified by the workload.

**Operations (20 points)**

- Monitoring and alerts (health checks, lag, archiving, disk, long transactions); at least three runbooks; one incident drill with a blameless review; a 4–6 page operations report.

## What to hand in

A repository link with configuration, scripts, runbooks and the report, plus a short text summary of results.

## How it's graded

| Criterion | Points |
| --- | --- |
| Requirements and design | 15 |
| Security and configuration | 20 |
| Backup and recovery | 25 |
| Availability and scale | 20 |
| Operations | 20 |
