---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan a virtualization project
  - Show the course outcomes in a final quiz
skills: [hypervisor-vm-management, virtual-storage-networking, virtual-infrastructure-operations]
sources:
  - title: "Popek and Goldberg: Formal requirements for virtualizable third generation architectures (CACM 1974)"
    url: https://dl.acm.org/doi/10.1145/361011.361073
  - title: "libvirt documentation"
    url: https://libvirt.org/docs.html
  - title: "Proxmox VE administration guide"
    url: https://pve.proxmox.com/pve-docs/pve-admin-guide.html
---

## Why this matters

You've followed virtualization from the CPU instructions that make it possible to clusters that survive host failures: hypervisors and hardware support, virtual CPUs, memory, disks and networks, snapshots and templates, KVM, vSphere, Hyper-V and Proxmox, containers, cgroups and microVMs, migration, capacity, security and backup, consolidation and the cloud. This lesson ties them into a project plan and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | Hypervisor types; trap-and-emulate, VT-x/AMD-V, EPT and paravirtual devices; vCPUs, overcommit and memory reclamation |
| 2. Storage and networking | Thin and thick disks, formats and datastores; virtual switches, VLANs and bonds; copy-on-write snapshots, templates and clones |
| 3. Platforms | KVM, QEMU and libvirt; vSphere and Hyper-V with HA and DRS; Proxmox VE clusters, quorum and home labs |
| 4. Containers | Namespaces and the shared kernel; cgroup limits, OOM kills and throttling; microVMs and sandboxes for untrusted code |
| 5. Operations | Live migration and HA with fencing; capacity planning with N+1 and right-sizing; securing the management plane and immutable backups |
| 6. Practice | Measured consolidation with waves and rollback; cloud instances, costs and migration strategies |

## Worked example: a project plan

**Situation:** a 60-person engineering firm runs 14 ageing physical servers and wants a reliable platform for the next five years, including CAD workstations for remote staff.

1. **Assess**: measure four weeks of CPU, memory, disk IOPS and network per server; inventory licences, vendor support statements and special hardware; identify servers to retire.
2. **Decide the platform**: Proxmox VE, Hyper-V or vSphere based on skills, licence costs and support needs; consider which workloads move to SaaS or cloud instead.
3. **Design**: three hosts (N+1, quorum), shared or hyper-converged storage, bonded 25 GbE with VLANs for management, storage, migration and servers; GPU-capable hosts or cloud workstations for CAD (check GPU virtualization licensing).
4. **Protect**: HA with fencing, anti-affinity for domain controllers, isolated management network with MFA, image-level backups with an immutable off-site copy, documented restore times.
5. **Migrate**: pilot, then waves with rollback plans; rebuild where simpler than converting; right-size VMs after migration.
6. **Operate**: monitoring of CPU ready, memory, storage latency and backups; patching via maintenance mode; capacity reviews each quarter.
7. **Measure**: outages, restore test results, power, time to provision a new server, user satisfaction.

## Common mistakes

- **Choosing a platform first** and fitting requirements to it.
- **Sizing from installed hardware** instead of measured use.
- **Forgetting the management plane** in security and backup.
- **No restore testing.**
- **Treating containers and VMs as interchangeable** security boundaries.

## Try it

In six lines, plan a home lab to practise for a virtualization job.

Possible answer: (1) hardware: one or two small PCs or a used server with a CPU supporting VT-x/AMD-V, 64 GB RAM and an SSD (three small nodes if you want to practise clustering); (2) platform: Proxmox VE (free), plus nested labs of other hypervisors where licences allow; (3) networking: a VLAN-capable switch, a firewall VM (OPNsense), separate management and VM networks; (4) workloads: a domain controller, a web stack, a database, a container host; (5) practise: templates and cloud-init, snapshots, backups with Proxmox Backup Server and restores, live migration and HA; (6) document everything and automate builds with Ansible or Terraform.

## Where to go next

- Courses here: Linux Fundamentals, Containers with Docker, Kubernetes Fundamentals, Cloud Fundamentals, Cloud Architecture and Design.
- Practice: build a three-node Proxmox lab with Ceph, try live migration and HA failover; deploy VMs with Terraform and cloud-init; run Firecracker or Kata Containers on a Linux host with KVM.
- Reading: the libvirt and Proxmox documentation; *Virtual Machines* (Smith and Nair) for the theory; vendor performance best-practice guides.

## Summary

- Hardware-assisted virtualization lets hypervisors run many isolated VMs efficiently, with virtual CPUs, memory, disks and networks managed in software.
- Platforms such as KVM/Proxmox, vSphere and Hyper-V add clusters, migration, HA and templates; containers and microVMs offer lighter isolation choices.
- Successful projects measure before sizing, plan for failure, secure the management plane, back up immutably and keep measuring after migration.

## Key terms

- **Hyper-converged infrastructure:** Compute and storage combined in the same cluster nodes.
- **cloud-init:** A tool that configures VMs on first boot from metadata.
- **Nested virtualization:** Running a hypervisor inside a VM.
- **GPU virtualization:** Sharing or passing through GPUs to VMs.
- **Infrastructure as code:** Defining infrastructure in version-controlled files.
