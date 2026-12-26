---
title: What MLOps is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe the ML lifecycle in production
  - Explain why ML systems need special operations
  - Recognise MLOps maturity levels
skills: [ml-reproducibility-pipelines]
sources:
  - title: "Google Cloud: MLOps, continuous delivery and automation pipelines in machine learning"
    url: https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning
  - title: "Sculley et al.: Hidden technical debt in machine learning systems (NeurIPS 2015)"
    url: https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html
  - title: "Microsoft: Machine learning operations maturity model"
    url: https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/mlops-maturity-model
---

## Why this matters

Training a model that scores well in a notebook is the easy part. The hard part is keeping it useful in production: getting fresh data to it reliably, serving predictions fast, noticing when the world changes and the model quietly gets worse, retraining without breaking anything, and proving later what model made which decision. Many ML projects never reach production, and many that do degrade without anyone noticing. **MLOps** applies DevOps ideas (automation, testing, monitoring, versioning) to the special problems of machine learning, so models deliver value for years, not weeks.

## Why ML is different from ordinary software

| Ordinary software | ML system |
|---|---|
| Behaviour defined by code | Behaviour defined by code **and data** |
| Tests check exact outputs | Quality is statistical (accuracy, calibration) |
| Fails loudly (errors, crashes) | Often fails **silently**: predictions keep coming, just worse |
| Changes when developers change it | Changes when the **world** changes (drift) |
| Version the code | Version code, data, features, models and parameters |

The classic paper "Hidden technical debt in machine learning systems" (Google, 2015) points out that the model code is a small part of a real ML system; data collection, feature extraction, serving infrastructure, configuration and monitoring dominate.

## The lifecycle

```text
 data → validate → features → train → evaluate → register → deploy → monitor
   ▲                                                                   │
   └──────────────────── retrain when needed ◄────────────────────────┘
```

## Silent failure in action

The example trains a simple fraud-style classifier, then scores it on "production" data where customer behaviour has shifted. Nothing crashes; the accuracy just falls:

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
rng = np.random.default_rng(0)
def make_data(n, shift=0.0):
    amount = rng.normal(50 + shift * 40, 20, n)                      # order amount
    night = rng.integers(0, 2, n)                                    # ordered at night?
    risk = 0.04 * (amount - 50 - shift * 40) + 1.5 * night + rng.normal(0, 1, n)
    if shift: risk += shift * 1.2 * (1 - night)                      # fraudsters also start ordering by day
    return np.c_[amount, night], (risk > 1.2).astype(int)
X_train, y_train = make_data(5000)
model = LogisticRegression().fit(X_train, y_train)
for month, shift in [("January (training period)", 0.0), ("March", 0.5), ("June", 1.0), ("September", 1.5)]:
    X, y = make_data(2000, shift)
    preds = model.predict(X)
    print(f"{month:26} accuracy {accuracy_score(y, preds):.1%}   predictions made: {len(preds)}   errors raised: 0")
```

```text
January (training period)  accuracy 78.7%   predictions made: 2000   errors raised: 0
March                      accuracy 69.8%   predictions made: 2000   errors raised: 0
June                       accuracy 62.1%   predictions made: 2000   errors raised: 0
September                  accuracy 66.5%   predictions made: 2000   errors raised: 0
```

Every month the service answered every request with no errors, while accuracy dropped from about 79% to between 62% and 70%. Without monitoring that compares predictions with outcomes (or watches input distributions), nobody would notice until the business did. Detecting and fixing this is a central MLOps job (module 4).

## Maturity levels

Google and Microsoft describe similar levels:

- **Level 0, manual**: notebooks, manual training and hand-copied model files; no monitoring.
- **Level 1, automated training**: pipelines retrain models automatically with fresh data; tracked experiments; a model registry.
- **Level 2, CI/CD for ML**: pipelines themselves are tested and deployed automatically; monitoring triggers retraining; full lineage.

Most teams don't need level 2 for every model; match the investment to the model's value and risk.

## Roles

Data scientists build and evaluate models; ML engineers build pipelines and serving; data engineers provide reliable data; platform teams run shared infrastructure; product owners and risk teams decide what "good enough" means. MLOps is the shared practice that connects them.

## Common mistakes

- **Treating deployment as the end** of the project.
- **No monitoring of model quality**, only of the server.
- **Manual, undocumented retraining** that only one person can do.
- **Over-engineering**: a full platform for one small model.
- **Ignoring data quality**, the most common cause of bad predictions.

## Try it

A bank deployed a loan default model two years ago. Nobody has looked at it since; the server has 99.99% uptime. List three questions you'd ask before saying the model is "fine".

Possible answer: (1) how has its accuracy (or default rate among approved loans) changed since deployment, and are outcomes being collected to measure it? (2) have the input distributions changed (incomes, loan amounts, new products, economic conditions) since the training data? (3) can we reproduce the model: which data, code and parameters trained it, and could we retrain it today? Also: is it still fair across groups, and does it still meet regulatory documentation requirements?

## Summary

- MLOps applies automation, testing, versioning and monitoring to ML systems so they stay useful in production.
- ML differs from ordinary software: behaviour depends on data, quality is statistical, and failures are often silent.
- The lifecycle runs from data to monitoring and back to retraining; maturity ranges from manual to fully automated CI/CD for ML.

## Key terms

- **MLOps:** Practices for deploying and maintaining ML systems reliably.
- **Silent failure:** Degraded predictions without errors.
- **Drift:** Changes in data or relationships that reduce model quality.
- **Model registry:** A store of model versions and their metadata.
- **Maturity level:** How automated an organisation's ML lifecycle is.
