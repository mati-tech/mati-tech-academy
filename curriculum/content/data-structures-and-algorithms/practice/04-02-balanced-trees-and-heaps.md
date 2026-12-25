---
title: Priority queue scheduler
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Implement a binary min-heap class (push, pop, peek, heapify) and test it against `heapq`.
2. Use it to build a task scheduler: tasks have priorities and arrival times; equal priorities run in arrival order; support changing a task's priority (lazy deletion or an index map).
3. Simulate a day of tasks (random arrivals and durations, a single worker) and report average and maximum waiting time per priority level.
4. Compare your heap with a sorted list using `bisect.insort` for 10,000 to 1,000,000 operations.

## What to hand in

A link to your code, and a text answer with simulation results and the performance comparison.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct heap with tests | 4 |
| Scheduler with fair tie-breaking and priority changes | 5 |
| Simulation analysis | 3 |
| Performance comparison | 3 |
