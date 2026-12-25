---
title: Concurrency and connection pools
module: 4
position: 2
minutes: 35
objectives:
  - Size thread and connection pools
  - Use asynchronous I/O
  - Apply backpressure and timeouts
skills: [performance-tuning-capacity]
sources:
  - title: "HikariCP wiki: About pool sizing"
    url: https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing
  - title: "Python documentation: asyncio"
    url: https://docs.python.org/3/library/asyncio.html
  - title: "AWS Builders' Library: Timeouts, retries and backoff with jitter"
    url: https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
---

## Why this matters

Services spend most of their time waiting: for databases, caches, other services, disks. How many requests they can handle at once (their **concurrency**) and how they behave when demand exceeds that limit determine both throughput and stability. Pools that are too small leave capacity unused; pools that are too large overload downstream systems and make latency worse; missing timeouts let one slow dependency take down everything.

## Sizing pools with Little's law

Required concurrency = throughput × time each request holds the resource (lesson 1.3). If a service must handle 300 requests/s and each holds a database connection for 15 ms, it needs about 300 × 0.015 = 4.5 connections on average, so a pool of 8–10 allows for variability. Larger pools don't make the database faster: the database itself has limited CPUs and disks, and too many concurrent queries cause contention. HikariCP's guidance for database pools starts from roughly `cores × 2 + effective spindles` on the database server, shared across all clients. Remember the multiplication: 40 app instances × 50 connections = 2,000 connections, which most databases handle poorly (use a pooler like PgBouncer).

## Waiting efficiently: threads versus async

Thread-per-request designs need a thread (and memory) for each waiting request. **Asynchronous I/O** (event loops: Node.js, Python `asyncio`, Go goroutines, Java virtual threads, Rust tokio) lets one thread manage thousands of waiting operations cheaply:

```python
import asyncio, time, threading
from concurrent.futures import ThreadPoolExecutor

N, WAIT = 2000, 0.05                                   # 2,000 requests, each waiting 50 ms on a dependency

async def call_dependency(sem):
    async with sem:
        await asyncio.sleep(WAIT)                      # non-blocking wait

async def run_async(limit):
    sem = asyncio.Semaphore(limit)
    t0 = time.perf_counter(); await asyncio.gather(*(call_dependency(sem) for _ in range(N)))
    return time.perf_counter() - t0

def run_threads(pool_size):
    t0 = time.perf_counter()
    with ThreadPoolExecutor(pool_size) as ex: list(ex.map(lambda _: time.sleep(WAIT), range(N)))
    return time.perf_counter() - t0

for size in (10, 50, 200):
    t = run_threads(size)
    print(f"thread pool of {size:4}: {t:5.2f} s  -> {N / t:6.0f} req/s (Little's law max {size / WAIT:6.0f})")
for limit in (200, 2000):
    t = asyncio.run(run_async(limit))
    print(f"asyncio, limit {limit:4}:  {t:5.2f} s  -> {N / t:6.0f} req/s, on {threading.active_count()} thread(s)")
```

```text
thread pool of   10: 10.05 s  ->    199 req/s (Little's law max    200)
thread pool of   50:  2.01 s  ->    994 req/s (Little's law max   1000)
thread pool of  200:  0.53 s  ->   3804 req/s (Little's law max   4000)
asyncio, limit  200:   0.52 s  ->   3847 req/s, on 1 thread(s)
asyncio, limit 2000:   0.06 s  ->  34000 req/s, on 1 thread(s)
```

Throughput tracks concurrency / wait time, exactly as Little's law says, whether the concurrency comes from threads or async tasks. Async achieves high concurrency on one thread with little memory, but it only helps when the work is waiting; CPU-bound work still needs cores. And the dependency must cope with the extra concurrency: a semaphore (limit) protects it.

## Backpressure, timeouts and retries

- **Timeouts** on every external call, shorter than the caller's own deadline (propagate deadlines through the call chain).
- **Bounded queues** and **load shedding**: when full, reject quickly (HTTP 429/503) rather than queueing without limit, which only converts overload into high latency for everyone (lesson 2.3).
- **Retries** only for safe, idempotent operations, with **exponential backoff and jitter** and a retry budget, or retries multiply load during an outage.
- **Circuit breakers** stop calling a failing dependency for a while, giving it time to recover.
- **Bulkheads**: separate pools per dependency so one slow dependency can't consume all threads.

## Common mistakes

- **Huge pools** that overload databases.
- **No timeouts**, so threads pile up behind a slow dependency.
- **Unbounded queues** hiding overload until memory runs out.
- **Retry storms** without backoff and budgets.
- **Blocking calls inside async code**, freezing the event loop.

## Try it

A service has 20 instances, each with a database pool of 100. During a slow database period, latency explodes and the database shows 2,000 active connections. What would you change?

Possible answer: the pools allow 2,000 concurrent queries, far beyond what the database can process efficiently, so contention makes every query slower. Reduce per-instance pools (size from Little's law plus margin, for example 10–15), add PgBouncer in transaction mode, set query and connection-acquire timeouts, shed load at the service when the pool wait exceeds a threshold, and add a circuit breaker; then load test to confirm throughput holds with lower latency.

## Summary

- Size pools from throughput × holding time (Little's law) plus margin, remembering totals across instances and downstream limits.
- Async I/O gives high concurrency cheaply for waiting work; CPU-bound work still needs cores; limit concurrency to protect dependencies.
- Use timeouts, bounded queues, load shedding, careful retries with backoff and jitter, circuit breakers and bulkheads.

## Key terms

- **Concurrency:** Number of requests in progress at once.
- **Connection pool:** Reusable connections to a resource.
- **Asynchronous I/O:** Non-blocking operations managed by an event loop.
- **Backpressure:** Signalling or rejecting when a system can't accept more work.
- **Circuit breaker:** Stopping calls to a failing dependency.
- **Bulkhead:** Isolating resources so failures don't spread.
