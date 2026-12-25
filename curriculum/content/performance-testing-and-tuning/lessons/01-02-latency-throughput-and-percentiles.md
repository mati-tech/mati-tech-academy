---
title: Latency, throughput and percentiles
module: 1
position: 2
minutes: 35
objectives:
  - Measure latency distributions
  - Explain why averages mislead
  - Avoid coordinated omission
skills: [performance-testing]
sources:
  - title: "Gil Tene: How NOT to measure latency (talk)"
    url: https://www.infoq.com/presentations/latency-response-time/
  - title: "Dean and Barroso (2013): The tail at scale"
    url: https://cacm.acm.org/research/the-tail-at-scale/
  - title: "HdrHistogram"
    url: https://hdrhistogram.github.io/HdrHistogram/
---

## Why this matters

"Average response time 120 ms" sounds great, until you learn that one request in fifty takes four seconds. Users experience individual requests, not averages, and heavy users make many requests per page or session, so they hit the slow tail often. Google's "The tail at scale" showed that when one user request fans out to 100 servers, the slowest server sets the response time, so rare slowness becomes common. Measuring latency as a **distribution** with **percentiles** is the foundation of everything else in this course.

## Definitions

- **Latency (response time)**: time from sending a request to receiving the full response. Be clear whether it includes queueing, network and client time.
- **Throughput**: completed operations per second.
- **Percentile**: p95 = the value below which 95% of observations fall. p50 is the median; p99 and p99.9 describe the **tail**.
- **Errors** count too: a fast error isn't success; track latency of successful and failed requests separately.

## Why averages lie

```python
import numpy as np
rng = np.random.default_rng(1)
fast = rng.lognormal(mean=np.log(80), sigma=0.35, size=9800)          # most requests: ~80 ms
slow = rng.lognormal(mean=np.log(2500), sigma=0.4, size=200)          # 2% hit a slow path (cache miss, lock, GC)
lat = np.concatenate([fast, slow])
print(f"mean {lat.mean():7.0f} ms")
for p in (50, 90, 95, 99, 99.9):
    print(f"p{p:<5} {np.percentile(lat, p):7.0f} ms")
print(f"max   {lat.max():7.0f} ms")

# a page that makes 20 requests: chance that at least one is in the slow 2%
print(f"\nchance a 20-request page hits the slow path: {1 - 0.98 ** 20:.0%}")
# averaging percentiles across servers is wrong: combine raw data (or histograms) instead
a = rng.lognormal(np.log(80), 0.3, 10000); b = rng.lognormal(np.log(600), 0.3, 50)   # a busy fast server and a quiet slow one
print(f"average of two servers' p99: {(np.percentile(a, 99) + np.percentile(b, 99)) / 2:.0f} ms; "
      f"true p99 of all requests: {np.percentile(np.concatenate([a, b]), 99):.0f} ms")
```

```text
mean     138 ms
p50         80 ms
p90        129 ms
p95        153 ms
p99       2485 ms
p99.9     5093 ms
max      7137 ms

chance a 20-request page hits the slow path: 33%
average of two servers' p99: 639 ms; true p99 of all requests: 172 ms
```

The mean sits far above the median yet far below the tail, describing nobody's experience. With 20 requests per page, most page views include at least one slow request. And percentiles can't be averaged: combine raw samples or mergeable histograms (HdrHistogram, t-digest, Prometheus histograms) instead.

## Coordinated omission

Many load tools send a request, wait for the response, then send the next. When the system stalls for 5 seconds, the tool simply stops sending, so it records **one** slow request instead of the hundreds that real users (who keep arriving) would have experienced. The measured percentiles look much better than reality. Gil Tene named this **coordinated omission**.

```python
import numpy as np
interval = 0.01                                  # intended: one request every 10 ms (100 req/s)
service = np.full(6000, 0.002); service[3000] = 5.0          # 2 ms normally, one 5-second stall
# closed-loop tester: waits for each response, so it sends nothing during the stall
closed = service
# open-loop truth: requests keep arriving every 10 ms; each waits until the server is free
t_free, open_lat = 0.0, []
for i, s in enumerate(service):
    arrive = i * interval; start = max(arrive, t_free); t_free = start + s
    open_lat.append(t_free - arrive)
open_lat = np.array(open_lat)
for name, l in [("closed-loop measurement", closed), ("what arriving users saw", open_lat)]:
    print(f"{name:25} p50 {np.percentile(l, 50) * 1e3:6.1f} ms  p99 {np.percentile(l, 99) * 1e3:7.1f} ms  "
          f"requests over 1 s: {(l > 1).sum()}")
```

```text
closed-loop measurement   p50    2.0 ms  p99     2.0 ms  requests over 1 s: 1
what arriving users saw   p50    2.0 ms  p99  4520.1 ms  requests over 1 s: 501
```

The closed-loop tester reports a tiny p99 and one slow request; in reality hundreds of users waited for seconds. Fixes: use **open-model** load generators that send at a fixed rate regardless of responses (k6 `constant-arrival-rate`, Gatling open injection, wrk2), or correct for omitted requests (HdrHistogram can).

## Measuring well

- Record every request's latency (or a high-resolution histogram), not pre-averaged values.
- Report p50, p95, p99 (and p99.9 for high-volume services), throughput and error rate together, over defined time windows.
- Measure at the client side for user experience and at the server for diagnosis; compare them (the difference is network and queueing).

## Common mistakes

- **Reporting only averages.**
- **Averaging percentiles** across servers or time windows.
- **Closed-loop tests** that hide stalls.
- **Excluding errors and timeouts** from latency data.
- **Too few samples** to estimate p99 reliably (you need many more than 100).

## Try it

A service's p99 is 900 ms at the server, but users complain of 3-second waits. Give three possible explanations.

Possible answer: (1) time not measured by the server: client-side queueing, DNS, TLS handshakes, network, slow mobile connections; (2) pages fan out to many requests, so users hit p99 often, and the slowest of many requests sets page time; (3) the server measurement excludes requests that timed out or queued before reaching the measured code (load balancer queues, connection limits), or suffers from averaging across instances; plus retries after failures adding up.

## Summary

- Latency is a distribution: report percentiles (p50, p95, p99, p99.9) with throughput and errors; averages mislead and percentiles can't be averaged.
- Fan-out and many requests per page make tail latency common for users.
- Avoid coordinated omission by using open-model load generators or correcting measurements.

## Key terms

- **Latency:** Time to complete a request.
- **Percentile:** The value below which a given percentage of observations fall.
- **Tail latency:** High percentiles (p99 and above).
- **Fan-out:** One request spawning many sub-requests.
- **Coordinated omission:** Measurement bias when a tester stops sending during stalls.
- **Open / closed model:** Arrivals independent of / dependent on responses.
