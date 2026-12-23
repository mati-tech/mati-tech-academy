---
title: RPO, RTO and business impact
module: 5
position: 1
minutes: 30
objectives:
  - Run a business impact analysis
  - Set RPO and RTO targets
  - Match recovery strategies to targets
skills: [backup-recovery]
sources:
  - title: "NIST SP 800-34 Rev. 1: business impact analysis"
    url: https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final
  - title: "ISO 22301: Business continuity management systems"
    url: https://www.iso.org/standard/75106.html
  - title: "AWS: Disaster recovery options in the cloud"
    url: https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html
---

## Why this matters

Recovery capabilities cost money: a standby data centre, continuous replication and 24/7 staff are expensive. Spending the same on every system wastes money on unimportant ones and starves critical ones. A **business impact analysis** (BIA) tells you what each system is worth to the business per hour of outage, which justifies targets and budgets.

## Business impact analysis

For each business process and the systems it depends on:

1. **Impact over time** of an outage: financial (lost sales, penalties), operational, legal and regulatory, reputational, safety.
2. **Maximum tolerable downtime** (MTD): the point after which the damage is unacceptable.
3. **Dependencies**: which systems, data, people, suppliers and facilities are needed (often the surprise: the critical app depends on DNS, identity and a payment provider).
4. **Recovery priorities and targets**: RTO (less than MTD) and RPO per system.

Business owners decide impact and tolerance; IT advises on what's feasible and what it costs.

## RPO and RTO in practice

- **RPO** is driven by backup or replication frequency: nightly backups mean up to 24 hours of loss; WAL archiving or asynchronous replication, minutes or seconds; synchronous replication, close to zero.
- **RTO** is driven by how fast you can detect, decide, restore or fail over, and verify: restore throughput, automation, people availability, dependencies.

```python
systems = [  # name, revenue/impact per hour (RUB), backup interval (h), restore hours with current method
    ("Online shop + payments", 450_000, 24, 6.0),
    ("Warehouse management",   120_000, 24, 8.0),
    ("Internal wiki",            5_000, 24, 4.0),
    ("Email (SaaS)",            30_000, 24, 1.0),
]
targets = {"Online shop + payments": (0.25, 1), "Warehouse management": (4, 4), "Internal wiki": (24, 48), "Email (SaaS)": (24, 8)}

print(f"{'system':24} {'worst-case loss':>16} {'RPO/RTO target':>16} {'current RPO/RTO':>16} {'gap'}")
for name, per_hour, interval, restore in systems:
    rpo_t, rto_t = targets[name]
    worst = per_hour * restore                                # cost of downtime during a restore
    gap = "OK" if interval <= rpo_t and restore <= rto_t else "GAP: " + ", ".join(
        x for x, bad in [("RPO", interval > rpo_t), ("RTO", restore > rto_t)] if bad)
    print(f"{name:24} {worst:>13,.0f} ₽  {rpo_t:>6}h / {rto_t:>3}h   {interval:>6}h / {restore:>4}h  {gap}")
```

```text
system                    worst-case loss   RPO/RTO target  current RPO/RTO gap
Online shop + payments       2,700,000 ₽    0.25h /   1h       24h /  6.0h  GAP: RPO, RTO
Warehouse management           960,000 ₽       4h /   4h       24h /  8.0h  GAP: RPO, RTO
Internal wiki                   20,000 ₽      24h /  48h       24h /  4.0h  OK
Email (SaaS)                    30,000 ₽      24h /   8h       24h /  1.0h  OK
```

The analysis shows where investment is justified: a six-hour restore of the shop costs about 2.7 million roubles in lost sales, which pays for replication and a faster failover many times over, while the wiki is fine with nightly backups.

## Recovery strategies by target

| Target | Strategy | Relative cost |
|---|---|---|
| RPO/RTO in days | Backups, restore onto new hardware | Low |
| RPO hours, RTO hours | Frequent backups, restore to standby hardware or cloud (**backup and restore**, **pilot light**) | Medium |
| RPO minutes, RTO < 1 h | Asynchronous replication to a **warm standby** | Higher |
| RPO ~0, RTO minutes | Synchronous replication, automatic failover, **active-active** | Highest |

Recovery tiers in the cloud (backup and restore, pilot light, warm standby, multi-site active-active) follow the same idea. Remember that replication alone doesn't protect against logical corruption or ransomware: you still need backups.

## Common mistakes

- **IT setting targets alone**, without business owners.
- **The same target for every system.**
- **Ignoring dependencies** (identity, DNS, network, suppliers).
- **Targets that the current method can't meet**, unnoticed until a disaster.
- **Forgetting people**: who decides to fail over, at 3 a.m., on a holiday?

## Try it

A clinic's appointment system has an impact of 80,000 roubles per hour, a business-required RTO of 2 hours and RPO of 15 minutes. It currently has nightly backups and a 5-hour restore. What would you propose?

Possible answer: continuous database log shipping or asynchronous replication to a warm standby in another site or cloud region (RPO of minutes), with a documented and rehearsed failover procedure (and automation where safe) to meet a 2-hour RTO, keeping nightly backups plus immutable copies for corruption and ransomware. Also cover dependencies: identity, DNS, SMS reminders provider, and staff access paths. Compare the cost (standby infrastructure, testing time) with the 400,000 roubles a 5-hour outage costs.

## Summary

- A business impact analysis determines the cost of outages over time, tolerable downtime, dependencies and priorities.
- RPO depends on backup/replication frequency; RTO depends on detection, restore or failover speed and verification.
- Match strategies (backup and restore, pilot light, warm standby, active-active) to targets and costs, and close the gaps.

## Key terms

- **Business impact analysis (BIA):** Assessment of the effects of disruptions on the business.
- **Maximum tolerable downtime (MTD):** The longest outage the business can survive.
- **Pilot light / warm standby / active-active:** DR strategies with increasing readiness.
- **Business continuity:** Keeping essential functions running during and after disruption.
- **Dependency mapping:** Identifying what a process needs to run.
