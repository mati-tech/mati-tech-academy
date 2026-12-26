---
title: Virtual CPUs, memory and devices
module: 1
position: 3
minutes: 40
objectives:
  - Size virtual CPUs and memory
  - Explain overcommitment and ballooning
  - Choose emulated or paravirtual devices
skills: [hypervisor-vm-management]
sources:
  - title: "VMware: Performance best practices for vSphere"
    url: https://www.vmware.com/docs/vsphere-esxi-vcenter-server-80-performance-best-practices
  - title: "Linux kernel documentation: KSM (kernel samepage merging)"
    url: https://docs.kernel.org/admin-guide/mm/ksm.html
  - title: "Red Hat: Virtualization tuning and optimization guide (virtio, NUMA)"
    url: https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_and_managing_virtualization/optimizing-virtual-machine-performance-in-rhel_configuring-and-managing-virtualization
---

## Why this matters

A VM's virtual hardware is configurable in seconds, and that's exactly the danger: it's easy to give every VM 8 vCPUs and 32 GB "to be safe", and then wonder why the host is slow. Hypervisors share CPUs and memory between VMs, sometimes promising more than physically exists (**overcommitment**). Understanding how virtual CPUs are scheduled, how memory is reclaimed, and which virtual devices are fast lets you size VMs well and pack more onto each host without hurting performance.

## Virtual CPUs

Each vCPU is a thread the hypervisor schedules onto physical cores (or hyper-threads). Overcommitting vCPUs (more vCPUs than physical cores in total) is normal because most VMs are idle most of the time. Problems appear when many vCPUs want to run at once: VMs wait for a physical core, measured as **CPU ready** (VMware) or **steal time** (Linux guests, `%st` in `top`). Large VMs suffer most, because all their vCPUs need scheduling. Rules of thumb: start small (2 vCPUs), add when measurements show sustained high usage, and keep VMs within one **NUMA node** (the cores and memory attached to one CPU socket) when possible.

## Memory

Memory overcommitment is riskier than CPU overcommitment, because memory can't be time-shared. Hypervisors reclaim memory with, in order of preference:

1. **Page sharing / KSM**: identical pages (for example many VMs running the same OS) are stored once.
2. **Ballooning**: a driver inside the guest "inflates", asking the guest OS to free memory it isn't really using, which the hypervisor gives to other VMs.
3. **Compression** of rarely used pages.
4. **Host swapping**: the hypervisor pages VM memory to disk. Very slow; a sign the host is overcommitted.

## A host under memory pressure

The example models a host with 256 GB RAM running VMs whose configured memory exceeds the physical RAM, and shows how the hypervisor's reclamation steps cover the gap as demand rises:

```python
host_gb = 256
vms = [("db-01", 64, 0.85), ("app-01", 32, 0.55), ("app-02", 32, 0.50), ("web-01", 16, 0.35), ("web-02", 16, 0.35),
       ("ci-runner", 48, 0.70), ("file-01", 24, 0.30), ("vdi-pool", 96, 0.45)]          # name, configured GB, share actively used
configured = sum(c for _, c, _ in vms)
print(f"configured {configured} GB on a {host_gb} GB host: overcommit ratio {configured / host_gb:.2f}")
def reclaim(load_factor):
    active = sum(c * min(1.0, u * load_factor) for _, c, u in vms)
    need = max(0.0, active + 8 - host_gb)                     # 8 GB for the hypervisor itself
    steps, left = [], need
    for name, capacity in [("page sharing (KSM)", 0.06 * active),                 # identical pages stored once
                           ("ballooning", 0.5 * (configured - active)),          # half of the memory guests hold but don't use
                           ("compression", 0.05 * active)]:
        take = max(0.0, min(left, capacity)); left -= take
        if take >= 0.5: steps.append(f"{name} {take:.0f} GB")
    if left >= 0.5: steps.append(f"HOST SWAPPING {left:.0f} GB -> severe slowdown")
    return active, steps
for lf in (1.0, 1.4, 1.6, 2.0):
    active, steps = reclaim(lf)
    print(f"demand x{lf}: active memory {active:.0f} GB -> {', '.join(steps) if steps else 'fits in RAM, no reclamation'}")
```

```text
configured 328 GB on a 256 GB host: overcommit ratio 1.28
demand x1.0: active memory 183 GB -> fits in RAM, no reclamation
demand x1.4: active memory 244 GB -> fits in RAM, no reclamation
demand x1.6: active memory 264 GB -> page sharing (KSM) 16 GB
demand x2.0: active memory 299 GB -> page sharing (KSM) 18 GB, ballooning 14 GB, compression 15 GB, HOST SWAPPING 4 GB -> severe slowdown
```

With normal demand, the configured overcommit of 1.28 costs nothing because VMs use only part of what they were given. As demand rises, the hypervisor first uses cheap techniques (sharing identical pages, ballooning idle memory inside guests), then compression; when those run out, it swaps VM memory to disk and every VM on the host slows down. Production databases and latency-sensitive VMs often get **memory reservations** so they're never reclaimed, and many teams keep memory overcommitment modest.

## Virtual devices

- **Emulated** devices imitate real hardware (e1000 NIC, IDE/SATA disks): any guest works out of the box, but slowly.
- **Paravirtual** devices (virtio-net, virtio-blk/scsi, VMXNET3, PVSCSI, Hyper-V synthetic) are designed for VMs: much faster; need drivers (built into Linux; installed with guest tools on Windows).
- **Passthrough** (PCI passthrough, SR-IOV virtual functions, GPU passthrough or vGPU) gives a VM direct access to hardware for near-native performance, at the cost of live migration and flexibility.
- Install **guest tools/agents** (VMware Tools, qemu-guest-agent, Hyper-V integration services) for clean shutdown, time sync, IP reporting and ballooning.

## Common mistakes

- **Oversizing vCPUs**, increasing CPU ready for everyone.
- **Ignoring steal time** inside guests.
- **Aggressive memory overcommitment** leading to host swapping.
- **No guest tools**, so ballooning and clean shutdowns don't work.
- **Passthrough** for VMs that need live migration.

## Try it

A VM with 16 vCPUs runs a web application that uses about 20% CPU on average, and users report it's sluggish at peak times. Monitoring shows high CPU ready. What do you do?

Possible answer: reduce it to fewer vCPUs (for example 4–6), because a wide VM must wait for many physical cores to be free at once and suffers more CPU ready; 20% of 16 vCPUs is about 3 vCPUs of real work. Check host-level contention (other VMs, total vCPU-to-core ratio), keep the VM within one NUMA node, and scale out with more small VMs behind a load balancer if peak demand truly needs more.

## Summary

- vCPUs are scheduled threads; overcommitment is normal but causes CPU ready or steal time under contention; size small and grow from measurements.
- Memory overcommitment relies on page sharing, ballooning and compression; host swapping means the host is overloaded.
- Prefer paravirtual devices with guest tools; use passthrough only when performance needs outweigh flexibility.

## Key terms

- **vCPU:** A virtual CPU scheduled on physical cores.
- **CPU ready / steal time:** Time a vCPU waits for a physical core.
- **Overcommitment:** Allocating more virtual resources than physically exist.
- **Ballooning:** A guest driver freeing memory for the hypervisor to reuse.
- **NUMA node:** A CPU socket with its directly attached memory.
- **SR-IOV:** Hardware that presents virtual functions of a device directly to VMs.
