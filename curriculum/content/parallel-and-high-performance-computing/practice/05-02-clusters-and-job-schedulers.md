---
title: Run a parameter sweep on a cluster
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Using a cluster you have access to (university HPC, a cloud cluster with Slurm, or a local Slurm installation in containers for practice):

1. Write a small simulation or analysis that takes parameters and writes a result file.
2. Create a Slurm job array for at least 50 parameter combinations with sensible resource requests and a concurrency limit.
3. Collect results with a post-processing script.
4. Use `sacct` to report actual run time, memory and CPU efficiency per task; adjust your resource requests accordingly.
5. Write a one-page "how to run" guide that someone else could follow.

## What to hand in

A link to your scripts and guide, and a text answer with the `sacct` summary and what you changed.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct job array script | 4 |
| Working results collection | 3 |
| Resource usage analysis and tuning | 5 |
| Clear guide | 3 |
