---
title: Instruction set architectures
module: 2
position: 1
minutes: 25
objectives:
  - Explain what an instruction set architecture (ISA) is
  - Compare CISC and RISC design ideas
  - Place x86-64, Arm and RISC-V in today's computing landscape
  - Distinguish an ISA from a microarchitecture
skills: [cpu-architecture]
sources:
  - title: "RISC-V International: Specifications"
    url: https://riscv.org/specifications/
  - title: "Arm: Architecture reference documentation"
    url: https://developer.arm.com/documentation
  - title: "Intel 64 and IA-32 Architectures Software Developer's Manuals"
    url: https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html
---

## Why this matters

Why won't a Windows program for an Intel PC run on an Apple M-series Mac without translation, or on a Raspberry Pi? Because they use different **instruction sets**. The instruction set is the contract between software and hardware: it decides what compilers produce, what assembly looks like, and how portable binaries are.

## What an ISA defines

An **instruction set architecture (ISA)** specifies, for programmers and compilers:

- the **instructions** (add, load, store, jump, call…) and how they're encoded in bytes;
- the **registers** and their sizes;
- **data types** and how memory is addressed;
- how **interrupts**, privilege levels and memory protection work.

It does **not** say how the chip is built. Two processors with the same ISA (an Intel Core and an AMD Ryzen, both x86-64) can be designed completely differently and still run the same programs. That internal design is the **microarchitecture**: pipeline depth, cache sizes, how many instructions run in parallel.

## CISC and RISC

- **CISC** (complex instruction set computer), such as x86: many instructions, some doing a lot of work (an instruction can read memory, compute and write memory); **variable-length** encodings (1 to 15 bytes on x86-64).
- **RISC** (reduced instruction set computer), such as Arm, RISC-V and MIPS: fewer, simpler instructions; arithmetic only on registers, with separate **load** and **store** instructions for memory ("load–store architecture"); usually **fixed-length** 32-bit encodings, easier to decode quickly.

The difference has blurred: modern x86 processors translate complex instructions internally into simpler **micro-operations** and execute those RISC-style, while Arm has grown many instructions. Today, efficiency depends more on the microarchitecture and manufacturing than on the label.

## The main ISAs today

| ISA | Where you find it | Notes |
| --- | --- | --- |
| **x86-64** (AMD64, Intel 64) | Most PCs, laptops and servers | Backwards compatible to the 1970s 8086; used in this course |
| **Arm (AArch64, Arm Cortex-M)** | Phones, tablets, Apple Silicon Macs, many cloud servers, most microcontrollers | Licensed to many chip makers |
| **RISC-V** | Microcontrollers, embedded and research chips, increasingly elsewhere | Open standard: anyone can implement it without a licence fee |
| **AVR, PIC, others** | Small 8-bit microcontrollers (such as the Arduino Uno) | |

Compiled programs are tied to an ISA (and an operating system). Running across ISAs needs **recompiling**, **emulation** (QEMU) or **binary translation** (Apple's Rosetta 2 translates x86-64 code to Arm).

## Seeing the difference

The same C function compiled for two ISAs (simplified; you can see this yourself on Compiler Explorer, godbolt.org, by choosing different compilers):

```c
long add3(long a, long b, long c) { return a + b + c; }
```

x86-64 (gcc 13, Intel syntax, `-O2`):

```nasm
add rdi, rsi
lea rax, [rdi+rdx]
ret
```

(On Ubuntu you'll also see an `endbr64` instruction at the start of each function: a security marker for Intel's control-flow protection, lesson 6.2.)

AArch64 (gcc, `-O2`):

```text
add x0, x0, x1
add x0, x0, x2
ret
```

Different register names and instructions, same idea. Arguments arrive in registers (`rdi`, `rsi`, `rdx` on x86-64 Linux; `x0`, `x1`, `x2` on Arm), and the result goes back in a register (`rax`; `x0`). These rules are part of the **ABI** (application binary interface), lesson 4.1.

## Common mistakes

- **Confusing the ISA with a chip model**: "x86-64" covers Intel and AMD processors of many generations.
- **Thinking RISC means "less powerful"**: the fastest phones and many supercomputers use RISC designs.
- **Expecting a binary to run on another ISA** without recompiling or emulation.

## Try it

1. On Compiler Explorer, compile `int square(int x) { return x * x; }` with x86-64 gcc and with an Arm64 (AArch64) gcc at `-O2`. Write down the instructions you see.
2. Why can't a load–store architecture execute "add the value in memory to a register" as one instruction?

Possible answers: 1. x86-64 gcc 13: `imul edi, edi`, `mov eax, edi`, `ret` (other versions may order them differently). AArch64: `mul w0, w0, w0`, `ret`. 2. Because in a load–store design only load and store instructions access memory; you must first load the value into a register, then add registers.

## Summary

- An ISA is the software–hardware contract: instructions, registers, encoding, memory and privilege model.
- The microarchitecture is how a particular chip implements it.
- CISC (x86) has complex, variable-length instructions; RISC (Arm, RISC-V) has simple, load–store instructions; the line has blurred.
- Programs are compiled for one ISA; other ISAs need recompiling, emulation or translation.

## Key terms

- **ISA:** Instruction set architecture.
- **Microarchitecture:** The internal design of a processor implementing an ISA.
- **CISC / RISC:** Complex / reduced instruction set computer.
- **Load–store architecture:** Only load and store instructions access memory.
- **ABI:** Application binary interface: calling conventions and data layout rules.
