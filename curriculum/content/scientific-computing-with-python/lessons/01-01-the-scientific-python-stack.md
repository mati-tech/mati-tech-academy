---
title: The scientific Python stack
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe the roles of NumPy, SciPy and Matplotlib
  - Set up a reproducible environment
  - Structure a small computational project
skills: [numerical-python, reproducible-scientific-computing]
sources:
  - title: "NumPy: the absolute basics for beginners"
    url: https://numpy.org/doc/stable/user/absolute_beginners.html
  - title: "SciPy User Guide"
    url: https://docs.scipy.org/doc/scipy/tutorial/index.html
  - title: "Harris et al. (2020): Array programming with NumPy, Nature 585"
    url: https://www.nature.com/articles/s41586-020-2649-2
---

## Why this matters

Physicists simulate particles, engineers model heat flow and vibrations, biologists fit growth curves, economists run Monte Carlo risk models, and much of it is done in Python. The language itself is slow for number crunching, but the **scientific Python stack** puts fast compiled code (C, C++, Fortran, BLAS/LAPACK) behind a friendly interface. NumPy was used in the first image of a black hole and the detection of gravitational waves. Knowing what each library does and how to set up a project properly is the base for everything else in this course.

## The stack

| Library | Role |
|---|---|
| **NumPy** | N-dimensional arrays, vectorised maths, linear algebra basics, random numbers, FFT |
| **SciPy** | Numerical algorithms: optimisation, integration, ODEs, interpolation, signal processing, sparse matrices, statistics, special functions |
| **Matplotlib** | Plotting and publication figures |
| **pandas** | Tabular data (covered in its own course) |
| **SymPy** | Symbolic maths (exact derivatives, simplification) |
| **Numba, Cython** | Compiling Python loops to machine code |
| **Dask, mpi4py, Ray** | Parallel and distributed computing |
| **xarray, h5py, netCDF4** | Labelled multi-dimensional data and scientific file formats |
| **scikit-learn, PyTorch, JAX** | Machine learning and differentiable computing |

This course concentrates on NumPy, SciPy and Matplotlib, which almost everything else builds on.

## Why NumPy is fast

A Python list stores pointers to separate objects; a NumPy array stores raw numbers in one contiguous block of memory, with one data type. Operations run as compiled loops over that block:

```python
import time
import numpy as np

n = 2_000_000
xs = list(range(n))
arr = np.arange(n, dtype=np.float64)

t0 = time.perf_counter(); squares_list = [x * x for x in xs]; t1 = time.perf_counter()
squares_arr = arr * arr; t2 = time.perf_counter()

print(f"Python list comprehension: {t1 - t0:.3f} s")
print(f"NumPy vectorised:          {t2 - t1:.4f} s")
print(f"speed-up roughly {round((t1 - t0) / (t2 - t1), -1):.0f}x (varies by machine)")
print("same result:", np.array_equal(np.array(squares_list, dtype=np.float64), squares_arr))
print(f"memory: list of ints ~{n * 28 / 1e6:.0f} MB of objects + {n * 8 / 1e6:.0f} MB of pointers, array {arr.nbytes / 1e6:.0f} MB")
```

```text
Python list comprehension: 0.083 s
NumPy vectorised:          0.0079 s
speed-up roughly 10x (varies by machine)
same result: True
memory: list of ints ~56 MB of objects + 16 MB of pointers, array 16 MB
```

The exact speed-up depends on the machine and the operation: about 10× for this simple multiplication here, and often 100× or more for heavier element-wise maths or reductions, along with much less memory.

## A reproducible setup

Scientific results must be reproducible by others (and by you in six months). Start every project with:

- An isolated environment: `python -m venv .venv` and `pip install numpy scipy matplotlib pytest`, or **conda/mamba** environments, which also handle compiled dependencies.
- Pinned versions in `requirements.txt` or `environment.yml` (`pip freeze > requirements.txt`).
- Version control (Git) for code, small data and documents; large data stored elsewhere with checksums.
- Fixed random seeds where randomness is used (lesson 2.3).

A simple project layout:

```text
heat-study/
├── environment.yml        # or requirements.txt
├── README.md              # what, how to run, where data comes from
├── data/raw/              # never edited by hand
├── data/processed/
├── src/heatstudy/         # reusable functions (importable, tested)
├── scripts/run_simulation.py
├── notebooks/             # exploration
├── tests/                 # pytest tests with numerical tolerances
└── results/figures/
```

Keep exploration in notebooks and move code you rely on into functions in `src/` with tests (lesson 6.2).

Record versions in your results too:

```python
import platform, numpy, scipy, matplotlib
print("Python", platform.python_version(), "| NumPy", numpy.__version__, "| SciPy", scipy.__version__, "| Matplotlib", matplotlib.__version__)
```

```text
Python 3.13.18 | NumPy 2.5.3 | SciPy 1.18.1 | Matplotlib 3.11.2
```

## Common mistakes

- **Writing Python loops over millions of numbers** instead of vectorising.
- **Installing everything into the system Python**, so versions conflict.
- **Not recording versions and seeds**, making results impossible to reproduce.
- **One giant notebook** with out-of-order cells as the only record of a study.
- **Editing raw data by hand.**

## Try it

A colleague's simulation notebook gives different numbers on your laptop. List what you'd check.

Possible answer: library versions (NumPy, SciPy and others; ask for their environment file or `pip freeze`), random seeds (unseeded randomness gives different results every run), cell execution order in the notebook (rerun from top), input data (same files? checksums), platform differences (BLAS libraries, float precision, operating system), and whether results differ meaningfully or only in the last digits (floating-point, lesson 1.3).

## Summary

- NumPy provides fast arrays and vectorised maths; SciPy provides numerical algorithms; Matplotlib makes figures; many other tools build on them.
- NumPy is fast because arrays store typed numbers contiguously and operations run as compiled loops.
- Start projects with isolated, pinned environments, Git, a clear layout, recorded versions and seeds.

## Key terms

- **NumPy array (ndarray):** A typed, contiguous multi-dimensional array.
- **Vectorisation:** Expressing computations on whole arrays instead of loops.
- **Virtual environment:** An isolated set of installed packages.
- **Pinned versions:** Exact package versions recorded for reproducibility.
- **BLAS/LAPACK:** Optimised libraries for linear algebra used by NumPy and SciPy.
