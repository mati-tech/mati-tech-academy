---
title: Why data protection matters
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain the cost of data loss and downtime
  - Distinguish availability, durability and backup
  - Describe the course roadmap
skills: [backup-recovery]
sources:
  - title: "NIST SP 800-34 Rev. 1: Contingency Planning Guide for Federal Information Systems"
    url: https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final
  - title: "Backblaze: hard drive statistics"
    url: https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data
  - title: "GitLab: postmortem of database outage of January 31, 2017"
    url: https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/
---

## Why this matters

Every organisation eventually loses data: a disk dies, someone runs `rm -rf` in the wrong directory, ransomware encrypts the file server, a data centre floods, a cloud region goes down. Whether that's a shrug or a catastrophe depends on decisions made long before, about storage, backups and recovery. In 2017, GitLab lost six hours of production data when an engineer deleted a database directory, and discovered that several of its backup methods hadn't been working. Many smaller companies never recover from losing their data.

## What can go wrong

| Cause | Example | What protects you |
|---|---|---|
| Hardware failure | Disk, controller or server dies | Redundancy (RAID, replication), backups |
| Human error | Wrong table dropped, file overwritten | Backups, snapshots, versioning, permissions |
| Software bug | Application corrupts records | Point-in-time backups, versioning |
| Malware / ransomware | Files and backups encrypted | Immutable, isolated backups |
| Site disaster | Fire, flood, power, regional outage | Off-site copies, DR site |
| Provider or account problem | Cloud account compromised or closed | Copies outside the account or provider |

## Availability, durability and backup are different

- **Availability**: can you use the data **now**? (RAID, clustering, replication, multiple zones.)
- **Durability**: is the data **still there** and intact over time? (Redundant copies, checksums, erasure coding: object stores advertise "eleven nines" of durability.)
- **Backup**: can you get back a **previous, good** version after something went wrong? (Separate, versioned copies.)

The critical insight: **redundancy is not backup**. RAID and replication copy changes instantly, including deletions, corruption and encryption by ransomware. Only a separate, versioned, protected copy lets you go back in time.

## The cost of data loss and downtime

Downtime costs lost revenue and productivity; data loss adds re-work, legal exposure (personal data obligations under GDPR or 152-FZ), and reputational damage. Two numbers frame every decision in this course (module 5):

- **RPO** (recovery point objective): how much data, measured in time, can you afford to lose? ("At most 15 minutes of orders.")
- **RTO** (recovery time objective): how quickly must service be back? ("Within 2 hours.")

Lower RPO and RTO cost more, so they must match business impact.

## Course roadmap

1. **Storage foundations**: media, RAID and erasure coding.
2. **Architectures**: DAS, NAS, SAN, object storage, filesystems and snapshots.
3. **Capacity and performance**: IOPS, latency, growth, efficiency and monitoring.
4. **Backup**: strategy, tools and ransomware resilience.
5. **Disaster recovery**: RPO/RTO, replication, DR sites and testing.
6. **Data centres**: power, cooling, tiers and operations.

## Common mistakes

- **Treating RAID or replication as backup.**
- **Never testing restores**: a backup you haven't restored is a hope, not a plan.
- **Backups on the same system or account** as the original.
- **No agreed RPO/RTO**, so nobody knows if protection is adequate.
- **Forgetting SaaS data** (Microsoft 365, Google Workspace, CRM systems): providers' shared-responsibility models often leave backup to you.

## Try it

A small accounting firm keeps client files on a NAS with RAID 1 (mirrored disks) and says "we have two copies, so we're safe". What's missing?

Possible answer: RAID 1 protects only against one disk failing. It doesn't protect against accidental deletion, file corruption, ransomware (which would encrypt both mirrors), theft, fire or NAS failure. They need versioned backups: for example nightly backups to a second device and an encrypted off-site or cloud copy with immutability, retention of daily, weekly and monthly versions, and regular restore tests, plus agreed RPO and RTO.

## Summary

- Data loss comes from hardware, people, software, malware, disasters and providers; plan for all of them.
- Availability, durability and backup are different goals; redundancy is not backup.
- RPO and RTO express how much data and time the business can afford to lose and drive the whole design.

## Key terms

- **Availability:** The ability to use data or a service when needed.
- **Durability:** The likelihood that data survives intact over time.
- **Backup:** A separate, versioned copy used to restore earlier states.
- **Redundancy:** Duplicate components or copies to survive failures.
- **RPO / RTO:** Recovery point objective / recovery time objective.
