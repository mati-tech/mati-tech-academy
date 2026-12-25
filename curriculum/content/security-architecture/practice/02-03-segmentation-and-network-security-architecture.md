---
title: Segmentation design and flow check
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Design zones and conduits for an organisation with users, servers, a DMZ, databases, management, identity systems and one OT or IoT area. Produce a zone table and a conduit matrix (source zone, destination zone, ports, purpose).
2. Create a sample flow log of at least 30 flows (or use real anonymised flow logs if you have permission) including a few deliberate violations.
3. Extend the flow checker from lesson 2.3 to read your policy and flows from files and report violations grouped by type (missing rule, suspicious lateral movement, policy gap).
4. Propose a rollout plan from monitoring to enforcement.

## What to hand in

A link to your code and data, and a text answer with the design, the checker output and the rollout plan.

## How it's graded

| Criterion | Points |
| --- | --- |
| Sound zone and conduit design | 5 |
| Working flow checker | 4 |
| Correct interpretation of violations | 3 |
| Realistic rollout plan | 3 |
