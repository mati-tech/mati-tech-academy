---
title: Map attack paths in a lab domain
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

1. Build a small AD lab (one domain controller, one workstation; evaluation images, or the GOAD project if you have the resources) or use a vendor-provided practice domain.
2. Create a few realistic misconfigurations (a Kerberoastable service account in a privileged group, an admin session on a workstation, a broad local admin group).
3. Collect data with BloodHound and find the shortest path from a normal user to Domain Admins.
4. Fix one relationship at a time and show how the paths change; recommend tiering measures.

## What to hand in

A link to screenshots or exported graphs, and a text answer describing paths before and after your fixes.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working lab and data collection | 4 |
| Correct path analysis | 4 |
| Fixes and re-analysis | 4 |
| Tiering recommendations | 3 |
