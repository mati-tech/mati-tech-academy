---
title: Service level objectives and error budgets
module: 4
position: 1
minutes: 35
objectives:
  - Define SLIs that reflect user experience
  - Set SLOs and calculate error budgets
  - Use error budgets to balance reliability and new features
  - Distinguish SLOs from SLAs
skills: [slo-alerting-incidents]
sources:
  - title: "Google SRE book: Service Level Objectives"
    url: https://sre.google/sre-book/service-level-objectives/
  - title: "Google SRE workbook: Implementing SLOs"
    url: https://sre.google/workbook/implementing-slos/
  - title: "OpenSLO specification"
    url: https://github.com/OpenSLO/OpenSLO
---

## Why this matters

"Make it as reliable as possible" isn't a goal: 100% is impossible and chasing it slows everything else down. **Service level objectives** turn reliability into a number agreed with the business: how reliable is reliable enough for users? Then the team knows when to ship features and when to stop and fix things, and alerts can fire only when that goal is at risk.

## SLI, SLO, SLA

- **SLI (indicator):** a measurement of user experience, usually a ratio of good events to all events:
  - Availability: successful requests / all requests.
  - Latency: requests faster than 500 ms / all requests.
  - Freshness (pipelines): data updated within 15 minutes / all checks.
  - Correctness: correct results / all results.
- **SLO (objective):** a target for an SLI over a window: "99.5% of checkout requests succeed, over 28 days".
- **SLA (agreement):** a contract with customers, with penalties. SLAs should be **looser** than internal SLOs, so you notice problems before you owe refunds.

Choose SLIs from **user journeys** (sign in, search, pay), measured as close to the user as possible (load balancer, client).

## Error budgets

The **error budget** is what the SLO allows to fail: `1 − SLO`.

```python
slo = 0.995
window_days = 28
requests = 12_000_000                     # expected in the window

budget_fraction = 1 - slo
print(f"error budget: {budget_fraction:.1%} of requests = {requests * budget_fraction:,.0f} failed requests")
print(f"as full downtime: {window_days * 24 * 60 * budget_fraction:.0f} minutes in {window_days} days")

for nines in (0.99, 0.999, 0.9999):
    minutes = 30 * 24 * 60 * (1 - nines)
    print(f"{nines:.2%} over 30 days allows {minutes:7.1f} minutes of downtime")

# halfway through the window: 21,000 failed requests so far
failed = 21_000
consumed = failed / (requests * budget_fraction)
print(f"budget consumed: {consumed:.0%}")
```

```text
error budget: 0.5% of requests = 60,000 failed requests
as full downtime: 202 minutes in 28 days
99.00% over 30 days allows   432.0 minutes of downtime
99.90% over 30 days allows    43.2 minutes of downtime
99.99% over 30 days allows     4.3 minutes of downtime
budget consumed: 35%
```

Each extra "nine" costs much more effort: 99.99% allows about 4 minutes a month, less than a single slow deployment rollback.

## Using the budget

Agree an **error budget policy** in advance:

- Budget remaining: ship features, run experiments, do risky migrations.
- Budget burning fast or exhausted: freeze risky releases, prioritise reliability work (fixing the causes of recent incidents, better tests, capacity).
- Review SLOs regularly: if users are unhappy while you meet the SLO, the SLI is wrong; if you always have 90% budget left, the SLO may be stricter than needed (or you can move faster).

## Choosing targets

- Start from **user expectations and past performance**: if you were at 99.7% last quarter, 99.5% is achievable; 99.99% isn't, yet.
- Different journeys deserve different targets: payments stricter than profile pictures.
- Your service can't be more reliable than its critical dependencies combined, unless you design around them (retries, fallbacks, queues).

## Implementing

```promql
# availability SLI over 28 days
sum(rate(http_requests_total{service="checkout", status!~"5.."}[28d]))
/
sum(rate(http_requests_total{service="checkout"}[28d]))

# latency SLI: share of requests faster than 0.5 s (needs a 0.5 bucket)
sum(rate(http_request_duration_seconds_bucket{service="checkout", le="0.5"}[28d]))
/
sum(rate(http_request_duration_seconds_count{service="checkout"}[28d]))
```

Tools such as **Sloth** and **Pyrra** generate recording rules, burn-rate alerts (next lesson) and dashboards from a short SLO definition; Grafana, Datadog and cloud providers have SLO features too.

## Common mistakes

- **SLOs on CPU or server uptime** instead of user experience.
- **100% targets.**
- **SLOs nobody acts on**, with no budget policy.
- **SLA equal to the SLO**, leaving no safety margin.

## Try it

1. A file-upload service handles 3 million uploads in 30 days, with an SLO of 99.9% successful uploads. How many failures does the budget allow?
2. Write two SLIs for a nightly data-export pipeline.

Possible answers: 1. 0.1% of 3,000,000 = 3,000 failed uploads in 30 days. 2. Freshness: proportion of days the export is complete by 06:00 (target 99%); correctness: proportion of exports that pass validation checks (row counts, checksums) (target 99.9%).

## Summary

- SLIs measure user experience as good events / all events; SLOs set targets over a window; SLAs are looser external contracts.
- The error budget (1 − SLO) quantifies acceptable failure; a budget policy decides between features and reliability work.
- Choose targets from user needs and history; each extra nine is much harder.
- Implement SLIs in PromQL or with tools like Sloth and Pyrra.

## Key terms

- **SLI:** Service level indicator, a measure of service quality.
- **SLO:** Service level objective, a target for an SLI.
- **SLA:** Service level agreement, a contract with consequences.
- **Error budget:** The allowed amount of unreliability, 1 − SLO.
- **Error budget policy:** Agreed actions depending on budget use.
