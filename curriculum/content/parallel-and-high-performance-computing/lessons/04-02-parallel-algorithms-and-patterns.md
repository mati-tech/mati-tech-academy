---
title: Parallel algorithms and patterns
module: 4
position: 2
minutes: 40
objectives:
  - Apply map, reduce, scan and stencil patterns
  - Design parallel prefix sums and sorting
  - Choose patterns for problems
skills: [distributed-hpc-computing, parallel-programming]
sources:
  - title: "McCool, Robison and Reinders: Structured Parallel Programming"
    url: https://www.sciencedirect.com/book/9780124159938/structured-parallel-programming
  - title: "Blelloch (1990): Prefix sums and their applications"
    url: https://www.cs.cmu.edu/~guyb/papers/Ble93.pdf
  - title: "NVIDIA GPU Gems 3, chapter 39: Parallel prefix sum (scan) with CUDA"
    url: https://developer.nvidia.com/gpugems/gpugems3/part-vi-gpu-computing/chapter-39-parallel-prefix-sum-scan-cuda
---

## Why this matters

Most parallel programs are built from a handful of recurring **patterns**. Recognising them lets you reuse proven algorithms and libraries instead of inventing synchronisation from scratch, and tells you how well a computation can scale. Some operations that look inherently sequential, like a running total, have elegant parallel algorithms that underpin GPU sorting, stream compaction and many database operations.

## The core patterns

| Pattern | What it does | Parallel cost | Examples |
|---|---|---|---|
| **Map** | Apply a function to every element independently | Perfectly parallel | Pixel filters, parameter sweeps |
| **Reduce** | Combine all elements with an associative operator | O(n/p + log p) | Sums, maxima, dot products |
| **Scan (prefix sum)** | Running combination: out[i] = x[0] ⊕ … ⊕ x[i] | O(n/p + log p) | Allocation offsets, stream compaction, radix sort |
| **Stencil** | Update each cell from its neighbours | Parallel per step, halo exchange | PDE solvers, image processing |
| **Gather / scatter** | Read or write through indices | Parallel, irregular memory access | Sparse matrices, particle–mesh |
| **Pipeline** | Stages process a stream | Throughput limited by slowest stage | Data processing, video |
| **Fork–join / divide and conquer** | Split recursively, combine results | Depends on balance | Quicksort, mergesort, tree algorithms |
| **Master–worker** | A queue of independent tasks | Near-perfect if tasks are coarse | Monte Carlo, rendering |

Associativity matters: reduce and scan can regroup operations, which is correct for integers and max/min, but floating-point addition is only approximately associative, so results can differ slightly between parallel and serial runs.

## Parallel reduction and scan

A tree reduction combines pairs in log₂ n steps. Blelloch's **work-efficient scan** uses an up-sweep (a reduction tree) and a down-sweep, each log₂ n steps, doing O(n) work in total. Simulating its steps with NumPy (each step is fully parallel across elements):

```python
import numpy as np

def blelloch_exclusive_scan(x):
    a = x.astype(np.int64).copy(); n = len(a); steps = 0
    d = 1
    while d < n:                                   # up-sweep: build partial sums in a tree
        idx = np.arange(2 * d - 1, n, 2 * d)
        a[idx] += a[idx - d]; d *= 2; steps += 1
    a[-1] = 0; d = n // 2
    while d >= 1:                                  # down-sweep: distribute prefixes
        idx = np.arange(2 * d - 1, n, 2 * d)
        left = a[idx - d].copy(); a[idx - d] = a[idx]; a[idx] += left; d //= 2; steps += 1
    return a, steps

rng = np.random.default_rng(0)
x = rng.integers(0, 10, 16)
scan, steps = blelloch_exclusive_scan(x)
print("input:          ", x)
print("exclusive scan: ", scan)
print("matches serial cumulative sum:", np.array_equal(scan, np.concatenate(([0], np.cumsum(x)[:-1]))))
big = rng.integers(0, 10, 2 ** 20)
_, s = blelloch_exclusive_scan(big)
print(f"n = 2^20: {s} parallel steps instead of {len(big) - 1} sequential additions")

# stream compaction with a scan: keep elements > 5, computing each one's output position in parallel
keep = (x > 5).astype(int)
pos, _ = blelloch_exclusive_scan(keep)
out = np.empty(keep.sum(), dtype=x.dtype); out[pos[keep == 1]] = x[keep == 1]
print("compacted (x > 5):", out)
```

```text
input:           [8 6 5 2 3 0 0 0 1 8 6 9 5 6 9 7]
exclusive scan:  [ 0  8 14 19 21 24 24 24 24 25 33 39 48 53 59 68]
matches serial cumulative sum: True
n = 2^20: 40 parallel steps instead of 1048575 sequential additions
compacted (x > 5): [8 6 8 6 9 6 9 7]
```

Scan turns "where should each kept element go?" into a parallel computation, which is how GPUs filter, partition and sort (radix sort is a sequence of scans).

## Parallel sorting

- **Merge sort**: sort chunks in parallel, then merge pairwise (merges can also be parallelised).
- **Sample sort** (distributed): pick splitters from a sample, send each element to the rank owning its range (all-to-all), sort locally. Used for sorting terabytes across clusters.
- **Radix sort** on GPUs: scans per digit.
- **Bitonic sort**: a fixed network of compare-exchange steps, good for GPUs and small arrays.

## Choosing a pattern

Ask: Are the items independent (map, master–worker)? Is there a combination step (reduce, scan)? Do items depend on neighbours (stencil with halos)? Is access irregular (gather/scatter, needs care with locality and conflicts)? Then look for library implementations: NumPy/CuPy, Thrust/CUB on GPUs, Intel TBB, C++17 parallel algorithms (`std::reduce`, `std::inclusive_scan` with execution policies), MPI collectives (`MPI_Reduce`, `MPI_Scan`).

## Common mistakes

- **Sequential loops for running totals** without considering scan.
- **Non-associative operations** in parallel reductions.
- **Fine-grained tasks** in master–worker setups.
- **Ignoring irregular memory access costs** in gather/scatter.
- **Reimplementing** what libraries already provide.

## Try it

Each of 1,000 particles must be placed into one of 100 grid cells, and you want a single array with particles sorted by cell. Which patterns would you use in parallel?

Possible answer: map (compute each particle's cell index), a histogram/reduce (count particles per cell, with private histograms), an exclusive scan of the counts (start offset of each cell), then scatter (each particle writes to offset[cell] + its rank within the cell, obtained with atomics or a stable sort). This is counting sort, a common particle-in-cell and GPU pattern.

## Summary

- Most parallel code combines a few patterns: map, reduce, scan, stencil, gather/scatter, pipeline, fork–join, master–worker.
- Reductions and scans run in O(log n) parallel steps; Blelloch's scan is work-efficient and enables stream compaction and radix sort.
- Choose patterns by data dependencies, mind associativity, and prefer library implementations.

## Key terms

- **Map / reduce / scan:** Element-wise operation / combine all / running combination.
- **Associative operator:** One where grouping doesn't change the result.
- **Exclusive scan:** Prefix sums excluding the current element.
- **Stream compaction:** Keeping selected elements contiguously.
- **Sample sort:** A distributed sort using splitters.
