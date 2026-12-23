---
title: Reliability and availability
module: 3
position: 3
minutes: 40
objectives:
  - Calculate availability of compositions
  - Design redundancy and failover
  - Set SLOs and error budgets
skills: [solution-quality-tradeoffs]
sources:
  - title: "Google SRE book: Service level objectives"
    url: https://sre.google/sre-book/service-level-objectives/
  - title: "AWS Well-Architected: Reliability pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html
  - title: "Wikipedia: High availability"
    url: https://en.wikipedia.org/wiki/High_availability
---

## Why this matters

Every component fails eventually: servers, disks, networks, cloud zones, third-party APIs, deployments. Users judge the solution by whether **it** works, not whether each part is fine. Reliability design decides how failures are contained, how fast service recovers, and how much availability is worth paying for, because every extra "nine" costs more.

## Availability arithmetic

Components in **series** (all needed) multiply availabilities; redundant components in **parallel** (any one is enough) multiply unavailabilities:

```python
def series(*a):
    out = 1.0
    for x in a: out *= x
    return out

def parallel(*a):
    down = 1.0
    for x in a: down *= (1 - x)
    return 1 - down

def downtime(a, hours=30 * 24):
    return (1 - a) * hours * 60     # minutes per 30-day month

lb, app, db, payments, dns = 0.9995, 0.999, 0.999, 0.9995, 0.9999
single = series(dns, lb, app, db, payments)
print(f"single instances in series: {single:.4%}  -> ~{downtime(single):.0f} min/month down")

app_pair = parallel(app, app)                     # two app servers behind the balancer
db_ha = parallel(db, db) * 0.9998                 # primary + standby, failover mechanism itself 99.98%
redundant = series(dns, lb, app_pair, db_ha, payments)
print(f"redundant app and database:  {redundant:.4%}  -> ~{downtime(redundant):.0f} min/month down")

chain = series(*[0.999] * 8)                      # 8 microservices called synchronously in a chain
print(f"8 services at 99.9% in a synchronous chain: {chain:.3%} -> ~{downtime(chain):.0f} min/month down")
print(f"payments provider alone limits the whole flow to {payments:.2%} unless there is a fallback")
```

```text
single instances in series: 99.6904%  -> ~134 min/month down
redundant app and database:  99.8699%  -> ~56 min/month down
8 services at 99.9% in a synchronous chain: 99.203% -> ~344 min/month down
payments provider alone limits the whole flow to 99.95% unless there is a fallback
```

Redundancy helps where it removes single points of failure, but the overall figure is capped by what remains in series (here the external payment provider). Long synchronous chains erode availability quickly, one of the reasons to use asynchronous integration (lesson 2.2).

## Designing for failure

- **Remove single points of failure**: at least two instances across failure domains (availability zones, racks, data centres); redundant network paths; replicated databases with tested failover.
- **Graceful degradation**: if recommendations fail, show the page without them; if the payment provider is down, accept orders for later payment or switch to a second provider.
- **Timeouts, retries with backoff and circuit breakers** for dependencies; **bulkheads** so one failing dependency can't exhaust all threads.
- **Health checks and automatic recovery** (restart, replace, reschedule).
- **Safe deployments**: canaries, blue-green, feature flags, fast rollback (many outages are self-inflicted by changes).
- **Disaster recovery** for region or site loss with RTO/RPO from the business impact analysis (GRC course lesson 5.1).

## SLOs and error budgets

A **service level indicator** (SLI) measures what users experience (share of successful checkout requests under 1 s); a **service level objective** (SLO) is the target (99.9% over 30 days); an **SLA** is a contractual promise with penalties, usually looser than the SLO. The **error budget** is what's left: 99.9% allows about 43 minutes of failure per month. When the budget is spent, the team slows feature releases and invests in reliability; when plenty remains, it can move faster. This turns "how reliable should we be?" into an explicit business choice.

Choosing the target: ask what users and the business need (an internal reporting tool and a payment API deserve different SLOs) and what each extra nine costs (multi-region active–active designs can cost several times more).

## Common mistakes

- **Promising 99.99%** on top of dependencies that offer 99.9%.
- **Redundancy in the same failure domain** (two servers in one rack, one zone).
- **Failover never tested.**
- **No graceful degradation**: optional features take down the core flow.
- **SLAs without SLOs and monitoring** behind them.

## Try it

An online pharmacy wants "99.99% availability" for ordering. Its stack: CDN, two app instances in one zone, a single database, an external payment gateway (99.95% SLA), and SMS confirmation via a provider (99.9%). What do you tell them?

Possible answer: with these dependencies in series, 99.99% (about 4 minutes downtime a month) is impossible: the payment gateway alone allows ~22 minutes. Options: make SMS asynchronous and non-blocking (orders don't depend on it); add a second payment provider or allow "pay on delivery" as fallback; spread app instances across zones; add a database standby with automatic failover; then 99.9–99.95% is realistic. Propose an SLO of 99.9% for successful order placement, measure it, and revisit if business value justifies multi-region investment.

## Summary

- Availability multiplies in series and improves in parallel; remaining single dependencies cap the total, and synchronous chains erode it.
- Remove single points of failure across failure domains, degrade gracefully, protect against dependency failures, deploy safely and plan DR.
- Use SLIs, SLOs and error budgets to make reliability an explicit, measurable business choice.

## Key terms

- **Availability:** Share of time a service works as intended.
- **Single point of failure:** A component whose failure stops the service.
- **Failure domain:** A set of components that can fail together.
- **Graceful degradation:** Continuing with reduced functionality.
- **SLI / SLO / SLA:** Indicator / objective / agreement for service levels.
- **Error budget:** Allowed unreliability within an SLO.
