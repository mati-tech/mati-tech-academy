---
title: Data and concept drift
module: 4
position: 2
minutes: 40
objectives:
  - Detect data drift statistically
  - Distinguish data and concept drift
  - Decide when drift matters
skills: [ml-monitoring-governance]
sources:
  - title: "Gama et al.: A survey on concept drift adaptation (ACM Computing Surveys)"
    url: https://dl.acm.org/doi/10.1145/2523813
  - title: "SciPy: scipy.stats.ks_2samp"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ks_2samp.html
  - title: "Evidently: Data drift presets and methods"
    url: https://docs.evidentlyai.com/metrics/preset_data_drift
---

## Why this matters

Models learn patterns from the past and assume the future looks similar. It doesn't for long: prices change, customers change, competitors launch products, pandemics happen. **Drift** is the general name for these changes, and it's the main reason models need maintenance. Detecting it early, and knowing which kind of drift you face, tells you whether to retrain, rethink features, or do nothing.

## Kinds of drift

- **Data drift (covariate shift)**: the distribution of inputs changes, P(X), for example more young customers after a TikTok campaign. The relationship may still hold, but the model sees regions it learned less about.
- **Concept drift**: the relationship between inputs and the target changes, P(y | X), for example the same customer profile now churns more because a competitor cut prices. Inputs can look identical while the model becomes wrong.
- **Label (prior) drift**: the base rate of the target changes, P(y), for example fraud rates doubling.
- Changes may be **sudden** (a new regulation), **gradual**, **seasonal** or **recurring**.

## Measuring data drift

Common statistics compare a feature's recent distribution with a reference (training data or a stable period):

- **Population Stability Index (PSI)**: binned comparison; a rule of thumb is < 0.1 stable, 0.1–0.25 moderate, > 0.25 significant.
- **Kolmogorov–Smirnov test** for numeric features; **chi-squared** for categories.
- **Wasserstein distance** or **Jensen–Shannon divergence** as effect sizes.

With large samples, statistical tests flag tiny, harmless differences as "significant", so effect sizes and thresholds based on experience matter more than p-values.

```python
import numpy as np
from scipy.stats import ks_2samp
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
rng = np.random.default_rng(21)
def psi(ref, cur, bins=10):
    edges = np.quantile(ref, np.linspace(0, 1, bins + 1)); edges[0], edges[-1] = -np.inf, np.inf
    r = np.histogram(ref, edges)[0] / len(ref); c = np.histogram(cur, edges)[0] / len(cur)
    r, c = np.clip(r, 1e-6, None), np.clip(c, 1e-6, None)
    return float(np.sum((c - r) * np.log(c / r)))
def world(n, age_mean=40, age_coef=-0.05):
    age = rng.normal(age_mean, 10, n); fee = rng.normal(30, 8, n)
    logit = -1 + 0.04 * (fee - 30) + age_coef * (age - 40)
    return np.c_[age, fee], (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
X_ref, y_ref = world(20000)
model = LogisticRegression().fit(X_ref, y_ref)
scenarios = {"stable month": world(5000), "data drift: younger customers": world(5000, age_mean=30),
             "concept drift: older customers now churn more": world(5000, age_coef=0.05)}
for name, (X, y) in scenarios.items():
    psi_age, psi_fee = psi(X_ref[:, 0], X[:, 0]), psi(X_ref[:, 1], X[:, 1])
    ks_p = ks_2samp(X_ref[:, 0], X[:, 0]).pvalue
    auc = roc_auc_score(y, model.predict_proba(X)[:, 1])
    print(f"{name:46} PSI age {psi_age:.3f} fee {psi_fee:.3f}  KS p(age) {ks_p:.2g}  AUC {auc:.3f}  churn rate {y.mean():.1%}")
```

```text
stable month                                   PSI age 0.003 fee 0.004  KS p(age) 0.025  AUC 0.655  churn rate 28.2%
data drift: younger customers                  PSI age 0.955 fee 0.001  KS p(age) 0  AUC 0.652  churn rate 38.8%
concept drift: older customers now churn more  PSI age 0.002 fee 0.001  KS p(age) 0.46  AUC 0.449  churn rate 28.6%
```

Data drift on age shows up clearly in the PSI and KS test even before labels arrive; the model's ranking quality (AUC) holds up here because the relationship didn't change, though the churn rate shifted. Concept drift is invisible in the input statistics (PSI near zero): only performance on fresh labels reveals that the world changed, and here the model's ranking became worse than random because the age effect it learned has reversed. That's why drift monitoring needs both input statistics and outcome-based metrics. Notice too that the **stable** month's KS p-value is below 0.05: with thousands of samples, tests flag trivial differences, while its PSI (0.003) correctly says nothing changed.

## When drift matters

Drift in an unimportant feature may not matter; drift in the most important feature usually does. Prioritise by feature importance, check performance on recent labelled data, and look at business metrics. Investigate causes: a data pipeline bug (fix the pipeline, don't retrain), a real-world change (retrain, maybe with new features), or seasonality (train on data covering the seasons).

## Common mistakes

- **Alerting on p-values** with huge samples.
- **Assuming no input drift means no problem** (concept drift).
- **Retraining on data broken by a pipeline bug.**
- **Monitoring every feature equally.**
- **Ignoring seasonality** and alarming every December.

## Try it

Your demand forecasting model's PSI alerts on "day of week" every Monday. What's going on and how do you fix the monitoring?

Possible answer: comparing a single day's data with a reference containing all weekdays will always show a shifted day-of-week distribution: it's an artefact of the monitoring window, not drift. Compare like with like (Mondays with past Mondays, or weekly windows with weekly windows), exclude features whose distribution is fixed by calendar, and focus drift checks on features where change is meaningful.

## Summary

- Data drift changes inputs; concept drift changes the input–output relationship; label drift changes base rates.
- Measure data drift with PSI, KS, chi-squared or distances, using effect sizes rather than p-values alone.
- Concept drift needs outcome monitoring; prioritise by feature importance and investigate causes before retraining.

## Key terms

- **Data drift / covariate shift:** Change in input distributions.
- **Concept drift:** Change in the relationship between inputs and target.
- **PSI:** Population Stability Index, a binned drift measure.
- **Kolmogorov–Smirnov test:** A test comparing two numeric distributions.
- **Reference window:** The data drift is measured against.
