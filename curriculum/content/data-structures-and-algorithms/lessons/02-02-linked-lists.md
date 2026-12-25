---
title: Linked lists
module: 2
position: 2
minutes: 30
objectives:
  - Implement singly and doubly linked lists
  - Compare linked lists with arrays
  - Recognise pointer manipulation patterns
skills: [data-structure-implementation]
sources:
  - title: "Sedgewick and Wayne: Algorithms, 4th ed. (linked lists)"
    url: https://algs4.cs.princeton.edu/13stacks/
  - title: "Linux kernel: list.h (intrusive linked lists)"
    url: https://github.com/torvalds/linux/blob/master/include/linux/list.h
  - title: "CPython source: deque implementation (_collectionsmodule.c)"
    url: https://github.com/python/cpython/blob/main/Modules/_collectionsmodule.c
---

## Why this matters

A linked list stores elements in separate nodes that point to the next (and maybe previous) node. They make insertion and removal anywhere O(1) once you have a pointer to the spot, without shifting other elements. Operating system kernels use them for process and timer lists, LRU caches combine them with hash tables, and many classic interview problems are linked-list puzzles. Just as important is knowing when **not** to use them: on modern CPUs, arrays usually win because of cache locality.

## Structure

- **Singly linked**: each node has `value` and `next`. Insert or remove after a known node in O(1); access by position is O(n) (follow pointers).
- **Doubly linked**: nodes also have `prev`, so you can remove a node given only that node, and traverse backwards.
- **Sentinel (dummy) nodes** at the ends simplify code by removing special cases for empty lists and edges.

```python
import time
from collections import deque

class Node:
    __slots__ = ("value", "next")
    def __init__(self, value, next=None): self.value, self.next = value, next

class LinkedList:
    def __init__(self): self.head = None; self.size = 0
    def push_front(self, v): self.head = Node(v, self.head); self.size += 1      # O(1)
    def __iter__(self):
        n = self.head
        while n: yield n.value; n = n.next
    def reverse(self):                       # classic pointer manipulation, O(n) time, O(1) memory
        prev, cur = None, self.head
        while cur: cur.next, prev, cur = prev, cur, cur.next
        self.head = prev
    def remove_first(self, v):
        dummy = Node(None, self.head); p = dummy
        while p.next and p.next.value != v: p = p.next
        if p.next: p.next = p.next.next; self.size -= 1
        self.head = dummy.next

ll = LinkedList()
for x in [5, 4, 3, 2, 1]: ll.push_front(x)
print("list:", list(ll)); ll.reverse(); print("reversed:", list(ll)); ll.remove_first(3); print("without 3:", list(ll))

n = 100_000
t0 = time.perf_counter(); ll2 = LinkedList(); [ll2.push_front(i) for i in range(n)]; t_ll = time.perf_counter() - t0
t0 = time.perf_counter(); arr = []; [arr.insert(0, i) for i in range(n)]; t_arr = time.perf_counter() - t0
t0 = time.perf_counter(); dq = deque(); [dq.appendleft(i) for i in range(n)]; t_dq = time.perf_counter() - t0
print(f"\ninsert {n:,} items at the front: linked list {t_ll * 1e3:.0f} ms, list.insert(0) {t_arr * 1e3:.0f} ms, deque {t_dq * 1e3:.0f} ms")
t0 = time.perf_counter(); s1 = sum(ll2); t_ll_scan = time.perf_counter() - t0
t0 = time.perf_counter(); s2 = sum(arr); t_arr_scan = time.perf_counter() - t0
print(f"sum all items: linked list {t_ll_scan * 1e3:.1f} ms, Python list {t_arr_scan * 1e3:.1f} ms (same sum: {s1 == s2})")
```

```text
list: [1, 2, 3, 4, 5]
reversed: [5, 4, 3, 2, 1]
without 3: [5, 4, 2, 1]

insert 100,000 items at the front: linked list 19 ms, list.insert(0) 761 ms, deque 3 ms
sum all items: linked list 2.5 ms, Python list 0.5 ms (same sum: True)
```

Front insertion into the linked list stays fast while `list.insert(0, x)` slows down quadratically; but `deque` beats both (it's a linked list of array blocks, combining the two ideas), and scanning a linked list is slower than scanning an array because each step follows a pointer to a different place in memory.

## When to use linked lists

- Frequent insertion and removal in the middle **when you already hold a reference** to the node (LRU caches: hash map to node, move node to front in O(1)).
- Intrusive lists in systems code (nodes embedded in objects, no extra allocation).
- Persistent (immutable) lists in functional languages, sharing tails between versions.
- Otherwise, prefer dynamic arrays or deques: better locality and less memory overhead.

## Common pointer patterns

- **Two pointers**: slow and fast pointers find the middle or detect cycles (Floyd's algorithm).
- **Dummy head** to simplify insertion and deletion.
- **In-place reversal** (as above).
- **Merging** two sorted lists by relinking nodes.

## Common mistakes

- **Losing the rest of the list** by overwriting `next` before saving it.
- **Forgetting edge cases**: empty list, single node, removing the head.
- **O(n) access by index** hidden in loops.
- **Using linked lists for performance** without measuring.
- **Cycles** created accidentally, causing infinite loops.

## Try it

How do you detect whether a singly linked list has a cycle, using O(1) extra memory?

Possible answer: Floyd's tortoise and hare: move one pointer one step and another two steps at a time; if the fast pointer reaches the end (None), there's no cycle; if the pointers ever meet, there is a cycle. It runs in O(n) time with two pointers of memory.

## Summary

- Linked lists chain nodes by pointers: O(1) insertion and removal at known positions, O(n) access by index.
- Doubly linked lists and sentinel nodes simplify removal and edge cases; two-pointer techniques solve many problems.
- Arrays and deques usually beat linked lists in practice thanks to locality; use linked lists when you hold node references (LRU caches, intrusive lists).

## Key terms

- **Node:** An element holding a value and links.
- **Singly / doubly linked list:** Nodes with one / two links.
- **Sentinel node:** A dummy node simplifying boundary cases.
- **Floyd's cycle detection:** Two-speed pointers to detect cycles.
- **Intrusive list:** Links embedded in the stored objects.
