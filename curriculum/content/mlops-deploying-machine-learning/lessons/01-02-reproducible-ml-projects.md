---
title: Reproducible ML projects
module: 1
position: 2
minutes: 35
objectives:
  - Pin environments and seeds
  - Version code, data and models together
  - Structure an ML project
skills: [ml-reproducibility-pipelines]
sources:
  - title: "scikit-learn: Controlling randomness"
    url: https://scikit-learn.org/stable/common_pitfalls.html#controlling-randomness
  - title: "DVC: Data version control documentation"
    url: https://dvc.org/doc
  - title: "Cookiecutter Data Science project structure"
    url: https://cookiecutter-data-science.drivendata.org/
---

## Why this matters

"It worked on my laptop" is worse in ML than elsewhere. A model's result depends on the code, the exact data, library versions, random seeds and hardware. If you can't reproduce how a model was trained, you can't debug it, audit it, improve it fairly ("is the new model better, or did we just get a lucky split?") or retrain it when its author leaves. Regulators increasingly expect it too, for example the EU AI Act's documentation requirements for high-risk systems.

## The ingredients of reproducibility

- **Code**: in Git, with the commit recorded for every trained model.
- **Data**: an exact, immutable snapshot identified by a hash or version (DVC, LakeFS, Delta Lake time travel, dated object storage paths).
- **Environment**: pinned dependency versions (`requirements.txt` with `==`, a lock file from uv or Poetry, or a container image digest).
- **Randomness**: seeds for data splits, model initialisation and sampling.
- **Configuration**: hyperparameters in a config file, not scattered in code.
- **Outputs**: the model file, its metrics and a manifest linking all of the above.

## A training run with a manifest

The example trains a model twice with the same seed and gets identical results, once with a different seed and gets a different one, and writes a **manifest** that ties the model to its data hash, code version, environment and parameters:

```python
import hashlib, json, platform, sys, tempfile, os
import numpy as np, sklearn, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
rng = np.random.default_rng(42)
df = pd.DataFrame({"tenure": rng.integers(1, 60, 3000), "monthly_fee": rng.normal(30, 8, 3000).round(2),
                   "support_calls": rng.poisson(1.5, 3000)})
df["churned"] = ((df.support_calls > 2) & (df.tenure < 12) | (rng.random(3000) < 0.08)).astype(int)
data_path = os.path.join(tempfile.mkdtemp(), "customers_2026-11.csv"); df.to_csv(data_path, index=False)

def train(seed, params):
    data = pd.read_csv(data_path)
    X_tr, X_te, y_tr, y_te = train_test_split(data.drop(columns="churned"), data.churned, test_size=0.25, random_state=seed)
    m = RandomForestClassifier(**params, random_state=seed).fit(X_tr, y_tr)
    return m, round(m.score(X_te, y_te), 4)
params = {"n_estimators": 100, "max_depth": 6}
_, a1 = train(7, params); _, a2 = train(7, params); model, a3 = train(8, params)
print(f"seed 7: {a1}  seed 7 again: {a2}  seed 8: {a3}")

manifest = {
    "model": "churn-rf", "metrics": {"test_accuracy": a3}, "params": params, "seed": 8,
    "data": {"path": os.path.basename(data_path), "sha256": hashlib.sha256(open(data_path, "rb").read()).hexdigest()[:16], "rows": len(df)},
    "code": {"git_commit": "3f2c9e1 (recorded by the pipeline)"},
    "environment": {"python": platform.python_version(), "scikit-learn": sklearn.__version__, "numpy": np.__version__, "pandas": pd.__version__},
}
print(json.dumps(manifest, indent=1))
```

```text
seed 7: 0.9373  seed 7 again: 0.9373  seed 8: 0.9293
{
 "model": "churn-rf",
 "metrics": {
  "test_accuracy": 0.9293
 },
 "params": {
  "n_estimators": 100,
  "max_depth": 6
 },
 "seed": 8,
 "data": {
  "path": "customers_2026-11.csv",
  "sha256": "1fc08b7716b5037f",
  "rows": 3000
 },
 "code": {
  "git_commit": "3f2c9e1 (recorded by the pipeline)"
 },
 "environment": {
  "python": "3.13.18",
  "scikit-learn": "1.9.1",
  "numpy": "2.5.3",
  "pandas": "3.0.5"
 }
}
```

Same seed, same accuracy; a different seed gives a different score from the same data and code. That's exactly why comparisons between models must control randomness (or average over several seeds), and why the seed belongs in the manifest. Bit-for-bit reproducibility across machines can still break with different hardware, BLAS libraries or GPU nondeterminism; record what you can and test that results match within tolerance.

## Project structure

```text
churn-model/
  configs/train.yaml        hyperparameters, data version, thresholds
  data/                     not in Git: tracked by DVC or pointers to object storage
  src/churn/                features.py, train.py, evaluate.py, serve.py (importable package)
  tests/                    unit tests for features, data checks, model smoke tests
  notebooks/                exploration only; logic moves into src/ when it matters
  requirements.lock         pinned environment
  Dockerfile                image for training and serving
  dvc.yaml / pipeline.yaml  pipeline stages
```

## Common mistakes

- **Unpinned dependencies** (`scikit-learn>=1.0`), so retraining months later behaves differently.
- **Data overwritten in place** ("latest.csv").
- **Logic living only in notebooks.**
- **Comparing models on single random splits.**
- **No record** of which data trained the production model.

## Try it

A colleague's model reached 91% accuracy in March. You retrain "the same model" in November and get 87%. List what you'd check to find out why.

Possible answer: whether the data snapshot is the same (hash or version) or newer data with different patterns; library versions (scikit-learn defaults change between versions); random seeds and split method; the code commit and configuration (hyperparameters, feature list); the evaluation set (same test set, or a new one); and whether 91% was a lucky split (re-run March's setup with several seeds). A manifest from March would answer most of these at once.

## Summary

- Reproducibility needs versioned code, immutable data snapshots, pinned environments, controlled randomness and configuration.
- A manifest per training run links the model to everything that produced it.
- Structure projects so logic lives in tested packages, data is tracked outside Git, and pipelines are declared.

## Key terms

- **Reproducibility:** Getting the same result from the same inputs.
- **Data snapshot:** An immutable, identifiable version of a dataset.
- **Lock file:** A file pinning exact dependency versions.
- **Random seed:** A value fixing the sequence of random numbers.
- **Manifest:** A record linking a model to its data, code, environment and parameters.
