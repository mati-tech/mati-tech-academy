---
title: Multiple and logistic regression
module: 4
position: 3
minutes: 30
objectives:
  - Fit regressions with several predictors
  - Interpret coefficients while controlling for others
  - Model binary outcomes with logistic regression
skills: [regression-modelling]
sources:
  - title: "scikit-learn: linear models"
    url: https://scikit-learn.org/stable/modules/linear_model.html
  - title: "OpenIntro Statistics, chapter 9"
    url: https://www.openintro.org/book/os/
  - title: "statsmodels: regression with statistical output"
    url: https://www.statsmodels.org/stable/regression.html
---

## Why this matters

Real outcomes depend on many things at once. Flat prices depend on area **and** distance from the metro **and** the building's age. **Multiple regression** estimates each factor's association while holding the others constant, which is how analysts separate effects and adjust for confounders. **Logistic regression** does the same for yes/no outcomes such as churn or conversion.

## Multiple regression

y = b₀ + b₁x₁ + b₂x₂ + … + error

Each coefficient bⱼ is the average change in y for a one-unit change in xⱼ **holding the other predictors constant**. Categorical predictors enter as **dummy variables** (0/1 columns, one category as the baseline).

```python
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

rng = np.random.default_rng(11)
n = 300
area = rng.uniform(30, 120, n)
metro_km = rng.uniform(0.2, 5, n)
new_build = rng.integers(0, 2, n)
centre = (metro_km < 1.5).astype(int)
area = area + 15 * centre                                         # flats near the metro are also bigger here
price = 2 + 0.2 * area - 1.1 * metro_km + 1.8 * new_build + rng.normal(0, 2, n)

simple = LinearRegression().fit(metro_km.reshape(-1, 1), price)
X = np.column_stack([area, metro_km, new_build])
multi = LinearRegression().fit(X, price)
print(f"price on metro distance alone: {simple.coef_[0]:+.2f} million per km")
print("multiple regression:", ", ".join(f"{name} {c:+.2f}" for name, c in zip(["area (m²)", "metro (km)", "new build"], multi.coef_)),
      f"| R² {multi.score(X, price):.2f}")

# Logistic regression: does a customer churn?
months = rng.integers(1, 36, 1000)
tickets = rng.poisson(2, 1000)
logit = -0.5 - 0.08 * months + 0.45 * tickets
churn = rng.random(1000) < 1 / (1 + np.exp(-logit))
model = LogisticRegression().fit(np.column_stack([months, tickets]), churn)
b_months, b_tickets = model.coef_[0]
print(f"logistic: odds ratio per extra month {np.exp(b_months):.3f}, per extra ticket {np.exp(b_tickets):.2f}")
for m, t in [(3, 5), (24, 0)]:
    print(f"  P(churn | {m} months, {t} tickets) = {model.predict_proba([[m, t]])[0, 1]:.0%}")
```

```text
price on metro distance alone: -1.74 million per km
multiple regression: area (m²) +0.20, metro (km) -1.23, new build +1.96 | R² 0.89
logistic: odds ratio per extra month 0.910, per extra ticket 1.50
  P(churn | 3 months, 5 tickets) = 83%
  P(churn | 24 months, 0 tickets) = 8%
```

Metro distance alone shows an exaggerated effect because flats near the metro are also larger here; once area is in the model, the distance coefficient (−1.23) is much closer to the true value of −1.1 million per km. That's what "controlling for" means. Controlling only helps for confounders you **measure and include**, though; it can't fix unmeasured ones.

## Logistic regression

For a binary outcome, logistic regression models the **log-odds**: log(p / (1 − p)) = b₀ + b₁x₁ + …. Coefficients are easiest to read as **odds ratios**, e^b: here each extra support ticket multiplies the odds of churning by about 1.5, and each month as a customer multiplies them by about 0.91 (a 9% decrease per month). Predicted probabilities are often clearer for communication ("a three-month customer with five tickets has about an 83% chance of churning").

## Practical issues

- **Multicollinearity**: highly correlated predictors make individual coefficients unstable (check correlations or variance inflation factors).
- **Interactions**: the effect of one variable may depend on another (`area × centre`).
- **Overfitting**: too many predictors for the data fit noise; validate on held-out data for prediction.
- **Inference**: `scikit-learn` focuses on prediction; for standard errors, CIs and p-values use **statsmodels** (`smf.ols("price ~ area + metro_km + new_build", data).fit().summary()`) or R.
- **Bad controls**: don't adjust for variables caused by the treatment (mediators) if you want the total effect.

## Common mistakes

- **Reading coefficients as causal** in observational data.
- **Forgetting "holding others constant"** when interpreting.
- **Interpreting logistic coefficients as probability changes.**
- **Throwing in every variable** and overfitting.
- **Ignoring multicollinearity** and wildly changing coefficients.

## Try it

A logistic regression for loan default gives a coefficient of 0.69 for "missed a payment last year". Interpret it.

Possible answer: e^0.69 ≈ 2, so having missed a payment last year is associated with about double the odds of default, holding the other predictors in the model constant.

## Summary

- Multiple regression estimates each predictor's association with the others held constant, which adjusts for measured confounders.
- Logistic regression models binary outcomes; read coefficients as odds ratios and communicate predicted probabilities.
- Watch for multicollinearity, interactions, overfitting and bad controls; use statsmodels for inference.

## Key terms

- **Multiple regression:** Regression with several predictors.
- **Dummy variable:** A 0/1 column for a category.
- **Controlling for:** Holding other variables constant in a model.
- **Logistic regression:** Regression for binary outcomes.
- **Odds ratio:** The factor by which odds change per unit of a predictor.
- **Multicollinearity:** Strong correlation between predictors.
