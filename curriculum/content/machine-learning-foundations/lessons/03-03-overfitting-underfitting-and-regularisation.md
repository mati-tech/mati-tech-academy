---
title: Overfitting, underfitting and regularisation
module: 3
position: 3
minutes: 30
objectives:
  - Explain model complexity and the trade-off between underfitting and overfitting
  - Show both problems with polynomial regression
  - Use Ridge regularisation to control complexity
  - Name practical ways to fight overfitting
skills: [ml-model-evaluation, ml-supervised-learning]
sources:
  - title: "scikit-learn: Underfitting vs. overfitting (example)"
    url: https://scikit-learn.org/stable/auto_examples/model_selection/plot_underfitting_overfitting.html
  - title: "scikit-learn: Linear models: ridge regression"
    url: https://scikit-learn.org/stable/modules/linear_model.html#ridge-regression-and-classification
  - title: "Google Machine Learning Crash Course"
    url: https://developers.google.com/machine-learning/crash-course
---

## Why this matters

Every model has a **complexity**: how flexible it is, how many different shapes it can bend into. Too little, and it misses the real pattern (**underfitting**). Too much, and it chases the random noise in the training data (**overfitting**). Finding the right level is one of the central skills in machine learning, and this lesson shows the problem clearly with a small experiment.

## The experiment

We'll make data from a curved pattern (a sine wave) plus random noise: only 15 training points, and 200 fresh points to test on. Then we fit **polynomial regression** of three degrees: degree 1 is a straight line; higher degrees can bend more. `PolynomialFeatures(d)` adds x², x³ … xᵈ as extra features, and a normal linear regression fits them.

```python
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

rng = np.random.default_rng(0)
x = np.sort(rng.uniform(0, 3, 15)).reshape(-1, 1)
y = np.sin(2 * x).ravel() + rng.normal(0, 0.2, 15)
x_new = np.sort(rng.uniform(0, 3, 200)).reshape(-1, 1)
y_new = np.sin(2 * x_new).ravel() + rng.normal(0, 0.2, 200)

for degree in (1, 4, 15):
    model = make_pipeline(PolynomialFeatures(degree), StandardScaler(), LinearRegression())
    model.fit(x, y)
    train = mean_squared_error(y, model.predict(x))
    test = mean_squared_error(y_new, model.predict(x_new))
    print(f"degree {degree:2}: train MSE {train:.3f}  test MSE {test:.3f}")

ridge = make_pipeline(PolynomialFeatures(15), StandardScaler(), Ridge(alpha=1.0)).fit(x, y)
print(f"degree 15 + ridge: train MSE {mean_squared_error(y, ridge.predict(x)):.3f}"
      f"  test MSE {mean_squared_error(y_new, ridge.predict(x_new)):.3f}")
```

```text
degree  1: train MSE 0.167  test MSE 0.333
degree  4: train MSE 0.011  test MSE 0.061
degree 15: train MSE 0.007  test MSE 0.917
degree 15 + ridge: train MSE 0.091  test MSE 0.200
```

(`make_pipeline` builds a pipeline without naming each step.)

Read the table:

- **Degree 1 (a straight line): underfitting.** It can't follow the wave, so it's bad on both training (0.167) and new data (0.333).
- **Degree 4: a good fit.** Low error on training data **and** on new data.
- **Degree 15: overfitting.** It's the best on the training data (0.007), because with so much flexibility it can wiggle through almost every one of the 15 points. But between and beyond those points it swings wildly, so on new data it's by far the **worst** (0.917).

The training error keeps falling as complexity grows. The test error falls, then rises. That U-shape is the **bias–variance trade-off**: simple models are consistently wrong in the same way (high **bias**); very flexible models change a lot depending on exactly which noisy points they saw (high **variance**). The best model sits in between, and you can only find it by checking data the model didn't train on.

## Regularisation

Choosing a simpler model is one way to control complexity. **Regularisation** is another: keep the flexible model, but **penalise large coefficients** during training, so the model prefers smoother solutions.

- **Ridge regression** adds a penalty proportional to the sum of the squared coefficients. Its strength is set by the hyperparameter `alpha`: 0 means no penalty (plain linear regression); larger values mean smoother models.
- **Lasso** penalises the sum of the absolute coefficients, and tends to set some coefficients exactly to zero, which also selects features.

In the experiment, the degree-15 model with `Ridge(alpha=1.0)` has a higher training error (0.091) but a much lower test error than the unregularised degree-15 model (0.200 instead of 0.917). The penalty stopped it from chasing the noise. It's still worse than degree 4 here; a different `alpha` would do better. Choosing `alpha` is a job for cross-validation (lesson 5.1).

Regularisation is everywhere: logistic regression in scikit-learn is regularised by default (its `C` setting controls the strength, where **smaller** C means **stronger** regularisation), and neural networks use similar techniques.

Scale features before regularising (as the pipeline does): the penalty treats all coefficients the same, so features on bigger scales would be penalised unfairly.

## Ways to fight overfitting

| Technique | Why it helps |
| --- | --- |
| More training data | Harder to memorise; noise averages out |
| A simpler model (lower degree, shallower tree, larger k in k-NN) | Less flexibility to chase noise |
| Regularisation (Ridge, Lasso, C in logistic regression) | Penalises extreme coefficients |
| Fewer, better features | Removes noise sources |
| Ensembles such as random forests (lesson 4.3) | Averaging many models reduces variance |
| Cross-validation to choose settings (lesson 5.1) | Picks complexity based on unseen data |

And to fight underfitting: a more flexible model, better features (such as x² for curved effects), or less regularisation.

## Common mistakes

- **Choosing the model with the best training score.** That rewards overfitting.
- **Assuming more complex is better.** It depends on the amount and noise of the data.
- **Regularising unscaled features.**
- **Mixing up Ridge's `alpha` and logistic regression's `C`.** Larger alpha = stronger penalty; larger C = weaker penalty.

## Try it

1. A k-NN classifier with k = 1 scores 1.0 on training data and 0.80 on test data; with k = 15 it scores 0.90 and 0.88. Which would you choose, and why?
2. Your Ridge model underfits. Should you increase or decrease `alpha`?

Possible answers: 1. k = 15: its test score is higher, and its training and test scores are close; k = 1 memorises the training data (each point is its own nearest neighbour). 2. Decrease it, to weaken the penalty and let the model be more flexible.

## Summary

- Underfitting: too simple, bad on training and test data. Overfitting: too flexible, great on training data and poor on new data.
- Training error falls as complexity grows; test error falls then rises. Choose complexity using data the model didn't train on.
- Regularisation (Ridge, Lasso) penalises large coefficients; `alpha` (or `C`, inversely) sets the strength. Scale features first.

## Key terms

- **Model complexity:** How flexible a model is in fitting different patterns.
- **Bias–variance trade-off:** The balance between consistent errors from too simple a model and unstable errors from too flexible a model.
- **Polynomial features:** Powers of a feature (x², x³, …) added so a linear model can fit curves.
- **Regularisation:** Penalising model complexity during training.
- **Ridge regression:** Linear regression with a penalty on the squared coefficients.
- **Lasso:** Linear regression with a penalty on the absolute coefficients, which can set some to zero.
