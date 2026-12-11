---
title: Decision trees, random forests and nearest neighbours
module: 4
position: 3
minutes: 30
objectives:
  - Explain how a decision tree makes predictions and read a small tree
  - Explain why a random forest usually beats a single tree
  - Use feature importances, with their limits
  - Compare tree-based and distance-based models, including the effect of scaling
skills: [ml-supervised-learning]
sources:
  - title: "scikit-learn: Decision trees"
    url: https://scikit-learn.org/stable/modules/tree.html
  - title: "scikit-learn: Ensembles: random forests"
    url: https://scikit-learn.org/stable/modules/ensemble.html#random-forests-and-other-randomized-tree-ensembles
  - title: "scikit-learn: Nearest neighbors"
    url: https://scikit-learn.org/stable/modules/neighbors.html
---

## Why this matters

Linear models assume straight-line effects. Many real patterns aren't like that: risk might be low below some age, jump in the middle, and level off. **Decision trees** capture such patterns naturally, and **random forests**, which combine many trees, are among the most reliable models for table-shaped data. Together with k-nearest neighbours (from lesson 1.3), they give you three quite different ways of learning, and knowing their strengths helps you choose.

## Decision trees

A decision tree is a flowchart of yes/no questions about the features. To predict, you start at the top and follow the answers down to a **leaf**, which gives the prediction. Training chooses, at each step, the question that best separates the classes (for regression, the one that best reduces the error).

```python
from sklearn.datasets import load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

wine = load_wine()
X_train, X_test, y_train, y_test = train_test_split(
    wine.data, wine.target, test_size=0.3, random_state=1, stratify=wine.target)

tree = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X_train, y_train)
print(export_text(tree, feature_names=list(wine.feature_names)))
print("tree:", round(tree.score(X_test, y_test), 3))

forest = RandomForestClassifier(n_estimators=200, random_state=0).fit(X_train, y_train)
print("forest:", round(forest.score(X_test, y_test), 3))
top = sorted(zip(forest.feature_importances_, wine.feature_names), reverse=True)[:3]
print([(name, round(float(imp), 3)) for imp, name in top])
```

```text
|--- color_intensity <= 3.46
|   |--- class: 1
|--- color_intensity >  3.46
|   |--- flavanoids <= 1.58
|   |   |--- class: 2
|   |--- flavanoids >  1.58
|   |   |--- class: 0

tree: 0.889
forest: 1.0
[('proline', 0.191), ('color_intensity', 0.161), ('flavanoids', 0.149)]
```

The tree, limited to two levels (`max_depth=2`), reads like rules a person could follow:

- If colour intensity ≤ 3.46, it's grower 1.
- Otherwise, if flavanoids ≤ 1.58, grower 2; else grower 0.

Two questions get 88.9% of the test wines right. That **readability** is a big strength of small trees: you can show the rules to experts and check they make sense.

Strengths of trees: they handle non-linear patterns and interactions, need no scaling, and are easy to explain when small. Weakness: a deep tree **overfits** easily (you saw a tree score 1.0 on training data in lesson 2.2), and small changes in the data can produce a very different tree. Control depth with `max_depth` or `min_samples_leaf`.

## Random forests

A **random forest** trains many trees (here 200), each on a random sample of the training rows and considering random subsets of features at each split, and then lets them **vote** (for regression, it averages). Each tree overfits in its own way, but their errors partly cancel out, so the forest is much more stable and accurate than any single tree. Here it classifies every test wine correctly.

The price: a forest of 200 trees is no longer readable. **Feature importances** give a summary of which features the forest relied on most (proline, colour intensity, flavanoids here). Use them carefully:

- They show what the **model** uses, not what **causes** the outcome.
- When features are strongly related to each other, importance gets split between them, so each can look less important than it is.
- scikit-learn's default importances can favour features with many distinct values; **permutation importance** (`sklearn.inspection.permutation_importance`) is a more reliable alternative.

Random forests are an excellent default for table-shaped data: strong results with little tuning. **Gradient boosting** models (scikit-learn's `HistGradientBoostingClassifier`, and libraries like XGBoost and LightGBM) build trees one after another, each correcting the last, and often do even better; they're worth exploring next.

## k-nearest neighbours, and why scaling matters

k-NN (lesson 1.3) predicts from the k most similar training examples. It's simple and makes no assumptions about the shape of the pattern, but because it's based on **distances**, feature scales matter enormously:

```python
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

wine = load_wine()
X_train, X_test, y_train, y_test = train_test_split(
    wine.data, wine.target, test_size=0.3, random_state=1, stratify=wine.target)
raw = KNeighborsClassifier().fit(X_train, y_train)
scaled = make_pipeline(StandardScaler(), KNeighborsClassifier()).fit(X_train, y_train)
print(round(raw.score(X_test, y_test), 3), round(scaled.score(X_test, y_test), 3))
```

```text
0.648 0.926
```

Without scaling, proline (values in the hundreds and thousands) swamps every other feature in the distance calculation, and accuracy is 64.8%. After standardising, all 13 features count, and accuracy jumps to 92.6%. Trees don't have this problem: they split one feature at a time, so its scale doesn't matter.

## Choosing between them

| | Linear / logistic regression | Decision tree | Random forest | k-NN |
| --- | --- | --- | --- | --- |
| Non-linear patterns | Only with extra features | Yes | Yes | Yes |
| Needs scaling | Yes (recommended) | No | No | Yes, essential |
| Easy to explain | Yes (coefficients) | Yes, if small | Partly (importances) | Partly (show neighbours) |
| Overfitting risk | Low, regularised | High if deep | Low | High if k is small |
| Good default for tables | Baseline | Rarely alone | Yes | Small datasets |

In practice: start with a simple baseline (logistic or linear regression), try a random forest, compare them fairly with cross-validation (lesson 5.1), and consider how much explainability your users need.

## Common mistakes

- **Unlimited tree depth.** Set `max_depth` or `min_samples_leaf`, or use a forest.
- **Reading feature importances as causes.**
- **Using k-NN without scaling.**
- **Forgetting `random_state` for trees and forests.** Results then change on every run.

## Try it

1. Following the printed tree, which grower is a wine with colour intensity 5.0 and flavanoids 2.4?
2. Why doesn't a decision tree care whether a feature is measured in grams or kilograms?

Possible answers: 1. Colour intensity 5.0 > 3.46, then flavanoids 2.4 > 1.58, so grower 0. 2. A tree only asks "is this feature above some threshold?"; changing units moves the threshold but gives the same split.

## Summary

- Decision trees predict by following yes/no questions; small trees are readable, deep trees overfit.
- Random forests average many randomised trees: accurate, stable, little tuning; feature importances summarise them but aren't causes.
- k-NN depends on distances, so scaling is essential; trees don't need scaling.
- Compare a simple baseline with a forest, and weigh accuracy against explainability.

## Key terms

- **Decision tree:** A model that predicts by a sequence of feature-threshold questions.
- **Leaf:** An end point of a tree, holding a prediction.
- **Random forest:** An ensemble of randomised decision trees whose predictions are combined.
- **Ensemble:** A model that combines several models.
- **Feature importance:** A score of how much a model relies on each feature.
- **Gradient boosting:** An ensemble that adds trees one at a time, each correcting the previous errors.
