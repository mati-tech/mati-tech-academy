---
title: Root finding and optimisation
module: 3
position: 1
minutes: 40
objectives:
  - Find roots with bracketing and Newton methods
  - Minimise functions with SciPy
  - Handle constraints and bad starting points
skills: [numerical-methods]
sources:
  - title: "SciPy: optimization and root finding (scipy.optimize)"
    url: https://docs.scipy.org/doc/scipy/reference/optimize.html
  - title: "Nocedal and Wright: Numerical Optimization (Springer)"
    url: https://link.springer.com/book/10.1007/978-0-387-40065-5
  - title: "Wikipedia: Newton's method"
    url: https://en.wikipedia.org/wiki/Newton%27s_method
---

## Why this matters

Many questions become "find x where f(x) = 0" (the temperature at which a reaction balances, the interest rate that makes a loan's value match its price, the angle that hits a target) or "find x that makes f(x) smallest" (the design with the least weight, the model parameters that best fit data, the lowest-energy molecular shape). SciPy has robust solvers for both, but they can converge to the wrong answer, fail silently or run forever if you don't understand how they work.

## Root finding

- **Bracketing methods** (bisection, Brent's method `brentq`) need an interval [a, b] where f changes sign; they're guaranteed to converge.
- **Newton's method** uses the derivative, x ← x − f(x)/f′(x); it converges very fast (quadratically) near the root but can diverge from a bad start.
- **Secant** methods approximate the derivative.

Example: the depth to which a floating sphere sinks (radius 1 m, density 0.6 of water) solves h³ − 3h² + 4·0.6 = 0 for 0 ≤ h ≤ 2:

```python
from scipy.optimize import brentq, newton

f = lambda h: h**3 - 3 * h**2 + 4 * 0.6
df = lambda h: 3 * h**2 - 6 * h

calls = {"n": 0}
def counted(h):
    calls["n"] += 1
    return f(h)

h = brentq(counted, 0, 2, xtol=1e-12)
print(f"brentq:  h = {h:.12f} m in {calls['n']} function calls")

for start in [1.5, 0.5, 2.5]:
    try:
        r = newton(f, start, fprime=df, tol=1e-12, maxiter=50)
        print(f"newton from {start}: h = {r:.12f}  {'(physical)' if 0 <= r <= 2 else '(another root, not physical)'}")
    except RuntimeError as e:
        print(f"newton from {start}: failed: {e}")

# bisection by hand: how the bracket halves each step
a, b = 0.0, 2.0
for i in range(5):
    m = (a + b) / 2
    a, b = (m, b) if f(a) * f(m) > 0 else (a, m)
    print(f"bisection step {i + 1}: [{a:.4f}, {b:.4f}]")
```

```text
brentq:  h = 1.134137845705 m in 8 function calls
newton from 1.5: h = 1.134137845705  (physical)
newton from 0.5: h = 1.134137845705  (physical)
newton from 2.5: h = 2.661081903541  (another root, not physical)
bisection step 1: [1.0000, 2.0000]
bisection step 2: [1.0000, 1.5000]
bisection step 3: [1.0000, 1.2500]
bisection step 4: [1.1250, 1.2500]
bisection step 5: [1.1250, 1.1875]
```

The cubic has three roots, and Newton finds whichever one is near the start, so a bracket that encodes the physical range is safer. Combine both: bracket for safety, Newton-like steps for speed (that's what Brent's method does). For systems of equations use `scipy.optimize.root` or `fsolve`.

## Minimisation

`scipy.optimize.minimize` offers many methods: **BFGS** and **L-BFGS-B** (gradient-based, with bounds), **Nelder–Mead** (derivative-free, small problems), **trust-constr** and **SLSQP** (constraints). The Rosenbrock function is a standard test with a narrow curved valley:

```python
import numpy as np
from scipy.optimize import minimize, rosen, rosen_der

x0 = np.array([-1.2, 1.0])
for method, jac in [("Nelder-Mead", None), ("BFGS", None), ("BFGS", rosen_der)]:
    r = minimize(rosen, x0, method=method, jac=jac, options={"maxiter": 5000})
    label = method + (" + exact gradient" if jac is not None else "")
    print(f"{label:26} x = {np.round(r.x, 6)}  f = {r.fun:.2e}  evaluations {r.nfev:4}  success {r.success}")
```

```text
Nelder-Mead                x = [1.000022 1.000042]  f = 8.18e-10  evaluations  159  success True
BFGS                       x = [0.999993 0.999987]  f = 4.51e-11  evaluations  114  success True
BFGS + exact gradient      x = [1. 1.]  f = 2.54e-15  evaluations   39  success True
```

Supplying the gradient cuts the number of evaluations sharply (without it, BFGS estimates gradients with finite differences). For expensive models this matters most.

## Constraints and local minima

Design a cylindrical can holding 1 litre with the least metal (surface area), with a height of at most 15 cm:

```python
import numpy as np
from scipy.optimize import minimize

V = 1000.0                                                   # cm³
area = lambda x: 2 * np.pi * x[0] ** 2 + 2 * np.pi * x[0] * x[1]          # x = (radius r, height h)
cons = [{"type": "eq", "fun": lambda x: np.pi * x[0] ** 2 * x[1] - V}]
r = minimize(area, x0=[3, 30], method="SLSQP", constraints=cons, bounds=[(1, 20), (1, 15)])
print(f"r = {r.x[0]:.3f} cm, h = {r.x[1]:.3f} cm, area {r.fun:.1f} cm², h/r = {r.x[1] / r.x[0]:.2f}  (theory: h = 2r)")
```

```text
r = 5.419 cm, h = 10.839 cm, area 553.6 cm², h/r = 2.00  (theory: h = 2r)
```

The optimum has height equal to the diameter, as calculus predicts; the height bound isn't active. Real problems often have **many local minima** (molecular energies, neural network losses). Strategies: several starting points, global methods (`differential_evolution`, `basinhopping`, `shgo`, `dual_annealing`), and good scaling of variables. Always check `result.success` and `result.message`.

## Common mistakes

- **Ignoring `success`** and using whatever comes back.
- **Newton from a poor start**, converging to an unphysical root.
- **No gradient** for expensive smooth problems.
- **Badly scaled variables** (one in metres, one in micrometres), making optimisers struggle.
- **Assuming a local minimum is global.**

## Try it

You fit an exponential decay y = A·e^(−kt) to data with `minimize` and get k = −0.03 (growth), clearly wrong. What might have happened and what do you change?

Possible answer: a poor starting point or a local minimum, or no bounds allowing negative k; perhaps the data are badly scaled (A in thousands, k around 0.01). Provide a sensible starting guess (from a log-linear fit: fit ln y against t), add bounds k > 0, scale parameters, or use `curve_fit` (lesson 4.1) with bounds; check `success` and plot residuals.

## Summary

- Bracketing methods (bisection, Brent) are safe; Newton is fast near the root but sensitive to the start; combine them and encode physical ranges.
- `minimize` offers gradient-based, derivative-free and constrained methods; exact gradients reduce evaluations.
- Handle constraints and bounds explicitly, try multiple starts or global methods, scale variables and always check success.

## Key terms

- **Root:** A value where f(x) = 0.
- **Bracket:** An interval where f changes sign.
- **Newton's method:** Iteration using the derivative to find roots.
- **Local / global minimum:** Lowest point nearby / overall.
- **Gradient:** The vector of partial derivatives.
- **Constraint:** A condition the solution must satisfy.
