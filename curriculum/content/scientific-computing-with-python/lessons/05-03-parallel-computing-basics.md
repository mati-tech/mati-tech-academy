---
title: Parallel computing basics
module: 5
position: 3
minutes: 35
objectives:
  - Run independent tasks in parallel
  - Understand speedup limits
  - Choose between processes, threads and clusters
skills: [numerical-python]
sources:
  - title: "Python docs: concurrent.futures"
    url: https://docs.python.org/3/library/concurrent.futures.html
  - title: "Dask documentation"
    url: https://docs.dask.org/
  - title: "Wikipedia: Amdahl's law"
    url: https://en.wikipedia.org/wiki/Amdahl%27s_law
---

## Why this matters

Laptops have 4–16 cores, workstations 64 or more, and university or company clusters thousands. Parameter sweeps, Monte Carlo runs and ensembles of simulations are often **embarrassingly parallel**: independent tasks that can run at the same time. Using all your cores can turn a day into a couple of hours. But parallelism has overheads and limits, and it multiplies bugs if the serial code isn't right first.

## Where parallelism already happens

NumPy and SciPy linear algebra already run on several cores through multithreaded BLAS (OpenBLAS, MKL); many operations release Python's **GIL** (global interpreter lock) so threads can run in parallel. Check before adding your own parallelism; oversubscribing (each of 8 processes using 8 BLAS threads on 8 cores) slows everything down. Control it with environment variables such as `OMP_NUM_THREADS=1`.

## Processes for independent tasks

Pure Python code is limited by the GIL, so CPU-bound Python work is parallelised with **processes**. A parameter sweep of a Monte Carlo simulation:

```python
import os, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp

def simulate(seed, n=3_000_000):
    """Estimate the mean distance between two random points in a unit cube (exact ≈ 0.6617)."""
    rng = np.random.default_rng(seed)
    total = 0.0
    for _ in range(6):                                   # chunks keep memory small
        a, b = rng.random((n // 6, 3)), rng.random((n // 6, 3))
        total += np.linalg.norm(a - b, axis=1).sum()
    return total / n

seeds = np.random.SeedSequence(2026).generate_state(8)   # 8 independent tasks with distinct seeds
os.environ["OMP_NUM_THREADS"] = "1"

t0 = time.perf_counter(); serial = [simulate(s) for s in seeds]; t_serial = time.perf_counter() - t0
workers = os.cpu_count()
t0 = time.perf_counter()
with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("fork")) as ex:
    parallel = list(ex.map(simulate, seeds))
t_par = time.perf_counter() - t0
print(f"cores available: {workers}")
print(f"serial {t_serial:.2f} s, parallel {t_par:.2f} s, speed-up {t_serial / t_par:.1f}x")
print("identical results:", np.allclose(serial, parallel), "| mean of estimates:", round(float(np.mean(parallel)), 4))
```

```text
cores available: 2
serial 0.92 s, parallel 0.69 s, speed-up 1.3x
identical results: True | mean of estimates: 0.6617
```

This machine has only two cores, so the best possible speed-up is 2×; the measured value is lower because of process start-up and data transfer. Points to notice: each task gets its **own seed** (lesson 2.3), so results are reproducible and identical in serial and parallel; tasks are big enough to outweigh overheads; and the function is defined at module level so worker processes can find it (on Windows and macOS, which start processes with *spawn*, put the pool code under `if __name__ == "__main__":`).

## Limits to speed-up

**Amdahl's law**: if a fraction s of the work is serial, the speed-up on p cores is at most 1 / (s + (1 − s)/p):

```python
for serial_fraction in [0.01, 0.05, 0.2]:
    row = [1 / (serial_fraction + (1 - serial_fraction) / p) for p in [4, 16, 64, 1024]]
    print(f"serial {serial_fraction:4.0%}: speed-up on 4/16/64/1024 cores = " + " / ".join(f"{x:5.1f}" for x in row)
          + f"   (limit {1 / serial_fraction:.0f}x)")
```

```text
serial   1%: speed-up on 4/16/64/1024 cores =   3.9 /  13.9 /  39.3 /  91.2   (limit 100x)
serial   5%: speed-up on 4/16/64/1024 cores =   3.5 /   9.1 /  15.4 /  19.6   (limit 20x)
serial  20%: speed-up on 4/16/64/1024 cores =   2.5 /   4.0 /   4.7 /   5.0   (limit 5x)
```

With 5% serial work, no number of cores gives more than 20×. Reduce the serial part (reading input, combining results) and communication. **Gustafson's law** is the optimistic counterpart: with more cores people usually solve bigger problems, where the parallel part grows.

## Choosing a tool

| Situation | Tool |
|---|---|
| Independent CPU-bound tasks on one machine | `concurrent.futures.ProcessPoolExecutor`, `multiprocessing`, `joblib` |
| I/O-bound tasks (downloads, file reads) | Threads (`ThreadPoolExecutor`) or `asyncio` |
| NumPy-heavy code releasing the GIL, or Numba `prange` | Threads |
| Arrays or dataframes larger than memory, task graphs | Dask |
| Many machines, tightly coupled simulations (domain decomposition) | MPI (`mpi4py`) on a cluster |
| Batch jobs on a cluster | A scheduler (Slurm, PBS) with job arrays |
| Massive data-parallel array maths | GPUs (CuPy, JAX, PyTorch) |

On clusters, parameter sweeps usually become **job arrays**: one script, run many times with different indices, each writing its own result file, combined afterwards.

## Common mistakes

- **Parallelising before profiling** and optimising the serial code.
- **Same seed in every worker**, producing identical "independent" results.
- **Tasks too small**, so overhead dominates.
- **Oversubscription** of cores by nested parallelism (processes × BLAS threads).
- **Shared mutable state** between workers, causing race conditions or silent errors.

## Try it

You need to run a simulation for 2,000 parameter combinations; each run takes 3 minutes on one core and uses 2 GB of memory. Your workstation has 16 cores and 64 GB of RAM, and the university cluster offers job arrays. Plan it.

Possible answer: serial time is 6,000 minutes (100 hours). On the workstation memory limits you to about 30 concurrent runs, so all 16 cores can be used: ~6.3 hours plus overhead, with `OMP_NUM_THREADS=1` per process. On the cluster, a Slurm job array of 2,000 tasks (or batches of 20 combinations per task to reduce scheduling overhead) could finish in well under an hour if enough nodes are free. Either way: test a few runs first, give each run its own seed and output file, record parameters with results, and make the combining step a separate script.

## Summary

- NumPy/SciPy may already use multiple cores; avoid oversubscription with thread limits.
- Use process pools for independent CPU-bound Python tasks, with independent seeds, large enough tasks and module-level functions.
- Amdahl's law caps speed-up by the serial fraction; choose threads, processes, Dask, MPI, cluster job arrays or GPUs to fit the problem.

## Key terms

- **Embarrassingly parallel:** Work split into independent tasks.
- **GIL:** Python's global interpreter lock, limiting threads running Python code.
- **Process pool:** A set of worker processes executing tasks.
- **Amdahl's law:** Speed-up limit due to serial work.
- **Oversubscription:** More active threads than cores.
- **Job array:** Many similar cluster jobs submitted together.
