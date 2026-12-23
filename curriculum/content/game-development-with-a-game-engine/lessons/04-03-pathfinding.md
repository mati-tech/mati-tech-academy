---
title: Pathfinding
module: 4
position: 3
minutes: 30
objectives:
  - Explain grid graphs and A*
  - Use Godot navigation and AStarGrid2D
  - Choose heuristics
skills: [gameplay-programming]
sources:
  - title: "Red Blob Games: Introduction to A*"
    url: https://www.redblobgames.com/pathfinding/a-star/introduction.html
  - title: "Godot docs: 2D navigation overview"
    url: https://docs.godotengine.org/en/stable/tutorials/navigation/navigation_introduction_2d.html
  - title: "Godot docs: AStarGrid2D"
    url: https://docs.godotengine.org/en/stable/classes/class_astargrid2d.html
---

## Why this matters

An enemy that walks straight at the player gets stuck on the first wall. **Pathfinding** finds a route around obstacles, and it's used for enemies, NPCs, units in strategy games and even camera paths. **A\*** is the standard algorithm, and engines provide fast implementations, but knowing how it works lets you choose the right setup and debug strange paths.

## Graphs and grids

Pathfinding works on a **graph**: nodes (places) connected by edges (moves) with costs. A tile grid is a graph where each walkable cell connects to its neighbours (4 directions, or 8 with diagonals costing about 1.41). Terrain can add cost (mud costs 3, roads cost 1).

## A*

A* explores outwards from the start, always expanding the node with the lowest **f = g + h**:

- **g**: the cost of the path so far from the start,
- **h**: a **heuristic** estimate of the cost from here to the goal.

With a heuristic that never overestimates (an **admissible** one), A* finds the shortest path while exploring far fewer nodes than searching blindly (Dijkstra's algorithm, which is A* with h = 0).

```python
import heapq

grid = [
    "S....#....",
    ".##..#.##.",
    ".#...#..#.",
    ".#.###..#.",
    ".#......#G",
    "...####...",
]
H, W = len(grid), len(grid[0])
find = lambda ch: next((r, c) for r in range(H) for c in range(W) if grid[r][c] == ch)
start, goal = find("S"), find("G")

def astar(use_heuristic):
    h = (lambda p: abs(p[0] - goal[0]) + abs(p[1] - goal[1])) if use_heuristic else (lambda p: 0)   # Manhattan
    frontier, came, cost, expanded = [(h(start), start)], {start: None}, {start: 0}, 0
    while frontier:
        _, cur = heapq.heappop(frontier)
        expanded += 1
        if cur == goal:
            break
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cur[0] + dr, cur[1] + dc)
            if 0 <= nxt[0] < H and 0 <= nxt[1] < W and grid[nxt[0]][nxt[1]] != "#":
                new_cost = cost[cur] + 1
                if nxt not in cost or new_cost < cost[nxt]:
                    cost[nxt], came[nxt] = new_cost, cur
                    heapq.heappush(frontier, (new_cost + h(nxt), nxt))
    path, p = [], goal
    while p: path.append(p); p = came[p]
    return path[::-1], expanded

path, n_astar = astar(True)
_, n_dijkstra = astar(False)
rows = [list(r) for r in grid]
for r, c in path[1:-1]: rows[r][c] = "*"
print("\n".join("".join(r) for r in rows))
print(f"path length {len(path) - 1} moves; nodes expanded: A* {n_astar}, Dijkstra {n_dijkstra}")
```

```text
S***.#....
.##*.#.##.
.#**.#..#.
.#*###..#.
.#******#G
...####***
path length 17 moves; nodes expanded: A* 31, Dijkstra 35
```

Both find a shortest path; A* expands fewer nodes because the heuristic steers it towards the goal.

## Heuristics

| Movement | Heuristic |
|---|---|
| 4 directions | Manhattan: \|dx\| + \|dy\| |
| 8 directions | Octile or Chebyshev distance |
| Any angle | Euclidean distance |

An overestimating heuristic is faster but may give longer paths, sometimes an acceptable trade for many units.

## Pathfinding in Godot

- **Navigation regions and agents** (for free-form maps): add a `NavigationRegion2D` with a baked navigation polygon (or navigation layers on TileSet tiles), then give characters a `NavigationAgent2D`. Set `target_position`, and each physics frame move towards `get_next_path_position()`. Agents also support **avoidance** so crowds don't overlap.
- **AStarGrid2D** (for tile grids): set `region` and `cell_size`, mark solid cells with `set_point_solid()`, call `update()`, then `get_id_path(from, to)`.
- **AStar2D** for custom graphs (waypoints, rooms).

```gdscript
@onready var agent: NavigationAgent2D = $NavigationAgent2D
func _physics_process(delta: float) -> void:
	agent.target_position = player.global_position
	if agent.is_navigation_finished():
		return
	var next := agent.get_next_path_position()
	velocity = global_position.direction_to(next) * speed
	move_and_slide()
```

Recompute paths only when needed (target moved significantly, or on a timer) rather than every frame for every enemy.

## Common mistakes

- **Straight-line chasing** into walls.
- **Recomputing paths every frame** for hundreds of agents.
- **Navigation meshes not matching collisions**, so agents try to walk through walls or get stuck on corners (add agent radius margins).
- **Overestimating heuristics** without realising paths become longer.
- **Ignoring dynamic obstacles** (doors, other units).

## Try it

On the example grid, what would change if diagonal moves were allowed at cost 1.41, and which heuristic would you use?

Possible answer: paths could cut corners diagonally and become shorter in total cost, with fewer moves; use the octile heuristic (max(dx, dy) + 0.41 × min(dx, dy)), which is admissible for 8-direction movement. Usually you'd also forbid cutting diagonally between two blocked cells so units don't squeeze through wall corners.

## Summary

- Pathfinding searches a graph of walkable places; tile grids are graphs with neighbour edges and costs.
- A* expands nodes by f = g + h; admissible heuristics give shortest paths while exploring less than Dijkstra.
- In Godot use NavigationRegion2D with NavigationAgent2D for free-form maps, AStarGrid2D for tiles, and recompute paths sparingly.

## Key terms

- **Graph:** Nodes connected by edges with costs.
- **A\* algorithm:** Best-first search using path cost plus a heuristic.
- **Heuristic:** An estimate of the remaining cost to the goal.
- **Admissible heuristic:** One that never overestimates.
- **Navigation mesh:** Polygons describing walkable space.
- **NavigationAgent2D:** Godot's node for following navigation paths.
