---
title: Compare and tune models fairly
kind: homework
submit: text
points: 20
minutes: 60
---

## Task

Use the wine dataset (`load_wine(return_X_y=True)`).

1. Split once into training and test sets (25% test, `random_state=3`, `stratify=y`). Don't touch the test set until step 5.
2. With 5-fold `cross_val_score` on the **training set**, compare these four models and report the mean and standard deviation of accuracy for each:
   - `DummyClassifier(strategy="most_frequent")`
   - `StandardScaler → LogisticRegression(max_iter=1000)`
   - `StandardScaler → KNeighborsClassifier()`
   - `RandomForestClassifier(random_state=0)`
3. Pick the two best models and tune each with `GridSearchCV` (5-fold, on the training set):
   - for k-NN: `n_neighbors` in [1, 3, 5, 7, 11, 15, 21] and `weights` in ["uniform", "distance"];
   - for the random forest: `n_estimators` in [100, 300] and `max_depth` in [None, 3, 5];
   - for logistic regression: `C` in [0.01, 0.1, 1, 10, 100].
   Report each search's `best_params_` and `best_score_`.
4. Choose one final model, based **only** on cross-validation results. Explain your choice, including any trade-off you considered (accuracy, stability across folds, explainability, speed).
5. Evaluate your final model **once** on the test set and report its accuracy and confusion matrix.
6. Compare the test score with the best CV score and explain any difference in 2–3 sentences.

## What to hand in

Your code, a results table for steps 2 and 3, and your answers to steps 4–6, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct single split, with the test set untouched until step 5 | 3 |
| Four models compared with cross-validation (mean and spread), preparation inside pipelines | 5 |
| Two grid searches with correct parameter names and reported results | 5 |
| A final choice justified by CV results and trade-offs | 3 |
| One test evaluation, with a sensible comparison to the CV score | 4 |
