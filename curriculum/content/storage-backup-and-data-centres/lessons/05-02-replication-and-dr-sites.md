---
title: Replication and DR sites
module: 5
position: 2
minutes: 30
objectives:
  - Compare synchronous and asynchronous replication
  - Choose hot, warm and cold sites or cloud DR
  - Plan failover and failback
skills: [backup-recovery]
sources:
  - title: "PostgreSQL documentation: High availability, load balancing and replication"
    url: https://www.postgresql.org/docs/current/high-availability.html
  - title: "Wikipedia: Disaster recovery"
    url: https://en.wikipedia.org/wiki/Disaster_recovery
  - title: "Google Cloud: Disaster recovery planning guide"
    url: https://cloud.google.com/architecture/dr-scenarios-planning-guide
---

## Why this matters

Backups get data back eventually; **replication** keeps a second, up-to-date copy ready, so service can move to another site in minutes when the primary one fails. Choosing the replication mode and DR site type is a trade-off between data loss, performance, distance and cost.

## Synchronous versus asynchronous

- **Synchronous**: a write is confirmed only after both sites have it. RPO ≈ 0, but every write waits for the round trip to the second site, so distance adds latency, and if the replica link fails, the primary must either stop or fall back to async.
- **Asynchronous**: the primary confirms immediately and ships changes afterwards. No write penalty and any distance, but a failure loses whatever hadn't been shipped (replication lag).

```python
fibre_km_per_ms = 200            # light in fibre travels ~200 km per ms one way
commit_local_ms = 0.5

print(f"{'distance':>9} {'sync commit':>12} {'max commits/s per connection':>30}")
for km in [5, 50, 200, 700, 2000]:
    rtt = 2 * km / fibre_km_per_ms
    commit = commit_local_ms + rtt
    print(f"{km:>6} km {commit:>9.2f} ms {1000 / commit:>27,.0f}")

writes_per_s, lag_s = 1200, 3.5
print(f"\nasync with {lag_s} s lag at {writes_per_s} writes/s: up to {writes_per_s * lag_s:,.0f} writes lost if the primary dies")
```

```text
 distance  sync commit   max commits/s per connection
     5 km      0.55 ms                       1,818
    50 km      1.00 ms                       1,000
   200 km      2.50 ms                         400
   700 km      7.50 ms                         133
  2000 km     20.50 ms                          49

async with 3.5 s lag at 1200 writes/s: up to 4,200 writes lost if the primary dies
```

This is why synchronous replication is used within a metro area (two data centres tens of kilometres apart, or availability zones), and asynchronous replication across regions. Many designs combine both: synchronous to a nearby site for zero data loss, asynchronous to a distant one for regional disasters.

Replication exists at several layers: storage arrays (block replication), hypervisors (VM replication), databases (PostgreSQL streaming replication, MySQL replication, SQL Server Always On), and applications (event streams, multi-region databases).

## DR site types

| Type | Readiness | RTO | Cost |
|---|---|---|---|
| **Cold site** | Space, power, network; hardware and data restored after disaster | Days | Low |
| **Warm site** | Hardware in place, data replicated or restored regularly, systems partly running | Hours | Medium |
| **Hot site** | Fully running replica, continuously synchronised | Minutes | High |
| **Cloud DR** | Replicas or backups in the cloud, infrastructure started on demand (pilot light, warm standby) | Minutes–hours | Pay mostly when used |
| **Active-active** | Both sites serve traffic all the time | Near zero | Highest, complex consistency |

Consider **distance** (far enough not to share the same disaster: flood plain, power grid, region), **independence** (different providers or power feeds), **capacity** (can the DR site carry full load?), **network** (how users and partners reach it: DNS changes, BGP, VPNs) and **data residency** laws.

## Failover and failback

- **Failover** decision: who declares a disaster, using which criteria (to avoid "split brain", where both sites think they're primary). Automatic failover needs reliable fencing and quorum (for example Patroni with etcd for PostgreSQL).
- **Steps**: stop writes at the primary if possible, promote the replica, redirect traffic (DNS with low TTL, load balancers, VIPs), verify, communicate.
- **Failback**: after the primary site is repaired, resynchronise it from the DR site (now the source of truth) and switch back in a planned window, which is often harder than failover and needs its own runbook.

## Common mistakes

- **Synchronous replication over long distances**, crippling performance.
- **DR site sharing a risk** with the primary (same building, same power grid, same cloud region).
- **DR capacity too small** for real load.
- **No fencing**, causing split brain and divergent data.
- **No failback plan.**

## Try it

A company in Novosibirsk has one data centre and wants protection against a site-wide disaster for its ERP database (RPO 5 minutes, RTO 2 hours). Propose a design.

Possible answer: asynchronous database replication (streaming replication or the ERP's native method) to a warm standby in a different city or a cloud region, typically with lag of seconds (meeting RPO 5 minutes with monitoring of lag); application servers prepared as images or kept minimally running at the DR site; documented failover with DNS changes (low TTL) and VPN access for users; monthly lag reports, quarterly failover tests; backups still taken from the replica to immutable storage; a failback runbook.

## Summary

- Synchronous replication gives near-zero RPO but adds round-trip latency, suiting short distances; asynchronous suits long distances with some data loss.
- Cold, warm, hot, cloud and active-active DR sites trade RTO against cost; choose independent, sufficiently distant sites.
- Plan failover decisions, fencing, traffic redirection and failback, and test them.

## Key terms

- **Synchronous / asynchronous replication:** Writes confirmed at both sites / shipped after confirmation.
- **Replication lag:** How far a replica is behind the primary.
- **Cold / warm / hot site:** DR sites with increasing readiness.
- **Failover / failback:** Switching to the DR site / returning to the primary.
- **Split brain:** Two sites both acting as primary.
- **Fencing:** Preventing a failed primary from continuing to write.
