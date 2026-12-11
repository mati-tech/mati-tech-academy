---
title: Covariance and correlation
module: 4
position: 3
minutes: 25
objectives:
  - Compute covariance and Pearson correlation
  - Interpret correlation values and their limits
  - Read a correlation matrix of features
  - Explain why correlation does not imply causation
skills: [probability-for-ml]
sources:
  - title: "OpenStax: Introductory Statistics, 12.3 The regression equation and correlation"
    url: https://openstax.org/books/introductory-statistics-2e/pages/12-3-the-regression-equation
  - title: "NumPy: corrcoef"
    url: https://numpy.org/doc/stable/reference/generated/numpy.corrcoef.html
---

## Why this matters

Before modelling, you ask: which features move together with the target? Which features are near-duplicates of each other? Covariance and correlation measure how two variables vary together. They guide feature selection, reveal redundant features, and underlie PCA. They also tempt people into one of the most famous errors in data analysis: mistaking correlation for causation.

## Covariance

**Covariance** measures whether two variables move together:

Cov(X, Y) = E[(X − E[X])·(Y − E[Y])]

- Positive: above-average X tends to come with above-average Y.
- Negative: above-average X comes with below-average Y.
- Near 0: no **linear** relationship.

Its size depends on the units (centimetres vs metres change it by 100×), so it's hard to interpret alone. It also completes the variance rule from lesson 3.3: Var(X + Y) = Var(X) + Var(Y) + 2·Cov(X, Y).

## Correlation

The **Pearson correlation** divides by the standard deviations, giving a unit-free number between −1 and 1:

r = Cov(X, Y) / (σ_X · σ_Y)

```python
import numpy as np

rng = np.random.default_rng(11)
hours = rng.uniform(0, 10, 200)                    # study hours
score = 50 + 4 * hours + rng.normal(0, 6, 200)     # exam score: depends on hours plus noise
noise = rng.normal(0, 1, 200)                      # unrelated variable

print("cov(hours, score):", round(np.cov(hours, score)[0, 1], 2))
print("r(hours, score):  ", round(np.corrcoef(hours, score)[0, 1], 3))
print("r(hours, noise):  ", round(np.corrcoef(hours, noise)[0, 1], 3))
```

Output:

```text
cov(hours, score): 33.12
r(hours, score):   0.88
r(hours, noise):   -0.025
```

Rough guide: |r| above 0.7 is strong, 0.3–0.7 moderate, below 0.3 weak. Small samples produce sizeable correlations by chance, so an r of 0.1 among 200 random points means nothing.

## Correlation only sees straight lines

```python
import numpy as np

x = np.linspace(-3, 3, 101)
y = x ** 2                        # perfectly determined by x, but not linearly
print("r:", round(np.corrcoef(x, y)[0, 1], 3) + 0)   # "+ 0" turns -0.0 into 0.0
```

Output:

```text
r: 0.0
```

y depends completely on x, yet r is 0, because the relationship is a U-shape, not a line. **Always plot** the data. Outliers can also create or destroy correlations on their own.

## Correlation matrices

With pandas, `df.corr()` gives the correlation of every pair of numeric columns. Use it to:

- find features related to the target (a starting point, not a final selection);
- spot **multicollinearity**: features highly correlated with each other (say r > 0.9), which make linear-model coefficients unstable and hard to interpret.

## Correlation is not causation

Ice-cream sales and drowning incidents are correlated: both rise in hot weather. Ice cream doesn't cause drowning; a **confounder** (temperature) drives both. Other explanations for correlation: reverse causation (Y causes X), coincidence, and selection effects. To claim causation you need controlled experiments (A/B tests) or careful causal methods. Predictive models can use correlations without being causal, but decisions ("if we change X, Y will change") need causal evidence.

## Common mistakes

- **Reading r = 0 as "no relationship".** It means no **linear** relationship.
- **Comparing covariances across different units.**
- **Inferring causation** from observational correlations.
- **Ignoring outliers** that drive the whole correlation.

## Try it

1. For X with variance 4, Y with variance 9 and correlation 0.5, compute Cov(X, Y) and Var(X + Y).
2. Give a plausible confounder for: "Cities with more police officers have more crime."

Possible answers: 1. Cov = 0.5·2·3 = 3; Var(X + Y) = 4 + 9 + 2·3 = 19. 2. City size: bigger cities have both more police and more crime (reverse causation is also possible: more crime leads to hiring more police).

## Summary

- Covariance measures joint variation but depends on units.
- Correlation r = Cov/(σ_X σ_Y) lies between −1 and 1 and measures linear association.
- r misses non-linear relationships and is sensitive to outliers: plot your data.
- Correlation matrices help explore features and multicollinearity; causation needs more than correlation.

## Key terms

- **Covariance:** The expected product of deviations from the means.
- **Pearson correlation:** Standardised covariance between −1 and 1.
- **Multicollinearity:** Strong correlation between features.
- **Confounder:** A variable that influences both variables in a correlation.
- **Causation:** A relationship in which changing one variable changes another.
