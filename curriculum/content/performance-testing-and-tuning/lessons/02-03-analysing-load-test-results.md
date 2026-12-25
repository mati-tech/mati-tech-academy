---
title: Analysing load test results
module: 2
position: 3
minutes: 35
objectives:
  - Find the knee and saturation point
  - Correlate latency with resource use
  - Report results clearly
skills: [performance-testing, performance-diagnosis]
sources:
  - title: "Brendan Gregg: Systems Performance (2nd ed.)"
    url: https://www.brendangregg.com/systems-performance-2nd-edition-book.html
  - title: "Google SRE workbook: Implementing SLOs"
    url: https://sre.google/workbook/implementing-slos/
  - title: "Grafana k6: Results output and analysis"
    url: https://grafana.com/docs/k6/latest/results-output/
---

## Why this matters

A load test produces thousands of numbers; decisions need a few clear answers. What's the maximum throughput that still meets our latency targets? What limits it? How much headroom do we have over expected peak? What should we fix first? Good analysis turns raw data into those answers and a report that engineers and managers trust.

## The throughput–latency curve

Run a **step test** (increasing rates, each held long enough to stabilise) and plot throughput and latency percentiles against offered load. Typical shape:

1. **Linear region**: throughput equals offered load; latency flat.
2. **Knee**: latency (especially p99) starts rising steeply as the bottleneck nears saturation.
3. **Saturation**: throughput stops growing (or falls) while latency and errors climb; queues fill; timeouts start.

**Usable capacity** = the highest load where latency SLOs still hold, typically below the knee, not at saturation.

```python
import threading, time, random, urllib.request, urllib.error
import concurrent.futures as cf
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

slots = threading.BoundedSemaphore(4)
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if not slots.acquire(timeout=0.25):                     # the service sheds load after 250 ms of queueing
            self.send_response(503); self.send_header("Content-Length", "0"); self.end_headers(); return
        try: time.sleep(random.uniform(0.015, 0.025))
        finally: slots.release()
        self.send_response(200); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *a): pass
ThreadingHTTPServer.daemon_threads = True; ThreadingHTTPServer.request_queue_size = 2048
srv = ThreadingHTTPServer(("127.0.0.1", 8098), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start()

def request():
    t0 = time.perf_counter()
    try: urllib.request.urlopen("http://127.0.0.1:8098/", timeout=5).read(); ok = True
    except urllib.error.HTTPError: ok = False
    return time.perf_counter() - t0, ok

SLO_P99 = 0.100
print(f"{'offered':>8} {'good/s':>7} {'p50':>7} {'p99':>8} {'errors':>7}  SLO (p99 < 100 ms, errors < 1%)")
for rate in (100, 160, 190, 210, 240, 300):
    with cf.ThreadPoolExecutor(600) as ex:
        start = time.perf_counter(); futs = []
        for i in range(int(rate * 4)):
            d = start + i / rate - time.perf_counter()
            if d > 0: time.sleep(d)
            futs.append(ex.submit(request))
        res = [f.result() for f in futs]
    el = time.perf_counter() - start
    lat = sorted(t for t, ok in res if ok); err = 1 - len(lat) / len(res)
    p = lambda q: lat[min(len(lat) - 1, int(q * len(lat)))] * 1e3 if lat else float("nan")
    meets = p(0.99) < SLO_P99 * 1e3 and err < 0.01
    print(f"{rate:6}/s {len(lat) / el:6.0f}/s {p(0.5):5.0f}ms {p(0.99):6.0f}ms {err:6.1%}  {'meets' if meets else 'FAILS'}")
```

```text
 offered  good/s     p50      p99  errors  SLO (p99 < 100 ms, errors < 1%)
   100/s    100/s    21ms     26ms   0.0%  meets
   160/s    159/s    20ms     26ms   0.0%  meets
   190/s    189/s    22ms     31ms   0.0%  meets
   210/s    197/s   115ms    235ms   0.5%  FAILS
   240/s    197/s   264ms    275ms  12.3%  FAILS
   300/s    197/s   267ms    275ms  29.9%  FAILS
```

Successful throughput stops growing near the service's capacity (four slots × about 50 requests/s each); beyond it, latency jumps to the 250 ms shedding limit and errors grow. The usable capacity against this SLO is the highest rate that still "meets", comfortably below saturation. Shedding load with fast 503s is healthier than letting queues grow without limit (lesson 4.2), but each one is still a failed request.

## Correlating with resources

At the knee, look at which resource saturated first: CPU on app servers? database CPU or locks? connection pool waits? disk I/O? GC pauses? network? Overlay resource graphs on the test timeline (same time axis). The resource whose utilisation approaches 100% (or whose queue grows) at the knee is the bottleneck; fix it and the next one appears.

## Reporting

A good report states: goal and pass/fail criteria; environment and versions; workload model; results table (rate, throughput, p50/p95/p99, errors) and graphs; usable capacity and headroom over expected peak; bottleneck with evidence; recommendations; limitations (environment differences, stubs, data). Keep raw data and scripts so tests can be repeated and compared after changes.

## Common mistakes

- **Reporting saturation throughput** as capacity.
- **Holding each step too briefly** for queues to stabilise.
- **Ignoring errors** in latency percentiles (or dropping them silently).
- **Not correlating with server metrics**, so the bottleneck stays unknown.
- **One run only**, without repeating to check variability.

## Try it

A step test shows: 400 req/s p99 120 ms; 500 req/s p99 140 ms; 600 req/s p99 420 ms; 700 req/s throughput 640 req/s, p99 2.1 s, 3% errors. The SLO is p99 < 250 ms, expected peak 450 req/s. Summarise.

Possible answer: the knee is between 500 and 600 req/s; saturation around 640 req/s. Usable capacity under the SLO is about 500 req/s (somewhere between 500 and 600, refine with smaller steps), giving roughly 10–25% headroom over the 450 req/s peak, which is thin for growth or failures. Identify the resource saturating at 550–600 req/s and fix it or add capacity before the peak season.

## Summary

- Step tests reveal a linear region, a knee and saturation; usable capacity is the highest load meeting SLOs, below the knee.
- Correlate the knee with resource metrics to find the bottleneck.
- Report goals, environment, workload, results, capacity, headroom, bottleneck evidence and limitations, keeping raw data.

## Key terms

- **Step test:** A test with increasing load levels held in turn.
- **Knee:** The point where latency starts rising steeply.
- **Saturation:** Where throughput stops increasing with load.
- **Usable capacity:** Highest load that meets latency and error targets.
- **Load shedding:** Rejecting requests quickly when overloaded.
