---
title: Linear algebra in practice
module: 2
position: 1
minutes: 40
objectives:
  - Solve linear systems correctly
  - Use conditioning to judge reliability
  - Fit linear least squares models
skills: [numerical-methods]
sources:
  - title: "NumPy: linear algebra (numpy.linalg)"
    url: https://numpy.org/doc/stable/reference/routines.linalg.html
  - title: "SciPy: linear algebra (scipy.linalg)"
    url: https://docs.scipy.org/doc/scipy/reference/linalg.html
  - title: "Trefethen and Bau: Numerical Linear Algebra (SIAM)"
    url: https://epubs.siam.org/doi/book/10.1137/1.9781611977165
---

## Why this matters

Linear systems are everywhere in science and engineering: forces in a truss, currents in a circuit, temperatures on a grid, the coefficients of a fitted model. Most numerical methods (for ODEs, PDEs, optimisation) end up solving linear systems inside. Doing it correctly means using the right solver, knowing when the answer can't be trusted, and fitting models by least squares rather than forcing exact solutions.

## Solving Ax = b

A small circuit: three nodes connected by resistors, with current injected at node 1. Kirchhoff's current law gives a linear system for the node voltages:

```python
import numpy as np

# Conductance matrix (siemens) for 3 nodes; current sources in amperes
G = np.array([[ 0.15, -0.10, -0.05],
              [-0.10,  0.30, -0.20],
              [-0.05, -0.20,  0.45]])
I = np.array([1.0, 0.0, 0.0])
V = np.linalg.solve(G, I)
print("node voltages (V):", V.round(4))
print("residual |G V - I|:", np.linalg.norm(G @ V - I))

# Don't compute the inverse to solve systems: slower and less accurate
rng = np.random.default_rng(1)
A = rng.normal(size=(800, 800)); b = rng.normal(size=800)
x_solve = np.linalg.solve(A, b)
x_inv = np.linalg.inv(A) @ b
print(f"residual with solve: {np.linalg.norm(A @ x_solve - b):.2e}  with inv: {np.linalg.norm(A @ x_inv - b):.2e}")
```

```text
node voltages (V): [13.5714  7.8571  5.    ]
residual |G V - I|: 3.2215603803613454e-16
residual with solve: 8.61e-12  with inv: 1.59e-11
```

`solve` uses an LU factorisation with partial pivoting (LAPACK). If you need to solve with the same matrix for many right-hand sides, factor once (`scipy.linalg.lu_factor` / `lu_solve`, or `cho_factor` for symmetric positive-definite matrices like `G`).

## Conditioning

The **condition number** κ(A) measures how much relative errors in b (or A) can be amplified in x. With double precision, expect to lose roughly log₁₀ κ digits. The Hilbert matrix is a famous ill-conditioned example:

```python
import numpy as np
from scipy.linalg import hilbert

for n in [4, 8, 12]:
    H = hilbert(n)
    x_true = np.ones(n)
    b = H @ x_true
    x = np.linalg.solve(H, b)
    err = np.max(np.abs(x - x_true))
    print(f"n={n:2}  condition number {np.linalg.cond(H):9.2e}  max error in x {err:.1e}  (~{max(0, 16 - np.log10(np.linalg.cond(H))):.0f} correct digits expected)")
```

```text
n= 4  condition number  1.55e+04  max error in x 5.4e-14  (~12 correct digits expected)
n= 8  condition number  1.53e+10  max error in x 1.3e-07  (~6 correct digits expected)
n=12  condition number  1.62e+16  max error in x 2.8e-01  (~0 correct digits expected)
```

The algorithm is fine; the problem is ill-conditioned. For n = 12 the computed solution is wrong already in the first digit (errors of about 0.3 on values of 1) even though the residual is tiny. A small residual doesn't guarantee an accurate solution when κ is large. Remedies: reformulate the problem (better basis functions, scaling variables to similar magnitudes), regularise (lesson 4.1), or use higher precision for intermediate steps.

## Least squares

With more equations than unknowns (more measurements than parameters), there's usually no exact solution; **least squares** finds the x minimising ‖Ax − b‖. Fitting a quadratic to noisy projectile heights:

```python
import numpy as np

rng = np.random.default_rng(7)
t = np.linspace(0, 2.0, 25)
h_true = 1.5 + 9.0 * t - 0.5 * 9.81 * t**2
h = h_true + rng.normal(0, 0.15, t.size)          # measurements with noise

A = np.column_stack([np.ones_like(t), t, t**2])   # model h = c0 + c1 t + c2 t^2
coef, res, rank, sv = np.linalg.lstsq(A, h, rcond=None)
print("fitted c0, c1, c2:", coef.round(3), " -> g estimate:", round(-2 * coef[2], 2), "m/s²")
resid = h - A @ coef
sigma2 = resid @ resid / (len(t) - A.shape[1])
cov = sigma2 * np.linalg.inv(A.T @ A)            # small 3x3; fine for uncertainty estimates
print("standard errors:", np.sqrt(np.diag(cov)).round(3), "| g ± ", round(2 * np.sqrt(cov[2, 2]), 2))
print(f"RMS residual {np.sqrt(np.mean(resid**2)):.3f} m (noise was 0.15 m)")
```

```text
fitted c0, c1, c2: [ 1.497  8.95  -4.906]  -> g estimate: 9.81 m/s²
standard errors: [0.067 0.155 0.075] | g ±  0.15
RMS residual 0.113 m (noise was 0.15 m)
```

`lstsq` uses the SVD (lesson 2.2) and is robust. Avoid solving the **normal equations** (AᵀA)x = Aᵀb directly for poorly conditioned problems, because κ(AᵀA) = κ(A)²; here it's used only to estimate uncertainties for a well-conditioned 3-parameter fit. Always look at the **residuals**: patterns in them mean the model is wrong.

## Common mistakes

- **Using `inv(A) @ b`** instead of `solve`.
- **Trusting a small residual** for an ill-conditioned system.
- **Badly scaled variables** (metres and nanometres in the same matrix) that inflate the condition number.
- **Normal equations** for ill-conditioned least squares.
- **Ignoring residual patterns** after a fit.

## Try it

You fit a 10th-degree polynomial in raw time values t = 2000…2025 (years) and get wild coefficients and warnings. Why, and how do you fix it?

Possible answer: the Vandermonde matrix with columns t, t², …, t¹⁰ for t ≈ 2000 is extremely ill-conditioned (columns are nearly parallel and differ in magnitude by ~10³³). Centre and scale the variable (u = (t − 2012.5) / 12.5), use a much lower degree (or splines, lesson 4.1), and use `np.polynomial.Polynomial.fit`, which scales the domain automatically.

## Summary

- Solve Ax = b with `solve` (LU), reuse factorisations, and never invert to solve.
- The condition number predicts lost digits; small residuals don't guarantee accurate solutions for ill-conditioned problems; rescale or reformulate.
- Use `lstsq` (SVD-based) for least squares, estimate parameter uncertainties, and check residuals.

## Key terms

- **LU factorisation:** Writing A as lower × upper triangular matrices to solve systems.
- **Residual:** b − Ax, how well a solution satisfies the equations.
- **Condition number:** Sensitivity of the solution to perturbations.
- **Least squares:** Minimising the sum of squared residuals.
- **Normal equations:** AᵀAx = Aᵀb, a least-squares formulation that squares the condition number.
