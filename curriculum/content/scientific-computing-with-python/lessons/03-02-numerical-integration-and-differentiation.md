---
title: Numerical integration and differentiation
module: 3
position: 2
minutes: 40
objectives:
  - Integrate functions and sampled data
  - Differentiate numerically and control step-size error
  - Estimate integration error
skills: [numerical-methods]
sources:
  - title: "SciPy: integration (scipy.integrate)"
    url: https://docs.scipy.org/doc/scipy/reference/integrate.html
  - title: "Wikipedia: Numerical differentiation"
    url: https://en.wikipedia.org/wiki/Numerical_differentiation
  - title: "Press et al.: Numerical Recipes (integration of functions)"
    url: https://numerical.recipes/
---

## Why this matters

Integrals give totals: the energy delivered by a power curve, the distance travelled from a velocity log, the probability under a distribution, the work done by a varying force. Derivatives give rates: velocity from positions, heat flux from temperatures, sensitivity of a model to its parameters. Often you only have a formula you can't integrate analytically, or just sampled data. Numerical methods handle both, as long as you understand their errors.

## Integrating functions

`scipy.integrate.quad` uses adaptive Gauss–Kronrod quadrature and returns an **error estimate**:

```python
import numpy as np
from scipy.integrate import quad

# Total energy from a power curve P(t) = 5 sin²(πt/12) kW over a 12-hour day (exact: 30 kWh)
E, err = quad(lambda t: 5 * np.sin(np.pi * t / 12) ** 2, 0, 12)
print(f"energy {E:.10f} kWh, estimated error {err:.1e}")

# Infinite ranges and singularities
g, err = quad(lambda x: np.exp(-x**2), -np.inf, np.inf)
print(f"Gaussian integral {g:.12f} vs sqrt(pi) {np.sqrt(np.pi):.12f}")
s, err = quad(lambda x: 1 / np.sqrt(x), 0, 1)
print(f"∫ 1/√x from 0 to 1 = {s:.10f} (integrable singularity at 0), error estimate {err:.1e}")

# An oscillatory integrand: give the solver more room, or use a weight
val, err = quad(lambda x: np.cos(200 * x) * np.exp(-x), 0, 10, limit=200)
exact = (1 + np.exp(-10) * (200 * np.sin(2000) - np.cos(2000))) / (1 + 200**2)
print(f"oscillatory: {val:.10f} vs exact {exact:.10f}")
```

```text
energy 30.0000000000 kWh, estimated error 3.3e-13
Gaussian integral 1.772453850906 vs sqrt(pi) 1.772453850906
∫ 1/√x from 0 to 1 = 2.0000000000 (integrable singularity at 0), error estimate 5.8e-15
oscillatory: 0.0000252109 vs exact 0.0000252109
```

For multiple dimensions use `dblquad`/`tplquad`/`nquad` (or Monte Carlo, lesson 2.3, when dimensions are many).

## Integrating sampled data

With measurements at discrete times, use the **trapezoidal** or **Simpson's** rule. A car accelerating from rest, its speed logged every 2 seconds:

```python
import numpy as np
from scipy.integrate import trapezoid, simpson, cumulative_trapezoid

speed = lambda t: 15 * (1 - np.exp(-t / 6))          # m/s, approaching 15 m/s (pretend these were measured)
exact = 15 * (24 - 6 * (1 - np.exp(-24 / 6)))         # distance in the first 24 s
t = np.arange(0, 25, 2.0)
v = speed(t)
print(f"trapezoid {trapezoid(v, x=t):.4f} m, Simpson {simpson(v, x=t):.4f} m, exact {exact:.4f} m")
print("position every 2 s (m):", cumulative_trapezoid(v, x=t, initial=0).round(1))
prev = None
for step in [4.0, 2.0, 1.0, 0.5]:
    tt = np.arange(0, 24 + step / 2, step); vv = speed(tt)
    e_t, e_s = abs(trapezoid(vv, x=tt) - exact), abs(simpson(vv, x=tt) - exact)
    ratio = "" if prev is None else f"   (trapezoid error ÷{prev[0] / e_t:4.1f}, Simpson ÷{prev[1] / e_s:5.1f})"
    print(f"step {step:3}: trapezoid error {e_t:.2e} m   Simpson error {e_s:.2e} m{ratio}")
    prev = (e_t, e_s)
```

```text
trapezoid 270.8318 m, Simpson 271.6424 m, exact 271.6484 m
position every 2 s (m): [  0.    4.3  15.8  32.6  53.1  76.3 101.5 128.  155.5 183.7 212.4 241.5
 270.8]
step 4.0: trapezoid error 3.25e+00 m   Simpson error 9.21e-02 m
step 2.0: trapezoid error 8.17e-01 m   Simpson error 5.98e-03 m   (trapezoid error ÷ 4.0, Simpson ÷ 15.4)
step 1.0: trapezoid error 2.04e-01 m   Simpson error 3.77e-04 m   (trapezoid error ÷ 4.0, Simpson ÷ 15.8)
step 0.5: trapezoid error 5.11e-02 m   Simpson error 2.37e-05 m   (trapezoid error ÷ 4.0, Simpson ÷ 16.0)
```

Each halving of the step cuts the trapezoid error by about 4 (error ∝ h²) and Simpson's by about 16 (error ∝ h⁴). Simpson's rule needs an even number of intervals for its classic form. With real noisy data, the accuracy is limited by the measurements, not the rule.

## Numerical differentiation

The central difference f′(x) ≈ (f(x+h) − f(x−h)) / (2h) has **truncation error** ∝ h², but subtracting nearly equal values introduces **rounding error** ∝ ε/h (lesson 1.3). Too large an h is inaccurate; too small is worse:

```python
import numpy as np

f, df_exact, x = np.sin, np.cos(1.0), 1.0
print(f"{'h':>8} {'forward error':>14} {'central error':>14}")
for h in [1e-1, 1e-3, 1e-5, 1e-8, 1e-11, 1e-13]:
    fwd = (f(x + h) - f(x)) / h
    cen = (f(x + h) - f(x - h)) / (2 * h)
    print(f"{h:8.0e} {abs(fwd - df_exact):14.2e} {abs(cen - df_exact):14.2e}")
```

```text
       h  forward error  central error
   1e-01       4.29e-02       9.00e-04
   1e-03       4.21e-04       9.01e-08
   1e-05       4.21e-06       1.11e-11
   1e-08       2.97e-09       2.58e-09
   1e-11       1.17e-06       1.17e-06
   1e-13       7.34e-04       1.79e-04
```

The best central-difference step is around 10⁻⁵ to 10⁻⁶ (about ε^(1/3)), giving roughly 10–11 correct digits; forward differences do best near 10⁻⁸ (√ε) with about 8 digits. For **noisy data**, differentiation amplifies noise: smooth first (Savitzky–Golay filter, splines, lesson 4.1) or fit a model. For derivatives of your own code, **automatic differentiation** (JAX, PyTorch) gives exact derivatives without step-size problems; `np.gradient` handles arrays of samples.

## Common mistakes

- **Ignoring the error estimate** from `quad`.
- **Using a tiny step** in finite differences, getting rounding garbage.
- **Differentiating noisy data directly.**
- **Trapezoid on coarse data** for curved functions when Simpson or a finer grid is available.
- **Integrating through discontinuities** without telling the solver (`points=` argument) or splitting the interval.

## Try it

You need the total rainfall from a gauge that records intensity (mm/h) every 10 minutes, and the maximum rate of change of intensity. How do you compute each?

Possible answer: total rainfall = integral of intensity over time; with samples every 10 minutes (1/6 h), use `trapezoid(intensity, dx=1/6)` (or Simpson), in mm. Rate of change: use `np.gradient(intensity, 1/6)` but first smooth the series (for example a Savitzky–Golay filter with a window of a few samples) because differentiation amplifies measurement noise; report the maximum of the smoothed derivative with a note on the smoothing used.

## Summary

- Use `quad` (with its error estimate) for functions, including infinite ranges and singularities; `nquad` or Monte Carlo for many dimensions.
- Use trapezoid or Simpson's rule (and cumulative versions) for samples; error falls as h² and h⁴ respectively.
- Finite differences balance truncation and rounding (central difference: h ≈ 1e-5); smooth noisy data first; consider automatic differentiation.

## Key terms

- **Quadrature:** Numerical integration.
- **Adaptive integration:** Refining the grid where the integrand needs it.
- **Trapezoidal / Simpson's rule:** Integration by straight lines / parabolas between samples.
- **Finite difference:** Approximating a derivative from function values.
- **Truncation error:** Error from the approximation formula itself.
- **Automatic differentiation:** Computing exact derivatives of programs.
