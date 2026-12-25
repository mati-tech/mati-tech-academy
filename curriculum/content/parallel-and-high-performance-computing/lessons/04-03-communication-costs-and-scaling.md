---
title: Communication costs and scaling
module: 4
position: 3
minutes: 40
objectives:
  - Model communication with latency and bandwidth
  - Measure strong and weak scaling
  - Overlap communication and computation
skills: [parallel-performance-analysis, distributed-hpc-computing]
sources:
  - title: "Hockney (1994): The communication challenge for MPP"
    url: https://www.sciencedirect.com/science/article/pii/0167819194900286
  - title: "Hoefler and Belli (2015): Scientific benchmarking of parallel computing systems"
    url: https://htor.inf.ethz.ch/publications/img/hoefler-scientific-benchmarking.pdf
  - title: "OSU Micro-Benchmarks"
    url: https://mvapich.cse.ohio-state.edu/benchmarks/
---

## Why this matters

On a cluster, computation is cheap and moving data is expensive. A message between nodes costs about a microsecond before the first byte arrives, while a core does thousands of operations in that time. As you add processes to a fixed problem, each has less work but communication stays the same or grows, so speed-up eventually stops. Simple cost models predict where that happens and guide decisions: how to decompose, how many nodes to request, whether to merge messages.

## The latency–bandwidth model

Time to send a message of *m* bytes: `T(m) = α + m / β`, with latency α (≈ 1–2 µs on InfiniBand, tens of µs on ordinary Ethernet) and bandwidth β (≈ 10–50 GB/s per link). Small messages are latency-dominated, so **aggregate** many small messages into fewer large ones. Collectives cost more: a tree-based `Allreduce` on p ranks takes about `log₂ p` message steps for small data.

## Modelling a stencil code

A 3-D grid of N³ cells split into p cubes of side `n = N / p^(1/3)`. Per step, each rank computes n³ cells and exchanges six faces of n² cells:

```python
import math

N = 1024                    # global grid N^3 cells, double precision
flops_per_cell = 8          # 7-point stencil
rate = 5e9                  # sustained flops per second per rank (memory-bound stencil)
alpha, beta = 1.5e-6, 12e9  # latency (s) and bandwidth (bytes/s) per message

def step_time(p, n_global=N):
    n = n_global / round(p ** (1 / 3))                 # cube side per rank
    comp = n ** 3 * flops_per_cell / rate
    comm = 6 * (alpha + n ** 2 * 8 / beta) if p > 1 else 0.0
    return comp, comm

t1 = sum(step_time(1))
print("strong scaling (fixed 1024^3 grid)")
print(f"{'ranks':>6} {'compute':>10} {'comm':>10} {'speed-up':>9} {'efficiency':>11}")
for p in (1, 8, 64, 512, 4096, 32768, 262144):
    comp, comm = step_time(p)
    s = t1 / (comp + comm)
    print(f"{p:6} {comp * 1e3:8.3f} ms {comm * 1e3:8.3f} ms {s:9.0f} {s / p:10.0%}")

print("\nweak scaling (128^3 cells per rank)")
base = sum(step_time(1, 128))
for p in (1, 8, 64, 512, 4096, 32768):
    comp, comm = step_time(p, 128 * round(p ** (1 / 3)))
    print(f"{p:6} ranks: step {(comp + comm) * 1e3:6.2f} ms  efficiency {base / (comp + comm):5.0%}")
```

```text
strong scaling (fixed 1024^3 grid)
 ranks    compute       comm  speed-up  efficiency
     1 1717.987 ms    0.000 ms         1       100%
     8  214.748 ms    1.058 ms         8       100%
    64   26.844 ms    0.271 ms        63        99%
   512    3.355 ms    0.075 ms       501        98%
  4096    0.419 ms    0.025 ms      3862        94%
 32768    0.052 ms    0.013 ms     26219        80%
262144    0.007 ms    0.010 ms    103633        40%

weak scaling (128^3 cells per rank)
     1 ranks: step   3.36 ms  efficiency  100%
     8 ranks: step   3.43 ms  efficiency   98%
    64 ranks: step   3.43 ms  efficiency   98%
   512 ranks: step   3.43 ms  efficiency   98%
  4096 ranks: step   3.43 ms  efficiency   98%
 32768 ranks: step   3.43 ms  efficiency   98%
```

Strong scaling holds up well while each rank has a big block, then efficiency collapses once blocks become tiny and latency dominates (at 262,144 ranks each rank owns only a 16³-cell block, and communication takes longer than computing). Weak scaling stays nearly flat at about 98% after the first small drop (where communication starts), because each rank's computation and halo size stay constant. Real codes add collectives (global reductions for convergence checks or time-step control), which grow with log p and often become the true limit.

## Strong and weak scaling in practice

- **Strong scaling**: fixed total problem, more processes; answers "how fast can I solve this problem?". Plot speed-up and efficiency; stop adding nodes when efficiency drops below about 50–70%, since the extra nodes are mostly waiting.
- **Weak scaling**: fixed problem per process; answers "can I solve a bigger problem in the same time?". Plot time per step, ideally flat.
- Measure with several repetitions, report node type, network, MPI library, process placement and problem sizes (lesson 1.3).

## Reducing and hiding communication

- **Surface-to-volume**: use compact (cubic rather than slab) decompositions to reduce halo size.
- **Aggregate** small messages; exchange halos for several variables in one message.
- **Overlap** communication with computation: post non-blocking `Irecv`/`Isend` for halos, compute the interior (which doesn't need halos), then `Wait` and compute the boundary.
- **Communication-avoiding** algorithms: wider halos to exchange every k steps; pipelined or s-step Krylov methods with fewer global reductions.
- **Topology-aware placement**: neighbours on the same node or switch.

## Common mistakes

- **Reporting strong scaling past the point of diminishing returns** as success.
- **Slab decompositions** with large halos at scale.
- **Many tiny messages.**
- **Blocking communication** where overlap is possible.
- **Ignoring collectives** in performance models.

## Try it

A code shows 90% efficiency at 64 ranks and 40% at 1,024 ranks for a fixed problem. What would you check and what might help?

Possible answer: profile time in communication versus computation at both sizes; check the block size per rank at 1,024 (probably small, so latency and halos dominate) and the cost of global collectives. Options: run that problem on fewer ranks (more throughput for other jobs), use a larger problem at 1,024 ranks (weak scaling), switch to a more compact decomposition, overlap halo exchange with interior computation, aggregate messages, use hybrid MPI + OpenMP to reduce ranks, or reduce the frequency of global reductions.

## Summary

- Communication cost ≈ latency + size / bandwidth; aggregate small messages; collectives scale with log p.
- Strong scaling eventually stops as per-rank work shrinks and communication dominates; weak scaling stays flatter.
- Reduce and hide communication with compact decompositions, aggregation, overlap, communication-avoiding algorithms and good placement.

## Key terms

- **Latency (α):** Fixed time cost of a message.
- **Bandwidth (β):** Data rate of a link.
- **Surface-to-volume ratio:** Halo size relative to computation per rank.
- **Strong / weak scaling:** Fixed total problem / fixed problem per processor.
- **Communication overlap:** Computing while messages are in flight.
