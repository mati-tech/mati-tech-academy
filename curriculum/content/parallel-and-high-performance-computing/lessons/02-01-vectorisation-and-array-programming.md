---
title: Vectorisation and array programming
module: 2
position: 1
minutes: 35
objectives:
  - Replace loops with array operations
  - Explain SIMD and memory-bound kernels
  - Avoid temporary-array overheads
skills: [parallel-programming]
sources:
  - title: "NumPy: Broadcasting"
    url: https://numpy.org/doc/stable/user/basics.broadcasting.html
  - title: "Intel: Vectorization essentials"
    url: https://www.intel.com/content/www/us/en/developer/articles/technical/vectorization-essentials.html
  - title: "GCC: Auto-vectorization"
    url: https://gcc.gnu.org/projects/tree-ssa/vectorization.html
---

## Why this matters

Before adding cores, use the parallelism inside each core. Array programming (NumPy, Julia broadcasting, Fortran array syntax, vectorised C loops) applies one operation to many elements at once, removing interpreter overhead and letting the compiler use SIMD instructions. In Python, moving a hot loop into NumPy often gives 10–100× speed-ups on a single core, more than most machines' core counts could provide.

## From loops to arrays

```python
import time, numpy as np

rng = np.random.default_rng(0)
x = rng.random(1_000_000); y = rng.random(1_000_000)

def loop_distance(x, y):
    out = [0.0] * len(x)
    for i in range(len(x)):
        out[i] = (x[i] ** 2 + y[i] ** 2) ** 0.5
    return out

def timeit(f, reps=3):
    best = 1e9
    for _ in range(reps):
        t0 = time.perf_counter(); f(); best = min(best, time.perf_counter() - t0)
    return best

xl, yl = x.tolist(), y.tolist()
t_loop = timeit(lambda: loop_distance(xl, yl), reps=1)
t_np = timeit(lambda: np.sqrt(x ** 2 + y ** 2))
t_hypot = timeit(lambda: np.hypot(x, y))
out = np.empty_like(x)
def inplace():
    np.multiply(x, x, out=out); np.add(out, y * y, out=out); np.sqrt(out, out=out)
t_inplace = timeit(inplace)
print(f"Python loop:            {t_loop * 1e3:8.1f} ms")
print(f"NumPy expression:       {t_np * 1e3:8.1f} ms  ({t_loop / t_np:5.0f}x faster)")
print(f"NumPy in-place (out=):  {t_inplace * 1e3:8.1f} ms")
print(f"np.hypot (one pass):    {t_hypot * 1e3:8.1f} ms")
print("results agree:", np.allclose(np.sqrt(x ** 2 + y ** 2), np.hypot(x, y)))
```

```text
Python loop:               124.6 ms
NumPy expression:            2.8 ms  (   45x faster)
NumPy in-place (out=):       3.4 ms
np.hypot (one pass):        15.2 ms
results agree: True
```

The NumPy expression is about 45 times faster than the loop. Two results are instructive. `x ** 2 + y ** 2` creates temporary arrays (each a full pass over memory), and the in-place version with `out=` avoids allocating them, yet here it wasn't faster: allocation is cheap for arrays this size, and the in-place version still makes several passes (and `y * y` still allocates). And `np.hypot`, a single function call, is several times *slower*, because it computes the result carefully to avoid overflow and underflow for huge or tiny values. "Fewer operations" and "fewer passes" are good heuristics, not guarantees: measure, and check whether a faster formula is also numerically safe for your data.

## Broadcasting

Arrays of different shapes combine by **broadcasting**: dimensions of size 1 stretch to match. `points[:, None, :] - points[None, :, :]` gives all pairwise differences (shape N × N × 3) without loops, though it uses N² memory; for big N, process blocks of rows at a time.

## SIMD in compiled code

Compilers vectorise loops automatically when they can prove it's safe: simple counted loops, contiguous arrays, no dependencies between iterations, no aliasing (use `restrict` in C). Check with `gcc -O3 -march=native -fopt-info-vec`. Obstacles: loop-carried dependencies (`a[i] = a[i-1] + ...`), function calls, branches, non-contiguous (strided or indirect) access, and data layout (an **array of structures** `struct {x, y, z} p[N]` vectorises worse than a **structure of arrays** `x[N], y[N], z[N]`).

## When vectorising isn't enough

- Loops with complex logic or dependencies: compile them with **Numba** (`@njit`), **Cython**, or write C/C++/Rust/Fortran extensions.
- Element-wise expressions with many temporaries: **numexpr** or Numba fuse them into one pass.
- Then parallelise across cores (lessons 2.2–2.3).

## Common mistakes

- **Python loops over NumPy arrays** (worst of both worlds).
- **Huge temporary arrays** from broadcasting exceeding memory.
- **Array-of-structures layouts** that defeat SIMD.
- **Assuming vectorised code is always faster** for tiny arrays (call overhead).
- **Not checking numerical equivalence** after rewriting.

## Try it

Rewrite this loop in NumPy: for each i, `z[i] = x[i] if x[i] > y[i] else 0.5 * (x[i] + y[i])`.

Possible answer: `z = np.where(x > y, x, 0.5 * (x + y))`. It evaluates both branches for all elements (fine for cheap expressions); for expensive ones use masks (`z = 0.5 * (x + y); m = x > y; z[m] = x[m]`) or compile the loop with Numba.

## Summary

- Array operations remove interpreter overhead and enable SIMD; in Python they often bring 10–100× speed-ups.
- Broadcasting expresses loops without loops; watch temporary arrays and memory passes for memory-bound kernels.
- Help compilers vectorise (contiguous data, no dependencies, structure of arrays), and use Numba or compiled code for complex loops.

## Key terms

- **Vectorisation:** Expressing work as operations on whole arrays, or using SIMD instructions.
- **Broadcasting:** Combining arrays of different shapes by stretching size-1 dimensions.
- **Temporary array:** An intermediate array created during expression evaluation.
- **Loop-carried dependency:** An iteration depending on a previous one.
- **Structure of arrays:** Storing each field in its own array.
