---
title: Informed search and heuristics
module: 2
position: 1
minutes: 45
objectives:
  - Use greedy and A* search
  - Design admissible heuristics
  - Measure search effort
skills: [ai-search-reasoning]
sources:
  - title: "Hart, Nilsson and Raphael: A formal basis for the heuristic determination of minimum cost paths (1968)"
    url: https://doi.org/10.1109/TSSC.1968.300136
  - title: "Russell and Norvig: AIMA, chapter 3.5 (informed search)"
    url: https://aima.cs.berkeley.edu/
  - title: "Amit Patel: Introduction to A*"
    url: https://www.redblobgames.com/pathfinding/a-star/introduction.html
---

## Why this matters

Blind search explores in every direction; a person planning a route heads roughly toward the destination. **Heuristics** give search that sense of direction: an estimate of how far each state is from the goal. **A\*** search, published by Hart, Nilsson and Raphael in 1968, combines the cost so far with that estimate and is still the workhorse of route planning, game pathfinding, robot navigation and puzzle solving. Designing good heuristics is one of the most practical skills in AI.

## Greedy search and A*

- **Greedy best-first search** expands the state that looks closest to the goal by the heuristic h(n). Fast, but not optimal.
- **A\*** expands the state with the lowest **f(n) = g(n) + h(n)**: cost so far plus estimated cost to go. If h never overestimates the true remaining cost (**admissible**), A* finds an optimal solution; if it's also **consistent**, A* never needs to re-expand states.

The example runs greedy search and A* on the Romania map with straight-line distances to Bucharest as the heuristic (admissible: no road is shorter than a straight line), and compares with uniform-cost search (A* with h = 0):

```python
import heapq
roads = {("Arad","Zerind"):75,("Arad","Sibiu"):140,("Arad","Timisoara"):118,("Zerind","Oradea"):71,("Oradea","Sibiu"):151,
 ("Timisoara","Lugoj"):111,("Lugoj","Mehadia"):70,("Mehadia","Drobeta"):75,("Drobeta","Craiova"):120,("Craiova","Rimnicu Vilcea"):146,
 ("Craiova","Pitesti"):138,("Sibiu","Rimnicu Vilcea"):80,("Sibiu","Fagaras"):99,("Rimnicu Vilcea","Pitesti"):97,("Fagaras","Bucharest"):211,
 ("Pitesti","Bucharest"):101,("Bucharest","Giurgiu"):90,("Bucharest","Urziceni"):85,("Urziceni","Hirsova"):98,("Hirsova","Eforie"):86,
 ("Urziceni","Vaslui"):142,("Vaslui","Iasi"):92,("Iasi","Neamt"):87}
graph = {}
for (a, b), d in roads.items(): graph.setdefault(a, {})[b] = d; graph.setdefault(b, {})[a] = d
sld = {"Arad": 366, "Bucharest": 0, "Craiova": 160, "Drobeta": 242, "Eforie": 161, "Fagaras": 176, "Giurgiu": 77, "Hirsova": 151,
       "Iasi": 226, "Lugoj": 244, "Mehadia": 241, "Neamt": 234, "Oradea": 380, "Pitesti": 100, "Rimnicu Vilcea": 193, "Sibiu": 253,
       "Timisoara": 329, "Urziceni": 80, "Vaslui": 199, "Zerind": 374}      # straight-line distance to Bucharest (km)
def best_first(start, goal, priority):
    frontier, best, expanded = [(priority(0, start), 0, [start])], {start: 0}, []
    while frontier:
        _, g, path = heapq.heappop(frontier); node = path[-1]; expanded.append(node)
        if node == goal: return path, g, expanded
        for nb, d in graph[node].items():
            if g + d < best.get(nb, float("inf")):
                best[nb] = g + d; heapq.heappush(frontier, (priority(g + d, nb), g + d, path + [nb]))
for name, pr in [("uniform-cost (h = 0)", lambda g, n: g), ("greedy (h only)", lambda g, n: sld[n]), ("A* (g + h)", lambda g, n: g + sld[n])]:
    path, g, exp = best_first("Arad", "Bucharest", pr)
    print(f"{name:22} {g} km, {len(exp):2d} expansions, route: {' -> '.join(path)}")
```

```text
uniform-cost (h = 0)   418 km, 13 expansions, route: Arad -> Sibiu -> Rimnicu Vilcea -> Pitesti -> Bucharest
greedy (h only)        450 km,  4 expansions, route: Arad -> Sibiu -> Fagaras -> Bucharest
A* (g + h)             418 km,  6 expansions, route: Arad -> Sibiu -> Rimnicu Vilcea -> Pitesti -> Bucharest
```

Greedy search rushes toward Bucharest through Fagaras and finds a longer route. A* finds the optimal 418 km route like uniform-cost search, but expands fewer states, because the heuristic steers it away from cities in the wrong direction.

## Better heuristics, less search

For the 8-puzzle, two admissible heuristics are the number of misplaced tiles and the sum of each tile's **Manhattan distance** from its goal square. Manhattan distance is never smaller than misplaced tiles (it **dominates**), so it's more informed. The example solves random puzzles with A* using each, and with h = 0:

```python
import heapq, random
goal = (1, 2, 3, 4, 5, 6, 7, 8, 0)
def neighbours(s):
    i = s.index(0); r, c = divmod(i, 3)
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if 0 <= r + dr < 3 and 0 <= c + dc < 3:
            j = (r + dr) * 3 + c + dc; t = list(s); t[i], t[j] = t[j], t[i]; yield tuple(t)
def misplaced(s): return sum(1 for i, v in enumerate(s) if v and v != goal[i])
def manhattan(s): return sum(abs(i // 3 - (v - 1) // 3) + abs(i % 3 - (v - 1) % 3) for i, v in enumerate(s) if v)
def astar(start, h):
    frontier, best, expanded = [(h(start), 0, start)], {start: 0}, 0
    while frontier:
        f, g, s = heapq.heappop(frontier)
        if g > best[s]: continue
        expanded += 1
        if s == goal: return g, expanded
        for n in neighbours(s):
            if g + 1 < best.get(n, 99): best[n] = g + 1; heapq.heappush(frontier, (g + 1 + h(n), g + 1, n))
rng = random.Random(4); puzzles = []
for _ in range(5):
    s = goal
    for _ in range(60): s = rng.choice(list(neighbours(s)))        # scramble by random legal moves (always solvable)
    puzzles.append(s)
for name, h in [("h = 0 (uniform-cost)", lambda s: 0), ("misplaced tiles", misplaced), ("Manhattan distance", manhattan)]:
    res = [astar(p, h) for p in puzzles]
    print(f"{name:22} solution lengths {[r[0] for r in res]}, states expanded on average {sum(r[1] for r in res) / len(res):8,.0f}")
```

```text
h = 0 (uniform-cost)   solution lengths [18, 20, 12, 6, 10], states expanded on average   13,312
misplaced tiles        solution lengths [18, 20, 12, 6, 10], states expanded on average    1,021
Manhattan distance     solution lengths [18, 20, 12, 6, 10], states expanded on average      161
```

All three find the same optimal solution lengths (all heuristics are admissible), but the effort differs by orders of magnitude: misplaced tiles cuts the search substantially, and Manhattan distance cuts it much further. Good heuristics often come from **relaxed problems** (Manhattan distance is the exact cost if tiles could slide through each other), from precomputed **pattern databases**, or from learned estimates.

## Common mistakes

- **Inadmissible heuristics** when optimality matters (overestimates can hide the best path).
- **Expensive heuristics** that cost more than the search they save.
- **Greedy search** where route quality matters.
- **Ignoring memory**: A* keeps the frontier in memory; use IDA* or bounded variants for huge spaces.
- **Forgetting to handle re-reached states** with lower cost.

## Try it

You're planning routes for a delivery robot on a grid warehouse where it can move in four directions, each move costs 1, and some cells are blocked. Suggest an admissible heuristic and say whether straight-line (Euclidean) distance or Manhattan distance is better.

Possible answer: both are admissible because blocked cells only make routes longer, but Manhattan distance (|dx| + |dy|) is better: with four-directional moves it's the exact cost on an empty grid and never smaller than the Euclidean distance, so it dominates and A* expands fewer cells. (With diagonal moves allowed, the octile distance would be the right choice.)

## Summary

- Heuristics estimate distance to the goal; greedy search follows them alone, A* uses f = g + h.
- With an admissible (and consistent) heuristic, A* is optimal and usually far more efficient than uninformed search.
- More informed (dominating) heuristics expand fewer states; relaxed problems are a good source of heuristics.

## Key terms

- **Heuristic:** An estimate of the cost from a state to the goal.
- **A\*:** Search expanding states by cost so far plus heuristic estimate.
- **Admissible:** Never overestimating the true remaining cost.
- **Consistent:** h(n) ≤ cost(n, n') + h(n') for every step.
- **Dominance:** One admissible heuristic being at least as large as another everywhere.
