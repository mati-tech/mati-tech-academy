---
title: Profiling and speeding up code
module: 5
position: 1
minutes: 40
objectives:
  - Measure where time goes
  - Speed up with vectorisation and better algorithms
  - Know when to use compiled tools
skills: [numerical-python]
sources:
  - title: "Python docs: the Python profilers (cProfile)"
    url: https://docs.python.org/3/library/profile.html
  - title: "SciPy: spatial algorithms (cKDTree)"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.cKDTree.html
  - title: "Numba documentation"
    url: https://numba.readthedocs.io/
---

## Why this matters

A simulation that takes a week limits how many ideas you can test; the same simulation in an hour changes how you work. But guessing where code is slow is usually wrong. The disciplined approach is to **measure first**, then fix the bottleneck with the biggest lever: a better algorithm beats vectorisation, which beats micro-optimisation. Only when that's exhausted do compiled tools or parallelism (lesson 5.3) come in.

## Measure first

```python
import cProfile, pstats, io
import numpy as np

def load(n):
    rng = np.random.default_rng(0)
    return rng.random((n, 3))

def normalise(p):
    return (p - p.mean(axis=0)) / p.std(axis=0)

def count_close_pairs(p, r):
    count = 0
    for i in range(len(p)):                          # the suspicious part
        d = np.sqrt(((p[i + 1:] - p[i]) ** 2).sum(axis=1))
        count += int((d < r).sum())
    return count

def analysis(n=3000):
    p = normalise(load(n))
    return count_close_pairs(p, 0.1)

prof = cProfile.Profile()
prof.enable(); result = analysis(); prof.disable()
out = io.StringIO()
pstats.Stats(prof, stream=out).sort_stats("cumulative").print_stats(6)
lines = [l for l in out.getvalue().splitlines() if "analysis" in l or "count_close_pairs" in l or "normalise" in l or "load" in l]
print("close pairs:", result)
for l in lines:
    cols = l.split()
    print(f"cumulative {float(cols[3]):6.3f} s  {cols[-1]}")
```

```text
close pairs: 461
cumulative  0.047 s  <string>:18(analysis)
cumulative  0.039 s  <string>:11(count_close_pairs)
cumulative  0.007 s  <string>:4(load)
```

Most of the time (over 80%) is in `count_close_pairs`; optimising `load` or `normalise` would be pointless. Tools: `cProfile` (function level), `line_profiler` (line by line), `%timeit` in Jupyter or `timeit` for small snippets, `memory_profiler` and `tracemalloc` for memory, and `py-spy` for sampling running programs without changing them.

## A better algorithm

The pair counting compares every pair: O(n²). A **k-d tree** finds neighbours in about O(n log n):

```python
import time
import numpy as np
from scipy.spatial import cKDTree

rng = np.random.default_rng(0)
for n in [3000, 30000]:
    p = rng.random((n, 3)); r = 0.05
    if n <= 3000:
        t0 = time.perf_counter()
        brute = sum(int((np.sqrt(((p[i + 1:] - p[i]) ** 2).sum(axis=1)) < r).sum()) for i in range(n))
        t_brute = time.perf_counter() - t0
    t0 = time.perf_counter()
    tree = cKDTree(p)
    fast = len(tree.query_pairs(r))
    t_tree = time.perf_counter() - t0
    if n <= 3000:
        print(f"n={n:6}: brute force {t_brute:.3f} s, k-d tree {t_tree:.4f} s, same count: {brute == fast} ({fast} pairs)")
    else:
        print(f"n={n:6}: k-d tree {t_tree:.3f} s ({fast} pairs); brute force would take ~{t_brute * (n / 3000) ** 2:.0f} s")
```

```text
n=  3000: brute force 0.036 s, k-d tree 0.0029 s, same count: True (2193 pairs)
n= 30000: k-d tree 0.107 s (222831 pairs); brute force would take ~4 s
```

For 10× more points, brute force would take 100× longer; the tree grows only modestly. Most big speed-ups come from this kind of change: the right data structure (trees, hash maps, sorting with `searchsorted`), sparse matrices (lesson 5.2), FFT-based convolution instead of direct sums, or avoiding recomputation (caching, precomputing).

## Vectorise, then avoid copies

- Replace Python loops over elements with array operations (lesson 1.2).
- Avoid creating large temporary arrays repeatedly: use in-place operations (`a *= 2`, `np.add(a, b, out=a)`), and `float32` when precision allows (half the memory and bandwidth).
- Process data in **chunks** when it doesn't fit in memory.
- Keep data **contiguous** and loop over the last axis in C-ordered arrays.

## Compiled code

When a loop genuinely can't be vectorised (sequential dependencies, complex branching), compile it:

- **Numba**: add `@njit` to a numerical Python function; it compiles to machine code on first call, often matching C speed, and `prange` parallelises loops.
- **Cython**, or C/C++/Fortran extensions with **pybind11** or **f2py** for existing compiled code.
- **JAX** or **CuPy** for GPU acceleration of array code.

```python
# Example shape of a Numba kernel (requires `pip install numba`):
#
# from numba import njit
#
# @njit(cache=True)
# def logistic_map_final(r_values, n_steps):
#     out = np.empty_like(r_values)
#     for k in range(r_values.size):          # loop over parameters
#         x = 0.5
#         for _ in range(n_steps):             # sequential: each step needs the previous one
#             x = r_values[k] * x * (1 - x)
#         out[k] = x
#     return out
```

Numba isn't installed in this course environment, so the example isn't run here; in practice such kernels run 50–200 times faster than plain Python loops.

## Common mistakes

- **Optimising without profiling.**
- **Micro-optimising** when the algorithm is O(n²) or worse.
- **Benchmarking once** with noisy timings (repeat and take the minimum or median).
- **Breaking correctness** while optimising (keep a test comparing to the slow version).
- **Premature parallelisation** of inefficient code.

## Try it

Your simulation step computes the gravitational force between all pairs of 100,000 stars directly every time step and is far too slow. What options do you have?

Possible answer: profile to confirm the force calculation dominates; the direct sum is O(n²) (10¹⁰ pair interactions per step), so change the algorithm: Barnes–Hut tree codes (O(n log n)) or the fast multipole method, or particle-mesh methods using FFTs for the long-range part; vectorise or compile (Numba) the remaining kernels; then parallelise or use GPUs. Keep a small-n test comparing to the direct sum to verify accuracy.

## Summary

- Profile first (cProfile, line_profiler, timeit, memory tools) and fix the true bottleneck.
- Better algorithms and data structures (k-d trees, sparse matrices, FFTs, caching) give the biggest gains; then vectorise and avoid unnecessary copies.
- Compile genuinely sequential loops with Numba or Cython, or move array code to GPUs; always keep correctness tests.

## Key terms

- **Profiler:** A tool measuring where a program spends time.
- **Bottleneck:** The part of a program limiting overall speed.
- **Algorithmic complexity:** How cost grows with problem size (O(n²), O(n log n)).
- **k-d tree:** A spatial data structure for fast neighbour searches.
- **JIT compilation:** Compiling code at run time (Numba).
- **In-place operation:** Modifying an array without allocating a new one.
