---
title: Eigenvalues and decompositions
module: 2
position: 2
minutes: 40
objectives:
  - Compute eigenvalues and SVD
  - Apply them to vibrations, PCA and low-rank approximation
  - Choose the right decomposition
skills: [numerical-methods]
sources:
  - title: "SciPy: scipy.linalg.eigh"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.eigh.html
  - title: "NumPy: numpy.linalg.svd"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html
  - title: "Strang: Introduction to Linear Algebra (MIT OpenCourseWare 18.06)"
    url: https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/
---

## Why this matters

Eigenvalues tell you the natural frequencies at which a bridge or a building vibrates, the stability of a dynamical system, the energy levels of a quantum system, and the important directions in a dataset. The singular value decomposition (SVD) compresses images, removes noise, solves least squares robustly and underlies principal component analysis. These decompositions turn complicated matrices into simple, interpretable pieces.

## Eigenvalues: natural frequencies

Three masses connected by springs between two walls. Newton's law gives M ẍ = −K x; solutions x = v cos(ωt) satisfy the generalised eigenvalue problem K v = ω² M v:

```python
import numpy as np
from scipy.linalg import eigh

m = np.array([2.0, 1.0, 1.0])            # kg
k = np.array([400.0, 300.0, 300.0, 200.0])  # N/m, springs: wall-m1, m1-m2, m2-m3, m3-wall
K = np.array([[k[0] + k[1], -k[1], 0], [-k[1], k[1] + k[2], -k[2]], [0, -k[2], k[2] + k[3]]])
M = np.diag(m)

w2, modes = eigh(K, M)                    # symmetric generalised problem; eigenvalues ascending
freqs_hz = np.sqrt(w2) / (2 * np.pi)
for i, (f, v) in enumerate(zip(freqs_hz, modes.T), 1):
    shape = v / np.max(np.abs(v))
    print(f"mode {i}: {f:5.2f} Hz   shape {np.round(shape, 2)}")
print("modes are M-orthogonal:", np.allclose(modes.T @ M @ modes, np.eye(3)))
```

```text
mode 1:  1.87 Hz   shape [0.71 1.   0.83]
mode 2:  3.21 Hz   shape [ 0.8  -0.31 -1.  ]
mode 3:  4.79 Hz   shape [ 0.27 -1.    0.74]
modes are M-orthogonal: True
```

The lowest mode moves all masses together; higher modes have masses moving against each other. Engineers check that excitation frequencies (machines, footsteps, wind) stay away from these. For symmetric (Hermitian) matrices use `eigh` (faster, real eigenvalues, orthogonal eigenvectors); for general matrices `eig` (complex results possible); for large sparse problems `scipy.sparse.linalg.eigsh` finds a few eigenvalues.

## Stability of linear systems

For dx/dt = A x, the system is stable if all eigenvalues of A have negative real parts; complex eigenvalues mean oscillation:

```python
import numpy as np

for c in [0.5, 0.0, -0.2]:                           # damping coefficient of a mass-spring
    A = np.array([[0.0, 1.0], [-4.0, -c]])           # x'' + c x' + 4 x = 0
    ev = np.linalg.eigvals(A)
    verdict = "stable (decays)" if np.all(ev.real < 0) else ("marginal (oscillates forever)" if np.all(ev.real <= 1e-12) else "unstable (grows)")
    print(f"c={c:5}: eigenvalues {np.round(ev, 3)} -> {verdict}")
```

```text
c=  0.5: eigenvalues [-0.25+1.984j -0.25-1.984j] -> stable (decays)
c=  0.0: eigenvalues [ 0.+2.j -0.-2.j] -> marginal (oscillates forever)
c= -0.2: eigenvalues [0.1+1.997j 0.1-1.997j] -> unstable (grows)
```

## The SVD

Every matrix A (m × n) factors as A = U Σ Vᵀ, with orthogonal U and V and non-negative **singular values** in Σ, sorted from largest to smallest. Keeping the k largest gives the best rank-k approximation (Eckart–Young theorem). With a synthetic "image":

```python
import numpy as np

x = np.linspace(-1, 1, 200)
X, Y = np.meshgrid(x, x)
image = np.exp(-4 * (X**2 + Y**2)) + 0.5 * np.sin(6 * X) * np.cos(3 * Y) + 0.3 * (X > 0.3)
noisy = image + np.random.default_rng(3).normal(0, 0.1, image.shape)

U, s, Vt = np.linalg.svd(noisy, full_matrices=False)
print("largest singular values:", s[:8].round(1))
for k in [1, 3, 5, 10, 40]:
    approx = (U[:, :k] * s[:k]) @ Vt[:k]
    err_clean = np.linalg.norm(approx - image) / np.linalg.norm(image)
    storage = k * (U.shape[0] + Vt.shape[1] + 1) / image.size
    print(f"rank {k:2}: storage {storage:5.1%}, error vs clean image {err_clean:.3f}")
print(f"noisy image itself: error vs clean image {np.linalg.norm(noisy - image) / np.linalg.norm(image):.3f}")
```

```text
largest singular values: [79.  47.8  3.6  2.7  2.7  2.7  2.6  2.6]
rank  1: storage  1.0%, error vs clean image 0.517
rank  3: storage  3.0%, error vs clean image 0.039
rank  5: storage  5.0%, error vs clean image 0.057
rank 10: storage 10.0%, error vs clean image 0.085
rank 40: storage 40.1%, error vs clean image 0.157
noisy image itself: error vs clean image 0.216
```

Two singular values dominate (79 and 47.8), a third adds detail, and the rest sit at a flat noise floor around 2.7. A rank-3 approximation stores 3% of the numbers and is **much closer to the clean image than the noisy original** (error 0.039 against 0.216), because truncation threw away mostly noise. Every extra component beyond that adds back more noise than signal, so the error grows again by rank 10 and 40. The same idea powers PCA, recommender systems, and model reduction.

## PCA in brief

Principal component analysis centres the data and takes the SVD: the right singular vectors are the principal directions and s²/(n − 1) the variances along them. The fraction of variance explained by the first components tells you how many dimensions really matter.

## Which decomposition?

| Task | Use |
|---|---|
| Solve a general square system | LU (`solve`, `lu_factor`) |
| Symmetric positive-definite system | Cholesky (`cho_factor`), twice as fast |
| Least squares | QR or SVD (`lstsq`) |
| Rank, conditioning, compression, PCA | SVD |
| Vibrations, stability, quantum states | Eigenvalues (`eigh` for symmetric) |
| Very large sparse problems | Iterative methods (`scipy.sparse.linalg`) |

## Common mistakes

- **Using `eig` for symmetric matrices** (slower, may return tiny imaginary parts).
- **Forgetting the mass matrix** in vibration problems.
- **Not centring data** before PCA.
- **Assuming eigenvectors are unique** (any scalar multiple, and any basis for repeated eigenvalues, is valid).
- **Computing full SVDs of huge matrices** when only a few components are needed (use truncated/randomised methods).

## Try it

A footbridge model gives a lowest natural frequency of 1.9 Hz. Pedestrians walk at about 1.6–2.4 steps per second. Should engineers be concerned, and what could they change?

Possible answer: yes: the walking frequency range includes 1.9 Hz, so resonance is possible (as with London's Millennium Bridge in 2000, which swayed laterally under crowds). Options: stiffen the structure (raise K) or reduce mass to move the frequency away from the walking range, or add damping (tuned mass dampers) so resonant motion stays small; then recompute eigenvalues to verify.

## Summary

- Eigenvalues give natural frequencies (K v = ω² M v), stability (signs of real parts) and modes; use `eigh` for symmetric problems.
- The SVD A = U Σ Vᵀ gives the best low-rank approximations, separating structure from noise; PCA is an SVD of centred data.
- Match the decomposition to the task: LU, Cholesky, QR/SVD, eigen-decomposition or iterative sparse methods.

## Key terms

- **Eigenvalue / eigenvector:** λ and v with A v = λ v.
- **Generalised eigenproblem:** K v = λ M v.
- **Mode shape:** The pattern of motion at a natural frequency.
- **Singular value decomposition:** A = U Σ Vᵀ.
- **Low-rank approximation:** Keeping only the largest singular values.
- **PCA:** Principal component analysis.
