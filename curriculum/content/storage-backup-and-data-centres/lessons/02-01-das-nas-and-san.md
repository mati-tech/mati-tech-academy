---
title: DAS, NAS and SAN
module: 2
position: 1
minutes: 30
objectives:
  - Compare direct-attached, network-attached and SAN storage
  - Explain iSCSI, Fibre Channel and NFS/SMB
  - Choose architectures for workloads
skills: [storage-systems]
sources:
  - title: "Wikipedia: Storage area network"
    url: https://en.wikipedia.org/wiki/Storage_area_network
  - title: "Wikipedia: Network-attached storage"
    url: https://en.wikipedia.org/wiki/Network-attached_storage
  - title: "Wikipedia: iSCSI"
    url: https://en.wikipedia.org/wiki/ISCSI
---

## Why this matters

Where storage sits relative to servers determines who can share it, how fast it is, how it fails and how it's managed. A small office, a virtualisation cluster and a cloud platform make different choices, and administrators often run all three kinds side by side.

## Three architectures

| | DAS (direct-attached) | NAS (network-attached) | SAN (storage area network) |
|---|---|---|---|
| What the server sees | Local disks (SATA, SAS, NVMe) | A shared **filesystem** over the network | **Block devices** (LUNs) over a dedicated network |
| Protocols | Internal bus | NFS (Linux/Unix), SMB (Windows), sometimes both | Fibre Channel, iSCSI, NVMe-oF (TCP, RoCE, FC) |
| Sharing | One server | Many clients share files | LUNs usually per server or cluster (with cluster filesystems for sharing) |
| Who manages the filesystem | The server | The NAS | The server (on top of the block device) |
| Strengths | Simple, fast, cheap | Easy file sharing, permissions, snapshots | High performance, low latency, central management for virtualisation and databases |
| Weaknesses | Hard to share, capacity tied to server | Network-dependent; file-protocol overhead | Cost and complexity (switches, zoning, multipathing) |

## File, block and object

- **Block storage** offers raw blocks; a filesystem or database on the server organises them. SANs, local disks and cloud volumes (AWS EBS, Yandex Cloud disks) are block storage.
- **File storage** offers files and directories with permissions over NFS or SMB. NAS appliances and cloud file services (Amazon EFS, Azure Files) are file storage.
- **Object storage** offers objects in buckets over an HTTP API (lesson 2.2).

## SAN details

- **Fibre Channel** uses dedicated FC switches and HBAs; very low latency, mature, expensive. Access control by **zoning** (which hosts see which storage ports) and **LUN masking**.
- **iSCSI** carries SCSI over TCP/IP on Ethernet; cheaper, runs on standard networks (ideally a separate VLAN or physical network, jumbo frames where supported). Authentication with CHAP.
- **NVMe-oF** brings NVMe's low latency over networks; increasingly common for flash arrays.
- **Multipathing** (two paths through separate switches and controllers, managed by `multipath` on Linux or MPIO on Windows) keeps storage reachable if a cable, switch or controller fails.

## Hyperconverged and software-defined storage

**Hyperconverged infrastructure** (HCI: VMware vSAN, Nutanix, Proxmox with Ceph) pools the local disks of cluster nodes into shared storage, replacing a separate SAN. **Software-defined storage** (Ceph, GlusterFS, MinIO, TrueNAS) runs on commodity servers, offering block, file and object interfaces. These trade specialised hardware for software complexity.

## Choosing

| Workload | Typical choice |
|---|---|
| Single database server, performance critical | DAS NVMe (with replication and backups) or SAN LUNs |
| Office file shares, home directories | NAS (SMB/NFS) with snapshots |
| Virtualisation cluster with live migration | SAN, HCI or NFS datastore |
| Backups and archives | NAS or object storage, plus off-site copies |
| Cloud-native applications | Cloud block volumes for databases, object storage for files and media |

## Common mistakes

- **Storage traffic on the same congested network** as user traffic without QoS or separation.
- **Single path** to SAN storage.
- **Sharing a block LUN between servers** without a cluster filesystem, corrupting data.
- **NAS exports open to the whole network** (NFS `*(rw,no_root_squash)`, SMB with guest access).
- **Treating the NAS as its own backup.**

## Try it

A company runs 30 virtual machines on three hypervisor hosts and wants live migration between hosts, plus a shared folder for 50 office users. Propose an architecture.

Possible answer: shared VM storage on an iSCSI or NVMe/TCP SAN (or HCI such as vSAN or Ceph across the three hosts) with multipathing over two dedicated switches, so VMs can migrate between hosts; a separate NAS (SMB with Active Directory permissions and hourly snapshots) for office files; backups of VMs and the NAS to a separate backup repository and an off-site/immutable copy (module 4).

## Summary

- DAS is local and simple; NAS shares files over NFS/SMB; SAN presents block LUNs over Fibre Channel, iSCSI or NVMe-oF.
- Block, file and object storage serve different needs; HCI and software-defined storage pool commodity disks.
- Choose by workload, plan separate networks and multipathing, and secure exports.

## Key terms

- **DAS / NAS / SAN:** Direct-attached / network-attached / storage area network storage.
- **LUN:** A logical unit number, a block device presented by a SAN.
- **iSCSI / Fibre Channel / NVMe-oF:** Block storage network protocols.
- **NFS / SMB:** File sharing protocols.
- **Multipathing:** Multiple redundant paths to storage.
- **Hyperconverged infrastructure:** Compute and storage pooled on the same nodes.
