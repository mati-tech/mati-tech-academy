---
title: Performance culture and SLOs
module: 6
position: 2
minutes: 30
objectives:
  - Set latency SLOs and budgets
  - Build performance into design reviews
  - Communicate performance to stakeholders
skills: [performance-tuning-capacity]
sources:
  - title: "Google SRE workbook: Implementing SLOs"
    url: https://sre.google/workbook/implementing-slos/
  - title: "Google SRE workbook: Alerting on SLOs"
    url: https://sre.google/workbook/alerting-on-slos/
  - title: "web.dev: Performance budgets 101"
    url: https://web.dev/articles/performance-budgets-101
---

## Why this matters

Performance decays unless someone owns it. Features add queries, dependencies and JavaScript; data grows; traffic grows. Teams that stay fast make performance visible (SLOs and dashboards), budgeted (latency and resource budgets per component), part of design reviews and CI, and talked about in business terms. Without that, performance work becomes an occasional emergency project after users complain.

## Latency SLOs and error budgets

A latency SLO states what share of requests must be fast enough over a window: "99% of checkout requests complete in under 400 ms over 28 days". The **error budget** is the allowed remainder (1%). Measuring the share of good requests and how fast the budget is being used (**burn rate**) supports alerting and decisions:

```python
import numpy as np
rng = np.random.default_rng(6)
threshold, target = 0.400, 0.99                     # 400 ms, 99% of requests
days = 28
daily_requests = 200_000
good_share = []
for d in range(days):
    slow_share = 0.004 if d < 20 else 0.025          # a regression ships on day 20
    lat = np.where(rng.random(daily_requests) < slow_share, rng.lognormal(np.log(0.9), 0.3, daily_requests),
                   rng.lognormal(np.log(0.12), 0.4, daily_requests))
    good_share.append((lat < threshold).mean())
good_share = np.array(good_share)
budget = 1 - target
spent = (1 - good_share).sum() / (budget * days)
print(f"28-day share of fast requests: {good_share.mean():.3%} (target {target:.0%})")
print(f"error budget spent: {spent:.0%}")
for d in (10, 19, 20, 27):
    burn = (1 - good_share[d]) / budget
    print(f"day {d:2}: fast {good_share[d]:.2%}, burn rate {burn:4.1f}x  {'ALERT: budget burning fast' if burn > 2 else ''}")
```

```text
28-day share of fast requests: 98.872% (target 99%)
error budget spent: 113%
day 10: fast 99.50%, burn rate  0.5x  
day 19: fast 99.49%, burn rate  0.5x  
day 20: fast 97.36%, burn rate  2.6x  ALERT: budget burning fast
day 27: fast 97.42%, burn rate  2.6x  ALERT: budget burning fast
```

Before the regression, the budget burned at 0.5×, half the planned rate; after it, the burn rate jumps to 2.6× and within eight days the 28-day budget is overspent (113%). Burn-rate alerts catch this within hours rather than at the end of the month, and the budget gives a shared rule: when it's spent, reliability and performance work takes priority over new features.

## Budgets for components

Split an end-to-end target into budgets: a 400 ms checkout might allow 50 ms at the edge, 150 ms for the order service, 100 ms for payments, 100 ms of slack. Each team knows its share; a new feature that adds 80 ms must find it somewhere. Frontend teams use performance budgets for page weight and Core Web Vitals (lesson 5.3).

## Performance in the development process

- **Design reviews** ask: expected load and data growth, latency budget, number of round trips, caching, failure behaviour, capacity impact.
- **Definition of done** includes performance tests for critical paths.
- **CI** guards (lesson 5.1) and dashboards per service.
- **Post-incident reviews** for performance incidents, with follow-up actions.
- **Celebrate wins**: report savings in users' time and infrastructure cost.

## Communicating with stakeholders

Translate: "p95 checkout latency rose from 300 to 900 ms" becomes "one in twenty customers now waits almost a second at checkout; similar slowdowns have cost us conversions before". Show trends against SLOs, cost per request, and the business impact of planned work (for example, "reducing the image payload will cut mobile load time by about two seconds for our slowest third of users").

## Common mistakes

- **SLOs nobody looks at.**
- **No ownership** of end-to-end latency.
- **Budgets without enforcement** in CI or reviews.
- **Performance discussed only during incidents.**
- **Technical jargon** with business stakeholders.

## Try it

Write a latency SLO, an error budget policy and a component budget for a search API whose users expect results "instantly".

Possible answer: SLO: 99% of search requests return in under 300 ms over 28 days (measured at the load balancer, successful responses only, errors counted against a separate availability SLO). Policy: if more than 50% of the monthly budget is spent, freeze non-urgent feature releases for search and prioritise performance work; page on-call at burn rate > 10× over 1 hour or > 2× over 6 hours. Component budget: gateway 20 ms, query parsing 10 ms, index lookup 150 ms, ranking 80 ms, slack 40 ms.

## Summary

- Latency SLOs define the share of fast requests; error budgets and burn rates guide alerts and priorities.
- Split end-to-end targets into component budgets and enforce them in design reviews and CI.
- Build performance into the development process and communicate it in business terms.

## Key terms

- **Latency SLO:** A target share of requests faster than a threshold.
- **Error budget:** The allowed share of requests missing the SLO.
- **Burn rate:** How fast the error budget is being used relative to plan.
- **Latency budget:** The share of an end-to-end target allocated to a component.
- **Performance culture:** Shared ownership and habits that keep systems fast.
