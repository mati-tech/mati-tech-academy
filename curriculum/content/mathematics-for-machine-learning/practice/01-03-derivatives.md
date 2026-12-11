---
title: Derivatives by hand and by computer
kind: homework
submit: text
points: 15
minutes: 60
---

## Task

1. By hand, find the derivatives of: f(x) = 4x³ − 2x + 7; g(x) = e^(3x); h(x) = ln(x² + 1); s(x) = σ(x) (the sigmoid, using σ′ = σ(1 − σ)).
2. Write a Python function `numeric_derivative(f, x, h=1e-6)` using the central difference.
3. For each function, compare your formula with `numeric_derivative` at x = −1, 0 and 2, in a small table.
4. Try h = 1e-1, 1e-4, 1e-8 and 1e-13 for f at x = 2. Report the error for each and explain in two or three sentences why both very large and very small h give worse results.
5. For the loss L(w) = mean((w·x − y)²) with x = [1, 2, 3] and y = [2, 4, 7], find (by setting the derivative to zero) the w that minimises L, and confirm it with a numerical search.

## What to hand in

Your hand derivations, your code, the comparison table, the h experiment with your explanation, and the answer to step 5.

## How it's graded

| Criterion | Points |
| --- | --- |
| Four correct derivatives | 4 |
| Correct central-difference function | 2 |
| Comparison table matches | 3 |
| h experiment with a correct explanation (truncation vs rounding error) | 3 |
| Correct minimising w (Σxy/Σx² = 31/14 ≈ 2.214) with confirmation | 3 |
