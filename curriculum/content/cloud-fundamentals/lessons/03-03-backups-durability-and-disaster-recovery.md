---
title: "Backups, durability and disaster recovery"
module: 3
position: 3
minutes: 25
objectives:
  - Define RPO and RTO and agree them with the business
  - Apply the 3-2-1 backup rule in the cloud
  - Choose a disaster recovery strategy
  - Test restores regularly
skills: [cloud-operations-cost]
sources:
  - title: "AWS Whitepaper: Disaster Recovery of Workloads on AWS"
    url: https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-workloads-on-aws.html
  - title: "AWS Backup Developer Guide"
    url: https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html
  - title: "Amazon S3: Versioning"
    url: https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html
---

## Why this matters

Things will go wrong: someone deletes the wrong table, ransomware encrypts a server, a region has an outage, a script deletes a bucket. The cloud gives powerful recovery tools, but only if you've decided what you need, set them up, and tested them. A backup you've never restored is a hope, not a plan.

## RPO and RTO

Two numbers define what "recovered" means:

- **Recovery Point Objective (RPO):** how much data you can afford to lose, measured in time. RPO of 1 hour means backups or replication at least hourly.
- **Recovery Time Objective (RTO):** how long the service may be down before it's restored.

They're **business** decisions with costs attached: an RPO of seconds and an RTO of minutes need replication and standby systems; an RPO of a day and an RTO of a day can be met with nightly backups. Agree them per system, in writing.

## Backups done right: 3-2-1

- **3** copies of the data (the original plus two backups),
- on **2** different kinds of storage or services,
- with **1** copy off-site: in the cloud, that means **another region and ideally another account**, so one compromised account or one regional problem can't destroy everything.

Tools:

- managed database **automated backups** and point-in-time restore (lesson 3.2);
- **snapshots** of block volumes, copied to another region;
- **object versioning**, which keeps old versions of overwritten or deleted objects, and **object lock** (write once, read many), which prevents deletion for a retention period, strong protection against ransomware;
- central services such as AWS Backup to schedule, copy and keep backups by policy;
- regular **exports** (such as `pg_dump`) that can be restored anywhere, even with another provider.

Restrict who can delete backups, and alert on deletions.

## Disaster recovery strategies

From cheapest and slowest to most expensive and fastest (AWS's common naming):

| Strategy | How it works | Typical RTO / RPO |
| --- | --- | --- |
| **Backup and restore** | Backups in another region; rebuild everything after a disaster (faster with infrastructure as code) | Hours / hours |
| **Pilot light** | Core pieces (database replica) running in the second region; the rest started when needed | Tens of minutes / minutes |
| **Warm standby** | A scaled-down full copy always running in the second region; scale up on failover | Minutes / seconds to minutes |
| **Multi-site active/active** | Full capacity in two or more regions serving traffic | Near zero / near zero |

Many workloads only need multi-AZ for everyday failures plus **backup and restore** across regions for disasters.

## Test restores

Schedule restore tests (for example quarterly) and record:

- how long it took (compare with the RTO),
- how much data was lost (compare with the RPO),
- what went wrong (missing permissions, forgotten secrets, undocumented steps).

Write a **runbook**: step-by-step instructions someone else can follow under stress.

## Common mistakes

- **No agreed RPO/RTO**, so nobody knows what's good enough.
- **Backups in the same account and region** as production.
- **Never testing restores.**
- **Backups that attackers can delete** with the same credentials that run production.

## Try it

An online shop says losing more than 15 minutes of orders is unacceptable, and it can be down for at most 4 hours. Propose a backup and DR setup.

Possible answer: RPO 15 minutes and RTO 4 hours. A managed database with Multi-AZ and point-in-time restore (which meets a 15-minute RPO within the region), plus automated snapshots copied to a second region (or a cross-region read replica for a smaller RPO in a regional disaster); object storage with versioning and replication to another region; infrastructure as code so the app can be rebuilt in the second region within the RTO; backups copied to a separate, locked-down account; a restore test every quarter with a runbook.

## Summary

- RPO = acceptable data loss; RTO = acceptable downtime; both are business decisions.
- Follow 3-2-1: separate regions and accounts, versioning and object lock, exports.
- DR strategies range from backup and restore to active/active; cost rises as RTO/RPO fall.
- Test restores and keep runbooks.

## Key terms

- **RPO:** Recovery point objective: maximum acceptable data loss in time.
- **RTO:** Recovery time objective: maximum acceptable downtime.
- **3-2-1 rule:** Three copies, two media, one off-site.
- **Object lock:** Preventing objects from being deleted or changed for a period.
- **Runbook:** Step-by-step instructions for an operational task.
