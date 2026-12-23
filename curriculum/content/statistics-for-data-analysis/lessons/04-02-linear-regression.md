---
title: Linear regression
module: 4
position: 2
minutes: 30
objectives:
  - Fit and interpret a simple linear regression
  - Check residuals and assumptions
  - Make predictions with uncertainty
skills: [regression-modelling]
sources:
  - title: "SciPy: linregress"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.linregress.html
  - title: "OpenIntro Statistics, chapter 8"
    url: https://www.openintro.org/book/os/
---

## Why this matters

Correlation says two variables move together; **regression** says by how much. "Each extra square metre adds about 210 000 roubles to the price" or "each minute of delay lowers the rating by 0.03 stars" are regression results, used for explanation, forecasting and decision-making.

## The model

Simple linear regression fits a straight line:

y = b₀ + b₁·x + error

- **b₁ (slope)**: the average change in y for a one-unit increase in x.
- **b₀ (intercept)**: the predicted y when x = 0 (often not meaningful on its own).
- **Least squares** chooses the line minimising the sum of squared **residuals** (actual − predicted).
- **R²**: the share of the variance in y explained by the line.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(6)
area = rng.uniform(30, 120, 80)                                   # m²
price = 1.5 + 0.21 * area + rng.normal(0, 2.0, 80)                # million roubles
fit = stats.linregress(area, price)
t_crit = stats.t.ppf(0.975, df=len(area) - 2)
print(f"price = {fit.intercept:.2f} + {fit.slope:.3f} × area   (R² = {fit.rvalue**2:.2f})")
print(f"slope 95% CI: {fit.slope - t_crit * fit.stderr:.3f} to {fit.slope + t_crit * fit.stderr:.3f} million per m², p = {fit.pvalue:.1e}")

pred = fit.intercept + fit.slope * area
resid = price - pred
s = np.sqrt((resid**2).sum() / (len(area) - 2))                    # residual standard error
print(f"residual SE: {s:.2f} million (typical prediction error)")

x0 = 75
se_mean = s * np.sqrt(1 / len(area) + (x0 - area.mean())**2 / ((area - area.mean())**2).sum())
se_pred = np.sqrt(s**2 + se_mean**2)
y0 = fit.intercept + fit.slope * x0
print(f"for a 75 m² flat: average price {y0:.1f} [{y0 - t_crit * se_mean:.1f}, {y0 + t_crit * se_mean:.1f}], "
      f"a single flat {y0:.1f} [{y0 - t_crit * se_pred:.1f}, {y0 + t_crit * se_pred:.1f}]")
```

```text
price = 1.37 + 0.210 × area   (R² = 0.87)
slope 95% CI: 0.192 to 0.228 million per m², p = 1.6e-36
residual SE: 2.12 million (typical prediction error)
for a 75 m² flat: average price 17.1 [16.7, 17.6], a single flat 17.1 [12.9, 21.4]
```

Interpretation: each extra square metre is associated with about 0.21 million roubles more on average. Note the two intervals: the **confidence interval** for the **average** price of 75 m² flats is narrow; the **prediction interval** for **one** flat is much wider, because individual flats vary.

## Assumptions and residual checks

Linear regression assumes:

1. **Linearity**: the relationship is roughly a straight line.
2. **Independence** of observations.
3. **Constant variance** of residuals (homoscedasticity).
4. **Roughly normal residuals** (matters mostly for small samples and prediction intervals).

Check with a **residual plot** (residuals against fitted values): you want a shapeless cloud. A curve suggests non-linearity (add x², transform variables, or use another model); a funnel suggests non-constant variance (log-transform y, or use robust standard errors). Also look for **influential points** that change the line a lot.

## Transformations

Prices, incomes and other skewed positive variables often relate more linearly after a **log** transformation. In log(y) = b₀ + b₁·x, a one-unit increase in x multiplies y by e^b₁, roughly a 100·b₁% change for small b₁.

## Extrapolation

The fitted line is only supported within the range of the data. Predicting the price of a 400 m² flat from data on 30–120 m² flats is **extrapolation** and can be badly wrong.

## Common mistakes

- **Causal reading** of observational regression ("adding a square metre raises the price").
- **No residual checks.**
- **Extrapolating** far beyond the data.
- **Confusing confidence and prediction intervals.**
- **Over-valuing R²**: a low R² can still give a useful, precise slope; a high R² can come from a wrong model.

## Try it

A regression of weekly sales on advertising spend gives sales = 120 + 3.4 × spend (spend in thousands of roubles, sales in thousands), R² = 0.45. Interpret the slope and R², and name one reason not to read it causally.

Possible answer: each extra 1 000 roubles of advertising is associated with about 3 400 roubles more weekly sales on average; advertising explains 45% of the variance in weekly sales. It may not be causal: the company may advertise more in weeks it already expects high sales (holidays), a confounder.

## Summary

- Linear regression fits y = b₀ + b₁x by least squares; the slope is the average change in y per unit of x, R² the share of variance explained.
- Report the slope with a CI; distinguish CIs for the mean from wider prediction intervals for individuals.
- Check linearity, independence and constant variance with residual plots, transform when needed, and don't extrapolate or read causally without a design.

## Key terms

- **Regression line:** The fitted line predicting y from x.
- **Slope:** Change in predicted y per unit increase in x.
- **Residual:** Actual minus predicted value.
- **R²:** Share of variance explained by the model.
- **Prediction interval:** Range for a single new observation.
- **Extrapolation:** Predicting outside the range of the data.
