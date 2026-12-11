---
title: When there is no unique solution
module: 3
position: 2
minutes: 25
objectives:
  - Recognise singular systems and the LinAlgError they cause
  - Explain rank as the number of independent equations
  - Use least squares for systems with more equations than unknowns
skills: [linear-systems]
sources:
  - title: "NumPy documentation: numpy.linalg.matrix_rank"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.matrix_rank.html
  - title: "NumPy documentation: numpy.linalg.lstsq"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.lstsq.html
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra, chapter 12 (Least squares)"
    url: https://web.stanford.edu/~boyd/vmls/
---

## Why this matters

Real data rarely gives you exactly as many perfect, independent equations as unknowns. Sometimes two equations say the same thing (so you can't pin the answer down), sometimes they contradict each other, and very often you have **more** measurements than unknowns, all slightly noisy. Knowing how to recognise each situation, and what to do, is essential for data analysis and machine learning.

## Singular systems

```python
import numpy as np

A = np.array([[1, 2],
              [2, 4]])
b = np.array([3, 7])
print(np.linalg.matrix_rank(A))
try:
    np.linalg.solve(A, b)
except np.linalg.LinAlgError as e:
    print("LinAlgError:", e)
```

```text
1
LinAlgError: Singular matrix
```

The second row of A, `[2, 4]`, is twice the first, `[1, 2]`. So the equations say x + 2y = 3 and 2x + 4y = 7, which means x + 2y = 3.5. They contradict each other: parallel lines, no solution. If b had been `[3, 6]` instead, both equations would say the same thing, giving infinitely many solutions. Either way, there's no **unique** solution, the matrix is called **singular**, and `solve` refuses.

## Rank: how many equations really count

The **rank** of a matrix is the number of truly independent rows (equivalently, columns): rows that can't be built from the others. It tells you how much information the equations really contain.

```python
import numpy as np

print(np.linalg.matrix_rank(np.array([[1, 2], [3, 4]])))
print(np.linalg.matrix_rank(np.array([[1, 2], [2, 4]])))
print(np.linalg.matrix_rank(np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])))
```

```text
2
1
2
```

- `[[1, 2], [3, 4]]`: rank 2, the maximum for a 2 × 2 matrix. It's **full rank**, so systems with it have exactly one solution.
- `[[1, 2], [2, 4]]`: rank 1. One row is a multiple of the other.
- The 3 × 3 matrix has rank only 2, even though no row is simply a multiple of another: the third row equals 2 × row 2 − row 1. Hidden dependencies like this are why you compute the rank rather than eyeballing it.

A square n × n matrix has a unique solution for every b **exactly when its rank is n**. Lesson 4.3 connects rank to the idea of independent vectors.

## More equations than unknowns: least squares

Suppose you measure something three times and expect a straight line, y = c + m·x, through the points (1, 1), (2, 2) and (3, 2). Three equations, two unknowns (c and m):

- c + 1m = 1
- c + 2m = 2
- c + 3m = 2

No line passes through all three points, so there's no exact solution. The sensible goal is the line that comes **closest**: the one that makes the total of the squared errors as small as possible. That's the **least squares** solution, and NumPy computes it with `lstsq`:

```python
import numpy as np

# Three equations, two unknowns, no exact solution
A = np.array([[1, 1],
              [1, 2],
              [1, 3]])
b = np.array([1, 2, 2])
x, residuals, rank, sv = np.linalg.lstsq(A, b)
print(np.round(x, 3))
print(rank)
```

```text
[0.667 0.5  ]
2
```

The best line is y ≈ 0.667 + 0.5x. `lstsq` returns four things: the solution, the sum of squared errors (residuals), the rank of A and its singular values (lesson 5.3); here we use the first and third.

Least squares is the workhorse of data fitting: every linear regression model, from a school science experiment to a machine learning pipeline, solves a least squares problem. Lesson 5.2 explains the geometry behind it and uses it on real-looking data.

## The decision guide

| Situation | Typical sign | What to do |
| --- | --- | --- |
| Square, full rank | `matrix_rank(A)` equals the number of unknowns | `np.linalg.solve(A, b)` |
| Square, singular | `LinAlgError: Singular matrix` | Find the dependent equations; you need more or different information |
| More equations than unknowns (noisy data) | A is tall: more rows than columns | `np.linalg.lstsq(A, b)` for the best fit |
| Fewer equations than unknowns | A is wide: more columns than rows | Infinitely many solutions; you need extra conditions (`lstsq` returns the one with the smallest length) |

## Common mistakes

- **Catching the error and moving on.** A singular matrix means your problem lacks information; find out why.
- **Judging independence by eye.** Compute the rank.
- **Expecting an exact fit to noisy data.** Use least squares and look at the residuals.
- **Mixing up rows (equations) and columns (unknowns)** when deciding if a system is tall or wide.

## Try it

1. What is the rank of [[2, 4], [1, 2]]? Will `solve` work with it?
2. You have 50 measurements and want to fit a model with 3 unknown parameters. Which NumPy function do you use, and what shape is A?

Possible answers: 1. Rank 1 (row 1 is twice row 2), so it's singular and `solve` raises `LinAlgError`. 2. `np.linalg.lstsq`, with A of shape 50 × 3 (one row per measurement, one column per parameter).

## Summary

- A singular matrix has dependent rows; the system has no solution or infinitely many, and `solve` raises `LinAlgError`.
- The rank is the number of independent rows or columns; an n × n matrix is solvable for every b exactly when its rank is n.
- With more equations than unknowns, least squares (`np.linalg.lstsq`) finds the best approximate solution.

## Key terms

- **Singular matrix:** A square matrix without a unique solution for Ax = b; its rank is less than its size.
- **Rank:** The number of linearly independent rows (or columns) of a matrix.
- **Full rank:** Having the largest possible rank for the matrix's shape.
- **Least squares:** Choosing the solution that minimises the sum of squared errors.
- **Residual:** The difference between a measured value and the model's value.
