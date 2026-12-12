---
title: Capacity planning and performance
module: 5
position: 3
minutes: 30
objectives:
  - Forecast resource needs from trends and planned events
  - Find a service's limits with load tests
  - Identify bottlenecks with the USE method and profiling
  - Explain how utilisation affects queueing and latency
skills: [metrics-monitoring]
sources:
  - title: "Google SRE book: Software Engineering in SRE (capacity planning)"
    url: https://sre.google/sre-book/software-engineering-in-sre/
  - title: "Grafana k6 documentation"
    url: https://grafana.com/docs/k6/latest/
  - title: "Brendan Gregg: Systems Performance"
    url: https://www.brendangregg.com/systems-performance-2nd-edition-book.html
---

## Why this matters

Exam results day, a Ramadan sale, a government payment going out to millions on the same morning: traffic that's 10 or 50 times normal is predictable. Capacity planning makes sure the system survives it, and load testing proves it before the real day, instead of discovering limits in production.

## Forecasting from trends

Monitoring data gives you history. A simple linear trend on daily peak traffic is often enough for months ahead:

```python
import numpy as np

days = np.arange(90)                                   # last 90 days
rng = np.random.default_rng(7)
peak_rps = 400 + 2.5 * days + rng.normal(0, 25, days.size)      # growing about 2.5 req/s per day

slope, intercept = np.polyfit(days, peak_rps, 1)
capacity_rps = 900                                     # measured limit from load tests (see below)
headroom = 0.7                                         # plan to stay below 70% of capacity

for ahead in (30, 90, 180):
    forecast = intercept + slope * (days[-1] + ahead)
    print(f"in {ahead:3d} days: peak ≈ {forecast:5.0f} req/s ({forecast / capacity_rps:.0%} of capacity)")

limit_day = (capacity_rps * headroom - intercept) / slope
print(f"growth: {slope:.1f} req/s per day; 70% of capacity reached around day {limit_day:.0f} "
      f"({limit_day - days[-1]:.0f} days from now)")
```

```text
in  30 days: peak ≈   705 req/s (78% of capacity)
in  90 days: peak ≈   864 req/s (96% of capacity)
in 180 days: peak ≈  1103 req/s (123% of capacity)
growth: 2.7 req/s per day; 70% of capacity reached around day 91 (2 days from now)
```

This service is about to cross its 70% headroom line and will run out of capacity within a few months: time to add capacity or improve performance now, not on the day it fails.

Then add **known events** (a marketing campaign expected to triple traffic), seasonality (weekly and yearly patterns), and dependencies (database storage growth, licence limits). In PromQL, `predict_linear()` gives the same kind of forecast for alerts.

## Why headroom matters: utilisation and queueing

Latency doesn't grow linearly with load. In a simple queueing model, the average time in the system is service time / (1 − utilisation):

| Utilisation | Average time (service time = 50 ms) |
| --- | --- |
| 50% | 100 ms |
| 70% | 167 ms |
| 90% | 500 ms |
| 95% | 1,000 ms |

Near 100%, small increases in traffic cause huge latency increases. That's why targets like "stay below 70% at peak" are common, and why autoscaling should react before saturation.

## Load testing

Find out what the system can actually handle:

```javascript
// load-test.js (Grafana k6)
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  stages: [
    { duration: "2m", target: 100 },   // ramp up to 100 virtual users
    { duration: "5m", target: 100 },   // hold
    { duration: "2m", target: 400 },   // push towards the expected peak
    { duration: "5m", target: 400 },
    { duration: "2m", target: 0 },
  ],
  thresholds: {
    http_req_failed: ["rate<0.01"],          // less than 1% errors
    http_req_duration: ["p(95)<500"],        // p95 under 500 ms
  },
};

export default function () {
  const res = http.get("https://staging.shop.example.com/api/products?page=1");
  check(res, { "status is 200": (r) => r.status === 200 });
  sleep(1);
}
```

`k6 run load-test.js` reports latency percentiles, error rate and throughput. Types of test: **load** (expected peak), **stress** (beyond peak until it breaks: where and how?), **soak** (hours at normal load: memory leaks, connection exhaustion), **spike** (sudden jumps: does autoscaling keep up?).

Rules: test a **production-like** environment (data size matters), realistic user behaviour (mix of pages, think time), watch the **dashboards** during the test, and never load-test someone else's service (payment providers, third-party APIs) without permission; use their sandboxes or mocks.

## Finding the bottleneck

When latency rises under load, use USE on every resource in the path: CPU, memory, disk, network, **and** software limits such as database connections, thread pools, file descriptors, rate limits of dependencies. Traces show which span grows; **profilers** (py-spy, async-profiler, pprof, continuous profiling with Pyroscope) show which code uses the CPU. Fix the narrowest point, then test again: the bottleneck moves.

## Common mistakes

- **Planning on averages** instead of peaks.
- **Load testing a tiny staging database**, so results mean nothing for production.
- **Running at 90%+ utilisation** "to save money", with terrible latency at the smallest spike.
- **Load testing production by surprise**, triggering incidents and alerts.

## Try it

1. A service handles 1,000 req/s at its limit. Peak today is 520 req/s, growing 4 req/s per day. With a 70% target, how many days until you must add capacity?
2. During a soak test, memory slowly rises over six hours until Pods are OOM-killed. What does this suggest?

Possible answers: 1. 70% of 1,000 = 700 req/s; (700 − 520) / 4 = 45 days, so plan capacity (or performance work) well before then. 2. A memory leak (or unbounded cache/queue growth): profile memory, look for objects that are never freed or caches without limits, fix, and repeat the soak test.

## Summary

- Forecast from monitoring trends plus known events and seasonality; keep headroom.
- Latency grows sharply near full utilisation, so plan to stay well below it at peak.
- Load, stress, soak and spike tests (k6 and similar) on production-like environments find real limits.
- Find bottlenecks with USE, traces and profiling; fix and retest.

## Key terms

- **Capacity planning:** Ensuring enough resources for future demand.
- **Headroom:** Spare capacity kept for spikes and failures.
- **Load / stress / soak / spike test:** Tests at expected, excessive, sustained and sudden load.
- **Bottleneck:** The resource that limits throughput.
- **Profiling:** Measuring where a program spends time or memory.
