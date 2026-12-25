---
title: Designing a load test
module: 2
position: 1
minutes: 35
objectives:
  - Build a workload model from real traffic
  - Choose open or closed load models
  - Plan test environments and data
skills: [performance-testing]
sources:
  - title: "Grafana k6: Scenarios and executors"
    url: https://grafana.com/docs/k6/latest/using-k6/scenarios/
  - title: "Schroeder, Wierman and Harchol-Balter (2006): Open versus closed: a cautionary tale"
    url: https://www.usenix.org/conference/nsdi-06/open-versus-closed-cautionary-tale
  - title: "Gatling documentation: injection profiles"
    url: https://docs.gatling.io/reference/script/core/injection/
---

## Why this matters

A load test is only as good as its model of reality. Hammering one endpoint with identical requests usually tests the cache, not the system; testing with 1,000 rows when production has 50 million tests nothing; a closed-loop test with too few users can't reach the target rate. Good design (realistic mix, arrival pattern, data and environment) is what makes results believable enough to bet a launch on.

## The workload model

1. **Operations and mix**: which requests users make and in what proportions (browse 60%, search 25%, add to cart 10%, checkout 5%), from access logs, analytics or tracing.
2. **Rate and shape**: average and peak arrival rates, daily patterns, expected growth and event peaks.
3. **Sessions and think time**: real users pause between actions; sessions have flows (search → product → cart).
4. **Data**: realistic distributions (popular and rare products, long-tail search terms, varied user accounts) and production-like data volumes.
5. **Payload sizes and dependencies**: images, uploads, third-party calls (often stubbed, but with realistic latency).

Deriving a mix and peak rate from access-log data:

```python
import random, collections, datetime
random.seed(4)
# synthetic access log for one day: (timestamp, endpoint)
endpoints = ["GET /products", "GET /search", "GET /product/{id}", "POST /cart", "POST /checkout"]
weights = [30, 25, 32, 9, 4]
log = []
for minute in range(24 * 60):
    hour = minute / 60
    rate = 40 + 260 * max(0, 1 - abs(hour - 20) / 4) + 80 * max(0, 1 - abs(hour - 12.5) / 2)   # lunch and evening peaks, req/min
    for _ in range(int(random.gauss(rate, rate ** 0.5))):
        log.append((minute, random.choices(endpoints, weights)[0]))

mix = collections.Counter(e for _, e in log)
total = len(log)
print(f"requests in the day: {total:,}")
for e, n in mix.most_common():
    print(f"  {e:20} {n / total:5.1%}")
per_minute = collections.Counter(m for m, _ in log)
peak_min, peak = max(per_minute.items(), key=lambda kv: kv[1])
print(f"average {total / 1440 / 60:.1f} req/s; busiest minute {datetime.timedelta(minutes=peak_min)} at {peak / 60:.1f} req/s")
growth, headroom = 1.4, 1.5
print(f"test target: {peak / 60 * growth * headroom:.0f} req/s (peak x {growth} growth x {headroom} headroom)")
```

```text
requests in the day: 129,130
  GET /product/{id}    31.7%
  GET /products        30.1%
  GET /search          25.0%
  POST /cart            9.1%
  POST /checkout        4.0%
average 1.5 req/s; busiest minute 20:10:00 at 5.3 req/s
test target: 11 req/s (peak x 1.4 growth x 1.5 headroom)
```

Real logs give the same summary with a few lines of SQL or log queries. Note how different the peak is from the average: testing at the average would be meaningless.

## Open and closed models

- **Closed model**: a fixed number of virtual users, each doing request → wait for response → think → next. Throughput depends on response time (Little's law: users / (response + think time)). Suits systems with a fixed user population (internal apps, call-centre tools).
- **Open model**: requests arrive at a set rate regardless of how the system responds, like internet traffic from many independent users. Reveals queueing and avoids coordinated omission (lesson 1.2).

Most public web services should be tested with an open model (k6 `constant-arrival-rate` / `ramping-arrival-rate`, Gatling open injection, wrk2, Locust with a custom arrival shape).

## Test profiles

- **Load**: ramp up over minutes to target, hold 30–60 minutes.
- **Stress**: steps of increasing rate until errors or latency targets are breached.
- **Spike**: sudden jump (×5–×10) for minutes, then back.
- **Soak**: target or normal peak for many hours.
- Always include a **warm-up** (caches, JIT, connection pools) and exclude it from results.

## Environment and data

- As production-like as possible: same instance types, configuration, versions, network topology, data volume; or a scaled environment with careful extrapolation (risky for non-linear behaviour).
- Isolate: no other heavy jobs; know what else shares the infrastructure.
- Stub third parties you must not load (payment providers) with realistic latency.
- Test data: enough distinct users and items to avoid unrealistic cache hit rates; reset between runs.
- Don't load production without explicit approval, safeguards and monitoring.

## Common mistakes

- **One endpoint, one request** repeated forever.
- **Too few virtual users** in closed models to reach target rates.
- **Testing at average rather than peak** load.
- **Tiny test databases** and warm caches.
- **Forgetting warm-up** and including it in results.

## Try it

You must test an internal HR system used by 3,000 employees, mostly on the last two days of the month for timesheets. Open or closed model, and what profile?

Possible answer: a closed model fits a known user population: virtual users ≈ peak concurrent employees (estimate from logs, for example 600 at the end-of-month peak) with realistic think times and flows (log in → open timesheet → edit → submit). Profile: ramp to the end-of-month concurrency, hold for an hour, plus a stress test to find how many concurrent users it can take, with production-sized employee and timesheet data.

## Summary

- Model operations and mix, rate and shape, sessions and think time, data and payloads from real traffic; test at peak with growth and headroom.
- Use open models for internet-facing services and closed models for fixed user populations.
- Plan load, stress, spike and soak profiles with warm-up, in production-like environments with realistic data.

## Key terms

- **Workload model:** A description of the traffic a test reproduces.
- **Operation mix:** Proportions of request types.
- **Think time:** User pauses between actions.
- **Virtual user:** A simulated user in a load test.
- **Arrival rate:** Requests started per second.
- **Warm-up:** An initial period excluded from results.
