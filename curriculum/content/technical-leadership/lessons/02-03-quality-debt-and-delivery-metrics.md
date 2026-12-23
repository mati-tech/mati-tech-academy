---
title: Quality, debt and delivery metrics
module: 2
position: 3
minutes: 35
objectives:
  - Use DORA metrics
  - Balance features, quality and debt
  - Improve engineering practices with evidence
skills: [technical-direction, engineering-delivery-leadership]
sources:
  - title: "DORA: the four keys and research programme"
    url: https://dora.dev/
  - title: "Forsgren, Humble, Kim: Accelerate (IT Revolution)"
    url: https://itrevolution.com/product/accelerate/
  - title: "SPACE framework for developer productivity (ACM Queue)"
    url: https://queue.acm.org/detail.cfm?id=3454124
---

## Why this matters

"We need to slow down to fix quality" versus "we need to ship features faster" is the oldest argument in software teams. Research by the DORA programme (summarised in the book *Accelerate*) showed it's a false choice: high-performing teams are both faster **and** more stable, because practices like small batches, automation and fast feedback improve both. Leaders need evidence to steer that conversation, without turning metrics into targets that people game.

## The DORA metrics

| Metric | Measures | Elite-level direction |
|---|---|---|
| **Deployment frequency** | How often you deploy to production | On demand, many times a day |
| **Lead time for changes** | Commit to running in production | Less than a day |
| **Change failure rate** | Share of deployments causing a failure needing remediation | Low (around 5–15% or less) |
| **Time to restore service** (failed deployment recovery time) | How long to recover from a failure | Less than an hour |

DORA's recent reports also consider **reliability** (meeting operational targets) and **rework rate**. Compute them from your deployment and incident data:

```python
from datetime import datetime, timedelta
from statistics import median

deploys = [  # (commit time of oldest change, deploy time, caused failure?, restored after hours)
    ("2026-11-02 10:00", "2026-11-04 16:00", False, None), ("2026-11-05 09:30", "2026-11-09 11:00", True, 5.0),
    ("2026-11-10 14:00", "2026-11-12 10:00", False, None), ("2026-11-16 11:00", "2026-11-19 15:00", False, None),
    ("2026-11-20 08:00", "2026-11-25 17:00", True, 9.5), ("2026-11-26 10:00", "2026-11-30 12:00", False, None),
]
def summarise(rows, label):
    lead = [(datetime.fromisoformat(d) - datetime.fromisoformat(c)) / timedelta(hours=1) for c, d, _, _ in rows]
    span_days = (datetime.fromisoformat(rows[-1][1]) - datetime.fromisoformat(rows[0][1])).days or 1
    failures = [r for r in rows if r[2]]
    print(f"{label}: {len(rows)} deploys in {span_days} days ({len(rows) / span_days * 7:.1f}/week), "
          f"median lead time {median(lead):.0f} h, change failure rate {len(failures) / len(rows):.0%}, "
          f"median restore {median([r[3] for r in failures]) if failures else 0:.1f} h")

summarise(deploys, "November (weekly batches)")

# After introducing trunk-based development, CI/CD and feature flags: smaller, more frequent changes
after, t = [], datetime(2026, 12, 1, 9)
for i in range(40):
    commit = t + timedelta(hours=(i % 5) * 2)
    deploy = commit + timedelta(hours=3 + (i % 4))
    failed = i in (7, 23, 31)
    after.append((commit.isoformat(), deploy.isoformat(), failed, 0.5 if failed else None))
    t += timedelta(hours=12)
summarise(after, "December (small batches)  ")
```

```text
November (weekly batches): 6 deploys in 25 days (1.7/week), median lead time 87 h, change failure rate 33%, median restore 7.2 h
December (small batches)  : 40 deploys in 19 days (14.7/week), median lead time 4 h, change failure rate 8%, median restore 0.5 h
```

Small, frequent changes reduce lead time and make failures smaller and quicker to fix: the pattern the research found across thousands of teams.

## Using metrics well

- Use them to **learn and improve**, not to rank teams or individuals; **Goodhart's law**: when a measure becomes a target, it ceases to be a good measure (deployments split artificially, incidents not recorded).
- Combine with other perspectives: the **SPACE** framework (satisfaction, performance, activity, communication, efficiency) reminds you that productivity has many dimensions, and developer surveys reveal friction metrics miss.
- Look at **trends** for your team, not comparisons between very different teams.
- Pair each metric with the **practices** that move it: CI, trunk-based development, test automation, deployment automation, monitoring, small batches, loosely coupled architecture.

## Balancing features, quality and debt

- Make **technical debt visible** with its cost: "the flaky test suite costs about 6 engineer-hours a week in reruns" or "the payment module caused 4 of the last 6 incidents".
- Agree a **capacity allocation** with product (for example 70% features, 20% quality and debt, 10% learning and experiments), adjusted by evidence.
- Tie improvements to outcomes product cares about: speed of future features, incident reduction, customer complaints.
- Use the **boy scout rule** (leave code better than you found it) for small improvements and planned work for big ones.

## Common mistakes

- **Using DORA metrics to rank individuals.**
- **Optimising one metric** (deploy frequency) while failure rate rises.
- **Debt described emotionally** ("the code is a mess") instead of with costs.
- **No capacity for improvement**, so quality decays.
- **Measuring without acting.**

## Try it

Product asks why the team "wastes" 20% of capacity on non-feature work. Prepare a short answer with evidence.

Possible answer: show the trend: since dedicating 20% to quality, lead time fell from 4 days to 1, change failure rate from 30% to 10%, and customer-facing incidents from 6 to 2 per month; engineers reran flaky builds 6 hours a week less. Translate: features reach customers faster and with fewer regressions, and fewer incidents means less unplanned work interrupting the roadmap. Offer to review the allocation quarterly against these metrics and to prioritise debt items by their impact on upcoming product goals.

## Summary

- DORA metrics (deployment frequency, lead time, change failure rate, time to restore) show that speed and stability go together through good practices.
- Use metrics for learning, watch Goodhart's law, combine with SPACE and developer feedback, and connect metrics to practices.
- Make debt visible in costs, agree capacity for quality with product, and tie improvements to outcomes.

## Key terms

- **DORA metrics:** Four key measures of software delivery performance.
- **Lead time for changes:** Time from commit to production.
- **Change failure rate:** Share of deployments causing failures.
- **Goodhart's law:** A measure that becomes a target loses its value.
- **SPACE:** A multidimensional framework for developer productivity.
- **Capacity allocation:** Planned split of team time between kinds of work.
