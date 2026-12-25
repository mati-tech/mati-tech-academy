---
title: Graph representations and traversal
module: 5
position: 1
minutes: 40
objectives:
  - Represent graphs with adjacency lists and matrices
  - Traverse with BFS and DFS
  - Find connected components and cycles
skills: [graph-and-dynamic-programming]
sources:
  - title: "Sedgewick and Wayne: Algorithms, 4th ed. (undirected and directed graphs)"
    url: https://algs4.cs.princeton.edu/41graph/
  - title: "NetworkX documentation"
    url: https://networkx.org/documentation/stable/
  - title: "MIT 6.006: Breadth-first and depth-first search"
    url: https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/
---

## Why this matters

Graphs model relationships: people and friendships, web pages and links, cities and roads, computers and network cables, tasks and dependencies, molecules and bonds, accounts and transactions (fraud rings). Many problems that look different (Is the network still connected after this cable fails? How many degrees separate two people? Which packages must be installed first?) are the same few graph algorithms. Breadth-first and depth-first search are the foundation for nearly all of them.

## Terminology and representations

A graph has **vertices** (nodes) and **edges** (links), which can be **directed** or undirected, **weighted** or not.

| Representation | Memory | Check edge (u, v) | List neighbours | Best for |
|---|---|---|---|---|
| **Adjacency list** (dict of lists/sets) | O(V + E) | O(deg) or O(1) with sets | O(deg) | Sparse graphs (most real ones) |
| **Adjacency matrix** | O(V²) | O(1) | O(V) | Dense graphs, small V |
| **Edge list** | O(E) | O(E) | O(E) | Input format, Kruskal's algorithm |

## Breadth-first and depth-first search

- **BFS** explores level by level with a **queue**: it finds the fewest-edge paths from the start and the distance to every reachable vertex. O(V + E).
- **DFS** goes as deep as possible with a **stack** (or recursion), then backtracks. O(V + E). It finds connected components, detects cycles, and underlies topological sorting (lesson 5.3) and many other algorithms.

```python
from collections import deque, defaultdict

friendships = [("Anna", "Boris"), ("Boris", "Vera"), ("Vera", "Gleb"), ("Anna", "Dina"), ("Dina", "Gleb"),
               ("Gleb", "Egor"), ("Egor", "Zhanna"), ("Igor", "Kira"), ("Kira", "Lev"), ("Mila", "Mila")]
graph = defaultdict(set)
for a, b in friendships:
    graph[a].add(b); graph[b].add(a)

def bfs(start):
    dist, parent, q = {start: 0}, {start: None}, deque([start])
    while q:
        u = q.popleft()
        for v in sorted(graph[u]):
            if v not in dist:
                dist[v], parent[v] = dist[u] + 1, u; q.append(v)
    return dist, parent

def path(parent, target):
    out = []
    while target is not None: out.append(target); target = parent[target]
    return out[::-1]

dist, parent = bfs("Anna")
print("degrees of separation from Anna:", dict(sorted(dist.items(), key=lambda kv: kv[1])))
print("shortest chain Anna -> Zhanna:", " -> ".join(path(parent, "Zhanna")))

def components():
    seen, comps = set(), []
    for start in sorted(graph):
        if start in seen: continue
        stack, comp = [start], []
        seen.add(start)
        while stack:                               # iterative DFS
            u = stack.pop(); comp.append(u)
            for v in graph[u]:
                if v not in seen: seen.add(v); stack.append(v)
        comps.append(sorted(comp))
    return comps
print("connected groups:", components())

def has_cycle_undirected():
    seen = set()
    for s in graph:
        if s in seen: continue
        stack = [(s, None)]; seen.add(s)
        while stack:
            u, p = stack.pop()
            for v in graph[u]:
                if v == p: continue
                if v in seen: return True
                seen.add(v); stack.append((v, u))
    return False
print("friendship network contains a cycle:", has_cycle_undirected())
```

```text
degrees of separation from Anna: {'Anna': 0, 'Boris': 1, 'Dina': 1, 'Vera': 2, 'Gleb': 2, 'Egor': 3, 'Zhanna': 4}
shortest chain Anna -> Zhanna: Anna -> Dina -> Gleb -> Egor -> Zhanna
connected groups: [['Anna', 'Boris', 'Dina', 'Egor', 'Gleb', 'Vera', 'Zhanna'], ['Igor', 'Kira', 'Lev'], ['Mila']]
friendship network contains a cycle: True
```

BFS gives exact "degrees of separation" and a shortest chain of introductions; DFS splits the network into separate groups (including Mila, who appears only in a self-loop); the cycle check confirms the network contains a loop, such as Anna–Boris–Vera–Gleb–Dina–Anna (a self-loop also counts as a cycle). Libraries like NetworkX provide these and hundreds more algorithms for real work.

## Applications

- Social networks: distances, communities, recommendations ("friends of friends").
- Web crawling (BFS from seed pages), garbage collection (DFS/BFS from roots to find reachable objects).
- Mazes, puzzles and game maps (BFS on grids).
- Network reliability (bridges and articulation points via DFS).
- Dependency analysis (lesson 5.3).

## Common mistakes

- **Not marking visited vertices**, causing infinite loops on cycles.
- **Marking visited too late** in BFS (when dequeued rather than enqueued), adding duplicates.
- **Adjacency matrices for huge sparse graphs** (O(V²) memory).
- **Recursive DFS on large graphs** in Python (recursion limit).
- **Forgetting disconnected parts** of the graph.

## Try it

A grid maze is given as strings, `#` for walls. How do you find the fewest steps from the top-left to the bottom-right?

Possible answer: treat each open cell as a vertex connected to its open up/down/left/right neighbours; run BFS from the start, recording distances (and parents to reconstruct the path); the distance at the target is the minimum number of steps (or it's unreachable if never visited). BFS is correct because every step costs the same.

## Summary

- Graphs model relationships; adjacency lists suit sparse graphs, matrices dense ones.
- BFS (queue) finds fewest-edge paths and distances; DFS (stack) finds components, cycles and more; both are O(V + E).
- Mark vertices when first discovered, handle disconnected parts, and use libraries for heavy lifting.

## Key terms

- **Vertex / edge:** A node / a connection in a graph.
- **Adjacency list:** Each vertex's list of neighbours.
- **BFS:** Breadth-first search.
- **DFS:** Depth-first search.
- **Connected component:** A maximal set of mutually reachable vertices.
- **Cycle:** A path that returns to its start.
