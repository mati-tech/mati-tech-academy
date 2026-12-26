---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Design an MLOps setup
  - Show the course outcomes in a final quiz
skills: [ml-reproducibility-pipelines, ml-model-deployment, ml-monitoring-governance]
sources:
  - title: "Google Cloud: MLOps, continuous delivery and automation pipelines in machine learning"
    url: https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning
  - title: "Chip Huyen: Designing Machine Learning Systems"
    url: https://www.oreilly.com/library/view/designing-machine-learning/9781098107956/
  - title: "NIST AI Risk Management Framework"
    url: https://www.nist.gov/itl/ai-risk-management-framework
---

## Why this matters

You've followed a model through its whole production life: reproducible training and tracking, validated data and pipelines, evaluation and registries, packaging and serving, batch and safe rollouts, monitoring, drift and retraining, CI/CD, feature stores, governance, business impact and cost. This lesson combines them into a design and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | Silent failure; maturity levels; manifests with data hash, code, environment and seed; tracked, fair experiments |
| 2. Pipelines | Data validation gates; pipelines that prevent training-serving skew; champion/challenger with slice rules; registries |
| 3. Deployment | Safe serialisation with hashes; validated, versioned APIs; batch versus online; shadow, canary and rollback |
| 4. Monitoring | Inputs, predictions, outcomes and business; PSI and concept drift; triggered retraining and feedback loops |
| 5. Platforms | Tests for data, code and models; point-in-time features; model cards and fairness checks |
| 6. Practice | Business impact with A/B tests; overhead, batching and autoscaling for cost |

## Worked example: an MLOps design

**Situation:** an online grocery wants to predict delivery times shown to customers at checkout (real time, about 30 requests per second at peak).

1. **Data and features**: order, store, courier and traffic data; point-in-time features (current courier queue, store prep time over the last hour) from a feature store with online values.
2. **Reproducibility**: versioned daily snapshots, MLflow tracking, pinned images.
3. **Training pipeline**: nightly; validation gates; gradient boosting versus the current champion on the last two weeks, sliced by city and hour; promotion rules on mean absolute error and the share of orders arriving later than promised.
4. **Serving**: online API (validated inputs, model version in responses, p99 < 50 ms), two or more replicas with autoscaling; dynamic batching unnecessary at this load.
5. **Rollout**: shadow for a week, then canary by city; rollback by registry alias.
6. **Monitoring**: input drift and missing features, prediction distribution, actual versus predicted delivery time (labels arrive within hours), late-delivery rate, customer complaints.
7. **Retraining and governance**: triggered when error rises above a threshold; model card; check promises aren't systematically worse for some neighbourhoods.

## Common mistakes

- **No monitoring of outcomes** even when labels arrive quickly.
- **Skew between features at training and serving.**
- **Releasing without shadow or canary.**
- **Optimising offline metrics** instead of the business outcome.
- **Undocumented models.**

## Try it

Sketch, in seven lines, an MLOps setup for a model that flags suspicious insurance claims for human review (about 2,000 claims a day; labels from investigators arrive after weeks).

Possible answer: (1) daily batch scoring into the claims system queue (no real-time need); (2) versioned data snapshots, validation gates, tracked experiments; (3) monthly retraining pipeline with champion/challenger rules on precision at the review capacity and slice checks by claim type and region; (4) shadow month before switching; (5) monitoring of input drift, score distribution and investigator outcomes as they arrive, plus proxies such as early investigator flags; (6) feedback-loop protection: a random sample of unflagged claims reviewed to keep labels unbiased; (7) model card, fairness checks across customer groups, human decision always final.

## Where to go next

- Courses here: Deep Learning, Building Applications with Large Language Models, Kubernetes Fundamentals, CI/CD Pipelines, Monitoring and Observability, Data Analysis with pandas, Statistics for Data Analysis.
- Practice: take a model you've built and deploy it end to end on a free tier (a container service plus a scheduled batch job), with MLflow tracking and a drift report; contribute to open-source MLOps tools.
- Reading: *Designing Machine Learning Systems* (Chip Huyen), *Reliable Machine Learning* (Chen, Murphy et al.), Google's *Rules of Machine Learning*.

## Summary

- MLOps combines reproducibility, validated pipelines, careful evaluation, appropriate serving, safe rollouts, monitoring, retraining, testing and governance.
- Choices depend on latency needs, label delay, rate of change, risk and cost.
- The goal is a model that keeps delivering measurable value safely, not just one that scored well once.

## Key terms

- **MLOps design:** A plan covering the model's data, training, serving, monitoring and governance.
- **Label delay:** Time between prediction and known outcome.
- **Promotion rule:** A condition for replacing the champion.
- **Shadow deployment:** Running a model on live traffic without acting on it.
- **Model card:** Documentation of a model's purpose, performance and limits.
