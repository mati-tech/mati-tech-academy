---
title: Calling conventions and the stack
module: 2
position: 2
minutes: 30
objectives:
  - Apply the System V AMD64 calling convention
  - Read prologues, epilogues and stack frames
  - Recover function arguments
skills: [binary-static-analysis]
sources:
  - title: "System V AMD64 ABI"
    url: https://gitlab.com/x86-psABIs/x86-64-ABI
  - title: "Microsoft: x64 calling convention"
    url: https://learn.microsoft.com/en-us/cpp/build/x64-calling-convention
  - title: "Wikipedia: x86 calling conventions"
    url: https://en.wikipedia.org/wiki/X86_calling_conventions
---

## Why this matters

To reconstruct a function's signature, you need to know where its arguments arrive and where its result goes. The **calling convention** (part of the ABI) fixes this, so once you know it, `mov edi,0x1` before a `call` reads as "the first argument is 1", and a function reading `rsi` and `rdx` clearly takes at least three arguments.

## System V AMD64 (Linux, macOS, BSD)

| What | Where |
|---|---|
| Integer and pointer arguments 1–6 | `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` |
| Floating-point arguments 1–8 | `xmm0`–`xmm7` |
| Further arguments | On the stack, pushed right to left |
| Return value | `rax` (and `rdx` for 128-bit), `xmm0` for floating point |
| Callee-saved (must be preserved) | `rbx`, `rbp`, `r12`–`r15` |
| Caller-saved (may be clobbered) | `rax`, `rcx`, `rdx`, `rsi`, `rdi`, `r8`–`r11` |
| Stack alignment | 16 bytes at each `call` |

Windows x64 differs: arguments in `rcx`, `rdx`, `r8`, `r9`, then the stack, with 32 bytes of "shadow space" reserved by the caller. 32-bit x86 has several conventions (cdecl, stdcall, fastcall), mostly passing arguments on the stack.

## A function with eight arguments

```c
// file: cc.c
#include <stdio.h>

long weighted(long a, long b, long c, long d, long e, long f, long g, long h) {
    long local[2] = {a * 2, h * 3};
    return local[0] + b + c + d + e + f + g + local[1];
}

int main(void) {
    printf("%ld\n", weighted(1, 2, 3, 4, 5, 6, 7, 8));
    return 0;
}
```

The caller (compiled without optimisation, so every step is visible):

```text
53
00000000000011a8 <main>:
    11a8:	push   rbp
    11a9:	mov    rbp,rsp
    11ac:	push   0x8
    11ae:	push   0x7
    11b0:	mov    r9d,0x6
    11b6:	mov    r8d,0x5
    11bc:	mov    ecx,0x4
    11c1:	mov    edx,0x3
    11c6:	mov    esi,0x2
    11cb:	mov    edi,0x1
    11d0:	call   1139 <weighted>
    11d5:	add    rsp,0x10
    11d9:	mov    rsi,rax
    11dc:	lea    rax,[rip+0xe21]
    11e3:	mov    rdi,rax
    11e6:	mov    eax,0x0
    11eb:	call   1030 <printf@plt>
    11f0:	mov    eax,0x0
    11f5:	leave
    11f6:	ret
```

Arguments 7 and 8 are **pushed** (8 first, so 7 ends up nearer the top); 1–6 go in registers (`edi` is the low half of `rdi`). After the call, `add rsp,0x10` removes the two stack arguments. The result in `rax` becomes `printf`'s second argument (`rsi`), and the format string's address goes in `rdi`.

The callee:

```text
0000000000001139 <weighted>:
    1139:	push   rbp
    113a:	mov    rbp,rsp
    113d:	mov    QWORD PTR [rbp-0x18],rdi
    1141:	mov    QWORD PTR [rbp-0x20],rsi
    1145:	mov    QWORD PTR [rbp-0x28],rdx
    1149:	mov    QWORD PTR [rbp-0x30],rcx
    114d:	mov    QWORD PTR [rbp-0x38],r8
    1151:	mov    QWORD PTR [rbp-0x40],r9
    1155:	mov    rax,QWORD PTR [rbp-0x18]
    1159:	add    rax,rax
    115c:	mov    QWORD PTR [rbp-0x10],rax
    1160:	mov    rdx,QWORD PTR [rbp+0x18]
    1164:	mov    rax,rdx
    1167:	add    rax,rax
    116a:	add    rax,rdx
    116d:	mov    QWORD PTR [rbp-0x8],rax
    1171:	mov    rdx,QWORD PTR [rbp-0x10]
    1175:	mov    rax,QWORD PTR [rbp-0x20]
    1179:	add    rdx,rax
    117c:	mov    rax,QWORD PTR [rbp-0x28]
    1180:	add    rdx,rax
    1183:	mov    rax,QWORD PTR [rbp-0x30]
    1187:	add    rdx,rax
    118a:	mov    rax,QWORD PTR [rbp-0x38]
    118e:	add    rdx,rax
    1191:	mov    rax,QWORD PTR [rbp-0x40]
    1195:	add    rdx,rax
    1198:	mov    rax,QWORD PTR [rbp+0x10]
    119c:	add    rdx,rax
    119f:	mov    rax,QWORD PTR [rbp-0x8]
    11a3:	add    rax,rdx
    11a6:	pop    rbp
    11a7:	ret
```

## Reading the frame

- **Prologue**: `push rbp` / `mov rbp,rsp` creates a frame pointer. (Optimised code often omits it and uses `rsp`-relative addresses.)
- Register arguments are **spilled** to the frame at negative offsets: `a` at `rbp-0x18` … `f` at `rbp-0x40`.
- Stack arguments are at **positive** offsets: `[rbp+0x10]` is `g` (above the saved `rbp` at `rbp` and the return address at `rbp+0x8`), `[rbp+0x18]` is `h`.
- Locals: `local[0]` at `rbp-0x10`, `local[1]` at `rbp-0x8`. `h * 3` is computed as `h + h + h` (`add rax,rax` then `add rax,rdx`).
- No `sub rsp,...`: a **leaf function** (one that calls nothing) can use the 128-byte **red zone** below `rsp` without moving it.
- **Epilogue**: `pop rbp` / `ret` (or `leave` / `ret`, as in main).

```text
higher addresses
  [rbp+0x18]  h = 8        (stack argument)
  [rbp+0x10]  g = 7        (stack argument)
  [rbp+0x08]  return address
  [rbp]       saved rbp
  [rbp-0x08]  local[1]
  [rbp-0x10]  local[0]
  [rbp-0x18]  a (spilled from rdi) ... [rbp-0x40] f (from r9)
lower addresses
```

## Recovering signatures

To guess a function's parameters: note which argument registers it **reads before writing**; to find its return type, see whether callers use `rax`/`eax`/`al` or `xmm0` after the call. Pointer arguments show up as memory accesses through the register (`[rdi+0x10]`), suggesting a struct (lesson 3.2).

## Common mistakes

- **Using the Linux convention on Windows binaries** (or vice versa).
- **Assuming a register holds an argument** after the function has overwritten it.
- **Missing stack arguments** beyond the sixth.
- **Confusing 32-bit register writes** (`edi`) with different variables: they're the same register.

## Try it

A function begins by reading `rdi`, `esi` and `xmm0`, and its callers use `al` after calling it. What's a plausible C signature?

Possible answer: something like `bool f(void *p, int n, double x)` (or `char`/`_Bool` return): a pointer or 64-bit value in `rdi`, a 32-bit integer in `esi`, a double in `xmm0` (floating-point arguments are numbered separately from integer ones), and an 8-bit return value in `al`.

## Summary

- System V AMD64 passes the first six integer arguments in `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` and returns in `rax`; Windows x64 uses `rcx`, `rdx`, `r8`, `r9`.
- Prologues and epilogues set up frames; arguments beyond six are at positive offsets, locals at negative ones.
- Reconstruct signatures from register reads, memory accesses and how callers use return values.

## Key terms

- **Calling convention:** Rules for passing arguments and return values.
- **ABI:** Application binary interface, including calling conventions and data layout.
- **Stack frame:** A function's area on the stack for locals and saved values.
- **Prologue / epilogue:** Code that sets up / tears down a frame.
- **Callee-saved register:** One a function must restore before returning.
- **Red zone:** 128 bytes below rsp usable by leaf functions on System V.
