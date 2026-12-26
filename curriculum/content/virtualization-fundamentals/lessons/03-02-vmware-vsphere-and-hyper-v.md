---
title: VMware vSphere and Hyper-V
module: 3
position: 2
minutes: 40
objectives:
  - Describe vSphere and Hyper-V architectures
  - Explain clusters, HA and load balancing
  - Compare licensing and ecosystems
skills: [hypervisor-vm-management, virtual-infrastructure-operations]
sources:
  - title: "VMware vSphere documentation"
    url: https://techdocs.broadcom.com/us/en/vmware-cis/vsphere.html
  - title: "Microsoft: Hyper-V on Windows Server"
    url: https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/hyper-v-on-windows-server
  - title: "Microsoft: Failover clustering overview"
    url: https://learn.microsoft.com/en-us/windows-server/failover-clustering/failover-clustering-overview
---

## Why this matters

Most corporate data centres run VMware vSphere or Microsoft Hyper-V. Even organisations moving to the cloud keep them for years, and many are reconsidering VMware after Broadcom's 2023 acquisition changed its licensing to subscription bundles, which pushed some customers towards Hyper-V, Proxmox, Nutanix or the cloud. Administrators need to understand both platforms' architecture and how their clusters keep VMs running when hosts fail.

## VMware vSphere

- **ESXi**: the type 1 hypervisor on each host.
- **vCenter Server**: central management (inventory, permissions, templates, clusters); most advanced features need it.
- **Clusters** with **vSphere HA** (restart VMs on surviving hosts after a host failure), **DRS** (Distributed Resource Scheduler: balance load with automatic vMotion), **vMotion** (live migration) and **Storage vMotion**.
- **vSAN** (hyperconverged storage) and **NSX** (software-defined networking and distributed firewall).
- Since 2024, sold mainly as subscription bundles (VMware Cloud Foundation, vSphere Foundation) licensed per core.

## Microsoft Hyper-V

- A type 1 hypervisor in Windows Server (and Windows client editions); the management OS runs as the **parent partition**, VMs as child partitions.
- **Failover Clustering** for HA, **Live Migration**, **Cluster Shared Volumes** for shared storage, **Storage Spaces Direct** for hyperconverged storage, **Hyper-V Replica** for asynchronous replication to another site.
- Management with Hyper-V Manager, Failover Cluster Manager, Windows Admin Center, PowerShell and System Center VMM.
- Licensing tied to Windows Server editions (Datacenter allows unlimited Windows VMs on licensed cores); Azure Local (formerly Azure Stack HCI) is the hybrid variant.

## HA admission control and load balancing

An HA cluster must keep enough spare capacity to restart all VMs from a failed host: **admission control** reserves it (for example "tolerate one host failure"). DRS-style balancing moves VMs so no host is overloaded. The example checks whether a cluster can survive a host failure and balances it greedily, like DRS's recommendations:

```python
hosts = {"esx-01": 512, "esx-02": 512, "esx-03": 512, "esx-04": 512}           # usable RAM GB per host
vms = {"db-01": 128, "db-02": 128, "app-01": 48, "app-02": 48, "app-03": 48, "web-01": 16, "web-02": 16, "web-03": 16,
       "exchange": 96, "file-01": 32, "vdi-01": 64, "vdi-02": 64, "ci-01": 64, "ci-02": 64, "monitor": 24, "backup": 32,
       "erp": 160, "bi": 96, "crm": 64, "dc-01": 8, "dc-02": 8}
placement = {"esx-01": ["db-01", "db-02", "erp", "exchange"], "esx-02": ["app-01", "app-02", "app-03", "bi", "crm"],
             "esx-03": ["vdi-01", "vdi-02", "ci-01", "ci-02", "web-01"], "esx-04": ["web-02", "web-03", "file-01", "monitor", "backup", "dc-01", "dc-02"]}
load = lambda pl: {h: sum(vms[v] for v in pl[h]) for h in hosts}
def survives_one_failure(pl):
    l = load(pl)
    for failed in hosts:
        spare = sum(hosts[h] - l[h] for h in hosts if h != failed)
        if spare < l[failed]: return False, failed
    return True, None
print("current load (GB):", load(placement), "| survives any one host failure:", survives_one_failure(placement))
def balance(pl):                                                                  # place biggest VMs first on the least-loaded host
    new = {h: [] for h in hosts}
    for v in sorted(vms, key=lambda v: -vms[v]):
        target = min(hosts, key=lambda h: sum(vms[x] for x in new[h]) / hosts[h]); new[target].append(v)
    return new
balanced = balance(placement)
print("balanced load (GB):", load(balanced), "| survives any one host failure:", survives_one_failure(balanced))
total = sum(vms.values()); print(f"total demand {total} GB of {sum(hosts.values())} GB; N+1 capacity limit {sum(hosts.values()) - max(hosts.values())} GB")
moves = sum(1 for h in hosts for v in balanced[h] if v not in placement[h]); print(f"vMotions needed to rebalance: {moves}")
```

```text
current load (GB): {'esx-01': 512, 'esx-02': 304, 'esx-03': 272, 'esx-04': 136} | survives any one host failure: (True, None)
balanced load (GB): {'esx-01': 312, 'esx-02': 304, 'esx-03': 304, 'esx-04': 304} | survives any one host failure: (True, None)
total demand 1224 GB of 2048 GB; N+1 capacity limit 1536 GB
vMotions needed to rebalance: 18
```

Total demand (1,224 GB) fits within the N+1 limit (1,536 GB), and the check confirms the cluster can absorb the loss of any one host. But the current placement is badly skewed: esx-01 is at 100% of its memory (every big VM landed there), so its VMs are already competing for memory and reclamation is active, while esx-04 is at about a quarter. The balanced placement brings every host to about 60%. Rebalancing from scratch would take 18 live migrations; DRS instead recommends a few targeted moves that give most of the benefit. vSphere HA and DRS (or Hyper-V clustering with SCVMM dynamic optimisation) make these decisions continuously; also add **anti-affinity rules** so redundant VMs (dc-01 and dc-02, web servers) never share a host.

## Common mistakes

- **No admission control**, so HA can't restart everything after a failure.
- **Redundant VMs on the same host** (no anti-affinity).
- **vCenter itself unprotected** (back it up; it's the brain of the cluster).
- **Licensing surprises** after changes in vendor models.
- **Mixing CPU generations** without EVC (VMware) or processor compatibility mode (Hyper-V), blocking live migration.

## Try it

A three-host Hyper-V cluster runs at 80% memory usage on every host. What happens if one host fails, and what do you recommend?

Possible answer: the failed host's VMs (80% of a host) must restart on two hosts that have only 20% free each (40% of a host in total), so about half of them can't restart. Recommend keeping total usage below the N+1 limit (for three equal hosts, about 66% average), adding a fourth host or memory, setting VM restart priorities so critical VMs come back first, and reviewing oversized VMs.

## Summary

- vSphere (ESXi + vCenter) and Hyper-V (Windows Server + Failover Clustering) are the main enterprise hypervisor platforms.
- Clusters provide HA restarts, live migration and load balancing; admission control and anti-affinity make HA effective.
- Licensing and ecosystems differ and change; VMware's move to subscription bundles prompted many organisations to review options.

## Key terms

- **vCenter:** VMware's central management server.
- **vSphere HA / Failover Clustering:** Restarting VMs on other hosts after a failure.
- **DRS:** VMware's automatic load balancing across hosts.
- **Admission control:** Reserving capacity so HA can restart VMs.
- **Anti-affinity rule:** Keeping specific VMs on different hosts.
