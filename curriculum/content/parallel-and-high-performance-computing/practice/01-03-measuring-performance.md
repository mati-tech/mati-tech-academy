---
title: Benchmark and profile a real program
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Choose a program you use or wrote (data analysis script, simulation, image processing) that runs for at least a few seconds.

1. Write a benchmark script that warms up, repeats runs, and reports minimum, median and spread; record the environment (CPU, memory, versions).
2. Profile it (cProfile/py-spy for Python, perf or gprof for compiled code) and identify the top three hotspots.
3. Measure your machine's memory bandwidth and matrix-multiply speed (lesson 1.2) and place the main hotspot on a roofline: memory- or compute-bound?
4. Estimate the parallel fraction and predict speed-up on 4, 8 and 64 cores with Amdahl's law.

## What to hand in

A link to your scripts, and a text answer with timings, profile output, roofline placement and predictions.

## How it's graded

| Criterion | Points |
| --- | --- |
| Sound benchmarking method | 4 |
| Correct hotspot identification | 4 |
| Reasonable roofline analysis | 4 |
| Amdahl predictions with justification | 3 |
