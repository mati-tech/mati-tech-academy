---
title: Route planner
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Build a small route planner on a real or realistic map:

1. Create a weighted graph from a dataset (for example a city's metro network with travel times, or an OpenStreetMap extract converted to nodes and edges) with at least 200 vertices.
2. Implement BFS (fewest stops), Dijkstra (fastest) and A* (fastest, with a straight-line distance heuristic divided by maximum speed).
3. Compare routes and the number of vertices each algorithm explores for 20 random origin–destination pairs.
4. Add a constraint (avoid a closed station or road) and show how routes change.
5. Verify Dijkstra and A* give equal costs on all pairs.

## What to hand in

A link to your code and data, and a text answer with comparisons and verification.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct graph construction | 3 |
| Correct BFS, Dijkstra and A* | 6 |
| Insightful comparison | 3 |
| Verification and constraint handling | 3 |
