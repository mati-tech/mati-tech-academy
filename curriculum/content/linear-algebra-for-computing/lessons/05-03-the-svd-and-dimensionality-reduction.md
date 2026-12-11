---
title: The SVD and dimensionality reduction
module: 5
position: 3
minutes: 30
objectives:
  - Describe the singular value decomposition A = UΣVᵀ
  - Interpret singular values as the importance of each direction
  - Compress a matrix with a low-rank approximation and measure the error
  - Find the main direction in data with PCA
skills: [matrix-decompositions]
sources:
  - title: "NumPy documentation: numpy.linalg.svd"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html
  - title: "MIT OpenCourseWare 18.06 Linear Algebra (Gilbert Strang)"
    url: https://ocw.mit.edu/courses/mathematics/18-06-linear-algebra-spring-2010/pages/syllabus/
  - title: "scikit-learn: Principal component analysis (PCA)"
    url: https://scikit-learn.org/stable/modules/decomposition.html#pca
---

## Why this matters

The **singular value decomposition** (SVD) is often called the most useful result in applied linear algebra. It works for **any** matrix, square or not, and it splits the matrix into its most important directions, sorted by importance. That one idea powers image compression, noise removal, recommendation systems, search ("latent semantic analysis"), solving least squares reliably, and **PCA**, the standard way to reduce data with many columns to a few that matter.

## The decomposition

Every m × n matrix A can be written as

A = U Σ Vᵀ

- **V** contains orthonormal "input directions" (columns of V, rows of Vᵀ): perpendicular unit vectors.
- **Σ** (Sigma) is diagonal, holding the **singular values** σ₁ ≥ σ₂ ≥ … ≥ 0, sorted from largest to smallest.
- **U** contains orthonormal "output directions".

Geometrically: A rotates (Vᵀ), stretches along the axes (Σ), then rotates again (U). Every matrix is a rotation, a stretch and a rotation. The singular values say how much each direction is stretched, so they measure how **important** each direction is.

```python
import numpy as np

A = np.array([[3, 2, 2],
              [2, 3, -2]])
U, s, Vt = np.linalg.svd(A, full_matrices=False)
print(np.round(s, 4))
print(np.allclose(U @ np.diag(s) @ Vt, A))
```

```text
[5. 3.]
True
```

NumPy returns the singular values as a 1D array `s` (not as a matrix), so rebuilding A needs `np.diag(s)`. `full_matrices=False` gives the compact form, which is what you usually want. The number of non-zero singular values equals the **rank** of A.

## Low-rank approximation: compression

Write the SVD as a sum: A = σ₁u₁v₁ᵀ + σ₂u₂v₂ᵀ + … Each term is a simple "layer", and the layers are sorted by importance. Keeping only the first k layers gives the **best possible** approximation of A with rank k (a result known as the Eckart–Young theorem). If the singular values drop quickly, a few layers capture almost everything.

Here's a 60 × 80 greyscale "image" (soft waves plus a bright disc), compressed with the SVD:

```python
import numpy as np

# A 60x80 greyscale "image": soft waves plus a bright disc
y, x = np.mgrid[0:60, 0:80]
img = 120 + 50 * np.sin(x / 6) * np.cos(y / 9)
img[(x - 40) ** 2 + (y - 30) ** 2 < 15 ** 2] = 250

U, s, Vt = np.linalg.svd(img, full_matrices=False)
print(len(s), np.round(s[:4], 1))
for k in (1, 5, 10, 20):
    approx = U[:, :k] @ np.diag(s[:k]) @ Vt[:k, :]
    error = np.linalg.norm(img - approx) / np.linalg.norm(img)
    stored = k * (60 + 80 + 1)
    print(k, stored, round(error, 4))
print(60 * 80)
```

```text
60 [10022.3  2046.5   760.1   500. ]
1 141 0.2266
5 705 0.0481
10 1410 0.0091
20 2820 0.0
4800
```

- There are 60 singular values, but they fall fast: 10022, 2046, 760, 500…
- With k = 1 layer, the relative error is about 23%. With k = 5 it's under 5%; with 10, under 1%; with 20, too small to show at 4 decimal places.
- Storing k layers takes k × (60 + 80 + 1) numbers (a column of U, a row of Vᵀ and one singular value each). k = 10 needs 1,410 numbers instead of 4,800, under a third of the storage, with less than 1% error.

Real photos behave similarly (though their singular values fall more slowly). Formats like JPEG use different mathematics, but the principle, keeping the important components and dropping the rest, is the same.

## PCA: the main directions in data

**Principal component analysis** (PCA) applies the SVD to a data table (rows = examples, columns = features) after **centring** it (subtracting each column's mean). The rows of Vᵀ are the **principal components**: the directions in which the data varies most, in order. The squared singular values show how much of the total variation each direction explains.

```python
import numpy as np

rng = np.random.default_rng(1)
# 200 points spread mostly along one direction
t = rng.normal(size=200)
data = np.column_stack([t, 0.5 * t + 0.1 * rng.normal(size=200)])

centered = data - data.mean(axis=0)
U, s, Vt = np.linalg.svd(centered, full_matrices=False)
explained = s**2 / np.sum(s**2)
print(np.round(explained, 4))
print(np.round(np.abs(Vt[0]), 3))
reduced = centered @ Vt[0]            # 2 numbers per point -> 1
print(reduced.shape)
```

```text
[0.9941 0.0059]
[0.892 0.453]
(200,)
```

The first principal component explains 99.4% of the variation, and points along `[0.892, 0.453]`, roughly the direction `[2, 1]` the data was generated along (y ≈ 0.5x). Projecting every point onto it (`centered @ Vt[0]`) describes each point with **one** number instead of two, losing only 0.6% of the variation. (`np.abs` is there because, like eigenvectors, singular vectors can come out with either sign.)

With real data (hundreds of features, such as pixel values or survey answers), PCA can shrink the data to a handful of components for visualisation, faster models or noise removal. scikit-learn's `PCA` class does exactly this calculation; you'll use it in the Machine Learning Foundations course.

## Common mistakes

- **Forgetting to centre data before PCA.** Without subtracting the means, the first component mostly points at the mean.
- **Treating `s` as a matrix.** It's a 1D array; use `np.diag(s)` to rebuild.
- **Mixing up U and Vᵀ.** For data with rows = examples, the feature directions are the rows of Vᵀ.
- **Features on different scales.** PCA, like distances, is dominated by large-scale features; standardise first when units differ.

## Try it

1. A 100 × 50 matrix has singular values that are all zero after the 7th. What is its rank?
2. How many numbers does a rank-3 approximation of a 100 × 50 matrix store?
3. In a PCA, the explained ratios are 0.70, 0.20, 0.06, 0.04. How many components keep at least 90% of the variation?

Possible answers: 1. 7. 2. 3 × (100 + 50 + 1) = 453 instead of 5,000. 3. Two (0.70 + 0.20 = 0.90).

## Summary

- Every matrix factors as A = UΣVᵀ: rotation, stretch, rotation; the singular values (sorted, non-negative) measure each direction's importance, and their count of non-zeros is the rank.
- Keeping the top k layers gives the best rank-k approximation, the basis of SVD compression.
- PCA is the SVD of centred data: rows of Vᵀ are the principal components; squared singular values give the explained variation.

## Key terms

- **Singular value decomposition (SVD):** The factorisation A = UΣVᵀ of any matrix.
- **Singular value:** A non-negative number on the diagonal of Σ measuring the stretch along one direction.
- **Low-rank approximation:** An approximation of a matrix using only its largest singular values.
- **Principal component:** A direction of greatest variation in centred data.
- **Explained variance ratio:** The share of total variation captured by a component.
