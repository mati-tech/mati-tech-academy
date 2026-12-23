---
title: Cost and total cost of ownership
module: 4
position: 2
minutes: 35
objectives:
  - Estimate cloud and licence costs
  - Compare TCO over several years
  - Design for cost efficiency
skills: [solution-quality-tradeoffs]
sources:
  - title: "FinOps Foundation: FinOps framework"
    url: https://www.finops.org/framework/
  - title: "AWS Well-Architected: Cost optimisation pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html
  - title: "Wikipedia: Total cost of ownership"
    url: https://en.wikipedia.org/wiki/Total_cost_of_ownership
---

## Why this matters

Cost is a quality attribute like any other, and often the one that decides whether a project is approved. Comparing only purchase price or monthly cloud bills misleads: people, implementation, integration, support, migration and the cost of running something for five years usually dwarf the sticker price. Architects who can produce a credible **total cost of ownership** (TCO) earn trust with finance and sponsors.

## What goes into TCO

- **One-off**: development or implementation, integration, data migration, training, hardware purchase, project management.
- **Recurring**: licences or subscriptions, cloud resources, support contracts, the team that maintains and operates it, security and compliance (audits, tools), upgrades.
- **Hidden or risk-related**: downtime costs, vendor price increases, exit and re-migration, the opportunity cost of the team's time.

## Comparing options over five years

```python
years = 5
users_y1, user_growth = 400, 0.25

def users(y): return users_y1 * (1 + user_growth) ** (y - 1)

def build(y):          # thousand RUB
    one_off = 18_000 if y == 1 else 0                       # 6 developers x ~6 months incl. analysis and testing
    team = 3 * 4_200                                         # 3 people maintaining and improving, fully loaded per year
    infra = 1_400 + 0.9 * users(y)                           # cloud hosting grows slowly with users
    return one_off + team + infra

def saas(y):
    one_off = 3_500 if y == 1 else 0                         # implementation partner, integration, migration
    price_per_user = 18 * (1.10 ** (y - 1))                  # 18k RUB per user per year, +10% a year
    admin = 1 * 4_200                                        # one internal administrator / product owner
    return one_off + users(y) * price_per_user + admin

print(f"{'year':>4} {'users':>6} {'build':>10} {'SaaS':>10}")
tb = ts = 0
for y in range(1, years + 1):
    b, s = build(y), saas(y); tb += b; ts += s
    print(f"{y:4} {users(y):6.0f} {b / 1000:9.1f}M {s / 1000:9.1f}M")
print(f"{'5-yr':>4} {'':6} {tb / 1000:9.1f}M {ts / 1000:9.1f}M")
crossover = next((y for y in range(1, 15) if sum(saas(k) for k in range(1, y + 1)) > sum(build(k) for k in range(1, y + 1))), None)
print("cumulative SaaS cost exceeds build in year:", crossover)
```

```text
year  users      build       SaaS
   1    400      32.4M      14.9M
   2    500      14.4M      14.1M
   3    625      14.6M      17.8M
   4    781      14.7M      22.9M
   5    977      14.9M      29.9M
5-yr             91.0M      99.7M
cumulative SaaS cost exceeds build in year: 5
```

The SaaS is far cheaper at the start (no 18 million build), but its per-user price grows with both user numbers and yearly increases, and over five years it ends up slightly more expensive in total (about 100 against 91 million), overtaking the build option in year 5. The answer depends on the horizon and the growth assumptions, which is exactly what the sponsor needs to see. Present TCO as **ranges with assumptions** (user growth, price increases, team cost), show sensitivity to the key drivers, and include non-financial factors (time to market, fit, risk). Discount future costs (net present value) for large, long decisions.

## Designing for cost

- **Right-size and autoscale**: pay for what's used; scale to zero for non-production at night.
- **Choose pricing models**: reserved capacity or committed-use discounts for steady loads, spot/preemptible instances for interruptible batch work, serverless for spiky low volumes.
- **Managed services** often cost more per unit but less in people time.
- **Data costs**: storage tiers (hot, cold, archive), retention policies, and **egress** (data leaving a cloud is often expensive).
- **Architecture choices**: caching reduces database size; asynchronous processing smooths peaks; avoiding unnecessary microservices reduces platform overhead.
- **FinOps practices**: tagging by team and product, budgets and alerts, regular reviews of top spenders, showing teams their own costs.

## Common mistakes

- **Comparing licence price with nothing** (ignoring people and implementation).
- **Ignoring growth** in per-user or usage-based pricing.
- **Forgetting egress, logging and backup costs** in cloud estimates.
- **Point estimates presented as certainties.**
- **No cost ownership**, so bills grow unnoticed.

## Try it

Your cloud bill for a reporting platform doubled in six months while usage grew 20%. Where do you look?

Possible answer: break costs down by service and tag: compute (instances left running, oversized, no autoscaling, non-production running 24/7), storage (unbounded data growth, logs and snapshots never expiring, data in hot tiers), data transfer (egress to users or other clouds, cross-zone traffic), managed services (database tier upgrades, query engines billed by data scanned with inefficient queries), and new resources nobody owns. Then fix: right-size, schedule non-production, lifecycle policies, query optimisation and partitioning, reserved capacity for the steady base, and budgets with alerts per team.

## Summary

- TCO includes one-off, recurring and hidden costs over the solution's life, especially people.
- Compare options over several years with ranges, assumptions, growth and sensitivity; per-user pricing can overtake build costs over time.
- Design for cost: right-sizing, autoscaling, pricing models, managed services, storage tiers, egress awareness and FinOps ownership.

## Key terms

- **TCO:** Total cost of ownership.
- **Egress:** Data transferred out of a cloud or network, often charged.
- **Reserved / committed-use pricing:** Discounts for committing to capacity.
- **Spot instances:** Cheap, interruptible compute.
- **FinOps:** Practices for managing cloud cost with shared ownership.
- **Net present value:** Future costs discounted to today's value.
