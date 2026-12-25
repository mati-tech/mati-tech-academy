---
title: Performance engineering and reproducibility
module: 6
position: 2
minutes: 35
objectives:
  - Follow a performance engineering workflow
  - Report results reproducibly
  - Consider energy and cost
skills: [parallel-performance-analysis]
sources:
  - title: "Hoefler and Belli (2015): Scientific benchmarking of parallel computing systems"
    url: https://htor.inf.ethz.ch/publications/img/hoefler-scientific-benchmarking.pdf
  - title: "Green500 list"
    url: https://www.top500.org/lists/green500/
  - title: "Spack package manager"
    url: https://spack.io/
---

## Why this matters

Performance work without method wastes time: people tune code that isn't the bottleneck, chase noise, or publish speed-ups nobody can reproduce. HPC also has real costs: a large supercomputer uses tens of megawatts, and an allocation of a million core-hours is money and carbon. A disciplined workflow (measure, model, change one thing, verify, document) finds the improvements that matter and lets others trust and repeat them.

## A workflow

1. **Define the goal**: time to solution? throughput of many runs? cost per simulation? energy? A target (for example "one simulated day in under 10 minutes on 8 nodes") stops endless tuning.
2. **Baseline**: correct results, a representative input, a reproducible run script, timings with variability.
3. **Profile**: where does time go (compute kernels, communication, I/O, serial sections)?
4. **Model**: what's the bound for each hotspot (roofline, communication model, Amdahl)? How far are you from it?
5. **Change one thing**, re-measure, verify correctness, and keep a log (what, why, effect).
6. **Stop** when the goal is reached or remaining hotspots are near their bounds.

Typical order of payoff: algorithm and data structures → compiler flags and libraries → vectorisation and memory layout → parallelism within a node → GPUs or more nodes → I/O and communication tuning.

## Reproducibility

- **Software**: record compiler, flags, library versions, MPI implementation; use Spack, EasyBuild, conda lock files or containers to rebuild the same stack.
- **Hardware and configuration**: node type, core counts, frequency settings, thread pinning, process placement, file system.
- **Inputs and parameters**: version-controlled, with random seeds.
- **Statistics**: repetitions, medians or minima with spread, confidence intervals where variation is large.
- **Artefacts**: job scripts, raw timings and analysis scripts published with results.

A tiny example of turning raw timings into a reproducible summary with an environment record:

```python
import json, platform, statistics, os, subprocess, numpy as np
timings = {1: [120.4, 118.9, 121.7, 119.5, 120.1], 2: [63.8, 61.9, 70.2, 62.5, 62.0],
           4: [33.1, 32.4, 32.9, 36.8, 32.6], 8: [18.9, 18.2, 18.4, 18.6, 25.3]}       # seconds per run (example data)
base = statistics.median(timings[1])
rows = []
for p, ts in timings.items():
    med = statistics.median(ts); q = np.percentile(ts, [25, 75])
    rows.append({"threads": p, "median_s": med, "iqr_s": [round(float(x), 2) for x in q],
                 "speedup": round(base / med, 2), "efficiency": round(base / med / p, 2), "runs": len(ts)})
    print(f"{p} threads: median {med:6.1f} s (IQR {q[0]:.1f}-{q[1]:.1f})  speed-up {base / med:4.2f}  efficiency {base / med / p:4.0%}")
gcc = subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
env = {"machine": platform.machine(), "python": platform.python_version(), "numpy": np.__version__,
       "compiler": gcc, "cpus": os.cpu_count(), "OMP_PROC_BIND": os.environ.get("OMP_PROC_BIND", "unset")}
print(json.dumps({"environment": env, "results": rows[:1]}, indent=1)[:400], "...")
```

```text
1 threads: median  120.1 s (IQR 119.5-120.4)  speed-up 1.00  efficiency 100%
2 threads: median   62.5 s (IQR 62.0-63.8)  speed-up 1.92  efficiency  96%
4 threads: median   32.9 s (IQR 32.6-33.1)  speed-up 3.65  efficiency  91%
8 threads: median   18.6 s (IQR 18.4-18.9)  speed-up 6.46  efficiency  81%
{
 "environment": {
  "machine": "x86_64",
  "python": "3.13.18",
  "numpy": "2.5.3",
  "compiler": "gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0",
  "cpus": 2,
  "OMP_PROC_BIND": "unset"
 },
 "results": [
  {
   "threads": 1,
   "median_s": 120.1,
   "iqr_s": [
    119.5,
    120.4
   ],
   "speedup": 1.0,
   "efficiency": 1.0,
   "runs": 5
  }
 ]
} ...
```

Medians and interquartile ranges resist outliers (note the slow runs at 2 and 8 threads), and the environment record makes the numbers interpretable later.

## Energy and cost

- **Energy to solution** = average power × time. A faster run often uses *less* energy even at higher power, because idle components still draw power.
- Efficiency at scale matters: running at 40% parallel efficiency means 60% of the energy and allocation buys nothing; often it's better to run more jobs on fewer nodes each.
- GPUs are typically more energy-efficient for suitable workloads (the Green500 list ranks systems by flops per watt and is dominated by GPU systems).
- Lower precision (single, half, mixed) can cut time and energy where accuracy allows.
- Cloud HPC makes cost explicit: compare price per simulation, not per hour.

## Common mistakes

- **No goal**, so tuning never stops.
- **Several changes at once**, so you don't know what helped.
- **Losing correctness** in pursuit of speed.
- **Unreproducible environments** ("it was fast on the old module").
- **Maximising node count** instead of efficiency and throughput.

## Try it

You can run your job on 64 nodes with 85% efficiency (6 hours) or 256 nodes with 45% efficiency. Your group needs 20 such runs this month. What do you recommend?

Possible answer: at 256 nodes the run time is about 6 × 64 × 0.85 / (256 × 0.45) ≈ 2.8 hours, but it uses 256 × 2.8 ≈ 720 node-hours versus 64 × 6 = 384 node-hours. For 20 runs, 64-node jobs cost 7,680 node-hours against about 14,400; unless time-to-solution of a single run is critical, run at 64 nodes (several jobs in parallel if the allocation allows), saving nearly half the allocation and energy.

## Summary

- Follow a workflow: goal, baseline, profile, model, change one thing, verify, log, stop.
- Make results reproducible with recorded software stacks, hardware, configuration, inputs, statistics and published artefacts.
- Consider energy and cost: efficiency at scale, energy to solution, GPUs and precision choices.

## Key terms

- **Performance engineering:** Systematic improvement of performance with measurement and models.
- **Baseline:** The reference version and measurements.
- **Interquartile range (IQR):** The spread between the 25th and 75th percentiles.
- **Energy to solution:** Total energy used to complete a computation.
- **Node-hours:** Number of nodes multiplied by hours used.
