---
title: Numerical care and speed
module: 6
position: 2
minutes: 25
objectives:
  - Compare floating-point results safely with isclose and allclose
  - Recognise ill-conditioned problems with the condition number
  - Choose numerically safer methods (solve, lstsq) over textbook formulas
  - Replace Python loops with vectorised NumPy operations
skills: [linear-systems, vectors-matrices]
sources:
  - title: "Python Tutorial: Floating-point arithmetic: issues and limitations"
    url: https://docs.python.org/3/tutorial/floatingpoint.html
  - title: "NumPy documentation: numpy.linalg.cond"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.cond.html
  - title: "NumPy documentation: numpy.allclose"
    url: https://numpy.org/doc/stable/reference/generated/numpy.allclose.html
---

## Why this matters

On paper, linear algebra is exact. On a computer, every number is stored with limited precision, and tiny rounding errors appear in almost every operation. Usually they don't matter. But compare results the wrong way and your code breaks randomly; pick the wrong method for a sensitive problem and the answer can be completely wrong while looking perfectly reasonable. And the way you write the code decides whether it takes a millisecond or a minute.

## Floating point: never test with ==

```python
import numpy as np

print(0.1 + 0.2 == 0.3)
print(np.isclose(0.1 + 0.2, 0.3))
A = np.array([[1, 2], [3, 4]])
print(A @ np.linalg.inv(A))
print(np.allclose(A @ np.linalg.inv(A), np.eye(2)))
```

```text
False
True
[[1.0000000e+00 0.0000000e+00]
 [8.8817842e-16 1.0000000e+00]]
True
```

- 0.1 + 0.2 isn't exactly 0.3 in binary floating point.
- A times its inverse should be the identity, but one entry is 8.9 × 10⁻¹⁶ instead of 0. That's the size of a typical rounding error for 64-bit floats (they hold about 15–16 significant digits).
- `np.isclose` (for numbers) and `np.allclose` (for whole arrays) compare with a small tolerance. Use them whenever you compare computed results, in code and in tests.

## Ill-conditioned problems

Some problems are **sensitive**: a tiny change in the input causes a large change in the answer. Look at this system, where the two equations are almost the same:

```python
import numpy as np

A = np.array([[1.0, 1.0],
              [1.0, 1.0001]])
b = np.array([2.0, 2.0001])
print(np.linalg.solve(A, b))
b2 = np.array([2.0, 2.0002])            # change of 0.0001 in one number
print(np.linalg.solve(A, b2))
print(round(np.linalg.cond(A)))
print(round(np.linalg.cond(np.array([[2.0, 0.0], [0.0, 1.0]])), 1))
```

```text
[1. 1.]
[0. 2.]
40002
2.0
```

Changing one number in b by 0.0001 moved the solution from (1, 1) to (0, 2)! Geometrically, the two lines are almost parallel, so a tiny shift moves their crossing point a long way. This matrix is **ill-conditioned**.

The **condition number** (`np.linalg.cond`) measures this sensitivity. Roughly, relative errors in the input can be multiplied by up to the condition number in the output. Here it's about 40,000; for the simple scaling matrix it's 2. A useful rule of thumb: with a condition number around 10ᵏ, you can lose about k digits of accuracy. Since floats carry about 16 digits, condition numbers of 10¹² and above mean the answer may have very few correct digits, even though NumPy reports no error.

Where ill-conditioning comes from in practice: nearly duplicate data columns (two features that measure almost the same thing), features on wildly different scales, and nearly singular systems.

## Safer methods

- **Solve, don't invert:** `np.linalg.solve(A, b)` instead of `inv(A) @ b` (lesson 3.3).
- **Use `lstsq` for fitting**, not the normal equations by hand: forming AᵀA **squares** the condition number, so a problem with condition 10⁶ becomes 10¹².
- **Scale your features** so they're of similar size before fitting or computing distances.
- **Use `eigh` for symmetric matrices** (lesson 5.1): it's designed for them and more reliable.
- **Check results:** compute the residual `A @ x - b` and look at its size.

## Speed: vectorise

NumPy is fast when the work happens inside its compiled routines, and slow when you loop over elements in Python:

```python
import time
import numpy as np

n = 1_000_000
a = np.arange(n, dtype=float)
b = np.ones(n)

start = time.perf_counter()
total = 0.0
for i in range(n):
    total += a[i] * b[i]
loop_time = time.perf_counter() - start

start = time.perf_counter()
fast = a @ b
vector_time = time.perf_counter() - start

print(total == fast)
print(loop_time > 20 * vector_time)
```

```text
True
True
```

Both give the same dot product of a million numbers, but the loop is far slower; on the computer used for this course it was well over 20 times slower (exact timings vary by machine, which is why the code prints a comparison rather than the times). Writing code with whole-array operations (`@`, `+`, `.sum()`, `axis=...`) instead of loops is called **vectorisation**, and it's the single most important speed habit in numerical Python. Matrix multiplication with `@` also uses highly optimised libraries (BLAS), which can use several processor cores at once.

(`total == fast` is `True` here because all the numbers are whole and small enough to be exact. In general, use `np.isclose`.)

## Common mistakes

- **Testing floats with `==`.** Use `np.isclose` and `np.allclose`.
- **Ignoring warnings and huge condition numbers.** A silent wrong answer is worse than an error.
- **Normal equations for real data fitting.** Use `lstsq`.
- **Python loops over array elements.** Vectorise.
- **Unscaled features.** Rescale before solving, fitting or computing distances.

## Try it

1. Why might `assert np.linalg.det(A) == 10` fail even if the determinant is "really" 10?
2. A matrix has condition number 10¹⁴. How many correct digits can you expect in the solution, roughly?
3. Rewrite this loop as one NumPy expression: `s = 0` then `for i in range(len(x)): s += (x[i] - y[i]) ** 2`.

Possible answers: 1. Floating-point rounding might give 10.000000000000002; use `np.isclose`. 2. About 16 − 14 = 2. 3. `s = np.sum((x - y) ** 2)`, or `((x - y) ** 2).sum()`.

## Summary

- Floats carry about 16 significant digits; compare computed results with `np.isclose` / `np.allclose`.
- The condition number measures sensitivity; around 10ᵏ means losing about k digits. Nearly parallel equations and duplicate or badly scaled features cause it.
- Prefer `solve`, `lstsq` and `eigh`; scale features; check residuals.
- Vectorise: whole-array NumPy operations are many times faster than Python loops.

## Key terms

- **Floating-point number:** A number stored with limited precision in binary.
- **Rounding error:** The small difference between a computed and an exact value.
- **Condition number:** A measure of how much a problem's answer can change when its input changes slightly.
- **Ill-conditioned:** Very sensitive to small changes in the input.
- **Vectorisation:** Writing numerical code as whole-array operations instead of loops.
