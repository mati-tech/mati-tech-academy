---
title: Batch and streaming inference
module: 3
position: 3
minutes: 40
objectives:
  - Choose between online, batch and streaming
  - Run batch scoring jobs
  - Roll out models safely
skills: [ml-model-deployment]
sources:
  - title: "Chip Huyen: Designing Machine Learning Systems, chapter 7 (deployment)"
    url: https://www.oreilly.com/library/view/designing-machine-learning/9781098107956/
  - title: "Google SRE workbook: Canarying releases"
    url: https://sre.google/workbook/canarying-releases/
  - title: "AWS SageMaker: Shadow tests"
    url: https://docs.aws.amazon.com/sagemaker/latest/dg/shadow-tests.html
---

## Why this matters

Not every model needs a real-time API. A churn model whose scores feed a weekly retention campaign can run as a nightly **batch** job, cheaper and simpler than a 24/7 service. A fraud model must answer **online** within milliseconds. A recommendation model may update from a **stream** of clicks. Choosing the right pattern saves cost and complexity, and deploying any new model safely (shadow, canary, rollback) keeps a bad model from hurting users.

## Three patterns

| | Batch | Online (request/response) | Streaming |
|---|---|---|---|
| When predictions are made | On a schedule, for many records | When a request arrives | As events arrive |
| Latency need | Minutes to hours | Milliseconds | Seconds |
| Typical uses | Churn lists, credit limit reviews, demand forecasts | Fraud checks, search ranking, pricing | Anomaly detection on sensors, live recommendations |
| Infrastructure | Scheduler + data warehouse/Spark | API service, autoscaling | Kafka/Kinesis + stream processors (Flink, Spark Streaming) |
| Features | Can use heavy historical features | Must be available quickly (feature store) | Windowed aggregates |

Batch predictions can also be **precomputed** and served from a key-value store, giving online speed with batch simplicity when inputs change slowly.

## A batch scoring job

The example scores a large customer table in chunks (to bound memory), writes results with the model version and run date, and reports simple run statistics, as a nightly job would:

```python
import time, tempfile, os
import numpy as np, pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(8)
cols = ["tenure", "fee", "calls"]
train = pd.DataFrame({"tenure": rng.integers(1, 72, 5000), "fee": rng.normal(30, 8, 5000), "calls": rng.poisson(1.5, 5000)})
model = make_pipeline(StandardScaler(), LogisticRegression()).fit(train, ((train.calls > 2) ^ (rng.random(5000) < 0.2)).astype(int))
d = tempfile.mkdtemp()
pd.DataFrame({"customer_id": np.arange(1_000_000), "tenure": rng.integers(1, 72, 1_000_000),
              "fee": rng.normal(30, 8, 1_000_000).round(2), "calls": rng.poisson(1.5, 1_000_000)}).to_csv(f"{d}/customers.csv", index=False)
t0, written, high = time.perf_counter(), 0, 0
out = f"{d}/scores_2026-12-26.csv"
for i, chunk in enumerate(pd.read_csv(f"{d}/customers.csv", chunksize=200_000)):
    p = model.predict_proba(chunk[cols])[:, 1]
    res = pd.DataFrame({"customer_id": chunk.customer_id, "churn_probability": p.round(4), "model_version": "churn-3.1.0", "scored_on": "2026-12-26"})
    res.to_csv(out, mode="a", header=(i == 0), index=False)
    written += len(res); high += int((p > 0.7).sum())
print(f"scored {written:,} customers in {time.perf_counter() - t0:.1f} s; {high:,} above 0.7 sent to the retention team")
print(f"output {os.path.getsize(out) / 1e6:.0f} MB, first rows:\n{pd.read_csv(out, nrows=3).to_string(index=False)}")
```

```text
scored 1,000,000 customers in 1.2 s; 65,284 above 0.7 sent to the retention team
output 37 MB, first rows:
 customer_id  churn_probability model_version  scored_on
           0             0.1136   churn-3.1.0 2026-12-26
           1             0.3884   churn-3.1.0 2026-12-26
           2             0.3794   churn-3.1.0 2026-12-26
```

A million customers in seconds on one CPU, with no always-on service. In production the same job would read from the warehouse, write to a table, run in an orchestrator with retries and alert if row counts or the share of high scores look unusual (a sudden jump to 40% high-risk usually means a data problem, not a churn crisis).

## Rolling out new models safely

- **Shadow deployment**: the new model receives a copy of live traffic and its predictions are logged, not used. Compare with the champion for agreement, latency and errors.
- **Canary**: send a small share of traffic (1–5%) to the new model, watch business and technical metrics, then increase gradually.
- **A/B test**: split users randomly for long enough to measure business impact with statistics.
- **Blue/green**: run old and new side by side and switch traffic at once, keeping the old ready for instant rollback.
- **Rollback**: point the alias back to the previous version (lesson 2.3) as soon as metrics degrade.

## Common mistakes

- **Building real-time serving** when batch would do.
- **Batch jobs without checks** on output volume and distribution.
- **Releasing to 100% of traffic at once.**
- **A/B tests stopped too early** on noisy metrics.
- **No rollback rehearsal.**

## Try it

A bank wants a new credit-limit model live next week. Limits are reviewed monthly; customers rarely change income. Recommend a serving pattern and rollout.

Possible answer: batch scoring monthly (or weekly) into a table used by the limits system, since decisions aren't real-time and inputs change slowly; roll out with a shadow period (score with both models for one cycle and compare decisions, especially customers whose limits would change), then a canary on a small random share of customers with close monitoring of defaults and complaints, human review of extreme changes, and the ability to revert to the old scores immediately. Document the change for regulators.

## Summary

- Choose batch, online or streaming inference by latency needs, cost and feature availability; precompute when inputs change slowly.
- Batch jobs process data in chunks, record model version and date, and check output volumes and distributions.
- Roll out new models with shadow, canary, A/B or blue/green deployments and rehearsed rollback.

## Key terms

- **Batch inference:** Scoring many records on a schedule.
- **Online inference:** Scoring individual requests in real time.
- **Shadow deployment:** Running a new model on live traffic without using its outputs.
- **Canary release:** Sending a small share of traffic to a new version.
- **Blue/green deployment:** Switching between two complete environments.
