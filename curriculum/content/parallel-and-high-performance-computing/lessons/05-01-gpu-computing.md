---
title: GPU computing
module: 5
position: 1
minutes: 40
objectives:
  - Explain the GPU execution model
  - Write a simple CUDA-style kernel
  - Decide when GPUs help
skills: [distributed-hpc-computing]
sources:
  - title: "NVIDIA CUDA C++ Programming Guide"
    url: https://docs.nvidia.com/cuda/cuda-c-programming-guide/
  - title: "CuPy documentation"
    url: https://docs.cupy.dev/
  - title: "AMD ROCm / HIP documentation"
    url: https://rocm.docs.amd.com/
---

## Why this matters

Most of the computing power in today's top supercomputers comes from GPUs, and the AI boom runs on them. A single modern data-centre GPU delivers tens of double-precision teraflops (far more in lower precision for AI) and several terabytes per second of memory bandwidth, an order of magnitude beyond a CPU socket. For the right problems (dense linear algebra, stencils, particle simulations, image processing, deep learning) GPUs give 10–50× speed-ups per device. For the wrong ones they're slower than a CPU.

## The execution model

- A GPU has many **streaming multiprocessors (SMs)**, each running many lightweight threads.
- You launch a **kernel** over a **grid** of **thread blocks**; each block has up to 1,024 threads; each thread computes, for example, one array element.
- Threads run in groups of 32 (**warps** on NVIDIA; 32 or 64-wide **wavefronts** on AMD) executing the same instruction: **SIMT**. If threads in a warp take different branches (**divergence**), the branches run one after the other.
- **Memory hierarchy**: registers, **shared memory** per block (fast, programmer-managed), L2 cache, and global memory (HBM). Accesses by a warp to consecutive addresses are **coalesced** into few transactions; scattered accesses are slow.
- GPUs hide memory latency by switching between many warps, so they need **lots of parallelism** (tens of thousands of threads).
- The GPU has its own memory: data must move over **PCIe** (≈ 25–64 GB/s) or NVLink unless it already lives there.

A CUDA kernel for `y = a·x + y`:

```c
__global__ void axpy(int n, double a, const double *x, double *y) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;     // global thread index
    if (i < n) y[i] = a * x[i] + y[i];                 // guard: the grid may be larger than n
}
// host: copy x, y to the GPU, launch, copy y back
// axpy<<<(n + 255) / 256, 256>>>(n, a, d_x, d_y);
```

(No GPU is available in this course's runtime, so GPU code is shown but not run.) In Python, **CuPy** mirrors NumPy on the GPU (`cupy.asarray(x)`, then ordinary array expressions), **Numba** compiles `@cuda.jit` kernels, and PyTorch and JAX run array code on GPUs. Portable options: **HIP** (AMD, CUDA-like), **SYCL** (Intel and others), **OpenMP `target`** and **OpenACC** directives, and Kokkos.

## When does offloading pay off?

The transfer cost often decides. A simple model compares CPU time with GPU time including transfers:

```python
cpu_bw, gpu_bw, pcie_bw = 100e9, 2000e9, 25e9          # bytes per second
cpu_flops, gpu_flops = 1.0e12, 20e12                    # double-precision flops per second

def times(flops, bytes_moved, transfer_bytes, iterations=1):
    cpu = iterations * max(flops / cpu_flops, bytes_moved / cpu_bw)          # roofline-style bound
    gpu = transfer_bytes / pcie_bw + iterations * max(flops / gpu_flops, bytes_moved / gpu_bw)
    return cpu, gpu

n = 100_000_000                                         # 100 M doubles = 800 MB per array
cases = {
    "one axpy, data starts on CPU":                    (2 * n, 24 * n, 3 * 8 * n, 1),
    "1,000 axpy steps, data stays on GPU":             (2 * n, 24 * n, 3 * 8 * n, 1000),
    "matrix multiply 10,000 x 10,000":                 (2 * 10_000 ** 3, 3 * 8 * 10_000 ** 2, 3 * 8 * 10_000 ** 2, 1),
    "1,000 stencil steps on 512^3 grid":               (8 * 512 ** 3, 16 * 512 ** 3, 2 * 8 * 512 ** 3, 1000),
}
for name, (fl, by, tr, it) in cases.items():
    c, g = times(fl, by, tr, it)
    print(f"{name:38} CPU {c:9.3f} s  GPU {g:9.3f} s  -> {'GPU' if g < c else 'CPU'} wins ({max(c, g) / min(c, g):4.1f}x)")
```

```text
one axpy, data starts on CPU           CPU     0.024 s  GPU     0.097 s  -> CPU wins ( 4.1x)
1,000 axpy steps, data stays on GPU    CPU    24.000 s  GPU     1.296 s  -> GPU wins (18.5x)
matrix multiply 10,000 x 10,000        CPU     2.000 s  GPU     0.196 s  -> GPU wins (10.2x)
1,000 stencil steps on 512^3 grid      CPU    21.475 s  GPU     1.160 s  -> GPU wins (18.5x)
```

A single memory-bound operation on data that starts in CPU memory is slower on the GPU, because copying it over PCIe takes longer than the CPU needs to do the whole job. Keep data on the GPU across many operations (as simulation and AI codes do), or give the GPU compute-heavy work like matrix multiplication, and the advantage is large. The figures are rough illustrative values for a modern server and GPU; always measure.

## Writing efficient GPU code

- Keep data resident on the GPU; minimise host–device transfers.
- Launch enough threads; avoid tiny kernels (launch overhead ≈ microseconds) by fusing operations.
- Coalesce memory accesses (structure of arrays, contiguous indices per warp).
- Avoid divergence in hot code; use shared memory for reuse (tiling, as in lesson 3.2).
- Use libraries first: cuBLAS, cuFFT, cuSPARSE, cuDNN, Thrust/CUB, rocBLAS; profile with Nsight Systems/Compute or rocprof.

## Common mistakes

- **Moving data back and forth** every step.
- **Expecting GPUs to speed up branchy, serial code.**
- **Uncoalesced memory access** patterns.
- **Too little parallelism** to fill the GPU.
- **Ignoring precision**: consumer GPUs have much lower double-precision throughput than data-centre GPUs.

## Try it

A Monte Carlo simulation runs 10⁹ independent random walks of 1,000 steps each and outputs one number per walk. Is it a good GPU candidate, and how would you structure it?

Possible answer: excellent: massive independent parallelism, little data movement (only results return). One thread per walk (or a few walks per thread), each with its own random number generator state (cuRAND, Philox counter-based generators), computing in registers; reduce results on the GPU (sum, histogram) and copy back only the summary. Avoid divergence by keeping walk logic uniform, and process walks in batches if memory for results is limited.

## Summary

- GPUs run thousands of threads in SIMT warps with a memory hierarchy where coalescing, shared memory and enough parallelism matter.
- CUDA, HIP, SYCL, OpenMP/OpenACC directives and Python tools (CuPy, Numba, PyTorch, JAX) program them.
- Offload pays when data stays on the GPU or work is compute-heavy; transfers over PCIe can erase the advantage for one-off memory-bound operations.

## Key terms

- **Kernel:** A function executed by many GPU threads.
- **Thread block / grid:** Groups of threads and the set of blocks in a launch.
- **Warp:** A group of 32 threads executing together.
- **Divergence:** Threads in a warp taking different branches.
- **Coalescing:** Combining a warp's memory accesses into few transactions.
- **Shared memory:** Fast on-chip memory shared by a thread block.
