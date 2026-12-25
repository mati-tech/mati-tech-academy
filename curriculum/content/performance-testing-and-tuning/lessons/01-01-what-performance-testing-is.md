---
title: What performance testing is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Distinguish load, stress, spike, soak and scalability tests
  - Connect performance to users and business goals
  - Define performance requirements
skills: [performance-testing]
sources:
  - title: "Google SRE book: Service level objectives"
    url: https://sre.google/sre-book/service-level-objectives/
  - title: "web.dev: Why speed matters"
    url: https://web.dev/learn/performance/why-speed-matters
  - title: "Grafana k6: Load test types"
    url: https://grafana.com/docs/k6/latest/testing-guides/test-types/
---

## Why this matters

Slow software loses users and money, and overloaded software fails outright. Ticket sites crash when concerts go on sale; tax portals slow to a crawl near deadlines; online shops go down on Black Friday; a payment API that adds a second to checkout loses customers. Studies collected by Google's web.dev show measurable drops in conversions as page load times grow. **Performance testing** finds these problems before users do, and **performance tuning** fixes them, ideally with evidence rather than guesswork.

## Kinds of performance tests

| Test | Question | Typical shape |
|---|---|---|
| **Load test** | Does it meet targets at expected load? | Ramp to expected peak, hold |
| **Stress test** | Where and how does it break? | Increase load until failure |
| **Spike test** | Can it handle sudden surges? | Jump from normal to many times normal |
| **Soak (endurance) test** | Does it degrade over hours or days (leaks, growth)? | Moderate load for a long time |
| **Scalability test** | Does adding resources add capacity? | Repeat at 1, 2, 4… instances |
| **Benchmark / micro-benchmark** | How fast is this component or function? | Repeated isolated runs |

Performance testing differs from functional testing: the output isn't pass/fail on a single request but distributions of latency, throughput, errors and resource use under defined conditions.

## Performance requirements

Vague goals ("it should be fast") can't be tested. Good requirements specify:

- **Metric and percentile**: "95% of search requests complete within 300 ms, 99% within 800 ms" (lesson 1.2).
- **Load**: "at 1,200 requests per second, the expected peak for Black Friday plus 50% headroom".
- **Mix and data**: which operations in what proportions, with realistic data volumes.
- **Error budget**: "fewer than 0.1% errors".
- **Resources and cost**: "on the current 6-instance cluster" or "under 40% CPU at normal load".
- **Time**: sustained for an hour; no degradation over 24 hours for soak tests.

These usually come from **service level objectives (SLOs)**, product requirements (the checkout must feel instant) and capacity forecasts (lesson 5.2).

## Where performance work happens

- **Design**: choosing architectures, data models and caching with performance in mind (cheapest time to fix).
- **Development**: micro-benchmarks and profiling of critical code.
- **CI**: automated regression tests (lesson 5.1).
- **Pre-release**: load, stress and soak tests in production-like environments.
- **Production**: monitoring real latency (real-user monitoring, tracing), capacity planning, and sometimes carefully controlled tests in production.

## Common mistakes

- **Testing too late**, just before launch.
- **Unmeasurable requirements** ("fast", "scalable").
- **Testing in unrealistic environments** (tiny databases, no network latency).
- **Looking only at averages.**
- **Treating performance as a one-off project** rather than continuous work.

## Try it

Turn "the website should handle Black Friday" into testable performance requirements for an online shop.

Possible answer: at 3× last year's Black Friday peak (say 900 orders per minute and 6,000 page views per second, with the measured mix of browse, search, cart and checkout), 95th-percentile page latency under 800 ms and checkout API under 500 ms, error rate under 0.5%, sustained for 2 hours, with CPU below 70% on the planned capacity; a spike test from normal to peak within 5 minutes; and a 12-hour soak test at normal peak without memory growth or latency drift.

## Summary

- Performance testing covers load, stress, spike, soak and scalability tests and benchmarks, producing distributions rather than pass/fail results.
- Requirements must name metrics and percentiles, load, mix, error budgets, resources and duration, typically derived from SLOs and forecasts.
- Performance work spans design, development, CI, pre-release testing and production monitoring.

## Key terms

- **Load test:** Testing behaviour at expected load.
- **Stress test:** Testing beyond capacity to find breaking points.
- **Soak test:** Long-duration testing for degradation.
- **SLO:** Service level objective, a target for a service metric.
- **Throughput:** Work completed per unit of time.
- **Headroom:** Spare capacity above expected load.
