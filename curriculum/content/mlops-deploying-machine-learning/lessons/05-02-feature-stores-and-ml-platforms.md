---
title: Feature stores and ML platforms
module: 5
position: 2
minutes: 40
objectives:
  - Explain feature stores
  - Build point-in-time correct features
  - Compare ML platforms
skills: [ml-reproducibility-pipelines]
sources:
  - title: "Feast documentation"
    url: https://docs.feast.dev/
  - title: "pandas: merge_asof"
    url: https://pandas.pydata.org/docs/reference/api/pandas.merge_asof.html
  - title: "Uber Engineering: Meet Michelangelo, Uber's machine learning platform"
    url: https://www.uber.com/blog/michelangelo-machine-learning-platform/
---

## Why this matters

As organisations build more models, the same features get rebuilt again and again ("customer's orders in the last 30 days" in five slightly different versions), training and serving compute them differently (lesson 2.2), and training data accidentally includes information from the future, making models look better offline than they are. **Feature stores** define features once, compute them consistently for training and serving, and build **point-in-time correct** training sets. ML platforms bundle feature stores with training, registries and serving.

## What a feature store does

- **Registry**: named, documented, versioned feature definitions with owners.
- **Offline store**: historical feature values (in a warehouse or lake) for building training sets.
- **Online store**: the latest values in a low-latency database (Redis, DynamoDB) for serving.
- **Materialisation**: jobs that compute features and keep both stores in sync.
- **Point-in-time joins**: for each training example, the feature values as they were **at that moment**.

Examples: Feast (open source), Tecton, Hopsworks, Databricks Feature Store, SageMaker and Vertex AI feature stores.

## Point-in-time correctness

Suppose we train a model to predict whether a customer will churn, using "number of support calls so far". If the training set joins each label with the customer's **current** call count, it includes calls that happened after the prediction date, often the very complaints that preceded leaving. The model learns from the future and looks great offline, then disappoints in production. The example compares a naive join with a point-in-time join using `merge_asof`:

```python
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
rng = np.random.default_rng(40)
n = 3000
customers = pd.DataFrame({"customer_id": range(n), "churned": rng.random(n) < 0.25})
events = []
for cid, churned in zip(customers.customer_id, customers.churned):
    for _ in range(rng.poisson(1.2)): events.append((cid, pd.Timestamp("2026-01-01") + pd.Timedelta(days=int(rng.integers(0, 150)))))
    if churned:                                             # angry calls in the weeks before leaving, AFTER the prediction date
        for _ in range(rng.poisson(3)): events.append((cid, pd.Timestamp("2026-06-10") + pd.Timedelta(days=int(rng.integers(0, 20)))))
calls = pd.DataFrame(events, columns=["customer_id", "ts"]).sort_values("ts")
calls["calls_so_far"] = calls.groupby("customer_id").cumcount() + 1
labels = customers.assign(prediction_date=pd.Timestamp("2026-06-01"))       # predict on 1 June, churn by 1 July

naive = labels.merge(calls.groupby("customer_id").calls_so_far.max().rename("calls").reset_index(), how="left").fillna({"calls": 0})
pit = pd.merge_asof(labels.sort_values("prediction_date"), calls[["ts", "customer_id", "calls_so_far"]].rename(columns={"ts": "prediction_date"}),
                    on="prediction_date", by="customer_id", direction="backward").fillna({"calls_so_far": 0})
for name, df, col in [("naive join (uses future calls)", naive, "calls"), ("point-in-time join", pit, "calls_so_far")]:
    X, y = df[[col]].values, df.churned.values
    m = LogisticRegression().fit(X[:2000], y[:2000])
    print(f"{name:32} offline AUC {roc_auc_score(y[2000:], m.predict_proba(X[2000:])[:, 1]):.3f}")
```

```text
naive join (uses future calls)   offline AUC 0.910
point-in-time join               offline AUC 0.500
```

The naive join reports an excellent offline AUC because it uses calls made after the prediction date; in production, on 1 June, those calls haven't happened yet, so the real performance is what the point-in-time join shows: close to random for this feature alone. Point-in-time joins (here `merge_asof` with `direction="backward"`) take, for each example, the latest feature value **at or before** the prediction time. Feature stores do this automatically for every feature.

## ML platforms

| Option | Notes |
|---|---|
| **Managed cloud platforms** (SageMaker, Vertex AI, Azure ML, Databricks) | Integrated notebooks, pipelines, registries, endpoints, monitoring; less to operate, more lock-in and cost |
| **Open-source stacks** (MLflow + Feast + Airflow/Kubeflow + KServe/BentoML + Evidently) | Flexible and portable; more operational work |
| **Internal platforms** (Uber's Michelangelo, Meta's FBLearner) | Built by large companies for scale and their specific needs |

Small teams usually do best with a managed platform or a minimal stack (Git, DVC or object storage, MLflow, a scheduler, a container service) and add components when real pain appears.

## Common mistakes

- **Leakage through naive joins** with current feature values.
- **Duplicated feature logic** across teams and models.
- **Adopting a feature store too early** for one or two models.
- **Online and offline values computed differently.**
- **Choosing a platform** before knowing the team's real needs.

## Try it

A credit model uses "number of late payments" as a feature. Labels are "defaulted within 12 months of the application date". Describe how to build training data correctly.

Possible answer: for each application, compute late payments using only payment records dated before the application date (a point-in-time join on the application timestamp, per customer); the label looks forward 12 months from that date. Ensure the feature's definition at serving time (live late-payment count at application) matches, keep late-arriving data in mind (payments recorded days later should use the record date the system knew at the time), and test for leakage by checking that no feature timestamp exceeds the application timestamp.

## Summary

- Feature stores define features once and serve them consistently offline (training) and online (serving).
- Point-in-time joins prevent leakage from the future, which otherwise inflates offline metrics.
- ML platforms range from managed cloud services to open-source stacks; start minimal and add components as needs grow.

## Key terms

- **Feature store:** A system for defining, storing and serving ML features.
- **Online / offline store:** Low-latency latest values / historical values.
- **Point-in-time join:** Joining feature values as they were at each example's timestamp.
- **Leakage:** Training on information unavailable at prediction time.
- **Materialisation:** Computing and storing feature values.
