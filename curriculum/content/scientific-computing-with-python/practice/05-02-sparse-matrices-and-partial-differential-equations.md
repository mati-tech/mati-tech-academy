---
title: Solve a PDE and prove it converges
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Solve a PDE of your choice with finite differences: 2D steady heat conduction in a plate with a hole or a heat source, 1D diffusion of a pollutant with a source, or the 1D wave equation on a string.

1. Derive the discretisation, build the sparse matrix with `diags`/`kron`, and state boundary conditions clearly.
2. For time-dependent problems, compare an explicit scheme (show the stability limit being exceeded) with an implicit scheme.
3. Run a convergence study on at least three grids and show the observed order of accuracy.
4. Compare solve times and memory for direct and iterative (CG or GMRES) solvers as the grid grows; try a preconditioner if you can.
5. Validate against an exact solution or a manufactured solution.

## What to hand in

A repository link and a text answer with plots, tables and discussion.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct discretisation and sparse assembly | 4 |
| Stability comparison | 3 |
| Convergence study | 4 |
| Solver comparison and validation | 4 |
