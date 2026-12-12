---
title: Design for availability and recovery
kind: homework
submit: text
points: 20
minutes: 150
---

## Task

For a system of your choice (for example a mobile-money wallet for one country, or a hospital appointment system):

1. State the availability SLO, RPO and RTO and justify them from the business impact.
2. Draw the architecture with all components and dependencies (including third parties).
3. Calculate the expected availability using series/parallel arithmetic (a short Python script is fine) and identify the weakest links.
4. Improve the design until the calculation meets the SLO; explain each change and its cost.
5. Choose a DR strategy (backup-restore, pilot light, warm standby or active-active) and justify it against RPO, RTO and budget.
6. Write the failover runbook (10–15 steps) and a plan to test it.

## What to hand in

A text answer (2–3 pages) with diagrams, calculations (and code), the DR choice and the runbook.

## How it's graded

| Criterion | Points |
| --- | --- |
| Justified SLO, RPO and RTO | 3 |
| Complete dependency diagram | 3 |
| Correct availability calculations and weak points | 5 |
| Sensible improvements with costs | 4 |
| DR strategy, runbook and test plan | 5 |
