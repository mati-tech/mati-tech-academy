---
title: Parallel I/O and data
module: 5
position: 3
minutes: 35
objectives:
  - Avoid I/O bottlenecks
  - Use HDF5 and chunked formats
  - Checkpoint long-running jobs
skills: [distributed-hpc-computing, parallel-performance-analysis]
sources:
  - title: "The HDF Group: HDF5 documentation"
    url: https://docs.hdfgroup.org/
  - title: "Lustre documentation: striping"
    url: https://doc.lustre.org/lustre_manual.xhtml
  - title: "Young (1974): A first order approximation to the optimum checkpoint interval"
    url: https://dl.acm.org/doi/10.1145/361147.361115
---

## Why this matters

A simulation that computes in an hour can spend another hour writing its output if I/O is done badly, and a single job writing millions of small files can slow the parallel file system for everyone on the cluster. Large runs also fail: nodes crash, jobs hit wall-time limits. Good I/O design (few large files in self-describing formats, written in parallel, with regular checkpoints) keeps the machine productive and your results safe.

## Why I/O becomes a bottleneck

- Parallel file systems (Lustre, GPFS) are fast for **large, contiguous** reads and writes spread across many storage servers, and slow for **metadata**-heavy work (creating, opening, listing many small files), which goes through a few metadata servers.
- One rank gathering and writing everything serialises I/O and needs that rank's memory to hold all data.
- One file per rank works at small scale but becomes millions of files at large scale.

The cost of many small writes is visible even on a local disk:

```python
import os, time, pathlib, shutil, numpy as np

base = pathlib.Path("/tmp/io_demo"); shutil.rmtree(base, ignore_errors=True); base.mkdir()
data = np.random.default_rng(0).random((5000, 200))           # 8 MB of results, 5,000 records

t0 = time.perf_counter()
(base / "many").mkdir()
for i, row in enumerate(data):
    np.save(base / "many" / f"rec_{i:05d}.npy", row)            # one tiny file per record
t_many = time.perf_counter() - t0

t0 = time.perf_counter()
np.save(base / "one.npy", data)                                # one file, one large write
t_one = time.perf_counter() - t0

t0 = time.perf_counter()
mm = np.lib.format.open_memmap(base / "chunked.npy", mode="w+", dtype=data.dtype, shape=data.shape)
for start in range(0, len(data), 500):                         # writers fill their own slices
    mm[start:start + 500] = data[start:start + 500]
mm.flush(); del mm
t_chunks = time.perf_counter() - t0
print(f"5,000 small files: {t_many:.3f} s")
print(f"one file:          {t_one:.3f} s  ({t_many / t_one:.0f}x faster)")
print(f"one file, 10 slices written independently: {t_chunks:.3f} s")
check = np.load(base / "chunked.npy")
print("slice-written file identical to data:", np.array_equal(check, data))
```

```text
5,000 small files: 0.119 s
one file:          0.002 s  (58x faster)
one file, 10 slices written independently: 0.008 s
slice-written file identical to data: True
```

On a parallel file system serving many users, the gap is larger still. The third approach mirrors parallel I/O: one shared file where each writer fills its own region at a known offset.

## Formats and libraries

- **HDF5** (and NetCDF-4, built on it): self-describing, hierarchical datasets with metadata, compression and **chunking**; **parallel HDF5** uses MPI-IO so all ranks write one file collectively. Standard in climate, physics and engineering.
- **ADIOS2**: high-performance I/O framework with staging and in-situ analysis.
- **MPI-IO**: the low-level layer (`MPI_File_write_at_all` for collective writes).
- **Zarr** and **Parquet**: chunked, cloud-friendly formats common in data science.
- Choose **chunk shapes** that match how data will be read (by time step? by region?).
- On Lustre, **striping** a large file over many storage targets (`lfs setstripe -c 16`) increases bandwidth.

## Checkpointing

Write the full state needed to restart periodically, and restart from the latest valid checkpoint:

- Choose an interval balancing overhead and lost work. Young's approximation: optimal interval ≈ √(2 × checkpoint cost × mean time between failures). For a 5-minute checkpoint and a 24-hour MTBF, that's about √(2 × 5 × 1440) ≈ 120 minutes.
- Write to a temporary name and **rename atomically** when complete, so a crash mid-write never corrupts the last good checkpoint; keep two generations.
- Include everything: fields, time step, random number generator states, parameters, code version.
- Use the same mechanism to work within wall-time limits: catch a warning signal (`#SBATCH --signal=USR1@300`) and checkpoint before the job is killed.

## Reducing I/O

Write only what you need: reduce in situ (compute statistics, slices or images during the run), lower output frequency, use compression (lossless, or error-bounded lossy compressors like SZ and ZFP for floating-point fields), and store in single precision where appropriate.

## Common mistakes

- **Millions of small files.**
- **Rank 0 writing everything.**
- **No checkpoints**, or checkpoints that overwrite the only good copy.
- **Chunk shapes that don't match access patterns.**
- **Keeping data on scratch** past purge dates without copying it to project storage.

## Try it

A 2,048-rank simulation writes one 50 MB file per rank every 10 steps for 10,000 steps. What's the problem and what would you change?

Possible answer: that's 2,048 × 1,000 = about 2 million files and 100 TB of output, overloading metadata servers and storage. Use parallel HDF5 or ADIOS2 with one file per output step (or a few), write less often or only needed variables, compute diagnostics in situ, compress, stripe files across storage targets, and separate checkpoints (infrequent, full state) from analysis output (frequent, reduced).

## Summary

- Parallel file systems favour few large, contiguous accesses; many small files and single-writer patterns become bottlenecks.
- Use self-describing parallel formats (HDF5, NetCDF, ADIOS2, Zarr) with sensible chunking and striping.
- Checkpoint at intervals balancing cost and failure rates, write atomically, keep generations, and reduce output in situ.

## Key terms

- **Parallel file system:** Storage spreading files across many servers (Lustre, GPFS).
- **Metadata server:** Handles file names, directories and attributes.
- **HDF5:** A hierarchical, self-describing data format.
- **Chunking:** Storing datasets in fixed-size blocks.
- **Striping:** Spreading a file across storage targets.
- **Checkpoint:** A saved state from which a run can restart.
