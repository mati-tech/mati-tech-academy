---
title: Practise recovery
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

In your lab only:

1. Enable the AD Recycle Bin. Delete a user with group memberships and restore it; show its groups are back.
2. Create an OU with three users, delete the whole OU (remove the accidental-deletion protection first) and restore it with its users.
3. Take a system-state backup of a DC with Windows Server Backup to a separate disk.
4. Back up all GPOs and the DHCP configuration; change a GPO, then restore it from the backup.
5. Write a one-page recovery runbook for your lab: what is backed up, where, how often, RPO and RTO, how to restore a deleted object, a GPO and a failed DC, and who to call.

## What to hand in

A text answer with the commands and output for steps 1–4 and your runbook (or a link to it).

## How it's graded

| Criterion | Points |
| --- | --- |
| Deleted user restored with memberships | 4 |
| OU with contents restored in the right order | 4 |
| System-state backup completed | 3 |
| GPO and DHCP backup and GPO restore | 4 |
| Clear runbook with RPO/RTO | 5 |
