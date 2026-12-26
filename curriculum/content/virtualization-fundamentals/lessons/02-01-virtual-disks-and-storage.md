---
title: Virtual disks and storage
module: 2
position: 1
minutes: 40
objectives:
  - Compare virtual disk formats
  - Use thin provisioning safely
  - Choose shared storage for clusters
skills: [virtual-storage-networking]
sources:
  - title: "QEMU documentation: Disk images (qcow2, raw)"
    url: https://www.qemu.org/docs/master/system/images.html
  - title: "VMware: Thin and thick provisioning of virtual disks"
    url: https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage-8-0/provisioning-virtual-disks-in-the-vsphere-client/about-virtual-disk-provisioning-policies.html
  - title: "Ceph documentation: Block devices (RBD)"
    url: https://docs.ceph.com/en/latest/rbd/
---

## Why this matters

A VM's disk is just a file (or a volume) on the host's storage, and storage is usually the first thing to limit a virtual platform: too slow, too full, or a single point of failure. Choosing disk formats, provisioning modes and shared storage well determines performance, how far you can overcommit capacity safely, and whether VMs can move between hosts or survive a host failure.

## Disk formats

| Format | Platform | Features |
|---|---|---|
| **raw** | KVM/QEMU, many | Simplest and fastest; snapshots only via the storage layer |
| **qcow2** | KVM/QEMU | Thin, internal snapshots, backing files (templates), compression, encryption |
| **VMDK** | VMware | Thin/thick, snapshots via delta disks |
| **VHDX** | Hyper-V | Dynamic or fixed, up to 64 TB, resilient metadata |

Converting between formats is routine (`qemu-img convert -O qcow2 disk.vmdk disk.qcow2`).

## Thin and thick provisioning

- **Thick**: all space is allocated when the disk is created (eager-zeroed thick also writes zeros up front). Predictable performance, no surprises.
- **Thin**: space is allocated only when the guest writes, so a 500 GB virtual disk holding 40 GB of data uses about 40 GB. Lets you **overcommit** storage, which is efficient and dangerous: if the datastore fills up, every thin VM on it can pause or fail writes at once.

## Seeing thin allocation

A thin disk is like a **sparse file**: large apparent size, little real allocation. The example creates one on this machine, writes some data, and then checks a datastore plan with thin disks for overcommitment risk:

```python
import os, tempfile
path = os.path.join(tempfile.mkdtemp(), "vm-disk.raw")
with open(path, "wb") as f:
    f.truncate(20 * 1024**3)                                    # a 20 GiB virtual disk, created instantly
st = os.stat(path)
print(f"apparent size {st.st_size / 1024**3:.0f} GiB, actually allocated {st.st_blocks * 512 / 1024**2:.1f} MiB")
with open(path, "r+b") as f:
    for gib in (0, 5, 10):                                       # the guest writes 64 MiB at three places
        f.seek(gib * 1024**3); f.write(os.urandom(64 * 1024**2))
st = os.stat(path)
print(f"after writes: apparent {st.st_size / 1024**3:.0f} GiB, allocated {st.st_blocks * 512 / 1024**2:.0f} MiB")
os.remove(path)

datastore_tb = 10.0
disks = [("db-01", 2.0, 1.4, 0.02), ("file-01", 4.0, 2.6, 0.03), ("app-*", 6 * 0.5, 6 * 0.18, 0.01), ("vdi-pool", 40 * 0.1, 40 * 0.03, 0.04)]   # name, provisioned TB, used TB, monthly growth
prov = sum(d[1] for d in disks); used = sum(d[2] for d in disks)
print(f"provisioned {prov:.1f} TB on {datastore_tb:.0f} TB ({prov / datastore_tb:.0%}), used {used:.1f} TB ({used / datastore_tb:.0%})")
months = 0
while used < 0.85 * datastore_tb and months < 120:
    used = sum(d[2] * (1 + d[3]) ** (months + 1) for d in disks); months += 1
print(f"at current growth, the datastore passes the 85% alert level in about {months} months")
```

```text
apparent size 20 GiB, actually allocated 0.0 MiB
after writes: apparent 20 GiB, allocated 192 MiB
provisioned 13.0 TB on 10 TB (130%), used 6.3 TB (63%)
at current growth, the datastore passes the 85% alert level in about 12 months
```

The 20 GiB disk was "created" instantly using almost no space, and grew only by what was written. The datastore plan has provisioned 130% of its capacity, which is fine today (about 63% used) but the growth projection shows when it will cross the alert threshold: thin provisioning requires **monitoring and a plan** (alerts at 75–85% used, capacity added before then), not hope. `qemu-img info` and `du` versus `ls -l` show the same allocated versus apparent difference for real disk images.

## Storage for clusters

To live-migrate VMs or restart them on another host after a failure, hosts need **shared storage** or replication:

- **SAN** (Fibre Channel, iSCSI) and **NAS** (NFS, SMB 3) arrays: mature, fast, central.
- **Hyperconverged / software-defined storage** (VMware vSAN, Ceph with Proxmox, Storage Spaces Direct): local disks in each host combined into one replicated pool.
- **Replication** between local disks (ZFS replication in Proxmox, Hyper-V Replica) for smaller setups, with some data-loss window.

Match storage to workloads: latency-sensitive databases on fast flash with low-latency networking; file servers and backups on cheaper capacity.

## Common mistakes

- **Thin overcommitment without monitoring**, filling the datastore.
- **Long-lived snapshots** quietly consuming space (lesson 2.3).
- **All VMs on one storage array** without redundancy.
- **Slow storage networks** (1 GbE for iSCSI under heavy load).
- **Deleting files inside guests** and expecting the thin disk to shrink without TRIM/UNMAP support.

## Try it

A datastore of 8 TB holds thin disks provisioned at 14 TB, currently 6.5 TB used, growing 2% per month overall. What do you recommend?

Possible answer: 6.5 TB is 81% used: already near the danger zone, and the 175% overcommitment means a burst of writes could fill it. Immediately: set alerts at 80% and 90%, find space to reclaim (old snapshots, orphaned disks, TRIM/UNMAP inside guests), and move some VMs to other storage. Plan: add capacity soon (2% per month gives roughly six months to 90%, less with bursts), and set an overcommitment policy (for example at most 150%, with monitoring).

## Summary

- Virtual disks are files or volumes in formats such as raw, qcow2, VMDK and VHDX.
- Thin provisioning allocates on write and enables storage overcommitment, which needs monitoring, alerts and growth planning.
- Clusters need shared storage (SAN, NAS, hyperconverged) or replication for migration and HA.

## Key terms

- **Virtual disk:** A file or volume presented to a VM as a disk.
- **Thin / thick provisioning:** Allocating space on write / at creation.
- **Sparse file:** A file whose unwritten regions take no disk space.
- **Datastore:** Storage where a hypervisor keeps VM files.
- **Hyperconverged infrastructure:** Compute and storage combined in the same cluster nodes.
