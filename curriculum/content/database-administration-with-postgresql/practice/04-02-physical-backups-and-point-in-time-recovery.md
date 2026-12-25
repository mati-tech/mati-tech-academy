---
title: Perform a point-in-time recovery
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Configure a lab PostgreSQL server with WAL archiving (by hand or with pgBackRest) and take a base backup.
2. Run a workload, note the exact time, then simulate a mistake (drop a table or delete many rows).
3. Recover a new server to just before the mistake and verify the data.
4. Record the RPO and RTO you achieved, and list what you'd change for a production setup.

## What to hand in

A link to your scripts and configuration (no real passwords), and a text answer with commands, verification output, timings and lessons learned.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct archiving and base backup | 4 |
| Successful recovery to the target time | 5 |
| Verification and measured RPO/RTO | 4 |
| Production improvements | 2 |
