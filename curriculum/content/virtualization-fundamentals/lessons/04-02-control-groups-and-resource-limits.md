---
title: Control groups and resource limits
module: 4
position: 2
minutes: 40
objectives:
  - Limit CPU and memory with cgroups
  - Observe resource usage
  - Avoid noisy neighbours
skills: [virtual-infrastructure-operations]
sources:
  - title: "Linux kernel documentation: Control group v2"
    url: https://docs.kernel.org/admin-guide/cgroup-v2.html
  - title: "Docker documentation: Resource constraints"
    url: https://docs.docker.com/engine/containers/resource_constraints/
  - title: "Kubernetes: Resource management for pods and containers"
    url: https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/
---

## Why this matters

On a shared host, one runaway process can eat all the memory or CPU and slow everything else down: the **noisy neighbour** problem. **Control groups** (cgroups) are the Linux kernel feature that limits and accounts for resources used by groups of processes. They're what Docker's `--memory` and `--cpus`, Kubernetes requests and limits, systemd's resource settings and LXC/Proxmox container limits use underneath. Understanding them explains why a container gets "OOM-killed", why it's throttled, and how to size limits properly.

## What cgroups control

- **Memory**: a hard limit (`memory.max` in v2); exceeding it triggers the kernel's OOM killer inside the group; also soft limits and swap control.
- **CPU**: a quota per period (`cpu.max` = "50000 100000" means 50% of one CPU), and relative weights (`cpu.weight`) when CPUs are contended; `cpuset` pins to specific cores.
- **I/O**: bandwidth and IOPS limits per device (`io.max`), weights.
- **PIDs**: maximum number of processes (stops fork bombs).
- **Accounting**: usage statistics (`memory.current`, `cpu.stat`) used by monitoring tools.

Most current Linux distributions use **cgroup v2** (one unified hierarchy); some older or container hosts still use **v1** (separate hierarchies per controller), as this course's environment does.

## Limits in action

The example (running as root) creates a cgroup, applies a 100 MiB memory limit and a CPU quota of 25% of one core, and runs workloads inside it, with code for both cgroup versions:

```python
import os, subprocess, time, sys
V2 = os.path.exists("/sys/fs/cgroup/cgroup.controllers")
def make(name):
    if V2:
        path = f"/sys/fs/cgroup/{name}"; os.makedirs(path, exist_ok=True); return {"mem": path, "cpu": path}
    paths = {"mem": f"/sys/fs/cgroup/memory/{name}", "cpu": f"/sys/fs/cgroup/cpu/{name}"}
    for p in paths.values(): os.makedirs(p, exist_ok=True)
    return paths
cg = make("lesson_limits")
open(f"{cg['mem']}/memory.max" if V2 else f"{cg['mem']}/memory.limit_in_bytes", "w").write(str(100 * 1024 * 1024))
if V2: open(f"{cg['cpu']}/cpu.max", "w").write("25000 100000")
else: open(f"{cg['cpu']}/cpu.cfs_period_us", "w").write("100000"); open(f"{cg['cpu']}/cpu.cfs_quota_us", "w").write("25000")
def run_in_cgroup(code):
    join = " && ".join(f"echo $$ > {p}/cgroup.procs" for p in set(cg.values()))
    return subprocess.run(["sh", "-c", f"{join} && exec {sys.executable} -c '{code}'"], capture_output=True, text=True)
print("cgroup version:", "v2" if V2 else "v1")
r = run_in_cgroup("b=[]\nfor i in range(30): b.append(bytearray(10*2**20)); print(10*(i+1), end=\" \", flush=True)")
print(f"allocating 10 MiB at a time: reached {r.stdout.split()[-1]} MiB, exit code {r.returncode} ({'killed by the OOM killer' if r.returncode == -9 or r.returncode == 137 else 'finished'})")
work = "import time\nt=time.time(); n=0\nwhile time.time()-t<2: n+=1\nprint(n)"
free = subprocess.run([sys.executable, "-c", work], capture_output=True, text=True).stdout.strip()
limited = run_in_cgroup(work).stdout.strip()
print(f"busy loop for 2 s: unlimited {int(free):,} iterations, limited to 25% CPU {int(limited):,} iterations ({int(limited) / int(free):.0%})")
for p in set(cg.values()): os.rmdir(p)
```

```text
cgroup version: v1
allocating 10 MiB at a time: reached 90 MiB, exit code -9 (killed by the OOM killer)
busy loop for 2 s: unlimited 21,921,568 iterations, limited to 25% CPU 4,900,117 iterations (22%)
```

The memory-hungry process was killed as soon as it crossed 100 MiB: the rest of the host was protected. The CPU-limited busy loop did roughly a quarter of the work of the unlimited one in the same wall time, because the kernel let it run only 25 ms in every 100 ms period (the exact share varies with load on this shared machine). The same mechanisms appear as `docker run --memory 100m --cpus 0.25`, Kubernetes `limits: {memory: 100Mi, cpu: 250m}`, or `systemd-run -p MemoryMax=100M -p CPUQuota=25%`.

## Sizing limits well

- Set **memory limits** from measured peak usage plus headroom; too low causes OOM kills, none at all risks noisy neighbours.
- For CPU, prefer **requests/weights** for fair sharing and be careful with hard **CPU limits**: they cause throttling even when the host is idle, which can add latency to bursty services.
- Watch **throttling** (`cpu.stat` nr_throttled) and **OOM kill** counts in monitoring.
- Set **PID limits** to stop runaway forks.
- The same thinking applies to VMs: reservations, limits and shares in vSphere or Proxmox.

## Common mistakes

- **No memory limits** on shared hosts.
- **Memory limits below real peak usage**, causing repeated OOM kills.
- **Tight CPU limits on latency-sensitive services.**
- **Ignoring throttling metrics.**
- **Java or other runtimes not aware of container limits** (old JVMs sized heaps from host memory).

## Try it

A container keeps restarting with exit code 137 under load. What does that mean and how do you fix it?

Possible answer: exit code 137 is 128 + 9: the process was killed with SIGKILL, usually by the OOM killer because it exceeded its cgroup memory limit (`docker inspect` shows OOMKilled true; Kubernetes shows reason OOMKilled). Measure real peak memory under load, check for leaks, configure the runtime to respect the limit (JVM -XX:MaxRAMPercentage, Node --max-old-space-size), and set the limit above the measured peak with headroom.

## Summary

- cgroups limit and account CPU, memory, I/O and process counts for groups of processes; v2 unifies them in one hierarchy.
- Exceeding a memory limit triggers the OOM killer; CPU quotas throttle work to the allowed share.
- Size limits from measurements, prefer fair-share CPU settings for latency-sensitive services, and monitor OOM kills and throttling.

## Key terms

- **cgroup:** A Linux control group limiting and accounting resources.
- **OOM killer:** The kernel mechanism that kills processes when memory runs out.
- **CPU quota / period:** Allowed CPU time per scheduling period.
- **Throttling:** Pausing a group that has used its CPU quota.
- **Noisy neighbour:** A workload that degrades others on the same host.
