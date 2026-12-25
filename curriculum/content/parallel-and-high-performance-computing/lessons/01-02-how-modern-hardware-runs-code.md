---
title: How modern hardware runs code
module: 1
position: 2
minutes: 35
objectives:
  - Describe cores, SIMD, caches and memory bandwidth
  - Use the roofline model
  - Compare CPUs, GPUs and clusters
skills: [parallel-performance-analysis]
sources:
  - title: "Williams, Waterman and Patterson (2009): Roofline: an insightful visual performance model"
    url: https://dl.acm.org/doi/10.1145/1498765.1498785
  - title: "Ulrich Drepper: What every programmer should know about memory"
    url: https://people.freebsd.org/~lstewart/articles/cpumemory.pdf
  - title: "Victor Eijkhout: Introduction to High Performance Scientific Computing"
    url: https://theartofhpc.com/
---

## Why this matters

Programs are often slow not because the processor can't calculate fast enough, but because it waits for data. A modern core can perform dozens of floating-point operations in the time it takes to fetch one number from main memory. Knowing how cores, vector units, caches and memory interact tells you which optimisations will work (more cores? better data layout? fewer passes over memory?) and what the best achievable speed is.

## The machine

- **Cores**: independent processors sharing main memory; each runs one or two hardware threads.
- **SIMD units**: one instruction operates on a vector (AVX2: 4 doubles or 8 floats; AVX-512: 8 doubles; ARM SVE: variable). Fused multiply-add (FMA) counts as 2 flops.
- **Caches**: small, fast memories close to the core (L1 ~32–48 KB, ~1 ns; L2 ~1–2 MB, ~4 ns; L3 tens to hundreds of MB shared, ~10–20 ns) versus main memory (~80–100 ns). Data moves in **cache lines** of 64 bytes.
- **Memory bandwidth**: tens of GB/s per socket for DDR4/DDR5 (more with many channels); GPUs with HBM reach 1–3+ TB/s.
- **NUMA**: on multi-socket servers, each socket has its own memory; accessing the other socket's memory is slower.
- **Nodes and networks**: clusters connect nodes with InfiniBand or fast Ethernet (microsecond latency, 100–400 Gbit/s).

## Peak performance and arithmetic intensity

Peak flops = cores × clock × SIMD width × 2 (FMA) × FMA units per core. A kernel's **arithmetic intensity** (AI) is flops per byte moved from memory. The **roofline model**: attainable performance = min(peak flops, AI × memory bandwidth). Kernels left of the ridge point are **memory-bound**; to the right, **compute-bound**.

We can measure this machine's bandwidth and matrix-multiply speed with NumPy, then place kernels on the roofline:

```python
import time, numpy as np, os

def best(f, reps=5):
    t = []
    for _ in range(reps):
        t0 = time.perf_counter(); f(); t.append(time.perf_counter() - t0)
    return min(t)

n = 20_000_000
a = np.ones(n); b = np.empty(n)
t = best(lambda: np.copyto(b, a))
bw = 2 * n * 8 / t / 1e9                                  # read a + write b
print(f"cores available: {os.cpu_count()}")
print(f"measured copy bandwidth: {bw:.1f} GB/s")

m = 1500
A = np.random.rand(m, m); B = np.random.rand(m, m)
t = best(lambda: A @ B, reps=3)
gflops = 2 * m ** 3 / t / 1e9
print(f"measured matrix multiply: {gflops:.1f} GFLOP/s")

ridge = gflops / bw
print(f"ridge point: {ridge:.1f} flops per byte\n")
kernels = {  # name: flops per element, bytes per element
    "vector add  c = a + b": (1, 24),
    "axpy        y = a*x + y": (2, 24),
    "5-point stencil": (6, 16),
    "dense matmul (n=1500, blocked)": (2 * m ** 3, 3 * m * m * 8),
}
for name, (fl, by) in kernels.items():
    ai = fl / by
    attainable = min(gflops, ai * bw)
    print(f"{name:32} AI {ai:8.3f} flop/B -> at most {attainable:7.1f} GFLOP/s ({'memory' if ai < ridge else 'compute'}-bound)")
```

```text
cores available: 2
measured copy bandwidth: 13.8 GB/s
measured matrix multiply: 54.3 GFLOP/s
ridge point: 3.9 flops per byte

vector add  c = a + b            AI    0.042 flop/B -> at most     0.6 GFLOP/s (memory-bound)
axpy        y = a*x + y          AI    0.083 flop/B -> at most     1.1 GFLOP/s (memory-bound)
5-point stencil                  AI    0.375 flop/B -> at most     5.2 GFLOP/s (memory-bound)
dense matmul (n=1500, blocked)   AI  125.000 flop/B -> at most    54.3 GFLOP/s (compute-bound)
```

(The numbers depend on the machine: this course's examples ran on a small 2-core cloud instance, so a laptop or HPC node will show much higher values.) Vector addition does one flop per 24 bytes, so even perfect parallel code is limited by bandwidth; dense matrix multiplication reuses each number many times from cache and approaches peak. Most scientific kernels (stencils, sparse matrices, vector updates) are memory-bound, which is why data layout and locality (lesson 3.2) matter so much.

## CPUs, GPUs and clusters

| | Multicore CPU | GPU | Cluster |
|---|---|---|---|
| Parallel units | 4–128 cores, SIMD | Thousands of simple lanes in groups | Hundreds to millions of cores across nodes |
| Memory | Shared, large caches, hundreds of GB | Fast HBM, 16–192 GB per GPU, separate from CPU | Distributed: each node has its own memory |
| Good for | Irregular code, branches, general workloads | Massive data parallelism, dense linear algebra, AI | Problems too big for one node |
| Programming | Threads, OpenMP, vectorisation | CUDA, HIP, SYCL, OpenACC, CuPy | MPI, plus the above inside each node |

## Common mistakes

- **Counting flops only**, ignoring memory traffic.
- **Expecting linear speed-up for memory-bound code** (cores share bandwidth).
- **Ignoring NUMA** on multi-socket servers.
- **Comparing peak numbers** instead of measured ones.
- **Assuming GPUs speed up everything** (transfers and branches can make them slower).

## Try it

A server has 2 sockets × 32 cores at 2.5 GHz with AVX-512 (8 doubles) and 2 FMA units per core, and 300 GB/s total memory bandwidth. What is its peak, its ridge point, and the best possible performance of `y = a*x + y` in double precision?

Possible answer: peak = 64 × 2.5 GHz × 8 × 2 (FMA) × 2 units = 5,120 GFLOP/s. Ridge = 5,120 / 300 ≈ 17 flops/byte. axpy does 2 flops per 24 bytes (≈0.083 flop/B), so at most 0.083 × 300 ≈ 25 GFLOP/s, under 0.5% of peak: purely memory-bound.

## Summary

- Cores, SIMD units, caches and memory bandwidth set performance; memory is far slower than arithmetic.
- The roofline model bounds performance by peak flops and arithmetic intensity × bandwidth; most scientific kernels are memory-bound.
- CPUs, GPUs and clusters suit different workloads and programming models.

## Key terms

- **SIMD:** Single instruction, multiple data.
- **Cache line:** The 64-byte unit of data transfer between memory and caches.
- **Memory bandwidth:** Bytes per second the memory system delivers.
- **Arithmetic intensity:** Flops per byte of memory traffic.
- **Roofline model:** A bound on performance from peak compute and bandwidth.
- **NUMA:** Non-uniform memory access across sockets.
