---
title: Reconcile a device inventory
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Using exports from real tools (with permission, anonymised) or the sample data you create, reconcile at least three inventory sources.

1. Create or export an asset register, an MDM/UEM device list and an EDR or directory list for at least 50 devices, including deliberate gaps (unenrolled, unknown, disposed-but-enrolled, missing EDR, unencrypted, stale).
2. Write a script (Python/pandas or PowerShell) that joins them by serial number and lists every finding with a suggested action and owner.
3. Produce a summary: counts per finding type, and replacement candidates by device age.
4. Describe how you would run this automatically every week and track findings over time.

## What to hand in

A repository or notebook link and a text answer with the findings summary and the automation plan.

## How it's graded

| Criterion | Points |
| --- | --- |
| Realistic sources with gaps | 3 |
| Correct reconciliation by serial | 5 |
| Clear findings with actions and owners | 4 |
| Automation and tracking plan | 3 |
