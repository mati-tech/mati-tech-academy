---
title: Machine learning in a nutshell
module: 4
position: 1
minutes: 45
objectives:
  - Distinguish supervised, unsupervised and reinforcement learning
  - Train and evaluate a model
  - Recognise overfitting
skills: [ai-learning-methods]
sources:
  - title: "scikit-learn user guide"
    url: https://scikit-learn.org/stable/user_guide.html
  - title: "Hastie, Tibshirani and Friedman: The Elements of Statistical Learning (free online)"
    url: https://hastie.su.domains/ElemStatLearn/
  - title: "Domingos: A few useful things to know about machine learning (CACM, 2012)"
    url: https://doi.org/10.1145/2347736.2347755
---

## Why this matters

Most of today's AI successes come from **machine learning**: instead of writing rules, you give examples and an algorithm finds patterns that generalise to new cases. That makes it possible to recognise speech, detect fraud or predict demand, where hand-written rules would be hopeless. But learning from data brings its own failure modes (overfitting, leakage, biased data, misleading metrics), and understanding them is what separates working systems from impressive-looking demos.

## Kinds of learning

- **Supervised learning**: learn a mapping from inputs to known outputs. **Classification** (spam or not, which digit) and **regression** (price, demand).
- **Unsupervised learning**: find structure without labels: **clustering** (customer segments), **dimensionality reduction**, anomaly detection.
- **Self-supervised learning**: create labels from the data itself (predict the next word, a masked patch): how large language and vision models are pre-trained.
- **Reinforcement learning**: learn actions from rewards (lesson 4.3).

## The workflow

1. Define the task, the target and the metric that matters.
2. Collect and split data: **training** (fit), **validation** (choose settings), **test** (final, untouched estimate).
3. Start with a **baseline** (predict the most common class, a simple rule).
4. Train models, tune **hyperparameters** with validation data or cross-validation.
5. Evaluate once on the test set; analyse errors.

## Overfitting in action

A model that's too flexible memorises its training data, including noise, and does worse on new data: **overfitting**. Too simple a model **underfits**. The example trains decision trees of increasing depth on a real medical dataset (breast tumour measurements from scikit-learn) and compares training and validation accuracy with a baseline and a regularised linear model:

```python
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.dummy import DummyClassifier
X, y = load_breast_cancer(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
X_fit, X_val, y_fit, y_val = train_test_split(X_tr, y_tr, test_size=0.25, random_state=0, stratify=y_tr)
print(f"{len(X)} tumours, {X.shape[1]} features; train {len(X_fit)}, validation {len(X_val)}, test {len(X_te)}")
base = DummyClassifier(strategy="most_frequent").fit(X_fit, y_fit)
print(f"baseline (always the most common class): validation accuracy {base.score(X_val, y_val):.3f}")
best = None
for depth in (1, 2, 3, 5, 8, None):
    tree = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(X_fit, y_fit)
    tr, va = tree.score(X_fit, y_fit), tree.score(X_val, y_val)
    print(f"tree depth {str(depth):4}: train {tr:.3f}, validation {va:.3f}, gap {tr - va:+.3f}")
    if best is None or va > best[1]: best = (depth, va)
logreg = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000)).fit(X_fit, y_fit)
print(f"logistic regression: train {logreg.score(X_fit, y_fit):.3f}, validation {logreg.score(X_val, y_val):.3f}")
final = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000)).fit(X_tr, y_tr)
print(f"chosen model (logistic regression) refit on train+validation, test accuracy once: {final.score(X_te, y_te):.3f}; best tree depth was {best[0]}")
```

```text
569 tumours, 30 features; train 319, validation 107, test 143
baseline (always the most common class): validation accuracy 0.626
tree depth 1   : train 0.931, validation 0.916, gap +0.015
tree depth 2   : train 0.966, validation 0.963, gap +0.003
tree depth 3   : train 0.975, validation 0.953, gap +0.022
tree depth 5   : train 0.997, validation 0.953, gap +0.044
tree depth 8   : train 1.000, validation 0.953, gap +0.047
tree depth None: train 1.000, validation 0.953, gap +0.047
logistic regression: train 0.994, validation 0.981
chosen model (logistic regression) refit on train+validation, test accuracy once: 0.958; best tree depth was 2
```

The unlimited-depth tree fits the training data perfectly, but its validation accuracy is no better than (and here worse than) shallower trees: it has memorised noise. The baseline shows that about 63% accuracy comes for free, so a model has to beat that substantially. The regularised linear model generalises best here, and the test set, used once at the end, gives an honest estimate. On a medical task you'd also report sensitivity and specificity (lesson 5.2), since accuracy hides which mistakes are made.

## What makes learning work

- **Representative data**: training data must resemble the data the model will see (same population, conditions and time).
- **Good features** or models that learn features (deep learning).
- **Regularisation** and simpler models against overfitting; more data helps most.
- **No leakage**: information from the future or the test set must not leak into training.
- **Monitoring** after deployment: data drifts.

## Common mistakes

- **Evaluating on training data.**
- **Tuning on the test set** until it looks good.
- **No baseline.**
- **Accuracy on imbalanced data.**
- **Assuming correlation found by a model is causation.**

## Try it

A shop trains a model to predict which customers will stop buying, using all customers' data from last year, and reports 98% accuracy. List three questions you'd ask before trusting it.

Possible answer: what's the baseline (if only 2% of customers stopped buying, predicting "nobody leaves" already gives 98%); was it evaluated on a separate, later time period rather than the training data (customers from this year, not last year); does any feature leak the outcome (for example "days since last purchase" measured after the period); and what are precision and recall for leavers, the group the business actually cares about.

## Summary

- Machine learning learns patterns from data: supervised, unsupervised, self-supervised and reinforcement learning.
- Split data into training, validation and test; compare with baselines; tune on validation, test once.
- Overfitting shows as a gap between training and validation performance; regularisation, simpler models and more data help.

## Key terms

- **Supervised learning:** Learning from inputs with known outputs.
- **Overfitting:** Fitting training data noise so that new data is predicted worse.
- **Validation set:** Data used to choose models and hyperparameters.
- **Hyperparameter:** A setting chosen before training, such as tree depth.
- **Baseline:** A simple reference model to compare against.
