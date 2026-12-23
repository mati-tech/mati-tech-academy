---
title: Capacity planning and efficiency
module: 3
position: 2
minutes: 30
objectives:
  - Forecast growth
  - Use thin provisioning, compression and deduplication
  - Tier hot and cold data
skills: [storage-systems]
sources:
  - title: "Wikipedia: Data deduplication"
    url: https://en.wikipedia.org/wiki/Data_deduplication
  - title: "Wikipedia: Thin provisioning"
    url: https://en.wikipedia.org/wiki/Thin_provisioning
  - title: "OpenZFS documentation"
    url: https://openzfs.github.io/openzfs-docs/
---

## Why this matters

Running out of storage is an outage: databases stop accepting writes, VMs pause, backups fail. Buying storage takes weeks or months (budget approval, delivery, installation), so you must see shortage coming well in advance. At the same time, efficiency techniques can stretch capacity, with trade-offs you need to understand.

## Forecasting

1. Measure **used capacity over time** (weekly or monthly), per system and data type.
2. Fit a trend (linear for steady growth, compound for growing businesses), and add known events (a new product, a regulation requiring longer retention).
3. Account for **overheads**: RAID or erasure coding, filesystem reserve, snapshots, backup copies (often 3–5× the primary data), and keep **headroom** (many systems degrade above 80–85% full).
4. Compare the date you hit the threshold with **procurement lead time**.

```python
import math

used_tb, monthly_growth = 62.0, 0.035          # 3.5% per month compound
usable_tb, threshold, lead_time_months = 100.0, 0.80, 4

months_to_threshold = math.log(usable_tb * threshold / used_tb) / math.log(1 + monthly_growth)
print(f"now {used_tb} TB of {usable_tb} TB usable ({used_tb / usable_tb:.0%})")
print(f"reaches {threshold:.0%} in {months_to_threshold:.1f} months; order by month {months_to_threshold - lead_time_months:.1f}")
for years in (1, 2, 3):
    print(f"in {years} year(s): {used_tb * (1 + monthly_growth) ** (12 * years):6.1f} TB")
```

```text
now 62.0 TB of 100.0 TB usable (62%)
reaches 80% in 7.4 months; order by month 3.4
in 1 year(s):   93.7 TB
in 2 year(s):  141.6 TB
in 3 year(s):  213.9 TB
```

## Efficiency techniques

- **Thin provisioning**: volumes present more capacity than is physically allocated, consuming space only when written. Efficient, but the pool can be **overcommitted**: if everyone fills their volumes, writes fail. Monitor actual pool usage and set alerts well below 100%.
- **Compression**: transparent compression (ZFS lz4/zstd, array inline compression) often saves 1.5–3× on text, logs and databases, little on already-compressed media; modern algorithms cost little CPU.
- **Deduplication**: storing identical chunks once. Huge savings for backups and VM images (many copies of the same OS), little for unique data; needs memory for the dedup table and can slow writes. Most valuable in **backup** systems (lesson 4.2).

```python
import hashlib, os, random
random.seed(3)

def chunks(data, size=4096): return [data[i:i + size] for i in range(0, len(data), size)]

os_image = os.urandom(4096 * 200)                           # common base image (800 KiB)
vms = []
for i in range(10):                                         # ten VMs: same base, each with its own small changes
    vm = bytearray(os_image)
    for _ in range(5):
        pos = random.randrange(0, len(vm) - 4096)
        vm[pos:pos + 4096] = os.urandom(4096)
    vms.append(bytes(vm) + os.urandom(4096 * 20))           # plus unique data
total = sum(len(v) for v in vms)
unique = {hashlib.sha256(c).digest() for v in vms for c in chunks(v)}
stored = len(unique) * 4096
print(f"logical {total / 1024:,.0f} KiB, stored after dedup {stored / 1024:,.0f} KiB, ratio {total / stored:.1f}:1")
```

```text
logical 8,800 KiB, stored after dedup 2,000 KiB, ratio 4.4:1
```

## Tiering and data lifecycle

Most data is rarely accessed after a few weeks. **Tiering** places hot data on fast media (NVMe), warm data on HDDs, and cold data on object storage archive classes or tape, automatically by access patterns or policies. Combine with **retention policies**: delete what you no longer need (legal holds aside), which is the cheapest efficiency technique of all.

## Common mistakes

- **No trend data**, discovering shortage when a disk fills.
- **Overcommitted thin pools** without alerts.
- **Dedup on primary storage** for data that doesn't deduplicate, wasting RAM and performance.
- **Forgetting backup and snapshot capacity** when growing primary storage.
- **Keeping everything forever.**

## Try it

A file server holds 40 TB growing 2 TB per month, on a 70 TB usable array. Procurement takes 3 months. When should you order, and what else could buy time?

Possible answer: at 80% (56 TB) you have (56 − 40) / 2 = 8 months; order by month 5 at the latest (sooner if growth is accelerating). To buy time: enable compression if not already on, find and archive cold data (files untouched for over a year) to object storage or tape, apply retention policies to old projects, clean up duplicates, and check snapshot space; also plan backup capacity growth in parallel.

## Summary

- Forecast capacity from measured trends plus known events, including overheads and headroom, and order ahead of lead time.
- Thin provisioning, compression and deduplication improve efficiency but need monitoring and fit specific data.
- Tier data by temperature and delete what you don't need.

## Key terms

- **Capacity planning:** Forecasting storage needs and acting before shortage.
- **Thin provisioning:** Allocating physical space only when data is written.
- **Overcommitment:** Promising more capacity than physically exists.
- **Deduplication:** Storing identical data chunks once.
- **Tiering:** Placing data on media by access frequency.
