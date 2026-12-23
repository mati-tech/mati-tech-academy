---
title: "Capstone: a complete data protection plan"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Design, implement (in a lab or real environment you're authorised to use) and test a complete data protection plan for a small organisation: at least a database server, a file share, a few virtual machines and one SaaS service, with defined business requirements.

## Requirements

**Analysis (15 points)**

- Business impact analysis with RTO, RPO and MTD per system and dependency map.

**Storage design (20 points)**

- Media, RAID/EC, architecture and filesystem choices with capacity and performance calculations, monitoring with predictive alerts.

**Backup and resilience (30 points)**

- 3-2-1-1-0 implementation: consistent database backups with PITR, file and VM backups, SaaS backup, encryption with key management, GFS retention, immutable/isolated copies with separate credentials, and job monitoring.
- A DR approach (replication or restore to an alternate site or cloud) matching the targets.

**Testing (25 points)**

- Automated restore checks; at least one full recovery of the database and one VM in an isolated environment, timed; a ransomware scenario recovery from immutable copies; runbooks updated from results.

**Facility and operations (10 points)**

- Requirements for the server room or chosen colocation/cloud (power, cooling, tier, security), and a secure media disposal procedure.

## What to hand in

A link to the repository with configuration, scripts and runbooks (no secrets), and a report with the analysis, design, test evidence and measured RTO/RPO versus targets.

## How it's graded

| Criterion | Points |
| --- | --- |
| Analysis | 15 |
| Storage design | 20 |
| Backup and resilience | 30 |
| Testing | 25 |
| Facility and operations | 10 |
