---
title: Logistic regression and probabilities
module: 4
position: 1
minutes: 25
objectives:
  - Explain how logistic regression turns a score into a probability
  - Train a logistic regression classifier in a pipeline
  - Use predict_proba and the decision threshold
  - Explain why probabilities are more useful than bare labels
skills: [ml-supervised-learning]
sources:
  - title: "scikit-learn: Linear models: logistic regression"
    url: https://scikit-learn.org/stable/modules/linear_model.html#logistic-regression
  - title: "scikit-learn: Toy datasets (breast cancer Wisconsin)"
    url: https://scikit-learn.org/stable/datasets/toy_dataset.html
---

## Why this matters

Logistic regression is the classification version of linear regression and, despite its name, it's a **classifier**. It's one of the most widely used models in industry (credit scoring, medical risk scores, click prediction) because it's fast, works well with many features, and gives **probabilities** you can reason about. It's also the standard baseline for classification and the basic building block of neural networks.

## From a score to a probability

Like linear regression, logistic regression computes a weighted sum of the features:

z = b + w₁·x₁ + … + wₙ·xₙ

But a probability must be between 0 and 1, and z can be any number. So it passes z through the **sigmoid** (logistic) function:

p = 1 / (1 + e^(−z))

```python
import numpy as np

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

print(np.round(sigmoid(np.array([-4, -1, 0, 1, 4])), 3))
```

```text
[0.018 0.269 0.5   0.731 0.982]
```

A large negative score gives a probability near 0, a score of 0 gives exactly 0.5, and a large positive score gives nearly 1. The model predicts class 1 when p ≥ 0.5 (that is, when z ≥ 0) and class 0 otherwise. **Training** finds the weights that make the predicted probabilities match the true labels as well as possible (it maximises the likelihood of the training labels, and scikit-learn adds regularisation by default).

## A real example: breast cancer screening data

The breast cancer dataset has 569 tumour samples with 30 measurements from images of cell nuclei (radius, texture, smoothness and so on), each labelled malignant or benign.

```python
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

data = load_breast_cancer()
X, y = data.data, data.target
print(data.target_names, (y == 0).sum(), (y == 1).sum())
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=0, stratify=y)

model = make_pipeline(StandardScaler(), LogisticRegression())
model.fit(X_train, y_train)
print(round(model.score(X_test, y_test), 3))
print(model.predict_proba(X_test[:3]).round(3))
print(model.predict(X_test[:3]), y_test[:3])
```

```text
['malignant' 'benign'] 212 357
0.958
[[0.004 0.996]
 [1.    0.   ]
 [1.    0.   ]]
[1 0 0] [1 0 0]
```

- In this dataset, label 0 means malignant and 1 means benign (212 and 357 samples). Always check what the labels mean; it's easy to get them backwards.
- Scaling comes first in the pipeline: logistic regression trains more reliably on standardised features, and its regularisation treats all features fairly (lesson 3.3).
- Test accuracy is 95.8%.
- `predict_proba` returns one column per class: for the first sample, a 0.4% probability of class 0 (malignant) and 99.6% of class 1 (benign). The other two are almost certainly malignant. `predict` turns these into labels using the 0.5 threshold.

(These are measurements from a research dataset; a real diagnostic tool needs far more validation, regulatory approval and medical oversight than any course example.)

## Why probabilities matter

A bare label ("malignant") hides how confident the model is. Probabilities let you:

- **Change the threshold.** In screening, missing a cancer is far worse than an unnecessary follow-up test, so you might flag anything above a 10% probability of malignancy instead of 50%. Lesson 4.2 shows how this trades one kind of error for another.
- **Rank cases.** Review the highest-risk cases first.
- **Combine with costs.** If a missed fraud costs 50,000 rubles and checking a payment costs 200, check every payment whose fraud probability × 50,000 is more than 200.
- **Say "I don't know".** Send uncertain cases (probabilities near 0.5) to a person.

For these uses, the probabilities must be **calibrated**: when the model says 70%, it should be right about 70% of the time. Logistic regression is often reasonably calibrated; some other models aren't, and scikit-learn has tools to fix that (`CalibratedClassifierCV`).

## More than two classes

Logistic regression handles multiclass problems too (wines from three growers, digits 0–9): it produces one probability per class, adding up to 1, and predicts the most probable class. In scikit-learn you use it exactly the same way.

## Common mistakes

- **Forgetting it's a classifier.** "Regression" in the name refers to how it works inside.
- **Not scaling features.** Training can be slow or fail to converge (you'll see a `ConvergenceWarning`); scale in a pipeline, or raise `max_iter`.
- **Misreading class order.** `predict_proba` columns follow `model.classes_`; check the label meanings.
- **Treating 0.5 as sacred.** Choose the threshold based on the costs of each type of error.

## Try it

1. A logistic regression produces the score z = 2 for a sample. Roughly what probability does it give, and which class does it predict?
2. Change the code above to predict "malignant" whenever its probability is at least 0.3. Hint: `model.predict_proba(X_test)[:, 0] >= 0.3`.

Possible answers: 1. sigmoid(2) ≈ 0.88, so class 1. 2. `flag = model.predict_proba(X_test)[:, 0] >= 0.3` gives True for samples to treat as malignant; column 0 is malignant because `model.classes_` is `[0, 1]` and 0 means malignant in this dataset.

## Summary

- Logistic regression computes a weighted sum z and turns it into a probability with the sigmoid; z = 0 gives 0.5.
- Use it in a pipeline with scaling; `predict_proba` gives class probabilities, `predict` applies a 0.5 threshold.
- Probabilities let you set thresholds by cost, rank cases and defer uncertain ones; check label meanings and class order.

## Key terms

- **Logistic regression:** A linear classifier that outputs probabilities through the sigmoid function.
- **Sigmoid function:** 1 / (1 + e^(−z)), which maps any number to a value between 0 and 1.
- **Decision threshold:** The probability above which a sample is assigned to the positive class.
- **Calibration:** How well predicted probabilities match observed frequencies.
- **Positive class:** The class a binary classifier is trying to detect (such as "malignant" or "fraud").
