---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Choose structures and algorithms for a problem
  - Show the course outcomes in a final quiz
skills: [algorithm-analysis, data-structure-implementation, graph-and-dynamic-programming]
sources:
  - title: "Cormen, Leiserson, Rivest and Stein: Introduction to Algorithms (4th ed.)"
    url: https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/
  - title: "MIT OpenCourseWare 6.006: Introduction to Algorithms"
    url: https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/
---

## You've reached the end

You can now design programs that stay fast as data grows: state algorithms precisely with invariants; analyse time and memory with Big-O and confirm with measurements; use arrays and dynamic arrays with amortised analysis; apply stacks, queues and deques; implement linked lists and know when not to use them; build and use hash tables, understanding collisions and resizing; search with binary search, including on answers; sort with insertion, merge and quick sort and know the n log n bound; write recursive and divide-and-conquer algorithms with memoisation; use BSTs, balanced trees, B-trees and heaps; apply tries, union–find and other specialised structures; traverse graphs with BFS and DFS; find shortest paths with BFS, Dijkstra, A* and Bellman–Ford; build spanning trees and topological orders; solve problems with dynamic programming; and use greedy algorithms only when you can justify them.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Define algorithms, analyse with Big-O, use arrays |
| 2. Linear structures and hashing | Use stacks, queues, linked lists and hash tables |
| 3. Searching, sorting and recursion | Binary search, sort, recurse and memoise |
| 4. Trees and heaps | Use BSTs, balanced trees, heaps and tries |
| 5. Graphs | Traverse, find shortest paths, spanning trees and orders |
| 6. Algorithm design | Apply dynamic programming and greedy methods |

## Choosing structures: a quick guide

| Need | Use |
|---|---|
| Lookup or count by key | `dict`, `set`, `Counter` |
| Ordered keys, ranges | Sorted list + `bisect`, balanced tree, B-tree index |
| Queue / both ends | `collections.deque` |
| Repeated minimum, top-k | `heapq` |
| Prefix lookups | Trie |
| Connectivity of groups | Union–find |
| Relationships | Graph with adjacency lists; BFS, DFS, Dijkstra |
| Optimisation over choices | DP (or greedy with proof) |

## Where to go next

- **Courses here:** Programming Fundamentals with Python, Object-Oriented Design, System Design, SQL and Database Fundamentals, Advanced Database Design and Performance, Parallel and High-Performance Computing.
- **Coming later:** Database administration with PostgreSQL.
- **Practice:** solve problems regularly on an online judge (LeetCode, Codeforces, Timus, AtCoder), take part in contests or olympiad training, and revisit your own projects to replace slow code with better structures.
- **Reading:** *Introduction to Algorithms* (Cormen et al.), *Algorithm Design* (Kleinberg and Tardos), *The Algorithm Design Manual* (Steven Skiena), *Grokking Algorithms* (Aditya Bhargava) for a gentle start.

## Key terms

- **Big-O:** Growth-rate notation for cost.
- **Amortised cost:** Average cost per operation over a sequence.
- **Hash table:** Key–value storage with average O(1) operations.
- **Heap:** A tree giving fast access to the minimum.
- **BFS / DFS:** Breadth-first / depth-first graph search.
- **Dynamic programming:** Reusing solutions to overlapping subproblems.
