---
title: System resources and the USE method
module: 3
position: 2
minutes: 35
objectives:
  - Apply the USE method
  - Measure CPU, memory, disk and network
  - Recognise saturation and errors
skills: [performance-diagnosis]
sources:
  - title: "Brendan Gregg: The USE method"
    url: https://www.brendangregg.com/usemethod.html
  - title: "Linux kernel documentation: Pressure stall information (PSI)"
    url: https://docs.kernel.org/accounting/psi.html
  - title: "Brendan Gregg: Linux performance analysis in 60,000 milliseconds"
    url: https://netflixtechblog.com/linux-performance-analysis-in-60-000-milliseconds-accc10403c55
---

## Why this matters

When a service is slow, people jump to favourite theories: "it's the database", "we need more CPU". Brendan Gregg's **USE method** replaces guessing with a checklist: for every resource, check **Utilisation**, **Saturation** and **Errors**. In minutes it narrows a problem to a specific resource and rules out others, which is exactly what you need at the knee of a load test or in the middle of an incident.

## The method

For each resource (CPUs, memory, disks, network interfaces, and software resources like thread pools, connection pools, locks, file descriptors):

- **Utilisation**: how busy it is (percent of time or capacity used).
- **Saturation**: how much work is waiting (queue length, run queue, swap activity, waits).
- **Errors**: error events (disk errors, dropped packets, failed allocations, connection timeouts).

A resource at 100% utilisation with a growing queue is a bottleneck; high utilisation without saturation may be fine; errors can explain retries and latency even at low utilisation.

| Resource | Utilisation | Saturation | Errors |
|---|---|---|---|
| CPU | `mpstat`, `top` (user + system %) | Run queue (`vmstat` r > cores), load average, PSI `cpu` | Rare (machine check errors) |
| Memory | Used vs available (`free`) | Swapping (`vmstat` si/so), PSI `memory`, OOM kills | Allocation failures, OOM killer logs |
| Disk | `iostat -x` %util | Average queue size, await | Device errors in `dmesg` |
| Network | Throughput vs link speed (`sar -n DEV`) | Socket backlogs, retransmits | Drops, errors (`ip -s link`), TCP resets |
| Thread / connection pool | Active / max | Waiting requests, wait time | Timeouts, rejections |

Linux **pressure stall information** (`/proc/pressure/{cpu,memory,io}`) directly reports the share of time tasks were stalled waiting for each resource: an excellent saturation metric.

## Measuring from /proc

The tools read kernel counters; you can too. This measures CPU utilisation, run queue and CPU pressure while a deliberately CPU-heavy load (more busy processes than cores) runs:

```python
import os, time, multiprocessing as mp

def cpu_times():
    f = open("/proc/stat").readline().split()[1:]
    v = list(map(int, f)); idle = v[3] + v[4]          # idle + iowait
    return sum(v), idle

def snapshot(label, seconds=2.0):
    t1, i1 = cpu_times(); time.sleep(seconds); t2, i2 = cpu_times()
    util = 1 - (i2 - i1) / (t2 - t1)
    load1 = os.getloadavg()[0]
    running = int([l for l in open("/proc/stat") if l.startswith("procs_running")][0].split()[1])
    psi = open("/proc/pressure/cpu").readline().split()[1]            # 'avg10=...'
    print(f"{label:28} CPU util {util:5.0%}  running tasks {running:2}  load1 {load1:4.1f}  cpu pressure {psi}")

def burn(stop_at):
    while time.time() < stop_at: pass

cores = os.cpu_count()
print(f"cores: {cores}")
snapshot("idle")
stop = time.time() + 14
procs = [mp.Process(target=burn, args=(stop,)) for _ in range(cores * 3)]
for p in procs: p.start()
time.sleep(10)                                         # let the 10-second pressure average catch up
snapshot(f"{cores * 3} busy processes")
for p in procs: p.join()
mem = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}
print(f"memory: {mem['MemAvailable'] / 1024 / 1024:.1f} GiB available of {mem['MemTotal'] / 1024 / 1024:.1f} GiB; "
      f"swap used {(mem['SwapTotal'] - mem['SwapFree']) / 1024:.0f} MiB")
```

```text
cores: 2
idle                         CPU util    0%  running tasks  1  load1  0.2  cpu pressure avg10=0.00
6 busy processes             CPU util  100%  running tasks  7  load1  1.4  cpu pressure avg10=67.92
memory: 7.4 GiB available of 7.8 GiB; swap used 0 MiB
```

Under load, utilisation hits 100% (that alone doesn't prove a problem), but the run queue shows more runnable tasks than cores and CPU pressure rises: tasks are waiting for CPU, which adds latency. That's saturation.

## A quick checklist

Netflix's "Linux performance analysis in 60 seconds" runs: `uptime`, `dmesg | tail`, `vmstat 1`, `mpstat -P ALL 1`, `pidstat 1`, `iostat -xz 1`, `free -m`, `sar -n DEV 1`, `sar -n TCP,ETCP 1`, `top`. Together they cover USE for the main resources. In containers and Kubernetes, also check **CPU throttling** (`cpu.stat` nr_throttled in cgroups): a container hitting its CPU limit is saturated even if the node is idle.

## Common mistakes

- **Looking only at utilisation**, missing saturation and errors.
- **Ignoring software resources** (pools, locks, file descriptors).
- **Averages over long windows** hiding short saturation bursts.
- **Missing container limits and throttling.**
- **Blaming the last thing that changed** without evidence.

## Try it

A service's latency rises at peak. Node CPU is 55%, but the container's `cpu.stat` shows `nr_throttled` climbing fast, and its CPU limit is 2 cores. What is happening?

Possible answer: the container is hitting its 2-core CPU quota and being throttled by the cgroup scheduler (saturation at the container level), even though the node has spare CPU. Requests wait during throttled periods, increasing latency. Raise or remove the limit (keep requests sensible), add replicas, or reduce CPU per request; then confirm throttling drops.

## Summary

- The USE method checks utilisation, saturation and errors for every hardware and software resource.
- Saturation signals (run queues, swap, PSI, pool waits, throttling) reveal bottlenecks that utilisation alone can't.
- Use quick checklists of standard tools, and include containers, pools and locks.

## Key terms

- **USE method:** Utilisation, saturation, errors for each resource.
- **Run queue:** Tasks ready to run waiting for a CPU.
- **Pressure stall information (PSI):** Linux metrics for time stalled on CPU, memory or I/O.
- **CPU throttling:** A cgroup limiting a container's CPU time.
- **Load average:** Average number of runnable (and uninterruptible) tasks.
