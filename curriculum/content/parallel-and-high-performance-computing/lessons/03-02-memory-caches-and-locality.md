---
title: Memory, caches and locality
module: 3
position: 2
minutes: 40
objectives:
  - Exploit spatial and temporal locality
  - Block loops for cache reuse
  - Avoid false sharing
skills: [parallel-performance-analysis, parallel-programming]
sources:
  - title: "Ulrich Drepper: What every programmer should know about memory"
    url: https://people.freebsd.org/~lstewart/articles/cpumemory.pdf
  - title: "Goto and van de Geijn (2008): Anatomy of high-performance matrix multiplication"
    url: https://dl.acm.org/doi/10.1145/1356052.1356053
  - title: "Intel: Avoiding and identifying false sharing among threads"
    url: https://www.intel.com/content/www/us/en/developer/articles/technical/avoiding-and-identifying-false-sharing-among-threads.html
---

## Why this matters

The same computation can run ten times faster or slower depending only on the order in which it touches memory. Caches reward programs that use data close together (**spatial locality**) and reuse data soon (**temporal locality**). In parallel programs, cores also interfere through caches: two threads writing different variables that happen to share a cache line slow each other down (**false sharing**). These effects often matter more than the number of cores.

## Spatial locality: traversal order

C and NumPy store 2-D arrays **row-major** (rows contiguous); Fortran, MATLAB and Julia are column-major. Traversing along the contiguous dimension uses every byte of each 64-byte cache line; traversing across it wastes most of each line.

```python
import subprocess, pathlib
src = r'''
#include <stdio.h>
#include <stdlib.h>
#include <omp.h>
#define N 4096
static double a[N][N], b[N][N];
int main(void) {
    for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) a[i][j] = i + j;
    double t0 = omp_get_wtime(), s = 0;
    for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) s += a[i][j];          /* row by row */
    double t_row = omp_get_wtime() - t0;
    t0 = omp_get_wtime(); double s2 = 0;
    for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) s2 += a[i][j];         /* column by column */
    double t_col = omp_get_wtime() - t0;
    printf("sum row-wise %.3f s, column-wise %.3f s (%.1fx slower), equal: %d\n", t_row, t_col, t_col / t_row, s == s2);

    /* transpose: naive versus blocked (tiles that fit in cache) */
    t0 = omp_get_wtime();
    for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) b[j][i] = a[i][j];
    double t_naive = omp_get_wtime() - t0;
    double chk1 = 0; for (int i = 0; i < N; i++) chk1 += b[i][(i * 7) % N];
    const int T = 32;
    t0 = omp_get_wtime();
    for (int ii = 0; ii < N; ii += T) for (int jj = 0; jj < N; jj += T)
        for (int i = ii; i < ii + T; i++) for (int j = jj; j < jj + T; j++) b[j][i] = a[i][j];
    double t_block = omp_get_wtime() - t0;
    double chk2 = 0; for (int i = 0; i < N; i++) chk2 += b[i][(i * 7) % N];
    printf("transpose naive %.3f s, blocked %.3f s (%.1fx faster), same result: %d\n", t_naive, t_block, t_naive / t_block, chk1 == chk2);
    return 0;
}'''
pathlib.Path("/tmp/locality.c").write_text(src)
subprocess.run(["gcc", "-O2", "-fopenmp", "/tmp/locality.c", "-o", "/tmp/locality"], check=True)
print(subprocess.run(["/tmp/locality"], capture_output=True, text=True).stdout)
```

```text
sum row-wise 0.033 s, column-wise 0.179 s (5.4x slower), equal: 1
transpose naive 0.232 s, blocked 0.084 s (2.7x faster), same result: 1
```

Column-wise traversal of a row-major array is several times slower even though it performs the same additions. Transposing must read one array along rows and write the other along columns; **blocking** (tiling) processes small tiles that stay in cache, so both accesses get reused lines.

## Temporal locality and blocking

Matrix multiplication `C = A B` naively streams whole rows and columns from memory for each element. Blocking splits the matrices into tiles that fit in cache and reuses each tile many times; optimised BLAS libraries (OpenBLAS, MKL, BLIS) add register blocking and SIMD, which is why `A @ B` in NumPy reaches tens of GFLOP/s even on small machines (lesson 1.2), while a naive triple loop in C reaches a small fraction of that. Rule: **use tuned libraries** for standard kernels; apply blocking yourself to stencils and custom loops.

Other locality techniques: **loop fusion** (do several operations in one pass), **loop interchange** (put the contiguous index innermost), **structure of arrays** (lesson 2.1), and keeping working sets small.

## False sharing

When threads write to *different* variables in the *same* cache line, the line bounces between cores as if they shared data:

```python
import subprocess, pathlib
src = r'''
#include <stdio.h>
#include <omp.h>
#define ITERS 200000000L
struct padded { long v; char pad[56]; };          /* 64 bytes: one counter per cache line */
int main(void) {
    volatile long packed[2] = {0, 0};
    volatile struct padded spread[2] = {{0}, {0}};
    double t0 = omp_get_wtime();
    #pragma omp parallel num_threads(2)
    { int t = omp_get_thread_num(); for (long i = 0; i < ITERS; i++) packed[t]++; }
    double t_packed = omp_get_wtime() - t0;
    t0 = omp_get_wtime();
    #pragma omp parallel num_threads(2)
    { int t = omp_get_thread_num(); for (long i = 0; i < ITERS; i++) spread[t].v++; }
    double t_spread = omp_get_wtime() - t0;
    printf("counters in the same cache line: %.2f s\ncounters padded to separate lines: %.2f s (%.1fx faster)\n",
           t_packed, t_spread, t_packed / t_spread);
    return 0;
}'''
pathlib.Path("/tmp/false_sharing.c").write_text(src)
subprocess.run(["gcc", "-O2", "-fopenmp", "/tmp/false_sharing.c", "-o", "/tmp/false_sharing"], check=True)
print(subprocess.run(["/tmp/false_sharing"], capture_output=True, text=True).stdout)
```

```text
counters in the same cache line: 0.41 s
counters padded to separate lines: 0.05 s (7.7x faster)
```

Each thread only touches its own counter, so there's no race, yet sharing a cache line makes the loop much slower. Fixes: pad or align per-thread data to 64 bytes, use thread-local variables and combine at the end, or partition arrays in large contiguous chunks per thread.

## Common mistakes

- **Wrong loop order** for the language's memory layout.
- **Writing your own matrix multiply** instead of using BLAS.
- **Per-thread counters in a shared array** (false sharing).
- **Many passes over large arrays** where one fused pass would do.
- **Ignoring NUMA**: initialise data with the threads that will use it ("first touch").

## Try it

A Fortran programmer ports a stencil to C, keeping `for j ... for i ... u[i][j]` loop order. What happens and how do you fix it?

Possible answer: Fortran is column-major so `i` innermost was contiguous; in row-major C, `u[i][j]` with `i` innermost strides across rows, wasting cache lines and preventing vectorisation, so it will be several times slower. Swap the loops (`for i ... for j ...`) so the last index is innermost, or store the array transposed.

## Summary

- Traverse arrays along their contiguous dimension (row-major in C/NumPy, column-major in Fortran); spatial locality can change speed several-fold.
- Block (tile) loops for temporal locality and use tuned libraries for standard kernels like matrix multiplication.
- Avoid false sharing by padding per-thread data or using thread-local accumulators; consider NUMA first-touch placement.

## Key terms

- **Spatial locality:** Using data stored close together.
- **Temporal locality:** Reusing the same data soon.
- **Row-major / column-major:** Storing rows / columns contiguously.
- **Blocking (tiling):** Restructuring loops to work on cache-sized pieces.
- **False sharing:** Threads slowing each other by writing different data in the same cache line.
- **First touch:** NUMA policy placing memory on the node of the thread that first writes it.
