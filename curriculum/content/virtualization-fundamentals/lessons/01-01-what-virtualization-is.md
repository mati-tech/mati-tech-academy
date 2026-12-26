---
title: What virtualization is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain what virtualization does
  - Describe its benefits and costs
  - Recognise virtualized environments
skills: [hypervisor-vm-management]
sources:
  - title: "Popek and Goldberg: Formal requirements for virtualizable third generation architectures (1974)"
    url: https://dl.acm.org/doi/10.1145/361011.361073
  - title: "systemd-detect-virt manual"
    url: https://www.freedesktop.org/software/systemd/man/latest/systemd-detect-virt.html
  - title: "Red Hat: What is virtualization?"
    url: https://www.redhat.com/en/topics/virtualization/what-is-virtualization
---

## Why this matters

Almost every server you'll ever touch is virtual: company servers run on VMware, Hyper-V or Proxmox clusters, cloud instances are virtual machines, and containers add another layer on top. **Virtualization** lets one physical computer run many isolated operating systems at once, each believing it has its own hardware. It's why data centres need fewer servers, why a new server can be created in minutes instead of weeks, and why a crashed host doesn't have to mean a long outage.

## What virtualization does

A **hypervisor** (virtual machine monitor) sits between hardware and operating systems and gives each **virtual machine** (VM) its own virtual CPUs, memory, disks and network cards. The **guest** operating system runs unchanged (or nearly); the hypervisor shares the real hardware of the **host** between guests and keeps them isolated.

Other things are virtualized too: storage (virtual disks, software-defined storage), networks (virtual switches, overlays), desktops (VDI), and applications (containers, which share one kernel; module 4).

## Benefits and costs

| Benefits | Costs and risks |
|---|---|
| **Consolidation**: many lightly used servers on few hosts (higher utilisation, less power and space) | One host failure affects many VMs unless HA is in place |
| **Speed**: new servers from templates in minutes | Licensing (hypervisor, guest OS per core) |
| **Isolation** between workloads | Performance overhead (small with hardware support) and noisy neighbours |
| **Mobility**: live migration, easy backups and snapshots | VM sprawl: forgotten VMs consuming resources and unpatched |
| **Testing**: labs, old OS versions, risky changes in snapshots | New skills and management complexity |

## Are you running in a VM right now?

Systems leave clues that they're virtualized: a CPU flag set by hypervisors, vendor strings, and tools that read them. The example inspects the machine running this course's code:

```python
import subprocess, re
flags = open("/proc/cpuinfo").read()
print("CPU 'hypervisor' flag present:", " hypervisor" in flags)
print("hardware virtualization exposed to this machine (vmx/svm):", bool(re.search(r"\b(vmx|svm)\b", flags)))
lscpu = subprocess.run(["lscpu"], capture_output=True, text=True).stdout
for key in ("Hypervisor vendor", "Virtualization type", "CPU(s)", "Model name"):
    m = re.search(rf"^{re.escape(key)}:\s+(.*)$", lscpu, re.M)
    print(f"{key:20} {m.group(1) if m else '(not reported)'}")
det = subprocess.run(["systemd-detect-virt"], capture_output=True, text=True).stdout.strip()
vm = subprocess.run(["systemd-detect-virt", "--vm"], capture_output=True, text=True).stdout.strip()
ct = subprocess.run(["systemd-detect-virt", "--container"], capture_output=True, text=True).stdout.strip()
print(f"systemd-detect-virt: overall '{det}', VM '{vm}', container '{ct}'")
```

```text
CPU 'hypervisor' flag present: True
hardware virtualization exposed to this machine (vmx/svm): False
Hypervisor vendor    KVM
Virtualization type  full
CPU(s)               2
Model name           Intel(R) Xeon(R) Processor @ 2.30GHz
systemd-detect-virt: overall 'docker', VM 'kvm', container 'docker'
```

This code runs in a container on top of a virtual machine in a cloud data centre: the CPU reports the `hypervisor` flag (set by the hypervisor in the CPU feature bits guests see), `lscpu` names the hypervisor, and `systemd-detect-virt` spots the container layer. The hardware virtualization extensions (vmx for Intel, svm for AMD) aren't exposed inside, so this machine can't itself run fast hardware-accelerated VMs (no nested virtualization). On your own computer, enable VT-x/AMD-V in the firmware settings before using a hypervisor.

## A little history

IBM ran virtual machines on mainframes in the 1960s (CP-67, VM/370), and Popek and Goldberg defined in 1974 when an architecture can be efficiently virtualized. x86 originally didn't meet those conditions; VMware (founded 1998) solved it with binary translation, Xen (2003) with paravirtualization, and Intel VT-x and AMD-V (2005–2006) added hardware support, which KVM (2007, in the Linux kernel) and modern hypervisors rely on.

## Common mistakes

- **Treating VMs as free**: sprawl wastes resources and creates unpatched systems.
- **Putting all critical VMs on one host** without HA.
- **Forgetting licensing** per host core or VM.
- **Confusing containers with VMs** (shared kernel versus own kernel).
- **Disabled hardware virtualization** in firmware, causing slow or failing VMs.

## Try it

A small company has eight old physical servers, each about 10% busy, and wants to replace them. Give two benefits and two risks of virtualizing them on new hardware.

Possible answer: benefits: consolidation onto two hosts (less power, space, maintenance, and hardware that's under warranty), and easy backups, snapshots and restoration of whole servers. Risks: if everything runs on one host, its failure stops all services (use two hosts with HA and shared or replicated storage), and licensing and skills (hypervisor and Windows Server per-core licences, staff training) must be planned.

## Summary

- Virtualization lets one physical host run many isolated virtual machines through a hypervisor.
- It brings consolidation, speed, isolation, mobility and easy testing, with costs in risk concentration, licensing, overhead and sprawl.
- Hypervisors leave clues (CPU flags, vendor strings); hardware support (VT-x, AMD-V) makes modern virtualization fast.

## Key terms

- **Hypervisor:** Software that creates and runs virtual machines.
- **Virtual machine (VM):** A software computer with virtual hardware.
- **Host / guest:** The physical machine / the operating system inside a VM.
- **Consolidation:** Running many workloads on fewer physical servers.
- **VM sprawl:** Uncontrolled growth of virtual machines.
