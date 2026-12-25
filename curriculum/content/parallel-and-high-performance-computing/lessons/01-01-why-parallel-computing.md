---
title: Why parallel computing
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain why clock speeds stopped rising
  - Apply Amdahl's and Gustafson's laws
  - Identify parallelism in problems
skills: [parallel-performance-analysis]
sources:
  - title: "Herb Sutter (2005): The free lunch is over"
    url: https://www.gotw.ca/publications/concurrency-ddj.htm
  - title: "Amdahl (1967): Validity of the single processor approach to achieving large scale computing capabilities"
    url: https://dl.acm.org/doi/10.1145/1465482.1465560
  - title: "TOP500 supercomputer list"
    url: https://www.top500.org/
---

## Why this matters

Weather forecasts, climate models, drug discovery, training AI models, rendering films, simulating car crashes, analysing genomes and searching particle-physics data all need far more computation than a single processor core can deliver. Since the mid-2000s, processors haven't become much faster per core; instead they have gained more cores, wider vector units and specialised accelerators. Software only gets faster now if it uses that parallelism. The fastest supercomputers on the TOP500 list combine millions of cores and tens of thousands of GPUs; your laptop has several cores and a GPU too.

## The end of the free lunch

For decades, clock speeds rose and programs got faster without changes. Around 2005, **power density** stopped this: higher frequencies need higher voltage, and power grows roughly with frequency × voltage², so chips got too hot ("the power wall"). Transistor counts kept growing (Moore's law, slowing now), so manufacturers spent them on **more cores**, **SIMD vector units**, bigger caches and **GPUs**. Herb Sutter called this "the free lunch is over": performance now has to be programmed.

## Amdahl's law

If a fraction *p* of a program's run time can be parallelised over *N* processors and the rest is serial:

`speed-up S(N) = 1 / ((1 − p) + p / N)`, with a limit of `1 / (1 − p)` as N grows.

**Gustafson's law** takes another view: with more processors people solve **bigger problems** in the same time, so the parallel part grows: `S(N) = (1 − p) + p · N` for the scaled problem.

```python
def amdahl(p, n): return 1 / ((1 - p) + p / n)
def gustafson(p, n): return (1 - p) + p * n

print(f"{'parallel fraction':>17} " + " ".join(f"{n:>8}" for n in (2, 8, 64, 1024)) + "   limit")
for p in (0.5, 0.9, 0.95, 0.99, 0.999):
    print(f"{p:>17} " + " ".join(f"{amdahl(p, n):8.1f}" for n in (2, 8, 64, 1024)) + f"   {1 / (1 - p):6.0f}")
print("\nGustafson (scaled problem) for p = 0.95:", ", ".join(f"N={n}: {gustafson(0.95, n):.0f}x" for n in (8, 64, 1024)))
print("efficiency (speed-up / N) for p = 0.95 on 64 cores:", f"{amdahl(0.95, 64) / 64:.0%}")
```

```text
parallel fraction        2        8       64     1024   limit
              0.5      1.3      1.8      2.0      2.0        2
              0.9      1.8      4.7      8.8      9.9       10
             0.95      1.9      5.9     15.4     19.6       20
             0.99      2.0      7.5     39.3     91.2      100
            0.999      2.0      7.9     60.2    506.2     1000

Gustafson (scaled problem) for p = 0.95: N=8: 8x, N=64: 61x, N=1024: 973x
efficiency (speed-up / N) for p = 0.95 on 64 cores: 24%
```

Even 5% serial work caps speed-up at 20×, and 64 cores would be used at about a quarter of their capacity. That's why HPC work obsesses over the serial parts (I/O, setup, communication, synchronisation) as well as the parallel ones. Gustafson's law explains why large machines are still worthwhile: researchers grow the problem (finer grids, more particles, more data) as machines grow.

## Kinds of parallelism

- **Data parallelism**: the same operation on many data items (pixels, grid cells, particles, rows). The most common and easiest to scale.
- **Task parallelism**: different independent tasks (simulations with different parameters, files to process).
- **Pipeline parallelism**: stages working on different items at once (read → process → write).
- **Embarrassingly parallel** problems need no communication between tasks (parameter sweeps, Monte Carlo runs, rendering frames); tightly coupled ones (fluid dynamics, molecular dynamics) exchange data constantly.

Levels of hardware parallelism, from small to large: instruction-level (pipelines), **SIMD** (one instruction on 4–16 numbers), **multicore** (shared memory, threads), **accelerators** (GPUs with thousands of lanes), **distributed memory** (many nodes connected by a network).

## Common mistakes

- **Parallelising before optimising** the serial code (a 10× better algorithm beats 8 cores).
- **Ignoring the serial fraction** when promising speed-ups.
- **Assuming more cores always help** (communication and memory limits).
- **Parallelising tiny tasks** whose overheads exceed the work.
- **Not checking correctness** after parallelising.

## Try it

A program spends 2 minutes loading data (serial), 56 minutes computing (perfectly parallel) and 2 minutes writing results (serial). What speed-up do you get on 8 and 64 cores, and what would you optimise next?

Possible answer: serial fraction = 4/60 ≈ 0.067, p ≈ 0.933. On 8 cores: time = 4 + 56/8 = 11 min, speed-up ≈ 5.5×. On 64 cores: 4 + 0.875 ≈ 4.9 min, speed-up ≈ 12.3×. The 4 serial minutes now dominate, so the next target is I/O: faster formats, parallel reading and writing, or overlapping I/O with computation.

## Summary

- Power limits ended rising clock speeds; performance now comes from cores, SIMD units, GPUs and clusters, which software must use explicitly.
- Amdahl's law limits speed-up by the serial fraction; Gustafson's law shows bigger problems scale better.
- Look for data, task and pipeline parallelism; embarrassingly parallel problems are easiest, coupled ones need communication.

## Key terms

- **Speed-up:** Serial time divided by parallel time.
- **Efficiency:** Speed-up divided by the number of processors.
- **Amdahl's law:** Speed-up limit set by the serial fraction.
- **Gustafson's law:** Speed-up for problems that grow with the machine.
- **Data parallelism:** Applying the same operation to many data items.
- **Embarrassingly parallel:** Tasks that need no communication.
