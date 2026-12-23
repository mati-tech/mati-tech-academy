---
title: Monitoring storage
module: 3
position: 3
minutes: 25
objectives:
  - Monitor health, capacity and performance
  - Set alerts before problems hit users
  - Handle failing disks
skills: [storage-systems]
sources:
  - title: "Prometheus node_exporter"
    url: https://github.com/prometheus/node_exporter
  - title: "smartmontools (smartctl and smartd)"
    url: https://www.smartmontools.org/
  - title: "Linux kernel docs: md RAID (mdadm)"
    url: https://docs.kernel.org/admin-guide/md.html
---

## Why this matters

Storage problems usually give warnings: SMART counters creeping up, a degraded array, capacity rising week by week, latency spikes at backup time. Teams that watch these signals replace disks on a Tuesday afternoon; teams that don't restore from backup on a Saturday night.

## What to monitor

| Area | Signals | Example alert |
|---|---|---|
| **Health** | SMART/NVMe health, RAID/pool state, controller battery/cache, scrub errors, filesystem errors in logs | Pool degraded; any reallocated or pending sector increase; NVMe "percentage used" > 80% |
| **Capacity** | Used %, growth rate, inodes, thin-pool usage, snapshot space, days until full | > 80% used, or full within 14 days at current rate |
| **Performance** | Latency (p95/p99), IOPS, throughput, queue length, utilisation | p99 write latency > 20 ms for 10 minutes on the database volume |
| **Protection** | Last successful backup and replication, snapshot age, restore test results | No successful backup in 26 hours |

Tools: Prometheus with node_exporter (`node_filesystem_avail_bytes`, `node_disk_io_time_seconds_total`) and smartctl_exporter, Zabbix, Grafana dashboards, `smartd` email alerts, ZFS ZED, `mdadm --monitor`, vendor array tools and cloud metrics.

## Predictive capacity alerts

Static thresholds alert too late for fast-growing volumes and too early for huge static ones. Alert on **time to full** instead:

```python
samples = [(0, 410.0), (1, 418.5), (2, 431.0), (3, 446.0), (4, 458.5), (5, 474.0), (6, 489.5)]   # day, GB used
size_gb = 600
n = len(samples)
mx = sum(d for d, _ in samples) / n; my = sum(u for _, u in samples) / n
slope = sum((d - mx) * (u - my) for d, u in samples) / sum((d - mx) ** 2 for d, _ in samples)   # GB per day
days_left = (size_gb - samples[-1][1]) / slope
print(f"used {samples[-1][1]:.0f} of {size_gb} GB ({samples[-1][1] / size_gb:.0%}), growing {slope:.1f} GB/day")
print(f"predicted full in {days_left:.1f} days ->", "ALERT (< 14 days)" if days_left < 14 else "ok")
```

```text
used 490 of 600 GB (82%), growing 13.5 GB/day
predicted full in 8.2 days -> ALERT (< 14 days)
```

At 82% a static "> 90%" alert would stay silent for days, yet the disk will be full in about eight days. Prometheus offers the same with `predict_linear(node_filesystem_avail_bytes[6h], 7*24*3600) < 0`.

## Handling a failing disk

1. **Confirm** with SMART, array logs and error counters; identify the exact drive (serial number, slot), not just `/dev/sdb` (names can change after reboots).
2. **Check redundancy**: is the array still protected? Are other disks also showing errors? If redundancy is lost, protect data first (verify backups, reduce load).
3. **Replace** following the system's procedure: hot-swap, `mdadm --manage /dev/md0 --replace` or `zpool replace`, or vendor tools; use a spare from a different batch if possible.
4. **Monitor the rebuild** (time, errors, performance impact), then **verify** (scrub, array state).
5. **Record** the event: drive model, age, failure mode; patterns help predict future failures.
6. **Dispose** of the old drive securely (lesson 6.2).

## Common mistakes

- **Alert emails nobody reads** or that go to a former employee.
- **Static capacity thresholds only.**
- **Pulling the wrong disk** from a degraded array.
- **No monitoring of backups themselves.**
- **Ignoring "minor" SMART changes** that precede failure.

## Try it

Write four alerts for a PostgreSQL server's data volume (NVMe, RAID 1 via mdadm).

Possible answer: (1) md array degraded or resyncing (from `/proc/mdstat` or node_exporter's md metrics) → page immediately; (2) any NVMe media errors or "percentage used" above 80%, or critical warning flags from smartctl → ticket within a day; (3) predicted full within 14 days (`predict_linear`) or used above 85% → ticket; (4) p99 write latency above 10 ms for 10 minutes → page during business hours, investigate the workload. Plus a fifth for protection: no successful base backup in 26 hours or WAL archiving failing.

## Summary

- Monitor health, capacity, performance and protection status, with alerts that reach someone who acts.
- Prefer time-to-full predictions over static capacity thresholds.
- Handle failing disks methodically: confirm, check redundancy, replace the right drive, monitor the rebuild, verify and record.

## Key terms

- **Degraded:** Running with reduced redundancy after a failure.
- **Rebuild / resync:** Restoring redundancy onto a replacement disk.
- **Predictive alerting:** Alerting on forecast trends rather than current values.
- **smartd:** A daemon monitoring SMART data and sending alerts.
- **Scrub:** Verifying all stored data for errors.
