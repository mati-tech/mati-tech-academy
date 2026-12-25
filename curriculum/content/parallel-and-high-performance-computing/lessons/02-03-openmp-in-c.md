---
title: OpenMP in C
module: 2
position: 3
minutes: 40
objectives:
  - Parallelise loops with OpenMP
  - Use reductions and private variables
  - Control threads and scheduling
skills: [parallel-programming]
sources:
  - title: "OpenMP specifications"
    url: https://www.openmp.org/specifications/
  - title: "Tim Mattson: Introduction to OpenMP (tutorial)"
    url: https://www.openmp.org/resources/tutorials-articles/
  - title: "LLNL HPC tutorials: OpenMP"
    url: https://hpc-tutorials.llnl.gov/openmp/
---

## Why this matters

OpenMP is the standard way to use all the cores of a node from C, C++ and Fortran. Most large scientific codes (weather, chemistry, engineering) combine OpenMP inside nodes with MPI between nodes. Its appeal is incremental parallelism: add a directive above a loop, recompile with `-fopenmp`, and the loop runs on many threads, while the code still compiles and runs serially without OpenMP.

## The basics

```c
#pragma omp parallel for                 // split loop iterations among threads
for (int i = 0; i < n; i++) y[i] = a * x[i] + y[i];
```

- Threads are created in a **parallel region**; `omp_get_thread_num()` and `omp_get_num_threads()` identify them.
- Variables declared outside the region are **shared** by default; the loop index and variables declared inside are **private**.
- **Reductions** combine per-thread partial results safely: `reduction(+:sum)`.
- Set the number of threads with `OMP_NUM_THREADS` or `num_threads(...)`; pin threads with `OMP_PROC_BIND=close` and `OMP_PLACES=cores`.

## Example: integrating π with a reduction

π = ∫₀¹ 4 / (1 + x²) dx, computed with the midpoint rule over many intervals:

```python
import subprocess, pathlib, os
src = r'''
#include <stdio.h>
#include <omp.h>
int main(void) {
    const long n = 400000000;
    const double h = 1.0 / n;
    for (int threads = 1; threads <= 2; threads++) {
        double t0 = omp_get_wtime(), sum = 0.0;
        #pragma omp parallel for num_threads(threads) reduction(+:sum)
        for (long i = 0; i < n; i++) {
            double x = (i + 0.5) * h;
            sum += 4.0 / (1.0 + x * x);
        }
        double t = omp_get_wtime() - t0;
        printf("threads %d: pi = %.12f  time %.3f s\n", threads, sum * h, t);
    }
    /* the same loop WITHOUT the reduction clause has a data race */
    double racy = 0.0;
    #pragma omp parallel for num_threads(2)
    for (long i = 0; i < n / 10; i++) { double x = (i + 0.5) * (10.0 / n); racy += 4.0 / (1.0 + x * x); }
    printf("without reduction (race): pi = %.12f  <- wrong\n", racy * (10.0 / n));
    return 0;
}'''
pathlib.Path("/tmp/pi_omp.c").write_text(src)
subprocess.run(["gcc", "-O2", "-fopenmp", "/tmp/pi_omp.c", "-o", "/tmp/pi_omp"], check=True)
print(subprocess.run(["/tmp/pi_omp"], capture_output=True, text=True).stdout)
```

```text
threads 1: pi = 3.141592653590  time 0.428 s
threads 2: pi = 3.141592653590  time 0.215 s
without reduction (race): pi = 1.854590436003  <- wrong
```

With the reduction, each thread sums its share privately and OpenMP adds the partial sums at the end: correct and nearly twice as fast on 2 cores. Without it, both threads read and write the shared `racy` variable at the same time, and updates are lost: a **data race** (lesson 3.1). The race gives a wrong answer and may differ every run.

## More constructs

| Construct | Purpose |
|---|---|
| `private(x)`, `firstprivate(x)`, `lastprivate(x)` | Per-thread copies (uninitialised, initialised, copied back) |
| `schedule(static | dynamic, chunk | guided)` | How iterations are distributed (lesson 3.3) |
| `collapse(2)` | Parallelise nested loops together |
| `#pragma omp critical`, `atomic` | Protect updates to shared data |
| `#pragma omp single`, `master`/`masked` | Run a block on one thread |
| `#pragma omp barrier` | Wait for all threads |
| `#pragma omp task`, `taskwait` | Parallelise irregular and recursive work |
| `#pragma omp simd` | Ask for vectorisation of a loop |
| `#pragma omp target` | Offload to GPUs (OpenMP 4.5+) |

## Checking correctness

Compare results with the serial version (allowing for floating-point reordering differences: parallel sums add in a different order, so the last digits may change). Use tools such as ThreadSanitizer (`-fsanitize=thread`) or Intel Inspector to detect races.

## Common mistakes

- **Missing reductions** on accumulated variables.
- **Shared temporaries** that should be private.
- **Parallelising loops with dependencies** between iterations.
- **Too many threads** (more than cores) or unpinned threads.
- **Expecting bit-identical floating-point results** across thread counts.

## Try it

Parallelise this loop correctly: `for (i = 0; i < n; i++) { t = a[i] * b[i]; if (t > max) max = t; }`.

Possible answer: `#pragma omp parallel for reduction(max:max) private(t)` (or declare `double t` inside the loop so it's private automatically). The `max` reduction (OpenMP 3.1+) gives each thread its own maximum and combines them.

## Summary

- OpenMP parallelises loops and regions in C, C++ and Fortran with directives; variables are shared by default, loop indices private.
- Use reductions for accumulations, private variables for temporaries, and control thread counts and pinning.
- Check results against serial code, accept rounding-order differences, and use race detectors.

## Key terms

- **OpenMP:** A directive-based API for shared-memory parallelism.
- **Parallel region:** Code executed by a team of threads.
- **Shared / private variable:** One copy for all threads / one per thread.
- **Reduction:** Combining per-thread partial results with an operator.
- **Data race:** Concurrent unsynchronised access where at least one is a write.
