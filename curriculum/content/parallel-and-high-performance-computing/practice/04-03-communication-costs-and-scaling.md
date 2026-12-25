---
title: Build a performance model
kind: homework
submit: text
points: 15
minutes: 180
---

## Task

For your MPI solver (or a published parallel application with available scaling data):

1. Measure (or look up) latency and bandwidth for your system with a ping-pong benchmark (OSU Micro-Benchmarks or your own mpi4py script) for message sizes from 8 bytes to 8 MB; fit α and β.
2. Build a model of time per step: computation per rank (measured rate) plus halo communication plus collectives.
3. Compare model predictions with measured strong and weak scaling; explain differences.
4. Use the model to predict performance at 10× more processes and suggest the best process count for a given problem.

## What to hand in

A text answer with the benchmark data and fit, the model, comparison plots or tables and predictions.

## How it's graded

| Criterion | Points |
| --- | --- |
| Good latency–bandwidth measurements | 4 |
| Sound model | 4 |
| Honest comparison with measurements | 4 |
| Useful predictions | 3 |
