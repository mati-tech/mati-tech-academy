---
title: Sorting algorithms
module: 3
position: 2
minutes: 40
objectives:
  - Implement insertion, merge and quick sort
  - Compare their costs and stability
  - Explain the comparison-sorting lower bound
skills: [data-structure-implementation, algorithm-analysis]
sources:
  - title: "Tim Peters: listsort.txt (Timsort description)"
    url: https://github.com/python/cpython/blob/main/Objects/listsort.txt
  - title: "Python documentation: Sorting HOW TO"
    url: https://docs.python.org/3/howto/sorting.html
  - title: "Sedgewick and Wayne: Algorithms, 4th ed. (sorting)"
    url: https://algs4.cs.princeton.edu/20sorting/
---

## Why this matters

Sorting is one of the most studied problems in computer science because so much depends on it: binary search, deduplication, merging data, ranking search results, database ORDER BY and merge joins, scheduling, rendering transparent objects back to front. You'll rarely implement a sort in production (library sorts are excellent), but understanding how they work explains their costs, why some are **stable**, and the divide-and-conquer ideas behind many other algorithms.

## Three classic algorithms

- **Insertion sort**: build a sorted prefix, inserting each new element into place. O(n²) worst and average, O(n) on nearly sorted data; stable; great for tiny arrays.
- **Merge sort**: split in half, sort each half recursively, merge. O(n log n) always; stable; needs O(n) extra memory.
- **Quick sort**: pick a pivot, partition into smaller and larger, recurse. O(n log n) on average, O(n²) worst case (bad pivots); in-place; usually fastest in practice with random or median-of-three pivots.

```python
import random, time

def insertion_sort(a, stats):
    a = a[:]
    for i in range(1, len(a)):
        x, j = a[i], i - 1
        while j >= 0:
            stats[0] += 1
            if a[j] <= x: break
            a[j + 1] = a[j]; j -= 1
        a[j + 1] = x
    return a

def merge_sort(a, stats):
    if len(a) <= 1: return a
    mid = len(a) // 2; left, right = merge_sort(a[:mid], stats), merge_sort(a[mid:], stats)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        stats[0] += 1
        if left[i] <= right[j]: out.append(left[i]); i += 1      # <= keeps equal elements in order: stable
        else: out.append(right[j]); j += 1
    return out + left[i:] + right[j:]

def quick_sort(a, stats, rng=random.Random(0)):
    if len(a) <= 1: return a
    pivot = a[rng.randrange(len(a))]
    stats[0] += len(a)
    return quick_sort([x for x in a if x < pivot], stats) + [x for x in a if x == pivot] + quick_sort([x for x in a if x > pivot], stats)

random.seed(1)
for n in (500, 2000, 8000):
    data = [random.random() for _ in range(n)]
    row = []
    for name, f in [("insertion", insertion_sort), ("merge", merge_sort), ("quick", quick_sort)]:
        stats = [0]; t0 = time.perf_counter(); out = f(data, stats); t = time.perf_counter() - t0
        assert out == sorted(data); row.append(f"{name} {stats[0]:>10,} cmp {t * 1e3:7.1f} ms")
    t0 = time.perf_counter(); sorted(data); row.append(f"built-in {(time.perf_counter() - t0) * 1e3:5.2f} ms")
    print(f"n = {n:5}: " + " | ".join(row))

nearly = list(range(8000)); nearly[100], nearly[7000] = nearly[7000], nearly[100]
stats = [0]; insertion_sort(nearly, stats)
print(f"\ninsertion sort on nearly sorted data (n = 8000): {stats[0]:,} comparisons")

people = [("Anna", 30), ("Boris", 25), ("Vera", 30), ("Gleb", 25)]
print("stable sort by age keeps name order within equal ages:", sorted(people, key=lambda p: p[1]))
```

```text
n =   500: insertion     61,170 cmp     4.1 ms | merge      3,845 cmp     0.5 ms | quick      5,496 cmp     0.5 ms | built-in  0.02 ms
n =  2000: insertion  1,020,552 cmp    72.1 ms | merge     19,406 cmp     2.4 ms | quick     25,478 cmp     2.2 ms | built-in  0.15 ms
n =  8000: insertion 16,070,122 cmp  1174.2 ms | merge     93,604 cmp    11.3 ms | quick    120,043 cmp     9.4 ms | built-in  0.76 ms

insertion sort on nearly sorted data (n = 8000): 21,798 comparisons
stable sort by age keeps name order within equal ages: [('Boris', 25), ('Gleb', 25), ('Anna', 30), ('Vera', 30)]
```

Insertion sort's comparisons grow about 16-fold for 4× more data (quadratic), while merge and quick sort grow only a little faster than linearly; on nearly sorted data, insertion sort is almost linear. Python's built-in sort (Timsort: a hybrid of merge sort and insertion sort that exploits existing runs) beats all three hand-written versions by a wide margin because it's written in C and highly tuned. That's the practical lesson: understand the algorithms, use the library.

## Stability and keys

A **stable** sort keeps equal elements in their original order, so you can sort by several keys in passes (sort by name, then stably by age) or rely on it in `key=` sorts. Python's sort is stable; quick sort usually isn't.

## Lower bound and non-comparison sorts

Any sort that only compares elements needs at least about log₂(n!) ≈ n log₂ n comparisons in the worst case, so O(n log n) is optimal for comparison sorts. **Counting sort** and **radix sort** beat this by not comparing: they exploit keys' structure (small integers, fixed-length strings) to sort in O(n + k) or O(d·n).

## Common mistakes

- **Writing your own sort** in production code.
- **Quick sort with a fixed first-element pivot** on sorted input (O(n²)).
- **Assuming stability** with unstable algorithms.
- **Sorting repeatedly** inside loops instead of once (or using a heap for "top k").
- **Comparators that aren't consistent** (violating transitivity), causing errors or nonsense order.

## Try it

You need the 10 largest values from a list of 10 million numbers. Is sorting the whole list the best approach?

Possible answer: sorting is O(n log n). `heapq.nlargest(10, data)` keeps a heap of size 10 and runs in O(n log 10) ≈ O(n), using little memory; it's faster and works on streams. (Quickselect also finds the k-th largest in O(n) average.)

## Summary

- Insertion sort is O(n²) but fast on small or nearly sorted data; merge sort is O(n log n) and stable; quick sort is O(n log n) on average and in-place.
- Comparison sorts can't beat O(n log n); counting and radix sorts exploit key structure.
- Use the library sort (Timsort in Python: stable, adaptive), sort by keys, and choose heaps or selection for top-k problems.

## Key terms

- **Stable sort:** Preserves the order of equal elements.
- **In-place:** Using O(1) (or small) extra memory.
- **Pivot:** The element used to partition in quick sort.
- **Timsort:** Python's adaptive merge/insertion hybrid.
- **Radix sort:** Sorting by digits without comparisons.
