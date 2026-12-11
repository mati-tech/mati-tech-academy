---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Show the course outcomes in a final quiz
skills: [vectors-matrices, linear-systems, linear-transformations, matrix-decompositions]
sources:
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra (free online)"
    url: https://web.stanford.edu/~boyd/vmls/
  - title: "MIT OpenCourseWare 18.06 Linear Algebra (Gilbert Strang)"
    url: https://ocw.mit.edu/courses/mathematics/18-06-linear-algebra-spring-2010/pages/syllabus/
  - title: "NumPy documentation: Linear algebra (numpy.linalg)"
    url: https://numpy.org/doc/stable/reference/routines.linalg
---

## You've reached the end

You started with two friends' film ratings and a dot product. Now you can solve systems of equations, transform shapes like a game engine, find steady states with eigenvectors, fit models with least squares, compress data with the SVD, and recognise all of it inside search engines and neural networks. This lesson reviews the course; then a final quiz checks that it has stuck, and the capstone puts it to work.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Vectors | Add, subtract and scale vectors; compute norms, distances and dot products; measure similarity with cosine similarity |
| 2. Matrices | Read shapes and index matrices; multiply matrices by hand and with `@`, checking shapes; use the identity, transpose, diagonal and symmetric matrices |
| 3. Linear systems | Write problems as Ax = b and solve them; recognise singular systems with rank; fit with least squares; explain inverses and determinants, and use `solve` instead of `inv` |
| 4. Transformations | Build scaling, rotation, shear and reflection matrices; compose them in the right order; translate with homogeneous coordinates; test independence and change basis |
| 5. Decompositions | Find and interpret eigenvectors; project vectors and fit lines; compress and analyse data with the SVD and PCA |
| 6. In practice | Score documents with cosine similarity; read neural network layers as W x + b; compare floats safely; spot ill-conditioning; vectorise code |

## A quick recap in code

```python
import numpy as np

A = np.array([[2, 0],
              [1, 3]])
print(A @ np.array([1, 2]))
print(np.linalg.det(A).round(6))
print(np.linalg.eigvals(A).real)
```

```text
[2 7]
6.0
[3. 2.]
```

Can you explain each line? A sends `[1, 2]` to `[2·1 + 0·2, 1·1 + 3·2]` = `[2, 7]`. Its determinant is 2 × 3 − 0 × 1 = 6, so it multiplies areas by 6. And because A is **triangular** (all zeros above the diagonal), its eigenvalues are its diagonal entries, 2 and 3 (NumPy may list them in either order). Notice that the product of the eigenvalues, 2 × 3 = 6, equals the determinant, and their sum, 5, equals the **trace** (the sum of the diagonal entries, 2 + 3). Both facts are true for every square matrix, and make handy checks.

## Five ideas to remember

1. **Vectors are data; matrices are data or transformations.** Ask which view a problem needs.
2. **Shapes first.** (m × n)(n × p) → (m × p). Writing shapes down prevents most bugs.
3. **Columns tell the story.** A matrix's columns are where the basis vectors go; the rank counts independent columns.
4. **Least squares and the SVD handle real, imperfect data.** Exact solutions are the exception.
5. **Computers round.** Compare with tolerances, prefer stable methods, check condition numbers and residuals.

## The NumPy toolbox

| Task | Function |
| --- | --- |
| Dot product, matrix product | `a @ b`, `A @ B` |
| Length, distance | `np.linalg.norm(v)`, `np.linalg.norm(a - b)` |
| Solve Ax = b (square) | `np.linalg.solve(A, b)` |
| Best fit (least squares) | `np.linalg.lstsq(A, b)` |
| Rank, determinant, condition number | `np.linalg.matrix_rank`, `np.linalg.det`, `np.linalg.cond` |
| Eigenvalues and eigenvectors | `np.linalg.eigh` (symmetric), `np.linalg.eig` (general) |
| SVD | `np.linalg.svd(A, full_matrices=False)` |
| Compare computed results | `np.isclose`, `np.allclose` |

## Where to go next

This course is the mathematical foundation for several paths in this Academy: **machine learning** (the Machine Learning Foundations course builds directly on it), **computer graphics and game development** (transformations and homogeneous coordinates), **robotics and computer vision** (coordinate frames, least squares, SVD), and **scientific computing**. For more depth, the free book by Boyd and Vandenberghe and Gilbert Strang's MIT lectures (both in the sources) are excellent next steps.

## Summary

- You can compute with vectors and matrices, solve and fit systems, transform geometry, and use eigenvectors and the SVD, all with NumPy.
- The final quiz below covers all six modules; then build the capstone.

## Key terms

- **Triangular matrix:** A matrix with all zeros above (or below) the main diagonal; its eigenvalues are its diagonal entries.
- **Trace:** The sum of the diagonal entries, which equals the sum of the eigenvalues.
