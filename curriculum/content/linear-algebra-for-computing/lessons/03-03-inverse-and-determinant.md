---
title: Inverse and determinant
module: 3
position: 3
minutes: 25
objectives:
  - Explain what the inverse of a matrix is and when it exists
  - Compute a 2 × 2 inverse and determinant by hand
  - Interpret the determinant as an area scale factor
  - Explain why code should use solve rather than inv
skills: [linear-systems]
sources:
  - title: "NumPy documentation: numpy.linalg.inv"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.inv.html
  - title: "NumPy documentation: numpy.linalg.det"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.det.html
  - title: "MIT OpenCourseWare 18.06 Linear Algebra (Gilbert Strang)"
    url: https://ocw.mit.edu/courses/mathematics/18-06-linear-algebra-spring-2010/pages/syllabus/
---

## Why this matters

With ordinary numbers, you solve 4x = 12 by dividing by 4, that is, multiplying by 4⁻¹. Matrices have a similar idea, the **inverse**, and a number that tells you whether it exists, the **determinant**. Both appear constantly in textbooks and formulas. In code, though, there's an important practical lesson: you almost never need to compute an inverse.

## The inverse

The **inverse** of a square matrix A, written A⁻¹, is the matrix that undoes A:

A⁻¹A = AA⁻¹ = I

If A rotates a shape by 30°, A⁻¹ rotates it back. If A converts one set of coordinates to another, A⁻¹ converts back. And formally, the solution of Ax = b is x = A⁻¹b.

Only square, **non-singular** (full-rank) matrices have inverses. A singular matrix squashes some information flat (lesson 3.2), and you can't undo that.

For a 2 × 2 matrix there's a short formula. For A = [[a, b], [c, d]]:

A⁻¹ = 1/(ad − bc) × [[d, −b], [−c, a]]

Swap the diagonal entries, negate the other two, and divide by ad − bc. For A = [[4, 7], [2, 6]]: ad − bc = 24 − 14 = 10, so A⁻¹ = [[0.6, −0.7], [−0.2, 0.4]].

```python
import numpy as np

A = np.array([[4, 7],
              [2, 6]])
A_inv = np.linalg.inv(A)
print(A_inv)
print(np.allclose(A @ A_inv, np.eye(2)))
print(np.linalg.det(A))
```

```text
[[ 0.6 -0.7]
 [-0.2  0.4]]
True
10.000000000000002
```

Look at the last line: NumPy gives 10.000000000000002, not 10. It computes determinants with floating-point arithmetic, which leaves tiny rounding errors (lesson 6.2). That's normal; compare such results with `np.isclose`, never `==`.

## The determinant

The number ad − bc in the formula is the **determinant** of the 2 × 2 matrix, written det(A). Larger matrices have determinants too, with longer formulas (NumPy computes them for you).

The determinant has a clear geometric meaning: it's the factor by which A **scales areas** (in 3D, volumes). Transform a 1 × 1 square with A, and the result has area |det(A)|.

```python
import numpy as np

print(round(np.linalg.det(np.array([[3, 0], [0, 2]])), 6))
print(round(np.linalg.det(np.array([[1, 2], [2, 4]])), 6))
print(round(np.linalg.det(np.array([[0, 1], [1, 0]])), 6))
```

```text
6.0
0.0
-1.0
```

- `[[3, 0], [0, 2]]` stretches by 3 one way and 2 the other: areas grow by 6.
- `[[1, 2], [2, 4]]` is singular: it squashes the whole plane onto a line, so every area becomes 0. **det(A) = 0 exactly when A is singular** (no inverse, no unique solution).
- `[[0, 1], [1, 0]]` swaps x and y, a reflection. Area stays the same, but the negative sign means orientation is flipped (like a mirror image).

## In code, use solve, not inv

Mathematically x = A⁻¹b, so it's tempting to write `np.linalg.inv(A) @ b`. Don't. `np.linalg.solve(A, b)` is faster (it does less work) and usually more accurate (fewer rounding steps):

```python
import numpy as np

rng = np.random.default_rng(0)
A = rng.random((300, 300))
b = rng.random(300)
x1 = np.linalg.solve(A, b)
x2 = np.linalg.inv(A) @ b
print(np.allclose(x1, x2))
print(np.linalg.norm(A @ x1 - b) <= np.linalg.norm(A @ x2 - b))
```

```text
True
True
```

Both answers agree, and the error of the `solve` answer (how far `A @ x` is from b) is no larger. The NumPy documentation and numerical analysts give the same advice: compute an inverse only when you really need the matrix itself.

Similarly, don't use the determinant to test whether a matrix is "nearly singular": determinants of perfectly reasonable large matrices can be tiny or huge. Use the rank, or the **condition number** from lesson 6.2.

## Common mistakes

- **`inv(A) @ b` instead of `solve(A, b)`.** Slower and less accurate.
- **Inverting a non-square or singular matrix.** It has no inverse; `inv` raises `LinAlgError`.
- **Comparing a computed determinant with `== 0`.** Rounding means you might get 1e-16; use the rank or condition number.
- **Getting the order wrong.** (AB)⁻¹ = B⁻¹A⁻¹, reversed, like the transpose rule.

## Try it

1. Compute the determinant and inverse of [[2, 1], [5, 3]] by hand.
2. What is the determinant of [[2, 4], [1, 2]], and what does it tell you?
3. A transformation has determinant 3. A shape of area 5 is transformed. What's the new area?

Possible answers: 1. det = 2×3 − 1×5 = 1, so the inverse is [[3, −1], [−5, 2]]. Check: [[2, 1], [5, 3]] @ [[3, −1], [−5, 2]] = [[1, 0], [0, 1]]. 2. 2×2 − 4×1 = 0: singular, no inverse. 3. 15.

## Summary

- A⁻¹ undoes A (A⁻¹A = I); only square, non-singular matrices have one.
- For 2 × 2 matrices, det = ad − bc and A⁻¹ = (1/det)[[d, −b], [−c, a]].
- |det(A)| is the area (volume) scale factor; det = 0 means singular; a negative sign means a flip.
- In code, solve systems with `np.linalg.solve`, not `inv(A) @ b`.

## Key terms

- **Inverse matrix:** The matrix A⁻¹ with A⁻¹A = AA⁻¹ = I.
- **Invertible (non-singular):** Having an inverse; for square matrices, the same as full rank.
- **Determinant:** A number computed from a square matrix that gives its area or volume scale factor; zero means singular.
- **Orientation:** Whether a transformation keeps or mirrors the order of directions, shown by the sign of the determinant.
