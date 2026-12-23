---
title: Fit a model to real data
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

Find a real dataset with a physical or biological model behind it (for example cooling of a drink you measure yourself, radioactive decay data from an open education source, bacterial growth curves, a spring or pendulum experiment, or atmospheric CO₂ with a seasonal component).

1. Plot the data and state the model with its parameters and units.
2. Fit it with `curve_fit` (or `least_squares`) using measurement uncertainties, sensible starting values and bounds.
3. Report parameters with uncertainties, the reduced chi-squared, parameter correlations and a residual plot.
4. Compare with at least one alternative model (simpler or more complex) using held-out data or an information criterion, and justify your choice.
5. State the range where your model can be trusted and what extrapolation would risk.

## What to hand in

A repository link and a short report (text or PDF) with figures and results.

## How it's graded

| Criterion | Points |
| --- | --- |
| Appropriate model and data handling | 3 |
| Correct fit with uncertainties | 5 |
| Residuals, chi-squared and correlations | 4 |
| Model comparison and limits | 3 |
