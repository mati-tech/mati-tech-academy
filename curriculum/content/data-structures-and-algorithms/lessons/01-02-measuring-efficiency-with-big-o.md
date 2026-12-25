---
title: Measuring efficiency with Big-O
module: 1
position: 2
minutes: 35
objectives:
  - Analyse running time with Big-O notation
  - Compare common growth rates
  - Check analysis with measurements
skills: [algorithm-analysis]
sources:
  - title: "MIT 6.006 lecture notes: Algorithms and computation"
    url: https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/
  - title: "Python wiki: TimeComplexity"
    url: https://wiki.python.org/moin/TimeComplexity
  - title: "Big-O Cheat Sheet"
    url: https://www.bigocheatsheet.com/
---

## Why this matters

You can't time an algorithm on every possible input and machine. **Big-O notation** describes how running time (or memory) grows with input size, ignoring constant factors and hardware. It lets you predict that an O(n²) solution will struggle at a million items before you write it, compare designs on a whiteboard, and read documentation that says "`list.insert(0, x)` is O(n)". It's the common language of algorithms, used everywhere from interviews to production design reviews.

## The idea

f(n) = O(g(n)) means f grows **no faster than** g, up to a constant factor, for large n. In practice: count the basic steps as a function of n, keep the fastest-growing term, drop constants. `3n² + 10n + 50` is O(n²).

| Growth | Name | Example |
|---|---|---|
| O(1) | Constant | Array access by index, hash lookup (average) |
| O(log n) | Logarithmic | Binary search, balanced tree operations |
| O(n) | Linear | Scanning a list once |
| O(n log n) | Linearithmic | Good sorting algorithms |
| O(n²) | Quadratic | All pairs, simple nested loops |
| O(2ⁿ) | Exponential | All subsets |
| O(n!) | Factorial | All orderings |

Related notations: Ω (lower bound) and Θ (tight bound). People often say O when they mean Θ.

## Rules of thumb

- Sequential steps add: O(n) then O(n²) is O(n²).
- Nested loops multiply: a loop of n inside a loop of n is O(n²).
- Halving the problem each step gives O(log n).
- Library calls have costs too: `x in list` is O(n), `x in set` O(1) on average, `list.sort()` O(n log n), `list.pop(0)` O(n).
- Distinguish **worst**, **average** and **best** cases (quicksort: O(n log n) average, O(n²) worst).

## Checking analysis with measurements

Measure time at several sizes and look at how it scales: doubling n should multiply time by about 1 for O(1), 2 for O(n), a bit over 2 for O(n log n), 4 for O(n²):

```python
import time, bisect, random

def timed(f, reps=3):
    best = 1e9
    for _ in range(reps):
        t0 = time.perf_counter(); f(); best = min(best, time.perf_counter() - t0)
    return best

def experiment(name, make, op, sizes=(20_000, 40_000, 80_000)):
    times = []
    for n in sizes:
        data = make(n); times.append(timed(lambda: op(data, n)))
    ratios = [b / a for a, b in zip(times, times[1:])]
    print(f"{name:42} " + "  ".join(f"{t * 1e3:8.2f} ms" for t in times) + f"   doubling ratio ~{sum(ratios) / len(ratios):.1f}")

random.seed(0)
experiment("1,000 lookups, x in list (O(n) each)", lambda n: list(range(n)), lambda d, n: [(-1 in d) for _ in range(1000)])
experiment("1,000 lookups, x in set (O(1) each)", lambda n: set(range(n)), lambda d, n: [(-1 in d) for _ in range(1000)])
experiment("1,000 lookups, bisect on sorted list (O(log n))", lambda n: list(range(n)), lambda d, n: [bisect.bisect_left(d, -1) for _ in range(1000)])
experiment("sort a list (O(n log n))", lambda n: [random.random() for _ in range(n)], lambda d, n: sorted(d))
experiment("count equal pairs, first 1/20 (O(n^2))", lambda n: [random.randrange(100) for _ in range(n // 20)],
           lambda d, n: sum(1 for i in range(len(d)) for j in range(i + 1, len(d)) if d[i] == d[j]))
```

```text
1,000 lookups, x in list (O(n) each)          81.83 ms    167.57 ms    338.02 ms   doubling ratio ~2.0
1,000 lookups, x in set (O(1) each)            0.02 ms      0.02 ms      0.02 ms   doubling ratio ~0.9
1,000 lookups, bisect on sorted list (O(log n))     0.10 ms      0.08 ms      0.09 ms   doubling ratio ~1.0
sort a list (O(n log n))                       2.08 ms      4.53 ms     10.01 ms   doubling ratio ~2.2
count equal pairs, first 1/20 (O(n^2))        10.88 ms     43.62 ms    174.70 ms   doubling ratio ~4.0
```

The ratios roughly match the predictions: about 2 for linear list scans, about 1 for set lookups and binary search (log n barely changes when n doubles), slightly above 2 for sorting, and about 4 for the quadratic pair count. Measurements are noisy for very fast operations, but the pattern is clear. Constant factors still matter in practice: an O(n) algorithm with a huge constant can lose to an O(n log n) one for realistic sizes, which is why you analyse *and* measure.

## Memory

Space complexity counts extra memory: building a set of n items is O(n) space; sorting in place is O(1) extra (or O(log n) for recursion). Trading memory for time (caching, precomputation) is a common design choice.

## Common mistakes

- **Hidden linear operations** inside loops (`list.index`, `in list`, string concatenation in a loop, `pop(0)`).
- **Confusing worst and average case.**
- **Dropping terms too early** when n is small and constants dominate.
- **Ignoring the cost of library calls.**
- **Treating Big-O as exact time.**

## Try it

What is the time complexity of this function, and how would you make it faster?

```text
def common(a, b):
    result = []
    for x in a:
        if x in b and x not in result:
            result.append(x)
    return result
```

Possible answer: for lists of length n and m, `x in b` is O(m) and `x not in result` is O(n) in the worst case, inside a loop of n: O(n·(m + n)). Using sets, `set(a) & set(b)` (or converting b to a set and tracking results in a set) is O(n + m) on average.

## Summary

- Big-O describes growth with input size, ignoring constants: O(1), O(log n), O(n), O(n log n), O(n²), O(2ⁿ).
- Analyse by counting steps (sequences add, nested loops multiply, halving gives log n) and know library costs.
- Confirm with measurements at doubling sizes; constants and memory matter in practice too.

## Key terms

- **Big-O notation:** An upper bound on growth rate.
- **Time complexity:** How running time grows with input size.
- **Space complexity:** How extra memory grows with input size.
- **Worst / average case:** Maximum / expected cost over inputs.
- **Logarithmic time:** Cost growing with log n.
