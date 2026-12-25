---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan the parallelisation of a program
  - Show the course outcomes in a final quiz
skills: [parallel-programming, parallel-performance-analysis, distributed-hpc-computing]
sources:
  - title: "Victor Eijkhout: Introduction to High Performance Scientific Computing"
    url: https://theartofhpc.com/
  - title: "MPI Forum: MPI standard"
    url: https://www.mpi-forum.org/docs/
---

## You've reached the end

You can now make programs fast on parallel hardware: explain why parallelism became necessary and predict speed-up with Amdahl's and Gustafson's laws; reason about cores, SIMD, caches and bandwidth with the roofline model; time and profile code honestly; vectorise array code; use process pools in Python and OpenMP in C with reductions; find and avoid races, choosing private data over locks; exploit locality, block loops and avoid false sharing; balance load with schedules and tasks; write MPI programs with domain decomposition and halo exchange; apply map, reduce, scan and stencil patterns; model communication and strong and weak scaling; judge when GPUs pay off; run jobs on clusters with Slurm and job arrays; design parallel I/O and checkpoints; take a stencil code from Python to parallel C; and engineer performance reproducibly with energy and cost in mind.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Predict limits, understand hardware, measure honestly |
| 2. Shared memory | Vectorise, use processes and OpenMP |
| 3. Correctness and performance | Avoid races, exploit caches, balance load |
| 4. Distributed memory | Use MPI, parallel patterns and scaling models |
| 5. Accelerators and clusters | Use GPUs, schedulers and parallel I/O |
| 6. Putting it together | Parallelise a real code and report it reproducibly |

## Planning a parallelisation

For a program you want to speed up: What's the goal (time, throughput, problem size)? Is the serial code efficient (algorithm, vectorisation, libraries)? Where are the hotspots and what bounds them (compute, memory, communication, I/O)? What parallelism exists (data, task, pipeline) and which pattern fits? Shared memory, GPU or distributed? How will you verify correctness and measure scaling? What does Amdahl's law say about the serial parts you can't remove?

## Where to go next

- **Courses here:** Scientific Computing with Python, C Programming, C++ Programming, Computer Architecture and Assembly, Deep Learning, Linux Fundamentals, Containers with Docker.
- **Coming later:** Performance testing and tuning, Computer graphics and rendering, Data structures and algorithms.
- **Practice:** request a small allocation on a university or national HPC centre, take part in student cluster competitions, or contribute to an open-source scientific code.
- **Reading:** Eijkhout's *Introduction to High Performance Scientific Computing* and *Parallel Programming in MPI and OpenMP*, *Structured Parallel Programming* (McCool et al.), *Programming Massively Parallel Processors* (Hwu, Kirk, El Hajj).

## Key terms

- **Speed-up / efficiency:** Serial over parallel time / speed-up per processor.
- **Roofline:** Performance bound from compute peak and bandwidth.
- **OpenMP / MPI:** Shared-memory directives / distributed message passing.
- **Halo exchange:** Updating ghost cells from neighbours.
- **Strong / weak scaling:** Fixed total / fixed per-processor problem size.
