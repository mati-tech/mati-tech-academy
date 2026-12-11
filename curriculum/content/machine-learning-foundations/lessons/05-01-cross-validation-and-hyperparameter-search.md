---
title: Cross-validation and hyperparameter search
module: 5
position: 1
minutes: 30
objectives:
  - Explain k-fold cross-validation and why it's more reliable than one split
  - Estimate model performance with cross_val_score
  - Tune hyperparameters with GridSearchCV without touching the test set
  - "Describe the full workflow: split, tune with CV, evaluate once on the test set"
skills: [ml-model-evaluation]
sources:
  - title: "scikit-learn: Cross-validation: evaluating estimator performance"
    url: https://scikit-learn.org/stable/modules/cross_validation.html
  - title: "scikit-learn: Tuning the hyper-parameters of an estimator"
    url: https://scikit-learn.org/stable/modules/grid_search.html
---

## Why this matters

You've seen two problems already. First, one train/test split can be lucky or unlucky: lesson 4.2 showed accuracy moving by three points just because a different set of samples landed in the test set. Second, choosing settings by looking at the test set makes the test score optimistic. **Cross-validation** solves both, and it's how professionals compare models and tune hyperparameters.

## k-fold cross-validation

In **k-fold cross-validation**, you split the data into k equal parts (**folds**), commonly 5. Then:

1. Train on folds 2–5, test on fold 1.
2. Train on folds 1, 3, 4, 5, test on fold 2.
3. …and so on, until each fold has been the test fold once.

You get k scores; their **average** is a much more reliable estimate than a single split, and their **spread** tells you how stable the model is. Every example is used for testing exactly once and for training k − 1 times.

```python
from sklearn.datasets import load_wine
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_wine(return_X_y=True)
model = make_pipeline(StandardScaler(), KNeighborsClassifier())
scores = cross_val_score(model, X, y, cv=5)
print(scores.round(3))
print(round(scores.mean(), 3), round(scores.std(), 3))
```

```text
[0.944 0.944 0.972 1.    0.886]
0.949 0.038
```

The five fold scores range from 0.886 to 1.0. Any single split could have given you either number; the honest summary is "about 95%, give or take 4 points". For classifiers, `cross_val_score` uses **stratified** folds automatically, keeping class proportions in each fold.

Notice the model is a **pipeline**: the scaler is fitted inside each training fold only, so no information from the test fold leaks in. Doing the scaling before cross-validation would be data leakage (lesson 6.1).

## Hyperparameter search

Hyperparameters (k in k-NN, `max_depth` for trees, `alpha` for Ridge) are chosen, not learned. The standard way to choose them: try candidate values, score each with cross-validation **on the training data**, and keep the best. `GridSearchCV` automates this:

```python
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=0, stratify=y)
pipe = Pipeline([("scale", StandardScaler()), ("knn", KNeighborsClassifier())])
grid = GridSearchCV(pipe, {"knn__n_neighbors": [1, 3, 5, 9, 15, 25],
                           "knn__weights": ["uniform", "distance"]}, cv=5)
grid.fit(X_train, y_train)
print(grid.best_params_)
print(round(grid.best_score_, 3))
print(round(grid.score(X_test, y_test), 3))
```

```text
{'knn__n_neighbors': 3, 'knn__weights': 'uniform'}
0.974
0.951
```

- The grid has 6 × 2 = 12 combinations; each is scored with 5-fold CV, so 60 models are trained, all on the **training set only**.
- Parameter names for pipeline steps use the step name, two underscores, then the parameter: `knn__n_neighbors`.
- The best combination (k = 3, uniform weights) had a mean CV accuracy of 0.974. `GridSearchCV` then **refits** that combination on the whole training set.
- Only now do we touch the test set, **once**: 0.951. It's a bit lower than the CV score. That's normal: picking the best of 12 options gives the winner a slightly lucky CV score. The test score is the honest estimate to report.

When there are many hyperparameters, `RandomizedSearchCV` tries a random sample of combinations instead of all of them, which is often almost as good and much faster.

## The full workflow

1. **Split once** into training and test sets. Put the test set aside.
2. **On the training set,** use cross-validation to compare models and tune hyperparameters (pipelines keep preparation inside each fold).
3. **Refit** the chosen model on the whole training set (`GridSearchCV` does this for you).
4. **Evaluate once** on the test set, and report that score.
5. Optionally, before deploying, retrain the final model on **all** data, since more data usually helps; the test score from step 4 remains your estimate of its performance.

If you go back and change things after seeing the test score, it's no longer a clean estimate. Be honest about that in your report.

## Choosing k and other details

- **5 or 10 folds** are standard. More folds use more data for training each time but take longer.
- **Small datasets:** CV is especially valuable, because a single test set would be tiny.
- **Time series and grouped data:** use `TimeSeriesSplit` or `GroupKFold`, not random folds (lesson 2.2).
- **Scoring:** set `scoring="f1"`, `"recall"`, `"neg_root_mean_squared_error"` and so on to optimise the metric that matters, not just accuracy. (scikit-learn negates error metrics so that "higher is better" always holds.)

## Common mistakes

- **Tuning on the test set.** Use CV on the training data.
- **Preparing data before CV.** Put preparation in a pipeline so it's refitted inside each fold.
- **Reporting the best CV score as the final result.** It's slightly optimistic; report the test score.
- **Huge grids.** 5 values × 5 values × 5 values × 10 folds = 1,250 models. Start coarse, then refine.
- **Forgetting the metric.** The default (accuracy for classifiers, R² for regressors) may not be what you care about.

## Try it

1. You run 10-fold CV and get scores between 0.70 and 0.95. What does the wide spread tell you?
2. A grid search tries 4 values of `max_depth` and 3 values of `min_samples_leaf` with 5-fold CV. How many models does it train before the final refit?

Possible answers: 1. The model's performance depends a lot on which data it sees; with this little data or this much noise, any single score is unreliable. Report the mean with the spread, and consider simpler models or more data. 2. 4 × 3 × 5 = 60.

## Summary

- k-fold cross-validation trains and tests k times, each fold being the test set once; report the mean and spread.
- Use pipelines so preparation is fitted inside each fold.
- `GridSearchCV` tunes hyperparameters with CV on the training data and refits the best model.
- Workflow: split, tune with CV on training data, evaluate once on the test set, report that score.

## Key terms

- **Cross-validation:** Repeatedly training and testing on different parts of the data to estimate performance.
- **Fold:** One of the k parts in k-fold cross-validation.
- **Hyperparameter tuning:** Choosing hyperparameter values that give the best validation performance.
- **Grid search:** Trying every combination from a list of hyperparameter values.
- **Refit:** Training the chosen configuration again on the whole training set.
