---
title: Spanning trees and topological ordering
module: 5
position: 3
minutes: 35
objectives:
  - Build minimum spanning trees
  - Order tasks with topological sort
  - Apply graph algorithms to real problems
skills: [graph-and-dynamic-programming]
sources:
  - title: "Kruskal (1956): On the shortest spanning subtree of a graph"
    url: https://www.ams.org/journals/proc/1956-007-01/S0002-9939-1956-0078686-7/
  - title: "Kahn (1962): Topological sorting of large networks"
    url: https://dl.acm.org/doi/10.1145/368996.369025
  - title: "Python documentation: graphlib.TopologicalSorter"
    url: https://docs.python.org/3/library/graphlib.html
---

## Why this matters

Two more graph problems appear constantly. **Minimum spanning trees (MSTs)** connect all points as cheaply as possible: laying fibre or power lines between towns, designing circuits, clustering data. **Topological sorting** orders tasks so every task comes after its prerequisites: build systems (Make, Bazel), package managers (pip, apt), spreadsheet recalculation, course planning, data pipelines (Airflow DAGs). Both have elegant, efficient algorithms built from tools you already know: sorting, union–find, queues and DFS.

## Minimum spanning trees

A spanning tree connects all V vertices with V − 1 edges and no cycles; an MST has minimum total weight.

- **Kruskal's algorithm**: sort edges by weight; add each edge unless it would create a cycle (checked with union–find, lesson 4.3). O(E log E).
- **Prim's algorithm**: grow a tree from a start vertex, always adding the cheapest edge leaving it (with a heap). O(E log V).

Both are **greedy** algorithms that are provably optimal (the cut property: the cheapest edge across any cut belongs to some MST).

## Topological sorting

Possible only for **directed acyclic graphs (DAGs)**. **Kahn's algorithm**: repeatedly output a vertex with no remaining prerequisites (in-degree zero) and remove its outgoing edges; if vertices remain but none has in-degree zero, there's a cycle. DFS-based: output vertices in reverse order of finishing. Both O(V + E).

```python
import heapq
from collections import defaultdict, deque

# Kruskal: connect villages with the least total cable (km)
cables = [(4, "A", "B"), (8, "A", "H"), (11, "B", "H"), (8, "B", "C"), (7, "H", "I"), (1, "H", "G"), (6, "I", "G"),
          (2, "C", "I"), (4, "C", "F"), (7, "C", "D"), (2, "G", "F"), (14, "D", "F"), (9, "D", "E"), (10, "E", "F")]
parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
    return x
mst = []
for w, a, b in sorted(cables):
    ra, rb = find(a), find(b)
    if ra != rb: parent[ra] = rb; mst.append((a, b, w))
print("cables to lay:", [f"{a}-{b} ({w})" for a, b, w in mst])
print(f"total {sum(w for *_, w in mst)} km using {len(mst)} cables, versus {sum(w for w, *_ in cables)} km for all {len(cables)}")

# Kahn's algorithm: an order for courses with prerequisites
prereqs = {"Data Structures": ["Programming"], "Algorithms": ["Data Structures", "Discrete Maths"],
           "Databases": ["Programming"], "Machine Learning": ["Algorithms", "Statistics", "Linear Algebra"],
           "Compilers": ["Algorithms", "Computer Architecture"], "Computer Architecture": ["Programming"],
           "Programming": [], "Discrete Maths": [], "Statistics": [], "Linear Algebra": []}
def topo(deps):
    indeg = {c: len(p) for c, p in deps.items()}; users = defaultdict(list)
    for c, ps in deps.items():
        for p in ps: users[p].append(c)
    ready = sorted(c for c, d in indeg.items() if d == 0); heapq.heapify(ready); order = []
    while ready:
        c = heapq.heappop(ready); order.append(c)          # heap: alphabetical among available choices
        for u in users[c]:
            indeg[u] -= 1
            if indeg[u] == 0: heapq.heappush(ready, u)
    return order if len(order) == len(deps) else None
print("\na valid study order:", topo(prereqs))
prereqs["Programming"] = ["Compilers"]                     # introduce a cycle
print("with a circular prerequisite:", topo(prereqs))
```

```text
cables to lay: ['H-G (1)', 'C-I (2)', 'G-F (2)', 'A-B (4)', 'C-F (4)', 'C-D (7)', 'A-H (8)', 'D-E (9)']
total 37 km using 8 cables, versus 93 km for all 14

a valid study order: ['Discrete Maths', 'Linear Algebra', 'Programming', 'Computer Architecture', 'Data Structures', 'Algorithms', 'Compilers', 'Databases', 'Statistics', 'Machine Learning']
with a circular prerequisite: None
```

Kruskal connects all nine villages with eight cables, a fraction of the total length of all possible cables. Kahn's algorithm produces an order where every course follows its prerequisites, and returns nothing when a circular prerequisite makes any order impossible, which is how build tools and package managers report dependency cycles. Python's `graphlib.TopologicalSorter` provides this in the standard library.

## Other classic graph problems

- **Strongly connected components** (Tarjan, Kosaraju): groups where every vertex reaches every other (social clusters, deadlock detection).
- **Maximum flow / minimum cut** (Ford–Fulkerson, Edmonds–Karp): network capacity, matching, image segmentation.
- **Bipartite matching**: assigning tasks to workers, students to projects.
- **NP-hard problems**: travelling salesman, graph colouring (scheduling exams): use heuristics, approximation or solvers (lesson 6.2).

## Common mistakes

- **Topological sort on graphs with cycles** without detecting them.
- **Greedy shortcuts** that aren't provably correct for the problem (MST greedy works; many others don't).
- **Confusing MST with shortest paths** (an MST doesn't give shortest routes between pairs).
- **Recomputing orders** from scratch for every small change.
- **Forgetting disconnected graphs** (a spanning forest instead of a tree).

## Try it

A data pipeline has steps: extract → clean → (join with reference data, which needs "load reference") → aggregate → report, and "load reference" depends on nothing. Give a valid order and explain how a scheduler could run steps in parallel.

Possible answer: one order: extract, load reference, clean, join, aggregate, report. Extract and load reference have no prerequisites and can run in parallel; clean waits for extract; join waits for clean and load reference; then aggregate, then report. A scheduler runs every task whose in-degree has reached zero, exactly Kahn's algorithm with parallel workers (as Airflow and Make -j do).

## Summary

- Minimum spanning trees connect all vertices at minimum cost; Kruskal (sort + union–find) and Prim (heap) are greedy and optimal.
- Topological sorting orders DAG vertices so prerequisites come first; Kahn's algorithm also detects cycles.
- Many real problems map to these (networks, builds, schedules); know related problems (SCCs, flows, matching) and which are NP-hard.

## Key terms

- **Spanning tree:** A cycle-free set of edges connecting all vertices.
- **Minimum spanning tree:** A spanning tree with minimum total weight.
- **Kruskal / Prim:** Greedy MST algorithms.
- **DAG:** Directed acyclic graph.
- **Topological order:** An ordering respecting all edge directions.
- **In-degree:** Number of incoming edges.
