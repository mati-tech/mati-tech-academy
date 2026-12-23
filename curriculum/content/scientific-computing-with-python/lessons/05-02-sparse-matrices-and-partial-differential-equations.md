---
title: Sparse matrices and partial differential equations
module: 5
position: 2
minutes: 45
objectives:
  - Discretise a PDE with finite differences
  - Use sparse matrices and solvers
  - Check stability and convergence
skills: [numerical-methods, numerical-python]
sources:
  - title: "SciPy: sparse matrices (scipy.sparse) and sparse linear algebra"
    url: https://docs.scipy.org/doc/scipy/reference/sparse.html
  - title: "LeVeque: Finite Difference Methods for Ordinary and Partial Differential Equations (SIAM)"
    url: https://epubs.siam.org/doi/book/10.1137/1.9780898717839
  - title: "Wikipedia: Von Neumann stability analysis"
    url: https://en.wikipedia.org/wiki/Von_Neumann_stability_analysis
---

## Why this matters

Heat flowing through a wall, pollution spreading in a river, stress in a loaded bracket, the electric potential around a device, groundwater moving through soil: these are described by **partial differential equations** (PDEs). To solve them numerically, you replace derivatives with differences on a grid, which turns the PDE into a huge linear system, often millions of unknowns, where each equation involves only a few neighbours. **Sparse matrices** store and solve such systems efficiently; dense methods would run out of memory.

## Heat equation in 1D

∂u/∂t = α ∂²u/∂x² on a rod, with the ends held at 0 °C and an initial hot spot. The second derivative becomes (u[i−1] − 2u[i] + u[i+1]) / Δx². The simplest time-stepping (explicit **FTCS**) is only **stable** if r = αΔt/Δx² ≤ 1/2:

```python
import numpy as np

alpha, L, nx = 1e-4, 1.0, 51                     # thermal diffusivity (m²/s), rod length, grid points
x = np.linspace(0, L, nx); dx = x[1] - x[0]
u0 = np.where(np.abs(x - 0.5) < 0.1, 100.0, 0.0)

def explicit(dt, t_end):
    u = u0.copy(); r = alpha * dt / dx**2
    for _ in range(int(round(t_end / dt))):
        u[1:-1] = u[1:-1] + r * (u[:-2] - 2 * u[1:-1] + u[2:])
    return u, r

for dt in [1.0, 2.0, 2.2]:
    u, r = explicit(dt, 600)
    print(f"dt = {dt:3} s  r = {r:.2f}  max temperature after 600 s: {np.abs(u).max():12.3f} °C {'(unstable!)' if np.abs(u).max() > 100 else ''}")
```

```text
dt = 1.0 s  r = 0.25  max temperature after 600 s:       24.033 °C 
dt = 2.0 s  r = 0.50  max temperature after 600 s:       26.059 °C 
dt = 2.2 s  r = 0.55  max temperature after 600 s: 9594971053013390589952.000 °C (unstable!)
```

Just past the limit, rounding errors grow exponentially and the "temperature" explodes. **Implicit** methods (backward Euler, Crank–Nicolson) are stable for any time step, at the cost of solving a linear system each step, which is where sparse matrices come in.

## Implicit stepping with a sparse matrix

```python
import numpy as np
from scipy.sparse import diags, identity
from scipy.sparse.linalg import splu

alpha, L, nx = 1e-4, 1.0, 51
x = np.linspace(0, L, nx); dx = x[1] - x[0]
u0 = np.where(np.abs(x - 0.5) < 0.1, 100.0, 0.0)
n = nx - 2                                                          # interior points (ends fixed at 0)
lap = diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(n, n)) / dx**2       # sparse second-derivative matrix

def crank_nicolson(dt, t_end):
    A = (identity(n) - 0.5 * alpha * dt * lap).tocsc()
    B = (identity(n) + 0.5 * alpha * dt * lap).tocsr()
    lu = splu(A)                                                    # factor once, reuse every step
    u = u0[1:-1].copy()
    for _ in range(int(round(t_end / dt))):
        u = lu.solve(B @ u)
    return u

# Exact solution by Fourier series for comparison
def exact(t, terms=400):
    k = np.arange(1, terms + 1)
    bk = 2 * 100 * (np.cos(k * np.pi * 0.4) - np.cos(k * np.pi * 0.6)) / (k * np.pi)
    return (bk[:, None] * np.sin(k[:, None] * np.pi * x[None, 1:-1]) * np.exp(-alpha * (k[:, None] * np.pi) ** 2 * t)).sum(axis=0)

ref = exact(600)
for dt in [2.0, 10.0, 60.0]:
    u = crank_nicolson(dt, 600)
    print(f"Crank-Nicolson dt = {dt:5} s (r = {alpha * dt / dx**2:5.1f}): max error vs exact {np.abs(u - ref).max():.3f} °C")
print(f"matrix: {n}x{n}, stored nonzeros {lap.nnz} of {n * n} entries ({lap.nnz / n**2:.1%})")
```

```text
Crank-Nicolson dt =   2.0 s (r =   0.5): max error vs exact 2.115 °C
Crank-Nicolson dt =  10.0 s (r =   2.5): max error vs exact 2.115 °C
Crank-Nicolson dt =  60.0 s (r =  15.0): max error vs exact 14.359 °C
matrix: 49x49, stored nonzeros 145 of 2401 entries (6.0%)
```

Crank–Nicolson stays stable at r = 15, thirty times past the explicit limit; accuracy degrades with large steps, but gracefully rather than explosively. (The remaining error at small steps comes mostly from the grid spacing and the sharp-edged initial condition.)

## 2D problems and sparse solvers

A steady temperature in a square plate (Laplace's equation) on an N×N grid gives N² unknowns. Dense storage needs N⁴ numbers; sparse storage about 5N²:

```python
import time
import numpy as np
from scipy.sparse import diags, identity, kron
from scipy.sparse.linalg import spsolve, cg

def laplacian_2d(N):
    T = diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(N, N))
    return (kron(identity(N), T) + kron(T, identity(N))).tocsr()

for N in [50, 200, 400]:
    A = -laplacian_2d(N)                                       # symmetric positive definite
    b = np.zeros(N * N); b[:N] = 100.0                          # hot top edge enters through the right-hand side
    t0 = time.perf_counter(); u = spsolve(A.tocsc(), b); t1 = time.perf_counter()
    u_cg, info = cg(A, b, rtol=1e-8); t2 = time.perf_counter()
    dense_gb = (N * N) ** 2 * 8 / 1e9
    print(f"N={N:3}: {N * N:6} unknowns, nonzeros {A.nnz:7}, dense would need {dense_gb:8.2f} GB | "
          f"direct {t1 - t0:5.2f} s, CG {t2 - t1:5.2f} s, agree {np.allclose(u, u_cg, atol=1e-4)}, centre {u.reshape(N, N)[N // 2, N // 2]:.2f} °C")
```

```text
N= 50:   2500 unknowns, nonzeros   12300, dense would need     0.05 GB | direct  0.00 s, CG  0.00 s, agree True, centre 24.18 °C
N=200:  40000 unknowns, nonzeros  199200, dense would need    12.80 GB | direct  0.12 s, CG  0.13 s, agree True, centre 24.79 °C
N=400: 160000 unknowns, nonzeros  798400, dense would need   204.80 GB | direct  0.78 s, CG  1.20 s, agree True, centre 24.90 °C
```

At N = 400 a dense matrix would need about 200 GB; the sparse one fits easily. **Direct** sparse solvers (`spsolve`, `splu`) are robust for moderate sizes; **iterative** solvers (conjugate gradient `cg` for symmetric positive-definite systems, GMRES/BiCGSTAB otherwise), ideally with a **preconditioner**, scale to millions of unknowns. For complex geometries, **finite element** packages (FEniCS, scikit-fem) build these matrices for you. (The centre temperature approaches 25 °C as the grid is refined, matching the symmetry argument: by superposition each of the four edges contributes equally, and only one is at 100 °C.)

## Checking PDE solutions

- **Stability**: respect conditions like r ≤ 1/2 for explicit schemes (or the CFL condition for wave and advection problems), or use implicit methods.
- **Convergence**: halve Δx (and Δt) and check the solution changes by the expected factor (4× for second-order schemes).
- **Conservation and limits**: total heat should decay as boundary flux predicts; steady states should match known solutions.
- **Exact solutions** for test cases (like the Fourier series above), or the method of manufactured solutions.

## Common mistakes

- **Explicit time steps above the stability limit.**
- **Dense matrices** for grid problems.
- **Building sparse matrices element by element in loops** with inefficient formats (use `diags`, `kron`, or COO then convert to CSR/CSC).
- **No convergence study**, trusting one grid.
- **Boundary conditions applied inconsistently** between matrix and right-hand side.

## Try it

You simulate heat in a 3D block on a 100×100×100 grid. Estimate the matrix size and suggest a solution approach.

Possible answer: 10⁶ unknowns; a 7-point stencil gives about 7 × 10⁶ nonzeros (≈ 100 MB in CSR with indices), while a dense matrix would need 10¹² entries (8 TB), impossible. A direct sparse solver may struggle with fill-in in 3D, so use an iterative solver (conjugate gradient for the symmetric problem) with a good preconditioner (incomplete Cholesky or algebraic multigrid via PyAMG), implicit time stepping (Crank–Nicolson or backward Euler) to avoid the tiny explicit time step, and verify with a convergence study on coarser grids.

## Summary

- Finite differences turn PDEs into large sparse linear systems; explicit schemes need stability limits (r ≤ 1/2 for FTCS heat), implicit ones are unconditionally stable.
- Build sparse matrices with `diags`/`kron`, factor once with `splu` for repeated solves, and use iterative solvers with preconditioners for very large problems.
- Verify with exact solutions, convergence studies, conservation checks and consistent boundary conditions.

## Key terms

- **PDE:** Partial differential equation.
- **Finite differences:** Approximating derivatives with differences on a grid.
- **Stability condition:** A limit on time step for an explicit scheme.
- **Crank–Nicolson:** An implicit, second-order time-stepping scheme.
- **Sparse matrix:** A matrix stored by its nonzero entries.
- **Preconditioner:** A transformation that speeds up iterative solvers.
