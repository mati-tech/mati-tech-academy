---
title: An MPI heat solver
kind: homework
submit: [link, text]
points: 15
minutes: 300
---

## Task

Install MPI (Open MPI or MPICH) and mpi4py on your machine (it works on a laptop with several processes), or use a cluster.

1. Write a 2-D heat equation solver with MPI domain decomposition (1-D strips first, then 2-D blocks with `Create_cart`), halo exchange with `Sendrecv`, and a global `Allreduce` for a convergence or diagnostic value.
2. Verify the result against a serial NumPy version (maximum difference).
3. Measure strong scaling (fixed grid) and weak scaling (fixed grid per rank) for as many processes as you can.
4. Implement non-blocking halo exchange overlapping interior computation; compare times.

## What to hand in

A link to your code, and a text answer with verification, scaling tables or plots and the overlap comparison.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct decomposition and halo exchange | 5 |
| Verification against serial | 3 |
| Scaling measurements and explanation | 4 |
| Overlap implementation | 3 |
