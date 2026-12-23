---
title: Build a SIEM lab
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Set up a small SIEM lab with Wazuh or the Elastic Stack (free), using virtual machines or containers:

1. Collect logs from at least one Windows machine (with Sysmon and a community configuration) and one Linux machine (auth logs and auditd).
2. Confirm parsing: show key fields (user, host, process, command line, source IP) extracted for Windows events 4624, 4625, 4688 and Sysmon 1.
3. Write five searches: failed logons per user, new services, processes from user-writable folders, sudo usage, and logons outside working hours.
4. Build a dashboard with alert counts, authentication failures over time and log source health.

## What to hand in

A link to your configuration files (no secrets) and a text answer with screenshots, the five queries and what each one found.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working collection from Windows and Linux | 6 |
| Correct parsing of key fields | 4 |
| Five working searches | 6 |
| Useful dashboard | 4 |
