---
title: The stack and calling conventions
module: 4
position: 1
minutes: 35
objectives:
  - Explain how push, pop, call and ret use the stack
  - Describe a stack frame with return address, saved registers and locals
  - Follow the System V AMD64 calling convention
  - Write a correct function in assembly, including stack alignment
skills: [assembly-programming, cpu-architecture]
sources:
  - title: "System V AMD64 ABI"
    url: https://gitlab.com/x86-psABIs/x86-64-ABI
  - title: "Felix Cloutier: CALL and RET"
    url: https://www.felixcloutier.com/x86/call
---

## Why this matters

Functions are how programs are organised, and the **stack** is how functions work: it remembers where to return, saves registers and holds local variables. The rules that let functions from different compilers and languages call each other are the **calling convention**. Getting them wrong causes the most confusing crashes in assembly, and understanding them explains stack overflows, debugger back-traces and many security bugs.

## The stack

The stack is a region of memory that grows **downwards** (towards lower addresses). `rsp` points to the top (the most recently pushed value):

- `push rax`: `rsp -= 8`, then store `rax` at `[rsp]`.
- `pop rax`: load `[rsp]` into `rax`, then `rsp += 8`.
- `call f`: push the address of the next instruction (the **return address**), then jump to `f`.
- `ret`: pop the return address into `rip`.

So `call` and `ret` are just push-and-jump and pop-and-jump. If a function leaves the stack unbalanced, `ret` pops the wrong value and jumps somewhere random.

## A stack frame

A function often sets up a **frame**:

```text
higher addresses
  | caller's data           |
  | return address          |  <- pushed by call
  | saved rbp               |  <- push rbp
  | local variables         |  <- sub rsp, N
  | ...                     |  <- rsp (top of stack)
lower addresses
```

```nasm
my_function:
    push rbp            ; save the caller's frame pointer
    mov rbp, rsp        ; our frame starts here
    sub rsp, 16         ; space for local variables, e.g. [rbp-8] and [rbp-16]
    ; ... body ...
    mov rsp, rbp        ; free the locals (or: leave)
    pop rbp
    ret
```

Using `rbp` as a frame pointer is optional (compilers often skip it at `-O2`), but it makes debugging easier.

## The System V AMD64 calling convention

Linux, macOS and the BSDs on x86-64 use this convention (Windows uses a different one):

| Item | Rule |
| --- | --- |
| Integer and pointer arguments | `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9`; further ones on the stack |
| Floating-point arguments | `xmm0`–`xmm7` |
| Return value | `rax` (and `rdx` for 128-bit); `xmm0` for floating point |
| **Caller-saved** ("scratch") | `rax`, `rcx`, `rdx`, `rsi`, `rdi`, `r8`–`r11`: a called function may change them |
| **Callee-saved** | `rbx`, `rbp`, `r12`–`r15` (and `rsp`): a function must restore them before returning |
| Stack alignment | `rsp` must be a multiple of **16** at the moment of a `call` |
| Red zone | 128 bytes below `rsp` that leaf functions may use without moving `rsp` |

What this means in practice:

- If you need a value after calling another function, keep it in a callee-saved register (and save that register yourself first), or on the stack.
- If your function uses `rbx` or `r12`–`r15`, `push` them at the start and `pop` them (in reverse order) before `ret`.
- On entry, after `call` pushed the 8-byte return address, `rsp` is 16n + 8. One `push` (such as `push rbp`) makes it 16-aligned again; check alignment before calling C functions like `printf`, which can crash on a misaligned stack.

## A recursive example

Factorial calling itself shows everything at once:

```nasm
; long fact(long n)   n in rdi, result in rax
fact:
    cmp rdi, 1
    jg .recurse
    mov eax, 1          ; base case: n <= 1 → 1
    ret
.recurse:
    push rbx            ; callee-saved: we'll keep n in rbx; also aligns the stack
    mov rbx, rdi
    lea rdi, [rdi - 1]
    call fact           ; rax = fact(n - 1)
    imul rax, rbx       ; rax = n * fact(n - 1)
    pop rbx             ; restore the caller's rbx
    ret
```

Each recursive call adds a frame (return address + saved `rbx`) to the stack. Very deep recursion eventually exhausts the stack (typically 8 MB on Linux) and crashes: a **stack overflow**. Lesson 4.2 calls this function from C.

## Common mistakes

- **Unbalanced push and pop**, so `ret` jumps to garbage.
- **Using `rbx` or `r12`–`r15` without saving them**: the caller's values are destroyed and it crashes later, far from the real bug.
- **Expecting `rcx`, `rdx` and others to survive a `call`.**
- **Misaligned stack** when calling C library functions.

## Try it

1. At the start of a function, `rsp` = 0x7fffffffe008. What is it after `push rbp` and `sub rsp, 16`? Is it 16-byte aligned?
2. A function puts a value in `rcx`, calls `printf`, and then uses `rcx`. What's wrong, and how do you fix it?

Possible answers: 1. 0x7fffffffe000 after the push, then 0x7fffffffdff0: both are multiples of 16, so it's aligned. 2. `rcx` is caller-saved, so `printf` may overwrite it. Keep the value in a callee-saved register such as `rbx` (saving and restoring `rbx` in your function), or store it on the stack before the call.

## Summary

- The stack grows down; `push`/`pop` move `rsp`; `call` pushes the return address and `ret` pops it.
- A frame holds the return address, saved registers and locals; keep push and pop balanced.
- System V: arguments in `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9`; return in `rax`; save `rbx`, `rbp`, `r12`–`r15`; 16-byte alignment at calls.
- Recursion uses a frame per call; too deep means stack overflow.

## Key terms

- **Stack pointer (rsp):** Register pointing to the top of the stack.
- **Return address:** Where execution continues after a function returns.
- **Stack frame:** The stack area used by one function call.
- **Calling convention:** Rules for passing arguments, returning values and preserving registers.
- **Caller-saved / callee-saved:** Registers a function may change / must restore.
- **Stack overflow:** Exhausting the stack, usually through deep recursion.
