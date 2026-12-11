---
title: From experiment to project
module: 6
position: 2
minutes: 25
objectives:
  - Save and load a trained pipeline with joblib, and know the security caveat
  - "Make experiments reproducible: seeds, versions, recorded results"
  - Organise a machine learning project so others can run it
  - Describe what changes when a model is used in production
skills: [responsible-ml, ml-data-preparation]
sources:
  - title: "scikit-learn: Model persistence"
    url: https://scikit-learn.org/stable/model_persistence.html
  - title: "scikit-learn: Controlling randomness"
    url: https://scikit-learn.org/stable/common_pitfalls.html#controlling-randomness
---

## Why this matters

A model in a notebook that only you can run is an experiment, not a product. To be useful, it has to be saved, loaded by an application, reproduced by your colleagues (or by you, six months later), and watched once it's in use. This lesson covers the practical habits that turn experiments into projects.

## Saving and loading a model

Save the **whole pipeline**, preparation included, not just the final model. Then the application can pass raw data and get predictions, with exactly the same preparation as in training.

```python
import joblib
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
model = make_pipeline(StandardScaler(), LogisticRegression()).fit(X, y)
joblib.dump(model, "cancer_model.joblib")

loaded = joblib.load("cancer_model.joblib")
print((loaded.predict(X[:5]) == model.predict(X[:5])).all())
```

```text
True
```

`joblib` (installed with scikit-learn) saves Python objects to a file and loads them back; the loaded pipeline predicts exactly as the original did.

Two important cautions from the scikit-learn documentation:

- **Never load a model file from a source you don't trust.** Loading a joblib or pickle file can run arbitrary code, so a malicious file could take over your computer. Treat model files like programs.
- **Versions matter.** A model saved with one version of scikit-learn may not load, or may behave differently, with another. Record the versions you used (see below), and load models with the same versions. For sharing models across systems, the documentation describes other formats such as ONNX and skops.

## Reproducibility

Someone else should be able to get your results. That needs:

- **Fixed randomness:** set `random_state` on splits, models with randomness (trees, forests, k-means) and searches. Without it, every run gives slightly different numbers, and you can't tell whether a change helped.
- **Recorded versions:** a `requirements.txt` file listing the exact packages, for example generated with `python -m pip freeze > requirements.txt`, and the Python version.
- **Data you can identify:** where the data came from, when, and how it was filtered. If it changes over time, keep a snapshot or a version identifier.
- **Code, not clicks:** the steps from raw data to final model should be a script or a notebook that runs from top to bottom without manual edits.
- **A results log:** which models and settings you tried, with their cross-validation scores, so decisions can be explained later. A simple table in a Markdown file is enough to start.

## Organising the project

A layout that works for small projects:

```text
churn-model/
├── README.md            what it does, how to run it, results, limitations
├── requirements.txt     exact package versions
├── data/                raw data (or instructions to get it; don't commit private data)
├── notebooks/           exploration
├── src/
│   ├── train.py         loads data, builds the pipeline, tunes, evaluates, saves the model
│   └── predict.py       loads the saved pipeline, predicts for new data
├── models/              saved models (often kept out of Git if large)
├── MODEL_CARD.md        the model card (lesson 6.1)
└── tests/               tests for data loading and prediction code
```

Keep exploration in notebooks if you like, but move the final training steps into a script that anyone can run with one command. The testing skills from the Software Testing course apply too: test that `predict.py` accepts the expected columns, rejects bad input clearly, and returns predictions of the right shape and range.

## A minimal prediction script

```python
# src/predict.py
import sys

import joblib
import pandas as pd

model = joblib.load("models/churn_model.joblib")
new_customers = pd.read_csv(sys.argv[1])
predictions = model.predict_proba(new_customers)[:, 1]
for customer_id, p in zip(new_customers["customer_id"], predictions):
    print(f"{customer_id}: {p:.2f}")
```

Run as `python src/predict.py new_customers.csv`. (If `customer_id` isn't a feature, drop it before predicting; that's exactly the kind of thing to cover with a test.) In a web application, the same `joblib.load` and `predict_proba` calls would sit behind an API endpoint, for example with FastAPI.

## In production

Once real people rely on a model, new questions appear:

- **Monitoring:** are the inputs still similar to the training data (**data drift**)? Is performance holding up? You often learn the true labels later (did the customer actually leave?), so compare predictions with outcomes as they arrive.
- **Retraining:** when performance drops, retrain on newer data, evaluate again, and update the model card.
- **Fallbacks:** what happens if the model service is down, or gets unusual input? A safe default and clear error handling.
- **Feedback loops:** a model's decisions can change the data it later learns from (if a model refuses loans to a group, you never learn whether they would have repaid). Be aware of this when retraining.

These practices are called **MLOps** (machine learning operations), and they're a field of their own.

## Common mistakes

- **Saving only the model, not the pipeline.** Then preparation must be re-coded by hand, and small differences cause wrong predictions.
- **Loading model files from the internet without thinking.** They can contain code.
- **No `random_state` and no `requirements.txt`.** Nobody can reproduce your results.
- **Committing private data or huge model files to Git.**

## Try it

1. Why should you save the whole pipeline rather than just the `LogisticRegression` step?
2. A colleague emails you a `.joblib` model file from an unknown website "that's really accurate". What do you do?

Possible answers: 1. The pipeline includes the scaler (and any imputers and encoders) fitted on the training data; without it, new data wouldn't be prepared the same way, and predictions would be wrong. 2. Don't load it: loading can run arbitrary code. Ask for the training code and data instead, or use a trusted, safer format, and check the source.

## Summary

- Save the whole fitted pipeline with `joblib.dump`, load with `joblib.load`; only load files you trust, with the same library versions.
- Reproducibility needs `random_state`, recorded versions, identified data, runnable code and a results log.
- Organise projects with a README, a training script, a prediction script, a model card and tests.
- In production, monitor for drift, plan retraining and fallbacks, and watch for feedback loops.

## Key terms

- **Model persistence:** Saving a trained model to a file and loading it later.
- **joblib:** A library for saving and loading Python objects, used with scikit-learn.
- **Reproducibility:** Being able to get the same results again from the same code and data.
- **Data drift:** Changes in input data over time compared with the training data.
- **MLOps:** Practices for deploying, monitoring and maintaining machine learning systems.
