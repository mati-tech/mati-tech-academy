---
title: Find C2 and exfiltration in network data
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Using a public PCAP from malware-traffic-analysis.net or a practice platform (analyse it in an isolated VM):

1. Run Zeek on the capture (or use provided Zeek logs) and list the top talkers, DNS queries and TLS server names.
2. Identify the infected host and any C2 domain or IP; show evidence (timing, beacon intervals, user agents, certificates).
3. Look for file downloads and data uploads; export any transferred files' hashes (don't run them).
4. Write a script or query that would detect the beacon pattern in your environment.

## What to hand in

A link to your script or queries, and a text answer with findings and evidence.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct identification of infected host and C2 | 5 |
| Evidence-based analysis | 5 |
| Working detection script or query | 5 |
