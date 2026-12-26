---
title: Retraining strategies
module: 4
position: 3
minutes: 40
objectives:
  - Choose scheduled or triggered retraining
  - Validate retrained models
  - Avoid feedback loops
skills: [ml-monitoring-governance]
sources:
  - title: "Google Cloud: MLOps continuous training"
    url: https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning
  - title: "Chip Huyen: Real-time machine learning, challenges and solutions"
    url: https://huyenchip.com/2022/01/02/real-time-machine-learning-challenges-and-solutions.html
  - title: "Sculley et al.: Hidden technical debt in machine learning systems (feedback loops)"
    url: https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html
---

## Why this matters

Once drift is detected (lesson 4.2), the usual remedy is to retrain on newer data. But how often? Retraining too rarely leaves a stale model; retraining constantly costs compute, increases the risk of deploying a broken model, and can chase noise. The right strategy depends on how fast the world changes, how quickly labels arrive, and how expensive mistakes are, and every retrained model must still pass the same validation and promotion gates as a new one.

## Strategies

| Strategy | How | Good when |
|---|---|---|
| **Manual / ad hoc** | Someone decides to retrain | Very stable problems, low value |
| **Scheduled** | Retrain weekly or monthly in the pipeline | Steady, predictable change |
| **Triggered** | Retrain when drift or performance alerts fire | Irregular change; labels available |
| **Online / incremental** | Update continuously from streams | Fast-changing domains (ads, recommendations), with strong safeguards |

Also decide the **training window**: all history, a sliding window (last 12 months), or weighted recent data. Sliding windows adapt faster but forget rare patterns.

## Comparing strategies in simulation

The example simulates 24 months where the relationship between a feature and the target drifts gradually and then shifts suddenly in month 15, and compares three strategies by the average accuracy delivered and the number of retrains:

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(30)
def month_data(m, n=3000):
    w = 1.0 - 0.04 * m - (1.5 if m >= 15 else 0)                         # gradual drift, then a sudden shift
    X = rng.normal(0, 1, (n, 2))
    y = (X[:, 0] * w + X[:, 1] * 0.8 + rng.normal(0, 0.6, n) > 0).astype(int)
    return X, y
months = [month_data(m) for m in range(24)]
def run(strategy):
    model = LogisticRegression().fit(*months[0]); last_train, accs, retrains = 0, [], 0
    for m in range(1, 24):
        X, y = months[m]
        acc = model.score(X, y); accs.append(acc)                      # labels for month m arrive at month end
        retrain = (strategy == "monthly") or (strategy == "quarterly" and m % 3 == 0) or \
                  (strategy == "triggered" and acc < 0.85)
        if retrain:
            model = LogisticRegression().fit(*months[m]); retrains += 1  # train on the latest labelled month
    return np.mean(accs), min(accs), retrains
for s in ["never", "quarterly", "monthly", "triggered"]:
    mean, worst, n = run(s)
    print(f"{s:10} mean accuracy {mean:.3f}  worst month {worst:.3f}  retrains {n}")
```

```text
never      mean accuracy 0.663  worst month 0.383  retrains 0
quarterly  mean accuracy 0.838  worst month 0.533  retrains 7
monthly    mean accuracy 0.840  worst month 0.556  retrains 23
triggered  mean accuracy 0.838  worst month 0.556  retrains 10
```

Never retraining lets accuracy decay badly, especially after the sudden shift. Monthly retraining keeps accuracy highest but retrains 23 times; the triggered strategy reaches nearly the same average with 10, because it only acts when performance drops below the agreed level. Quarterly retraining does about as well here (7 retrains) because most of the drift is gradual; triggered retraining gets there without having to guess the right schedule in advance. The worst month is similar for all retraining strategies: the month of the sudden shift can't be predicted, only reacted to quickly. Real systems weigh these numbers against the cost of each retrain and of each wrong prediction.

## Validating retrained models

Every retrained model goes through validation (data checks, lesson 2.1), evaluation against the champion on fresh holdout data with slice rules (lesson 2.3), and a safe rollout (lesson 3.3). Automatic retraining without these gates turns a data bug into a production incident overnight.

## Feedback loops

When a model's decisions affect the data it later learns from, retraining can reinforce its own biases. A fraud model that blocks transactions never sees whether they were fraud; a recommender that shows only popular items learns that only popular items get clicks; a policing model sends patrols where it predicts crime, and records more crime there. Mitigations: keep a small random **holdout** or exploration share that isn't affected by the model, log what the model decided and why, and use causal or counterfactual evaluation where possible.

## Common mistakes

- **Retraining on a schedule nobody revisits.**
- **Automatic retraining without validation gates.**
- **Retraining on data broken by a pipeline bug.**
- **Ignoring feedback loops.**
- **Training windows too short** to include seasonal patterns.

## Try it

A recommender retrains every night on yesterday's clicks. Over months, recommendations become narrower and sales of new products fall. Explain and suggest fixes.

Possible answer: a feedback loop: the model shows items it already likes, users can only click what they're shown, and nightly retraining reinforces those items, so new products never get exposure or data. Fixes: reserve a share of recommendations for exploration (new or random items, bandit methods), correct for exposure when training (inverse propensity weighting), monitor catalogue coverage and new-product sales as metrics, and evaluate changes with A/B tests rather than offline click data alone.

## Summary

- Retraining can be manual, scheduled, triggered or continuous; choose by rate of change, label delay and cost.
- Triggered retraining often gives most of the benefit of frequent retraining at lower cost; sudden shifts can only be reacted to quickly.
- Every retrained model must pass validation, champion comparison and safe rollout; watch for feedback loops.

## Key terms

- **Continuous training:** Automatically retraining models in a pipeline.
- **Triggered retraining:** Retraining when monitoring detects degradation.
- **Training window:** The period of data used for training.
- **Feedback loop:** A model's outputs influencing its future training data.
- **Exploration:** Deliberately trying options the model wouldn't choose, to gather unbiased data.
