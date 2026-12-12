---
title: The memory hierarchy and caches
module: 5
position: 1
minutes: 30
objectives:
  - Describe the memory hierarchy from registers to storage
  - Explain caches, cache lines and the two kinds of locality
  - Measure the effect of access patterns on speed
  - Write cache-friendly code
skills: [cpu-architecture]
sources:
  - title: "Bryant and O'Hallaron: CS:APP, Chapter 6 (The memory hierarchy)"
    url: https://csapp.cs.cmu.edu/
  - title: "Ulrich Drepper: What Every Programmer Should Know About Memory"
    url: https://people.freebsd.org/~lstewart/articles/cpumemory.pdf
---

## Why this matters

A modern CPU can do several operations per nanosecond, but fetching data from main memory takes around 100 nanoseconds. Without caches, processors would spend almost all their time waiting. Caches work well only if your code accesses memory in friendly patterns, and the difference between friendly and unfriendly code can be ten times or more, with exactly the same instructions.

## The memory hierarchy

| Level | Typical size | Typical latency |
| --- | --- | --- |
| Registers | Hundreds of bytes | Under 1 ns |
| L1 cache (per core) | 32–64 KB data | About 1 ns (a few cycles) |
| L2 cache (per core) | 256 KB – 2 MB | About 3–5 ns |
| L3 cache (shared) | Several MB to over 100 MB | About 10–20 ns |
| Main memory (RAM) | Gigabytes | About 50–100 ns |
| SSD | Hundreds of GB to TB | About 10–100 µs |

(Figures vary widely between processors; the orders of magnitude are what matter.) Each level is bigger and slower than the one above. `lscpu` on Linux shows your cache sizes.

## Caches and cache lines

A **cache** keeps copies of recently used memory close to the core. Data moves between memory and cache in **cache lines**, typically **64 bytes**. Reading one `int` brings its 15 neighbours along for free.

Caches exploit **locality**:

- **Spatial locality:** if you use an address, you'll probably use nearby addresses soon (array elements in order).
- **Temporal locality:** if you use something, you'll probably use it again soon (a loop counter, a small lookup table).

A **cache hit** finds data in the cache; a **cache miss** has to fetch it from a slower level. Hardware **prefetchers** detect regular patterns (like stepping through an array) and fetch lines before they're needed.

## Measuring it

A C program sums a 4096 × 4096 array of `int` (64 MB) twice: row by row (consecutive addresses), and column by column (jumping 16 KB between accesses):

```c
// file: cache.c
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define N 4096

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

int main(void) {
    int *m = malloc(sizeof(int) * N * N);
    for (long i = 0; i < (long)N * N; i++) m[i] = i & 7;
    long s = 0;

    double t = now();
    for (int r = 0; r < N; r++)
        for (int c = 0; c < N; c++) s += m[(long)r * N + c];     /* row by row */
    double row = now() - t;

    t = now();
    for (int c = 0; c < N; c++)
        for (int r = 0; r < N; r++) s += m[(long)r * N + c];     /* column by column */
    double col = now() - t;

    printf("row by row:       %.3f s\ncolumn by column: %.3f s\n(checksum %ld)\n", row, col, s);
    free(m);
    return 0;
}
```

Output on one test machine (yours will differ, but the ratio is usually large):

```text
row by row:       0.012 s
column by column: 0.169 s
(checksum 117440512)
```

Same number of additions, same data, yet the column order is many times slower: each access lands in a different cache line, so nearly every access is a miss, and the prefetcher can't hide it.

## Cache-friendly code

- **Traverse arrays in memory order.** C stores 2-D arrays row by row ("row-major"), so the inner loop should run over the last index.
- **Prefer arrays to linked structures** when you iterate: a linked list scatters nodes across memory, so each step can be a miss.
- **Keep hot data small and together**: put fields used together in the same struct; consider "structure of arrays" layouts for large data sets.
- **Block (tile) algorithms** such as matrix multiplication to work on pieces that fit in cache.
- **Measure** with tools such as `perf stat -e cache-misses ./prog` rather than guessing.

On multi-core systems, cores keep their caches **coherent**; two threads repeatedly writing different variables that share one cache line slow each other down (**false sharing**).

## Common mistakes

- **Column-major loops over row-major arrays.**
- **Assuming big-O is the whole story**: an O(n) list traversal can be much slower than an O(n) array traversal.
- **Benchmarking once**: repeat measurements, and compile with optimisation.

## Try it

1. Swap the loops in a function that sums a `double grid[1000][1000]` by columns so it runs in memory order. Which index should be in the inner loop?
2. An `int` array of 1,000,000 elements is read sequentially. With 64-byte lines, roughly how many cache lines are brought in?

Possible answers: 1. The column index (the last index) should be in the inner loop: `for (r…) for (c…) sum += grid[r][c];`. 2. 4,000,000 bytes / 64 = 62,500 lines (one miss per 16 elements, and prefetching hides much of even that).

## Summary

- Registers, L1/L2/L3 caches, RAM and storage form a hierarchy: each level bigger and slower.
- Data moves in 64-byte cache lines; spatial and temporal locality make caches effective.
- Access patterns can change speed by an order of magnitude with identical instructions.
- Traverse in memory order, prefer contiguous data, keep hot data together, and measure.

## Key terms

- **Cache:** A small, fast memory holding copies of recently used data.
- **Cache line:** The unit of transfer between memory and cache (typically 64 bytes).
- **Locality:** The tendency to reuse data (temporal) or nearby data (spatial).
- **Cache miss:** An access that must fetch data from a slower level.
- **Prefetcher:** Hardware that loads data before it's requested.
- **False sharing:** Threads slowing each other by writing different data on the same cache line.
