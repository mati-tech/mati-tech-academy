---
title: Interpolation and curve fitting
module: 4
position: 1
minutes: 40
objectives:
  - Interpolate data with splines
  - Fit nonlinear models with uncertainties
  - Avoid overfitting and extrapolation errors
skills: [numerical-methods, reproducible-scientific-computing]
sources:
  - title: "SciPy: interpolation (scipy.interpolate)"
    url: https://docs.scipy.org/doc/scipy/tutorial/interpolate.html
  - title: "SciPy: scipy.optimize.curve_fit"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.curve_fit.html
  - title: "Wikipedia: Runge's phenomenon"
    url: https://en.wikipedia.org/wiki/Runge%27s_phenomenon
---

## Why this matters

Measurements come at discrete points: temperatures at certain depths, material properties at a few test conditions, readings at irregular times. **Interpolation** estimates values between them; **curve fitting** finds the parameters of a model that explains them, such as a decay rate, a growth constant or a material's stiffness, with uncertainties. Both are easy to do badly: wiggly polynomials, overfitted models, and confident extrapolation far beyond the data.

## Interpolation

Interpolation passes exactly through the data points. High-degree polynomials oscillate wildly between points (**Runge's phenomenon**); piecewise methods (splines) don't:

```python
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

f = lambda x: 1 / (1 + 25 * x**2)                 # Runge's function
xk = np.linspace(-1, 1, 15)                       # 15 sample points
xf = np.linspace(-1, 1, 2001)

poly = np.polynomial.Polynomial.fit(xk, f(xk), deg=14)
spline = CubicSpline(xk, f(xk))
pchip = PchipInterpolator(xk, f(xk))
for name, interp in [("degree-14 polynomial", poly), ("cubic spline", spline), ("PCHIP (shape-preserving)", pchip)]:
    print(f"{name:26} max error {np.max(np.abs(interp(xf) - f(xf))):.4f}")

# Shape preservation: data that must not overshoot (e.g. a concentration that can't go negative)
x = np.array([0, 1, 2, 3, 4, 5.0]); y = np.array([0, 0, 0, 1, 1, 1.0])
xs = np.linspace(0, 5, 501)
print(f"cubic spline range on step data: [{CubicSpline(x, y)(xs).min():.3f}, {CubicSpline(x, y)(xs).max():.3f}]")
print(f"PCHIP range on step data:        [{PchipInterpolator(x, y)(xs).min():.3f}, {PchipInterpolator(x, y)(xs).max():.3f}]")
```

```text
degree-14 polynomial       max error 7.1949
cubic spline               max error 0.0025
PCHIP (shape-preserving)   max error 0.0170
cubic spline range on step data: [-0.128, 1.128]
PCHIP range on step data:        [0.000, 1.000]
```

Use cubic splines for smooth data, PCHIP when you must not overshoot (monotone or non-negative quantities), linear interpolation (`np.interp`) when simplicity matters, and `RegularGridInterpolator` or `griddata` for multi-dimensional data.

## Fitting a model with curve_fit

Radioactive decay counts measured every 10 minutes, with a constant background. The model is N(t) = A·e^(−t/τ) + B, nonlinear in τ:

```python
import numpy as np
from scipy.optimize import curve_fit

rng = np.random.default_rng(5)
t = np.arange(0, 300, 10.0)                                   # minutes
A_true, tau_true, B_true = 1200.0, 65.0, 40.0
counts = rng.poisson(A_true * np.exp(-t / tau_true) + B_true)  # Poisson counting noise
sigma = np.sqrt(np.maximum(counts, 1))                         # standard deviation of a Poisson count

model = lambda t, A, tau, B: A * np.exp(-t / tau) + B
p, cov = curve_fit(model, t, counts, p0=[1000, 50, 10], sigma=sigma, absolute_sigma=True, bounds=([0, 1, 0], [1e5, 1e4, 1e4]))
err = np.sqrt(np.diag(cov))
for name, val, e, true in zip(["A", "tau", "B"], p, err, [A_true, tau_true, B_true]):
    print(f"{name:3} = {val:8.2f} ± {e:6.2f}   (true {true})")
half_life = p[1] * np.log(2)
print(f"half-life = {half_life:.1f} ± {err[1] * np.log(2):.1f} min")
resid = (counts - model(t, *p)) / sigma
print(f"chi² per degree of freedom: {np.sum(resid**2) / (len(t) - 3):.2f}  (≈1 means the model and errors are consistent)")
print("correlation between tau and B:", round(cov[1, 2] / (err[1] * err[2]), 2))
```

```text
A   =  1195.08 ±  19.84   (true 1200.0)
tau =    66.79 ±   1.64   (true 65.0)
B   =    34.60 ±   4.10   (true 40.0)
half-life = 46.3 ± 1.1 min
chi² per degree of freedom: 0.81  (≈1 means the model and errors are consistent)
correlation between tau and B: -0.8
```

Key points: give a **sensible starting guess** (`p0`) and **bounds**; pass measurement uncertainties (`sigma`, with `absolute_sigma=True` when they're real standard deviations); report parameters **with uncertainties**; check the **reduced chi-squared** and the residuals; look at **correlations** between parameters (here τ and the background trade off against each other).

## Overfitting and extrapolation

More parameters always fit the data better, but may describe noise rather than reality. Compare models on data they weren't fitted to:

```python
import numpy as np

rng = np.random.default_rng(8)
x = np.sort(rng.uniform(0, 10, 30)); y = 2 + 0.5 * x + rng.normal(0, 0.6, x.size)   # truly linear
train, test = np.arange(30) % 3 != 0, np.arange(30) % 3 == 0
for deg in [1, 3, 9]:
    fit = np.polynomial.Polynomial.fit(x[train], y[train], deg)
    rmse = lambda m: np.sqrt(np.mean((fit(x[m]) - y[m]) ** 2))
    print(f"degree {deg}: train RMSE {rmse(train):.3f}   test RMSE {rmse(test):.3f}   prediction at x=15: {fit(15):8.2f}  (truth 9.5)")
```

```text
degree 1: train RMSE 0.631   test RMSE 0.882   prediction at x=15:     9.96  (truth 9.5)
degree 3: train RMSE 0.621   test RMSE 0.947   prediction at x=15:    16.24  (truth 9.5)
degree 9: train RMSE 0.478   test RMSE 9.007   prediction at x=15: -32869.61  (truth 9.5)
```

The degree-9 polynomial fits the training points best and predicts nonsense outside the data. Prefer models with physical meaning, use cross-validation or held-out data to choose complexity, and never trust extrapolations of empirical fits far beyond the measured range.

## Common mistakes

- **High-degree polynomial interpolation.**
- **No starting guess or bounds** in nonlinear fits.
- **Reporting parameters without uncertainties.**
- **Ignoring residuals and chi-squared.**
- **Extrapolating** empirical fits.

## Try it

You measured a spring's extension under 8 loads and want its stiffness k from F = k·x. One point looks off. How do you fit and report k?

Possible answer: fit the linear model (through the origin if physics says so, or with an intercept to detect zero offsets) with `curve_fit` or `lstsq`, using measurement uncertainties as weights; report k ± its standard error; plot residuals: if one point is far off (several sigma), check the lab notes for a reason (a slipped measurement) before excluding it, report the fit with and without it, or use a robust fit (`least_squares` with `loss='soft_l1'`). Don't drop data just because it's inconvenient.

## Summary

- Interpolate with splines (cubic for smooth data, PCHIP to avoid overshoot), not high-degree polynomials.
- Fit nonlinear models with `curve_fit` using starting guesses, bounds and measurement uncertainties; report parameters with errors, check chi-squared, residuals and correlations.
- Choose model complexity on held-out data, prefer physically meaningful models, and don't extrapolate empirical fits.

## Key terms

- **Interpolation:** Estimating values between data points exactly matching the data.
- **Spline:** A piecewise polynomial with smooth joins.
- **Runge's phenomenon:** Oscillation of high-degree polynomial interpolation.
- **Covariance matrix:** Parameter uncertainties and correlations from a fit.
- **Reduced chi-squared:** Goodness of fit relative to measurement errors.
- **Overfitting:** A model capturing noise instead of the underlying relation.
