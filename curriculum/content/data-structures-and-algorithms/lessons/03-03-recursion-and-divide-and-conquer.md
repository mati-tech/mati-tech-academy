---
title: Recursion and divide and conquer
module: 3
position: 3
minutes: 35
objectives:
  - Write correct recursive functions
  - Analyse recurrences
  - Use memoisation
skills: [algorithm-analysis, graph-and-dynamic-programming]
sources:
  - title: "MIT 6.006: Recursion and the master theorem"
    url: https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/
  - title: "Python documentation: functools.cache"
    url: https://docs.python.org/3/library/functools.html#functools.cache
  - title: "Cormen, Leiserson, Rivest and Stein: Introduction to Algorithms (4th ed.), divide and conquer"
    url: https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/
---

## Why this matters

Many problems are naturally self-similar: a folder contains folders, an expression contains sub-expressions, a sorted array is made of sorted halves, a route is a step plus a shorter route. **Recursion** expresses such problems directly, and **divide and conquer** (split, solve parts, combine) underlies merge sort, quick sort, fast multiplication (Karatsuba), the FFT, closest-pair algorithms and parallel computing. Recursion also has traps: exponential blow-up from repeated work, and stack overflows.

## Writing recursive functions

Every recursive function needs:

1. **Base case(s)** that stop recursion.
2. **Recursive case(s)** that make progress towards a base case.
3. Trust: assume the recursive call works for smaller inputs (induction), and check you combine results correctly.

## Recurrences and the master theorem

Divide-and-conquer costs follow recurrences like `T(n) = a·T(n/b) + f(n)`: a subproblems of size n/b plus f(n) work to split and combine. The **master theorem** gives common answers:

- Merge sort: T(n) = 2T(n/2) + O(n) → O(n log n).
- Binary search: T(n) = T(n/2) + O(1) → O(log n).
- Karatsuba multiplication: T(n) = 3T(n/2) + O(n) → O(n^log₂3) ≈ O(n^1.585), beating the schoolbook O(n²).

## Repeated work and memoisation

Naive recursion can recompute the same subproblems exponentially often. **Memoisation** caches results so each subproblem is solved once:

```python
import time, sys
from functools import cache

calls = 0
def fib_naive(n):
    global calls; calls += 1
    return n if n < 2 else fib_naive(n - 1) + fib_naive(n - 2)

@cache
def fib_memo(n):
    return n if n < 2 else fib_memo(n - 1) + fib_memo(n - 2)

for n in (20, 25, 30):
    calls = 0; t0 = time.perf_counter(); v = fib_naive(n); t = time.perf_counter() - t0
    print(f"fib({n}) = {v:7}: naive {calls:>9,} calls, {t * 1e3:7.1f} ms")
t0 = time.perf_counter(); v = fib_memo(300); t = time.perf_counter() - t0
print(f"fib(300) with memoisation: {fib_memo.cache_info().currsize} cached results, {t * 1e3:.2f} ms, value has {len(str(v))} digits")

def folder_size(tree):                              # recursion over a nested structure
    return sum(folder_size(v) if isinstance(v, dict) else v for v in tree.values())
disk = {"docs": {"cv.pdf": 120, "letters": {"a.txt": 3, "b.txt": 5}}, "photos": {"2026": {"img1.jpg": 2400, "img2.jpg": 2100}}, "notes.txt": 1}
print("folder size:", folder_size(disk), "KB")

print("default recursion limit:", sys.getrecursionlimit())
try:
    fib_memo.cache_clear(); fib_memo(5000)
except RecursionError as e:
    print("fib_memo(5000) without warm-up:", type(e).__name__, "- use iteration or build up from small n")
```

```text
fib(20) =    6765: naive    21,891 calls,     0.9 ms
fib(25) =   75025: naive   242,785 calls,    12.3 ms
fib(30) =  832040: naive 2,692,537 calls,   117.2 ms
fib(300) with memoisation: 301 cached results, 0.25 ms, value has 63 digits
folder size: 4629 KB
default recursion limit: 1000
fib_memo(5000) without warm-up: RecursionError - use iteration or build up from small n
```

Naive Fibonacci makes over a million calls for n = 30, growing about 1.6× per step (exponentially); with memoisation, each value is computed once, so even fib(300) is instant. But deep recursion hits Python's recursion limit (about 1,000 frames): for long chains, use iteration (bottom-up, lesson 6.1) or an explicit stack.

## Divide and conquer in practice

- **Merge sort and quick sort** (lesson 3.2).
- **Closest pair of points** in O(n log n) instead of O(n²).
- **Fast exponentiation**: xⁿ in O(log n) multiplications by squaring (used in cryptography).
- **Parallelism**: independent subproblems run on different cores (fork–join, lesson 4.2 of the Parallel and HPC course).

## Common mistakes

- **Missing or unreachable base cases** (infinite recursion).
- **Exponential repeated work** without memoisation.
- **Deep recursion** in languages without tail-call optimisation (Python, Java).
- **Mutable default arguments** or shared state across calls.
- **Copying large slices** at every level, adding hidden cost.

## Try it

Write a recursive function computing xⁿ using O(log n) multiplications.

Possible answer: `def power(x, n): if n == 0: return 1; half = power(x, n // 2); return half * half if n % 2 == 0 else half * half * x`. Each call halves n, so there are about log₂ n levels, each with one or two multiplications: T(n) = T(n/2) + O(1) = O(log n).

## Summary

- Recursive functions need base cases, progress towards them, and correct combination of sub-results.
- Divide-and-conquer costs follow recurrences; the master theorem gives O(n log n) for merge sort, O(log n) for binary search, O(n^1.585) for Karatsuba.
- Memoisation removes repeated work (exponential to linear for Fibonacci); avoid deep recursion with iteration or explicit stacks.

## Key terms

- **Recursion:** A function calling itself on smaller inputs.
- **Base case:** The input that ends recursion.
- **Recurrence:** An equation defining cost in terms of smaller costs.
- **Master theorem:** A formula solving common divide-and-conquer recurrences.
- **Memoisation:** Caching results of function calls.
