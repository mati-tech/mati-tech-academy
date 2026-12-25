---
title: Load balancing and scheduling
module: 3
position: 3
minutes: 35
objectives:
  - Detect load imbalance
  - Choose static, dynamic and guided schedules
  - Use task-based parallelism
skills: [parallel-programming, parallel-performance-analysis]
sources:
  - title: "OpenMP specifications: loop scheduling and tasks"
    url: https://www.openmp.org/specifications/
  - title: "Blumofe and Leiserson (1999): Scheduling multithreaded computations by work stealing"
    url: https://dl.acm.org/doi/10.1145/324133.324234
  - title: "LLNL HPC tutorials: OpenMP scheduling"
    url: https://hpc-tutorials.llnl.gov/openmp/
---

## Why this matters

A parallel step finishes only when its slowest worker does. If one thread gets twice as much work as the others, half the machine sits idle for half the time. Real workloads are uneven: Mandelbrot pixels inside the set cost far more than those outside; adaptive meshes refine some regions; particles cluster; some files are bigger. Balancing load is often the difference between 50% and 95% parallel efficiency.

## Measuring imbalance

**Load imbalance** = max work / average work (1.0 is perfect). Profilers show per-thread busy and idle times; a quick check is to time each thread's share.

## Scheduling options in OpenMP

| Schedule | How iterations are assigned | Good for |
|---|---|---|
| `static` (default) | Equal contiguous blocks, decided up front | Uniform work; lowest overhead, best locality |
| `static, c` | Chunks of c handed out round-robin | Mildly uneven work with a pattern |
| `dynamic, c` | Threads grab chunks of c when they finish | Unpredictable costs |
| `guided, c` | Large chunks first, shrinking towards c | Uneven work with less overhead than dynamic |
| `auto` / `runtime` | Implementation or `OMP_SCHEDULE` decides | Experiments |

A triangular workload (iteration i costs about i units) shows the difference:

```python
import subprocess, pathlib
src = r'''
#include <stdio.h>
#include <math.h>
#include <omp.h>
#define N 20000
double work(int i) { double s = 0; for (int k = 0; k < i; k++) s += sin(k * 1e-3) * cos(i * 1e-3); return s; }
int main(void) {
    const char *names[] = {"serial", "static", "static,1", "dynamic,64", "guided,16"};
    double serial_t = 0;
    for (int m = 0; m < 5; m++) {
        double busy[2] = {0, 0}, total = 0, t0 = omp_get_wtime();
        if (m == 0) { for (int i = 0; i < N; i++) total += work(i); }
        else {
            #pragma omp parallel num_threads(2) reduction(+:total)
            {
                int t = omp_get_thread_num(); double b0 = omp_get_wtime();
                if (m == 1) {
                    #pragma omp for schedule(static) nowait
                    for (int i = 0; i < N; i++) total += work(i);
                } else if (m == 2) {
                    #pragma omp for schedule(static, 1) nowait
                    for (int i = 0; i < N; i++) total += work(i);
                } else if (m == 3) {
                    #pragma omp for schedule(dynamic, 64) nowait
                    for (int i = 0; i < N; i++) total += work(i);
                } else {
                    #pragma omp for schedule(guided, 16) nowait
                    for (int i = 0; i < N; i++) total += work(i);
                }
                busy[t] = omp_get_wtime() - b0;
            }
        }
        double t = omp_get_wtime() - t0;
        if (m == 0) { serial_t = t; printf("%-11s %.3f s  (checksum %.3f)\n", names[m], t, total); continue; }
        double mx = busy[0] > busy[1] ? busy[0] : busy[1], avg = (busy[0] + busy[1]) / 2;
        printf("%-11s %.3f s  speed-up %.2f  thread busy %.2f / %.2f s  imbalance %.2f  (checksum %.3f)\n",
               names[m], t, serial_t / t, busy[0], busy[1], mx / avg, total);
    }
    return 0;
}'''
pathlib.Path("/tmp/sched.c").write_text(src)
subprocess.run(["gcc", "-O2", "-fopenmp", "/tmp/sched.c", "-o", "/tmp/sched", "-lm"], check=True)
runs = [subprocess.run(["/tmp/sched"], capture_output=True, text=True).stdout.splitlines() for _ in range(5)]
best = [min(lines, key=lambda l: float(l.split()[1])) for lines in zip(*runs)]   # fastest of 5 runs per schedule
serial = float(best[0].split()[1])
for line in best:
    name, t = line.split()[0], float(line.split()[1])
    rest = line.split("thread busy")[1].split("(")[0].strip() if "busy" in line else ""
    print(f"{name:11} best of 5: {t:.3f} s  speed-up {serial / t:4.2f}  " + (f"busy {rest}" if rest else ""))
```

```text
serial      best of 5: 1.264 s  speed-up 1.00  
static      best of 5: 0.977 s  speed-up 1.29  busy 0.29 / 0.98 s  imbalance 1.54
static,1    best of 5: 0.635 s  speed-up 1.99  busy 0.63 / 0.63 s  imbalance 1.00
dynamic,64  best of 5: 0.636 s  speed-up 1.99  busy 0.63 / 0.64 s  imbalance 1.00
guided,16   best of 5: 0.634 s  speed-up 1.99  busy 0.63 / 0.63 s  imbalance 1.00
```

Shared cloud machines are noisy (the second core is sometimes busy with other tenants' work), so the script keeps the fastest of five runs per schedule. With plain `static`, thread 1 gets the expensive second half (three times the work units of thread 0, and here more than twice the time), so the speed-up is far from 2. Interleaving (`static,1`), `dynamic` and `guided` balance the load and approach 2× on this 2-core machine. On real code, test schedules and chunk sizes: dynamic scheduling costs a little synchronisation per chunk and can hurt cache locality.

## Tasks and work stealing

For irregular or recursive work (tree traversals, adaptive refinement, divide-and-conquer), loops don't fit. **Task-based** parallelism creates tasks dynamically and lets a runtime schedule them:

```c
int fib(int n) {                         // illustrative recursive task parallelism
    if (n < 25) return fib_serial(n);    // cut-off: small tasks run serially
    int a, b;
    #pragma omp task shared(a)
    a = fib(n - 1);
    b = fib(n - 2);
    #pragma omp taskwait
    return a + b;
}
```

Runtimes (OpenMP tasks, Intel TBB, Cilk, Rust's Rayon, Java's ForkJoinPool) use **work stealing**: idle threads steal tasks from busy threads' queues, balancing load automatically. The cut-off avoids creating millions of tiny tasks.

## Across nodes

In distributed codes, imbalance comes from uneven domain decomposition. Approaches: weight partitions by estimated cost (graph partitioners like METIS, space-filling curves), repartition dynamically as work moves (particles, adaptive meshes), or use a master–worker scheme for independent tasks.

## Common mistakes

- **Default static schedules for uneven work.**
- **Chunk sizes too small** (overhead) or too large (imbalance).
- **No cut-off** in recursive tasks.
- **Measuring only total time**, never per-thread time.
- **Balancing compute but not memory or I/O.**

## Try it

You render a 4K image where the sky (top third) is cheap and a forest (bottom) is expensive per pixel, using `#pragma omp parallel for` over rows on 16 threads. What would you change?

Possible answer: static scheduling gives the top-third threads little work and the bottom ones a lot. Use `schedule(dynamic, 4)` or `guided` over rows (or tiles of e.g. 32 × 32 pixels to improve locality), so threads that finish cheap rows take more; measure per-thread time to confirm imbalance drops close to 1.0.

## Summary

- Parallel steps wait for the slowest worker; measure imbalance as max over average work per thread.
- Choose OpenMP schedules by workload: static for uniform, interleaved, dynamic or guided for uneven, tuning chunk sizes.
- Use tasks with work stealing and cut-offs for irregular work, and cost-aware partitioning across nodes.

## Key terms

- **Load imbalance:** Uneven distribution of work among workers.
- **Static / dynamic / guided scheduling:** Fixed, on-demand and shrinking-chunk assignment of iterations.
- **Chunk size:** Number of iterations assigned at once.
- **Task parallelism:** Dynamically created units of work.
- **Work stealing:** Idle threads taking tasks from others' queues.
