---
title: Running load tests
module: 2
position: 2
minutes: 40
objectives:
  - Generate load against a service
  - Monitor the system under test
  - Avoid common load-generator pitfalls
skills: [performance-testing]
sources:
  - title: "Grafana k6 documentation"
    url: https://grafana.com/docs/k6/latest/
  - title: "Locust documentation"
    url: https://docs.locust.io/
  - title: "Apache JMeter user manual"
    url: https://jmeter.apache.org/usermanual/
---

## Why this matters

Running a load test looks simple: point a tool at a URL and press start. In practice, many tests measure the load generator rather than the system: the generating machine runs out of CPU or connections, the test hits a cache, or nobody watches the servers so the cause of a slowdown is never found. Running tests well means generating load correctly, watching both sides, and keeping enough data to explain what happened.

## Tools

| Tool | Scripting | Notes |
|---|---|---|
| **k6** | JavaScript | Open and closed executors, thresholds, good CI integration |
| **Locust** | Python | Easy user behaviour modelling, distributed workers |
| **JMeter** | GUI and XML | Many protocols, large ecosystem |
| **Gatling** | Scala, Java, Kotlin | Efficient, open injection models, detailed reports |
| **wrk / wrk2** | Lua | Very fast HTTP benchmarking; wrk2 uses constant rate |
| **Vegeta, hey, ab** | CLI | Quick constant-rate or simple tests |

A k6 script with an open model and pass/fail thresholds:

```text
import http from 'k6/http';
import { check } from 'k6';
export const options = {
  scenarios: {
    shop: { executor: 'ramping-arrival-rate', startRate: 50, timeUnit: '1s',
            preAllocatedVUs: 200, maxVUs: 1000,
            stages: [{ target: 300, duration: '5m' }, { target: 300, duration: '30m' }] },
  },
  thresholds: { http_req_duration: ['p(95)<300', 'p(99)<800'], http_req_failed: ['rate<0.001'] },
};
export default function () {
  const res = http.get(`https://staging.shop.example/search?q=${randomTerm()}`);
  check(res, { 'status is 200': (r) => r.status === 200 });
}
```

## A small experiment

To see the mechanics, we run a tiny HTTP service locally (four worker slots, about 20 ms of work per request, so a capacity near 200 requests/s) and drive it with an open-model generator written in Python, monitoring the server's busy workers:

```python
import threading, time, random, urllib.request, statistics
import concurrent.futures as cf
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

SLOTS = 4; slots = threading.BoundedSemaphore(SLOTS); busy = [0]; lock = threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        with slots:
            with lock: busy[0] += 1
            time.sleep(random.uniform(0.015, 0.025))            # simulated work: 15-25 ms
            with lock: busy[0] -= 1
        self.send_response(200); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *a): pass
ThreadingHTTPServer.daemon_threads = True
ThreadingHTTPServer.request_queue_size = 1024
server = ThreadingHTTPServer(("127.0.0.1", 8099), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()

def request():
    t0 = time.perf_counter()
    urllib.request.urlopen("http://127.0.0.1:8099/", timeout=10).read()
    return time.perf_counter() - t0

def open_model(rate, seconds):
    samples = []; stop = threading.Event()
    def monitor():
        while not stop.is_set(): samples.append(busy[0]); time.sleep(0.01)
    threading.Thread(target=monitor, daemon=True).start()
    with cf.ThreadPoolExecutor(max_workers=400) as ex:
        start = time.perf_counter(); futs = []
        for i in range(int(rate * seconds)):
            delay = start + i / rate - time.perf_counter()     # send on schedule, never wait for responses
            if delay > 0: time.sleep(delay)
            futs.append(ex.submit(request))
        lat = sorted(f.result() for f in futs)
    stop.set(); elapsed = time.perf_counter() - start
    q = lambda p: lat[min(len(lat) - 1, int(p * len(lat)))] * 1e3
    return len(lat) / elapsed, q(0.5), q(0.95), q(0.99), statistics.mean(samples) / SLOTS

print(f"{'target':>7} {'achieved':>9} {'p50':>8} {'p95':>8} {'p99':>8} {'worker utilisation':>19}")
for rate in (50, 100, 150, 180, 195):
    thr, p50, p95, p99, util = open_model(rate, 6)
    print(f"{rate:5}/s {thr:7.1f}/s {p50:6.1f}ms {p95:6.1f}ms {p99:6.1f}ms {util:17.0%}")
```

```text
 target  achieved      p50      p95      p99  worker utilisation
   50/s    50.0/s   21.7ms   25.6ms   26.1ms               25%
  100/s    99.8/s   20.8ms   25.3ms   25.8ms               51%
  150/s   149.7/s   20.7ms   25.2ms   25.7ms               75%
  180/s   179.5/s   21.5ms   26.5ms   28.2ms               91%
  195/s   194.4/s   25.3ms   35.7ms   40.1ms               97%
```

Throughput follows the target, and latency stays flat until worker utilisation passes about 90%; then p95 and p99 start to climb (at 97% utilisation, p99 is half as long again as at low load). Because this service's work time varies little, the knee comes later than in lesson 1.3's model with fully random service times; real services with more variable work hit it sooner. Utilisation measured on the server side explains the latency measured on the client side; that pairing is the core of every load test.

## Monitoring during tests

- **System under test**: CPU, memory, disk, network (lesson 3.2); application metrics (request rate, latency, errors, queue lengths, pool usage, GC pauses); database metrics; logs; traces.
- **Load generators**: their own CPU, memory, network and open connections. If a generator exceeds about 70–80% CPU, results are suspect: add generators.
- Synchronise clocks and tag the test window so metrics can be compared with test phases.

## Pitfalls

- Generators too close or too far (same host competes for CPU; across the internet adds variable latency).
- Connection reuse unlike real clients (real browsers open new TLS connections; tests often reuse one).
- Caches: CDN or application caches serving identical requests.
- Rate limits, WAFs and DDoS protection blocking the test.
- Ignoring errors: a fast 503 is a failure.

## Common mistakes

- **Overloaded load generators** producing false latency.
- **Not monitoring the servers** during tests.
- **Starting at full load** without ramp-up.
- **Losing raw results** and keeping only summary screenshots.
- **Testing against production dependencies** that must not be loaded.

## Try it

During a test, latency rises sharply at 600 requests/s while server CPU stays at 35%. The load generator VM shows 98% CPU. What do you conclude?

Possible answer: the generator, not the system, is the bottleneck; its CPU saturation delays sending and timing, inflating latency. Add more generator instances (or a more efficient tool), verify generator CPU stays below about 70%, then repeat the test before drawing conclusions about the system.

## Summary

- Choose tools that support open models, thresholds and scripting (k6, Gatling, Locust, JMeter, wrk2).
- Monitor the system under test and the generators; pair client-side latency with server-side utilisation and queues.
- Avoid pitfalls: overloaded generators, unrealistic connections, caches, rate limits and ignored errors.

## Key terms

- **Load generator:** The machine and tool producing test traffic.
- **System under test (SUT):** The system being tested.
- **Threshold:** A pass/fail criterion on a metric.
- **Ramp-up:** Gradually increasing load.
- **Executor:** A k6 component controlling how load is scheduled.
