---
title: Pipelines and branch prediction
module: 5
position: 2
minutes: 30
objectives:
  - Explain instruction pipelining and why it speeds up execution
  - Describe data, control and structural hazards
  - Explain branch prediction and the cost of mispredictions
  - Recognise when branch-free code helps
skills: [cpu-architecture]
sources:
  - title: "Bryant and O'Hallaron: CS:APP, Chapter 4 (Processor architecture) and 5 (Optimizing program performance)"
    url: https://csapp.cs.cmu.edu/
  - title: "Agner Fog: Optimization manuals (microarchitecture)"
    url: https://www.agner.org/optimize/
  - title: "GCC manual: Optimize options (-fif-conversion)"
    url: https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html
---

## Why this matters

Processors don't execute one instruction at a time from start to finish; they overlap many. That's why a modern core can complete several instructions per clock cycle. But the overlap breaks down when the CPU guesses wrong about which way a branch goes. Understanding this explains surprising benchmarks, like the same loop running much faster on sorted data.

## Pipelining

Think of a laundry: wash, dry, fold. Instead of finishing one load before starting the next, you start washing load 2 while load 1 dries. A processor **pipeline** does the same with stages such as fetch, decode, execute, memory access and write-back. With 5 stages, up to 5 instructions are in progress at once, and ideally one finishes every cycle.

Modern x86 cores go much further: they are **superscalar** (several pipelines, issuing multiple instructions per cycle) and **out-of-order** (executing instructions whose inputs are ready, ahead of earlier ones that are waiting, while keeping the results in program order).

## Hazards

Things that stop the pipeline flowing:

- **Data hazards:** an instruction needs a result that isn't ready yet (`add rax, rbx` then `imul rcx, rax`). Hardware forwards results between stages and reorders work around delays, but long dependency chains still limit speed.
- **Control hazards:** at a conditional jump, the CPU doesn't yet know which instruction comes next.
- **Structural hazards:** two instructions need the same hardware unit at once.

## Branch prediction

To avoid waiting at every branch, the CPU **predicts** the outcome and **speculatively** executes along the predicted path. If it guessed right, no time is lost. If it guessed wrong, the speculative work is thrown away and the pipeline restarts from the right path: a **misprediction** costs roughly 15–20 cycles on modern cores.

Predictors learn patterns: a loop branch that's taken 999 times and not taken once is predicted almost perfectly. A branch that depends on random data is right only about half the time.

## Measuring it

This program sums the elements ≥ 128 in 10 million random values between 0 and 255, first in random order, then after sorting. The work is identical; only the branch pattern changes. It's compiled with options that stop gcc from removing the branch (lesson 2.3 showed gcc turning `if`s into `cmov`):

```c
// file: branch.c
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define N 10000000

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}
static int cmp(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }

static long count(const int *d) {
    long s = 0;
    for (int k = 0; k < 5; k++)
        for (int i = 0; i < N; i++)
            if (d[i] >= 128) s += d[i];
    return s;
}

int main(void) {
    int *d = malloc(sizeof(int) * N);
    srand(1);
    for (int i = 0; i < N; i++) d[i] = rand() % 256;

    double t = now(); long a = count(d); double unsorted = now() - t;
    qsort(d, N, sizeof(int), cmp);
    t = now(); long b = count(d); double sorted = now() - t;

    printf("random order: %.3f s\nsorted order: %.3f s\n(same result: %s)\n",
           unsorted, sorted, a == b ? "yes" : "no");
    free(d);
    return 0;
}
```

With the branch kept (example output on one machine; yours will differ):

```bash
gcc -O1 -fno-if-conversion -fno-if-conversion2 -fno-tree-vectorize branch.c -o branch && ./branch
```

```text
random order: 0.172 s
sorted order: 0.058 s
(same result: yes)
```

With normal `-O2`, where gcc replaces the branch with branch-free code:

```text
random order: 0.029 s
sorted order: 0.020 s
(same result: yes)
```

With a real branch, random data is several times slower: the predictor is wrong about half the time. Sorted, the branch is "no, no, no… yes, yes, yes", which is easy to predict. At `-O2`, the compiler uses branch-free instructions, so the order no longer matters and both are fast.

## Branch-free code

Ways to avoid unpredictable branches:

- **Conditional moves** (`cmov`), as in `array_max` (lesson 4.3).
- **Arithmetic tricks:** `s += d[i] & -(d[i] >= 128)` adds either the value or 0.
- **Vectorised comparisons** (lesson 5.3).

But branch-free isn't always better: if a branch is predictable, a jump can be cheaper than computing both options. Let the compiler decide first, then measure.

## Speculation and security

Speculative execution leaves traces in the caches even when the work is thrown away. The 2018 **Spectre** and **Meltdown** vulnerabilities showed that attackers could use these traces to read data they shouldn't. Processors, operating systems and compilers now include mitigations, some of which cost performance.

## Common mistakes

- **Assuming each instruction takes one cycle in sequence.**
- **Hand-optimising branches without measuring.**
- **Benchmarking unoptimised code**, which behaves very differently.

## Try it

1. Why is the loop-ending branch of a long `for` loop almost free?
2. Rewrite `if (x < 0) x = -x;` (absolute value of a 32-bit int) without a branch. (Hint: `x >> 31` is −1 for negative and 0 otherwise, with an arithmetic shift.)

Possible answers: 1. It goes the same way on every iteration except the last, so the predictor gets it right almost every time. 2. `int m = x >> 31; x = (x ^ m) - m;` (for x = INT_MIN the result overflows, as with the branchy version; compilers typically produce similar code, or a `cmov`, for `abs()`).

## Summary

- Pipelines overlap instruction stages; superscalar, out-of-order cores complete several instructions per cycle.
- Data, control and structural hazards slow the pipeline.
- Branch predictors guess outcomes; mispredictions cost around 15–20 cycles.
- Unpredictable branches on random data can be several times slower; compilers often remove them with `cmov`.
- Speculation has security implications (Spectre, Meltdown).

## Key terms

- **Pipeline:** Overlapping the stages of several instructions.
- **Superscalar:** Issuing more than one instruction per cycle.
- **Out-of-order execution:** Running instructions as soon as their inputs are ready.
- **Hazard:** A situation that stalls the pipeline.
- **Branch prediction:** Guessing a branch's direction before it's known.
- **Speculative execution:** Executing instructions before knowing they're needed.
