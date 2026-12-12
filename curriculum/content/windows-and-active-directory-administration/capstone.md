---
title: "Capstone: a Windows network for a real organisation"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Design, build and document the Windows and Active Directory environment for a realistic organisation: for example a school with two campuses, a clinic with a head office and a branch, or a small company. Build it in a lab, secure it, and hand over documentation good enough for another administrator to run it.

## Requirements

**Design**

- A short description of the organisation (sites, roughly how many users and computers, departments, key services).
- AD design: domain name, sites and subnets, DCs and their roles, OU structure, group strategy (AGDLP), admin tiers and delegation.

**Build (in a lab with at least two DCs, a member server and a client)**

- Domain with two DCs (DNS on both), sites and subnets configured, healthy replication (`dcdiag`, `repadmin`).
- DHCP with options, reservations and failover between two servers.
- File server with a DFS namespace, NTFS permissions through groups, ABE, quotas and shadow copies.
- At least five purposeful GPOs (security baseline or key settings, LAPS, drive maps, screen lock, one targeted with filtering).
- Users, groups and OUs created by your own PowerShell scripts.

**Security**

- Tiered admin accounts with enforced logon restrictions; Domain Admins kept minimal.
- Windows LAPS, at least one gMSA, Protected Users for tier-0 accounts.
- Password and lockout policy plus a PSO for admins.
- An assessment (PingCastle or similar) with findings addressed, before and after.

**Operations**

- A patching plan with rings.
- Central logging of key events (Windows Event Forwarding to a collector is enough) and at least three alerts or saved queries (privileged group changes, lockouts, failed sign-ins).
- AD Recycle Bin, system-state backups and a tested restore.
- Joiner, mover and leaver automation (from module 6).

**Optional (bonus up to 5 points within the total)**

- Hybrid identity with a free Microsoft Entra tenant and Cloud Sync, with MFA.

## What to hand in

1. A link to a repository with scripts, GPO reports, and documentation (overview, design, runbooks).
2. Evidence: command output or screenshots for health checks, policy application, security settings, the restore test and the automation.
3. A written report (1,000–1,500 words): design decisions, security choices, problems you met and how you solved them, and what you'd improve with more time or budget.

## How it's graded

| Criterion | Points |
| --- | --- |
| Design: sites, DCs, OUs, groups, tiers, justified | 15 |
| Core build: DCs, DNS, DHCP, file services, healthy replication | 20 |
| Group Policy: purposeful, targeted, verified | 15 |
| Security: tiers, LAPS, gMSA, policies, assessment improvements | 20 |
| Operations: patching plan, logging and alerts, backups and tested restore | 15 |
| Automation and documentation quality, report | 15 |

## Tips

- Take VM checkpoints before big changes.
- Build the documentation as you go; screenshots and command output make good evidence.
- Use fictional names only; never real people's personal data.
