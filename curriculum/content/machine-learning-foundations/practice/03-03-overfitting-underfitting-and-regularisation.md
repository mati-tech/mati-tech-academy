---
title: Predict, measure and control complexity
kind: homework
submit: text
points: 20
minutes: 60
---

## Task

Use scikit-learn's diabetes dataset (`load_diabetes(return_X_y=True)`), split 80/20 with `random_state=1`.

1. **Baseline:** fit a `DummyRegressor` and report MAE, RMSE and R² on the test set.
2. **Linear regression:** fit `LinearRegression` on all 10 features and report the same three metrics.
3. **Polynomial features:** build pipelines `PolynomialFeatures(degree) → StandardScaler → LinearRegression` for degree 1, 2 and 3. For each, report **training** and **test** R². Which degree overfits? How can you tell?
4. **Regularisation:** for degree 3, replace `LinearRegression` with `Ridge(alpha=a)` for a = 0.1, 1, 10, 100 and 1000. Report training and test R² for each, and describe the pattern as alpha grows.
5. Choose your final model and justify it in 3–4 sentences. **Warning:** you've now used the test set to make a choice. Explain why your chosen model's test score is probably a little optimistic, and how lesson 5.1 (cross-validation) would avoid this.

## What to hand in

Your code, a small table of results for steps 3 and 4, and your answers, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Baseline and linear regression metrics correct | 4 |
| Polynomial degrees compared with training and test R², overfitting identified with evidence | 5 |
| Ridge experiment with the pattern as alpha grows correctly described | 5 |
| A justified final choice | 3 |
| Clear explanation of why choosing on the test set makes its score optimistic | 3 |
