---
title: Storage performance
module: 3
position: 1
minutes: 30
objectives:
  - Measure IOPS, throughput and latency
  - Match storage to workload patterns
  - Benchmark responsibly
skills: [storage-systems]
sources:
  - title: "fio documentation"
    url: https://fio.readthedocs.io/en/latest/
  - title: "Brendan Gregg: Linux performance (iostat, USE method)"
    url: https://www.brendangregg.com/linuxperf.html
  - title: "Wikipedia: Little's law"
    url: https://en.wikipedia.org/wiki/Little%27s_law
---

## Why this matters

"The storage is slow" is one of the most common complaints in IT, and one of the most often misdiagnosed. Performance has several dimensions, and a system tuned for one (big sequential backups) can be terrible at another (thousands of small database writes). Measuring the right things prevents expensive wrong purchases.

## Three measures

- **IOPS**: operations per second (most relevant for small random I/O: databases, virtual machines, mail servers).
- **Throughput** (MB/s): data volume per second (relevant for large sequential I/O: backups, video, analytics scans).
- **Latency**: time per operation (ms or µs), the number users actually feel. Look at percentiles (p99), not just averages.

They're linked: **throughput = IOPS × I/O size**, and by **Little's law**, the number of operations in flight (queue depth) = IOPS × latency.

```python
def throughput_mb(iops, io_kib): return iops * io_kib / 1024

print("same device, different I/O sizes:")
for io_kib, iops in [(4, 90_000), (64, 22_000), (1024, 1_600)]:
    print(f"  {io_kib:>5} KiB x {iops:>6,} IOPS = {throughput_mb(iops, io_kib):7.0f} MB/s")

print("\nwhat a queue depth buys (Little's law: IOPS = queue depth / latency):")
for name, latency_ms in [("HDD", 8.0), ("SATA SSD", 0.12), ("NVMe SSD", 0.03)]:
    for qd in (1, 32):
        ideal = qd / (latency_ms / 1000)
        print(f"  {name:9} latency {latency_ms:5.2f} ms, QD {qd:>2}: up to {ideal:>10,.0f} IOPS"
              + ("  (an HDD can't really parallelise: one set of heads)" if name == "HDD" and qd == 32 else ""))
```

```text
same device, different I/O sizes:
      4 KiB x 90,000 IOPS =     352 MB/s
     64 KiB x 22,000 IOPS =    1375 MB/s
   1024 KiB x  1,600 IOPS =    1600 MB/s

what a queue depth buys (Little's law: IOPS = queue depth / latency):
  HDD       latency  8.00 ms, QD  1: up to        125 IOPS
  HDD       latency  8.00 ms, QD 32: up to      4,000 IOPS  (an HDD can't really parallelise: one set of heads)
  SATA SSD  latency  0.12 ms, QD  1: up to      8,333 IOPS
  SATA SSD  latency  0.12 ms, QD 32: up to    266,667 IOPS
  NVMe SSD  latency  0.03 ms, QD  1: up to     33,333 IOPS
  NVMe SSD  latency  0.03 ms, QD 32: up to  1,066,667 IOPS
```

These are upper bounds from latency alone; real devices also hit interface and controller limits (SATA tops out near 100,000 IOPS, so the SATA QD 32 figure is unreachable in practice). At queue depth 1 (a single-threaded application waiting for each I/O), latency limits IOPS no matter how many parallel operations the device could handle; flash devices need parallelism (many threads or async I/O) to reach their rated numbers.

## Workload patterns

| Workload | Pattern | What matters |
|---|---|---|
| OLTP database | Small (8–16 KiB) random reads/writes, synchronous log writes | Latency, IOPS, fsync speed |
| Virtual machines | Mixed random ("I/O blender") | IOPS, latency consistency |
| File server | Mixed, metadata-heavy | Latency, caching |
| Backups, media, analytics | Large sequential | Throughput |
| Logs | Sequential appends | Throughput, endurance |

Other factors: read/write ratio, cache hit rates (RAM, controller cache, SSD tiers), RAID write penalties (RAID 5 turns one small write into four I/Os; RAID 6 into six), network latency for NAS/SAN, and noisy neighbours on shared storage.

## Measuring

- **Observe production first**: `iostat -x 1` (r/s, w/s, rkB/s, wkB/s, await, %util), `pidstat -d`, `iotop`, Windows Performance Monitor (Avg. Disk sec/Transfer), array and cloud metrics. High await with low throughput suggests random I/O limits or contention; queue lengths show saturation.
- **Benchmark with `fio`** using a profile that matches the workload:

```text
fio --name=oltp --filename=/mnt/test/fio.dat --size=20G --direct=1 --ioengine=libaio \
    --rw=randrw --rwmixread=70 --bs=8k --iodepth=32 --numjobs=4 --runtime=120 --time_based --group_reporting
```

Benchmark responsibly: never point `fio` at a device with data (it can overwrite it), use `--direct=1` to bypass the page cache, run long enough to get past caches and SSD burst behaviour, and test on non-production systems or in maintenance windows.

## Common mistakes

- **Quoting sequential MB/s** for a random-I/O database workload.
- **Average latency only**, hiding p99 spikes.
- **Benchmarking the cache** (small test files, buffered I/O).
- **Single-threaded tests on flash**, underestimating it, or vendor numbers at queue depth 256 that applications never reach.
- **Blaming storage** when the bottleneck is CPU, network or application locking.

## Try it

A VM host reports `await` of 45 ms and `%util` near 100% on its datastore, but only 40 MB/s throughput. Users complain. What's likely, and what would you check?

Possible answer: the datastore is IOPS- or latency-bound by small random I/O (for example 40 MB/s at 8 KiB is about 5,000 IOPS, beyond what an HDD-based RAID 5/6 array delivers with its write penalty). Check r/s and w/s, average I/O size, read/write mix, which VMs generate the load (noisy neighbour), array cache and RAID level; options include moving hot VMs to SSD/NVMe storage, RAID 10, adding cache, or fixing the application causing excessive I/O.

## Summary

- IOPS, throughput and latency are distinct; throughput = IOPS × size, and Little's law links IOPS, latency and queue depth.
- Match storage to workload patterns; consider caches, RAID penalties and contention.
- Observe production with iostat and similar tools, and benchmark carefully with fio profiles that resemble real workloads.

## Key terms

- **IOPS:** I/O operations per second.
- **Throughput:** Data transferred per second.
- **Latency:** Time to complete one operation.
- **Queue depth:** Number of outstanding I/O operations.
- **Little's law:** Items in system = arrival rate × time in system.
- **RAID write penalty:** Extra I/Os per write caused by parity.
