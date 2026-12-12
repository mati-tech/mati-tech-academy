---
title: "Registers, memory and addressing"
module: 2
position: 2
minutes: 30
objectives:
  - Name the x86-64 general-purpose registers and their sub-registers
  - Explain the special registers rip, rsp and rflags
  - Use x86-64 addressing modes, including base + index × scale + displacement
  - Choose operand sizes with byte, word, dword and qword
skills: [cpu-architecture, assembly-programming]
sources:
  - title: "Intel SDM Volume 1: Basic architecture (registers and addressing)"
    url: https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html
  - title: "NASM manual: Effective addresses"
    url: https://www.nasm.us/xdoc/2.16.03/html/nasmdoc3.html
---

## Why this matters

Assembly is mostly moving data between registers and memory and doing small operations on it. Before writing programs, you need the vocabulary: which registers exist, what their smaller parts are called, and how an instruction names a memory location. Reading compiler output and debugger screens depends on it.

## General-purpose registers

x86-64 has 16 general-purpose 64-bit registers. The first eight have historical names; the newer eight are numbered:

| 64-bit | 32-bit | 16-bit | 8-bit (low) | Typical use (Linux System V convention) |
| --- | --- | --- | --- | --- |
| `rax` | `eax` | `ax` | `al` | Return value; accumulator |
| `rbx` | `ebx` | `bx` | `bl` | Callee-saved |
| `rcx` | `ecx` | `cx` | `cl` | 4th argument; shift counts |
| `rdx` | `edx` | `dx` | `dl` | 3rd argument |
| `rsi` | `esi` | `si` | `sil` | 2nd argument |
| `rdi` | `edi` | `di` | `dil` | 1st argument |
| `rbp` | `ebp` | `bp` | `bpl` | Frame pointer (optional), callee-saved |
| `rsp` | `esp` | `sp` | `spl` | **Stack pointer** |
| `r8`–`r15` | `r8d`–`r15d` | `r8w`–`r15w` | `r8b`–`r15b` | 5th and 6th arguments (r8, r9); others scratch or callee-saved |

The smaller names refer to the **low part** of the same register: `al` is the lowest byte of `rax`. One important rule: **writing a 32-bit register clears the upper 32 bits** (`mov eax, 1` sets all of `rax` to 1), but writing an 8- or 16-bit part leaves the other bits unchanged.

## Special registers

- **`rip`**, the instruction pointer: address of the next instruction (lesson 1.1). You can't `mov` into it; jumps, calls and returns change it.
- **`rsp`**, the stack pointer: top of the stack (lesson 4.1).
- **`rflags`**: status flags set by arithmetic: **ZF** (zero), **SF** (sign), **CF** (carry), **OF** (overflow), and others. Conditional jumps read them (lesson 3.2).
- There are also 16 or more vector registers (`xmm0`–`xmm15`, `ymm`, `zmm`) for floating point and SIMD (lesson 5.3).

## Operands

Most instructions take a **destination** and a **source** (in Intel syntax, destination first):

```nasm
mov rax, 42          ; immediate (constant) → register
mov rbx, rax         ; register → register
mov rcx, [rbx]       ; memory → register: load the 8 bytes at the address in rbx
mov [rbx], rcx       ; register → memory: store
add rax, [rbx+8]     ; x86 can use a memory operand directly in arithmetic
```

At most **one** operand may be in memory: `mov [rax], [rbx]` is not allowed.

## Addressing modes

The general form of a memory address on x86-64 is:

**[base + index × scale + displacement]**

with scale = 1, 2, 4 or 8. This maps perfectly onto arrays:

```nasm
mov eax, [rdi]              ; *p
mov eax, [rdi + 4]          ; p[1] for a 4-byte int array
mov eax, [rdi + rcx*4]      ; p[i] with i in rcx
mov rax, [rbx + rcx*8 + 16] ; field at offset 16 in the i-th 8-byte element after a header
```

**RIP-relative** addressing (`[rel label]` in NASM) addresses data relative to the current instruction, which keeps code position-independent; you'll use it for global variables.

`lea` ("load effective address") computes an address **without** reading memory, so it's also used for arithmetic: `lea rax, [rdi + rdi*2]` computes rdi × 3.

## Sizes

When the size isn't clear from a register, say it:

```nasm
mov byte [rdi], 0        ; write 1 byte
mov word [rdi], 0        ; 2 bytes
mov dword [rdi], 0       ; 4 bytes
mov qword [rdi], 0       ; 8 bytes
movzx eax, byte [rdi]    ; load 1 byte, zero-extend to 32 (and so 64) bits
movsx rax, dword [rdi]   ; load 4 bytes, sign-extend to 64 bits (also written movsxd)
```

Zero extension is for unsigned values, sign extension for signed ones (lesson 1.2).

## Intel and AT&T syntax

This course uses **Intel syntax** (NASM, and `gcc -masm=intel`). Linux tools often default to **AT&T syntax**, which reverses the operand order and adds sigils: Intel `mov rax, [rbx+8]` is AT&T `movq 8(%rbx), %rax`. `objdump -M intel` and gdb's `set disassembly-flavor intel` switch to Intel syntax.

## Common mistakes

- **Two memory operands** in one instruction.
- **Forgetting the size** with immediate stores (`mov [rdi], 0` is ambiguous).
- **Assuming `mov al, 1` clears the rest of `rax`** (it doesn't; `mov eax, 1` does).
- **Wrong scale** for the element size (4 for `int`, 8 for `long` and pointers).

## Try it

1. Which register holds a function's first integer argument on Linux? Its return value?
2. Write the operand that reads element `i` (in `rsi`) of a `long` array whose address is in `rdi`.
3. What does `lea rax, [rdi + rsi*4 + 3]` compute? Does it access memory?

Possible answers: 1. `rdi`; `rax`. 2. `[rdi + rsi*8]`. 3. rdi + 4·rsi + 3; no, `lea` only computes the address.

## Summary

- 16 general-purpose registers (`rax`…`r15`) with 32-, 16- and 8-bit sub-registers; writing 32 bits zeroes the top half.
- `rip`, `rsp` and `rflags` are special; vector registers handle floating point and SIMD.
- Addresses are base + index × scale + displacement; `lea` computes addresses (and arithmetic).
- Give sizes explicitly; zero- or sign-extend when loading smaller values.

## Key terms

- **General-purpose register:** A register usable for most data and address operations.
- **Sub-register:** A smaller name for the low part of a register (`eax`, `ax`, `al`).
- **Addressing mode:** How an instruction specifies a memory location.
- **Effective address:** The final computed memory address.
- **Zero / sign extension:** Widening a value by filling with zeros / copies of the sign bit.
