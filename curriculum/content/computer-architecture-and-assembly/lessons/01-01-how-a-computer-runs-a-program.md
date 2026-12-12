---
title: How a computer runs a program
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe the main parts of a computer and how they connect
  - Explain the stored-program idea
  - Follow the fetch–decode–execute cycle step by step
  - Explain why architecture knowledge helps programmers
skills: [cpu-architecture]
sources:
  - title: "Bryant and O'Hallaron: Computer Systems, A Programmer's Perspective"
    url: https://csapp.cs.cmu.edu/
  - title: "Intel 64 and IA-32 Architectures Software Developer's Manuals"
    url: https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html
---

## Why this matters

When you write `x = a + b` in C or Python, something physical happens: electrical signals move numbers between memory and the processor, and transistors add them. Understanding that machinery explains things that otherwise look like magic: why some loops are ten times faster than others, why integers overflow, how a buffer overflow lets attackers take control, and what the compiler does with your code. It's the foundation for systems, embedded, performance and security work.

## The main parts

- **CPU (central processing unit):** executes instructions. Contains **registers** (a few very fast storage slots), an **arithmetic logic unit (ALU)** that computes, and a **control unit** that decides what happens next.
- **Main memory (RAM):** a large array of bytes, each with an **address** (0, 1, 2, …). Holds both programs and data while they run.
- **Storage (SSD, disk):** keeps files when power is off; programs are loaded from it into memory to run.
- **Input/output devices:** keyboard, network card, display, accessed through device controllers.
- **Buses and interconnects:** carry addresses, data and control signals between them.

## The stored-program idea

In the **von Neumann** model, used by almost all general-purpose computers, **instructions are just numbers stored in memory**, alongside data. A program is a sequence of machine-code bytes; the CPU reads and executes them. (This is also why a bug that lets data be treated as code is so dangerous, lesson 6.2.)

## The fetch–decode–execute cycle

The CPU keeps the address of the next instruction in a register called the **program counter** (on x86-64, `rip`, the instruction pointer). Then it repeats, billions of times per second:

1. **Fetch:** read the instruction bytes at the address in `rip`.
2. **Decode:** work out what the instruction means ("add register B to register A").
3. **Execute:** do it, using the ALU, memory or I/O.
4. **Update:** advance `rip` to the next instruction, or to a new address for a jump or a function call.

For example, three instructions computing `total = a + b`:

```nasm
mov rax, [a]       ; load a from memory into register rax
add rax, [b]       ; add b to it
mov [total], rax   ; store the result in memory
```

Modern processors overlap and reorder these steps for speed (pipelines, lesson 5.2), but the result is always as if they ran one at a time in order.

## Clock speed is not the whole story

A 3 GHz processor's clock ticks 3 billion times a second. How much work happens depends on:

- how many instructions it completes per tick (modern cores can finish several);
- how often it waits for memory (a RAM access can cost hundreds of ticks, lesson 5.1);
- how many cores run in parallel.

That's why a well-written program can be many times faster than a careless one on the same machine.

## Levels of abstraction

```text
Python / Java / C source code
  → compiler or interpreter
Assembly language (human-readable instructions)
  → assembler
Machine code (bytes)
  → CPU microarchitecture (pipelines, caches)
  → logic gates → transistors
```

This course works down from C to assembly and machine code, then looks at the hardware ideas that make it fast.

## Common mistakes

- **Thinking memory is fast** because it's "random access": compared with registers, it's very slow.
- **Equating GHz with speed.**
- **Assuming instructions and data are different kinds of things** in memory: both are bytes.

## Try it

1. In your own words, what does the program counter hold, and what changes it besides moving to the next instruction?
2. Put these in order from fastest to slowest to access: SSD, register, RAM.

Possible answers: 1. The address of the next instruction to run; jumps, branches, function calls and returns (and interrupts) change it. 2. Register, RAM, SSD.

## Summary

- A computer has a CPU (registers, ALU, control), memory, storage and I/O, connected by buses.
- Programs are stored in memory as numbers, next to data.
- The CPU repeats fetch, decode, execute, update, using the program counter.
- Performance depends on instructions per cycle, memory waits and parallelism, not just clock speed.

## Key terms

- **CPU:** The processor that executes instructions.
- **Register:** A small, very fast storage location inside the CPU.
- **ALU:** Arithmetic logic unit.
- **Program counter (instruction pointer):** The register holding the next instruction's address.
- **Von Neumann architecture:** A design where programs and data share one memory.
