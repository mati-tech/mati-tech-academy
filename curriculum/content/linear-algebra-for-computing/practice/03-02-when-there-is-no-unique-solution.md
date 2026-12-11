---
title: Solve, diagnose and fit
kind: homework
submit: text
points: 20
minutes: 60
---

## Task

**Part A: a mixing problem.** A bakery makes three kinds of bread from flour, water and yeast. Per loaf (in grams):

| | Flour | Water | Yeast |
| --- | --- | --- | --- |
| White | 500 | 300 | 10 |
| Rye | 400 | 350 | 8 |
| Mixed | 450 | 320 | 12 |

Today they used exactly 19,400 g of flour, 13,340 g of water and 424 g of yeast. How many loaves of each kind did they bake?

1. Write the system in words, then as Ax = b. (Careful: the unknowns are the numbers of loaves, so the columns of A are the bread types.)
2. Solve it with `np.linalg.solve` and check with `A @ x`.

**Part B: a broken system.** A colleague's model gives these equations:

- x + 2y + 3z = 10
- 2x + 4y + 6z = 20
- x + y + z = 4

3. Compute the rank of A. What happens with `np.linalg.solve`? Explain in plain words why there's no unique solution, and say what extra information would fix it.

**Part C: fitting noisy data.** A sensor's reading y should depend linearly on temperature t: y = c + m·t. Measurements:

| t (°C) | 0 | 10 | 20 | 30 | 40 |
| --- | --- | --- | --- | --- | --- |
| y | 2.1 | 3.9 | 6.2 | 7.8 | 10.1 |

4. Set up the 5 × 2 matrix A (a column of 1s and a column of temperatures) and solve for c and m with `np.linalg.lstsq`.
5. Compute the residuals (`y - A @ x`). Which measurement is furthest from the line?
6. Predict y at 25 °C.

## What to hand in

Your systems, code, outputs and short explanations for all six steps, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Part A system set up correctly as Ax = b (columns = bread types) | 4 |
| Part A solved and checked with `A @ x` | 3 |
| Part B: rank 2 found, the error explained, and a sensible fix suggested | 5 |
| Part C: correct design matrix and least-squares solution | 4 |
| Residuals computed and interpreted; prediction at 25 °C | 4 |
