---
title: "Capstone: an end-to-end ML system in production"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Take a realistic prediction problem (churn, demand forecasting, delivery time, fraud, price estimation) on public or synthetic data, and build it as a production ML system, not a notebook. Deploy it on a free or low-cost platform, or locally with containers, and operate it for at least a few simulated time periods.

## Requirements

**Reproducible training (20 points)**

- Versioned data, pinned environment, tracked experiments, a validated training pipeline that produces a registered model with a manifest.

**Deployment (25 points)**

- A packaged model served by a tested API or batch job (choose and justify), with safe rollout (shadow or canary simulated) and rollback.

**Monitoring and retraining (25 points)**

- Monitoring of service, data quality, drift and performance across simulated periods; at least one drift event detected and handled with a documented retraining decision.

**Quality and governance (20 points)**

- CI with data, code and model tests; a model card with slice and, where relevant, fairness results; cost and latency measurements.

**Report (10 points)**

- A 4–6 page report on design decisions, results, business impact estimate and what you'd do next.

## What to hand in

A repository link with code, pipeline definitions, CI configuration, dashboards or reports and the written report, plus a short text summary.

## How it's graded

| Criterion | Points |
| --- | --- |
| Reproducible training | 20 |
| Deployment | 25 |
| Monitoring and retraining | 25 |
| Quality and governance | 20 |
| Report | 10 |
