---
title: Incident report from evidence
kind: homework
submit: text
points: 20
minutes: 120
---

## Task

You are the on-call analyst. Using the evidence below (all times UTC), write an incident report.

```text
02:03  VPN log: login failures for user "b.rahimi" from 198.51.100.44 (x9)
02:05  VPN log: successful login for "b.rahimi" from 198.51.100.44, no MFA (account exempt from MFA "temporarily" since March)
02:07  Firewall: VPN pool address 10.20.0.15 → 10.10.20.0/24 ports 22,139,445,3389 (412 attempts, mostly denied)
02:11  Suricata: "ET SCAN Possible Nmap User-Agent Observed" src 10.20.0.15
02:19  Windows 4624 (logon type 3) on FILESRV01 for "b.rahimi" from 10.20.0.15
02:20–03:40  Flows: FILESRV01 → 10.20.0.15, 3.1 GB over SMB
03:52  Flows: 10.20.0.15 (VPN) → 203.0.113.80:443, 3.0 GB
08:30  b.rahimi (in the office) says she did not use the VPN last night
```

Your report must contain:

1. A timeline and a short summary of what most likely happened, mapped to at least three MITRE ATT&CK tactics.
2. Scope: affected accounts, systems and data, and what's still unknown.
3. Containment and eradication actions in order, with reasons, including what you would preserve as evidence and how.
4. Who must be informed, and why (consider data protection obligations in general terms).
5. Root causes and at least five lessons-learned actions with owners, mapped to course topics.

## What to hand in

Your report as text (about 1–2 pages).

## How it's graded

| Criterion | Points |
| --- | --- |
| Accurate timeline and summary with ATT&CK mapping | 5 |
| Scope and unknowns identified | 3 |
| Sound, ordered containment with evidence preservation | 5 |
| Communication and notification considered | 2 |
| Root causes and concrete improvement actions | 5 |
