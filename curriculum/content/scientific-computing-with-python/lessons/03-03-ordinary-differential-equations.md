---
title: Ordinary differential equations
module: 3
position: 3
minutes: 45
objectives:
  - Solve initial value problems with solve_ivp
  - Recognise stiff problems
  - Check solutions for accuracy and conservation
skills: [numerical-methods]
sources:
  - title: "SciPy: scipy.integrate.solve_ivp"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html
  - title: "Hairer, Nørsett and Wanner: Solving Ordinary Differential Equations I and II (Springer)"
    url: https://link.springer.com/book/10.1007/978-3-540-78862-1
  - title: "Wikipedia: Stiff equation"
    url: https://en.wikipedia.org/wiki/Stiff_equation
---

## Why this matters

Most of science's models of change are differential equations: the motion of planets and satellites, the spread of an epidemic, chemical reaction kinetics, the charging of a capacitor, population dynamics, a drug's concentration in the body. Few have closed-form solutions. ODE solvers step forward in time, choosing step sizes to meet an accuracy target. Using them well means writing the system correctly, choosing the right method, and checking that the answer is accurate.

## Writing a system and solving it

`solve_ivp` solves dy/dt = f(t, y) for a vector y. Higher-order equations become first-order systems: a projectile with air drag has position and velocity as state:

```python
import numpy as np
from scipy.integrate import solve_ivp

g, k = 9.81, 0.02                 # gravity, drag coefficient per unit mass (1/m)
def projectile(t, s):
    x, y, vx, vy = s
    speed = np.hypot(vx, vy)
    return [vx, vy, -k * speed * vx, -g - k * speed * vy]

def hit_ground(t, s): return s[1]
hit_ground.terminal, hit_ground.direction = True, -1      # stop when y crosses 0 going down

v0, angle = 50.0, np.radians(45)
sol = solve_ivp(projectile, (0, 20), [0, 0, v0 * np.cos(angle), v0 * np.sin(angle)],
                events=hit_ground, rtol=1e-8, atol=1e-10, dense_output=True)
t_land = sol.t_events[0][0]; x_land = sol.y_events[0][0][0]
print(f"lands after {t_land:.3f} s at x = {x_land:.2f} m  (no drag: {v0**2 * np.sin(2 * angle) / g:.2f} m)")
print(f"max height {sol.y[1].max():.2f} m, solver steps {sol.t.size}, function evaluations {sol.nfev}")

best = max(range(20, 60), key=lambda a: solve_ivp(projectile, (0, 20), [0, 0, v0 * np.cos(np.radians(a)), v0 * np.sin(np.radians(a))],
                                                   events=hit_ground, rtol=1e-8).y_events[0][0][0])
print(f"with drag, the best launch angle is about {best}° (not 45°)")
```

```text
lands after 4.507 s at x = 64.43 m  (no drag: 254.84 m)
max height 25.61 m, solver steps 40, function evaluations 242
with drag, the best launch angle is about 35° (not 45°)
```

**Events** find exact crossing times; `dense_output=True` lets you evaluate the solution at any time; `rtol` and `atol` control accuracy (defaults 1e-3 and 1e-6 are loose for many science uses).

## Stiff problems

A problem is **stiff** when it contains processes on very different time scales (fast chemical reactions with slow ones, a fast electrical transient with a slow thermal one). Explicit methods like the default RK45 are forced to take tiny steps for stability, long after the fast process has died out; **implicit** methods (Radau, BDF, LSODA) take large steps safely. Robertson's chemical kinetics problem is the classic example:

```python
import time
from scipy.integrate import solve_ivp

def robertson(t, y):
    a, b, c = y
    return [-0.04 * a + 1e4 * b * c, 0.04 * a - 1e4 * b * c - 3e7 * b * b, 3e7 * b * b]

for method in ["RK45", "Radau", "BDF", "LSODA"]:
    t0 = time.perf_counter()
    s = solve_ivp(robertson, (0, 500), [1.0, 0.0, 0.0], method=method, rtol=1e-6, atol=1e-10)
    print(f"{method:6} steps {s.t.size:6}  f-evals {s.nfev:7}  time {time.perf_counter() - t0:6.2f} s  y(500) = {s.y[:, -1].round(6)}  mass {s.y[:, -1].sum():.8f}")
```

```text
RK45   steps 741169  f-evals 5191142  time  38.70 s  y(500) = [4.22670e-01 3.00000e-06 5.77327e-01]  mass 1.00000000
Radau  steps    108  f-evals     877  time   0.10 s  y(500) = [4.22670e-01 3.00000e-06 5.77327e-01]  mass 1.00000000
BDF    steps    197  f-evals     522  time   0.02 s  y(500) = [4.22671e-01 3.00000e-06 5.77326e-01]  mass 1.00000000
LSODA  steps    300  f-evals     615  time   0.00 s  y(500) = [4.22669e-01 3.00000e-06 5.77328e-01]  mass 1.00000000
```

All methods agree on the answer, but the explicit method needs far more steps and evaluations. If a solver crawls with tiny steps, suspect stiffness and switch to an implicit method (provide a Jacobian with `jac=` for large systems).

## Checking solutions

- **Tighten tolerances** and see whether the answer changes (a convergence test).
- **Conserved quantities**: energy, mass, momentum should stay constant (or change as physics says). Robertson's total concentration stays 1 above.
- **Compare with known cases**: drag → 0 should reproduce the vacuum formula.
- **Long simulations** accumulate error; general-purpose methods slowly drift on energy-conserving systems:

```python
import numpy as np
from scipy.integrate import solve_ivp

def pendulum(t, s): return [s[1], -np.sin(s[0])]                    # θ'' = -sin θ (g/L = 1)
energy = lambda th, w: 0.5 * w**2 - np.cos(th)
y0 = [2.0, 0.0]; E0 = energy(*y0)
for rtol in [1e-3, 1e-6, 1e-10]:
    s = solve_ivp(pendulum, (0, 1000), y0, rtol=rtol, atol=rtol * 1e-3, t_eval=[1000])
    print(f"rtol {rtol:.0e}: relative energy drift after ~120 swings {abs(energy(*s.y[:, -1]) - E0) / abs(E0):.1e}  (f-evals {s.nfev})")
```

```text
rtol 1e-03: relative energy drift after ~120 swings 1.8e-01  (f-evals 8858)
rtol 1e-06: relative energy drift after ~120 swings 4.8e-04  (f-evals 29450)
rtol 1e-10: relative energy drift after ~120 swings 5.2e-08  (f-evals 151886)
```

With loose tolerances the energy drifts noticeably over long runs; tight tolerances fix it at higher cost. For very long orbital or molecular dynamics simulations, **symplectic integrators** (velocity Verlet, leapfrog) conserve energy much better over time.

## Common mistakes

- **Default tolerances** for scientific results.
- **Using RK45 on stiff problems** and waiting forever.
- **Wrong state ordering** between the function and the initial conditions.
- **Not checking conservation laws or convergence.**
- **Forgetting units and parameter scales** (mixing hours and seconds in rates).

## Try it

Model an epidemic with the SIR equations S′ = −βSI/N, I′ = βSI/N − γI, R′ = γI, for N = 1,000,000, β = 0.3 per day, γ = 0.1 per day and 10 initial infections. What would you compute and check?

Possible answer: solve with `solve_ivp` over 0–300 days with tight tolerances; compute the peak of I and its date (or use an event when I′ = 0), and the final epidemic size R(∞). Checks: S + I + R stays N; results don't change with tighter tolerances; R₀ = β/γ = 3 and the final size satisfies the known relation s∞ = exp(−R₀(1 − s∞)) (about 94% infected eventually); vary β and γ to see sensitivity.

## Summary

- Write systems as first-order vectors, solve with `solve_ivp`, use events for crossings and dense output, and set tolerances deliberately.
- Stiff problems need implicit methods (Radau, BDF, LSODA); excessive steps with RK45 are the warning sign.
- Verify with convergence tests, conservation laws and known limits; use symplectic methods for long conservative simulations.

## Key terms

- **Initial value problem:** An ODE with known starting state.
- **Explicit / implicit method:** Steps computed directly / by solving equations each step.
- **Stiff equation:** A system with widely separated time scales.
- **Event:** A condition whose crossing the solver locates.
- **Tolerance (rtol, atol):** Accuracy targets for the solver.
- **Symplectic integrator:** A method preserving the structure of energy-conserving systems.
