---
title: "Capstone: a reproducible computational study"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Carry out a complete computational study on a question from science, engineering or economics that interests you, and publish it as a reproducible project. Examples: how insulation thickness affects a house's heating needs (heat equation with real weather data), the spread of an infection in a population with uncertain parameters, the vibration of a structure you can measure with a phone accelerometer, or the risk of a supply chain delay simulated with Monte Carlo.

## Requirements

**Model and methods (25 points)**

- A clearly stated question, model and assumptions with units and parameter sources; appropriate numerical methods (at least three course topics, for example ODE/PDE solving, fitting, optimisation, Monte Carlo, FFT, linear algebra) with justified choices.

**Correctness and verification (25 points)**

- Tests with tolerances (exact solutions, invariants, convergence rates, regression); convergence or stability studies; checks of results against data or known limits.

**Uncertainty and analysis (20 points)**

- Parameter or measurement uncertainties propagated to the conclusions (Monte Carlo, bootstrap or fits with covariance); sensitivity analysis; honest statistics.

**Performance (10 points)**

- Profiling and at least one documented speed-up (algorithmic, vectorisation, compilation or parallelism) with measured results and unchanged correctness.

**Reproducibility and communication (20 points)**

- Git repository with pinned environment, README, scripts that regenerate every figure and number from raw data, recorded seeds and metadata; a 4–8 page report with honest, well-labelled figures and clear conclusions with stated limits.

## What to hand in

A repository link (archived with a release tag) and the report (PDF or Markdown).

## How it's graded

| Criterion | Points |
| --- | --- |
| Model and methods | 25 |
| Correctness and verification | 25 |
| Uncertainty and analysis | 20 |
| Performance | 10 |
| Reproducibility and communication | 20 |
