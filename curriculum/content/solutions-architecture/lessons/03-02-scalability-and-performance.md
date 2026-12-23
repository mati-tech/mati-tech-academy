---
title: Scalability and performance
module: 3
position: 2
minutes: 40
objectives:
  - Estimate load and capacity
  - Use caching, partitioning and asynchronous processing
  - Set latency budgets
skills: [solution-quality-tradeoffs]
sources:
  - title: "Google SRE book: Handling overload"
    url: https://sre.google/sre-book/handling-overload/
  - title: "Wikipedia: Little's law"
    url: https://en.wikipedia.org/wiki/Little%27s_law
  - title: "AWS Well-Architected: Performance efficiency pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/performance-efficiency-pillar/welcome.html
---

## Why this matters

Launch day traffic, a television advert, Black Friday, a tax deadline: solutions fail when load exceeds what was planned, usually at the worst moment. The opposite mistake, building for a million users when you'll have ten thousand, wastes money and adds complexity. **Back-of-the-envelope estimation** gives a realistic picture of the load; standard techniques handle it.

## Estimating load

Start from business numbers and convert to technical ones:

```python
# A ticket sales platform for a concert venue chain
users_per_day = 200_000
pages_per_visit = 12
api_calls_per_page = 4
busy_hours = 10                       # most traffic in 10 hours
peak_factor = 3                       # peak hour vs average busy hour
on_sale_spike = 20                    # popular concert going on sale: 20x normal peak for ~15 minutes

avg_rps = users_per_day * pages_per_visit * api_calls_per_page / (busy_hours * 3600)
peak_rps = avg_rps * peak_factor
spike_rps = peak_rps * on_sale_spike
print(f"average {avg_rps:,.0f} req/s, daily peak {peak_rps:,.0f} req/s, on-sale spike {spike_rps:,.0f} req/s")

# Little's law: concurrent requests in the system = arrival rate x time in system
latency_s = 0.150
for label, rps in [("daily peak", peak_rps), ("on-sale spike", spike_rps)]:
    concurrency = rps * latency_s
    per_instance = 40                                   # concurrent requests one app instance handles well
    print(f"{label:13}: ~{concurrency:5.0f} requests in flight -> about {max(2, -(-concurrency // per_instance)):.0f} app instances (+ headroom)")

# Database: reads vs writes, and what a cache does
read_share, cache_hit = 0.9, 0.8
db_reads = spike_rps * read_share * (1 - cache_hit)
db_writes = spike_rps * (1 - read_share)
print(f"during the spike the database sees ~{db_reads:,.0f} reads/s and ~{db_writes:,.0f} writes/s with an 80% cache hit rate")
```

```text
average 267 req/s, daily peak 800 req/s, on-sale spike 16,000 req/s
daily peak   : ~  120 requests in flight -> about 3 app instances (+ headroom)
on-sale spike: ~ 2400 requests in flight -> about 60 app instances (+ headroom)
during the spike the database sees ~2,880 reads/s and ~1,600 writes/s with an 80% cache hit rate
```

The daily load is modest; the on-sale spike is the design driver (lesson 1.2's architecturally significant requirement). Thousands of writes per second for ticket reservations on a single row of popular seats also reveal a **contention** problem that more servers won't fix.

## Techniques

- **Scale out stateless application servers** behind a load balancer, with autoscaling (load balancing is covered in Network Services and Troubleshooting, lesson 4.3).
- **Caching**: CDN for static content and cacheable pages; application caches (Redis) for hot data; set TTLs and invalidation rules deliberately.
- **Asynchronous processing**: accept the request quickly, do slow work (emails, PDFs, image processing) in background workers through queues.
- **Database scaling**: indexes and query tuning first; read replicas for reads; partitioning/sharding by a key (customer, region) when one primary isn't enough; avoid hot rows.
- **Load shedding and queues for spikes**: a **virtual waiting room** admits users at a rate the system can handle (common for ticket sales); rate limits per client.
- **Efficient design**: fewer, larger calls instead of chatty ones; pagination; compression.

## Latency budgets

If the user should see a page in 800 ms, allocate the budget along the path and design each part to fit:

| Component | Budget |
|---|---|
| Network to user (TLS, CDN) | 150 ms |
| API gateway and auth | 30 ms |
| Application logic | 120 ms |
| Database queries (2–3) | 150 ms |
| Calls to other services (in parallel) | 200 ms |
| Rendering / margin | 150 ms |

Measure percentiles (p95, p99), not averages; slow tails grow with every sequential call.

## Common mistakes

- **No estimate at all**, or one based on averages instead of peaks.
- **Scaling app servers** when the database or a hot row is the bottleneck.
- **Caching without invalidation rules**, serving stale prices.
- **Synchronous chains** of many services in the request path.
- **Never load testing** before launch (use tools like k6, Gatling, JMeter, Locust at the expected peak and beyond).

## Try it

How would you handle the on-sale spike for a very popular concert (100,000 people trying to buy 10,000 tickets in the first minutes)?

Possible answer: put a virtual waiting room in front that admits users at a controlled rate and shows their position; serve the event page from the CDN; keep seat availability in a fast in-memory store with atomic reservations (short hold times, released if not paid), avoiding database hot rows; process payments asynchronously after reservation with idempotency keys; scale stateless app servers in advance (pre-warm rather than rely on reactive autoscaling); rate-limit per user and use bot protection; load test the full flow at 2× expected peak beforehand.

## Summary

- Estimate load from business numbers: average, daily peak and spikes; Little's law converts rate and latency into concurrency.
- Scale with stateless servers, caching, asynchronous processing, database tuning, replicas and partitioning, and protect against spikes with waiting rooms, rate limits and load shedding.
- Set latency budgets along the request path, measure percentiles, and load test before launch.

## Key terms

- **Requests per second (RPS):** A measure of load.
- **Little's law:** Items in a system = arrival rate × time in system.
- **Horizontal scaling:** Adding more instances.
- **Cache hit rate:** Share of requests served from cache.
- **Sharding:** Splitting data across databases by key.
- **Latency budget:** The allowed delay for each part of a request path.
