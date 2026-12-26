---
title: Hypervisors and hardware support
module: 1
position: 2
minutes: 40
objectives:
  - Compare type 1 and type 2 hypervisors
  - Explain trap-and-emulate and hardware extensions
  - Describe paravirtualization
skills: [hypervisor-vm-management]
sources:
  - title: "Adams and Agesen: A comparison of software and hardware techniques for x86 virtualization (ASPLOS 2006)"
    url: https://dl.acm.org/doi/10.1145/1168857.1168860
  - title: "Barham et al.: Xen and the art of virtualization (SOSP 2003)"
    url: https://dl.acm.org/doi/10.1145/945445.945462
  - title: "Linux kernel documentation: KVM"
    url: https://docs.kernel.org/virt/kvm/index.html
---

## Why this matters

Every hypervisor must solve the same puzzle: let guest operating systems run as if they owned the hardware, while keeping control of the real hardware. How it does this decides performance, compatibility and security, and explains everyday facts: why you must enable VT-x in the BIOS, why VirtualBox on a laptop feels different from ESXi on a server, and why "virtio" drivers make guests faster.

## Type 1 and type 2

| | Type 1 (bare metal) | Type 2 (hosted) |
|---|---|---|
| Runs on | Directly on hardware | On top of a normal OS |
| Examples | VMware ESXi, Microsoft Hyper-V, Xen, KVM (part of Linux, which becomes the hypervisor) | VirtualBox, VMware Workstation, Parallels, QEMU without KVM |
| Used for | Servers and data centres | Desktops, labs, development |
| Overhead and isolation | Lower overhead, smaller attack surface | Shares resources with the host OS |

The line is blurry: KVM turns Linux into a type 1 hypervisor; Hyper-V runs Windows itself as a privileged partition.

## Trap-and-emulate and hardware support

Guest kernels execute **privileged instructions** (change page tables, disable interrupts, talk to devices). The hypervisor can't let them do this to the real hardware. In **trap-and-emulate**, the guest runs directly on the CPU at reduced privilege; when it executes a privileged instruction, the CPU **traps** to the hypervisor, which emulates the effect on the VM's virtual state and resumes the guest. Popek and Goldberg showed this works if every sensitive instruction traps. Classic x86 had sensitive instructions that didn't trap, so early VMware used **binary translation** (rewriting guest kernel code on the fly), and Xen used **paravirtualization** (modified guest kernels calling the hypervisor explicitly with **hypercalls**).

**Intel VT-x and AMD-V** added a guest mode in which sensitive instructions cause **VM exits** to the hypervisor; **EPT/NPT** (extended/nested page tables) let the hardware translate guest memory addresses directly, removing much of the overhead. Every VM exit still costs hundreds to thousands of CPU cycles, so modern designs minimise them.

## Counting the cost of exits

The example models a guest kernel's instruction stream and compares the time spent under full emulation (interpret every instruction), hardware-assisted trap-and-emulate (only sensitive instructions exit), and paravirtual I/O (batched requests through a shared queue, as virtio does), with illustrative cycle costs:

```python
import random
random.seed(3)
ops = random.choices(["compute", "memory", "page_table_update", "io_port_write", "interrupt_disable"], weights=[70, 29.988, 0.006, 0.004, 0.002], k=1_000_000)
COST_NATIVE = {"compute": 1, "memory": 2, "page_table_update": 20, "io_port_write": 50, "interrupt_disable": 5}
EMULATE_FACTOR = 30                              # interpreting an instruction in software
VM_EXIT = 1500                                   # cycles for a hardware VM exit and return (order of magnitude)
native = sum(COST_NATIVE[o] for o in ops)
full_emulation = sum(COST_NATIVE[o] * EMULATE_FACTOR for o in ops)
sensitive = {"page_table_update", "io_port_write", "interrupt_disable"}
trap = sum(COST_NATIVE[o] + (VM_EXIT if o in sensitive else 0) for o in ops)
trap_ept = sum(COST_NATIVE[o] + (VM_EXIT if o in {"io_port_write", "interrupt_disable"} else 0) for o in ops)   # EPT: page tables handled in hardware
io_ops = ops.count("io_port_write")
paravirt = trap_ept - io_ops * VM_EXIT + (io_ops // 32) * VM_EXIT                  # virtio: one notification per 32 queued requests
for name, cycles in [("native hardware", native), ("full software emulation", full_emulation), ("trap-and-emulate (VT-x)", trap),
                     ("VT-x + EPT", trap_ept), ("VT-x + EPT + paravirtual I/O", paravirt)]:
    print(f"{name:30} {cycles / native:6.2f}x native time")
print(f"sensitive operations: {sum(o in sensitive for o in ops):,} of {len(ops):,}")
```

```text
native hardware                  1.00x native time
full software emulation         30.00x native time
trap-and-emulate (VT-x)          1.13x native time
VT-x + EPT                       1.07x native time
VT-x + EPT + paravirtual I/O     1.03x native time
sensitive operations: 116 of 1,000,000
```

Full software emulation is around 30 times slower than native. With hardware assistance, the guest runs directly on the CPU, and only about one operation in ten thousand is sensitive, yet those few exits still add about 13% overhead because each costs thousands of cycles. Handling page tables in hardware (EPT) removes about half of that, and batching I/O through a paravirtual queue removes most of the rest, bringing the guest within a few percent of native speed. That's the design of modern KVM and ESXi: hardware-assisted CPU and memory virtualization plus paravirtual devices (virtio, VMware's VMXNET3 and PVSCSI, Hyper-V's synthetic devices). The numbers are illustrative, but the pattern matches published measurements.

## Common mistakes

- **Virtualization extensions disabled** in firmware.
- **Emulated devices** (e1000, IDE) left in place where paravirtual drivers exist.
- **Running heavy production loads on type 2 hypervisors.**
- **Nested virtualization** in production without understanding the overhead.
- **Ignoring hypervisor patches** (escapes from VMs to the host are rare but critical).

## Try it

A Linux VM on KVM has very slow disk performance; `lspci` inside it shows an Intel IDE controller and an e1000 network card. What would you change?

Possible answer: switch the disk to a virtio-blk or virtio-scsi controller and the NIC to virtio-net (with the VM shut down, editing its configuration), since the emulated IDE and e1000 devices cause many VM exits and serialised I/O; modern Linux has virtio drivers built in. Also check the disk cache mode and that the host uses fast storage; then benchmark again with fio.

## Summary

- Type 1 hypervisors run on hardware (ESXi, Hyper-V, KVM, Xen); type 2 run on a host OS (VirtualBox, Workstation).
- Trap-and-emulate runs guests directly and traps sensitive operations; VT-x/AMD-V and EPT/NPT make it efficient on x86.
- VM exits are expensive; paravirtual devices such as virtio batch I/O and bring performance close to native.

## Key terms

- **Type 1 / type 2 hypervisor:** Bare-metal / hosted hypervisor.
- **Trap-and-emulate:** Running guests directly and emulating trapped privileged operations.
- **VM exit:** A transition from guest to hypervisor.
- **EPT / NPT:** Hardware support for translating guest memory addresses.
- **Paravirtualization:** Guests cooperating with the hypervisor through special drivers or calls.
