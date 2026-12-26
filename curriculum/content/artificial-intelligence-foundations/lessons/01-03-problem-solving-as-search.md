---
title: Problem solving as search
module: 1
position: 3
minutes: 40
objectives:
  - Formulate search problems
  - Run breadth-first and depth-first search
  - Compare search strategies
skills: [ai-search-reasoning]
sources:
  - title: "Russell and Norvig: AIMA, chapter 3 (solving problems by searching)"
    url: https://aima.cs.berkeley.edu/
  - title: "Dijkstra: A note on two problems in connexion with graphs (1959)"
    url: https://doi.org/10.1007/BF01386390
  - title: "Python documentation: heapq"
    url: https://docs.python.org/3/library/heapq.html
---

## Why this matters

Many AI problems boil down to finding a sequence of actions that leads from where you are to where you want to be: a route across a city, moves that solve a puzzle, steps that assemble a product, a plan for a robot. **Search** is the general method: explore possible states systematically until you find a goal. Understanding the basic strategies, and what they cost in time and memory, is the foundation for everything from GPS navigation to game-playing programs.

## Formulating a search problem

1. **States**: what situations exist (which city you're in).
2. **Initial state**: where you start.
3. **Actions**: what you can do in each state (drive to a neighbouring city).
4. **Transition model**: the result of each action.
5. **Goal test**: are we there yet?
6. **Action cost**: what each step costs (road distance).

The search algorithm builds a **search tree** from the initial state, keeping a **frontier** of states to explore next and a set of states already reached.

## Uninformed strategies

- **Breadth-first search (BFS)**: explores level by level with a queue; finds the path with the fewest steps; memory-hungry.
- **Depth-first search (DFS)**: follows one path as deep as possible with a stack; little memory; may find long, poor paths.
- **Uniform-cost search (UCS)** (Dijkstra's algorithm): always expands the cheapest path so far, with a priority queue; finds the **lowest-cost** path.

The example runs all three on the classic road map of Romania from Russell and Norvig's textbook, from Arad to Bucharest, counting how many states each expands:

```python
import heapq
from collections import deque
roads = {("Arad","Zerind"):75,("Arad","Sibiu"):140,("Arad","Timisoara"):118,("Zerind","Oradea"):71,("Oradea","Sibiu"):151,
 ("Timisoara","Lugoj"):111,("Lugoj","Mehadia"):70,("Mehadia","Drobeta"):75,("Drobeta","Craiova"):120,("Craiova","Rimnicu Vilcea"):146,
 ("Craiova","Pitesti"):138,("Sibiu","Rimnicu Vilcea"):80,("Sibiu","Fagaras"):99,("Rimnicu Vilcea","Pitesti"):97,("Fagaras","Bucharest"):211,
 ("Pitesti","Bucharest"):101,("Bucharest","Giurgiu"):90,("Bucharest","Urziceni"):85,("Urziceni","Hirsova"):98,("Hirsova","Eforie"):86,
 ("Urziceni","Vaslui"):142,("Vaslui","Iasi"):92,("Iasi","Neamt"):87}
graph = {}
for (a, b), d in roads.items(): graph.setdefault(a, {})[b] = d; graph.setdefault(b, {})[a] = d
def cost(path): return sum(graph[a][b] for a, b in zip(path, path[1:]))
def bfs(start, goal):
    frontier, reached, expanded = deque([[start]]), {start}, 0
    while frontier:
        path = frontier.popleft(); expanded += 1
        if path[-1] == goal: return path, expanded
        for nb in sorted(graph[path[-1]]):
            if nb not in reached: reached.add(nb); frontier.append(path + [nb])
def dfs(start, goal):
    frontier, expanded = [[start]], 0
    while frontier:
        path = frontier.pop(); expanded += 1
        if path[-1] == goal: return path, expanded
        for nb in sorted(graph[path[-1]]):                 # the last pushed is expanded first
            if nb not in path: frontier.append(path + [nb])
def ucs(start, goal):
    frontier, best, expanded = [(0, [start])], {start: 0}, 0
    while frontier:
        g, path = heapq.heappop(frontier); expanded += 1
        if path[-1] == goal: return path, expanded
        for nb, d in graph[path[-1]].items():
            if g + d < best.get(nb, float("inf")): best[nb] = g + d; heapq.heappush(frontier, (g + d, path + [nb]))
for name, fn in [("breadth-first", bfs), ("depth-first", dfs), ("uniform-cost", ucs)]:
    path, expanded = fn("Arad", "Bucharest")
    print(f"{name:14} {len(path) - 1} steps, {cost(path)} km, {expanded:2d} expansions: {' -> '.join(path)}")
```

```text
breadth-first  3 steps, 450 km,  9 expansions: Arad -> Sibiu -> Fagaras -> Bucharest
depth-first    6 steps, 575 km, 12 expansions: Arad -> Zerind -> Oradea -> Sibiu -> Rimnicu Vilcea -> Pitesti -> Bucharest
uniform-cost   4 steps, 418 km, 13 expansions: Arad -> Sibiu -> Rimnicu Vilcea -> Pitesti -> Bucharest
```

Breadth-first search finds a route with the fewest roads (three), but it isn't the shortest in kilometres. Depth-first search, which here expands neighbours in reverse alphabetical order, wanders into a long detour. Uniform-cost search finds the truly shortest route by always extending the cheapest partial path, at the price of more expansions. That trade-off between solution quality and effort runs through all of search.

## Properties to compare

| Strategy | Complete? | Optimal? | Time | Memory |
|---|---|---|---|---|
| BFS | Yes (finite branching) | For equal step costs | O(b^d) | O(b^d) |
| DFS | Not in infinite spaces | No | O(b^m) | O(bm) |
| UCS | Yes (positive costs) | Yes | Depends on cost of the optimal path | Large |
| Iterative deepening | Yes | For equal step costs | O(b^d) | O(bd) |

Here b is the branching factor, d the depth of the shallowest solution, m the maximum depth. Exponential growth is why blind search fails on big problems, and why the next lesson adds **heuristics**.

## Common mistakes

- **Not tracking visited states**, causing loops and repeated work.
- **Using BFS when actions have different costs.**
- **DFS in infinite or very deep spaces** without a depth limit.
- **Formulating states with irrelevant detail**, exploding the search space.
- **Checking the goal too late or too early** for the algorithm's guarantees (UCS must test when expanding).

## Try it

Formulate the "8-puzzle" (a 3×3 sliding tile puzzle) as a search problem, and say which uninformed strategy you'd use.

Possible answer: states are arrangements of eight tiles and a blank (9!/2 = 181,440 reachable states); the initial state is the scrambled board; actions move the blank up, down, left or right where possible; the transition model swaps the blank with the neighbouring tile; the goal test compares with the solved arrangement; each move costs 1. Because all steps cost the same, BFS (or iterative deepening to save memory) finds a shortest solution; in practice A* with a heuristic (next lesson) is far faster.

## Summary

- A search problem has states, an initial state, actions, a transition model, a goal test and action costs.
- BFS finds the fewest steps, DFS uses little memory but can wander, UCS finds the lowest-cost path.
- Uninformed search grows exponentially with depth; heuristics are needed for large problems.

## Key terms

- **State space:** All states reachable from the initial state.
- **Frontier:** The set of paths or states waiting to be expanded.
- **Expansion:** Generating the successors of a state.
- **Uniform-cost search:** Search expanding the lowest-cost path first.
- **Branching factor:** The number of successors per state.
