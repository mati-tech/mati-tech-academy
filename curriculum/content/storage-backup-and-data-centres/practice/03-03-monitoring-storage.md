---
title: Storage performance and monitoring
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

1. Benchmark a disk (in a VM or a spare device, never one with data) with fio using three profiles: 4 KiB random read at queue depth 1 and 32, 8 KiB 70/30 random read/write, and 1 MiB sequential write. Record IOPS, throughput and p99 latency and explain the differences.
2. Use iostat during a real workload (for example a database load test or file copy) and interpret await, r/s, w/s and %util.
3. Set up monitoring (Prometheus + node_exporter + smartctl_exporter, or Zabbix) with alerts for disk health, predicted time to full and latency.
4. Forecast capacity for a volume using at least two weeks of usage data (real or provided).

## What to hand in

A link to configuration files and a text answer with results, interpretation and alert definitions.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct benchmarks and interpretation | 5 |
| iostat analysis | 3 |
| Monitoring and alerts | 5 |
| Capacity forecast | 2 |
