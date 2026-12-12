---
title: Disaster recovery strategies
module: 4
position: 3
minutes: 30
objectives:
  - Choose a DR strategy from RPO, RTO and cost
  - Design backup-restore, pilot light, warm standby and active-active setups
  - Protect against ransomware and account compromise
  - Test recovery with drills and automation
skills: [cloud-resilience-design]
sources:
  - title: "AWS: Disaster Recovery of Workloads on AWS (whitepaper)"
    url: https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-workloads-on-aws.html
  - title: "Azure: Disaster recovery for Azure applications"
    url: https://learn.microsoft.com/en-us/azure/reliability/disaster-recovery-overview
  - title: "Google Cloud: Disaster recovery planning guide"
    url: https://cloud.google.com/architecture/dr-scenarios-planning-guide
---

## Why this matters

High availability handles everyday failures; **disaster recovery** handles the rare, severe ones: a whole region down, data corrupted by a bug, a deleted account, ransomware encrypting everything reachable. Without a tested plan, recovery takes days and some data is lost forever. With one, it's a practised procedure measured in minutes or hours.

## RPO and RTO

- **RPO (recovery point objective):** maximum acceptable data loss, measured in time. RPO 1 hour means you may lose up to the last hour of changes.
- **RTO (recovery time objective):** maximum acceptable time to restore service.

Set them per workload with the business, based on the cost of downtime and data loss. A payments system might need RPO seconds and RTO 15 minutes; an internal wiki RPO 24 hours and RTO 2 days.

## Strategies

| Strategy | Setup in the DR region | RPO | RTO | Cost |
| --- | --- | --- | --- | --- |
| **Backup and restore** | Backups copied there; infrastructure created from code when needed | Hours | Hours to a day | $ |
| **Pilot light** | Data continuously replicated; core infrastructure defined but mostly off | Minutes | Tens of minutes to hours | $$ |
| **Warm standby** | A smaller, fully working copy running; scale up on failover | Seconds to minutes | Minutes | $$$ |
| **Multi-site active-active** | Full capacity serving traffic in both | Near zero | Near zero | $$$$ |

Infrastructure as code is what makes the cheaper strategies possible: if you can create the whole environment from Terraform in 30 minutes, you don't need it running all the time.

## Logical disasters: corruption and ransomware

Replication copies **mistakes** instantly: a bad migration or an attacker deleting data is replicated to the DR region too. Protect against logical disasters with:

- **Point-in-time recovery** and versioned object storage, to go back before the corruption.
- **Immutable backups** (backup vault lock, object lock) that even administrators can't delete during the retention period.
- **Backups in a separate account** (and ideally separate identity), so compromising production doesn't reach them.
- **Delayed replicas** or snapshot history long enough to detect problems.

## The DR plan

Document and automate:

1. **Detection and decision:** who declares a disaster, based on what signals (region status, SLO breach length).
2. **Failover steps:** promote the replica database, scale up the standby, switch DNS (Route 53 / Traffic Manager / Cloud DNS health-checked failover), update configuration and secrets.
3. **Dependencies:** identity provider, DNS, certificates, third-party allow-lists (IP addresses change!), secrets in the DR region.
4. **Communication:** status page, customers, regulators where required.
5. **Failback:** returning to the primary region once healthy, with data reconciliation.

Automate the runbook as scripts or workflows; a 3 a.m. disaster isn't the time to type 40 console steps.

## Testing

- **Restore tests** of backups (monthly or quarterly), measuring actual RPO/RTO.
- **Game days / DR drills:** fail over a staging environment, or production during a planned window. Tools: AWS Fault Injection Service, Azure Chaos Studio, AWS Resilience Hub and Application Recovery Controller.
- Record results and fix what broke (forgotten secrets, quotas in the DR region, hard-coded endpoints are classic findings).

An untested DR plan is a hope, not a plan.

## Common mistakes

- **Treating replication as backup**, so corruption is copied everywhere.
- **Backups deletable by the same admin credentials** an attacker could steal.
- **DR region lacking quotas, secrets or AMIs/images.**
- **Never practising**, then discovering the plan doesn't work during a real disaster.

## Try it

1. A school management SaaS has RPO 15 minutes and RTO 4 hours and a tight budget. Which strategy, and what's in the DR region?
2. Ransomware encrypted the production database and its cross-region replica. What should have been in place?

Possible answers: 1. Pilot light: continuous database replication (cross-region read replica or global database) and versioned object storage replication to the DR region; container images in a replicated registry; infrastructure in Terraform ready to deploy; DNS failover prepared; a tested runbook to promote the replica and deploy the app within 4 hours. 2. Immutable, point-in-time backups in a separate account (vault lock/object lock) with retention long enough to restore from before the attack, separate credentials and MFA for backup administration, and monitoring for mass deletion or encryption activity.

## Summary

- Define RPO and RTO per workload with the business.
- Choose backup-restore, pilot light, warm standby or active-active by RPO, RTO and cost; IaC makes cheaper options viable.
- Protect against logical disasters with PITR, immutable backups and separate accounts.
- Document, automate and regularly test the DR plan, including dependencies and failback.

## Key terms

- **Disaster recovery:** Restoring service after severe failures.
- **RPO / RTO:** Maximum acceptable data loss / downtime.
- **Pilot light:** Minimal DR setup with replicated data and ready-to-start infrastructure.
- **Warm standby:** A smaller working copy ready to scale up.
- **Immutable backup:** A backup that can't be altered or deleted for a set period.
- **Failback:** Returning to the primary site after recovery.
