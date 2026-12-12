---
title: "Capstone: full observability for a real service"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Take an application with at least three components (for example frontend, API and worker, with a database) and give it production-grade observability: the team should be able to detect, diagnose and learn from problems quickly. Then prove it by running a realistic incident.

## Requirements

**Instrumentation**

- RED metrics for every service (histograms with sensible buckets), business metrics, and job/queue metrics.
- Structured logs with trace IDs and no sensitive data.
- OpenTelemetry tracing across all services through a Collector, with manual spans for key steps and a sampling strategy.

**Platform**

- Prometheus (or a compatible backend), Grafana, Loki (or equivalent), Tempo/Jaeger and Alertmanager, all defined as code (Compose, Helm or similar).
- Exporters for hosts/containers and the database; blackbox probes for the user-facing endpoint.
- Links between signals: exemplars or panel links to traces, trace-to-logs, logs-to-traces.

**SLOs and alerts**

- At least two SLOs with documented SLIs, error budgets and a budget policy.
- Multi-window burn-rate alerts, plus at least two other justified alerts; all with runbooks, owners and tests (`promtool test rules`).
- Alertmanager routing, grouping and inhibition.

**Dashboards**

- A service overview template with variables, a SLO dashboard and an infrastructure dashboard, with deployment annotations, all provisioned from Git.

**Incident exercise**

- Introduce a realistic fault (a slow dependency, a bad release, a memory leak, a full disk), let the alerts fire, and respond as on-call: mitigate, communicate (a short status update) and resolve.
- Write a blameless postmortem with a timeline (from your telemetry), impact (in SLO terms), contributing factors and action items.

**Cost and data**

- Retention settings for each signal, cardinality checks, and a short estimate of storage per day.

## What to hand in

1. A link to the repository with all code and configuration and a README (architecture diagram, how to start everything, where to find each dashboard).
2. Screenshots or recordings: dashboards, a trace with linked logs, alerts firing and resolving.
3. The postmortem.
4. A written report (1,000–1,500 words): design decisions, what you would add for a real production system, and what the exercise taught you.

## How it's graded

| Criterion | Points |
| --- | --- |
| Instrumentation: metrics, logs, traces, consistent attributes | 20 |
| Platform as code with correlation between signals | 15 |
| SLOs, burn-rate alerts, runbooks and rule tests | 20 |
| Dashboards: useful, templated, provisioned | 10 |
| Incident exercise and blameless postmortem | 20 |
| Cost/retention thinking, README and report | 15 |

## Tips

- Get one request visible in metrics, logs and traces end to end before adding more.
- Keep the stack small enough to run on a laptop (lower retention, few replicas).
- Use fictional data only.
