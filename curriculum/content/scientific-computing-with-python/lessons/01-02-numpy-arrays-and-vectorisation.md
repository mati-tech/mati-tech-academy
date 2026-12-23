---
title: NumPy arrays and vectorisation
module: 1
position: 2
minutes: 40
objectives:
  - Create, index and reshape arrays
  - Use broadcasting and vectorised operations
  - Avoid slow Python loops
skills: [numerical-python]
sources:
  - title: "NumPy user guide: broadcasting"
    url: https://numpy.org/doc/stable/user/basics.broadcasting.html
  - title: "NumPy user guide: indexing on ndarrays"
    url: https://numpy.org/doc/stable/user/basics.indexing.html
  - title: "NumPy user guide: copies and views"
    url: https://numpy.org/doc/stable/user/basics.copies.html
---

## Why this matters

Almost every scientific computation is "do this to a lot of numbers": convert units for a million measurements, compute distances between all pairs of particles, evaluate a function on a grid. Thinking in whole arrays rather than individual numbers makes code shorter, clearer and often a hundred times faster. It takes a little practice, mainly with **shapes**, **broadcasting** and **views**.

## Creating and shaping arrays

```python
import numpy as np

a = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
print("shape", a.shape, "ndim", a.ndim, "dtype", a.dtype, "size", a.size)
print("arange:", np.arange(0, 1, 0.25), "| linspace:", np.linspace(0, 1, 5))
print("zeros/ones/full:", np.zeros(3), np.ones((1, 2)), np.full(2, 7.5))
g = np.arange(12).reshape(3, 4)
print("reshaped:\n", g)
print("transpose shape:", g.T.shape, "| flattened:", g.ravel()[:6], "...")
print("column sums:", g.sum(axis=0), "| row means:", g.mean(axis=1))
```

```text
shape (2, 3) ndim 2 dtype float64 size 6
arange: [0.   0.25 0.5  0.75] | linspace: [0.   0.25 0.5  0.75 1.  ]
zeros/ones/full: [0. 0. 0.] [[1. 1.]] [7.5 7.5]
reshaped:
 [[ 0  1  2  3]
 [ 4  5  6  7]
 [ 8  9 10 11]]
transpose shape: (4, 3) | flattened: [0 1 2 3 4 5] ...
column sums: [12 15 18 21] | row means: [1.5 5.5 9.5]
```

`axis=0` reduces down the rows (one result per column), `axis=1` across columns (one per row). Prefer `linspace` over `arange` for floating-point grids, because `arange` with a float step may include or miss the endpoint due to rounding.

## Indexing, slicing and masks

```python
import numpy as np

temps = np.array([[21.3, 22.1, 35.8, 20.9],      # sensor rows, hourly columns
                  [19.8, -99.0, 20.4, 20.7],       # -99 marks a missing reading
                  [23.5, 24.0, 23.8, 24.2]])
print("row 0:", temps[0], "| column 2:", temps[:, 2], "| last element:", temps[-1, -1])
print("every other hour, all sensors:\n", temps[:, ::2])
valid = temps > -50                                # boolean mask
print("mean of valid readings:", temps[valid].mean().round(2))
clean = np.where(valid, temps, np.nan)             # replace missing with NaN
print("per-sensor mean ignoring NaN:", np.nanmean(clean, axis=1).round(2))
hot = np.argwhere(clean > 30)
print("readings above 30 °C at (sensor, hour):", hot.tolist())
```

```text
row 0: [21.3 22.1 35.8 20.9] | column 2: [35.8 20.4 23.8] | last element: 24.2
every other hour, all sensors:
 [[21.3 35.8]
 [19.8 20.4]
 [23.5 23.8]]
mean of valid readings: 23.32
per-sensor mean ignoring NaN: [25.02 20.3  23.88]
readings above 30 °C at (sensor, hour): [[0, 2]]
```

## Broadcasting

When shapes differ, NumPy **broadcasts**: dimensions of size 1 are stretched to match, aligning shapes from the right. This replaces many loops:

```python
import numpy as np

readings = np.array([[10.0, 20.0, 30.0], [11.0, 21.0, 31.0], [12.0, 22.0, 32.0], [13.0, 23.0, 33.0]])  # (4 samples, 3 channels)
offsets = np.array([0.5, -1.0, 2.0])                 # shape (3,): one calibration offset per channel
print("calibrated (4,3) - (3,):\n", readings - offsets)
standardised = (readings - readings.mean(axis=0)) / readings.std(axis=0)
print("per-channel standardised, column means:", standardised.mean(axis=0).round(12))

# all pairwise distances between points: (n,1,2) - (1,n,2) -> (n,n,2)
pts = np.array([[0.0, 0.0], [3.0, 4.0], [6.0, 8.0]])
d = np.sqrt(((pts[:, None, :] - pts[None, :, :]) ** 2).sum(axis=-1))
print("pairwise distances:\n", d)
try:
    readings + np.array([1.0, 2.0, 3.0, 4.0])        # (4,3) + (4,) doesn't align from the right
except ValueError as e:
    print("error:", e)
print("fix by making it a column (4,1):\n", readings + np.array([1.0, 2.0, 3.0, 4.0])[:, None])
```

```text
calibrated (4,3) - (3,):
 [[ 9.5 21.  28. ]
 [10.5 22.  29. ]
 [11.5 23.  30. ]
 [12.5 24.  31. ]]
per-channel standardised, column means: [0. 0. 0.]
pairwise distances:
 [[ 0.  5. 10.]
 [ 5.  0.  5.]
 [10.  5.  0.]]
error: operands could not be broadcast together with shapes (4,3) (4,) 
fix by making it a column (4,1):
 [[11. 21. 31.]
 [13. 23. 33.]
 [15. 25. 35.]
 [17. 27. 37.]]
```

## Views and copies

Slices are **views** sharing memory with the original; changing a view changes the original. Fancy indexing (with lists or masks) creates **copies**. Use `.copy()` when you need independence:

```python
import numpy as np

x = np.arange(6)
v = x[1:4]          # view
v[0] = 100
print("after changing the view, x =", x)
c = x[[1, 2, 3]]    # copy (fancy indexing)
c[0] = -1
print("after changing the copy,  x =", x)
print("shares memory:", np.shares_memory(x, v), np.shares_memory(x, c))
```

```text
after changing the view, x = [  0 100   2   3   4   5]
after changing the copy,  x = [  0 100   2   3   4   5]
shares memory: True False
```

## Replacing loops

A loop-based calculation and its vectorised version: the kinetic energy of many particles.

```python
import time
import numpy as np

rng = np.random.default_rng(0)
m = rng.uniform(1, 2, 500_000)                 # masses
v = rng.normal(0, 3, (500_000, 3))             # velocity vectors

t0 = time.perf_counter()
e_loop = 0.0
for i in range(len(m)):
    e_loop += 0.5 * m[i] * (v[i, 0] ** 2 + v[i, 1] ** 2 + v[i, 2] ** 2)
t1 = time.perf_counter()
e_vec = 0.5 * np.sum(m * np.einsum("ij,ij->i", v, v))
t2 = time.perf_counter()
print(f"loop {t1 - t0:.3f} s, vectorised {t2 - t1:.4f} s, relative difference {abs(e_loop - e_vec) / e_vec:.1e}")
```

```text
loop 0.508 s, vectorised 0.0087 s, relative difference 2.4e-14
```

The results agree to about 13 significant digits (the tiny difference comes from summing in a different order, lesson 1.3), and the vectorised version is much faster. Useful vectorised tools: ufuncs (`np.exp`, `np.sqrt`), reductions (`sum`, `mean`, `max` with `axis`), `np.where`, `np.cumsum`, `np.diff`, `np.einsum`, sorting and searching (`np.sort`, `np.searchsorted`), and boolean masks.

## Common mistakes

- **Shape confusion**: `(n,)` vs `(n,1)` vs `(1,n)`; print `.shape` often.
- **Unexpected broadcasting** producing a huge `(n, n)` array by accident.
- **Modifying a view** and silently changing the original data.
- **Integer arrays** where floats were intended (`np.array([1, 2]) / 2` is fine, but assigning 0.5 into an int array truncates).
- **Appending in a loop** (`np.append` copies every time); preallocate or build a list and convert once.

## Try it

You have positions of 10,000 particles as an array `p` of shape (10000, 3). Compute the distance of each particle from the centre of mass, without loops.

Possible answer: `com = p.mean(axis=0)` (shape (3,)); `dist = np.linalg.norm(p - com, axis=1)` (broadcasting (10000,3) − (3,), then norm along axis 1, giving shape (10000,)). With masses `m` of shape (10000,), use `com = (m[:, None] * p).sum(axis=0) / m.sum()`.

## Summary

- Arrays have a shape, dtype and number of dimensions; reshape, transpose and reduce along axes.
- Index with slices, boolean masks and `np.where`; handle missing values with NaN-aware functions.
- Broadcasting aligns shapes from the right and stretches size-1 dimensions; slices are views, fancy indexing makes copies; replace loops with vectorised operations.

## Key terms

- **Shape:** The size of each dimension of an array.
- **Axis:** The dimension along which an operation is applied.
- **Broadcasting:** Automatic expansion of arrays with compatible shapes.
- **View:** An array sharing data with another array.
- **Boolean mask:** An array of True/False used to select elements.
- **ufunc:** A NumPy function applied element-wise.
