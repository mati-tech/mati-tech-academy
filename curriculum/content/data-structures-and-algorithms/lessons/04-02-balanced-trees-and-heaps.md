---
title: Balanced trees and heaps
module: 4
position: 2
minutes: 40
objectives:
  - Describe self-balancing trees
  - Implement a binary heap
  - Use priority queues
skills: [data-structure-implementation]
sources:
  - title: "Python documentation: heapq"
    url: https://docs.python.org/3/library/heapq.html
  - title: "Bayer and McCreight (1972): Organization and maintenance of large ordered indexes (B-trees)"
    url: https://link.springer.com/article/10.1007/BF00288683
  - title: "Sedgewick and Wayne: Algorithms, 4th ed. (balanced search trees, priority queues)"
    url: https://algs4.cs.princeton.edu/33balanced/
---

## Why this matters

Lesson 4.1 showed that plain BSTs can degenerate. **Self-balancing trees** guarantee O(log n) height whatever the input, which is why they sit inside `std::map`, Java's `TreeMap`, the Linux scheduler (red-black trees) and, as **B-trees**, nearly every database and file system index. **Heaps** solve a different, very common need: repeatedly getting the smallest (or most urgent) item: task schedulers, Dijkstra's algorithm, event simulations, top-k queries, merging sorted streams.

## Self-balancing trees

- **AVL trees**: keep subtree heights within 1 of each other using rotations; very balanced, slightly more work on updates.
- **Red-black trees**: colour rules ensure the longest path is at most twice the shortest; fewer rotations; used in many standard libraries.
- **B-trees and B+ trees**: each node holds many keys (hundreds), matching disk or memory pages, so a tree of a billion keys is only 3–4 levels deep; leaves are linked for range scans. PostgreSQL, MySQL InnoDB, SQLite and file systems use them.
- **Skip lists** (Redis sorted sets) and **treaps** achieve balance probabilistically.

All give O(log n) search, insert, delete, plus ordered operations. In Python, use `bisect` on sorted lists for moderate sizes, or the third-party `sortedcontainers` library.

## Binary heaps

A **binary heap** is a complete binary tree stored in an array where each parent is ≤ its children (a min-heap). The smallest element is at index 0; children of index i are at 2i + 1 and 2i + 2.

- **push**: append at the end, then "sift up" while smaller than the parent: O(log n).
- **pop**: take the root, move the last element to the root, "sift down": O(log n).
- **heapify** a list in O(n).

```python
import heapq, random

class MinHeap:
    def __init__(self): self.a = []
    def push(self, x):
        a = self.a; a.append(x); i = len(a) - 1
        while i > 0 and a[(i - 1) // 2] > a[i]:
            a[(i - 1) // 2], a[i] = a[i], a[(i - 1) // 2]; i = (i - 1) // 2
    def pop(self):
        a = self.a; top = a[0]; last = a.pop()
        if a:
            a[0] = last; i = 0
            while True:
                l, r, small = 2 * i + 1, 2 * i + 2, i
                if l < len(a) and a[l] < a[small]: small = l
                if r < len(a) and a[r] < a[small]: small = r
                if small == i: break
                a[i], a[small] = a[small], a[i]; i = small
        return top

random.seed(2)
data = [random.randint(1, 1000) for _ in range(20)]
h = MinHeap()
for x in data: h.push(x)
print("heap array:", h.a[:10], "...")
print("popped in order:", [h.pop() for _ in range(len(data))] == sorted(data))

# a priority queue of tasks: (priority, arrival order, name); lower number = more urgent
tasks = []
for i, (prio, name) in enumerate([(3, "send newsletter"), (1, "fix payment outage"), (2, "reply to customer"), (1, "rotate leaked key"), (5, "refactor tests")]):
    heapq.heappush(tasks, (prio, i, name))          # arrival order breaks ties fairly (FIFO among equals)
print("processing order:", [heapq.heappop(tasks)[2] for _ in range(len(tasks))])

stream = (random.random() for _ in range(1_000_000))
print("top 3 of a million numbers without sorting:", [round(x, 6) for x in heapq.nlargest(3, stream)])
```

```text
heap array: [37, 58, 87, 218, 174, 686, 94, 621, 258, 370] ...
popped in order: True
processing order: ['fix payment outage', 'rotate leaked key', 'reply to customer', 'send newsletter', 'refactor tests']
top 3 of a million numbers without sorting: [0.999999, 0.999998, 0.999997]
```

The heap returns items in sorted order one at a time in O(log n) each; with a tie-breaking counter, equal-priority tasks are processed in arrival order. `nlargest` finds the top items from a million-item stream while holding only three in memory.

## Choosing

| Need | Structure |
|---|---|
| Lookup by key only | Hash table |
| Ordered keys, range queries, predecessor/successor | Balanced tree, B-tree, sorted list with bisect |
| Repeatedly get the minimum or maximum | Heap |
| Top k of a stream | Heap of size k |
| Data on disk with range queries | B+ tree index |

## Common mistakes

- **Using a sorted list with `insert`** for large dynamic data (O(n) per insert).
- **Searching a heap** for arbitrary items (O(n)); heaps only give fast access to the minimum.
- **Unorderable tie values** in heap tuples (add a counter).
- **Changing priorities in place** without re-heapifying (use lazy deletion: push a new entry, skip stale ones).
- **Max-heap confusion** in Python (heapq is a min-heap; negate keys).

## Try it

Merge 100 sorted log files (each sorted by timestamp) into one sorted stream using little memory. How?

Possible answer: k-way merge with a heap: push the first line of each file as (timestamp, file index, line); repeatedly pop the smallest, output it, and push the next line from the same file. Memory holds only 100 entries; each line costs O(log 100). Python's `heapq.merge` does exactly this.

## Summary

- Self-balancing trees (AVL, red-black, B-trees, skip lists) guarantee O(log n) ordered operations; B-trees power database and file system indexes.
- Binary heaps in arrays give O(log n) push and pop of the minimum, O(n) heapify; `heapq` implements them.
- Choose hash tables for keyed lookup, balanced trees for ordered queries, heaps for repeated minimum and top-k.

## Key terms

- **Self-balancing tree:** A BST that keeps its height O(log n).
- **Rotation:** A local restructuring that rebalances a tree.
- **B-tree:** A balanced tree with many keys per node.
- **Binary heap:** A complete tree where parents are ≤ children.
- **Priority queue:** A collection with fast access to the highest-priority item.
- **k-way merge:** Merging k sorted sequences with a heap.
