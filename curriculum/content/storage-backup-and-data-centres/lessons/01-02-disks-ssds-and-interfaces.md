---
title: Disks, SSDs and interfaces
module: 1
position: 2
minutes: 30
objectives:
  - Compare HDDs, SATA and NVMe SSDs
  - Read SMART data and failure statistics
  - Understand endurance and write amplification
skills: [storage-systems]
sources:
  - title: "Backblaze: hard drive statistics"
    url: https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data
  - title: "smartmontools"
    url: https://www.smartmontools.org/
  - title: "NVM Express specifications"
    url: https://nvmexpress.org/specifications/
---

## Why this matters

All storage systems, from a laptop to a cloud object store, are built from physical devices with very different speed, capacity, cost and failure behaviour. Choosing and monitoring them well is the foundation for everything else in this course.

## Media

| | HDD | SATA SSD | NVMe SSD |
|---|---|---|---|
| How it works | Spinning platters, moving heads | Flash memory over the SATA/AHCI interface | Flash over PCIe with the NVMe protocol |
| Random read latency | ~5–10 ms (seek + rotation) | ~0.1 ms | ~0.02–0.1 ms |
| Random IOPS (4 KiB) | ~100–250 | tens of thousands | hundreds of thousands to over a million |
| Sequential throughput | ~150–280 MB/s | ~550 MB/s (SATA limit) | several GB/s (PCIe 4.0/5.0) |
| Cost per TB | Lowest | Medium | Medium–higher (falling) |
| Typical use | Bulk capacity, backups, archives | General purpose | Databases, virtualisation, hot data |

Other media: **tape** (LTO-9 holds 18 TB native, cheap per TB, long shelf life, offline by nature, excellent for archives and air-gapped backups), and **SMR** hard drives (shingled recording, high capacity but poor at random writes, unsuitable for RAID rebuilds in many arrays).

Interfaces and form factors: SATA and SAS (enterprise, dual-ported), NVMe in M.2, U.2/U.3 and the newer EDSFF (E1/E3) form factors; NVMe over Fabrics (NVMe-oF) extends NVMe over networks (lesson 2.1).

## How they fail

- **HDDs** wear mechanically; failure rates follow a "bathtub curve" (early failures, a stable period, then wear-out). Large-scale statistics (Backblaze publishes quarterly data for hundreds of thousands of drives) show annualised failure rates usually around 1–2%, varying by model and age.
- **SSDs** have no moving parts but **wear out** with writes: flash cells survive a limited number of program/erase cycles. Endurance is rated in **TBW** (terabytes written) or **DWPD** (drive writes per day over the warranty).
- Both suffer **silent data corruption** (bit rot, firmware bugs, misdirected writes), which is why checksumming filesystems and scrubbing matter (lesson 2.3).

## SMART monitoring

Drives report health through **SMART** (and NVMe health logs). Key indicators: reallocated and pending sectors, uncorrectable errors and CRC errors on HDDs; percentage used, available spare and media errors on SSDs. Read them with `smartctl -a /dev/sda` or `smartctl -a /dev/nvme0` (smartmontools), and alert on changes.

## Endurance arithmetic

```python
def lifetime_years(tbw, daily_writes_gb, write_amplification):
    return tbw * 1000 / (daily_writes_gb * write_amplification) / 365

drives = {"consumer 1 TB (600 TBW)": 600, "datacentre 1.92 TB, 1 DWPD x 5 yr": 1.92 * 1 * 365 * 5,
          "datacentre 1.92 TB, 3 DWPD x 5 yr": 1.92 * 3 * 365 * 5}
workload_gb_per_day, wa = 800, 2.5      # database log + data writes; write amplification from the SSD's internals
print(f"workload: {workload_gb_per_day} GB/day host writes, write amplification {wa}")
for name, tbw in drives.items():
    print(f"{name:36} TBW {tbw:>7,.0f}  ->  {lifetime_years(tbw, workload_gb_per_day, wa):4.1f} years")
```

```text
workload: 800 GB/day host writes, write amplification 2.5
consumer 1 TB (600 TBW)              TBW     600  ->   0.8 years
datacentre 1.92 TB, 1 DWPD x 5 yr    TBW   3,504  ->   4.8 years
datacentre 1.92 TB, 3 DWPD x 5 yr    TBW  10,512  ->  14.4 years
```

**Write amplification** (the SSD writing more internally than the host sent, due to garbage collection and block erasure) depends on workload and free space: random small writes and full drives increase it; overprovisioning and TRIM reduce it. Match drive endurance to the workload: write-heavy databases need higher-DWPD drives.

## Common mistakes

- **Consumer SSDs under heavy write workloads** in servers.
- **SMR drives in RAID arrays** or ZFS pools needing fast rebuilds.
- **Ignoring SMART warnings** until a drive dies.
- **Buying all drives from the same batch** for an array (correlated failures).
- **Assuming SSDs never fail.**

## Try it

You're choosing storage for a backup server (40 TB, mostly sequential writes once a night) and a PostgreSQL server (2 TB, heavy random reads and writes). What media would you choose?

Possible answer: backup server: high-capacity CMR enterprise HDDs (not SMR) in a RAID 6 or RAIDZ2 array, as sequential throughput and cost per TB matter most, possibly plus tape or cloud for off-site copies. PostgreSQL: datacentre NVMe SSDs with enough endurance for the measured write rate (check TBW/DWPD against host writes with headroom for write amplification), mirrored, with power-loss protection, monitored via SMART/NVMe health logs.

## Summary

- HDDs offer cheap capacity with high latency; SATA SSDs are fast; NVMe SSDs are fastest; tape suits archives and offline copies.
- HDDs fail mechanically, SSDs wear out with writes; both suffer silent corruption.
- Monitor SMART/NVMe health and size SSD endurance from write rates, including write amplification.

## Key terms

- **HDD / SSD:** Hard disk drive / solid-state drive.
- **NVMe:** A protocol for fast SSDs over PCIe.
- **IOPS:** Input/output operations per second.
- **SMART:** Self-monitoring, analysis and reporting technology for drives.
- **TBW / DWPD:** SSD endurance ratings.
- **Write amplification:** Extra internal writes an SSD performs beyond host writes.
- **SMR:** Shingled magnetic recording, dense but slow for random writes.
