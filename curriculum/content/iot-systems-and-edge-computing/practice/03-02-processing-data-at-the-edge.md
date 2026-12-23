---
title: Build an edge processing pipeline
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

Using a real or synthetic sensor dataset (at least one day of readings at 1-minute or faster intervals, with at least one injected anomaly and one outage), build an edge pipeline in Python.

1. Implement report-on-change with a deadband and a heartbeat, and windowed aggregates (min/mean/max/count).
2. Implement an anomaly detector (EWMA band or similar) with hysteresis, a hard limit and protection against learning anomalies into the baseline.
3. Implement durable store-and-forward (for example with SQLite) and show that data survives a simulated restart during an outage.
4. Measure the reduction in messages and bytes compared with sending every raw reading.
5. Discuss what information is lost by your reduction and how you'd retain raw data for investigations.

## What to hand in

A repository or notebook link and a text answer with the measurements and discussion.

## How it's graded

| Criterion | Points |
| --- | --- |
| Deadband, heartbeat and aggregation | 4 |
| Anomaly detection quality | 4 |
| Durable store-and-forward | 4 |
| Measurement and discussion | 3 |
