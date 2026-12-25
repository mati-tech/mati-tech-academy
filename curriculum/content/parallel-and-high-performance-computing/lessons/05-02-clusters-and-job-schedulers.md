---
title: Clusters and job schedulers
module: 5
position: 2
minutes: 35
objectives:
  - Describe cluster architecture
  - Write Slurm job scripts
  - Use modules, containers and job arrays
skills: [distributed-hpc-computing]
sources:
  - title: "Slurm documentation: sbatch"
    url: https://slurm.schedmd.com/sbatch.html
  - title: "Lmod: environment modules"
    url: https://lmod.readthedocs.io/
  - title: "Apptainer (Singularity) documentation"
    url: https://apptainer.org/docs/
---

## Why this matters

University and national HPC centres, and companies doing simulation or AI, run shared clusters with hundreds or thousands of nodes. You don't log in to a compute node and run things directly: you submit **jobs** to a **scheduler** that queues them, allocates nodes and enforces fair sharing. Knowing how clusters are organised and how to write good job scripts is what turns parallel code into results, and avoids wasting your allocation or annoying other users.

## Cluster architecture

- **Login nodes**: where you connect (SSH), edit, compile and submit; never run heavy computations here.
- **Compute nodes**: many identical servers (CPU nodes, GPU nodes, large-memory nodes), grouped into **partitions** (queues).
- **Interconnect**: InfiniBand or high-speed Ethernet (Slingshot, RoCE) for MPI.
- **Storage**: home directories (small, backed up), project space, a **parallel file system** for scratch (Lustre, GPFS/Spectrum Scale, BeeGFS: fast, large, often not backed up and purged), and node-local SSDs.
- **Software**: environment **modules** (`module load gcc openmpi`), Spack-built stacks, and containers (**Apptainer/Singularity**, which run unprivileged and work with MPI and GPUs).

## Slurm job scripts

```text
#!/bin/bash
#SBATCH --job-name=heat3d
#SBATCH --partition=compute
#SBATCH --nodes=4
#SBATCH --ntasks-per-node=8          # 8 MPI ranks per node
#SBATCH --cpus-per-task=16           # 16 OpenMP threads per rank
#SBATCH --time=02:00:00              # wall-time limit (hh:mm:ss)
#SBATCH --mem=0                      # all memory on each node
#SBATCH --output=logs/%x-%j.out      # job name and job id
#SBATCH --account=proj1234

module purge
module load gcc/13 openmpi/5 hdf5/1.14
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
export OMP_PROC_BIND=close OMP_PLACES=cores
srun ./heat3d --grid 4096 --steps 20000 --checkpoint-every 1000
```

Submit with `sbatch job.sh`; watch with `squeue -u $USER`; cancel with `scancel <jobid>`; check usage with `sacct -j <jobid> --format=JobID,Elapsed,MaxRSS,CPUTime,State`. Interactive testing: `salloc` or `srun --pty bash` on a small allocation. GPU jobs request `--gpus-per-node=4` (or `--gres=gpu:4`).

## Job arrays for parameter sweeps

Many independent runs (embarrassingly parallel) should be a **job array**, not thousands of separate submissions:

```python
import itertools, json, pathlib
params = list(itertools.product([0.1, 0.2, 0.4, 0.8], [100, 200, 400], [1, 2, 3, 4, 5]))   # viscosity, resolution, seed
pathlib.Path("/tmp/sweep").mkdir(exist_ok=True)
pathlib.Path("/tmp/sweep/params.json").write_text(json.dumps(params))
script = f"""#!/bin/bash
#SBATCH --job-name=sweep
#SBATCH --array=0-{len(params) - 1}%20
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:30:00
#SBATCH --output=logs/sweep-%A_%a.out
module load python/3.12
python run_case.py --params params.json --index $SLURM_ARRAY_TASK_ID
"""
pathlib.Path("/tmp/sweep/sweep.sh").write_text(script)
print(script)
core_hours = len(params) * 4 * 0.5
print(f"{len(params)} cases, at most 20 running at once; worst-case budget {core_hours:.0f} core-hours")
```

```text
#!/bin/bash
#SBATCH --job-name=sweep
#SBATCH --array=0-59%20
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:30:00
#SBATCH --output=logs/sweep-%A_%a.out
module load python/3.12
python run_case.py --params params.json --index $SLURM_ARRAY_TASK_ID

60 cases, at most 20 running at once; worst-case budget 120 core-hours
```

`%20` limits concurrent tasks so you don't flood the queue; each task picks its parameters by index. For very many short tasks, bundle several per array element or use workflow tools (Snakemake, Nextflow, Parsl).

## Being a good cluster citizen

- Request realistic resources: overestimated time and memory delay your jobs (the scheduler can't backfill them) and waste allocation.
- Test small first; check scaling before requesting hundreds of nodes (lesson 4.3).
- Use scratch for big temporary data; clean up; don't run heavy work on login nodes.
- Checkpoint long jobs (lesson 5.3) so failures and wall-time limits don't lose days of work.

## Common mistakes

- **Running computations on login nodes.**
- **Wrong rank and thread layout** (oversubscribed cores, unpinned threads).
- **Forgetting module loads** so the job uses different libraries than the build.
- **Thousands of separate jobs** instead of an array.
- **No checkpointing** for multi-day jobs.

## Try it

Your MPI + OpenMP code should run with 2 ranks per node (one per socket), 32 threads per rank, on 16 nodes for 6 hours. Write the key `#SBATCH` lines and launch command.

Possible answer: `--nodes=16`, `--ntasks-per-node=2`, `--cpus-per-task=32`, `--time=06:00:00`; in the script `export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK`, `export OMP_PROC_BIND=close OMP_PLACES=cores`, then `srun --cpu-bind=cores ./app`. Check with a short test run that each rank's threads stay on its socket.

## Summary

- Clusters have login and compute nodes in partitions, fast interconnects, tiered storage including parallel file systems, and modules or containers for software.
- Slurm scripts request nodes, tasks, threads, time and memory; `srun` launches parallel programs; job arrays handle parameter sweeps.
- Request realistic resources, test small, use scratch properly and checkpoint long jobs.

## Key terms

- **Login node / compute node:** Where users connect / where jobs run.
- **Partition:** A group of nodes with shared limits (a queue).
- **Slurm:** A widely used HPC job scheduler.
- **Job array:** Many similar jobs submitted as one.
- **Environment modules:** Tools that load software versions into the environment.
- **Apptainer:** A container system designed for HPC.
