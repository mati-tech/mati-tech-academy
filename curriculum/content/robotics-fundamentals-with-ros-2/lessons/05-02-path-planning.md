---
title: Path planning
module: 5
position: 2
minutes: 40
objectives:
  - Plan paths with A*
  - Account for robot size
  - Compare global and local planning
skills: [robot-estimation-navigation]
sources:
  - title: "Hart, Nilsson and Raphael: A formal basis for the heuristic determination of minimum cost paths (1968)"
    url: https://ieeexplore.ieee.org/document/4082128
  - title: "Nav2: Costmap 2D and inflation layer"
    url: https://docs.nav2.org/configuration/packages/configuring-costmaps.html
  - title: "LaValle: Planning Algorithms (free online)"
    url: https://lavalle.pl/planning/
---

## Why this matters

Given a map and a goal, the robot needs a route that's short, safe and drivable. **Global planners** find a path across the whole map (A*, Dijkstra, sampling-based planners such as RRT); **local planners** or controllers follow it while reacting to obstacles that appear (a person stepping out, a pallet left in an aisle). Planning also has to respect the robot's size: the map shows walls as thin lines, but a 60 cm wide robot can't pass through a 40 cm gap.

## A* in brief

A* searches a graph (grid cells) for the cheapest path from start to goal. For each cell n it computes f(n) = g(n) + h(n): g is the cost from the start so far, h is a **heuristic** estimate of the remaining cost (for example straight-line distance). It always expands the cell with the lowest f. If h never overestimates the true cost (it's **admissible**), A* finds an optimal path, usually exploring far fewer cells than Dijkstra's algorithm (which is A* with h = 0).

## Costmaps and inflation

Nav2 plans on **costmaps**: layers combining the static map, live sensor obstacles and an **inflation layer** that spreads cost around obstacles. Cells closer than the robot's radius are **lethal** (the robot's centre can't go there); cost then decays with distance, so paths prefer the middle of corridors.

## Planning on an inflated grid

```python
import heapq, numpy as np
grid = np.zeros((20, 40), int)
grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = 1
grid[1:14, 12] = 1; grid[6:19, 26] = 1                           # two internal walls make a zig-zag
grid[10:12, 18:21] = 1                                             # a pallet in the middle
def inflate(g, radius_cells, decay=3.0):
    occ = np.argwhere(g == 1); cost = np.zeros(g.shape)
    for y in range(g.shape[0]):
        for x in range(g.shape[1]):
            d = np.min(np.hypot(occ[:, 0] - y, occ[:, 1] - x))
            cost[y, x] = np.inf if d <= radius_cells else 25 * np.exp(-(d - radius_cells) / decay)
    return cost
def astar(cost, start, goal, use_h=True):
    open_, g, came, expanded = [(0, start)], {start: 0}, {}, 0
    while open_:
        _, cur = heapq.heappop(open_); expanded += 1
        if cur == goal:
            path = [cur]
            while cur in came: cur = came[cur]; path.append(cur)
            return path[::-1], expanded
        for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
            n = (cur[0] + dy, cur[1] + dx)
            if not np.isfinite(cost[n]): continue
            step = np.hypot(dy, dx) * (1 + cost[n])
            if g[cur] + step < g.get(n, np.inf):
                g[n] = g[cur] + step; came[n] = cur
                h = np.hypot(goal[0] - n[0], goal[1] - n[1]) if use_h else 0
                heapq.heappush(open_, (g[n] + h, n))
    return None, expanded
start, goal = (3, 3), (16, 36)
for name, radius in [("point robot", 0), ("robot radius 2 cells", 2)]:
    cost = inflate(grid, radius)
    path, n_exp = astar(cost, start, goal)
    _, n_dij = astar(cost, start, goal, use_h=False)
    print(f"{name}: path length {len(path)} cells, A* expanded {n_exp} cells, Dijkstra expanded {n_dij}")
    canvas = np.where(grid == 1, "#", np.where(np.isinf(cost), ":", ".")).astype(object)
    for y, x in path: canvas[y, x] = "*"
    canvas[start], canvas[goal] = "S", "G"
    if radius: print("\n".join("".join(r) for r in canvas))
```

```text
point robot: path length 50 cells, A* expanded 803 cells, Dijkstra expanded 819
robot radius 2 cells: path length 51 cells, A* expanded 434 cells, Dijkstra expanded 435
########################################
#:::::::::::#::::::::::::::::::::::::::#
#:::::::::::#::::::::::::::::::::::::::#
#::S......::#::.........*****........::#
#::.*.....::#::.......**..:..*.......::#
#::..*....::#::...****...:::..*......::#
#::...*...::#::..*......::#::..*.....::#
#::...*...::#::.*.......::#::...*....::#
#::...*...::#::*..:::...::#::...*....::#
#::...*...::#::*.:::::..::#::...*....::#
#::...*...::#::*::###::.::#::...*....::#
#::...*...::#::*::###::.::#::...*....::#
#::...*...::#::*.:::::..::#::...*....::#
#::....*..::#::*..:::...::#::....*...::#
#::.....*..:::.*........::#::.....*..::#
#::......*..:.*.........::#::......*.::#
#::.......****..........::#::.......G::#
#:::::::::::::::::::::::::#::::::::::::#
#:::::::::::::::::::::::::#::::::::::::#
########################################
```

Both plans find a route through the zig-zag. A* expands only slightly fewer cells than Dijkstra here: the walls force a long detour, so the straight-line heuristic is a poor guide (in open spaces, the saving is much larger). With the robot's radius, the inflated lethal zone (":") keeps the robot's centre far enough from walls and the pallet that its body can't touch them, and the decaying cost discourages the path from hugging that zone where there's room, at the price of a slightly longer route. Grid A* paths are jagged; real planners smooth them (Nav2's Smac planner also respects the robot's turning limits) before a controller follows them.

## Global and local planning in Nav2

- **Planner server** (global): NavFn (Dijkstra/A*), Smac 2D, Smac Hybrid-A* (for car-like robots), Smac Lattice, Theta*.
- **Controller server** (local): DWB, Regulated Pure Pursuit, MPPI, which compute velocity commands at 20 Hz or so to follow the path while avoiding obstacles from the local costmap.
- **Behaviour trees** coordinate them: plan, follow, and if stuck, recover (clear costmaps, back up, wait) and replan.

## Common mistakes

- **No inflation**, so paths graze walls.
- **Robot footprint smaller than reality** in parameters.
- **Inadmissible heuristics** that miss shorter paths.
- **Replanning too rarely** in changing environments, or too often (wobbly paths).
- **Ignoring kinematic limits** (car-like robots can't turn on the spot).

## Try it

A warehouse robot plans paths that cut corners close to shelf ends, and occasionally clips them. Which Nav2 settings would you check?

Possible answer: the robot's footprint (polygon or radius) in the costmap configuration should match the real robot including payload; the inflation layer's `inflation_radius` and `cost_scaling_factor` (larger radius and gentler decay keep paths further from shelves); the controller's tolerance and lookahead (Regulated Pure Pursuit can cut corners with a long lookahead; enable its collision checking and curvature-based slowing); and the localisation accuracy, since a position error has the same effect as a too-small footprint.

## Summary

- Global planners such as A* find optimal paths on grids using a cost-so-far plus an admissible heuristic.
- Costmaps with inflation account for robot size and keep paths away from obstacles.
- Nav2 combines global planners, local controllers and behaviour trees with recoveries.

## Key terms

- **A*:** A best-first search using cost so far plus a heuristic.
- **Heuristic:** An estimate of the remaining cost to the goal.
- **Admissible:** A heuristic that never overestimates.
- **Costmap:** A grid of traversal costs combining maps and sensor data.
- **Inflation:** Spreading cost around obstacles to account for robot size and safety.
