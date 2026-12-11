---
title: Your first model with scikit-learn
module: 1
position: 3
minutes: 30
objectives:
  - Install scikit-learn and load a built-in dataset
  - Split data, train a classifier with fit, and predict with predict
  - Measure accuracy on test data
  - Compare a model with a simple baseline
skills: [ml-supervised-learning, ml-model-evaluation]
sources:
  - title: "scikit-learn: Getting started"
    url: https://scikit-learn.org/stable/getting_started.html
  - title: "scikit-learn: Nearest neighbors"
    url: https://scikit-learn.org/stable/modules/neighbors.html
  - title: "scikit-learn: Toy datasets (iris)"
    url: https://scikit-learn.org/stable/datasets/toy_dataset.html
---

## Why this matters

Enough theory: in this lesson you'll train a real model in about ten lines of Python. Along the way you'll meet the pattern that every scikit-learn model follows, so once you've learned it here, you can use dozens of other models the same way.

## Setting up

**scikit-learn** is the most widely used Python library for classical machine learning. Install it, with the other libraries this course uses, in a virtual environment:

```bash
python -m pip install scikit-learn pandas matplotlib
```

(NumPy comes with them.) The package is called `scikit-learn`, but you import it as `sklearn`. The examples in this course were run with scikit-learn 1.9 and Python 3.13; any recent version works, though very small differences in numbers are possible.

## The dataset: iris flowers

scikit-learn includes small classic datasets for learning. The **iris** dataset has 150 flowers of three species, with four measurements each:

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

iris = load_iris()
X, y = iris.data, iris.target
print(X.shape, y.shape)
print(iris.feature_names)
print(iris.target_names)
print(X[0], y[0])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)

model = KNeighborsClassifier(n_neighbors=5)
model.fit(X_train, y_train)
print(model.predict(X_test[:5]))
print(y_test[:5])
print(round(model.score(X_test, y_test), 3))
```

```text
(150, 4) (150,)
['sepal length (cm)', 'sepal width (cm)', 'petal length (cm)', 'petal width (cm)']
['setosa' 'versicolor' 'virginica']
[5.1 3.5 1.4 0.2] 0
[0 1 1 1 0]
[0 1 1 1 0]
0.974
```

Step by step:

1. **`X` and `y`:** by convention, `X` (capital) is the feature matrix, one row per example and one column per feature: 150 × 4. `y` holds the labels: 0, 1 or 2 for the three species. The first flower has measurements `[5.1 3.5 1.4 0.2]` and is species 0, setosa.
2. **`train_test_split`:** keeps 25% of the flowers aside as a **test set** the model never sees during training. `random_state=42` makes the random split the same every time you run it; `stratify=y` keeps the same share of each species in both parts. (Lesson 2.2 explains why the split matters so much.)
3. **The model:** `KNeighborsClassifier` is **k-nearest neighbours** (k-NN), one of the simplest models. To classify a new flower, it finds the 5 training flowers with the most similar measurements (the smallest distances) and takes a vote.
4. **`fit`:** trains the model on the training data. For k-NN, "training" simply stores the examples; other models do more work here.
5. **`predict`:** gives predictions for new examples. The first five test predictions match the true labels.
6. **`score`:** for classifiers, the **accuracy** on the given data: the share of correct predictions. 0.974 means 37 of the 38 test flowers were classified correctly.

## The scikit-learn pattern

Every scikit-learn model (called an **estimator**) works the same way:

```text
model = SomeModel(settings)   # create, choosing settings (hyperparameters)
model.fit(X_train, y_train)   # learn from training data
model.predict(X_new)          # predict for new data
model.score(X_test, y_test)   # evaluate
```

`n_neighbors=5` is a **hyperparameter**: a setting you choose before training, as opposed to the parameters the model learns. Lesson 5.1 shows how to choose hyperparameters properly.

## Predicting a new flower

```python
from sklearn.datasets import load_iris
from sklearn.neighbors import KNeighborsClassifier

iris = load_iris()
model = KNeighborsClassifier(n_neighbors=5).fit(iris.data, iris.target)
new_flower = [[5.0, 3.4, 1.5, 0.2]]   # sepal length, sepal width, petal length, petal width (cm)
print(iris.target_names[model.predict(new_flower)])
print(model.predict_proba(new_flower))
```

```text
['setosa']
[[1. 0. 0.]]
```

Two things to notice: `predict` needs a 2D input (a list of examples), even for one flower, hence the double brackets. And `predict_proba` gives the share of votes for each class: all 5 neighbours were setosa. (`fit` returns the model itself, so `KNeighborsClassifier(...).fit(...)` works in one line.)

## Always compare with a baseline

Is 97.4% accuracy good? You can't tell without a comparison. A **baseline** is the simplest possible "model". For classification, a common one always predicts the most frequent class:

```python
from sklearn.datasets import load_iris
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split

X, y = load_iris(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)
baseline = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
print(round(baseline.score(X_test, y_test), 3))
```

```text
0.316
```

Guessing one species every time gives 31.6% (the three species are roughly equal in number). Our k-NN model is far better. In real problems, the baseline is often surprisingly hard to beat, and sometimes a project's honest conclusion is that the model isn't worth it. Lesson 4.2 shows a case where 99% accuracy is useless.

## Common mistakes

- **Scoring on the training data.** It overstates performance; always report test (or cross-validated) results.
- **Passing a single example as a 1D list.** Use `[[...]]`, one row per example.
- **No `random_state`.** Results change every run, making comparisons confusing.
- **No baseline.** A number without a comparison means little.

## Try it

1. Change `n_neighbors` to 1 and to 25. What happens to the test accuracy?
2. Train the model using only the two **petal** features (`X[:, 2:]`). Is it still accurate?
3. What does `random_state` do, and why does it matter when comparing models?

Possible answers: 1. You'll see small changes in accuracy (iris is easy, so most values of k do well); later lessons show why very small k tends to overfit and very large k to underfit. 2. Yes: petal measurements alone separate the species very well. 3. It fixes the random split, so different runs and different models are compared on exactly the same data.

## Summary

- Load data, split it with `train_test_split`, then `fit` on the training part, `predict` and `score` on the test part.
- `X` is the feature matrix (rows = examples), `y` the labels.
- k-nearest neighbours classifies by a vote of the most similar training examples.
- Hyperparameters are settings you choose; parameters are learned.
- Always compare with a baseline such as `DummyClassifier`.

## Key terms

- **scikit-learn:** A Python library for machine learning, imported as `sklearn`.
- **Estimator:** Any scikit-learn object with a `fit` method.
- **k-nearest neighbours (k-NN):** A model that predicts from the k most similar training examples.
- **Accuracy:** The share of predictions that are correct.
- **Hyperparameter:** A model setting chosen before training, such as `n_neighbors`.
- **Baseline:** A very simple model used as a point of comparison.
