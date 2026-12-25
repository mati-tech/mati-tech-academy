---
title: "Capstone: parallelise and scale a scientific code"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Take a computational problem from science, engineering or data analysis (an N-body simulation, a PDE solver, image processing over a large dataset, a Monte Carlo study, a graph algorithm, or an open-source code you contribute to) and make it fast on parallel hardware. Document the journey as a performance engineering study.

## Requirements

**Baseline and analysis (20 points)**

- A correct, efficient serial baseline with verification; a profile; a roofline or similar model of the main kernels; Amdahl estimate.

**Shared-memory parallelism (25 points)**

- Vectorisation and OpenMP (or Python processes, Numba threads, or a GPU version), with correct synchronisation, locality improvements and load balancing where relevant; strong-scaling results on one node.

**Distributed or accelerated scaling (25 points)**

- An MPI version with domain decomposition or task distribution (or a GPU version with data residency and kernel optimisation); strong and weak scaling results; a communication or transfer cost model compared with measurements.

**Engineering and reproducibility (20 points)**

- Job scripts, environment records, repeated measurements with variability, I/O and checkpointing appropriate to the problem, and a log of changes and their effects.

**Report (10 points)**

- A 6–10 page report: problem, method, results with plots, bottlenecks, energy or cost considerations, and what you'd do next.

## What to hand in

A repository link with code, scripts, raw data and the report.

## How it's graded

| Criterion | Points |
| --- | --- |
| Baseline and analysis | 20 |
| Shared-memory parallelism | 25 |
| Distributed or accelerated scaling | 25 |
| Engineering and reproducibility | 20 |
| Report | 10 |
