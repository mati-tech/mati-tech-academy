---
title: Matrix multiplication by hand and in code
kind: homework
submit: text
points: 15
minutes: 45
---

## Task

1. **By hand**, compute A @ B and B @ A, showing each dot product:

   A = [[2, 1], [0, 3]], B = [[1, 4], [2, 0]]

2. Write a Python function `matmul(A, B)` **without NumPy** (lists of lists only) that:
   - raises `ValueError` with a clear message if the shapes don't fit;
   - returns the product as a list of lists.
3. Test your function against NumPy's `@` on at least three pairs of matrices with different shapes, including one non-square pair, for example (2 × 3) and (3 × 1). Use `np.array_equal` to compare.
4. A café sells three drinks. Prices (rubles) in two branches:

   | | Tea | Coffee | Juice |
   | --- | --- | --- | --- |
   | Centre | 120 | 180 | 150 |
   | Station | 100 | 170 | 160 |

   Monday's sales: 30 teas, 45 coffees, 12 juices. Tuesday's: 25, 50, 20. Using **one** matrix multiplication, compute each branch's revenue for each day if each branch sold those amounts. Write down the shapes of both matrices and the result before you compute.

## What to hand in

Your hand working, your `matmul` code and test output, and the café calculation with shapes and result, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct hand products AB and BA, showing that they differ | 4 |
| `matmul` correct for any compatible shapes, with a clear error for incompatible ones | 5 |
| Tests against NumPy on three pairs, including a non-square pair | 3 |
| Café revenue with one multiplication and the correct shapes (2 × 3)(3 × 2) → (2 × 2) | 3 |
