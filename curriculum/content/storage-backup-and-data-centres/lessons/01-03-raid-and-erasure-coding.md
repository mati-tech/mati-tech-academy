---
title: RAID and erasure coding
module: 1
position: 3
minutes: 35
objectives:
  - Compare RAID levels
  - Calculate usable capacity and failure tolerance
  - Explain rebuild risk and erasure coding
skills: [storage-systems]
sources:
  - title: "Wikipedia: Standard RAID levels"
    url: https://en.wikipedia.org/wiki/Standard_RAID_levels
  - title: "OpenZFS documentation: RAIDZ"
    url: https://openzfs.github.io/openzfs-docs/Basic%20Concepts/RAIDZ.html
  - title: "Wikipedia: Erasure code"
    url: https://en.wikipedia.org/wiki/Erasure_code
---

## Why this matters

Single disks fail. **RAID** (redundant array of independent disks) combines several drives so that the data survives one or more failures and the system keeps running. Choosing the wrong level costs either capacity, performance or, during a rebuild, the data itself.

## RAID levels

| Level | How | Usable capacity (n disks of size S) | Survives | Notes |
|---|---|---|---|---|
| **RAID 0** | Striping, no redundancy | n × S | 0 failures | Fast, any failure loses everything |
| **RAID 1** | Mirroring | S (2-way) | 1 of 2 | Simple, fast reads |
| **RAID 5** | Striping + 1 parity | (n − 1) × S | 1 | Write penalty; risky rebuilds with large disks |
| **RAID 6** | Striping + 2 parity | (n − 2) × S | 2 | Good for large HDD arrays |
| **RAID 10** | Mirrors, striped | n/2 × S | 1 per mirror (possibly more) | Best write performance, fast rebuild |

ZFS uses RAIDZ1/Z2/Z3 (1, 2 or 3 parity) with checksums and copy-on-write, avoiding the RAID 5 "write hole". Hardware RAID controllers, Linux `mdadm`, ZFS, Windows Storage Spaces and storage arrays all implement these ideas.

## How parity works

RAID 5 stores the XOR of the data blocks in each stripe. XOR has a useful property: any one missing block equals the XOR of all the others.

```python
from functools import reduce

def xor(blocks): return bytes(reduce(lambda a, b: a ^ b, col) for col in zip(*blocks))

disks = [b"INVOICE-", b"2026-12-", b"TOTAL:45"]          # one stripe across three data disks
parity = xor(disks)
print("parity block:", parity.hex(" "))

failed = 1                                                # disk 1 dies
survivors = [d for i, d in enumerate(disks) if i != failed] + [parity]
rebuilt = xor(survivors)
print("rebuilt disk 1:", rebuilt, "| correct:", rebuilt == disks[failed])

def raid(level, n, size_tb):
    usable = {"0": n, "1": 1, "5": n - 1, "6": n - 2, "10": n // 2}[level] * size_tb
    tolerate = {"0": 0, "1": n - 1, "5": 1, "6": 2, "10": 1}[level]
    return usable, tolerate

print(f"\n{'level':6} {'disks':>5} {'usable TB':>10} {'efficiency':>11} {'survives':>9}")
for level, n in [("1", 2), ("5", 6), ("6", 6), ("10", 6), ("6", 12)]:
    usable, t = raid(level, n, 16)
    print(f"RAID {level:2} {n:>5} {usable:>10} {usable / (n * 16):>10.0%} {t:>9}")
```

```text
parity block: 2f 31 30 38 28 48 43 35
rebuilt disk 1: b'2026-12-' | correct: True

level  disks  usable TB  efficiency  survives
RAID 1      2         16        50%         1
RAID 5      6         80        83%         1
RAID 6      6         64        67%         2
RAID 10     6         48        50%         1
RAID 6     12        160        83%         2
```

## Rebuild risk

When a disk fails, the array is **degraded** until a replacement is rebuilt, which means reading every remaining disk in full. With modern 16–24 TB drives this takes many hours or days, during which:

- another disk may fail (drives from the same batch and age fail in clusters);
- an **unrecoverable read error** (URE) on a surviving disk can make a stripe unrecoverable in RAID 5;
- performance drops for users.

This is why **RAID 6 / RAIDZ2 or better** is the norm for large HDD arrays, why **hot spares** start rebuilds immediately, and why RAID 10 (fast rebuilds copying only one mirror) suits performance-critical databases. And again: RAID is not backup.

## Erasure coding

Large-scale storage (Ceph, MinIO, cloud object stores, HDFS) uses **erasure coding**: data is split into k data fragments plus m parity fragments (for example 8+3) spread across many disks, servers or even data centres; any k of the k + m fragments reconstruct the data. It's a generalisation of RAID parity, using Reed–Solomon or similar codes:

- 8+3 stores data at 1.375× overhead and survives any 3 losses (versus 3× overhead for triple replication surviving 2 losses);
- costs: more CPU, more network traffic to rebuild, higher latency for small writes, so hot small data is often replicated and colder data erasure coded.

## Common mistakes

- **RAID 0 for anything important.**
- **RAID 5 with large HDDs** in critical arrays.
- **No hot spare and no alerting**, so the array runs degraded for weeks.
- **Same-batch drives** failing together.
- **Thinking RAID replaces backups.**

## Try it

You have twelve 16 TB HDDs for a file server and need at least 120 TB usable with tolerance of two failures. Which layout?

Possible answer: RAID 6 (or RAIDZ2) across all twelve gives 10 × 16 = 160 TB usable and survives two failures; alternatively two RAIDZ2 groups of six (8 × 16 = 128 TB), which rebuild faster and give better IOPS but use more capacity for parity. Either meets the requirement; add a hot spare if a slot is available, monitor SMART and pool health, schedule scrubs, and back the data up separately.

## Summary

- RAID 0, 1, 5, 6 and 10 trade capacity, performance and failure tolerance differently; parity rebuilds missing data by XOR (and more complex codes for double parity).
- Rebuilds of large disks are long and risky; prefer double parity or mirrors, hot spares and monitoring.
- Erasure coding generalises parity across many nodes for efficient, durable large-scale storage.

## Key terms

- **RAID:** Combining disks for redundancy and/or performance.
- **Striping / mirroring / parity:** Splitting data across disks / duplicating it / storing recovery information.
- **Degraded array:** An array running with a failed member.
- **URE:** Unrecoverable read error.
- **Hot spare:** An idle disk that automatically replaces a failed one.
- **Erasure coding:** Splitting data into k data and m parity fragments, recoverable from any k.
