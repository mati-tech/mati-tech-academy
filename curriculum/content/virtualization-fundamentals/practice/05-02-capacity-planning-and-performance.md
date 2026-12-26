---
title: Plan capacity and availability
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Collect a week of CPU, memory and disk usage from at least five machines (VMs, physical servers or your own computers) with a monitoring tool or scripts.
2. Size a virtual cluster for them with three years of growth, utilisation targets and N+1; compare two host models including per-core licensing.
3. If you have two or more hosts, perform a live migration and measure its duration; otherwise simulate pre-copy migration for your measured workloads.
4. Identify the VMs you would right-size and estimate the capacity freed.

## What to hand in

A link to your data and calculations, and a text answer with your sizing recommendation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Measured data | 3 |
| Correct sizing with N+1 and growth | 5 |
| Migration measurement or simulation | 4 |
| Right-sizing analysis | 3 |
