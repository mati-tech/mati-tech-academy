---
title: Build a BVH
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Add a BVH to your ray tracer or path tracer for triangle meshes:

1. Build with a median split, then with a binned surface area heuristic (SAH).
2. Implement nearest-first traversal with the slab test and Möller–Trumbore triangle intersection.
3. Render scenes with 1,000, 100,000 and (if feasible) 1 million triangles; measure build time, rays per second, and average box and triangle tests per ray for brute force (where feasible), median BVH and SAH BVH.
4. Verify that images are identical with and without the BVH.

## What to hand in

A link to your code, and a text answer with a results table, images and analysis.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct BVH build and traversal | 5 |
| SAH implementation | 3 |
| Thorough measurements | 4 |
| Correctness verification | 3 |
