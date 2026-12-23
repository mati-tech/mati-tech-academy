---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design a data protection plan
  - Show the course outcomes in a final quiz
skills: [storage-systems, backup-recovery, data-centre-operations]
sources:
  - title: "NIST SP 800-34 Rev. 1: Contingency Planning Guide"
    url: https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final
  - title: "Uptime Institute: Tier classification"
    url: https://uptimeinstitute.com/tiers
---

## You've reached the end

You can now keep data safe from the disk up to the data centre: choose media and RAID levels; pick DAS, NAS, SAN or object storage; use volumes, filesystems and snapshots wisely; size and measure performance and capacity; monitor health and predict problems; design backups with 3-2-1-1-0, retention, encryption and immutability; resist ransomware; set RPO and RTO from business impact; replicate to DR sites; test recovery; and understand data centre power, cooling, tiers and operations. The final quiz checks the ideas; the capstone asks you to build and test a complete data protection plan.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Separate availability, durability and backup; choose media; calculate RAID capacity and tolerance |
| 2. Architectures | Choose DAS, NAS, SAN, object storage; use snapshots knowing their limits |
| 3. Capacity and performance | Reason about IOPS, latency and throughput; forecast capacity; monitor predictively |
| 4. Backup | Apply 3-2-1-1-0 and retention; back up consistently with verification; make backups ransomware-resilient |
| 5. Disaster recovery | Run a BIA; set RPO/RTO; choose replication and DR sites; test with runbooks |
| 6. Data centres | Explain power, cooling, tiers and PUE; operate safely and dispose of media securely |

## A data protection plan

Before the quiz, sketch a plan for a 150-person logistics company: an ERP on PostgreSQL (RPO 15 min, RTO 4 h), file shares (RPO 24 h, RTO 24 h), 60 VMs on a three-host cluster, Microsoft 365, one server room in Yekaterinburg.

- **Storage**: NVMe SAN or HCI for VMs with RAID 10 or erasure coding; NAS with ZFS RAIDZ2 for files; capacity forecasts and predictive alerts.
- **Short-term recovery**: hourly snapshots on the NAS (48 h), VM snapshots only during changes.
- **Backups**: pgBackRest with WAL archiving for the ERP; VM backups with application-aware processing; file backups with restic; M365 via a backup service. Destinations: a hardened, non-domain-joined local repository (immutable 14 days) and an S3-compatible bucket at a provider in another city with Object Lock (35 days daily, 12 monthly), plus a monthly offline disk in a safe.
- **DR**: asynchronous replication of the ERP database to a warm standby in a cloud region or colocation in another city; documented failover; DNS with low TTL.
- **Testing**: automated daily restore checks, quarterly ERP recovery test, yearly ransomware tabletop and DR failover.
- **Facility**: server room with dual UPS paths and generator (or move core systems to a Tier III colocation), environmental monitoring, secure disposal procedure.

## Where to go next

- **Courses here:** Linux System Administration, Windows Server Administration, Cloud Fundamentals, Kubernetes, Security Operations and Incident Response, Advanced Database Design and Performance.
- **Certifications:** for example CompTIA Server+, SNIA certifications, vendor storage and backup certifications (Veeam, NetApp, Dell), Uptime Institute Accredited Tier Designer/Specialist for facilities work.
- **Practice:** build a home lab with ZFS, restic and a MinIO bucket with Object Lock, and run a full restore drill.

## Key terms

- **RAID / erasure coding:** Redundancy across disks or nodes.
- **3-2-1-1-0:** Backup copies, media, off-site, immutable and verified.
- **RPO / RTO:** Acceptable data loss / downtime.
- **Immutable backup:** Can't be deleted before retention ends.
- **PUE:** Data centre power efficiency.
