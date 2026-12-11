---
title: Linear regression
module: 3
position: 1
minutes: 25
objectives:
  - Explain the linear regression model and what training finds
  - Fit a LinearRegression in scikit-learn and make predictions
  - Interpret the intercept and coefficients, including their units
  - Know the limits of linear models and of interpreting coefficients
skills: [ml-supervised-learning]
sources:
  - title: "scikit-learn: Linear models (ordinary least squares)"
    url: https://scikit-learn.org/stable/modules/linear_model.html
  - title: "scikit-learn: Toy datasets (diabetes)"
    url: https://scikit-learn.org/stable/datasets/toy_dataset.html
---

## Why this matters

Linear regression is the first model to try for almost any problem where you predict a number: prices, demand, delivery times, energy use. It's fast, needs little data, and, unlike most models, it tells you **how** each feature affects the prediction. Even when a more complex model wins, linear regression is the baseline everyone compares against.

## The model

Linear regression predicts the label as a weighted sum of the features plus a constant:

prediction = b + w₁·x₁ + w₂·x₂ + … + wₙ·xₙ

- **b** is the **intercept**: the prediction when every feature is 0.
- **w₁ … wₙ** are the **coefficients** (weights): how much the prediction changes when that feature goes up by 1 and the others stay the same.

**Training** finds the b and w values that make the predictions as close as possible to the training labels, specifically, that minimise the sum of the squared errors. This is the **least squares** method (covered in depth in the Linear Algebra for Computing course). With one feature it's the best straight line through the points; with two, the best flat plane; and so on.

## One feature

Monthly rent of flats against their size:

```python
import numpy as np
from sklearn.linear_model import LinearRegression

size = np.array([[30], [45], [50], [62], [75]])        # m2 (2D: one column)
rent = np.array([38, 50, 56, 63, 77])                   # thousand rubles
model = LinearRegression().fit(size, rent)
print(round(model.intercept_, 2), model.coef_.round(3))
print(model.predict([[55]]).round(1))
```

```text
12.31 [0.849]
[59.]
```

The fitted model is rent ≈ 12.31 + 0.849 × size. **Interpretation:** each extra square metre is associated with about 0.849 thousand rubles (849 rubles) more rent per month. A 55 m² flat is predicted at 59 thousand rubles. Note the features must be 2D (one column per feature), even when there's only one: hence `[[30], [45], ...]`.

Don't over-interpret the intercept: "a 0 m² flat costs 12,310 rubles" is meaningless, because no flat in the data is anywhere near 0 m². The intercept just positions the line.

## Several features

The diabetes dataset in scikit-learn records 10 measurements for 442 patients and a number measuring how their disease progressed one year later. Let's use two features, body mass index (BMI) and average blood pressure:

```python
from sklearn.datasets import load_diabetes
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

data = load_diabetes(as_frame=True)
X = data.data[["bmi", "bp"]]          # body mass index, blood pressure (both scaled)
y = data.target                       # disease progression one year later
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)

model = LinearRegression().fit(X_train, y_train)
print(round(model.intercept_, 1))
print({name: round(float(c), 1) for name, c in zip(X.columns, model.coef_)})
print(model.predict(X_test[:3]).round(1))
print(y_test[:3].to_numpy())
```

```text
152.4
{'bmi': 830.5, 'bp': 384.4}
[266.4 223.1 176.2]
[321. 215. 127.]
```

- Both coefficients are positive: higher BMI and higher blood pressure are associated with more disease progression.
- The coefficients look huge because scikit-learn's version of this dataset has **already scaled** each feature to small numbers around 0. So a coefficient means "change in prediction per unit of the scaled feature", which isn't a natural unit. Always know the units of your features before interpreting coefficients.
- The predictions for the first three test patients are in the right direction but far from exact (266 vs 321, 176 vs 127). Two features can't explain everything about a disease; the next lesson measures **how** good the predictions are.

## Comparing coefficients

Can you say BMI matters "twice as much" as blood pressure because 830 is about twice 384? Only if the features are on the **same scale**. Here they are (both scaled the same way), so the comparison is reasonable. In general, standardise features first (lesson 2.3) if you want to compare coefficient sizes, and remember:

- A coefficient describes an **association** in this data, holding the other features fixed. It doesn't prove that changing the feature would cause the change (a lower BMI might go with other habits that matter).
- When features are strongly related to each other (say, weight and BMI), coefficients can become unstable and hard to interpret, even if predictions stay good.

## When a straight line isn't enough

Linear regression assumes the effect of each feature is a straight-line relationship, and that effects add up. When the real relationship curves (prices that rise faster for very large flats, say), a linear model **underfits**. You can add transformed features, such as size², and still use linear regression (lesson 3.3), or switch to models that capture curves on their own, such as decision trees and random forests (lesson 4.3).

## Common mistakes

- **Passing a 1D array as features.** `fit` needs a 2D `X`: use `reshape(-1, 1)` or `[[...]]`.
- **Interpreting coefficients without knowing units or scales.**
- **Reading coefficients as causes.** They describe associations in the data.
- **Interpreting the intercept far outside the data.**
- **Judging the model by the coefficients alone.** Check its errors on test data (lesson 3.2).

## Try it

1. A model predicts a used car's price (thousand rubles) as 1200 − 45 × age (years) − 2.1 × mileage (thousand km). What does −45 mean? What price does it predict for a 4-year-old car with 60 thousand km?
2. Fit `LinearRegression` on all 10 diabetes features (`load_diabetes(return_X_y=True)`) with the same split. How many coefficients does it have?

Possible answers: 1. Each extra year of age is associated with 45 thousand rubles lower price, at the same mileage. Prediction: 1200 − 45×4 − 2.1×60 = 1200 − 180 − 126 = 894 thousand rubles. 2. Ten coefficients, one per feature, plus one intercept.

## Summary

- Linear regression predicts b + w₁x₁ + … + wₙxₙ; training finds the weights by least squares.
- `LinearRegression().fit(X, y)`; then `intercept_`, `coef_` and `predict`.
- A coefficient is the change in prediction per unit of its feature, others held fixed: an association, not proof of cause.
- Compare coefficient sizes only on the same scale; linear models underfit curved relationships.

## Key terms

- **Linear regression:** A model predicting a number as a weighted sum of features plus an intercept.
- **Coefficient (weight):** The multiplier of a feature in a linear model.
- **Intercept:** The constant term of a linear model.
- **Least squares:** Fitting by minimising the sum of squared errors.
- **Association:** A relationship observed in data, which may or may not be causal.
