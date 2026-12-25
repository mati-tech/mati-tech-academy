---
title: "Case study: parallelising a heat simulation"
module: 6
position: 1
minutes: 45
objectives:
  - Parallelise a stencil code step by step
  - Measure and explain speed-ups
  - Choose between shared and distributed approaches
skills: [parallel-programming, parallel-performance-analysis, distributed-hpc-computing]
sources:
  - title: "Victor Eijkhout: Introduction to High Performance Scientific Computing"
    url: https://theartofhpc.com/
  - title: "LeVeque: Finite Difference Methods for Ordinary and Partial Differential Equations"
    url: https://faculty.washington.edu/rjl/fdmbook/
  - title: "OpenMP specifications"
    url: https://www.openmp.org/specifications/
---

## Why this matters

The 2-D heat equation is the "hello world" of scientific computing, and it has the same structure as weather, ocean, combustion and seismic codes: a grid, a stencil update each time step, boundary conditions, many steps. Taking it from a naive Python loop to a parallel compiled code shows, in one example, how much each technique in this course contributes, and where the limits are.

## The problem

Temperature `u` on a 2-D plate with fixed boundaries evolves as ∂u/∂t = α∇²u. With an explicit finite-difference scheme: `u_new[i,j] = u[i,j] + r (u[i+1,j] + u[i−1,j] + u[i,j+1] + u[i,j−1] − 4u[i,j])`, stable for `r ≤ 0.25`.

## Step by step

```python
import time, subprocess, pathlib, numpy as np

N, STEPS, r = 1024, 200, 0.24

def init(n):
    u = np.zeros((n, n)); u[n // 4: n // 2, n // 4: n // 2] = 100.0; return u   # a hot square

# 1. pure Python loops (on a 128x128 grid for 5 steps, then scaled; the full run would take minutes)
def python_steps(u, steps):
    n = len(u); u = u.tolist()
    for _ in range(steps):
        v = [row[:] for row in u]
        for i in range(1, n - 1):
            for j in range(1, n - 1):
                v[i][j] = u[i][j] + r * (u[i + 1][j] + u[i - 1][j] + u[i][j + 1] + u[i][j - 1] - 4 * u[i][j])
        u = v
    return u
t0 = time.perf_counter(); python_steps(init(128), 5); t_small = time.perf_counter() - t0
t_python = t_small * (N / 128) ** 2 * (STEPS / 5)

# 2. NumPy vectorised
def numpy_steps(u, steps):
    for _ in range(steps):
        u[1:-1, 1:-1] = u[1:-1, 1:-1] + r * (u[2:, 1:-1] + u[:-2, 1:-1] + u[1:-1, 2:] + u[1:-1, :-2] - 4 * u[1:-1, 1:-1])
    return u
t0 = time.perf_counter(); u_np = numpy_steps(init(N), STEPS); t_numpy = time.perf_counter() - t0

# 3-4. C, serial and OpenMP (two buffers swapped each step)
src = r'''
#include <stdio.h>
#include <stdlib.h>
#include <omp.h>
int main(int argc, char **argv) {
    int n = atoi(argv[1]), steps = atoi(argv[2]), threads = atoi(argv[3]); double r = 0.24;
    double *u = calloc((size_t)n * n, sizeof *u), *v = calloc((size_t)n * n, sizeof *v);
    for (int i = n / 4; i < n / 2; i++) for (int j = n / 4; j < n / 2; j++) u[i * n + j] = v[i * n + j] = 100.0;
    double t0 = omp_get_wtime();
    for (int s = 0; s < steps; s++) {
        #pragma omp parallel for num_threads(threads) schedule(static)
        for (int i = 1; i < n - 1; i++)
            for (int j = 1; j < n - 1; j++)
                v[i*n+j] = u[i*n+j] + r * (u[(i+1)*n+j] + u[(i-1)*n+j] + u[i*n+j+1] + u[i*n+j-1] - 4 * u[i*n+j]);
        double *t = u; u = v; v = t;
    }
    double t = omp_get_wtime() - t0, sum = 0;
    for (long k = 0; k < (long)n * n; k++) sum += u[k];
    printf("%.6f %.6f\n", t, sum);
    return 0;
}'''
pathlib.Path("/tmp/heat.c").write_text(src)
subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", "/tmp/heat.c", "-o", "/tmp/heat"], check=True)
def run_c(threads):
    best = None
    for _ in range(3):
        t, s = map(float, subprocess.run(["/tmp/heat", str(N), str(STEPS), str(threads)], capture_output=True, text=True).stdout.split())
        best = (t, s) if best is None or t < best[0] else best
    return best
(t_c1, sum_c1), (t_c2, sum_c2) = run_c(1), run_c(2)

print(f"grid {N}x{N}, {STEPS} steps")
for name, t in [("Python loops (estimated)", t_python), ("NumPy vectorised", t_numpy), ("C, 1 thread", t_c1), ("C + OpenMP, 2 threads", t_c2)]:
    print(f"{name:26} {t:8.3f} s   {t_python / t:7.0f}x vs Python")
print(f"\nOpenMP speed-up on 2 cores: {t_c1 / t_c2:.2f}x")
print(f"total heat, should agree: NumPy {u_np.sum():.4f}  C {sum_c1:.4f}  C+OpenMP {sum_c2:.4f}")
cells_per_s = (N - 2) ** 2 * STEPS / t_c2
print(f"throughput: {cells_per_s / 1e9:.2f} billion cell updates per second; "
      f"memory traffic about {cells_per_s * 16 / 1e9:.0f} GB/s at 16 bytes per update")
```

```text
grid 1024x1024, 200 steps
Python loops (estimated)     20.945 s         1x vs Python
NumPy vectorised              0.979 s        21x vs Python
C, 1 thread                   0.120 s       174x vs Python
C + OpenMP, 2 threads         0.079 s       266x vs Python

OpenMP speed-up on 2 cores: 1.53x
total heat, should agree: NumPy 6553600.0000  C 6553600.0000  C+OpenMP 6553600.0000
throughput: 2.66 billion cell updates per second; memory traffic about 43 GB/s at 16 bytes per update
```

The big jump comes from leaving the Python interpreter (NumPy about 20×, C nearly 200×), not from adding cores. OpenMP on two cores gives about 1.5×, not 2×. Notice the throughput: over 40 GB/s of stencil traffic, about three times the main-memory bandwidth measured in lesson 1.2. That's because the two 8 MB arrays fit in this server's unusually large shared L3 cache, so most accesses never reach main memory. The remaining gap to 2× comes from the two cores sharing that cache bandwidth, the cost of starting a parallel loop every time step, and noise from other tenants on the shared machine. On a grid too large for cache, the kernel becomes memory-bound (lesson 1.2) and extra cores help even less, which is what temporal blocking and GPUs address. The totals agree exactly: the parallel code computes the same answer.

## What next, and at what scale?

- **Single node, more cores**: OpenMP with first-touch initialisation, thread pinning, and **temporal blocking** (several time steps per cache tile) to beat the memory-bandwidth limit.
- **GPU**: a stencil is ideal: data stays on the device for all steps; expect about the GPU-to-CPU memory bandwidth ratio (around 10–20×).
- **Many nodes**: MPI domain decomposition with halo exchange (lesson 4.1), 2-D or 3-D blocks, overlap of communication and interior computation, parallel HDF5 output and checkpoints.
- **Algorithm**: an implicit scheme allows much larger time steps (fewer steps) but needs a parallel linear solver (multigrid, conjugate gradient), which changes the communication pattern (global reductions).

## Common mistakes

- **Parallelising the Python loop** instead of vectorising it first.
- **Updating in place** in C when the stencil needs old values (use two buffers).
- **Expecting linear speed-up** from a memory-bound kernel.
- **Not verifying** parallel results against the serial version.
- **Ignoring stability limits** (r > 0.25 blows up).

## Try it

For a 16,384 × 16,384 grid (2 GB per array in double precision), would you use one node or several? Explain.

Possible answer: two arrays need about 4 GB, which fits in one node's memory, so one node with OpenMP (or one GPU) is simplest and fastest per step. Use several nodes if the time-to-solution is too long (more total memory bandwidth across nodes), if many more variables or a 3-D grid push memory over one node, or to run bigger problems (weak scaling). With MPI, each of, say, 16 ranks would own a 4,096 × 4,096 block and exchange 4,096-value halos, a small fraction of its work.

## Summary

- The heat equation stencil goes from Python loops to NumPy to C to OpenMP; leaving the interpreter gives the largest gains.
- Memory-bound stencils scale with memory bandwidth, not core count; verify results against serial code.
- Next steps depend on scale: temporal blocking, GPUs, MPI domain decomposition, or better algorithms.

## Key terms

- **Explicit scheme:** Computing the new state directly from the old one.
- **Stability condition:** A limit on the time step for explicit schemes.
- **Double buffering:** Using two arrays and swapping them each step.
- **Temporal blocking:** Performing several time steps on a tile while it's in cache.
- **Throughput:** Work done per unit time (cell updates per second).
