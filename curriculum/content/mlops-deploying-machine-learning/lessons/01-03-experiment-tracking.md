---
title: Experiment tracking
module: 1
position: 3
minutes: 35
objectives:
  - Record parameters, metrics and artefacts
  - Compare runs fairly
  - Use tracking tools such as MLflow
skills: [ml-reproducibility-pipelines]
sources:
  - title: "MLflow Tracking documentation"
    url: https://mlflow.org/docs/latest/ml/tracking/
  - title: "scikit-learn: Cross-validation"
    url: https://scikit-learn.org/stable/modules/cross_validation.html
  - title: "Weights & Biases: Experiment tracking"
    url: https://docs.wandb.ai/guides/track/
---

## Why this matters

Model development means hundreds of experiments: different features, algorithms, hyperparameters and data versions. Without a record, teams lose track of what was tried, can't explain why the production model was chosen, and repeat failed ideas. **Experiment tracking** logs every run's parameters, metrics, data version, code version and artefacts in one searchable place, so the best model can be identified, reproduced and justified.

## What to log

- **Parameters**: hyperparameters, feature set, preprocessing choices.
- **Metrics**: on validation and test sets, with the evaluation method (for example 5-fold cross-validation mean ± standard deviation).
- **Lineage**: data version/hash, Git commit, environment.
- **Artefacts**: the model file, plots (confusion matrix, calibration), feature importances, sample predictions.
- **Tags**: author, purpose ("baseline", "candidate for v3").

Tools: **MLflow** (open source, widely used, includes a model registry), Weights & Biases, Neptune, Comet, and the trackers built into cloud ML platforms (SageMaker, Vertex AI, Azure ML). The core idea is simple enough to build yourself, which helps understand what the tools do.

## A minimal tracker and a fair comparison

The example implements a tiny tracker that appends runs to a JSON Lines file (MLflow stores the same kinds of records), runs a small hyperparameter search with cross-validation, and compares runs:

```python
import json, time, tempfile, os, uuid
import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
LOG = os.path.join(tempfile.mkdtemp(), "runs.jsonl")
def log_run(params, metrics, tags):
    run = {"run_id": uuid.uuid4().hex[:8], "time": time.strftime("%Y-%m-%d %H:%M"), "params": params, "metrics": metrics, "tags": tags}
    with open(LOG, "a") as f: f.write(json.dumps(run) + "\n")
    return run["run_id"]

X, y = make_classification(n_samples=2000, n_features=20, n_informative=6, weights=[0.85], random_state=3)
candidates = [("logreg", LogisticRegression(max_iter=1000), {"C": 1.0}),
              ("rf", RandomForestClassifier(n_estimators=50, max_depth=4, random_state=0), {"n_estimators": 50, "max_depth": 4}),
              ("rf", RandomForestClassifier(n_estimators=200, max_depth=None, random_state=0), {"n_estimators": 200, "max_depth": None})]
for algo, model, params in candidates:
    scores = cross_val_score(model, X, y, cv=5, scoring="roc_auc")
    log_run({"algo": algo, **params}, {"auc_mean": round(scores.mean(), 4), "auc_std": round(scores.std(), 4)},
            {"data": "synthetic-v1", "commit": "a91d02c"})

runs = [json.loads(l) for l in open(LOG)]
runs.sort(key=lambda r: -r["metrics"]["auc_mean"])
for r in runs:
    m = r["metrics"]; print(f"{r['run_id']}  {json.dumps(r['params']):52} AUC {m['auc_mean']:.3f} ± {m['auc_std']:.3f}")
best, second = runs[0]["metrics"], runs[1]["metrics"]
gap = best["auc_mean"] - second["auc_mean"]
print(f"best beats second by {gap:.3f}; combined std {best['auc_std'] + second['auc_std']:.3f} ->",
      "clear winner" if gap > best["auc_std"] + second["auc_std"] else "difference within noise: consider simplicity, cost, explainability")
```

```text
24f418b6  {"algo": "rf", "n_estimators": 200, "max_depth": null} AUC 0.965 ± 0.012
571ec367  {"algo": "rf", "n_estimators": 50, "max_depth": 4}   AUC 0.933 ± 0.020
e66cb075  {"algo": "logreg", "C": 1.0}                         AUC 0.932 ± 0.011
best beats second by 0.031; combined std 0.032 -> difference within noise: consider simplicity, cost, explainability
```

The ranking alone could mislead: the tracker shows whether the best run's lead is larger than the run-to-run variation. When differences are within noise, choose on other grounds such as simplicity, latency, cost and explainability. With MLflow the same loop would call `mlflow.log_params`, `mlflow.log_metrics` and `mlflow.sklearn.log_model` inside `with mlflow.start_run():`, and the UI would show the comparison.

## Fair comparisons

- Same data split or the same cross-validation folds for every candidate.
- A **final test set** used only once, at the end, to avoid tuning to it.
- Report variance (standard deviation across folds or seeds), not just a single number.
- Compare against a **simple baseline** (majority class, logistic regression, last year's rule) so complexity has to earn its place.
- Choose metrics that match the business problem (recall on fraud, precision for alerts that cost staff time, calibration for risk scores).

## Common mistakes

- **Not logging failed experiments**, so they get repeated.
- **Tuning on the test set.**
- **Comparing runs on different data versions** without noticing.
- **Ignoring variance** and declaring tiny differences meaningful.
- **Tracking only metrics**, not the data and code behind them.

## Try it

A teammate reports "XGBoost: 0.912 AUC vs our logistic regression's 0.905, let's switch". What questions would you ask before agreeing?

Possible answer: were both evaluated on the same folds and data version? What's the variance across folds or seeds (a 0.007 gap may be noise)? Was the test set used for tuning? What's the cost: latency, memory, explainability for regulators, maintenance? Does the gain matter for the business metric (for example how many more fraud cases caught at the operating threshold)? A tracker with both runs logged answers the first questions immediately.

## Summary

- Experiment tracking records parameters, metrics, lineage, artefacts and tags for every run.
- Tools such as MLflow and W&B make runs searchable and comparable; the idea is a structured log per run.
- Compare fairly: same folds, a held-out test set used once, variance reported and a simple baseline.

## Key terms

- **Run:** One training or evaluation attempt with its records.
- **Lineage:** The data, code and environment behind a result.
- **Cross-validation:** Evaluating on several train/validation splits.
- **Baseline:** A simple reference model.
- **Artefact:** A file produced by a run, such as a model or plot.
