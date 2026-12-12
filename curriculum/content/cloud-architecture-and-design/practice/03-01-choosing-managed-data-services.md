---
title: Protect and tier your data
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

1. Create a managed PostgreSQL (or MySQL) instance with Multi-AZ (or document the setting if your free tier doesn't allow it), automated backups with PITR, encryption with a customer-managed key, no public endpoint and deletion protection.
2. Insert data, then perform a point-in-time restore to a new instance from before a deliberate "bad" update, and measure how long it takes.
3. Copy a snapshot to another region and another account (or document the steps and policies if you have one account).
4. Create an object storage bucket with versioning, a lifecycle policy (transition after 30 and 180 days, expire old versions after 30 days) and blocked public access; show recovering a deleted object from a previous version.
5. Write a one-page data protection summary: RPO and RTO achieved, retention, who can delete backups, and remaining risks.

## What to hand in

A link to your configuration (IaC or screenshots) and a text answer with the restore timings, lifecycle JSON and your summary.

## How it's graded

| Criterion | Points |
| --- | --- |
| Secure, highly available database configuration | 5 |
| Point-in-time restore performed and timed | 5 |
| Cross-region/account copy | 3 |
| Bucket versioning, lifecycle and recovery | 4 |
| Clear data protection summary | 3 |
