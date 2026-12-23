---
title: Simulate and verify a dynamical system
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Model a system of your choice with ODEs: a damped driven pendulum, a predator–prey model, an SIR epidemic, a chemical reaction network, or a satellite orbit.

1. Write the system as a first-order vector ODE with units and parameter values from a reference.
2. Solve with `solve_ivp`, choosing tolerances deliberately; use at least one event (a crossing, a peak, a threshold).
3. Verify: a convergence test with tighter tolerances, a conserved quantity or known limit, and comparison with an analytic solution in a special case if one exists.
4. If your system can be stiff (or add a stiff variant), compare an explicit and an implicit method in steps, evaluations and time.
5. Explore one parameter's effect and summarise it in a table or figure.

## What to hand in

A repository link and a text answer with results, verification evidence and discussion.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct formulation | 3 |
| Solver use with events and tolerances | 4 |
| Verification | 5 |
| Stiffness comparison and exploration | 3 |
