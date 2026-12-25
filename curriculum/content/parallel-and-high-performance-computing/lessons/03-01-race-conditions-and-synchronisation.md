---
title: Race conditions and synchronisation
module: 3
position: 1
minutes: 40
objectives:
  - Recognise data races
  - Use atomics, critical sections and reductions
  - Avoid deadlocks
skills: [parallel-programming]
sources:
  - title: "Clang ThreadSanitizer documentation"
    url: https://clang.llvm.org/docs/ThreadSanitizer.html
  - title: "Maurice Herlihy and Nir Shavit: The Art of Multiprocessor Programming"
    url: https://www.elsevier.com/books/the-art-of-multiprocessor-programming/herlihy/978-0-12-415950-1
  - title: "OpenMP specifications: synchronisation constructs"
    url: https://www.openmp.org/specifications/
---

## Why this matters

Parallel bugs are among the hardest to find: a program works on your laptop and gives wrong answers on the cluster, or fails once in a thousand runs. The Therac-25 radiation therapy accidents in the 1980s involved race conditions in control software; the 2003 North American blackout was worsened by a race condition in alarm software. In scientific computing, a race can silently corrupt results that end up in a paper. Knowing how races happen and how to synchronise correctly, without destroying performance, is essential.

## What a data race is

A **data race** occurs when two threads access the same memory location concurrently, at least one access is a write, and there's no synchronisation ordering them. `count += 1` is really *read, add, write*; if two threads interleave, one update is lost. In C and C++, a data race is undefined behaviour.

## Tools for synchronisation

| Tool | Use | Cost |
|---|---|---|
| **Reduction** | Combine per-thread partial results | Very low |
| **Atomic** operation | Single updates of one variable (`#pragma omp atomic`, `std::atomic`) | Low to moderate under contention |
| **Critical section / mutex** | Protect a block touching shared data | High under contention |
| **Barrier** | All threads wait at a point | Cost of the slowest thread |
| **Private copies + merge** | Each thread builds its own structure, merged at the end | Low, more memory |

Comparing them on a histogram (counting values into 16 bins):

```python
import subprocess, pathlib
src = r'''
#include <stdio.h>
#include <stdlib.h>
#include <omp.h>
#define N 50000000
#define B 16
int main(void) {
    unsigned *data = malloc(N * sizeof *data);
    for (long i = 0; i < N; i++) data[i] = (unsigned)(i * 2654435761u) >> 28;   /* values 0..15 */
    long ref[B] = {0}; for (long i = 0; i < N; i++) ref[data[i]]++;
    const char *names[] = {"serial", "racy (no sync)", "atomic", "critical", "private + merge"};
    for (int m = 0; m < 5; m++) {
        long h[B] = {0}; double t0 = omp_get_wtime();
        if (m == 0) { for (long i = 0; i < N; i++) h[data[i]]++; }
        else if (m == 1) {
            #pragma omp parallel for num_threads(2)
            for (long i = 0; i < N; i++) h[data[i]]++;
        } else if (m == 2) {
            #pragma omp parallel for num_threads(2)
            for (long i = 0; i < N; i++) {
                #pragma omp atomic
                h[data[i]]++;
            }
        } else if (m == 3) {
            #pragma omp parallel for num_threads(2)
            for (long i = 0; i < N / 10; i++) {          /* a tenth of the data: critical is slow */
                #pragma omp critical
                h[data[i]]++;
            }
        } else {
            #pragma omp parallel num_threads(2)
            {
                long local[B] = {0};
                #pragma omp for
                for (long i = 0; i < N; i++) local[data[i]]++;
                for (int b = 0; b < B; b++) {
                    #pragma omp atomic
                    h[b] += local[b];
                }
            }
        }
        double t = omp_get_wtime() - t0; long total = 0, wrong = 0;
        for (int b = 0; b < B; b++) { total += h[b]; if (m != 3 && h[b] != ref[b]) wrong++; }
        if (m == 3) t *= 10;                               /* scale to full size for comparison */
        printf("%-16s %7.3f s  counted %9ld  %s\n", names[m], t, m == 3 ? total * 10 : total,
               m == 3 ? "(estimated for full data)" : wrong ? "WRONG" : "correct");
    }
    free(data); return 0;
}'''
pathlib.Path("/tmp/hist.c").write_text(src)
subprocess.run(["gcc", "-O2", "-fopenmp", "/tmp/hist.c", "-o", "/tmp/hist"], check=True)
print(subprocess.run(["/tmp/hist"], capture_output=True, text=True).stdout)
```

```text
serial             0.037 s  counted  50000000  correct
racy (no sync)     1.042 s  counted  37656645  WRONG
atomic             2.386 s  counted  50000000  correct
critical           7.490 s  counted  50000000  (estimated for full data)
private + merge    0.024 s  counted  50000000  correct
```

The racy version loses about a quarter of the counts, and it's also far *slower* than serial (1.0 s versus 0.04 s): the 16 counters share one or two cache lines, which bounce between the cores on every update. Atomics are correct but slower still, because both threads constantly fight over the same 16 counters (each atomic update forces the cache line to move between cores). A critical section is far slower still. Private histograms merged at the end are correct *and* the fastest: the general lesson is to **avoid sharing** rather than synchronise it.

## Deadlocks and other hazards

- **Deadlock**: thread A holds lock 1 and waits for lock 2 while B holds lock 2 and waits for lock 1. Avoid by always acquiring locks in the same order, holding locks briefly, or using lock-free designs. MPI programs deadlock too: two ranks both blocking in `MPI_Send` to each other with large messages (lesson 4.1).
- **Livelock and starvation**: threads keep reacting to each other without progress, or one never gets the lock.
- **Memory ordering**: without synchronisation, compilers and CPUs may reorder memory operations; use atomics with proper memory order, not `volatile`, for signalling between threads.

## Finding races

- **ThreadSanitizer** (`-fsanitize=thread` in GCC and Clang) detects races at run time (slower execution).
- **Intel Inspector**, **Helgrind** (Valgrind) and **Archer** (for OpenMP).
- Run tests with different thread counts and repeated runs; compare with serial results.

## Common mistakes

- **Shared accumulators without reductions.**
- **Locks around everything**, destroying performance.
- **Atomics on a hot shared variable** in an inner loop.
- **Inconsistent lock order** causing deadlocks.
- **Testing only with one or two threads.**

## Try it

Threads append results to a shared list protected by a mutex, and the program scales poorly beyond 4 threads. Suggest a better design.

Possible answer: give each thread its own private list (or buffer), let it append without locking, and concatenate the lists after the parallel region (or have each thread write into a preallocated slice of a shared array at known offsets). This removes contention entirely; if results must be ordered, sort or place them by index afterwards.

## Summary

- Data races occur when threads access shared data concurrently without synchronisation and at least one writes; results become wrong and unpredictable.
- Prefer reductions and private data merged at the end; use atomics and critical sections sparingly; avoid contention on hot variables.
- Prevent deadlocks with consistent lock ordering, and find races with ThreadSanitizer and similar tools.

## Key terms

- **Race condition:** Behaviour depending on the timing of concurrent operations.
- **Atomic operation:** An indivisible read-modify-write.
- **Critical section:** Code only one thread may execute at a time.
- **Mutex:** A mutual exclusion lock.
- **Deadlock:** Threads waiting for each other forever.
- **Contention:** Threads competing for the same resource.
