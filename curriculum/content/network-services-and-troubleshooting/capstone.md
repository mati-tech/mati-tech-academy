---
title: "Capstone: build, break and fix a small company network"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Build the network services of a small fictional company with two sites (a head office and a branch), using virtual machines or containers, then run fault-injection exercises with a partner and fix the faults they introduce.

## Requirements

**Build (40 points)**

- Two sites connected by a site-to-site VPN with correct MTU handling.
- DHCP with relays, DNS (authoritative internal zone, recursive resolvers at both sites with replication), NTP hierarchy.
- A web application behind a reverse proxy with TLS from your internal CA and two back ends with health checks.
- At least one of: a mail relay with SPF/DKIM/DMARC for a lab domain, or SMB/NFS file shares with group-based permissions.
- Hardened SSH through a bastion; configuration kept in Git.

**Operate (25 points)**

- Monitoring with synthetic checks from both sites, infrastructure metrics, alerts with runbooks, and centralised logs.
- Documentation: diagrams, service records, dependency map, IP plan.

**Troubleshoot (25 points)**

- A partner introduces at least five faults across different layers (for example a removed relay, an unincremented serial, a blocked port, clock drift, MSS clamping removed, a broken back end). For each: incident log, hypotheses tested with commands and outputs, root cause, fix and prevention.

**Report (10 points)**

- A short postmortem for the hardest fault and an improvement plan.

## What to hand in

A repository link with configs (no secrets or private keys), diagrams and runbooks, plus a report (text or PDF) with the incident logs and postmortem.

## How it's graded

| Criterion | Points |
| --- | --- |
| Build | 40 |
| Operate | 25 |
| Troubleshoot | 25 |
| Report | 10 |
