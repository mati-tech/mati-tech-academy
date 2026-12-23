---
title: Data centre operations
module: 6
position: 2
minutes: 30
objectives:
  - Run change, access and maintenance procedures
  - Manage hardware lifecycle and secure disposal
  - Choose colocation, cloud or on-premises
skills: [data-centre-operations]
sources:
  - title: "NIST SP 800-88 Rev. 1: Guidelines for Media Sanitization"
    url: https://csrc.nist.gov/pubs/sp/800/88/r1/final
  - title: "Uptime Institute"
    url: https://uptimeinstitute.com/
  - title: "ITIL 4: service management practices"
    url: https://en.wikipedia.org/wiki/ITIL
---

## Why this matters

Well-designed facilities still fail because of how they're operated: Uptime Institute surveys repeatedly find that a large share of serious outages involve human error and procedures that weren't followed or didn't exist. Day-to-day discipline (change control, access, maintenance, lifecycle and disposal) is what turns a resilient design into resilient service.

## Change and maintenance

- **Change management**: planned work (firmware upgrades, power maintenance, rack moves) is documented, risk-assessed, reviewed, scheduled in maintenance windows, with rollback plans and communication.
- **Method of procedure (MOP)** documents for risky physical work: exact steps, checks, who does what, stop conditions.
- **Preventive maintenance**: UPS battery tests and replacement, generator load tests (monthly), cooling filter changes, thermal scans of electrical panels, firmware updates.
- **Labelling and documentation**: every cable, port, rack unit and power circuit labelled and recorded in a **DCIM** (data centre infrastructure management) tool or CMDB, so engineers can find the right server and cable at 3 a.m.

## Access and security operations

- Access granted per person, per area, for a reason and time, logged and reviewed; escorts for visitors and contractors.
- Remote hands procedures (the colocation provider's staff acting on your behalf) with clear tickets and verification.
- Out-of-band management (IPMI/iDRAC/iLO, serial consoles, a separate management network) secured and never exposed to the internet.

## Hardware lifecycle

1. **Plan and procure**: standardised models, spares, warranties and support contracts.
2. **Deploy**: burn-in testing, firmware baselines, documentation.
3. **Operate**: monitoring, maintenance, capacity tracking.
4. **Refresh**: servers typically every 4–6 years, disks by failure trends, considering power efficiency gains of new hardware.
5. **Decommission and dispose** securely.

## Secure media disposal

Data on old disks can be recovered unless sanitised properly. NIST SP 800-88 defines three levels:

| Level | Method | Examples |
|---|---|---|
| **Clear** | Overwrite user-addressable storage | Overwrite HDDs with zeros; fine for reuse inside the organisation |
| **Purge** | Make recovery infeasible even with lab techniques | ATA/NVMe Secure Erase or Sanitize commands, cryptographic erase (destroying the encryption key of a self-encrypting drive), degaussing HDDs |
| **Destroy** | Physically destroy | Shredding, disintegration, incineration by certified providers |

SSDs can't be reliably cleared by overwriting (wear levelling keeps old copies in spare blocks): use the drive's sanitize command or crypto-erase, or destroy them. Keep a **certificate of destruction** and an inventory trail linking serial numbers to disposal records; encrypting drives from day one makes disposal much simpler.

## On-premises, colocation or cloud?

| | On-premises server room | Colocation | Public cloud |
|---|---|---|---|
| Facility responsibility | You | Provider (power, cooling, security); you own hardware | Provider |
| Capital costs | High | Hardware only | None (operating costs) |
| Scaling | Slow (procurement) | Medium | Fast |
| Control and data location | Full | High | Depends on regions and contracts |
| Best for | Small local needs, special constraints | Steady workloads, regulatory control, cost at scale | Variable workloads, fast change, managed services |

Many organisations are **hybrid**: steady core systems in colocation, elastic and new workloads in the cloud, with consistent backup and DR across both. Consider data residency laws (such as 152-FZ localisation for Russian citizens' personal data) when choosing locations.

## Common mistakes

- **Unplanned changes** in production facilities.
- **Undocumented cabling and power**, causing the wrong server to be switched off.
- **Exposed management interfaces.**
- **Disks thrown away or resold** without sanitisation.
- **Choosing a model on hardware price alone**, ignoring staff, power and risk.

## Try it

Your company is decommissioning 40 servers and 300 disks (HDDs and SSDs) that held customer data. Write the disposal procedure.

Possible answer: inventory each asset with serial numbers and data classification; for self-encrypting or encrypted drives, crypto-erase (destroy keys) and verify; for other SSDs, run the NVMe/ATA Sanitize command and verify, or destroy; for HDDs, purge with Secure Erase or overwrite with verification if reused internally, otherwise destroy; use a certified destruction provider for destroy, witness or video the process, obtain certificates linked to serial numbers; update the CMDB; wipe and reset server BMC/RAID controller configuration; keep records for audits.

## Summary

- Operational discipline (change management, MOPs, preventive maintenance, labelling, access control) prevents most facility outages.
- Manage hardware through its lifecycle, ending with sanitisation per NIST SP 800-88 (clear, purge, destroy), especially careful with SSDs.
- Choose on-premises, colocation, cloud or hybrid by responsibility, cost, scaling, control and data residency.

## Key terms

- **Change management:** Controlled planning and approval of changes.
- **MOP:** Method of procedure for risky operations.
- **DCIM:** Data centre infrastructure management tools.
- **Media sanitisation:** Making data on storage unrecoverable (clear, purge, destroy).
- **Cryptographic erase:** Destroying encryption keys to make data unreadable.
- **Colocation:** Renting space, power and cooling for your own hardware.
