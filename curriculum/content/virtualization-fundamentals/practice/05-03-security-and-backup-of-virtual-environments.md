---
title: Secure and back up a virtual platform
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Review the security of your lab platform against a checklist (patch level, management network isolation, accounts and MFA, disabled services, logging) and fix at least three issues.
2. Set up image-level backups (Proxmox Backup Server, Veeam Community Edition or similar) with incremental backups and a retention policy.
3. Create an immutable or offline copy (for example object storage with object lock, or a removable disk kept disconnected).
4. Restore a VM and a single file, measure the time, and write a one-page restore runbook.

## What to hand in

A link to your checklist, configuration screenshots and runbook, and a text answer with restore times.

## How it's graded

| Criterion | Points |
| --- | --- |
| Security review with fixes | 4 |
| Working backups and retention | 4 |
| Immutable or offline copy | 3 |
| Tested restores and runbook | 4 |
