---
title: CI/CD for machine learning
module: 5
position: 1
minutes: 40
objectives:
  - Test data, code and models
  - Gate deployments on quality
  - Automate the release pipeline
skills: [ml-model-deployment]
sources:
  - title: "Breck et al.: The ML test score, a rubric for ML production readiness"
    url: https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/
  - title: "pytest documentation"
    url: https://docs.pytest.org/en/stable/
  - title: "GitHub Actions documentation"
    url: https://docs.github.com/en/actions
---

## Why this matters

In ordinary software, CI runs tests on every change and CD deploys what passes. ML adds two more things that can break a release: **data** and **models**. A refactor of a feature function can change predictions; a new training run can produce a worse model; a dependency upgrade can change numerical results. CI/CD for ML extends the usual pipeline with tests for these, so every change to code, data or model is checked automatically before it reaches users.

## What to test

| Kind | Examples |
|---|---|
| **Unit tests** | Feature functions (edge cases, missing values), preprocessing, API input validation |
| **Data tests** | Schema and expectations on training data (lesson 2.1) |
| **Model tests** | Minimum quality on a fixed evaluation set; no regression versus the champion; slice checks |
| **Behavioural tests** | Invariance (changing a customer's name doesn't change the score), directional expectations (more support calls shouldn't lower churn risk), known cases |
| **Integration tests** | Load the packaged model, call the API, check the response contract |
| **Performance tests** | Latency and memory limits |

## Running ML tests with pytest

The example writes a small test suite to a temporary project (as it would live in `tests/`), including behavioural tests and a quality gate, and runs it with pytest, the way CI does on every push:

```python
import subprocess, sys, tempfile, textwrap, os
proj = tempfile.mkdtemp()
open(f"{proj}/model.py", "w").write(textwrap.dedent('''
    import numpy as np, pandas as pd
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    COLS = ["tenure", "fee", "calls"]
    def make_data(n, seed):
        rng = np.random.default_rng(seed)
        X = pd.DataFrame({"tenure": rng.integers(1, 72, n), "fee": rng.normal(30, 8, n), "calls": rng.poisson(1.5, n)})
        logit = -1.5 + 0.7 * X.calls - 0.04 * X.tenure
        return X, (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    def train():
        X, y = make_data(5000, 1)
        return make_pipeline(StandardScaler(), LogisticRegression()).fit(X[COLS], y)
    def tenure_bucket(t):
        if t is None or t < 0: raise ValueError("tenure must be >= 0")
        return "new" if t < 12 else "regular" if t < 36 else "loyal"
'''))
open(f"{proj}/test_model.py", "w").write(textwrap.dedent('''
    import pandas as pd, pytest
    from sklearn.metrics import roc_auc_score
    from model import train, make_data, tenure_bucket, COLS
    MODEL = train()
    def test_feature_edges():
        assert [tenure_bucket(t) for t in (0, 11, 12, 35, 36)] == ["new", "new", "regular", "regular", "loyal"]
        with pytest.raises(ValueError): tenure_bucket(-1)
    def test_quality_gate():
        X, y = make_data(3000, 99)                     # fixed evaluation set
        assert roc_auc_score(y, MODEL.predict_proba(X[COLS])[:, 1]) >= 0.75
    def test_directional_more_calls_more_risk():
        base = pd.DataFrame([{"tenure": 24, "fee": 30.0, "calls": 1}])
        more = base.assign(calls=6)
        assert MODEL.predict_proba(more)[0, 1] > MODEL.predict_proba(base)[0, 1]
    def test_invariance_to_column_order():
        row = pd.DataFrame([{"calls": 2, "fee": 30.0, "tenure": 10}])
        assert MODEL.predict_proba(row[COLS])[0, 1] == pytest.approx(MODEL.predict_proba(row[COLS[::-1]][COLS])[0, 1])
    def test_known_case_high_risk():
        assert MODEL.predict_proba(pd.DataFrame([{"tenure": 2, "fee": 30.0, "calls": 7}]))[0, 1] > 0.8
'''))
r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", proj], capture_output=True, text=True, cwd=proj)
print(r.stdout.strip().splitlines()[-1])
```

```text
5 passed in 0.77s
```

All five tests pass: feature edge cases, a minimum AUC on a fixed evaluation set, a directional expectation (more support calls means more risk), invariance and a known high-risk case. If a change broke any of these, CI would block the merge. Keep model tests fast by training on small fixed samples in CI, and run full evaluations in the training pipeline.

## The release pipeline

```text
push → CI: lint, unit tests, data tests on a sample, small training run, model tests, build image, scan image
     → training pipeline (scheduled or triggered): full data validation, train, evaluate vs champion, register
     → CD: deploy to staging → integration and load tests → shadow/canary in production → promote alias
     → monitoring → alerts → retraining trigger
```

Different artefacts have different triggers: code changes go through CI; data changes trigger training; a registered model triggers deployment. Use GitHub Actions, GitLab CI or Jenkins for CI, and the ML platform or orchestrator for training; CML (Continuous Machine Learning) can post evaluation reports into pull requests.

## Common mistakes

- **No tests for feature code**, the most bug-prone part.
- **Quality gates on the training set** instead of a fixed evaluation set.
- **Flaky model tests** due to uncontrolled randomness.
- **CI that retrains on full data** and takes hours.
- **Manual deployment steps** outside the pipeline.

## Try it

Write two behavioural tests for a house price model.

Possible answer: (1) directional: increasing floor area while keeping everything else the same shouldn't decrease the predicted price (within a small tolerance); (2) invariance: changing the listing ID or the seller's name doesn't change the prediction. Also a sanity bound: predictions for typical houses fall within a plausible range for the city, and a known reference house is priced within 10% of its agreed valuation.

## Summary

- CI/CD for ML tests code, data and models: unit, data, model quality, behavioural, integration and performance tests.
- Quality gates use fixed evaluation sets and champion comparisons; behavioural tests check expected directions and invariances.
- Pipelines connect CI, training, registration, deployment and monitoring, each triggered by the right kind of change.

## Key terms

- **Quality gate:** An automatic check a model must pass to proceed.
- **Behavioural test:** A test of how predictions respond to controlled input changes.
- **Directional expectation:** A known direction in which a prediction should move.
- **Invariance test:** Checking that irrelevant changes don't affect predictions.
- **Continuous training:** Automated retraining as part of the pipeline.
