---
title: Shortest paths
module: 5
position: 2
minutes: 40
objectives:
  - Use BFS for unweighted shortest paths
  - Implement Dijkstra's algorithm
  - Know when Bellman–Ford is needed
skills: [graph-and-dynamic-programming]
sources:
  - title: "Dijkstra (1959): A note on two problems in connexion with graphs"
    url: https://link.springer.com/article/10.1007/BF01386390
  - title: "Hart, Nilsson and Raphael (1968): A formal basis for the heuristic determination of minimum cost paths (A*)"
    url: https://ieeexplore.ieee.org/document/4082128
  - title: "Sedgewick and Wayne: Algorithms, 4th ed. (shortest paths)"
    url: https://algs4.cs.princeton.edu/44sp/
---

## Why this matters

Route planners, network routing protocols (OSPF uses Dijkstra's algorithm), logistics, game AI pathfinding, currency arbitrage detection and even spell-checker suggestions all compute shortest paths. Choosing the right algorithm depends on the graph: unweighted, weighted with non-negative costs, or with negative costs. Using BFS on a weighted graph, or Dijkstra with negative edges, gives wrong answers silently.

## Which algorithm?

| Graph | Algorithm | Time |
|---|---|---|
| Unweighted (all edges cost 1) | BFS | O(V + E) |
| Non-negative weights | **Dijkstra** with a binary heap | O((V + E) log V) |
| Non-negative weights + a good distance estimate | **A*** (Dijkstra guided by a heuristic) | Usually much faster in practice |
| Negative weights (no negative cycles) | **Bellman–Ford** | O(V·E); also detects negative cycles |
| All pairs, small dense graphs | Floyd–Warshall | O(V³) |
| Directed acyclic graph | Relax edges in topological order | O(V + E) |

## Dijkstra's algorithm

Keep tentative distances; repeatedly take the unvisited vertex with the smallest distance (from a priority queue), mark it final, and **relax** its edges (if going through it is shorter, update the neighbour). With non-negative weights, the first time a vertex is taken from the queue its distance is final.

```python
import heapq
roads = {  # travel times in minutes between towns (undirected)
    ("Kazan", "Zelenodolsk"): 40, ("Kazan", "Laishevo"): 55, ("Zelenodolsk", "Volzhsk"): 25,
    ("Laishevo", "Alekseevskoe"): 70, ("Kazan", "Vysokaya Gora"): 30, ("Vysokaya Gora", "Arsk"): 45,
    ("Arsk", "Volzhsk"): 120, ("Laishevo", "Volzhsk"): 150, ("Volzhsk", "Yoshkar-Ola"): 95, ("Arsk", "Yoshkar-Ola"): 160,
    ("Kazan", "Yoshkar-Ola"): 210,                     # a direct but slow old road
}
graph = {}
for (a, b), w in roads.items():
    graph.setdefault(a, []).append((b, w)); graph.setdefault(b, []).append((a, w))

def dijkstra(src):
    dist, prev, pq, pops = {src: 0}, {src: None}, [(0, src)], 0
    while pq:
        d, u = heapq.heappop(pq); pops += 1
        if d > dist[u]: continue                        # stale entry (lazy deletion)
        for v, w in graph[u]:
            if d + w < dist.get(v, float("inf")):
                dist[v], prev[v] = d + w, u; heapq.heappush(pq, (d + w, v))
    return dist, prev, pops

dist, prev, pops = dijkstra("Kazan")
route, node = [], "Yoshkar-Ola"
while node: route.append(node); node = prev[node]
print("fastest Kazan -> Yoshkar-Ola:", " -> ".join(reversed(route)), f"({dist['Yoshkar-Ola']} min)")
print("all travel times from Kazan:", dict(sorted(dist.items(), key=lambda kv: kv[1])))

# why BFS is wrong here: fewest roads is not fastest
from collections import deque
seen, q = {"Kazan": None}, deque(["Kazan"])
while q:
    u = q.popleft()
    for v, _ in graph[u]:
        if v not in seen: seen[v] = u; q.append(v)
r, node = [], "Yoshkar-Ola"
while node: r.append(node); node = seen[node]
r = r[::-1]; t = sum(roads.get((a, b), roads.get((b, a))) for a, b in zip(r, r[1:]))
print("fewest roads (BFS):", " -> ".join(r), f"({t} min)")

# Bellman-Ford detects a negative cycle (e.g. currency exchange rates as -log weights)
edges = [("A", "B", 1), ("B", "C", -2), ("C", "A", -1), ("C", "D", 3)]
d = {v: float("inf") for v in "ABCD"}; d["A"] = 0
for _ in range(3):
    for u, v, w in edges:
        if d[u] + w < d[v]: d[v] = d[u] + w
print("negative cycle present:", any(d[u] + w < d[v] for u, v, w in edges))
```

```text
fastest Kazan -> Yoshkar-Ola: Kazan -> Zelenodolsk -> Volzhsk -> Yoshkar-Ola (160 min)
all travel times from Kazan: {'Kazan': 0, 'Vysokaya Gora': 30, 'Zelenodolsk': 40, 'Laishevo': 55, 'Volzhsk': 65, 'Arsk': 75, 'Alekseevskoe': 125, 'Yoshkar-Ola': 160}
fewest roads (BFS): Kazan -> Yoshkar-Ola (210 min)
negative cycle present: True
```

Dijkstra finds the fastest route via Zelenodolsk and Volzhsk, while BFS (fewest roads) picks the direct old road: one road, but 210 minutes instead of 160. Weights matter. Bellman–Ford's extra pass shows that distances can keep decreasing forever around the A–B–C loop, a negative cycle; with exchange rates converted to −log weights, that's an arbitrage opportunity.

## Real-world scale

Road networks have tens of millions of vertices; navigation apps answer queries in milliseconds using preprocessing techniques (contraction hierarchies, hub labels) on top of Dijkstra and A*. Games use A* on grids or navigation meshes with a distance heuristic that never overestimates (so paths stay optimal).

## Common mistakes

- **BFS on weighted graphs.**
- **Dijkstra with negative edges** (wrong results).
- **Not skipping stale heap entries** (correct but slower).
- **Inadmissible A* heuristics** that overestimate, giving non-optimal paths.
- **Reconstructing paths without storing predecessors.**

## Try it

In a city grid where each move costs 1 but entering a "hill" cell costs 5, which algorithm finds the cheapest route, and what heuristic would A* use?

Possible answer: weights are non-negative but not uniform, so use Dijkstra (or A*). An admissible A* heuristic is the Manhattan distance to the goal multiplied by the minimum step cost (1), since it never overestimates the remaining cost; A* then explores far fewer cells than Dijkstra while still finding the optimal path.

## Summary

- Use BFS for unweighted graphs, Dijkstra for non-negative weights, A* with an admissible heuristic for faster point-to-point search, Bellman–Ford for negative weights and cycle detection.
- Dijkstra relaxes edges from the closest unfinished vertex using a priority queue, O((V + E) log V).
- Fewest edges isn't cheapest; negative cycles make shortest paths undefined (and can signal arbitrage).

## Key terms

- **Shortest path:** The minimum-total-weight path between vertices.
- **Relaxation:** Updating a distance if a shorter route is found.
- **Dijkstra's algorithm:** Shortest paths with non-negative weights.
- **A\*:** Dijkstra guided by a heuristic estimate.
- **Bellman–Ford:** Shortest paths with negative weights; detects negative cycles.
- **Admissible heuristic:** One that never overestimates.
