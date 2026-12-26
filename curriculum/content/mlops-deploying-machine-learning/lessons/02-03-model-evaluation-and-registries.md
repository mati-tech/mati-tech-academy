---
title: Model evaluation and registries
module: 2
position: 3
minutes: 40
objectives:
  - Evaluate candidates against a champion
  - Define promotion rules
  - Manage model versions in a registry
skills: [ml-reproducibility-pipelines, ml-model-deployment]
sources:
  - title: "MLflow Model Registry"
    url: https://mlflow.org/docs/latest/ml/model-registry/
  - title: "scikit-learn: Metrics and scoring"
    url: https://scikit-learn.org/stable/modules/model_evaluation.html
  - title: "Google: ML test score rubric (Breck et al., 2017)"
    url: https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/
---

## Why this matters

An automated pipeline will happily train a new model every night. Should each one replace the model in production? Only if it's genuinely better, on the metrics that matter, without new problems in particular customer segments. A **promotion process** compares each **challenger** with the current **champion** under agreed rules, and a **model registry** keeps every version, its metrics and lineage, its stage (staging, production, archived) and who approved it, so you can always answer "which model is live and why?" and roll back in seconds.

## Evaluating beyond one number

- **Overall metric** suited to the problem (AUC, F1, RMSE, precision at the operating threshold).
- **Business metric**: for churn, how many at-risk customers the retention team can contact and how many of those would leave.
- **Slices**: performance per segment (region, plan, new versus long-time customers) to catch regressions hidden in the average.
- **Calibration**: do predicted probabilities match observed rates?
- **Operational**: model size, latency, memory.
- **Fairness checks** where decisions affect people (lesson 5.3).

## A champion/challenger gate

The example evaluates a challenger against the champion on the same holdout data, by overall and per-segment metrics, then applies promotion rules:

```python
import numpy as np, pandas as pd, json
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
rng = np.random.default_rng(11)
n = 8000
df = pd.DataFrame({"tenure": rng.integers(1, 72, n), "fee": rng.normal(30, 8, n), "calls": rng.poisson(1.5, n),
                   "region": rng.choice(["north", "south", "east"], n, p=[0.45, 0.45, 0.10])})
logit = -2 + 0.8 * (df.calls > 2) - 0.03 * df.tenure + 0.05 * (df.fee - 30) + 1.2 * ((df.region == "east") & (df.calls > 1))
df["churn"] = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
X = pd.get_dummies(df.drop(columns="churn"), columns=["region"]).astype(float); y = df.churn
X["east_calls"] = X.region_east * (df.calls > 1)                      # a feature suggested by error analysis
tr, ho = slice(0, 6000), slice(6000, n)
hold = df.iloc[ho]
base_cols = ["tenure", "fee", "calls"]
champion = LogisticRegression(max_iter=2000).fit(X.iloc[tr][base_cols], y.iloc[tr])
p_champ = champion.predict_proba(X.iloc[ho][base_cols])[:, 1]
challengers = {"gradient boosting, all features": (GradientBoostingClassifier(random_state=0), list(X.columns)),
               "logistic regression + region features": (LogisticRegression(max_iter=2000), list(X.columns))}
RULES = {"min_overall_gain": 0.005, "max_segment_drop": 0.01}
for name, (model, cols) in challengers.items():
    p = model.fit(X.iloc[tr][cols], y.iloc[tr]).predict_proba(X.iloc[ho][cols])[:, 1]
    report = {"overall": (roc_auc_score(hold.churn, p_champ), roc_auc_score(hold.churn, p))}
    for r in ["north", "south", "east"]:
        m = (hold.region == r).values
        report[r] = (roc_auc_score(hold.churn[m], p_champ[m]), roc_auc_score(hold.churn[m], p[m]))
    print(f"challenger: {name}")
    for k, (a, b) in report.items(): print(f"  {k:8} champion AUC {a:.3f}  challenger {b:.3f}  change {b - a:+.3f}")
    gain = report["overall"][1] - report["overall"][0]
    worst = min(b - a for k, (a, b) in report.items() if k != "overall")
    ok = gain >= RULES["min_overall_gain"] and worst >= -RULES["max_segment_drop"]
    print(f"  rules {json.dumps(RULES)} -> overall {gain:+.3f}, worst segment {worst:+.3f} -> {'PROMOTE to staging' if ok else 'REJECT'}")
```

```text
challenger: gradient boosting, all features
  overall  champion AUC 0.713  challenger 0.710  change -0.003
  north    champion AUC 0.697  challenger 0.664  change -0.034
  south    champion AUC 0.727  challenger 0.714  change -0.013
  east     champion AUC 0.733  challenger 0.795  change +0.062
  rules {"min_overall_gain": 0.005, "max_segment_drop": 0.01} -> overall -0.003, worst segment -0.034 -> REJECT
challenger: logistic regression + region features
  overall  champion AUC 0.713  challenger 0.726  change +0.013
  north    champion AUC 0.697  challenger 0.697  change -0.001
  south    champion AUC 0.727  challenger 0.729  change +0.001
  east     champion AUC 0.733  challenger 0.787  change +0.055
  rules {"min_overall_gain": 0.005, "max_segment_drop": 0.01} -> overall +0.013, worst segment -0.001 -> PROMOTE to staging
```

The more complex gradient boosting challenger is much better in the small east region but worse in the north and slightly worse overall: rejected, even though "it's a stronger algorithm". The simpler challenger, logistic regression with region features and the interaction found by error analysis, improves overall and in the east without hurting the other regions, so it's promoted to **staging** (next: shadow or canary testing, lesson 3.3). Without slice rules, a challenger that improved the average while getting worse for one region would slip through.

## The registry

A registry entry records: name and version; artefact location; metrics and evaluation report; training data version, code commit and environment (the manifest from lesson 1.2); stage; approver and date; and links to the model card (lesson 5.3). MLflow's registry uses aliases (such as `champion`) to point to versions; cloud platforms have equivalents. Serving loads "the model aliased `champion`", so promotion and rollback are a metadata change, not a redeployment.

## Common mistakes

- **Promoting on one overall metric.**
- **Evaluating challenger and champion on different data.**
- **No slice analysis**, so a segment silently regresses.
- **Manual copying of model files** instead of a registry.
- **No rollback path** to the previous champion.

## Try it

Write three promotion rules for a fraud model where false negatives cost money and false positives annoy customers.

Possible answer: (1) at the operating threshold, recall (fraud caught) must be at least the champion's, and the estimated money saved per 10,000 transactions must improve by at least 2%; (2) the false positive rate must not rise by more than 0.1 percentage points overall or in any major country or card type; (3) p99 inference latency below 30 ms and no increase in calibration error; plus human approval by the fraud team lead before production.

## Summary

- Evaluate challengers against champions on the same holdout data, with business, slice, calibration and operational metrics.
- Encode promotion rules so automated pipelines promote only genuinely better models.
- A registry stores versions, lineage, stages, approvals and aliases, making promotion and rollback fast and auditable.

## Key terms

- **Champion / challenger:** The current production model / a candidate replacement.
- **Slice analysis:** Evaluating performance per segment.
- **Promotion rule:** A condition a model must meet to advance.
- **Model registry:** A catalogue of model versions and stages.
- **Alias:** A named pointer to a model version, such as "champion".
