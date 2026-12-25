---
title: Capacity planning
module: 5
position: 2
minutes: 35
objectives:
  - Forecast demand
  - Model capacity and headroom
  - Plan for peaks and failures
skills: [performance-tuning-capacity]
sources:
  - title: "Google SRE book: Software engineering in SRE (capacity planning)"
    url: https://sre.google/sre-book/software-engineering-in-sre/
  - title: "John Allspaw: The Art of Capacity Planning"
    url: https://www.oreilly.com/library/view/the-art-of/9780596518578/
  - title: "AWS Well-Architected: Performance efficiency pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/performance-efficiency-pillar/welcome.html
---

## Why this matters

Running out of capacity causes outages; buying far too much wastes money. Hardware orders take weeks or months, cloud quotas need requests, and databases can't be scaled in minutes. Capacity planning connects business forecasts (users, orders, campaigns) with measured system limits (from load tests) to decide what to provision, when, and with how much safety margin, including surviving the failure of a node, a zone or a whole region.

## The ingredients

1. **Demand forecast**: historical peak traffic, growth trends, seasonality (holidays, month-end, school terms), planned events (marketing campaigns, launches).
2. **Capacity per unit**: from load tests, the usable throughput of one instance (or one database node) while meeting SLOs (lesson 2.3).
3. **Headroom policy**: target utilisation at peak (for example 60–70%), plus redundancy (N+1 or N+2; survive losing a zone).
4. **Lead times** and costs for each resource.
5. **Bottleneck awareness**: the database, a third-party API quota or a licence limit may saturate before app servers.

## A worked forecast

```python
import numpy as np
months = np.arange(18)
rng = np.random.default_rng(8)
season = 1 + 0.25 * np.exp(-((months % 12) - 10.5) ** 2 / 2)          # November–December peak
peak_rps = (900 * 1.035 ** months) * season * rng.normal(1, 0.03, 18)  # observed monthly peaks
# fit growth on de-seasonalised data (log scale -> exponential growth)
coef = np.polyfit(months, np.log(peak_rps / season), 1)
monthly_growth = np.exp(coef[0]) - 1
future = np.arange(18, 30)
forecast = np.exp(np.polyval(coef, future)) * (1 + 0.25 * np.exp(-((future % 12) - 10.5) ** 2 / 2))
print(f"fitted growth: {monthly_growth:.1%} per month; last observed peak {peak_rps[-1]:.0f} req/s")

per_instance = 140            # usable req/s per instance at the latency SLO (from load tests)
target_util = 0.7             # plan to run at most 70% of usable capacity at peak
zones = 3                     # must survive losing one zone of three
def instances_needed(rps):
    base = np.ceil(rps / (per_instance * target_util))
    return int(np.ceil(base * zones / (zones - 1)))                   # spread over 3 zones, survive 1 loss
for m, rps in zip(future, forecast):
    if m in (18, 20, 22, 23, 26, 29):
        print(f"month {m:2}: forecast peak {rps:5.0f} req/s -> {instances_needed(rps):3} instances")
db_limit = 3200               # database becomes the bottleneck at this rate (from load tests)
first = next((m for m, r in zip(future, forecast) if r > db_limit * 0.7), None)
print(f"database passes 70% of its limit in month {first}: start scaling work at least a quarter before")
```

```text
fitted growth: 4.0% per month; last observed peak 1685 req/s
month 18: forecast peak  1741 req/s ->  27 instances
month 20: forecast peak  1902 req/s ->  30 instances
month 22: forecast peak  2482 req/s ->  39 instances
month 23: forecast peak  2581 req/s ->  41 instances
month 26: forecast peak  2376 req/s ->  38 instances
month 29: forecast peak  2669 req/s ->  42 instances
database passes 70% of its limit in month 22: start scaling work at least a quarter before
```

The forecast shows how many app instances to have before the next seasonal peak (about 41 in months 22–23, against 27 now) and, more importantly, when a harder bottleneck arrives: the database crosses 70% of its limit in month 22, at the seasonal peak, only four months from now. That work must start immediately, because it may need months (read replicas, sharding, query optimisation, caching). Forecasts are uncertain: plan with ranges, revisit monthly, and keep the ability to scale quickly (autoscaling, pre-approved quotas).

## Peaks, failures and autoscaling

- **Plan for the peak of the peak**: Black Friday minute-level peaks can be several times the daily average.
- **Redundancy**: capacity must hold when a zone, node or dependency fails; failover traffic must fit in what remains.
- **Autoscaling** helps with gradual changes, but reacts in minutes; fast spikes need pre-warmed capacity, queues or load shedding. Stateful systems (databases) rarely autoscale quickly.
- **Degradation plans**: switch off expensive features (recommendations, search suggestions) under extreme load.

## Common mistakes

- **Planning on averages**, not peaks.
- **Ignoring redundancy** so a zone failure overloads the rest.
- **App servers only**, missing database, cache, network and third-party limits.
- **Trusting autoscaling for sudden spikes.**
- **One-off plans** never updated as growth changes.

## Try it

Usable capacity per instance is 200 req/s at the SLO. Next Black Friday's forecast peak is 5,000 req/s, you target 65% utilisation at peak, and you must survive losing one of two zones. How many instances do you need?

Possible answer: at 65% utilisation each instance handles 130 req/s, so 5,000 / 130 ≈ 38.5 → 39 instances must remain after losing a zone. With two zones, each zone must hold all 39, so 78 instances in total (39 per zone). Also check the database and other shared dependencies at 5,000 req/s, and pre-warm before the event rather than relying on autoscaling.

## Summary

- Capacity planning combines demand forecasts (trend, seasonality, events) with measured capacity per unit, headroom and redundancy.
- Model all bottlenecks (databases, quotas) and their lead times, not only stateless servers.
- Plan for peaks and failures, use autoscaling where it fits, prepare degradation modes and revisit forecasts regularly.

## Key terms

- **Capacity planning:** Ensuring enough resources for future demand.
- **Headroom:** Spare capacity above expected peak.
- **N+1 redundancy:** Enough capacity to survive one failure.
- **Seasonality:** Regular periodic variation in demand.
- **Autoscaling:** Automatically adjusting resources to load.
- **Lead time:** Time needed to obtain or build capacity.
