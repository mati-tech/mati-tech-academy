---
title: Queueing and Little's law
module: 1
position: 3
minutes: 35
objectives:
  - Apply Little's law
  - Explain how utilisation drives waiting time
  - Predict saturation
skills: [performance-diagnosis, performance-testing]
sources:
  - title: "Little (1961): A proof for the queuing formula L = λW"
    url: https://pubsonline.informs.org/doi/10.1287/opre.9.3.383
  - title: "Mor Harchol-Balter: Performance Modeling and Design of Computer Systems"
    url: https://www.cs.cmu.edu/~harchol/PerformanceModeling/book.html
  - title: "Neil Gunther: Guerrilla Capacity Planning (universal scalability law)"
    url: https://www.perfdynamics.com/Manifesto/USLscalability.html
---

## Why this matters

Every system is a set of queues: requests waiting for a CPU, a database connection, a lock, a disk, a network link. Queueing theory explains the most important (and surprising) fact in performance engineering: as a resource gets busier, waiting time doesn't grow gently, it explodes. A server at 50% utilisation feels fine; at 90% the same server can make requests wait ten times longer. A few simple laws let you sanity-check test results, size systems and predict where they'll break.

## Little's law

For any stable system, on average:

**L = λ × W**: items in the system = arrival rate × time each spends in it.

Examples: a service handling 200 requests/s with 250 ms average latency has 200 × 0.25 = 50 requests in flight, so it needs at least 50 concurrent workers or connections. If a database pool has 20 connections and queries take 40 ms, it can serve at most 20 / 0.04 = 500 queries/s. It also checks load tests: a closed-loop test with 100 virtual users, 1 s think time and 0.25 s response time can generate at most 100 / 1.25 = 80 requests/s, however fast the server is.

## Utilisation and waiting

**Utilisation** U = arrival rate × service time per server (the fraction of time busy). For the simplest model (M/M/1: random arrivals, random service times, one server), average time in the system is:

`W = S / (1 − U)`

At U = 50%, W = 2S; at 90%, W = 10S; at 99%, W = 100S. A simulation confirms the formula and shows the tail:

```python
import numpy as np
rng = np.random.default_rng(0)
S = 0.010                                            # average service time: 10 ms
print(f"{'utilisation':>11} {'formula mean':>13} {'simulated mean':>15} {'simulated p99':>14}")
for U in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95):
    lam = U / S; n = 200_000
    arrivals = np.cumsum(rng.exponential(1 / lam, n)); service = rng.exponential(S, n)
    done = np.empty(n); free = 0.0
    for i in range(n):                                # single FIFO server
        start = arrivals[i] if arrivals[i] > free else free
        free = start + service[i]; done[i] = free
    w = (done - arrivals)[n // 10:]                   # skip warm-up
    print(f"{U:11.0%} {S / (1 - U) * 1e3:10.1f} ms {w.mean() * 1e3:12.1f} ms {np.percentile(w, 99) * 1e3:11.1f} ms")
```

```text
utilisation  formula mean  simulated mean  simulated p99
        30%       14.3 ms         14.4 ms        67.0 ms
        50%       20.0 ms         20.0 ms        91.0 ms
        70%       33.3 ms         33.8 ms       158.3 ms
        80%       50.0 ms         49.6 ms       229.5 ms
        90%      100.0 ms        103.8 ms       465.1 ms
        95%      200.0 ms        205.3 ms      1162.5 ms
```

Real systems differ in detail (several servers, less random service times), but the shape is universal: latency curves upward as utilisation approaches 100%, and the tail grows fastest. That's why capacity plans keep critical resources well below saturation (often 60–75%) and why "the server is only at 85% CPU" can be the cause of bad latency.

## Several servers and scalability

With c servers sharing one queue (M/M/c: a thread pool, a checkout line), waiting is much lower than c separate queues at the same utilisation, which is why shared queues and load balancers that pick the least-busy server work well. But adding servers doesn't always add capacity linearly: shared resources (a database, a lock) and coordination costs flatten and even reverse the curve. Gunther's **universal scalability law** models this with contention (σ) and coherency (κ) terms: `C(N) = N / (1 + σ(N − 1) + κN(N − 1))`.

## Using these laws

- **Sanity-check test results**: does measured concurrency match throughput × latency?
- **Find the bottleneck**: the resource with the highest utilisation limits throughput; maximum throughput ≈ 1 / (service demand at the bottleneck).
- **Predict the knee**: latency rises sharply as the bottleneck nears saturation (lesson 2.3).
- **Size pools and capacity**: from target throughput and latency (lesson 4.2, 5.2).

## Common mistakes

- **Running resources near 100%** and expecting stable latency.
- **Ignoring queues** you can't see (connection pools, thread pools, kernel backlogs).
- **Assuming linear scaling** when adding servers.
- **Closed-loop tests** that can't reach target throughput (Little's law limits them).
- **Using averages** where variability drives queueing.

## Try it

An API handles 400 requests/s; each request uses 2 ms of CPU on one of 4 cores and waits 30 ms for the database. What's the CPU utilisation, how many requests are in flight, and what happens if traffic doubles?

Possible answer: CPU demand = 400 × 0.002 = 0.8 core-seconds per second over 4 cores = 20% utilisation. Latency ≈ 32 ms, so in flight ≈ 400 × 0.032 ≈ 13 requests (Little's law). At 800 requests/s, CPU is 40% (fine), and in-flight requests rise to about 26, so the bottleneck is likely database connections or the database itself: check that the pool allows at least ~26 concurrent queries and that the database's own utilisation stays reasonable.

## Summary

- Little's law (L = λW) links concurrency, throughput and latency for any stable system.
- Waiting time grows as 1/(1 − U): latency and especially tail latency explode near saturation.
- Shared queues help, but scaling is limited by contention and coherency; use these laws to check tests, find bottlenecks and size capacity.

## Key terms

- **Little's law:** L = λW.
- **Utilisation:** Fraction of time a resource is busy.
- **Service time / demand:** Time a request needs from a resource.
- **M/M/1, M/M/c:** Standard queueing models with one or c servers.
- **Bottleneck:** The resource limiting throughput.
- **Universal scalability law:** A model of capacity with contention and coherency costs.
