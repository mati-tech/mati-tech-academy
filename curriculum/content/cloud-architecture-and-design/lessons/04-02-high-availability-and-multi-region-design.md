---
title: High availability and multi-region design
module: 4
position: 2
minutes: 35
objectives:
  - Calculate the availability of components in series and in parallel
  - Design multi-AZ architectures without single points of failure
  - Choose between single-region, active-passive and active-active multi-region designs
  - Use cell-based architecture and static stability
skills: [cloud-resilience-design]
sources:
  - title: "AWS Well-Architected: Reliability pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html
  - title: "AWS Builders' Library: Static stability using Availability Zones"
    url: https://aws.amazon.com/builders-library/static-stability-using-availability-zones/
  - title: "AWS: Reducing the scope of impact with cell-based architecture"
    url: https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/reducing-scope-of-impact-with-cell-based-architecture.html
---

## Why this matters

"We're in the cloud, so it's highly available" is a dangerous assumption: a single VM in one zone fails like a server in a cupboard. Availability comes from **design**: redundancy, no single points of failure, and knowing how components combine. And multi-region designs cost far more than most teams expect, so you need numbers to decide whether the requirement justifies them.

## Availability arithmetic

- Components in **series** (all must work): multiply availabilities. The system is less available than its weakest part.
- Components in **parallel** (any one is enough): `1 − (1 − a)ⁿ`. Redundancy multiplies the nines.

```python
def series(*parts):
    total = 1.0
    for a in parts:
        total *= a
    return total

def parallel(a, n):
    return 1 - (1 - a) ** n

def downtime(a):
    minutes = (1 - a) * 365 * 24 * 60
    return f"{a:.4%} available ≈ {minutes / 60:5.1f} h/year down"

vm, db, lb = 0.995, 0.999, 0.9999
print("one VM + DB + LB:          ", downtime(series(lb, vm, db)))
print("3 VMs in 3 AZs + DB + LB:  ", downtime(series(lb, parallel(vm, 3), db)))
print("3 VMs + Multi-AZ DB + LB:  ", downtime(series(lb, parallel(vm, 3), parallel(db, 2))))
print("…plus a third-party API (99.5%) called on every request:",
      downtime(series(lb, parallel(vm, 3), parallel(db, 2), 0.995)))
```

```text
one VM + DB + LB:           99.3906% available ≈  53.4 h/year down
3 VMs in 3 AZs + DB + LB:   99.8900% available ≈   9.6 h/year down
3 VMs + Multi-AZ DB + LB:   99.9899% available ≈   0.9 h/year down
…plus a third-party API (99.5%) called on every request: 99.4899% available ≈  44.7 h/year down
```

Lessons: redundant app instances help a lot; the database and **dependencies in series** quickly dominate. The parallel formula assumes independent failures; zones are designed to fail independently, but shared dependencies (one config, one deployment, one DNS provider) break that assumption.

## Multi-AZ by default

For production in one region:

- **Stateless tiers** spread across 3 AZs behind a load balancer, with enough capacity that losing one zone doesn't overload the rest (**static stability**: pre-provision capacity rather than relying on scaling up during a failure, when the control plane may be busy).
- **Data tier** Multi-AZ with automatic failover (or natively multi-AZ services: S3, DynamoDB, Aurora storage).
- **Zonal independence:** avoid cross-zone dependencies in the request path where possible; health checks remove a failing zone.
- Dependencies called asynchronously or with fallbacks so their outages don't stop the core path.

This handles most failures (instances, a data centre) and is enough for a large share of systems.

## Multi-region options

| Design | How | Achieves | Cost / complexity |
| --- | --- | --- | --- |
| **Single region, multi-AZ** + backups in another region | Restore if the region fails | Survives zone failures; region failure = hours of downtime | Low |
| **Active-passive** (warm or pilot light) | Data replicated to a second region; infrastructure ready; DNS failover | Region failure = minutes to an hour | Medium |
| **Active-active** | Both regions serve traffic; data replicated both ways or partitioned by user | Near-continuous availability, lower latency for global users | High: data consistency, conflicts, double capacity, complex operations |

Choose by **requirements**: the business impact of a region outage (rare, but they happen), latency for users in other continents, and regulation. Many systems only need multi-AZ plus a tested DR plan (next lesson).

Data is the hard part of multi-region: managed global options (Aurora Global Database, DynamoDB global tables, Cosmos DB multi-region writes, Spanner) help, but you must still decide consistency and conflict handling.

## Cells: limiting blast radius

A **cell-based architecture** splits the system into independent copies (cells), each serving a subset of customers (for example by tenant or region), with a thin routing layer. A bug, bad deployment or overload affects one cell, not everyone. Deploy changes cell by cell. Large providers use this internally; it suits multi-tenant SaaS at scale.

## Common mistakes

- **One VM or one AZ** for production "because it's the cloud".
- **Ignoring dependencies in series** (auth provider, payment API, DNS) when promising availability.
- **Multi-region without data replication tested**, so failover fails.
- **Relying on autoscaling during an outage** instead of pre-provisioned headroom.

## Try it

1. A system has a load balancer (99.99%), app servers (each 99.5%, two in parallel), and a single database (99.9%). Estimate its availability.
2. A government services portal serves one country with a 99.9% SLO. Multi-region active-active or multi-AZ? Justify.

Possible answers: 1. Parallel app: 1 − 0.005² = 0.999975; series: 0.9999 × 0.999975 × 0.999 ≈ 0.99887, about 99.89% (roughly 10 hours a year); the single database is the weak point. 2. Multi-AZ in an in-country region (static stability, Multi-AZ database) plus tested cross-region (or second in-country region) backups and a warm-standby plan meets 99.9% at reasonable cost; active-active adds large cost and complexity that a 99.9% SLO for one country rarely justifies (and residency may limit regions).

## Summary

- Series components multiply availability down; parallel redundancy multiplies nines up (if failures are independent).
- Multi-AZ with static stability and Multi-AZ data is the production baseline.
- Multi-region active-passive or active-active only when requirements justify the cost; data replication and consistency are the hard parts.
- Cells limit blast radius for large multi-tenant systems.

## Key terms

- **High availability:** Designing to minimise downtime.
- **Static stability:** Continuing to work during failures without needing to make changes or scale.
- **Active-passive / active-active:** A standby region / all regions serving traffic.
- **Cell-based architecture:** Independent copies of a system each serving a subset of users.
- **Blast radius:** How much of the system a failure affects.
