---
title: Capacity planning and performance
module: 5
position: 2
minutes: 40
objectives:
  - Plan host capacity
  - Recognise CPU ready and memory pressure
  - Right-size virtual machines
skills: [virtual-infrastructure-operations]
sources:
  - title: "VMware: Performance best practices for vSphere"
    url: https://www.vmware.com/docs/vsphere-esxi-vcenter-server-80-performance-best-practices
  - title: "Brendan Gregg: The USE method"
    url: https://www.brendangregg.com/usemethod.html
  - title: "Proxmox VE: Monitoring and metrics (external metric server)"
    url: https://pve.proxmox.com/wiki/External_Metric_Server
---

## Why this matters

A virtual platform that's too small makes every VM slow; one that's too big wastes money on hardware and licences (often priced per core). **Capacity planning** sizes hosts and clusters from real demand, failure tolerance and growth, and **right-sizing** gives each VM what it needs, not what someone guessed years ago. Most clusters have both problems at once: a few starved VMs and many oversized ones.

## The inputs

- **Demand**: measured CPU (GHz or cores at peak), memory (active and configured), storage capacity and IOPS, network throughput per VM, over weeks including peaks (month-end, backups).
- **Ratios**: acceptable vCPU-to-physical-core ratio (often 3–5:1 for general workloads, 1:1 for latency-critical), memory overcommit policy (often none for production).
- **Failure tolerance**: N+1 (survive one host) or N+2 for larger clusters or during maintenance.
- **Growth** and planning horizon (usually 3 years for hardware).
- **Utilisation targets**: keep peaks below about 70–80% to absorb spikes.

## Sizing a cluster

The example sizes a cluster for a set of VMs measured at peak, with growth, a vCPU ratio, no memory overcommit and N+1, for two host models, and finds which resource limits each:

```python
import math
vms = {"general app VMs": (60, 4, 16, 1.2, 9.0), "databases": (6, 8, 64, 5.0, 48.0), "VDI desktops": (150, 2, 4, 0.4, 2.5),
       "infrastructure (DC, DNS, monitoring)": (10, 2, 8, 0.3, 4.0)}            # count, vCPU, GB configured, peak cores used, peak GB active
growth, years = 0.15, 3
vcpus = sum(n * v for n, v, *_ in vms.values()); cfg_gb = sum(n * g for n, _, g, *_ in vms.values())
peak_cores = sum(n * c for n, *_, c, _ in vms.values()); peak_gb = sum(n * a for n, *_, a in vms.values())
f = (1 + growth) ** years
print(f"today: {vcpus} vCPUs, {cfg_gb} GB configured, peak {peak_cores:.0f} cores busy, {peak_gb:.0f} GB active; growth factor in {years} years {f:.2f}")
need_cores = max(peak_cores * f / 0.75, vcpus * f / 4)                  # 75% peak target, max 4:1 vCPU ratio
need_gb = cfg_gb * f / 0.9                                              # no overcommit, 10% for hypervisor and headroom
for model, cores, gb in [("2 x 32 cores, 768 GB", 64, 768), ("2 x 48 cores, 1,536 GB", 96, 1536)]:
    by_cpu, by_mem = math.ceil(need_cores / cores), math.ceil(need_gb / gb)
    hosts = max(by_cpu, by_mem) + 1                                       # N+1
    print(f"{model:24}: CPU needs {by_cpu} hosts, memory needs {by_mem} -> {hosts} hosts with N+1 "
          f"({'memory' if by_mem > by_cpu else 'CPU' if by_cpu > by_mem else 'both'} is the limit); {hosts * cores} cores to license")
oversized = [(k, n) for k, (n, v, g, c, a) in vms.items() if a / g < 0.5 or c / v < 0.25]
print("candidates for right-sizing (using < 50% of memory or < 25% of vCPUs at peak):", oversized)
```

```text
today: 608 vCPUs, 2024 GB configured, peak 165 cores busy, 1243 GB active; growth factor in 3 years 1.52
2 x 32 cores, 768 GB    : CPU needs 6 hosts, memory needs 5 -> 7 hosts with N+1 (CPU is the limit); 448 cores to license
2 x 48 cores, 1,536 GB  : CPU needs 4 hosts, memory needs 3 -> 5 hosts with N+1 (CPU is the limit); 480 cores to license
candidates for right-sizing (using < 50% of memory or < 25% of vCPUs at peak): [('VDI desktops', 150), ('infrastructure (DC, DNS, monitoring)', 10)]
```

In both designs CPU is the constraint: peak busy cores, grown for three years and kept under 75%, need about 334 physical cores. The larger hosts need two fewer servers (less rack space, power and maintenance) but 32 more cores in total because of rounding up, and many licences (Windows Server Datacenter, VMware, some databases) are priced per physical core, so the host choice is also a licence decision: compare total cost, not just server prices. The right-sizing check flags VM groups using well under their allocation: shrinking them frees capacity before buying hardware.

## Signs of trouble

| Resource | Symptom | Where to look |
|---|---|---|
| CPU | High **CPU ready** / steal time, co-stop for wide VMs | Hypervisor performance charts, `top` %st in guests |
| Memory | Ballooning, compression, host swapping | Host memory state, guest swap usage |
| Storage | High latency (ms per I/O), queueing | Datastore latency, `iostat` in guests |
| Network | Dropped packets, saturated uplinks | vSwitch and NIC statistics |

The **USE method** (utilisation, saturation, errors) for each resource is a quick systematic check.

## Common mistakes

- **Sizing from configured rather than measured demand** (or the reverse, ignoring reservations).
- **Ignoring N+1** in capacity plans.
- **Average instead of peak** utilisation.
- **Oversized VMs** never revisited.
- **Forgetting licence costs per core.**

## Try it

A cluster's average CPU use is 35%, but users complain about slowness every morning at 9:00. What would you check?

Possible answer: averages hide peaks: look at 9:00 specifically (logins, VDI boot storms, antivirus scans, scheduled jobs); check CPU ready and storage latency at that time; check whether many VMs start or update at once; spread scheduled tasks, stagger VDI boots or pre-boot desktops, right-size oversized VMs that cause co-scheduling waits, and plan capacity for the peak, not the average.

## Summary

- Capacity planning combines measured peak demand, ratios, failure tolerance, growth and utilisation targets.
- The limiting resource depends on host design; per-core licensing makes host choice a cost decision too.
- Watch CPU ready, memory reclamation, storage latency and network drops; right-size VMs before buying hardware.

## Key terms

- **Capacity planning:** Estimating resources needed now and in future.
- **N+1:** Capacity to lose one host and still run all workloads.
- **Right-sizing:** Adjusting VM resources to actual needs.
- **CPU ready:** Time a vCPU waits for a physical CPU.
- **USE method:** Checking utilisation, saturation and errors for each resource.
