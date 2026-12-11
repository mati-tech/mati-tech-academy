---
title: Projections and least squares
module: 5
position: 2
minutes: 30
objectives:
  - Project one vector onto another and explain the right-angle property
  - Explain least squares as projecting data onto the model's possibilities
  - Fit a line to data with lstsq and with the normal equations
  - Read residuals to judge a fit
skills: [matrix-decompositions, linear-systems]
sources:
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra, chapters 12–13 (Least squares, data fitting)"
    url: https://web.stanford.edu/~boyd/vmls/
  - title: "NumPy documentation: numpy.linalg.lstsq"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.lstsq.html
---

## Why this matters

Fitting a line or curve to measurements is one of the most common tasks in science, engineering, economics and machine learning. Linear regression, the first model in every machine learning course, is exactly the least squares problem you met in lesson 3.2. This lesson explains **why** least squares works, using a simple geometric idea: the projection, the "shadow" of one vector on another.

## Projecting onto a line

The **projection** of b onto a is the point on the line through a that is **closest** to b, like the shadow b casts on that line when light shines straight down onto it. The formula:

proj = (b · a) / (a · a) × a

```python
import numpy as np

a = np.array([3, 1])
b = np.array([2, 3])
proj = (b @ a) / (a @ a) * a
print(proj)
print(round((b - proj) @ a, 10))
```

```text
[2.7 0.9]
-0.0
```

The key property is in the second line: the **error** b − proj is **perpendicular** to a (their dot product is 0; `-0.0` is just how floating point writes zero with a sign). The closest point is always where the error meets the line at a right angle. That's the whole idea of least squares.

## Least squares, geometrically

When Ax = b has no exact solution (more equations than unknowns), the vectors you **can** make, Ax for all possible x, form a flat space (the span of A's columns, lesson 4.3). The data b lies outside it. Least squares finds the x whose Ax is the **projection** of b onto that space: the closest point, with the error b − Ax perpendicular to every column of A.

"Perpendicular to every column" written as an equation is Aᵀ(b − Ax) = 0, which rearranges to the **normal equations**:

AᵀA x = Aᵀb

That's a square system you can solve. In practice, `np.linalg.lstsq` uses a more accurate method (based on the SVD, lesson 5.3), but the normal equations show what's going on.

## Fitting a line to data

A small rental dataset: flat size in square metres and monthly rent in thousands of rubles.

| Size (m²) | 30 | 45 | 50 | 62 | 75 |
| --- | --- | --- | --- | --- | --- |
| Rent (thousand ₽) | 38 | 50 | 56 | 63 | 77 |

The model: rent ≈ c + m × size. Each flat gives one equation; the unknowns are c (the **intercept**) and m (the **slope**). In matrix form, A has a column of 1s (multiplying c) and a column of sizes (multiplying m):

```python
import numpy as np

# Flat size (m2) and monthly rent (thousand rubles)
size = np.array([30, 45, 50, 62, 75])
rent = np.array([38, 50, 56, 63, 77])

X = np.column_stack([np.ones_like(size), size])   # columns: 1, size
coef, *_ = np.linalg.lstsq(X, rent)
intercept, slope = coef
print(round(intercept, 2), round(slope, 3))
print(round(intercept + slope * 55, 1))            # predicted rent for 55 m2

normal = np.linalg.solve(X.T @ X, X.T @ rent)       # the normal equations
print(np.allclose(normal, coef))

residuals = rent - X @ coef
print(np.round(residuals, 2))
```

```text
12.31 0.849
59.0
True
[ 0.22 -0.52  1.24 -1.95  1.01]
```

- The best line is rent ≈ 12.31 + 0.849 × size: each extra square metre adds about 849 rubles a month.
- A 55 m² flat is predicted at about 59 thousand rubles.
- Solving the normal equations gives the same coefficients.
- The **residuals** are the errors for each flat: actual minus predicted. The 62 m² flat rents for about 1.95 thousand less than the line predicts. Small, mixed-sign residuals with no pattern suggest the straight line is a reasonable model. A clear pattern (all positive in the middle, negative at the ends, say) suggests the true relationship is curved.

`coef, *_ = ...` keeps the first value `lstsq` returns and ignores the other three.

## More than one input

Nothing changes when there are more inputs: add more columns. To predict rent from size **and** distance to the metro, use columns `[1, size, distance]` and solve for three coefficients. That's **multiple linear regression**, and it's how many real models are built, from house prices to energy demand. You'll fit such models with scikit-learn in the Machine Learning Foundations course; underneath, it's this calculation.

## Common mistakes

- **Forgetting the column of 1s.** Without it, the line is forced through the origin (zero rent for zero size).
- **Using the normal equations on large or awkward problems.** Forming AᵀA can lose accuracy (lesson 6.2); prefer `lstsq`.
- **Trusting a fit without looking at residuals.** Patterns in residuals mean the model is missing something.
- **Predicting far outside the data.** A line fitted to 30–75 m² flats says little about a 300 m² penthouse.

## Try it

1. Project b = `[4, 2]` onto a = `[1, 0]`. What do you get, and why does it make sense?
2. Fit a line to the points (1, 2), (2, 3), (3, 5), (4, 6) with `lstsq`. What are the intercept and slope?

Possible answers: 1. (b · a)/(a · a) × a = 4/1 × `[1, 0]` = `[4, 0]`: projecting onto the x-axis keeps the x part and drops the y part. 2. With X = [[1, 1], [1, 2], [1, 3], [1, 4]] and y = [2, 3, 5, 6], the fit is intercept 0.5 and slope 1.4.

## Summary

- The projection of b onto a, (b · a)/(a · a) × a, is the closest point on a's line; the error is perpendicular to a.
- Least squares projects the data onto the span of A's columns; the error is perpendicular to every column, giving AᵀAx = Aᵀb.
- Fit lines (and multi-input linear models) with `np.linalg.lstsq`, using a column of 1s for the intercept.
- Check residuals for patterns, and don't predict far outside your data.

## Key terms

- **Projection:** The closest point to a vector within a line or subspace.
- **Normal equations:** AᵀAx = Aᵀb, whose solution is the least squares fit.
- **Intercept and slope:** The constant term and the rate of change in a straight-line model.
- **Residual:** Actual value minus predicted value.
- **Linear regression:** Fitting a linear model to data by least squares.
