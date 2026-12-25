---
title: Arrays, dynamic arrays and memory
module: 1
position: 3
minutes: 35
objectives:
  - Explain how arrays are stored
  - Analyse dynamic array growth and amortised cost
  - Choose operations by their cost
skills: [data-structure-implementation, algorithm-analysis]
sources:
  - title: "CPython source: listobject.c (list growth)"
    url: https://github.com/python/cpython/blob/main/Objects/listobject.c
  - title: "MIT 6.006: Data structures and dynamic arrays"
    url: https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/
  - title: "Python documentation: array module"
    url: https://docs.python.org/3/library/array.html
---

## Why this matters

The array is the most important data structure in computing: images, audio, database pages, tensors in machine learning, and Python lists all build on it. Arrays are fast because elements sit next to each other in memory, so the computer can find element i with one calculation and read neighbours efficiently through caches. Understanding what arrays make cheap (indexing, appending at the end) and expensive (inserting at the front, searching unsorted data) guides countless everyday choices.

## Static arrays

An array stores n elements of equal size contiguously. The address of element i is `base + i × size`, so **access by index is O(1)**. Inserting or deleting in the middle requires shifting later elements: **O(n)**. Searching an unsorted array is O(n).

## Dynamic arrays

A dynamic array (Python `list`, Java `ArrayList`, C++ `std::vector`) keeps a static array with spare **capacity**. Appending uses spare space (O(1)); when full, it allocates a bigger array (typically 1.5–2× larger) and copies everything (O(n)). Because resizes become rare as the array grows, the **amortised** cost of append is O(1): n appends cost O(n) in total.

```python
import sys

class DynamicArray:
    def __init__(self):
        self.capacity, self.size, self.data, self.copies = 1, 0, [None], 0
    def append(self, x):
        if self.size == self.capacity:                 # full: grow by doubling
            new = [None] * (2 * self.capacity)
            for i in range(self.size): new[i] = self.data[i]; self.copies += 1
            self.data, self.capacity = new, 2 * self.capacity
        self.data[self.size] = x; self.size += 1

for n in (1_000, 100_000, 1_000_000):
    a = DynamicArray()
    for i in range(n): a.append(i)
    print(f"n = {n:9,}: element copies during resizes {a.copies:9,} ({a.copies / n:.2f} per append), capacity {a.capacity:,}")

# CPython's list grows by roughly 1.125x plus a constant; watch its allocated size jump
lst, last, jumps = [], sys.getsizeof([]), []
for i in range(64):
    lst.append(i); size = sys.getsizeof(lst)
    if size != last: jumps.append(len(lst)); last = size
print("CPython list resized when length reached:", jumps)
```

```text
n =     1,000: element copies during resizes     1,023 (1.02 per append), capacity 1,024
n =   100,000: element copies during resizes   131,071 (1.31 per append), capacity 131,072
n = 1,000,000: element copies during resizes 1,048,575 (1.05 per append), capacity 1,048,576
CPython list resized when length reached: [1, 5, 9, 17, 25, 33, 41, 53]
```

With doubling, total copying stays below 2 copies per append however large n gets: that's amortised O(1). CPython grows lists more gently (about 12.5% plus a small constant), trading slightly more copying for less wasted memory; the amortised cost is still O(1).

## Costs of common list operations (Python)

| Operation | Cost |
|---|---|
| `a[i]`, `a[i] = x`, `len(a)` | O(1) |
| `a.append(x)`, `a.pop()` | O(1) amortised |
| `a.insert(0, x)`, `a.pop(0)`, `del a[i]` | O(n) |
| `x in a`, `a.index(x)`, `a.count(x)` | O(n) |
| `a.sort()` | O(n log n) |
| `a[i:j]` (slice copy) | O(j − i) |
| `a + b` | O(len(a) + len(b)) |

If you need fast insertion and removal at both ends, use `collections.deque` (lesson 2.1); for many numbers, use NumPy arrays or `array.array`, which store raw values contiguously instead of pointers to objects.

## Memory and locality

Python lists store **pointers** to objects scattered around memory; a list of a million floats uses about 8 MB of pointers plus 24 MB of float objects. A NumPy array stores the raw 8-byte values contiguously (8 MB), which also makes scanning much faster thanks to cache locality. In compiled languages, arrays of structures versus structures of arrays matter for the same reason.

## Common mistakes

- **Using `pop(0)` or `insert(0, x)` in loops** (quadratic overall).
- **Repeated `a = a + [x]`** instead of `append` (copies every time).
- **Building strings with `+=` in loops** in languages where strings are immutable copies (use `''.join`).
- **Ignoring memory** of pointer-based lists for big numeric data.
- **Assuming all "lists" are arrays**: linked lists behave differently (lesson 2.2).

## Try it

A program reads 1 million log lines and keeps the most recent 100 by doing `recent.append(line)` and, when longer than 100, `recent.pop(0)`. Is this efficient? How would you improve it?

Possible answer: each `pop(0)` shifts up to 99 elements, so it's O(100) per line: acceptable here (about 100 million element moves in total) but wasteful, and it would be terrible if the window were large. Use `collections.deque(maxlen=100)`, which appends and drops from the ends in O(1).

## Summary

- Arrays store elements contiguously: O(1) indexing, O(n) insertion or deletion in the middle, cache-friendly scans.
- Dynamic arrays grow geometrically, giving amortised O(1) appends; Python lists grow by about 12.5%.
- Know list operation costs, prefer deques for both-ended queues and NumPy arrays for large numeric data.

## Key terms

- **Array:** Contiguous storage of equal-sized elements.
- **Dynamic array:** An array that resizes automatically.
- **Capacity:** Allocated space, as opposed to used size.
- **Amortised cost:** Average cost per operation over a sequence.
- **Cache locality:** Faster access to data stored close together.
