---
title: Random numbers and Monte Carlo
module: 2
position: 3
minutes: 35
objectives:
  - Use NumPy random generators reproducibly
  - Estimate quantities with Monte Carlo
  - Quantify Monte Carlo error
skills: [numerical-methods, reproducible-scientific-computing]
sources:
  - title: "NumPy: random sampling (Generator)"
    url: https://numpy.org/doc/stable/reference/random/generator.html
  - title: "NumPy: parallel random number generation (SeedSequence)"
    url: https://numpy.org/doc/stable/reference/random/parallel.html
  - title: "Wikipedia: Monte Carlo method"
    url: https://en.wikipedia.org/wiki/Monte_Carlo_method
---

## Why this matters

Some problems are too complex for formulas: the probability that a power grid fails, the spread of radiation through shielding, the distribution of a project's finish date, the uncertainty of a result built from uncertain measurements. **Monte Carlo** methods answer them by simulating many random scenarios and counting. They were developed at Los Alamos in the 1940s and are now used everywhere from physics to finance. Doing them well needs good random numbers, reproducibility and honest error bars.

## Random generators in NumPy

```python
import numpy as np

rng = np.random.default_rng(seed=2026)       # modern Generator (PCG64); prefer it over np.random.seed / np.random.rand
print("uniform:", rng.random(3).round(4))
print("normal (mean 10, sd 2):", rng.normal(10, 2, 3).round(3))
print("integers 1..6:", rng.integers(1, 7, 10))
print("choice without replacement:", rng.choice(["A", "B", "C", "D"], size=2, replace=False))

again = np.random.default_rng(seed=2026)
print("same seed, same first numbers:", np.allclose(again.random(3), np.random.default_rng(2026).random(3)))

# independent streams for parallel workers, from one seed
children = np.random.SeedSequence(2026).spawn(3)
streams = [np.random.default_rng(s) for s in children]
print("first number of each worker stream:", [round(float(g.random()), 4) for g in streams])
```

```text
uniform: [0.1789 0.6399 0.4673]
normal (mean 10, sd 2): [12.792 11.277  9.416]
integers 1..6: [5 6 5 2 6 4 1 2 1 6]
choice without replacement: ['D' 'C']
same seed, same first numbers: True
first number of each worker stream: [0.3827, 0.6711, 0.5508]
```

Pass a `Generator` into your functions rather than using global state; use `SeedSequence.spawn` (not seed, seed+1, seed+2) for parallel streams; record seeds with results. These are **pseudo-random** numbers, fine for simulation but not for cryptography (use the `secrets` module there).

## Monte Carlo estimation

The basic idea: write the quantity as an expected value, sample, average. Estimating π from points in a square:

```python
import numpy as np

rng = np.random.default_rng(1)
print(f"{'N':>10} {'estimate':>10} {'error':>9} {'std error':>10}")
for n in [100, 10_000, 1_000_000, 10_000_000]:
    pts = rng.random((n, 2))
    inside = (pts ** 2).sum(axis=1) <= 1.0
    est = 4 * inside.mean()
    se = 4 * inside.std(ddof=1) / np.sqrt(n)
    print(f"{n:>10} {est:10.5f} {abs(est - np.pi):9.5f} {se:10.5f}")
```

```text
         N   estimate     error  std error
       100    3.04000   0.10159    0.17169
     10000    3.15800   0.01641    0.01631
   1000000    3.14319   0.00160    0.00164
  10000000    3.14185   0.00025    0.00052
```

The **standard error** shrinks like 1/√N: 100 times more samples give only 10 times more accuracy. Always report Monte Carlo results with their standard error (or a confidence interval, about ±2 standard errors for 95%).

## Propagating uncertainty

A practical use: the uncertainty of a computed quantity from uncertain inputs. The period of a pendulum T = 2π √(L/g), with a length measured as 0.850 ± 0.005 m and g taken as 9.815 ± 0.002 m/s²:

```python
import numpy as np

rng = np.random.default_rng(11)
n = 200_000
L = rng.normal(0.850, 0.005, n)
g = rng.normal(9.815, 0.002, n)
T = 2 * np.pi * np.sqrt(L / g)
lo, hi = np.percentile(T, [2.5, 97.5])
print(f"T = {T.mean():.4f} s, standard deviation {T.std(ddof=1):.4f} s, 95% interval [{lo:.4f}, {hi:.4f}] s")

# compare with linear error propagation: dT/T = 1/2 sqrt((dL/L)^2 + (dg/g)^2)
T0 = 2 * np.pi * np.sqrt(0.850 / 9.815)
print(f"linearised: T = {T0:.4f} ± {T0 * 0.5 * np.hypot(0.005 / 0.850, 0.002 / 9.815):.4f} s")
print("length dominates the uncertainty:", 0.005 / 0.850 > 10 * 0.002 / 9.815)
```

```text
T = 1.8490 s, standard deviation 0.0054 s, 95% interval [1.8383, 1.8596] s
linearised: T = 1.8490 ± 0.0054 s
length dominates the uncertainty: True
```

The Monte Carlo and linearised answers agree here; Monte Carlo keeps working when formulas are nonlinear, inputs are skewed or correlated, or the model is a whole simulation.

## Making Monte Carlo efficient

- **Vectorise** samples (as above) instead of looping.
- **Variance reduction**: antithetic variables, control variates, importance sampling (sample more where it matters, such as rare failures), stratified or quasi-random (Sobol) sequences (`scipy.stats.qmc`).
- **Check convergence**: run with several N or several seeds and make sure the answer settles within the error bar.

## Common mistakes

- **No seed recorded**, so results can't be reproduced.
- **Reporting a Monte Carlo number without its error.**
- **Too few samples for rare events** (estimating a 1-in-a-million failure with 10,000 samples).
- **Correlated streams in parallel** from naive seeding.
- **Using the global legacy API** in libraries, which interferes between components.

## Try it

You need to estimate the probability that a component fails, which you believe is about 10⁻⁴, with a relative standard error of 10%. Roughly how many samples does plain Monte Carlo need?

Possible answer: for a probability p estimated from N samples, the standard error is √(p(1 − p)/N), so the relative error is about √((1 − p)/(pN)) ≈ 1/√(pN). For 10% relative error: 1/√(pN) = 0.1 → pN = 100 → N = 100 / 10⁻⁴ = 10⁶ samples (one million). For rarer events, importance sampling reduces this dramatically.

## Summary

- Use `np.random.default_rng(seed)` Generators, pass them explicitly, spawn independent streams for parallel work and record seeds.
- Monte Carlo estimates expectations by averaging samples; error shrinks as 1/√N, so always report a standard error or interval.
- Use Monte Carlo for uncertainty propagation and complex models; improve efficiency with vectorisation and variance reduction; check convergence.

## Key terms

- **Pseudo-random number generator:** A deterministic algorithm producing random-looking numbers.
- **Seed:** The starting value making a random sequence reproducible.
- **Monte Carlo method:** Estimation by random sampling.
- **Standard error:** The standard deviation of an estimate.
- **Uncertainty propagation:** Working out how input uncertainties affect results.
- **Variance reduction:** Techniques to get more accuracy from fewer samples.
