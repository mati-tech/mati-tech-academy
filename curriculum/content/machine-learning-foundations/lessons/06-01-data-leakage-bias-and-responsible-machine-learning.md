---
title: Data leakage, bias and responsible machine learning
module: 6
position: 1
minutes: 30
objectives:
  - Recognise common forms of data leakage and prevent them
  - Check whether a model performs equally well for different groups
  - Name sources of bias in data and models
  - Document a model's purpose, data, performance and limits in a model card
skills: [responsible-ml, ml-model-evaluation]
sources:
  - title: "scikit-learn: Common pitfalls and recommended practices"
    url: https://scikit-learn.org/stable/common_pitfalls.html
  - title: "Mitchell et al. (2019): Model Cards for Model Reporting"
    url: https://arxiv.org/abs/1810.03993
  - title: "Google Machine Learning Crash Course"
    url: https://developers.google.com/machine-learning/crash-course
---

## Why this matters

The most dangerous machine learning failures aren't models that obviously don't work. They're models that look excellent in testing and then fail in real use, or that work well on average but badly for some people. Two causes are behind many of them: **data leakage**, which makes evaluations dishonestly optimistic, and **bias**, which makes models unfair or unreliable for some groups. Both are preventable if you know what to look for.

## Data leakage

**Data leakage** happens when information that wouldn't be available at prediction time, or information from the test data, gets into training. The model then seems to perform brilliantly, and the brilliance disappears in production.

### A dramatic example

Here's pure noise: 100 examples, 5,000 random features and random labels. There is **nothing** to learn, so honest accuracy should be about 50%.

```python
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

# Pure noise: 100 examples, 5,000 random features, random labels. Nothing to learn.
rng = np.random.default_rng(0)
X = rng.normal(size=(100, 5000))
y = rng.integers(0, 2, size=100)

# WRONG: choose the 20 "best" features using ALL the data, then cross-validate
X_selected = SelectKBest(f_classif, k=20).fit_transform(X, y)
print(round(cross_val_score(LogisticRegression(), X_selected, y, cv=5).mean(), 3))

# RIGHT: selection inside the pipeline, so each fold selects using its training part only
pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression())
print(round(cross_val_score(pipe, X, y, cv=5).mean(), 3))
```

```text
0.85
0.48
```

The wrong way reports **85%** accuracy on random noise. With 5,000 random features, some happen to match the labels by chance; choosing them using all the data, including what later becomes the test folds, lets the model "see" the test answers. Inside a pipeline, feature selection is redone on each training fold only, and the honest result is 48%: no better than guessing, which is the truth.

### Common forms of leakage

- **Preparing data before splitting:** scaling, imputing, selecting features or PCA fitted on all data. Fix: pipelines.
- **Features from the future:** "refund issued" when predicting refunds; "days in hospital" when predicting admission. Ask for every feature: would I know this **at the moment** I need the prediction?
- **Proxies for the label:** an ID or timestamp that happens to correlate with the label (for example, all positive cases were collected later, so they have larger IDs).
- **Duplicates or related rows across the split:** the same customer or patient in both training and test sets (lesson 2.2).
- **Tuning on the test set** (lesson 5.1).

A useful alarm: results that seem **too good to be true** usually are. Investigate before celebrating.

## Bias and fairness

A model learns patterns from its data. If the data is unrepresentative, or records unfair past decisions, the model can perform worse for some groups or repeat the unfairness, at scale and with an appearance of objectivity.

### Where bias comes from

- **Unrepresentative data:** a face recognition system trained mostly on one group of people works less well for others; a speech model trained on one accent struggles with others.
- **Historical bias:** labels reflect past human decisions (who was hired, who got a loan) that may have been unfair.
- **Measurement bias:** the label is a poor proxy for what you care about (using "arrests" as a measure of "crime" reflects where police patrol, not only where crime happens).
- **Deployment mismatch:** a model built for one population or purpose is used for another.

### Check performance by group

An overall metric can hide large differences. Made-up results of a screening model for two groups of patients:

```python
import numpy as np
from sklearn.metrics import recall_score

# Made-up results of a screening model, for two groups of patients
y_true  = np.array([1, 1, 1, 1, 1, 0, 0, 0,   1, 1, 1, 1, 1, 0, 0, 0])
y_pred  = np.array([1, 1, 1, 1, 0, 0, 0, 0,   1, 0, 0, 1, 0, 0, 0, 0])
group   = np.array(["A"] * 8 + ["B"] * 8)
print(round(recall_score(y_true, y_pred), 3))
for g in ("A", "B"):
    mask = group == g
    print(g, round(recall_score(y_true[mask], y_pred[mask]), 3))
```

```text
0.6
A 0.8
B 0.4
```

Overall recall is 60%, but the model catches 80% of real cases in group A and only **40%** in group B. Patients in group B would be harmed far more often by missed diagnoses. You'd never see this from the overall number. So: break your metrics down by relevant groups (region, age band, device type, language…), where you lawfully and ethically can, and investigate gaps.

Fixing bias is hard, and there's no single technical solution: better and more representative data, different thresholds or models, human review for affected cases, or sometimes the conclusion that a model shouldn't be used for this decision at all. Many countries also have laws on automated decisions and personal data; if you build systems that affect people, find out which apply.

## Documenting models: model cards

A **model card** (proposed by Margaret Mitchell and colleagues at Google in 2019) is a short document that travels with a model. It typically covers:

- **Intended use:** what the model is for, and what it's **not** for.
- **Training data:** where it came from, its time period, and known gaps.
- **Evaluation:** metrics, how they were measured (test set, cross-validation), and results **broken down by relevant groups**.
- **Limitations and risks:** where it performs poorly, failure modes, ethical considerations.
- **Maintenance:** who owns it, and when it should be re-evaluated.

Writing one forces the questions this lesson raises, and it helps the people who use or are affected by the model understand what it can and can't do. You'll write one for the capstone.

## Other responsibilities

- **Privacy:** use only data you're allowed to use, remove what you don't need, and protect what you keep.
- **Drift:** the world changes, so models degrade; monitor performance after deployment and retrain when needed.
- **Human oversight:** for decisions with serious consequences, keep a person in the loop and provide a way to challenge decisions.

## Common mistakes

- **Fitting any preparation step outside the pipeline.**
- **Using features that wouldn't exist at prediction time.**
- **Reporting only overall metrics.**
- **Treating "the data says so" as neutral.** Data reflects how it was collected.
- **Shipping a model without documenting its limits.**

## Try it

1. A model predicting whether a hospital patient will need intensive care uses the feature "number of intensive-care medications given". What's wrong?
2. A loan model's accuracy is 91% overall, 94% for applicants from cities and 78% for applicants from villages. What would you do?

Possible answers: 1. Leakage: those medications are given **after** the patient is in intensive care, so the feature wouldn't exist at prediction time. 2. Investigate before deploying: how many village applicants are in the data, whether their features are recorded differently, which errors they suffer (wrongly refused or wrongly approved). Consider more representative data, a separate evaluation, human review, and record the gap in the model card.

## Summary

- Data leakage lets test or future information into training; it makes results look too good. Prevent it with pipelines, careful feature choice and clean splits.
- Bias comes from unrepresentative data, unfair historical labels, poor proxies and mismatched use; always check metrics by group.
- Model cards document intended use, data, evaluation by group, limits and maintenance.
- Respect privacy, monitor for drift and keep humans involved in serious decisions.

## Key terms

- **Data leakage:** Information unavailable at prediction time, or from test data, influencing training.
- **Bias (in ML):** Systematic errors or unfairness affecting some groups or situations more than others.
- **Proxy:** A feature or label that stands in for something else, sometimes misleadingly.
- **Model card:** A short document describing a model's purpose, data, performance and limitations.
- **Drift:** Changes in data over time that make a model's performance worse.
