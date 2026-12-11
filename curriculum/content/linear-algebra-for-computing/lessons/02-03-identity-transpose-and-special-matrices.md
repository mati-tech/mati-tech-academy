---
title: Identity, transpose and special matrices
module: 2
position: 3
minutes: 20
objectives:
  - Use the identity matrix and explain why AI = A
  - Transpose matrices and apply the rule (AB)ᵀ = BᵀAᵀ
  - Recognise diagonal and symmetric matrices and what they do
  - Write a dot product as a matrix product
skills: [vectors-matrices]
sources:
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra, chapters 6 and 10"
    url: https://web.stanford.edu/~boyd/vmls/
  - title: "NumPy documentation: Linear algebra (numpy.linalg)"
    url: https://numpy.org/doc/stable/reference/routines.linalg
---

## Why this matters

A few special matrices come up again and again: in formulas, in code, and in the documentation of every numerical library. Knowing them by sight makes later topics (solving systems, transformations, eigenvectors, least squares) much easier to follow.

## The identity matrix

The **identity matrix** I has 1s on the **main diagonal** (top-left to bottom-right) and 0s everywhere else. It's the matrix version of the number 1: multiplying by it changes nothing, so AI = IA = A (for a square A of the same size).

## The transpose

The **transpose** Aᵀ swaps rows and columns: row 1 becomes column 1, and so on. An m × n matrix becomes n × m. In NumPy it's `A.T`.

## Diagonal and symmetric matrices

- A **diagonal matrix** has non-zero entries only on the main diagonal. Multiplying a vector by it simply scales each component by the matching diagonal entry, which is why diagonal matrices are easy to work with.
- A **symmetric matrix** equals its own transpose: Aᵀ = A, so the entry in row i, column j equals the one in row j, column i. Tables of distances between cities are symmetric (Moscow to Kazan is the same distance as Kazan to Moscow). For any matrix A, A + Aᵀ and AᵀA are symmetric.

All of these in NumPy:

```python
import numpy as np

I = np.eye(3)
A = np.array([[2, 1, 0],
              [0, 3, 4],
              [5, 0, 6]])
print(I)
print(np.array_equal(A @ I, A))
print(A.T)
D = np.diag([2, 3, 4])
print(D)
print(D @ np.array([1, 1, 1]))
S = A + A.T
print(np.array_equal(S, S.T))
```

```text
[[1. 0. 0.]
 [0. 1. 0.]
 [0. 0. 1.]]
True
[[2 0 5]
 [1 3 0]
 [0 4 6]]
[[2 0 0]
 [0 3 0]
 [0 0 4]]
[2 3 4]
True
```

Read the transpose carefully: the first row of A, `[2, 1, 0]`, is now the first **column** of `A.T`. And `np.eye` gives floats (`1.`), which is fine; `np.array_equal` compares values, not types.

## Two rules about transposes

1. **(AB)ᵀ = BᵀAᵀ.** Transposing a product reverses the order. (Think of putting on socks then shoes; taking them off goes in reverse.)
2. **A dot product is a matrix product:** for column vectors, a · b = aᵀb. A 1 × n row times an n × 1 column gives a 1 × 1 result.

```python
import numpy as np

A = np.array([[1, 2], [3, 4], [5, 6]])
B = np.array([[1, 0, 2], [0, 1, 3]])
print(np.array_equal((A @ B).T, B.T @ A.T))
v = np.array([1, 2, 3])
print(v @ v, v.T @ v)
```

```text
True
14 14
```

For one-dimensional NumPy arrays, `.T` does nothing (a 1D array has no rows or columns to swap), so `v.T @ v` and `v @ v` give the same 14. You'll see `aᵀb` constantly in books and papers; in NumPy it's simply `a @ b`.

## Common mistakes

- **Expecting `.T` to turn a 1D array into a column.** It doesn't; use `v.reshape(-1, 1)` if you really need a column.
- **Forgetting to reverse the order** in (AB)ᵀ.
- **Confusing `np.eye(3)` with `np.ones((3, 3))`.** The identity has 1s only on the diagonal.

## Try it

1. Write down the transpose of [[1, 2, 3], [4, 5, 6]]. What is its shape?
2. Is [[1, 7], [7, 2]] symmetric? Is [[1, 7], [2, 1]]?
3. What does multiplying [3, −1, 2] by `np.diag([10, 0, 1])` give?

Possible answers: 1. [[1, 4], [2, 5], [3, 6]], shape 3 × 2. 2. The first is symmetric; the second isn't (7 ≠ 2). 3. [30, 0, 2]: each component is scaled by its diagonal entry.

## Summary

- The identity I (1s on the diagonal) leaves matrices unchanged: AI = IA = A.
- The transpose Aᵀ swaps rows and columns; (AB)ᵀ = BᵀAᵀ.
- Diagonal matrices scale each component; symmetric matrices equal their transpose.
- A dot product is the matrix product aᵀb; in NumPy, `a @ b`.

## Key terms

- **Identity matrix:** A square matrix with 1s on the main diagonal and 0s elsewhere.
- **Main diagonal:** The entries from the top-left to the bottom-right.
- **Transpose:** The matrix with rows and columns swapped, written Aᵀ.
- **Diagonal matrix:** A matrix whose only non-zero entries are on the main diagonal.
- **Symmetric matrix:** A matrix equal to its transpose.
