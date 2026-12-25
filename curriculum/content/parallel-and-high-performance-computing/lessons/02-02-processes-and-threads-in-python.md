---
title: Processes and threads in Python
module: 2
position: 2
minutes: 35
objectives:
  - Explain the GIL and when threads help
  - Use process pools for CPU-bound work
  - Reduce overheads of data transfer
skills: [parallel-programming]
sources:
  - title: "Python documentation: concurrent.futures"
    url: https://docs.python.org/3/library/concurrent.futures.html
  - title: "PEP 703: Making the Global Interpreter Lock optional"
    url: https://peps.python.org/pep-0703/
  - title: "Python documentation: multiprocessing.shared_memory"
    url: https://docs.python.org/3/library/multiprocessing.shared_memory.html
---

## Why this matters

Many scientific and data workloads are collections of independent tasks: simulate 500 parameter sets, process 10,000 images, fit a model per customer. Python can spread these across all cores with a few lines, but only if you understand the **Global Interpreter Lock (GIL)** and the costs of moving data between processes. Get it wrong and the "parallel" version is slower than the serial one.

## Threads, processes and the GIL

In standard CPython, the GIL lets only one thread execute Python bytecode at a time. So:

- **Threads** help for **I/O-bound** work (network requests, disk reads) and for code that releases the GIL (NumPy, many C extensions, compression libraries).
- **Processes** give true parallelism for **CPU-bound pure-Python** work, at the cost of separate memory and data serialisation (pickling).
- Python 3.13+ has an optional **free-threaded** build without the GIL (PEP 703); library support is growing, but most installations still have the GIL.

```python
import time, math, os
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def cpu_task(n):                     # pure-Python CPU-bound work
    s = 0.0
    for i in range(1, n): s += math.sqrt(i) * math.sin(i)
    return s

def io_task(_):                       # simulated I/O wait (e.g. a network call)
    time.sleep(0.2); return 1

def run(executor_cls, fn, args, workers):
    t0 = time.perf_counter()
    if executor_cls is None:
        list(map(fn, args))
    else:
        with executor_cls(max_workers=workers) as ex: list(ex.map(fn, args))
    return time.perf_counter() - t0

if __name__ == "__main__":
    cpu_args, io_args = [1_500_000] * 4, list(range(8))
    print(f"cores: {os.cpu_count()}")
    for label, fn, args in [("CPU-bound", cpu_task, cpu_args), ("I/O-bound", io_task, io_args)]:
        serial = run(None, fn, args, 1)
        threads = run(ThreadPoolExecutor, fn, args, 4 if fn is cpu_task else 8)
        procs = run(ProcessPoolExecutor, fn, args, 2)
        print(f"{label:9}  serial {serial:5.2f} s   threads {threads:5.2f} s   2 processes {procs:5.2f} s")
```

```text
cores: 2
CPU-bound  serial  0.43 s   threads  0.45 s   2 processes  0.24 s
I/O-bound  serial  1.60 s   threads  0.20 s   2 processes  0.81 s
```

For CPU-bound Python, threads don't help (they even add overhead), while processes use both cores. For I/O-bound work, threads overlap the waiting and finish in a fraction of the time. (On this 2-core machine, process speed-up can't exceed 2×; process start-up also costs time.)

## Reducing overheads

- **Task granularity**: each task should take much longer than the overhead (milliseconds at least); use `chunksize` in `map` for many small tasks.
- **Data transfer**: arguments and results are pickled; send indices or file names instead of big arrays, or use `multiprocessing.shared_memory` / memory-mapped files so workers read the same data without copying.
- **Start methods**: `fork` (fast on Linux, copy-on-write sharing of read-only data, but unsafe with threads), `spawn` (default on macOS and Windows, re-imports the module, so guard code with `if __name__ == "__main__":`).
- **Oversubscription**: NumPy with a multithreaded BLAS inside each of N processes can create N × cores threads; set `OMP_NUM_THREADS=1` (or similar) for worker processes.
- **Higher-level tools**: `joblib` (used by scikit-learn), Dask, Ray, and for clusters, MPI (module 4).

## Common mistakes

- **Threads for CPU-bound Python** under the GIL.
- **Tiny tasks** where overhead dominates.
- **Shipping large arrays** to workers for every task.
- **Missing the `__main__` guard** with the spawn start method.
- **Oversubscribing cores** with nested parallelism.

## Try it

You need to compute statistics for 2,000 CSV files (each 20 MB) on an 8-core machine. Threads or processes, and how would you structure it?

Possible answer: parsing and computing are CPU-heavy (pandas releases the GIL only in parts), so use a `ProcessPoolExecutor` with 8 workers (or 7, keeping one core free); pass file paths, not data; have each worker read its file, compute statistics and return a small result (a dictionary); combine results in the parent. Reading files overlaps naturally across processes; if disk is the bottleneck, measure and reduce workers.

## Summary

- The GIL stops threads from running Python bytecode in parallel: threads suit I/O-bound and GIL-releasing code; processes suit CPU-bound Python.
- Keep tasks coarse, transfer little data (shared memory, file paths), guard with `__main__`, and avoid oversubscription.
- joblib, Dask, Ray and MPI build on these ideas for bigger workloads.

## Key terms

- **GIL:** Global Interpreter Lock in CPython.
- **CPU-bound / I/O-bound:** Limited by computation / by waiting for input and output.
- **Process pool:** A set of worker processes that execute tasks.
- **Pickling:** Serialising Python objects to send between processes.
- **Oversubscription:** Running more threads than cores.
