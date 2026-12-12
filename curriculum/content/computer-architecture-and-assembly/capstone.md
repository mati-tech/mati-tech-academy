---
title: "Capstone: from C to assembly and back, measured"
kind: capstone
submit: [link, text]
points: 100
minutes: 900
---

## The brief

Build a small library of performance-sensitive functions in both C and x86-64 assembly, test them thoroughly, measure them scientifically, and explain the results with what you've learned about processors, caches and compilers. The result is a portfolio project for systems, embedded, performance and security roles.

## Choose a theme

Pick one, with at least four functions:

- **String and memory routines:** `my_memcpy`, `my_memset`, `my_strlen`, `my_strchr`, `my_memcmp`;
- **Number crunching:** dot product of float arrays, sum, min/max, histogram of bytes, prefix sums;
- **Checksums and hashing:** CRC-32 (bitwise and table-driven), Adler-32, FNV-1a, a simple bit-population count;
- **Your own proposal** of similar size (agree it with your teacher if unsure).

## Requirements

1. **Reference C implementation** of every function, clear and correct.
2. **Assembly implementation** of every function in NASM, following the System V AMD64 convention, PIE-compatible, with a non-executable stack note. At least one function must use **SIMD** instructions (SSE or AVX) and handle lengths that aren't multiples of the vector width; at least one must be written without branches in its inner loop where that makes sense.
3. **Tests:** a C test program (or a framework) with edge cases (empty input, length 1, unaligned pointers, maximum values, random inputs compared against the C version), run under AddressSanitizer for the C side.
4. **Benchmarks:** compare C at `-O0`, `-O2` and `-O3` (with and without `-march=native`) against your assembly, for at least three input sizes (fitting in L1, in L3, and much larger than the caches). Repeat measurements, report medians, and describe your method (timer, warm-up, preventing dead-code elimination).
5. **Analysis:** read the compiler's `-O3` output for at least two functions and compare it with yours. Explain the results using caches, branch prediction, SIMD width and instruction counts. Be honest: if the compiler wins, explain why.
6. **Build automation:** a Makefile (or script) that builds, tests and benchmarks with one command.

## What to hand in

1. A link to a repository with the code, tests, benchmarks, build files and a README explaining how to run everything.
2. A report of 6–10 pages: design, calling-convention decisions, test strategy, benchmark method and results (tables or plots), the analysis, and a reflection on what you learned about writing fast and correct low-level code.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct C reference implementations | 10 |
| Correct, convention-following assembly, including SIMD and branch-free code | 25 |
| Thorough tests with edge cases and sanitizers | 15 |
| Sound benchmark method and results across sizes and optimisation levels | 20 |
| Analysis using architecture concepts and compiler output | 20 |
| Build automation, README and report quality | 10 |
