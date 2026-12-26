---
title: Proxmox VE and home labs
module: 3
position: 3
minutes: 40
objectives:
  - Build a Proxmox cluster
  - Understand quorum
  - Plan a home or small-business lab
skills: [hypervisor-vm-management, virtual-infrastructure-operations]
sources:
  - title: "Proxmox VE administration guide"
    url: https://pve.proxmox.com/pve-docs/pve-admin-guide.html
  - title: "Proxmox VE: Cluster manager (pvecm) and quorum"
    url: https://pve.proxmox.com/wiki/Cluster_Manager
  - title: "Corosync project"
    url: https://corosync.github.io/corosync/
---

## Why this matters

**Proxmox Virtual Environment** is an open-source platform built on Debian, KVM and LXC containers, with a web interface, clustering, Ceph and ZFS storage, backups and a firewall. It's free to use (paid subscriptions add the enterprise repository and support), popular in schools, small and medium businesses and home labs, and increasingly considered by organisations leaving VMware. Building a small Proxmox cluster is also one of the best ways to learn virtualization in practice, including the subtle topic of **quorum**.

## What Proxmox provides

- KVM virtual machines (`qm` command) and LXC system containers (`pct`).
- Storage: local LVM/ZFS, NFS, iSCSI, Ceph (hyperconverged, managed from the GUI), ZFS replication between nodes.
- Clustering with **Corosync**, live migration, an HA manager, and **Proxmox Backup Server** for incremental, deduplicated backups.
- A web GUI on port 8006, a REST API, and command-line tools.

```text
qm create 100 --name web-01 --memory 4096 --cores 2 --net0 virtio,bridge=vmbr0 --scsihw virtio-scsi-single --scsi0 local-zfs:32
qm start 100; qm list; qm migrate 100 pve2 --online
pct create 200 local:vztmpl/debian-12-standard_12.7-1_amd64.tar.zst --hostname dns-01 --memory 512 --net0 name=eth0,bridge=vmbr0,ip=dhcp
pvecm create lab-cluster          # on the first node
pvecm add 192.168.10.11           # on each additional node
pvecm status                      # members, votes, quorum
```

## Quorum

A cluster must avoid **split brain**: if the network between nodes breaks, two halves must not both think they're in charge and start the same VMs (corrupting shared disks). Each node has a vote; a partition may act only if it holds a **majority** (more than half of all votes). This is why clusters have odd numbers of votes, and why a two-node cluster needs a third tie-breaker vote (a **QDevice** on a small separate machine). The example computes what each cluster size tolerates:

```python
def quorum(votes): return votes // 2 + 1
print(f"{'nodes':>5} {'qdevice':>8} {'votes':>6} {'quorum':>7} {'node failures tolerated':>24}")
for nodes, qdev in [(2, False), (2, True), (3, False), (4, False), (4, True), (5, False)]:
    votes = nodes + (1 if qdev else 0); q = quorum(votes)
    tolerated = max(f for f in range(nodes + 1) if votes - f >= q)
    print(f"{nodes:5d} {'yes' if qdev else 'no':>8} {votes:6d} {q:7d} {tolerated:24d}")
def partition(sizes, total):                                        # a network split into groups of nodes
    return [f"group {i + 1} ({s} nodes): " + ("has quorum, keeps running HA VMs" if s >= quorum(total) else "no quorum, stops HA actions") for i, s in enumerate(sizes)]
print("4-node split 2+2:", partition([2, 2], 4))
print("5-node split 3+2:", partition([3, 2], 5))
```

```text
nodes  qdevice  votes  quorum  node failures tolerated
    2       no      2       2                        0
    2      yes      3       2                        1
    3       no      3       2                        1
    4       no      4       3                        1
    4      yes      5       3                        2
    5       no      5       3                        2
4-node split 2+2: ['group 1 (2 nodes): no quorum, stops HA actions', 'group 2 (2 nodes): no quorum, stops HA actions']
5-node split 3+2: ['group 1 (3 nodes): has quorum, keeps running HA VMs', 'group 2 (2 nodes): no quorum, stops HA actions']
```

A plain two-node cluster tolerates no failures for HA purposes (one survivor holds only half the votes); adding a QDevice makes it tolerate one. Four nodes tolerate only one failure, the same as three, and a 2+2 network split leaves **neither** half with quorum, so nothing runs HA actions: safe, but disruptive. Five nodes (or four plus a QDevice) tolerate two failures, and a 3+2 split keeps the larger side working. Odd vote counts give the best resilience per node.

## Planning a home or small-business lab

| Goal | Suggested setup |
|---|---|
| Learn the basics | One mini PC (8 cores, 32–64 GB RAM, NVMe SSD), Proxmox with ZFS, a few VMs and containers |
| Learn clustering and HA | Three small nodes (or two nodes plus a QDevice on a Raspberry Pi), a separate network for Corosync |
| Small business production | Three nodes with enterprise SSDs and ECC RAM, redundant 10 GbE, Ceph or shared storage, Proxmox Backup Server on separate hardware, an off-site backup copy, UPS |

Keep the lab isolated from home or office networks where it runs vulnerable or experimental systems, and document everything you build.

## Common mistakes

- **Two-node clusters without a QDevice.**
- **Corosync on a congested network** shared with storage traffic (causing false node failures).
- **Consumer SSDs without power-loss protection** under Ceph or ZFS sync writes.
- **Backups on the same cluster** as the VMs.
- **Using the no-subscription repository in production** without understanding update testing.

## Try it

A small company wants HA for its three important VMs with only two servers. What do you propose?

Possible answer: a two-node Proxmox cluster plus a QDevice on a small third device (a mini PC or Raspberry Pi on a separate power source) to provide the third vote; storage either shared (a NAS or iSCSI array, itself a single point of failure unless redundant) or ZFS replication between the nodes every few minutes (accepting some data loss on failover); HA groups with restart priorities; Proxmox Backup Server on separate hardware with an off-site copy; and a test of the failover before relying on it.

## Summary

- Proxmox VE combines KVM, LXC, clustering, Ceph/ZFS storage, backups and a web UI on Debian.
- Clusters use majority quorum to prevent split brain; odd vote counts give the best resilience; two-node clusters need a QDevice.
- Home and small-business labs can start with one node and grow to three-node clusters with separate networks and backups.

## Key terms

- **Proxmox VE:** An open-source virtualization platform based on KVM and LXC.
- **LXC:** Linux system containers.
- **Quorum:** The majority of votes needed for a cluster partition to act.
- **Split brain:** Two parts of a cluster acting independently on shared resources.
- **QDevice:** An external tie-breaker vote for small clusters.
