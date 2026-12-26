---
title: "Case study: consolidating a server room"
module: 6
position: 1
minutes: 45
objectives:
  - Assess physical servers for virtualization
  - Design a consolidated cluster
  - Plan and measure a migration
skills: [hypervisor-vm-management, virtual-storage-networking, virtual-infrastructure-operations]
sources:
  - title: "Proxmox VE: Migration of servers to Proxmox VE"
    url: https://pve.proxmox.com/wiki/Migration_of_servers_to_Proxmox_VE
  - title: "VMware vCenter Converter documentation"
    url: https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-converter-standalone-user-guide.html
  - title: "The Green Grid: PUE, a comprehensive examination of the metric"
    url: https://www.thegreengrid.org/en/resources/library-and-tools/20-PUE%3A-A-Comprehensive-Examination-of-the-Metric
---

## Why this matters

Many organisations still have a server room that grew one box at a time: a file server here, an accounting server there, an old phone system in the corner. Each is lightly used, many are out of warranty, and together they consume a lot of power and cooling. Consolidating them onto a small virtual cluster is the classic virtualization project, and it combines everything in this course: assessment, sizing, storage and networking design, platform choice, migration, availability and backup.

## The situation

A school district office runs 22 physical servers, aged 3 to 11 years: Windows file and print servers, two domain controllers, a student information system with SQL Server, a library system, a Linux web server, backup software, an old telephony server, and several "nobody knows what this does" machines. Power for the room (servers plus cooling) is a large share of the electricity bill. Two servers failed last year, each causing days of outage.

## Assessing and sizing

The team measured each server's CPU, memory and disk use for four weeks and recorded power draw. The example estimates the consolidated cluster, its power and payback (power figures measured on comparable hardware; prices illustrative):

```python
import math
servers = [  # name, cores, peak cores used, GB RAM installed, GB used at peak, watts
    ("dc1", 4, 0.3, 8, 3), ("dc2", 4, 0.2, 8, 3), ("files1", 8, 0.8, 16, 9), ("files2", 8, 0.6, 16, 7),
    ("print", 4, 0.2, 8, 2), ("sis-sql", 16, 4.5, 64, 48), ("sis-app", 8, 1.5, 32, 14), ("library", 4, 0.4, 8, 5),
    ("web", 4, 0.5, 8, 4), ("backup", 8, 1.0, 16, 8), ("telephony", 4, 0.3, 4, 2), ("mail-relay", 2, 0.1, 4, 1),
] + [(f"misc{i}", 4, 0.3, 8, 3) for i in range(1, 11)]
watts_each = {"sis-sql": 450, "backup": 380}
old_watts = sum(watts_each.get(s[0], 250) for s in servers)
peak_cores = sum(s[2] for s in servers); used_gb = sum(s[4] for s in servers)
print(f"{len(servers)} servers: {sum(s[1] for s in servers)} cores installed, {peak_cores:.1f} used at peak; "
      f"{sum(s[3] for s in servers)} GB installed, {used_gb} GB used; {old_watts / 1000:.1f} kW")
growth = 1.3
host_cores, host_gb, host_watts = 32, 384, 420
need = max(math.ceil(peak_cores * growth / (host_cores * 0.6)), math.ceil(used_gb * 1.25 * growth / (host_gb * 0.85)))
hosts = max(need + 1, 3)                                        # N+1, and at least three nodes for Ceph and quorum
print(f"capacity needs {need} host(s) of {host_cores} cores / {host_gb} GB; building {hosts} hosts, {hosts * host_watts / 1000:.2f} kW plus networking 0.35 kW")
new_watts = hosts * host_watts + 350
pue, price_kwh = 1.8, 0.25                                      # cooling overhead of a small room; price per kWh
saving = (old_watts - new_watts) / 1000 * 24 * 365 * pue * price_kwh
capex = hosts * 14000 + 18000 + 9000                            # hosts, networking and drives, migration services
print(f"power saved {(old_watts - new_watts) / 1000:.1f} kW -> about {saving:,.0f} per year with cooling (PUE {pue})")
print(f"investment about {capex:,}; payback from power alone {capex / saving:.1f} years (plus avoided hardware replacements and outages)")
```

```text
22 servers: 114 cores installed, 13.4 used at peak; 272 GB installed, 136 GB used; 5.8 kW
capacity needs 1 host(s) of 32 cores / 384 GB; building 3 hosts, 1.26 kW plus networking 0.35 kW
power saved 4.2 kW -> about 16,635 per year with cooling (PUE 1.8)
investment about 69,000; payback from power alone 4.1 years (plus avoided hardware replacements and outages)
```

Twenty-two servers using about 13 cores and 136 GB at peak fit on a single modern host: that's how idle typical physical servers are. The team still builds three hosts, for failover (N+1), maintenance and because a hyper-converged Ceph cluster needs at least three nodes for quorum. Even so, the room's power falls from about 5.8 kW to under 2 kW, and the power saving alone repays the investment in a few years; avoided replacements of old servers and fewer outages make the case stronger.

## The design

- **Platform**: three-node Proxmox VE cluster (the district has Linux skills and wants to avoid per-core licence costs) with Ceph on internal NVMe drives, or two nodes plus a shared storage array and a quorum device; vSphere or Hyper-V would also fit, with different costs and skills.
- **Network**: two 25 GbE ports per host bonded across two switches, VLANs for management, storage/Ceph, migration, servers, and the telephony system.
- **Workloads**: domain controllers on different hosts (anti-affinity); SQL Server with reserved memory; the telephony server checked for vendor support of virtualization and timing needs.
- **Protection**: HA for all production VMs, Proxmox Backup Server on separate hardware in another building, plus an immutable off-site copy; management on an isolated network with MFA.

## The migration

1. **Discover and retire**: the "misc" servers were investigated; four were no longer needed and were switched off (after a scream test of two weeks), three were combined.
2. **Convert** physical servers to VMs (P2V) with vendor tools or by rebuilding cleanly: domain controllers and web servers were rebuilt as fresh VMs; the SQL and library servers were converted, then optimised (virtio drivers, right-sized vCPUs).
3. **Pilot** with low-risk servers; then migrate in waves during holidays, with rollback plans (old servers kept off but intact for a month).
4. **Validate** each wave: functionality checks by owners, performance comparisons, backup and restore tests.

## Results after six months

- 22 physical servers replaced by 3 hosts running 15 VMs; power for the room down by roughly the predicted amount.
- One host failure (a failed power supply) caused VMs to restart automatically in about four minutes; previously it would have meant days.
- Patching moved to working hours with live migration.
- New servers are provisioned from templates in minutes.

## Common mistakes

- **Migrating everything as-is**, including unneeded servers.
- **Skipping measurements** and sizing from installed capacity.
- **Forgetting licensing** (Windows Server per-core licensing for virtualized hosts, application licences tied to hardware).
- **No rollback plan** for each migration wave.
- **Ignoring special hardware** (telephony cards, USB licence dongles).

## Try it

The library system's vendor says their software "is not supported on virtual machines". What do you do?

Possible answer: ask the vendor for specifics (which hypervisors, what problem: licensing tied to hardware IDs, timing, performance), check whether a newer version supports virtualization, and look for a supported hosted or cloud version; if it must stay physical, keep it on supported hardware with a maintenance contract and back it up; if you virtualize anyway, document the risk, test thoroughly, and keep a way to reproduce problems on physical hardware for support calls.

## Summary

- Consolidation starts with measurement and retirement of unneeded servers, then sizing for peak plus growth and N+1.
- Design the platform, networks, storage, availability and backup together; respect licensing and vendor support.
- Migrate in measured waves with pilots, validation and rollback, and measure results after the move.

## Key terms

- **Consolidation:** Running many workloads on fewer physical hosts.
- **P2V:** Converting a physical server into a virtual machine.
- **Scream test:** Switching off a server to see whether anyone complains.
- **PUE:** Power usage effectiveness, total facility power divided by IT power.
- **Migration wave:** A group of systems moved together.
