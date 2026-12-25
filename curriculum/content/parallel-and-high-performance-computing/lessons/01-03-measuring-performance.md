---
title: Measuring performance
module: 1
position: 3
minutes: 35
objectives:
  - Time code reliably
  - Profile to find hotspots
  - Report speed-up and efficiency honestly
skills: [parallel-performance-analysis]
sources:
  - title: "Python documentation: timeit and cProfile"
    url: https://docs.python.org/3/library/profile.html
  - title: "Hoefler and Belli (2015): Scientific benchmarking of parallel computing systems"
    url: https://htor.inf.ethz.ch/publications/img/hoefler-scientific-benchmarking.pdf
  - title: "Brendan Gregg: Linux perf examples"
    url: https://www.brendangregg.com/perf.html
---

## Why this matters

"It feels faster" isn't evidence. Performance work goes wrong when people optimise code that isn't the bottleneck, compare single noisy measurements, or report a 30× speed-up against a deliberately slow baseline. Careful measurement tells you where time goes, whether a change helped, and how well a parallel program scales, and it lets others trust and reproduce your numbers.

## Timing reliably

- Use a monotonic, high-resolution clock (`time.perf_counter()`, `std::chrono::steady_clock`, `omp_get_wtime()`).
- **Warm up** (first runs pay for caches, JIT compilation, page faults, file system caches).
- **Repeat** and report the distribution (minimum or median, plus spread); note outliers.
- Control the environment: idle machine, fixed CPU frequency where possible, pinned threads, same input.
- Time the **whole** operation users care about, then the parts.

```python
import time, statistics, numpy as np

def measure(f, reps=15, warmup=2):
    for _ in range(warmup): f()
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter(); f(); ts.append(time.perf_counter() - t0)
    return ts

x = np.random.rand(2_000_000)
for name, f in [("Python loop sum (200k items)", lambda: sum(float(v) for v in x[:200_000])),
                ("NumPy sum (2M items)", lambda: x.sum()),
                ("NumPy sort (2M items)", lambda: np.sort(x))]:
    ts = measure(f)
    med = statistics.median(ts); spread = (max(ts) - min(ts)) / med
    print(f"{name:30} min {min(ts) * 1e3:8.2f} ms  median {med * 1e3:8.2f} ms  spread {spread:5.0%}")
```

```text
Python loop sum (200k items)   min     8.39 ms  median     8.59 ms  spread    6%
NumPy sum (2M items)           min     0.62 ms  median     0.67 ms  spread   45%
NumPy sort (2M items)          min    14.02 ms  median    14.50 ms  spread   15%
```

The Python loop handles a tenth of the data and is still far slower than NumPy over all of it; that's the cost of interpreting each element (lesson 2.1). Note the spread: on shared cloud machines, run-to-run variation of 10–50% is common, so single measurements can mislead.

## Profiling

Profilers show where time goes:

- **Python**: `cProfile` (function-level), `line_profiler` (line-level), `py-spy` (sampling, low overhead, works on running programs), `scalene` (CPU, memory and GPU).
- **Compiled code**: `perf` (Linux sampling profiler with hardware counters: cache misses, instructions per cycle), `gprof`, Intel VTune, AMD uProf.
- **Parallel and MPI**: Score-P, TAU, HPCToolkit, Arm Forge (MAP), Intel Trace Analyzer.

```python
import cProfile, pstats, io, numpy as np

def load(n): return np.random.default_rng(0).random((n, 3))
def distances(pts): return np.sqrt(((pts[:, None, :] - pts[None, :, :]) ** 2).sum(-1))
def neighbours(d, k=5): return np.argsort(d, axis=1)[:, 1:k + 1]
def report(nb): return sum(len(set(row)) for row in nb.tolist())
def pipeline():
    pts = load(1500); d = distances(pts); nb = neighbours(d); return report(nb)

pr = cProfile.Profile(); pr.enable(); pipeline(); pr.disable()
s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(8)
lines = [l for l in s.getvalue().splitlines() if any(f in l for f in ("load", "distances", "neighbours", "report", "pipeline"))]
print("\n".join(lines))
```

```text
        1    0.000    0.000    0.106    0.106 <string>:7(pipeline)
        1    0.038    0.038    0.073    0.073 <string>:4(distances)
        1    0.000    0.000    0.024    0.024 <string>:5(neighbours)
```

The profile points at the real costs (here computing all distances and sorting them): an all-pairs approach is O(n²) and a full sort is wasteful when you only need 5 neighbours (`argpartition` or a k-d tree would be much faster). Optimise the algorithm before parallelising it.

## Reporting parallel performance

- **Speed-up** S(N) = T(1) / T(N), where T(1) is the best **serial** implementation, not the parallel code on one core (which may be slower).
- **Efficiency** E(N) = S(N) / N.
- **Strong scaling**: fixed problem, more processors. **Weak scaling**: problem grows with processors (lesson 4.3).
- Report hardware, compiler and flags, library versions, thread pinning, problem sizes, number of repetitions and variability. Hoefler and Belli's "scientific benchmarking" rules are a good checklist.

## Common mistakes

- **Optimising without profiling.**
- **Single measurements** on noisy machines.
- **Including one-time setup** in per-iteration timings (or hiding it when it matters).
- **Speed-ups against a weak baseline.**
- **Missing environment details** in reports.

## Try it

Your parallel code takes 100 s on 1 thread and 16 s on 8 threads; the original serial program takes 80 s. What speed-up and efficiency should you report?

Possible answer: against the best serial code, S = 80 / 16 = 5.0 and E = 5 / 8 ≈ 63%. Reporting 100 / 16 = 6.25 would overstate it; mention that the parallel version has a 25% single-thread overhead worth investigating.

## Summary

- Time with monotonic clocks, warm up, repeat, report distributions and control the environment.
- Profile before optimising (cProfile, py-spy, perf, VTune) and fix algorithms first.
- Report speed-up against the best serial code, efficiency, scaling type and full environment details.

## Key terms

- **Wall-clock time:** Elapsed real time.
- **Warm-up:** Initial runs excluded from measurement.
- **Profiler:** A tool showing where a program spends time.
- **Hotspot:** Code consuming most of the run time.
- **Strong / weak scaling:** Fixed versus growing problem size as processors increase.
