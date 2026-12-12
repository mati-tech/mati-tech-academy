---
title: What to measure
module: 1
position: 3
minutes: 30
objectives:
  - Apply the four golden signals, the RED method and the USE method
  - Explain why percentiles describe latency better than averages
  - Measure from the user's point of view
skills: [metrics-monitoring]
sources:
  - title: "Google SRE book: The four golden signals"
    url: https://sre.google/sre-book/monitoring-distributed-systems/#xref_monitoring_golden-signals
  - title: "Brendan Gregg: The USE Method"
    url: https://www.brendangregg.com/usemethod.html
  - title: "Grafana Labs: The RED method"
    url: https://grafana.com/blog/2018/08/02/the-red-method-how-to-instrument-your-services/
---

## Why this matters

You can measure thousands of things. A short, proven list tells you whether users are happy and where to look when they aren't, without building a wall of graphs nobody understands.

## The four golden signals

From Google's SRE practice, for any user-facing service:

1. **Latency:** how long requests take (separate successful and failed requests: a fast error isn't good news).
2. **Traffic:** how much demand: requests per second, messages per second.
3. **Errors:** the rate of failed requests (HTTP 5xx, wrong content, timeouts).
4. **Saturation:** how full the service is: CPU, memory, queue length, connection pool usage; whatever runs out first.

## RED for services, USE for resources

- **RED** (for every service or endpoint): **R**ate, **E**rrors, **D**uration. Easy to standardise: every service gets the same RED dashboard.
- **USE** (for every resource: CPU, memory, disk, network, database connections): **U**tilisation (% busy), **S**aturation (work waiting: queue length, load average, swap), **E**rrors (disk errors, dropped packets).

RED tells you users are suffering; USE helps find which resource is the bottleneck.

## Averages hide pain: use percentiles

Imagine 1,000 requests: most take about 80 ms, but 5% hit a slow cache miss and take about 2 seconds.

```python
import numpy as np
rng = np.random.default_rng(42)
fast = rng.normal(0.080, 0.015, 950).clip(0.02)      # 95% of requests around 80 ms
slow = rng.normal(2.0, 0.3, 50).clip(0.5)            # 5% around 2 s
latency = np.concatenate([fast, slow])

print(f"average: {latency.mean()*1000:6.0f} ms")
for p in (50, 90, 95, 99):
    print(f"p{p}:     {np.percentile(latency, p)*1000:6.0f} ms")
print(f"max:     {latency.max()*1000:6.0f} ms")
```

```text
average:    177 ms
p50:         81 ms
p90:        104 ms
p95:        195 ms
p99:       2230 ms
max:       2673 ms
```

The average (about 180 ms) describes **nobody**: almost all users get about 80 ms, and 1 in 20 waits seconds. The median (p50) shows the typical experience; p95 and p99 show the slow tail. A user loading a page that makes 20 requests is very likely to hit at least one slow one, so tails matter.

Rules:

- Report **p50, p95, p99** (and max for debugging), not the average.
- **Don't average percentiles** across servers; compute them from combined histograms (lesson 2.1).
- Pair latency with **traffic**: a p99 from 10 requests is noise.

## Measure what users experience

- Measure as close to the user as practical: at the load balancer or edge (all requests, including those that fail before reaching your app), and from real browsers and phones (module 5).
- An "up" check on `/health` returning 200 doesn't mean users can log in or pay. Measure **key user journeys**: sign-in, search, checkout, file upload.
- For background systems (queues, batch jobs), the "user" is the next system: measure **freshness** (how old is the newest processed data?), **throughput** and **backlog**.

## Business metrics

Orders per minute, sign-ups, payments by provider: they often show problems technical metrics miss (a bug that makes the "Pay" button invisible returns no errors at all, but orders drop to zero).

## Common mistakes

- **Averages for latency.**
- **Only measuring health endpoints**, not real user journeys.
- **Counting errors without counting traffic**, so 10 errors means nothing (out of 20, or out of 20 million?).
- **Forgetting saturation**, so you only notice limits when you hit them.

## Try it

1. Write the RED metrics you'd show for an "upload document" endpoint.
2. A dashboard shows average latency of 200 ms, steady all week. Users complain about slowness every evening. What might be going on, and what should the dashboard show instead?

Possible answers: 1. Rate: uploads per second (by result); Errors: failed uploads per second or as a percentage (5xx, timeouts, rejected files); Duration: p50/p95/p99 upload time, ideally split by file size range. 2. The average hides a slow tail that grows in the evening peak (for example p99 rising to several seconds as a resource saturates). Show p50/p95/p99 latency together with traffic and saturation (CPU, DB connections, queue length) over time.

## Summary

- Golden signals: latency, traffic, errors, saturation. RED for services, USE for resources.
- Use percentiles (p50, p95, p99) for latency, never averages; compute them from histograms.
- Measure user journeys from the user's side, freshness for pipelines, and business metrics.

## Key terms

- **Golden signals:** Latency, traffic, errors and saturation.
- **RED method:** Rate, errors, duration for services.
- **USE method:** Utilisation, saturation, errors for resources.
- **Percentile (p95):** The value below which 95% of measurements fall.
- **Tail latency:** The slowest portion of requests (p99 and above).
- **Saturation:** How close a resource is to its limit, often seen as queuing.
