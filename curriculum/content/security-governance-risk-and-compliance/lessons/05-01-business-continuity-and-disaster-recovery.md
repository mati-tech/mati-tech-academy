---
title: Business continuity and disaster recovery
module: 5
position: 1
minutes: 40
objectives:
  - Run a business impact analysis
  - Set RTO and RPO
  - Test continuity plans
skills: [compliance-audit, security-risk-management]
sources:
  - title: "ISO 22301:2019 Business continuity management systems"
    url: https://www.iso.org/standard/75106.html
  - title: "NIST SP 800-34 Rev. 1: Contingency planning guide for federal information systems"
    url: https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final
  - title: "UK NCSC: Offline backups in an online world"
    url: https://www.ncsc.gov.uk/blog-post/offline-backups-in-an-online-world
---

## Why this matters

Ransomware, data centre outages, a supplier's collapse, a flood or a pandemic: sooner or later something stops normal operations. Organisations that recover in hours have planned and rehearsed; those that take weeks discover during the crisis that backups don't restore, nobody knows the priorities, and the recovery plan lives on the encrypted file server. **Business continuity** keeps critical activities going; **disaster recovery** restores the IT that supports them.

## Business impact analysis

A **BIA** asks, for each business process: how fast does the damage grow if it stops, and what does it depend on? From this come:

- **MTPD** (maximum tolerable period of disruption): after this, the damage is unacceptable.
- **RTO** (recovery time objective): how quickly the process (and its systems) must be back; must be less than MTPD.
- **RPO** (recovery point objective): how much data you can afford to lose, measured in time.

```python
processes = [  # name, cost per hour of outage (thousand RUB) by hours down, MTPD in hours, data loss tolerance, current capability
    {"name": "Online orders", "loss_per_h": {4: 300, 24: 600, 72: 1200}, "mtpd": 24, "rpo_needed_h": 0.25, "dr": {"rto_h": 48, "rpo_h": 24}},
    {"name": "Warehouse dispatch", "loss_per_h": {4: 100, 24: 250, 72: 500}, "mtpd": 48, "rpo_needed_h": 4, "dr": {"rto_h": 24, "rpo_h": 24}},
    {"name": "Payroll", "loss_per_h": {4: 0, 24: 5, 72: 40}, "mtpd": 120, "rpo_needed_h": 24, "dr": {"rto_h": 72, "rpo_h": 24}},
    {"name": "Customer support", "loss_per_h": {4: 20, 24: 40, 72: 80}, "mtpd": 72, "rpo_needed_h": 24, "dr": {"rto_h": 8, "rpo_h": 24}},
]

def outage_cost(p, hours):
    cost, prev = 0, 0
    for until, rate in sorted(p["loss_per_h"].items()):
        span = min(hours, until) - prev
        if span <= 0: break
        cost += span * rate; prev = until
    if hours > prev: cost += (hours - prev) * max(p["loss_per_h"].values())
    return cost

print(f"{'process':20} {'MTPD':>5} {'RTO target':>10} {'DR RTO':>7} {'RPO need':>8} {'DR RPO':>7}  verdict / cost of a 48 h outage")
for p in sorted(processes, key=lambda p: p["mtpd"]):
    rto_target = p["mtpd"] / 2                              # keep a safety margin below MTPD
    gaps = []
    if p["dr"]["rto_h"] > rto_target: gaps.append("RTO gap")
    if p["dr"]["rpo_h"] > p["rpo_needed_h"]: gaps.append("RPO gap")
    print(f"{p['name']:20} {p['mtpd']:4}h {rto_target:9.0f}h {p['dr']['rto_h']:6}h {p['rpo_needed_h']:7}h {p['dr']['rpo_h']:6}h  "
          f"{', '.join(gaps) or 'ok':16} {outage_cost(p, 48) / 1000:6.1f}M RUB")
```

```text
process               MTPD RTO target  DR RTO RPO need  DR RPO  verdict / cost of a 48 h outage
Online orders          24h        12h     48h    0.25h     24h  RTO gap, RPO gap   42.0M RUB
Warehouse dispatch     48h        24h     24h       4h     24h  RPO gap            17.4M RUB
Customer support       72h        36h      8h      24h     24h  ok                  2.8M RUB
Payroll               120h        60h     72h      24h     24h  RTO gap             1.1M RUB
```

The BIA exposes where the current recovery capability doesn't meet business needs (online orders would be down twice as long as tolerable and lose a day of orders) and what the gap costs, which justifies investment in faster recovery (replication, warm standby) for some systems while others are fine with nightly backups.

## Recovery strategies

| Strategy | RTO | RPO | Cost |
|---|---|---|---|
| Backups restored to new hardware/cloud | Days | Last backup (hours to a day) | Low |
| Warm standby (infrastructure ready, data replicated periodically) | Hours | Minutes to hours | Medium |
| Hot standby / active–active across sites or regions | Minutes | Near zero | High |
| Manual workarounds (paper forms, phone orders) | Immediate (degraded) | n/a | Process cost |

For ransomware specifically, backups must be **immutable or offline** (attackers target backup servers first), follow **3-2-1** (three copies, two media types, one off-site) or 3-2-1-1-0 (one immutable/offline, zero errors on restore tests), and be restorable at scale, not just one file at a time. Identity systems (AD, IdP) need their own tested recovery, since nothing else works without them.

## Plans and tests

- **Business continuity plan**: roles, crisis team, communication (staff, customers, regulators, media), alternative ways of working, contact lists available **offline**.
- **IT disaster recovery plans** per system: dependencies, recovery order, step-by-step procedures, credentials stored securely outside the affected environment.
- **Tests**, from cheap to realistic: plan reviews, tabletop exercises (walk through a scenario), component tests (restore a database, fail over a service), full simulations. Record results and fix gaps; an untested plan is a hypothesis.

## Common mistakes

- **RTOs chosen by IT** without a business impact analysis.
- **Backups never restored**, or restored only file by file.
- **Backups reachable by the same admin accounts** attackers will steal.
- **Plans stored only on systems that will be down.**
- **Forgetting suppliers and people** (key staff unavailable, supplier outage).

## Try it

A mid-sized manufacturer's backups run nightly to a NAS in the same server room, joined to the domain. Recovery has never been tested. What are the risks and what do you propose?

Possible answer: risks: ransomware with domain admin rights encrypts or deletes the NAS backups; fire or flood destroys both production and backups; untested restores fail or take far longer than expected; RPO of a day may be too much for production planning data. Proposals: run a BIA with production, finance and sales to set RTO/RPO; add an immutable or offline copy (object storage with object lock, tape, or a separate backup system with its own non-domain credentials) off-site; protect backup administration with separate accounts and MFA; restore-test critical systems quarterly including a full-server restore and AD recovery; document DR runbooks and keep a printed copy.

## Summary

- Run a business impact analysis to set MTPD, RTO and RPO for each process and find gaps against current recovery capability.
- Choose recovery strategies (backups, warm or hot standby, workarounds) by need and cost; make backups immutable/offline, off-site and tested at scale.
- Write continuity and DR plans available offline, and test them regularly with exercises and real restores.

## Key terms

- **BIA:** Business impact analysis.
- **RTO:** Recovery time objective.
- **RPO:** Recovery point objective.
- **MTPD:** Maximum tolerable period of disruption.
- **Immutable backup:** A backup that can't be changed or deleted during its retention period.
- **Tabletop exercise:** A discussion-based walk-through of a crisis scenario.
