---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Trace one C function from source to transistors and back
  - Show the course outcomes in a final quiz
skills: [data-representation, cpu-architecture, assembly-programming]
sources:
  - title: "Bryant and O'Hallaron: Computer Systems, A Programmer's Perspective"
    url: https://csapp.cs.cmu.edu/
  - title: "System V AMD64 ABI"
    url: https://gitlab.com/x86-psABIs/x86-64-ABI
---

## You've reached the end

You started with "what is a computer?". Now you can read and write binary and two's complement, see how gates add numbers, compare instruction sets, read compiler output, write NASM programs and functions that interoperate with C, use the stack and calling convention correctly, explain caches, pipelines, SIMD, privilege levels and virtual memory, and recognise memory-safety risks and their defences.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Inside a computer | Describe the fetch–decode–execute cycle; convert bases; use two's complement; build adders from gates |
| 2. The processor | Compare ISAs; name registers and addressing modes; follow C through compiling, assembling and linking |
| 3. Assembly basics | Build NASM programs with system calls; use arithmetic and flags; write branches and loops |
| 4. Functions and memory | Use the stack and System V convention; mix assembly and C; process arrays and strings |
| 5. Performance | Write cache-friendly code; understand branch prediction; use floating point and SIMD correctly |
| 6. The system | Explain user/kernel mode, interrupts and virtual memory; apply machine-level security protections |

## One function, all the way down

`long sum(const long *a, long n)` from lesson 2.3:

1. **C source** → the compiler applies the System V ABI: `a` in `rdi`, `n` in `rsi`, result in `rax`.
2. **Assembly** → a loop with `add rdx, [rax]`, `add rax, 8`, `cmp`, `jne`: a pointer walking the array.
3. **Machine code** → a few dozen bytes in the `.text` section of an ELF file, mapped `r-xp` in a virtual address space.
4. **Execution** → the CPU fetches and decodes, predicts the loop branch correctly almost every time, and streams the array through its caches in 64-byte lines with prefetching.
5. **Arithmetic** → each `add` runs through adder circuits built from logic gates, setting ZF, SF, CF and OF.
6. **Faster** → at `-O3`, packed SIMD additions process several elements per instruction.
7. **Safer** → bounds come from `n`; a wrong `n` reads beyond the array, exactly the kind of bug sanitizers catch.

## Where to go next

- **Operating systems**: processes, scheduling, file systems (the free book "Operating Systems: Three Easy Pieces").
- **Compilers**: how source becomes optimised machine code.
- **Embedded systems**: assembly and registers on microcontrollers (our Embedded Systems Programming course).
- **Security**: reverse engineering and binary analysis, done legally and ethically.
- **Other ISAs**: Arm64 and RISC-V assembly, using QEMU.

## Common mistakes to avoid from now on

- Signed/unsigned confusion in comparisons and jumps.
- Unbalanced stacks and unsaved callee-saved registers.
- Ignoring alignment and PIE rules when calling C.
- Unfriendly memory access patterns and unmeasured "optimisations".
- Unbounded copies.

## Try it

Pick a short C function you wrote in the C course. Predict its `-O1` assembly on paper (registers for arguments, the loop structure), then compare with `gcc -O1 -S -masm=intel` or Compiler Explorer. Explain every difference.

## Summary

- Programs are bytes in memory executed by a pipelined CPU through caches, under the control of an operating system that uses privilege levels and virtual memory.
- Assembly makes these layers visible; the calling convention lets it cooperate with C.
- Performance and security both depend on understanding what the machine really does.

## Key terms

- **Abstraction layer:** A level of a system that hides the details of the levels below.
- **ABI:** The binary-level contract between compiled pieces of software.
