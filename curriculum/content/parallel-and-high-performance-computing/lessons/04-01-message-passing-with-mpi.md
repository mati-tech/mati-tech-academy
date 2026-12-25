---
title: Message passing with MPI
module: 4
position: 1
minutes: 45
objectives:
  - Explain ranks, communicators and messages
  - Use point-to-point and collective operations
  - Decompose domains with halo exchange
skills: [distributed-hpc-computing]
sources:
  - title: "MPI Forum: MPI standard"
    url: https://www.mpi-forum.org/docs/
  - title: "mpi4py documentation"
    url: https://mpi4py.readthedocs.io/
  - title: "LLNL HPC tutorials: Message Passing Interface (MPI)"
    url: https://hpc-tutorials.llnl.gov/mpi/
---

## Why this matters

When a problem doesn't fit in one machine's memory or needs more cores than a node has, the work must be spread over many nodes, each with its own memory. The **Message Passing Interface (MPI)** is the standard way to do this: nearly every large simulation code (climate, astrophysics, materials, CFD) runs on MPI, from small clusters to the largest supercomputers. MPI programs explicitly send data between processes, which gives control and scalability at the cost of more design work.

## The model

- Launch N copies of the same program (`mpirun -n 64 ./prog` or `srun`), each a **process** with a **rank** 0…N−1 in a **communicator** (`MPI_COMM_WORLD`).
- Each process owns part of the data; processes exchange data only by **messages**.
- **Point-to-point**: `Send`/`Recv` (blocking), `Isend`/`Irecv` + `Wait` (non-blocking), `Sendrecv` (paired exchange that avoids deadlock).
- **Collectives** involve all processes: `Bcast`, `Scatter`, `Gather`, `Reduce`, `Allreduce`, `Allgather`, `Alltoall`, `Barrier`.

Example with mpi4py (shown for reference; MPI isn't installed in this course's runtime, so this block isn't run here; run it with `mpirun -n 4 python pi_mpi.py`):

```python
from mpi4py import MPI
import numpy as np

comm = MPI.COMM_WORLD
rank, size = comm.Get_rank(), comm.Get_size()
n = 100_000_000
# each rank integrates its own slice of [0, 1)
i = np.arange(rank, n, size, dtype=np.float64)
local = np.sum(4.0 / (1.0 + ((i + 0.5) / n) ** 2)) / n
pi = comm.allreduce(local, op=MPI.SUM)           # every rank gets the total
if rank == 0:
    print(f"pi ~= {pi:.12f} computed by {size} ranks")
```

## Domain decomposition and halo exchange

For grid problems (heat diffusion, fluid flow), split the grid into blocks, one per rank. A stencil update at a block's edge needs neighbours' values, so each rank keeps **ghost (halo) cells** copied from its neighbours and exchanges them every step.

The structure is easiest to see by simulating it in one process: split a 1-D heat equation into four "ranks", exchange halos explicitly, and check that the result matches the undivided computation exactly:

```python
import numpy as np

n, ranks, steps, alpha = 400, 4, 500, 0.25
x = np.linspace(0, 1, n)
u0 = np.exp(-200 * (x - 0.3) ** 2)                  # initial temperature bump

def step_global(u):
    v = u.copy(); v[1:-1] = u[1:-1] + alpha * (u[2:] - 2 * u[1:-1] + u[:-2]); return v

# each "rank" stores its block plus one ghost cell on each side
blocks = np.array_split(u0, ranks)
local = [np.concatenate(([0.0], b, [0.0])) for b in blocks]
messages = 0
for _ in range(steps):
    # halo exchange: send my first/last interior cell to my left/right neighbour
    for r in range(ranks):
        if r > 0:         local[r][0] = local[r - 1][-2]; messages += 1
        if r < ranks - 1: local[r][-1] = local[r + 1][1]; messages += 1
    for r in range(ranks):
        u = local[r]; new = u.copy()
        lo = 2 if r == 0 else 1                      # global boundary cells stay fixed
        hi = len(u) - 2 if r == ranks - 1 else len(u) - 1
        new[lo:hi] = u[lo:hi] + alpha * (u[lo + 1:hi + 1] - 2 * u[lo:hi] + u[lo - 1:hi - 1])
        local[r] = new

u_ref = u0.copy()
for _ in range(steps): u_ref = step_global(u_ref)
u_dec = np.concatenate([b[1:-1] for b in local])
print(f"max difference decomposed vs global: {np.abs(u_dec - u_ref).max():.2e}")
print(f"messages sent: {messages} ({messages // steps} per step), each carrying 1 value")
print(f"interior cells per rank: {[len(b) for b in blocks]}")
```

```text
max difference decomposed vs global: 0.00e+00
messages sent: 3000 (6 per step), each carrying 1 value
interior cells per rank: [100, 100, 100, 100]
```

The decomposed computation is identical to the global one, which is the test every MPI code needs. In real MPI, each exchange is `comm.Sendrecv` (or non-blocking `Isend`/`Irecv`) with the neighbour ranks; in 2-D and 3-D the halos are faces of blocks, and MPI's **Cartesian topologies** (`Create_cart`, `Shift`) find neighbours.

## Avoiding deadlock

If every rank calls a blocking `Send` to its right neighbour before calling `Recv`, large messages can deadlock (each waits for the receiver). Use `Sendrecv`, non-blocking operations, or alternate the order by rank parity.

## Hybrid MPI + OpenMP

Modern nodes have dozens of cores; a common layout is one MPI rank per socket or NUMA domain with OpenMP threads inside, reducing the number of messages and memory for halos. GPU codes typically use one rank per GPU.

## Common mistakes

- **Deadlocks** from mismatched blocking sends and receives.
- **Forgetting halo updates** or updating them at the wrong time.
- **Rank 0 doing all the I/O** and becoming a bottleneck.
- **Too many small messages** (latency dominates, lesson 4.3).
- **Not testing against a serial reference.**

## Try it

A 2-D grid of 8,000 × 8,000 cells is split over 64 ranks as an 8 × 8 grid of blocks. How many cells does each rank own, and how many halo values does it exchange per step with a 5-point stencil?

Possible answer: each block is 1,000 × 1,000 = 1,000,000 cells. An interior block exchanges one row or column of 1,000 values with each of four neighbours: 4,000 values sent (and 4,000 received) per step, only 0.4% of its cells, so computation dominates communication.

## Summary

- MPI runs many processes (ranks) with separate memory that communicate by explicit messages: point-to-point and collectives.
- Domain decomposition gives each rank a block with ghost cells updated by halo exchange each step; verify against a serial reference.
- Avoid deadlocks with Sendrecv or non-blocking calls; combine MPI with OpenMP or GPUs inside nodes.

## Key terms

- **Rank:** A process's identifier in an MPI communicator.
- **Communicator:** A group of processes that can communicate.
- **Collective operation:** A communication involving all processes in a communicator.
- **Domain decomposition:** Splitting data among processes.
- **Halo (ghost) cells:** Copies of neighbouring processes' boundary data.
- **Hybrid parallelism:** Combining MPI with threads or GPUs.
