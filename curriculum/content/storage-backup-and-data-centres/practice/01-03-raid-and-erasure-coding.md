---
title: Design storage for three workloads
kind: homework
submit: text
points: 15
minutes: 180
---

## Task

Design storage for: (a) a 3 TB PostgreSQL database with heavy random writes, (b) a 60 TB video archive written once and read rarely, (c) a 10 TB office file share.

For each:

1. Choose media (HDD, SATA SSD, NVMe, tape, object storage) with reasons, including SSD endurance calculations where relevant.
2. Choose a RAID level or erasure coding scheme, calculate usable capacity and failure tolerance, and estimate rebuild time for one failed disk.
3. Choose an architecture (DAS, NAS, SAN, object) and filesystem.
4. Explain what this design does **not** protect against.

## What to hand in

A text answer with a table per workload and calculations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Appropriate media with endurance reasoning | 4 |
| Correct RAID/EC calculations and rebuild reasoning | 5 |
| Suitable architectures and filesystems | 4 |
| Honest limitations | 2 |
