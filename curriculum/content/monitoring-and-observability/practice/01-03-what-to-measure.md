---
title: Choose what to measure
kind: homework
submit: text
points: 15
minutes: 75
---

## Task

Pick a real service you know or use (a mobile-money app, a university portal, a clinic booking system, an e-commerce site).

1. List its three most important **user journeys**.
2. For each journey, write RED metrics (names, types, labels) you would collect, and the percentile(s) you'd report for duration.
3. List the main **resources** behind it (servers, database, queue, external APIs) and their USE metrics.
4. Add two **business metrics** that would reveal a problem technical metrics might miss.
5. Using the Python example from lesson 1.3, create a latency sample with a slow tail of your choice and show how the average, p50, p95 and p99 differ. Explain which numbers you'd put on a dashboard and why.

## What to hand in

A text answer with your lists, the metric definitions, your Python output and explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| User journeys and RED metrics with sensible labels | 5 |
| Resources with USE metrics | 3 |
| Business metrics that add real value | 2 |
| Percentile experiment and explanation | 5 |
