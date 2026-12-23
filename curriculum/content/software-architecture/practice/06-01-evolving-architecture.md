---
title: Migration plan
kind: homework
submit: text
points: 15
minutes: 180
---

## Task

Take a legacy system (real or a described case: a 10-year-old PHP monolith with one shared MySQL database handling catalogue, orders, payments and customer accounts) and write a migration plan towards a target architecture of your choice.

1. Describe the current state and the problems in business terms.
2. Define the target architecture with C4 container sketches and ADR summaries.
3. Choose the first capability to extract, using hotspot and boundary reasoning.
4. Plan the steps with strangler fig and/or branch by abstraction, data migration phases, shadow comparison and rollback points.
5. Define success metrics and a one-page summary for leadership.

## What to hand in

A text answer with the plan, diagrams and summary.

## How it's graded

| Criterion | Points |
| --- | --- |
| Current state and problems | 2 |
| Target architecture | 3 |
| Justified first extraction | 3 |
| Incremental, reversible steps including data | 5 |
| Metrics and leadership summary | 2 |
