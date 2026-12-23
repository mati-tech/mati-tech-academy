---
title: Pathfinding on a grid
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Implement A* yourself (in GDScript or Python) on a tile grid with walls and at least one high-cost terrain type, with 4- and 8-direction movement and appropriate heuristics. Visualise explored cells and the final path.
2. Compare the number of explored cells for A* and Dijkstra on three maps.
3. In Godot, make a top-down enemy chase the player around obstacles using either `NavigationAgent2D` with a navigation region or `AStarGrid2D`, recomputing the path at most a few times per second.
4. Explain your choice of heuristic and how you prevent corner cutting.

## What to hand in

A link to the code and a text answer with screenshots and the comparison table.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct A* with costs and heuristics | 6 |
| Comparison with Dijkstra | 3 |
| Working in-game pathfinding | 4 |
| Explanation | 2 |
