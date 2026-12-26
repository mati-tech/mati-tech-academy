---
title: Platforms and timing
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Model an ECU's software as AUTOSAR-style components with ports, data types and runnables (in a table, YAML or a tool), and write a checker that finds unconnected ports, type mismatches and multiple writers.
2. Define a task set of at least six tasks with periods and WCETs; perform response-time analysis by hand or with code, then add blocking and show its effect.
3. Estimate the worst-case end-to-end latency of a cause–effect chain crossing two ECUs and a CAN bus.
4. Propose two changes that would reduce the worst-case latency.

## What to hand in

A link to your model, checker and analysis, and a text answer with results.

## How it's graded

| Criterion | Points |
| --- | --- |
| Component model and checker | 5 |
| Response-time analysis with blocking | 5 |
| End-to-end latency estimate | 3 |
| Improvement proposals | 2 |
