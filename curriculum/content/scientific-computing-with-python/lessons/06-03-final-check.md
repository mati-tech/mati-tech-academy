---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a computational study
  - Show the course outcomes in a final quiz
skills: [numerical-python, numerical-methods, reproducible-scientific-computing]
sources:
  - title: "SciPy documentation"
    url: https://docs.scipy.org/doc/scipy/
  - title: "Wilson et al. (2017): Good enough practices in scientific computing"
    url: https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005510
---

## You've reached the end

You can now compute reliably with Python: write vectorised NumPy code with broadcasting and views; recognise rounding, cancellation and ill-conditioning; solve linear systems and least-squares problems and use eigenvalues and the SVD; run reproducible Monte Carlo with error bars; find roots and minima safely; integrate and differentiate numerically with controlled error; solve ODEs, including stiff ones, and verify them; interpolate and fit models with uncertainties; analyse signals with the FFT and filters; apply statistical tests, corrections and the bootstrap honestly; profile and speed up code with better algorithms; solve PDEs with sparse matrices; parallelise independent work; make honest figures; and package everything as tested, reproducible research. The final quiz checks the ideas; the capstone asks you to carry out a complete study.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Set up reproducible projects, vectorise with NumPy, control floating-point error |
| 2. Linear algebra and randomness | Solve systems and least squares, judge conditioning, use eigenvalues/SVD, run Monte Carlo with error bars |
| 3. Calculus and equations | Find roots and optima, integrate and differentiate, solve and verify ODEs |
| 4. Data, signals and statistics | Interpolate and fit with uncertainties, analyse spectra and filter, test hypotheses and bootstrap |
| 5. Performance and scale | Profile, pick better algorithms, solve sparse PDEs, parallelise |
| 6. Communicating and reproducing | Make honest figures, test numerical code, record provenance |

## Plan a computational study

Before the quiz, sketch a study: **how long does a cup of coffee stay drinkable?**

- **Model**: Newton's law of cooling as an ODE, extended with evaporation at high temperatures; parameters from the literature or a quick experiment with a thermometer.
- **Data and fitting**: measure temperature every minute; fit the cooling constant with `curve_fit`, using measurement uncertainty, and check residuals.
- **Uncertainty**: propagate parameter uncertainties with Monte Carlo to get a distribution of "time until below 60 °C", with a 95% interval.
- **Numerics**: solve with `solve_ivp` using tight tolerances and an event at 60 °C; verify against the analytic solution in the simple case; check convergence.
- **Sensitivity**: vary room temperature, cup material (via the cooling constant) and initial temperature.
- **Reproducibility**: Git repository, pinned environment, tests for the model and fitting functions, a script regenerating all figures, recorded seeds.

## Where to go next

- **Courses here:** Mathematics for Machine Learning, Linear Algebra for Computing, Statistics for Data Analysis, Machine Learning Foundations, Deep Learning, C++ Programming (for high-performance kernels).
- **Further study:** numerical analysis texts (Trefethen and Bau; LeVeque), parallel programming with MPI and GPUs, finite element methods (FEniCS), uncertainty quantification.
- **Practice:** reproduce a figure from a published paper in your field from its description and data, then extend it.

## Key terms

- **Vectorisation:** Whole-array computation instead of loops.
- **Condition number:** Sensitivity of a problem to input changes.
- **Stiff ODE:** An ODE with widely separated time scales.
- **Aliasing:** High frequencies appearing as low ones after sampling.
- **Provenance:** The record of how a result was produced.
