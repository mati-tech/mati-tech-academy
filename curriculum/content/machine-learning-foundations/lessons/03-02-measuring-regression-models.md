---
title: Measuring regression models
module: 3
position: 2
minutes: 25
objectives:
  - Compute and interpret MAE, MSE, RMSE and R²
  - Compare a model with a baseline that predicts the mean
  - Choose a metric that matches what matters to users
  - Look at errors, not just a single number
skills: [ml-model-evaluation]
sources:
  - title: "scikit-learn: Metrics and scoring: regression metrics"
    url: https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics
  - title: "Google Machine Learning Crash Course"
    url: https://developers.google.com/machine-learning/crash-course
---

## Why this matters

"The model is good" means nothing without a number, and a number means nothing without context. Is an average error of 46 good? It depends on the scale of the label, on what a simple baseline achieves, and on what errors cost the people using the predictions. This lesson gives you the standard regression metrics and the habits to use them well.

## The standard metrics

For each test example, the **error** (residual) is actual − predicted. The metrics summarise these errors:

| Metric | Formula in words | Units | What it emphasises |
| --- | --- | --- | --- |
| **MAE**, mean absolute error | Average of the absolute errors | Same as the label | Typical size of an error; robust to a few big misses |
| **MSE**, mean squared error | Average of the squared errors | Label units squared | Big errors count much more |
| **RMSE**, root mean squared error | Square root of MSE | Same as the label | Like MAE but punishes big errors more |
| **R²**, coefficient of determination | 1 − (model's squared error ÷ squared error of always predicting the mean) | No units | Share of the label's variation the model explains |

R² is 1 for perfect predictions, 0 for a model no better than always predicting the average, and **negative** for a model worse than that. Lower is better for MAE, MSE and RMSE; higher is better for R².

## Comparing with a baseline

```python
import numpy as np
from sklearn.datasets import load_diabetes
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

X, y = load_diabetes(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)

for name, model in [("baseline (mean)", DummyRegressor()), ("linear, 10 features", LinearRegression())]:
    pred = model.fit(X_train, y_train).predict(X_test)
    mae = mean_absolute_error(y_test, pred)
    rmse = np.sqrt(mean_squared_error(y_test, pred))
    r2 = r2_score(y_test, pred)
    print(f"{name:20}  MAE {mae:5.1f}  RMSE {rmse:5.1f}  R2 {r2:6.3f}")
print(round(y_test.std(), 1))
```

```text
baseline (mean)       MAE  59.2  RMSE  71.7  R2 -0.001
linear, 10 features   MAE  46.2  RMSE  58.5  R2  0.332
71.6
```

- `DummyRegressor` always predicts the training mean. Its R² is about 0, as expected (slightly negative because the training mean isn't exactly the test mean).
- Linear regression with all 10 features cuts the typical error from 59 to 46 and explains about a third of the variation (R² = 0.33).
- For scale: the test labels have a standard deviation of 71.6, which is about the baseline's RMSE.

So is the model good? It's clearly **better than guessing**, but an average error of 46 on a scale where values range roughly from 25 to 350 is large. Whether that's useful depends on the decision it supports. Diseases depend on many things not in these 10 measurements, so a modest R² isn't surprising. In other fields (physics, say) an R² of 0.33 would be poor; in social science it can be respectable.

(`model.score(X, y)` for a regressor returns R².)

## Choosing a metric

Pick the metric that matches the **cost of errors** for your users:

- **MAE** when every unit of error costs about the same (estimating delivery minutes: 10 minutes late is about twice as bad as 5).
- **RMSE** when big errors are much worse than small ones (predicting electricity demand: a large miss can cause a blackout).
- **R²** to describe how much of the variation the model explains, especially when comparing models on the same data. It's harder for non-experts to understand.
- **Percentage errors** (such as mean absolute percentage error) when relative error matters (being 1,000 rubles off is huge for a coffee, tiny for a car). They break down when actual values are near zero.

Report results in the label's units where you can: "on average the prediction is off by 46 points" is clearer than "MSE = 3,424".

## Look at the errors

A single number hides a lot. Also check:

- **Residuals against predictions** (a scatter plot with matplotlib): a funnel shape or a curve means the model fits some ranges worse than others.
- **The biggest errors:** look at those examples. Are they data mistakes, rare cases, or a group the model handles badly?
- **Errors by group:** is the model much worse for some regions, customer types or patient groups? (Lesson 6.1.)

## Common mistakes

- **No baseline.** Always compare with predicting the mean (or the last known value, for time series).
- **Reporting training-set metrics.** Use test or cross-validated scores.
- **Comparing MSE across different datasets or label units.** It depends on the scale.
- **Choosing the metric after seeing the results.** Decide what matters before you compare models.

## Try it

Three test examples have actual values 10, 20, 30 and predictions 12, 18, 36.

1. Compute the MAE and the RMSE by hand.
2. Why is the RMSE larger than the MAE here?

Possible answers: 1. Errors are −2, 2, −6 (actual − predicted). MAE = (2 + 2 + 6)/3 ≈ 3.33. MSE = (4 + 4 + 36)/3 ≈ 14.67, so RMSE ≈ 3.83. 2. Squaring gives the big error of 6 much more weight than the two errors of 2.

## Summary

- MAE is the typical error size; RMSE punishes big errors; R² is the share of variation explained (0 = no better than the mean, negative = worse).
- Always compare with a baseline such as `DummyRegressor`.
- Choose the metric that matches the cost of errors, report it in real units, and look at residuals and the biggest errors.

## Key terms

- **MAE (mean absolute error):** The average absolute difference between actual and predicted values.
- **RMSE (root mean squared error):** The square root of the average squared error.
- **R² (coefficient of determination):** The share of the label's variation explained by the model.
- **Residual:** Actual value minus predicted value.
