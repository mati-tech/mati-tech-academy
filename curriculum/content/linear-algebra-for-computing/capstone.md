---
title: "Capstone: a linear algebra toolkit and three applications"
kind: capstone
submit: [link, text]
points: 100
minutes: 720
---

## The brief

Build your own small linear algebra library in pure Python, prove it correct against NumPy with tests, and then use NumPy to solve three realistic problems from different fields: data fitting, graphics, and data compression. The result is a portfolio project that shows you understand the operations, not just the function names.

## Part 1: your own toolkit (pure Python, no NumPy)

Create `linalg_lite.py` with functions working on lists (vectors) and lists of lists (matrices):

1. `add(u, v)`, `scale(c, v)`, `dot(u, v)`, `norm(v)`, `cosine_similarity(u, v)`
2. `matmul(A, B)` and `transpose(A)`
3. `solve(A, b)` using **Gaussian elimination with back-substitution**, choosing the row with the largest absolute value in each column as the pivot ("partial pivoting")
4. `det(A)` for any square matrix (using elimination is easiest)

Every function must raise `ValueError` with a clear message for incompatible shapes, and `solve` must raise `ValueError` for a singular matrix (a pivot of essentially zero, below `1e-12` in absolute value).

## Part 2: tests

Write `test_linalg_lite.py` with **pytest** (from the Software Testing course, or see pytest's "Get started" guide). Include:

- at least **15** tests;
- comparisons with NumPy (`np.allclose`) on fixed examples, including non-square matrices for `matmul`;
- edge cases: zero vectors in `cosine_similarity`, incompatible shapes, a singular system, a system that needs pivoting (a zero in the top-left corner, such as [[0, 1], [1, 1]]);
- one test on a random 6 × 6 system with a fixed seed (`np.random.default_rng(42)`), checking that `A @ x ≈ b`.

## Part 3: three applications (NumPy allowed)

Write each as a script or notebook section with clear printed output.

**A. Fitting.** Collect or create a small dataset (15–40 rows) with two input features and one output, such as flat size, distance to the metro and rent; or study hours, sleep hours and test score. If you invent the data, say so and explain how you generated it. Fit a linear model with `np.linalg.lstsq`, report and interpret the coefficients, compute the RMSE, look at the residuals, and compare with a model that uses only one feature.

**B. Graphics.** Define a 2D shape with at least 6 corners. Using 3 × 3 homogeneous matrices, produce an animation-style sequence of at least 8 frames in which the shape rotates around **its own centre** while moving across the plane. Print the corner coordinates of the first and last frames, and plot all frames on one figure with matplotlib (save it as a PNG). Verify with the determinant that your rotation matrices don't change area.

**C. Compression.** Apply the SVD to a greyscale image (your own photo, or a generated one with at least three features). Plot the singular values. For four values of k, report the relative error and the storage percentage, and save a figure comparing the original with two approximations.

## Part 4: report

A `README.md` that explains, for a reader who knows Python but not linear algebra: what each part does, how to run the code and tests, and your results, with the figures embedded. Add a short section on numerical care: one place where floating-point rounding or conditioning mattered in your project, and how you handled it.

## What to hand in

- A link to a public GitHub repository with `linalg_lite.py`, the tests, the three applications, the figures, a `requirements.txt` (NumPy, matplotlib, pytest) and the `README.md`.
- As text: the output of `pytest -q`, and a short reflection (6–10 sentences): what you understood better by implementing the operations yourself, the hardest bug you met, and which application you found most interesting and why.

Use only images and data you have the right to use; don't include other people's photos or personal data.

## How it's graded

| Criterion | Points |
| --- | --- |
| Toolkit functions correct, with clear errors for invalid shapes | 15 |
| Gaussian elimination with partial pivoting; singular systems detected | 10 |
| At least 15 meaningful tests, including NumPy comparisons and the listed edge cases | 15 |
| A. Fitting: correct design matrix, interpreted coefficients, RMSE, residuals and comparison | 15 |
| B. Graphics: correct composed homogeneous matrices, rotation about the shape's centre, plot, determinant check | 15 |
| C. Compression: SVD, singular value plot, errors and storage for four k, comparison figure | 15 |
| README explains clearly to a newcomer, with results, figures and the numerical-care section | 10 |
| Repository quality and reflection | 5 |

## Hints

- Build and test the toolkit one function at a time; `dot` and `transpose` make `matmul` easier.
- For `solve`, work on a copy of A and b, and keep them as floats.
- Partial pivoting: before eliminating column j, swap in the row (from j downwards) with the largest `abs(A[i][j])`. Without it, [[0, 1], [1, 1]] fails, and small pivots amplify rounding errors.
- For the animation, build one matrix per frame: `translate(position) @ translate(c) @ rotate(angle) @ translate(-c)`, where c is the shape's centre.
- Commit after each part with a clear message.
