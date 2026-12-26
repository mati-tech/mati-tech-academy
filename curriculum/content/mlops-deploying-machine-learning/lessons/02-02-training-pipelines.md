---
title: Training pipelines
module: 2
position: 2
minutes: 40
objectives:
  - Build end-to-end preprocessing and training pipelines
  - Avoid training-serving skew
  - Automate pipeline runs
skills: [ml-reproducibility-pipelines]
sources:
  - title: "scikit-learn: Pipelines and composite estimators"
    url: https://scikit-learn.org/stable/modules/compose.html
  - title: "Kubeflow Pipelines documentation"
    url: https://www.kubeflow.org/docs/components/pipelines/
  - title: "Google: Rules of Machine Learning (training-serving skew)"
    url: https://developers.google.com/machine-learning/guides/rules-of-ml
---

## Why this matters

A model is more than its weights: it includes every transformation applied to the data before training, such as imputation, scaling, encoding and feature engineering. If those steps are scattered across notebook cells, they won't be repeated exactly when the model serves predictions, and the model receives inputs that look different from training. This **training-serving skew** is one of the most common production ML bugs. Pipelines bundle preprocessing and the model into one versioned object, and orchestration tools run the whole training process automatically.

## One object from raw input to prediction

In scikit-learn, a `Pipeline` with a `ColumnTransformer` handles different column types and learns preprocessing parameters (means, categories) from training data only. The example shows a skew bug and its fix:

```python
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(5)
n = 4000
df = pd.DataFrame({"tenure": rng.integers(1, 72, n).astype(float), "monthly_fee": rng.normal(30, 8, n),
                   "plan": rng.choice(["basic", "plus", "pro"], n, p=[0.5, 0.3, 0.2])})
df.loc[rng.random(n) < 0.05, "tenure"] = np.nan
y = ((df.tenure.fillna(36) < 12) & (df.plan == "basic") | (rng.random(n) < 0.1)).astype(int)
train, live = df.iloc[:3000], df.iloc[3000:]; y_train, y_live = y.iloc[:3000], y.iloc[3000:]

# --- the skew bug: preprocessing done by hand in the notebook, redone differently at serving time ---
num = ["tenure", "monthly_fee"]
mean, std = train[num].fillna(train[num].mean()).mean(), train[num].fillna(train[num].mean()).std()
def nb_prep(d, stats_from):                                          # notebook version
    X = d[num].fillna(stats_from[num].mean()); X = (X - mean) / std
    return pd.concat([X, pd.get_dummies(d.plan, prefix="plan").astype(float)], axis=1)
m = LogisticRegression().fit(nb_prep(train, train), y_train)
def serving_prep(d):                                                 # the API team's re-implementation
    X = d[num].fillna(0)                                             # different imputation...
    X = (X - X.mean()) / X.std()                                     # ...and scaling with the batch's own statistics
    return pd.concat([X, pd.get_dummies(d.plan, prefix="plan").astype(float)], axis=1)
print(f"hand-written prep: notebook accuracy {m.score(nb_prep(live, train), y_live):.3f}, "
      f"in production {m.score(serving_prep(live), y_live):.3f}")
single = live.iloc[[0]]
try: m.predict(serving_prep(single))
except Exception as e: print("single request in production:", type(e).__name__, str(e)[:80])

# --- the fix: one pipeline object used for both training and serving ---
pre = ColumnTransformer([("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), num),
                         ("cat", OneHotEncoder(handle_unknown="ignore"), ["plan"])])
pipe = Pipeline([("pre", pre), ("model", LogisticRegression())]).fit(train, y_train)
print(f"pipeline: accuracy on live data {pipe.score(live, y_live):.3f}; single request -> {pipe.predict(single)[0]}; "
      f"unseen plan 'enterprise' -> {pipe.predict(single.assign(plan='enterprise'))[0]}")
```

```text
hand-written prep: notebook accuracy 0.831, in production 0.827
single request in production: ValueError The feature names should match those that were passed during fit.
Feature names 
pipeline: accuracy on live data 0.831; single request -> 0; unseen plan 'enterprise' -> 0
```

The hand-written serving code imputed differently and scaled with each batch's own statistics. On a large batch that happens to resemble the training data, the damage is small (0.831 versus 0.827), which is exactly why skew goes unnoticed; once the incoming data differs, or the API scores one request at a time, it breaks: a single row produces the wrong one-hot columns, and its standard deviation is undefined. The pipeline carries the learned imputation medians, scaling statistics and categories with it, handles single requests and even unseen categories. Save and deploy the **whole pipeline**, never only the final estimator.

## Orchestrating training

A production training pipeline runs as stages: extract data snapshot → validate (lesson 2.1) → build features → train → evaluate → register (lesson 2.3). Orchestrators run these on schedules or triggers, retry failures, cache unchanged stages and record lineage: Airflow, Prefect, Dagster, Kubeflow Pipelines, Vertex AI Pipelines, SageMaker Pipelines, Azure ML pipelines, or DVC pipelines for smaller projects.

## Common mistakes

- **Re-implementing preprocessing** in serving code.
- **Fitting preprocessing on all data** before splitting (leaks test information).
- **Saving only the estimator**, not the pipeline.
- **Notebook-only training** that can't run unattended.
- **Feature code duplicated** between training (SQL) and serving (Python) without tests that they match.

## Try it

Your model uses "average order value over the last 30 days". Training computes it in SQL on the warehouse; the online API computes it in Python from a cache. How do you prevent skew?

Possible answer: compute it in one place and reuse it: a feature store (lesson 5.2) or a shared feature library used by both batch and online paths; if two implementations must exist, add a test comparing them on the same sample of customers and log serving-time values to compare with training distributions. Also align definitions (time zones, which orders count, refunds) and the point in time used for training labels.

## Summary

- Pipelines bundle preprocessing and the model so the exact same transformations run in training and serving.
- Training-serving skew arises when preprocessing is reimplemented or computed differently; it can silently cut accuracy or break single requests.
- Orchestrators run validated, cached, repeatable training stages on schedules or triggers.

## Key terms

- **Pipeline:** A sequence of transformations and a model treated as one object.
- **ColumnTransformer:** Applies different preprocessing to different columns.
- **Training-serving skew:** Differences between training and serving data processing.
- **Data leakage:** Using information during training that wouldn't be available at prediction time.
- **Orchestrator:** A tool that schedules and runs pipeline stages.
