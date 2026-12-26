---
title: Security and backup of virtual environments
module: 5
position: 3
minutes: 40
objectives:
  - Secure hypervisors and management
  - Back up virtual machines
  - Isolate workloads
skills: [virtual-infrastructure-operations]
sources:
  - title: "CISA and partners: ESXiArgs ransomware advisory (AA23-039A)"
    url: https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-039a
  - title: "NIST SP 800-125: Guide to security for full virtualization technologies"
    url: https://csrc.nist.gov/pubs/sp/800/125/final
  - title: "Proxmox Backup Server documentation"
    url: https://pbs.proxmox.com/docs/
---

## Why this matters

The hypervisor and its management system are the most valuable targets in a data centre: control them and you control every VM. Ransomware groups know this. In February 2023, the "ESXiArgs" campaign encrypted thousands of internet-exposed, unpatched VMware ESXi servers by exploiting an old vulnerability, taking every VM on each host down at once (CISA advisory AA23-039A). Many ransomware groups now ship ESXi and Hyper-V versions of their tools. Securing the virtual layer, and having backups attackers can't destroy, is essential.

## Securing the platform

- **Patch** hypervisors and management servers (vCenter, Proxmox, Hyper-V hosts) promptly; subscribe to vendor advisories.
- **Never expose management interfaces to the internet**; put them on a dedicated management network reachable only from admin workstations or a bastion, with MFA.
- **Least privilege** and separate admin accounts; don't join the hypervisor management to the same Active Directory domain that attackers will target, or harden that link.
- **Disable unused services** (SSH, SLP and similar) on hosts; enable lockdown modes where available.
- **Logging** of management actions to a separate system.
- **Workload isolation**: VLANs and virtual firewalls between tiers and tenants; separate clusters for different trust levels; secure boot and virtual TPMs for guests; encrypt VMs and vMotion where required.

## Backing up VMs

Image-level backups through the hypervisor's APIs (VMware VADP, Proxmox Backup Server, Veeam, Hyper-V VSS-based backups) copy whole VMs, using **changed block tracking** so incremental backups copy only changed blocks. Application-consistent backups quiesce databases through guest tools.

**3-2-1-1-0**: three copies, two media types, one off-site, one **immutable or offline**, zero errors in restore tests. The immutable copy is what survives when attackers with admin rights delete backups (a standard ransomware step).

## Sizing backups

The example estimates backup storage for 40 TB of VMs with changed block tracking and deduplication, under two retention policies, and checks whether nightly incrementals fit in the backup window:

```python
vm_tb, daily_change, dedup_ratio = 40.0, 0.03, 2.5          # 3% of blocks change per day; dedup/compression 2.5:1
link_gbit, window_h = 10, 6
def storage(daily_keep, weekly_keep, monthly_keep):
    full = vm_tb / dedup_ratio
    incrementals = daily_keep * vm_tb * daily_change / dedup_ratio
    weeklies = weekly_keep * vm_tb * daily_change * 3 / dedup_ratio        # unique data surviving from older points (approx.)
    monthlies = monthly_keep * vm_tb * daily_change * 8 / dedup_ratio
    return full + incrementals + weeklies + monthlies
for name, policy in [("14 daily", (14, 0, 0)), ("14 daily, 8 weekly, 12 monthly", (14, 8, 12))]:
    tb = storage(*policy)
    print(f"retention {name:32}: about {tb:5.1f} TB on the primary backup store, x2 with an off-site immutable copy = {2 * tb:5.1f} TB")
nightly_tb = vm_tb * daily_change
hours = nightly_tb * 1024 * 8 / (link_gbit * 0.7) / 3600                      # 70% of the link usable
print(f"nightly incremental: {nightly_tb:.1f} TB to read and send, about {hours:.1f} h at {link_gbit} Gbit/s (window {window_h} h)")
full_restore_h = vm_tb * 1024 * 8 / (link_gbit * 0.7) / 3600
print(f"restoring everything at once would take about {full_restore_h:.0f} h: prioritise critical VMs and test restore times")
```

```text
retention 14 daily                        : about  22.7 TB on the primary backup store, x2 with an off-site immutable copy =  45.4 TB
retention 14 daily, 8 weekly, 12 monthly  : about  80.3 TB on the primary backup store, x2 with an off-site immutable copy = 160.6 TB
nightly incremental: 1.2 TB to read and send, about 0.4 h at 10 Gbit/s (window 6 h)
restoring everything at once would take about 13 h: prioritise critical VMs and test restore times
```

Nightly incrementals of 1.2 TB fit easily in the window, but restoring all 40 TB over the same link would take more than half a day: a realistic disaster plan restores critical VMs first, uses instant recovery (running a VM directly from the backup store while it's copied back), or keeps replicas for the most critical systems. Retention choices change storage needs substantially; the off-site immutable copy doubles them, and it's worth every terabyte.

## Common mistakes

- **Management interfaces reachable from the internet** or the general LAN.
- **Delayed hypervisor patching.**
- **Backups deletable** with the same admin credentials attackers will steal.
- **Untested restores**, especially full-site restores.
- **Backups of VMs but not of the management server's configuration.**

## Try it

A company's ESXi hosts are managed from vCenter joined to the corporate Active Directory; backups go to a NAS in the same server room with the same domain admins. What would you change first?

Possible answer: protect the backups first: add an immutable or offline copy (object storage with object lock, a hardened Linux repository, or tape) with separate credentials not in the corporate domain, ideally off-site; then isolate management: put ESXi and vCenter on a dedicated management network reachable only from hardened admin workstations, use separate admin accounts with MFA, reduce or remove the AD dependency for hypervisor access, disable SSH on hosts, patch to current versions; and test a restore of critical VMs.

## Summary

- Hypervisors and management systems are prime ransomware targets; patch them, isolate management networks, enforce MFA and least privilege.
- Isolate workloads with VLANs, virtual firewalls, separate clusters, secure boot and encryption where needed.
- Back up with changed block tracking and application consistency, follow 3-2-1-1-0 with an immutable copy, and test restore times.

## Key terms

- **Management plane:** The systems and networks that control the virtual infrastructure.
- **Changed block tracking:** Recording which disk blocks changed since the last backup.
- **Immutable backup:** A backup that can't be altered or deleted for a set period.
- **Instant recovery:** Running a VM directly from backup storage while restoring it.
- **3-2-1-1-0 rule:** A backup strategy with copies, media, off-site, immutable and zero errors.
