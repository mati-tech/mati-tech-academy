---
title: Investigate a packet capture
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Download a public practice capture (for example from malware-traffic-analysis.net training exercises or the Wireshark sample captures) and record its hash.
2. Using Wireshark/tshark or Zeek, identify the infected or suspicious host, its user or hostname (DHCP, Kerberos or NetBIOS traffic), and the external domains and IPs it contacted.
3. Reconstruct key events: DNS queries, HTTP requests or TLS server names, file downloads, and any beaconing pattern.
4. Write findings with timestamps and the packets or log lines supporting each.

## What to hand in

A link to your notes, and a text answer with findings and supporting evidence. Analyse captures only in an isolated environment and never execute extracted files outside a safe lab.

## How it's graded

| Criterion | Points |
| --- | --- |
| Host identification | 3 |
| Domain and IP analysis | 4 |
| Event reconstruction | 5 |
| Evidence-backed findings | 3 |
