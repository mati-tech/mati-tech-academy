---
title: Run a hardware health check
kind: homework
submit: text
points: 20
minutes: 120
---

## Task

Use a computer you own or are allowed to test. Back up important data first.

1. Read SMART data for every drive (CrystalDiskInfo, the manufacturer's tool or `smartctl -a`). Interpret the key attributes.
2. Run a memory test (Windows Memory Diagnostic or one MemTest86 pass) and record results.
3. Record idle and load temperatures for the CPU (and GPU if present) using HWiNFO or `sensors`, with a 10-minute load test. Note fan speeds and whether throttling occurred.
4. Check Event Viewer (System log) or `journalctl -p err -b` for hardware-related errors in the last month (disk, WHEA, Kernel-Power 41).
5. Produce a short health report with a status (healthy / monitor / replace) for each component and recommended actions.

## What to hand in

A text answer containing the measurements, log findings and the health report.

## How it's graded

| Criterion | Points |
| --- | --- |
| SMART data correctly interpreted | 5 |
| Memory test performed and recorded | 3 |
| Thermal measurements and analysis | 5 |
| Relevant log findings | 3 |
| Clear report with sensible actions | 4 |
