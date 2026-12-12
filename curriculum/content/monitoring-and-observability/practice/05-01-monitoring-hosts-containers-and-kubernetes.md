---
title: Monitor a small platform
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Choose one of these environments:

- A Linux VM or two running a web app and PostgreSQL, or
- A local Kubernetes cluster (kind/k3d) running a demo app.

1. Install the right exporters (node_exporter and postgres_exporter, or kube-prometheus-stack) and show all targets healthy.
2. Build or import dashboards for hosts (USE) and for the database or Kubernetes workloads, and explain three panels you'd look at first in an incident.
3. Write queries for: memory use vs limit per container (or per process/host), restarts in the last hour, database connections vs maximum, and disk predicted to fill within 4 hours.
4. Add blackbox probes for the app's main page and certificate (a self-signed one is fine locally).
5. Run a short k6 load test against the app and identify, from your dashboards, which resource saturates first.

## What to hand in

A link to your configuration and a text answer with screenshots or query results for steps 1–5 and a paragraph on the bottleneck you found.

## How it's graded

| Criterion | Points |
| --- | --- |
| Exporters and targets working | 4 |
| Dashboards with meaningful explanations | 4 |
| Correct queries | 5 |
| Blackbox probes | 3 |
| Load test with bottleneck analysis | 4 |
