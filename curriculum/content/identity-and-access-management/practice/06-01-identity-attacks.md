---
title: Detect identity attacks in sign-in logs
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

Create (or generate with a script) a sign-in log of at least 500 events with user, timestamp, IP, country, result (success, fail, mfa_denied) and user agent. Hide at least four attack patterns in it: password spraying, credential stuffing against a few accounts, impossible travel and MFA fatigue.

1. Write detections (Python, SQL or a SIEM query language such as KQL) that find each pattern.
2. Tune thresholds to avoid false positives from normal behaviour you also included (a user travelling, a VPN, someone mistyping a password).
3. For each detection, write a short response playbook: what to check and which actions to take.

## What to hand in

A link to the data and code, and a text answer with each detection's output and the playbooks.

## How it's graded

| Criterion | Points |
| --- | --- |
| Realistic data with hidden attacks and normal noise | 4 |
| Working detections for all four patterns | 8 |
| Tuning to reduce false positives | 4 |
| Response playbooks | 4 |
