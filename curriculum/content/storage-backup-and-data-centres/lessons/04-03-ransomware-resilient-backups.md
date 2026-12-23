---
title: Ransomware-resilient backups
module: 4
position: 3
minutes: 30
objectives:
  - Protect backups with immutability and isolation
  - Separate credentials and access
  - Prepare clean restores
skills: [backup-recovery]
sources:
  - title: "CISA #StopRansomware Guide"
    url: https://www.cisa.gov/stopransomware/ransomware-guide
  - title: "NCSC (UK): Principles for ransomware-resistant cloud backups"
    url: https://www.ncsc.gov.uk/guidance/principles-for-ransomware-resistant-cloud-backups
  - title: "MITRE ATT&CK T1490: Inhibit System Recovery"
    url: https://attack.mitre.org/techniques/T1490/
---

## Why this matters

Modern ransomware operators don't just encrypt servers: they first spend days or weeks inside the network, steal data, find the backup system, delete snapshots and backups (ATT&CK T1490, Inhibit System Recovery), and only then encrypt everything. Backups that an attacker with domain admin rights can reach are not a recovery plan. Ransomware resilience means designing backups to survive a **fully compromised production environment**.

## Principles

1. **Immutability**: backup data can't be changed or deleted before its retention expires, even by administrators:
   - object storage with Object Lock in compliance mode (lesson 2.2);
   - hardened Linux repositories with immutable flags (for example Veeam's hardened repository);
   - backup appliances with WORM retention;
   - tape and removable media taken offline.
2. **Isolation**: the backup environment shouldn't share trust with production:
   - separate authentication (not joined to the production Active Directory domain; separate cloud account or tenant);
   - separate administrators, with MFA (ideally phishing-resistant);
   - network segmentation: production can push data to the backup system through limited ports, but can't manage or delete it;
   - an **air-gapped** or offline copy for the worst case.
3. **Least privilege for backup credentials**: the job writing backups can't delete them; deletion requires separate, rarely used credentials, and ideally two people (four-eyes) or a delay.
4. **Detection**: alerts on mass deletion attempts, retention changes, disabled jobs, new admin accounts on the backup system, unusual data change rates (sudden high entropy or change volume in backups can indicate encryption in progress).
5. **Retention long enough** to go back before the intrusion: attackers can dwell for weeks, so keep restore points older than typical dwell times.

## Clean restores

Restoring the infected state reinfects you. Prepare:

- **Restore points with known-good status**: scan backups for malware and indicators of compromise before restoring (many backup products offer this), and pick a restore point from before initial access when known.
- A **clean recovery environment** (isolated network, rebuilt from trusted images), the **recovery order** (identity, network services, then critical applications), and offline copies of runbooks, contacts and keys.
- **Credential reset**: assume all credentials were compromised; reset passwords and keys, rebuild domain controllers or restore them carefully.
- **Practice**: a ransomware recovery exercise reveals gaps (missing keys, slow restore throughput, dependencies nobody documented).

## Example architecture

```text
 Production (AD domain)                     Backup environment (separate identity, MFA)
 ┌──────────────────────┐   backup traffic   ┌─────────────────────────────────────────┐
 │ servers, VMs, DBs    │ ─────────────────► │ backup server (not domain-joined)         │
 │ (agents can only     │   one-way, limited │   └─► local hardened repository (immutable, 14 days) │
 │  send data)          │      ports         │   └─► S3-compatible bucket, other provider,          │
 └──────────────────────┘                    │        Object Lock compliance 35 days + monthly 12   │
                                             │   └─► monthly tape / offline disk in a safe          │
                                             └─────────────────────────────────────────┘
```

## Common mistakes

- **Backup server joined to the production domain**, with the same admin accounts.
- **Snapshots as the only protection** (deleted first by attackers).
- **Write-and-delete credentials** for backup jobs stored on production servers.
- **Short retention** (7 days) shorter than attacker dwell time.
- **Never testing a full recovery** from immutable copies.

## Try it

An attacker has domain admin rights in your company. List what they could do to your backups today, and the controls that would stop each.

Possible answer: log into the domain-joined backup console with their domain credentials and delete jobs and restore points (separate, non-domain identity with MFA; immutable retention); delete Windows shadow copies and NAS snapshots (accept these will be lost; rely on immutable copies); use stored cloud keys on production servers to delete bucket contents (write-only credentials, Object Lock compliance mode, separate account); disable backup jobs quietly (alert on missing jobs and configuration changes); wait until older backups expire (long enough retention, offline monthly copies). Then plan detection and a tested clean-recovery runbook.

## Summary

- Ransomware operators target backups first; design backups to survive full compromise of production.
- Combine immutability (Object Lock, hardened repositories, WORM, offline media), isolation (separate identity, accounts and networks) and least-privilege credentials, plus detection and sufficient retention.
- Prepare clean restores: scanned restore points, a clean environment, recovery order, credential resets and practice.

## Key terms

- **Immutable backup:** A backup that can't be altered or deleted before retention expires.
- **Air gap:** Physical or logical separation from networks.
- **Dwell time:** How long attackers stay undetected before acting.
- **WORM:** Write once, read many.
- **Clean recovery environment:** An isolated, trusted environment for restoring systems.
