---
title: Fit, check and predict
kind: homework
submit: text
points: 20
minutes: 60
---

## Task

A delivery company records, for ten trips, the distance (km), the number of stops, and the delivery time (minutes):

| Trip | Distance | Stops | Time |
| --- | --- | --- | --- |
| 1 | 5 | 2 | 25 |
| 2 | 12 | 3 | 46 |
| 3 | 8 | 5 | 43 |
| 4 | 20 | 4 | 65 |
| 5 | 3 | 1 | 15 |
| 6 | 15 | 6 | 64 |
| 7 | 10 | 2 | 38 |
| 8 | 7 | 4 | 36 |
| 9 | 18 | 3 | 57 |
| 10 | 25 | 5 | 80 |

1. **Simple model:** fit time ≈ c + m × distance with `np.linalg.lstsq`. Report c and m, and say in words what m means.
2. **Two inputs:** fit time ≈ c + a × distance + b × stops. Report the three coefficients and what each means.
3. For both models, compute the residuals and the **root mean squared error**: `np.sqrt(np.mean(residuals**2))`. Which model fits better, and by how much?
4. Solve model 2 again with the **normal equations** (`np.linalg.solve(X.T @ X, X.T @ y)`) and check with `np.allclose` that you get the same coefficients.
5. Predict the time for a 14 km trip with 3 stops using model 2.
6. In two or three sentences: what else might affect delivery time that this model ignores, and why should you be careful predicting a 100 km trip?

## What to hand in

Your code, outputs and short answers, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct design matrices (with a column of 1s) and fitted coefficients for both models | 6 |
| Coefficients interpreted in plain words, with units | 4 |
| Residuals and RMSE computed and the models compared | 4 |
| Normal equations agree with `lstsq` | 3 |
| Sensible prediction and a thoughtful note on limitations and extrapolation | 3 |
