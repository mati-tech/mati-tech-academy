---
title: Scan and assess your lab
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. In your lab only, discover live hosts and scan all TCP ports and the top 100 UDP ports of one target with Nmap, saving output (`-oA`).
2. Identify services and versions; compare banners with other evidence.
3. Match at least five services to known vulnerabilities (NVD, vendor advisories), score them with CVSS v3.1 and check CISA KEV.
4. Verify two findings safely and mark the others as verified or potential.

## What to hand in

A link to your scan output and notes, and a text answer with a findings table (service, CVE, CVSS, verified?).

## How it's graded

| Criterion | Points |
| --- | --- |
| Complete and safe scanning | 4 |
| Accurate service identification | 3 |
| Correct vulnerability matching and scoring | 5 |
| Verification | 3 |
