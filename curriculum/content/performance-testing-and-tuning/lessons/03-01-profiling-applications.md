---
title: Profiling applications
module: 3
position: 1
minutes: 35
objectives:
  - Profile CPU time in applications
  - Read flame graphs
  - Profile in production safely
skills: [performance-diagnosis]
sources:
  - title: "Brendan Gregg: Flame graphs"
    url: https://www.brendangregg.com/flamegraphs.html
  - title: "py-spy: sampling profiler for Python"
    url: https://github.com/benfred/py-spy
  - title: "Grafana Pyroscope: continuous profiling"
    url: https://grafana.com/oss/pyroscope/
---

## Why this matters

When a load test shows CPU saturating at the knee, the next question is *which code* burns the CPU. Developers' intuitions about hotspots are notoriously unreliable; profilers measure. Often a single function (a regular expression compiled per request, a JSON serialiser, a logging call at debug level, an accidental O(n²) loop) accounts for most of the time, and fixing it is cheaper than buying servers.

## Kinds of profilers

| Type | How it works | Overhead | Examples |
|---|---|---|---|
| **Deterministic (tracing)** | Records every function call | High (2–10×) | Python `cProfile`, gprof |
| **Sampling** | Interrupts periodically and records the stack | Low (1–5%) | `perf`, py-spy, async-profiler (JVM), pprof (Go) |
| **Continuous** | Sampling in production, aggregated over time | Very low | Pyroscope, Parca, cloud profilers |
| **Allocation / memory** | Records allocations | Varies | tracemalloc, memray, heap profilers |
| **Off-CPU / wall-clock** | Time spent waiting (locks, I/O) | Low | perf with scheduler events, py-spy `--idle` |

Remember to profile **wall-clock** time too: if requests are slow because they wait for a database or a lock, a CPU profile won't show it.

## Profiling a request handler

```python
import cProfile, pstats, io, json, re, time, random

random.seed(1)
PRODUCTS = [{"id": i, "name": f"Product {i}", "price": round(random.uniform(1, 500), 2),
             "tags": random.sample(["eco", "sale", "new", "kids", "pro", "outdoor"], 3)} for i in range(5000)]

def normalise(query):
    return re.sub(r"[^a-z0-9 ]", "", query.lower())                  # compiled from cache each call

def matches(product, words):
    text = json.dumps(product).lower()                               # serialising every product, every request!
    return all(w in text for w in words)

def search(query):
    words = normalise(query).split()
    hits = [p for p in PRODUCTS if matches(p, words)]
    hits.sort(key=lambda p: p["price"])
    return json.dumps(hits[:20])

pr = cProfile.Profile(); pr.enable()
for q in ["eco Product 12", "sale pro", "kids outdoor 9"] * 10: search(q)
pr.disable()
out = io.StringIO(); pstats.Stats(pr, stream=out).sort_stats("tottime").print_stats(6)
print("\n".join([l for l in out.getvalue().splitlines() if l.strip() and "Ordered by" not in l][:10]))

# the fix: build a search index once instead of serialising products per request
INDEX = [(json.dumps(p).lower(), p) for p in PRODUCTS]
def search_fast(query):
    words = normalise(query).split()
    hits = [p for text, p in INDEX if all(w in text for w in words)]
    hits.sort(key=lambda p: p["price"]); return json.dumps(hits[:20])
for f in (search, search_fast):
    t0 = time.perf_counter()
    for q in ["eco Product 12", "sale pro", "kids outdoor 9"] * 10: f(q)
    print(f"{f.__name__:12} {(time.perf_counter() - t0) / 30 * 1e3:6.2f} ms per search")
assert search("sale pro") == search_fast("sale pro")
```

```text
         1794250 function calls (1794249 primitive calls) in 0.954 seconds
   List reduced from 61 to 6 due to restriction <6>
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
   150030    0.293    0.000    0.293    0.000 /usr/local/lib/python3.13/json/encoder.py:207(iterencode)
   150000    0.182    0.000    0.892    0.000 <string>:10(matches)
   150030    0.146    0.000    0.499    0.000 /usr/local/lib/python3.13/json/encoder.py:185(encode)
   410630    0.068    0.000    0.068    0.000 <string>:12(<genexpr>)
   150000    0.061    0.000    0.111    0.000 {built-in method builtins.all}
   150030    0.054    0.000    0.553    0.000 /usr/local/lib/python3.13/json/__init__.py:185(dumps)
search        14.81 ms per search
search_fast    2.19 ms per search
```

The profile points straight at JSON encoding inside `matches`: each search serialises all 5,000 products. Precomputing that text once makes each search many times faster, with identical results. Real systems would use a proper search index, but the method is the same: profile, find the dominant cost, remove it, verify.

## Flame graphs

A **flame graph** shows sampled stacks: the x-axis is the share of samples (not time order), the y-axis is stack depth, and each box is a function. Wide boxes at the top are where CPU time is spent; wide boxes lower down are the callers responsible. Generate them with `py-spy record -o profile.svg --pid <pid>`, `perf record -g` + `perf script` + FlameGraph scripts, or continuous profilers. **Differential** flame graphs compare two profiles (before and after a change).

## Profiling in production

Sampling profilers attach to running processes with low overhead (py-spy needs appropriate permissions; `perf` needs kernel settings). Continuous profiling keeps a history so you can compare a slow hour with a normal one. Protect profiles like logs: stack traces can include file paths and sometimes data.

## Common mistakes

- **Optimising without a profile.**
- **Only CPU profiles** when time is spent waiting.
- **Profiling unrepresentative workloads** (tiny inputs, warm caches only).
- **Deterministic profilers distorting** very short functions.
- **Not verifying** that the optimised code gives the same results.

## Try it

A flame graph of a Java service under load shows a wide `java.util.regex.Pattern.compile` box under `RequestFilter.doFilter`. What's likely wrong and how do you fix it?

Possible answer: the filter compiles a regular expression on every request; compilation is expensive. Compile the pattern once (a static final field) and reuse it, then re-profile to confirm the box disappears and measure the latency and CPU improvement.

## Summary

- Use sampling profilers for low overhead and production use, deterministic profilers for detail, and wall-clock or off-CPU profiles for waiting.
- Find the dominant cost (often an accidental repeated computation), fix it and verify results.
- Read flame graphs by width; use differential and continuous profiling to compare.

## Key terms

- **Profiler:** A tool measuring where a program spends time or memory.
- **Sampling profiler:** Periodically records call stacks.
- **Flame graph:** A visualisation of sampled call stacks.
- **Off-CPU time:** Time spent blocked or waiting.
- **Continuous profiling:** Always-on sampling in production.
