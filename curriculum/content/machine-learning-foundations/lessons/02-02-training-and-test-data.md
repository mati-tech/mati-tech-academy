---
title: Training and test data
module: 2
position: 2
minutes: 25
objectives:
  - Explain why models must be evaluated on data they didn't train on
  - Recognise overfitting from training and test scores
  - Split data with train_test_split, using stratify for classification
  - "Know when a random split is wrong: time order and grouped data"
skills: [ml-model-evaluation]
sources:
  - title: "scikit-learn: Cross-validation: evaluating estimator performance"
    url: https://scikit-learn.org/stable/modules/cross_validation.html
  - title: "scikit-learn: Common pitfalls and recommended practices"
    url: https://scikit-learn.org/stable/common_pitfalls.html
---

## Why this matters

A student who memorises last year's exam answers can score 100% on last year's exam and still fail this year's. Models do exactly the same thing: they can **memorise** the training data instead of learning patterns that **generalise** to new data. The only way to find out which happened is to test the model on data it has never seen. This single idea, the train/test split, is the foundation of honest machine learning.

## Overfitting, seen in numbers

A **decision tree** (lesson 4.3) asks a series of yes/no questions about the features. With no limit, it keeps splitting until it classifies every training example perfectly. Here it is on the breast cancer dataset (569 tumours, 30 measurements each, labelled benign or malignant):

```python
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=0, stratify=y)

deep = DecisionTreeClassifier(random_state=0).fit(X_train, y_train)
print("deep tree  train:", round(deep.score(X_train, y_train), 3),
      " test:", round(deep.score(X_test, y_test), 3))

small = DecisionTreeClassifier(max_depth=3, random_state=0).fit(X_train, y_train)
print("depth 3    train:", round(small.score(X_train, y_train), 3),
      " test:", round(small.score(X_test, y_test), 3))
```

```text
deep tree  train: 1.0  test: 0.902
depth 3    train: 0.977  test: 0.916
```

- The unlimited tree is **perfect on the training data** (1.0) but scores 0.902 on the test data. It has memorised details, including noise, that don't hold for new tumours. That gap between training and test performance is the signature of **overfitting**.
- The tree limited to 3 levels of questions is a bit worse on training data but **better on new data**. Simpler can generalise better.

If you'd only looked at training accuracy, you'd have picked the worse model and believed it was perfect.

## Underfitting

The opposite problem, **underfitting**, is a model too simple to capture the pattern: it does badly on **both** training and test data. A straight line through clearly curved data underfits. Lesson 3.3 looks at both problems in detail.

| | Training score | Test score |
| --- | --- | --- |
| Underfitting | Low | Low |
| Good fit | High | Close to training |
| Overfitting | Very high | Much lower than training |

## How to split

`train_test_split` shuffles the rows and divides them:

- **`test_size`:** typically 0.2 or 0.25 (20–25% for testing). With lots of data, a smaller share is fine.
- **`random_state`:** fixes the shuffle, so results are reproducible.
- **`stratify=y`** (for classification): keeps the class proportions the same in both parts. This matters when a class is rare:

```python
import numpy as np
from sklearn.model_selection import train_test_split

y = np.array([0] * 90 + [1] * 10)
X = np.arange(100).reshape(-1, 1)
_, _, _, y_test_plain = train_test_split(X, y, test_size=0.2, random_state=3)
_, _, _, y_test_strat = train_test_split(X, y, test_size=0.2, random_state=3, stratify=y)
print(y_test_plain.sum(), y_test_strat.sum())
```

```text
4 2
```

With 10% of examples in class 1, a test set of 20 should have about 2. The plain random split happened to put 4 there (twice the real share); the stratified split puts exactly 2. With small or imbalanced data, unlucky splits can make results look much better or worse than they are.

## The golden rule: the test set is for the end

The test set is your simulation of the future. If you use it to make decisions (which model, which settings), you gradually fit those decisions to the test set, and its score stops being an honest estimate. So:

- Make all choices using the training data only (lesson 5.1 shows **cross-validation**, which does this properly).
- Use the test set **once**, at the end, to report the final performance.
- Never fit **anything** on the test set, including preparation steps such as scaling (lesson 2.3).

## When a random split is wrong

Random splitting assumes examples are independent and that the future looks like a random sample of the past. Two common situations break that:

- **Time-ordered data** (sales, prices, sensor readings): a random split lets the model "see the future" during training. Split by time instead: train on earlier data, test on later data. scikit-learn's `TimeSeriesSplit` helps.
- **Grouped data:** several rows from the same patient, customer or photo session. If rows from one patient are in both training and test sets, the model can recognise the patient rather than learn the condition, and the score is too optimistic. Keep each group entirely on one side (`GroupShuffleSplit`, `GroupKFold`).

Ask: "When this model is used for real, what will the new data look like?" and make the test set look like that.

## Common mistakes

- **Evaluating on training data.** It measures memory, not learning.
- **Tuning on the test set.** Its score becomes optimistic.
- **Random splits for time series or grouped data.**
- **Forgetting `stratify` with rare classes.**

## Try it

1. A model scores 0.99 on training data and 0.71 on test data. What's happening, and what might you try?
2. You're predicting next month's sales from 3 years of monthly data. How should you split it?

Possible answers: 1. Overfitting. Try a simpler model (for a tree, limit `max_depth`), regularisation (lesson 3.3), more training data, or fewer noisy features. 2. By time: train on the earlier months and test on the most recent ones, never randomly.

## Summary

- Evaluate on data the model didn't train on; training scores overstate performance.
- Overfitting: much better on training than test data. Underfitting: poor on both.
- Use `train_test_split` with `random_state`, and `stratify=y` for classification.
- Keep the test set for the final evaluation only; split by time or by group when the data requires it.

## Key terms

- **Generalisation:** A model's ability to perform well on new, unseen data.
- **Overfitting:** Learning the training data's noise and details so that performance on new data suffers.
- **Underfitting:** A model too simple to capture the real pattern.
- **Test set:** Data held back to estimate performance on new data.
- **Stratified split:** A split that keeps class proportions equal in each part.
