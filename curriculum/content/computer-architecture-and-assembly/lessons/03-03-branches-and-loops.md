---
title: Branches and loops
module: 3
position: 3
minutes: 30
objectives:
  - Use unconditional and conditional jumps
  - Translate if/else into assembly
  - Translate while and for loops into assembly
  - Trace a loop with gdb
skills: [assembly-programming]
sources:
  - title: "Felix Cloutier: Jcc (jump if condition is met)"
    url: https://www.felixcloutier.com/x86/jcc
  - title: "Bryant and O'Hallaron: CS:APP, 3.6 Control"
    url: https://csapp.cs.cmu.edu/
---

## Why this matters

Assembly has no `if`, `while` or `for`. It has jumps. Every control structure you know is built from a comparison and a conditional jump, and recognising these patterns is how you read compiled code, find the loop that's slow, or follow what a program does in a debugger.

## Jumps

- `jmp label` always jumps.
- **Conditional jumps** jump only if the flags match: `je`/`jz`, `jne`/`jnz`, `jl`, `jle`, `jg`, `jge` (signed), `jb`, `jbe`, `ja`, `jae` (unsigned), `js` (negative), and others (lesson 3.2).

## if / else

```c
if (x > 10) y = 1; else y = 2;      /* x in rdi, y in rax, signed */
```

```nasm
    cmp rdi, 10
    jle .else           ; jump on the OPPOSITE condition
    mov rax, 1
    jmp .end
.else:
    mov rax, 2
.end:
```

Compilers usually jump on the **inverted** condition to skip the "then" part. In NASM, labels starting with a dot are **local** to the preceding non-dot label, so each function can have its own `.end`.

## Loops

A `while` loop tests at the top:

```nasm
.loop:
    cmp rcx, rdx        ; while (i < n)
    jge .done
    ; ... body ...
    inc rcx
    jmp .loop
.done:
```

Compilers often move the test to the **bottom** (one jump per iteration instead of two), with a check before entering, as you saw in lesson 2.3.

## A complete example: sum and factorial

This program computes 1 + 2 + … + 10 and returns it as the exit status:

```nasm
; file: sum.asm
section .text
global _start
_start:
    xor eax, eax        ; total = 0
    mov ecx, 1          ; i = 1
.loop:
    cmp ecx, 10         ; while i <= 10
    jg .done
    add eax, ecx        ; total += i
    inc ecx             ; i++
    jmp .loop
.done:
    mov edi, eax        ; exit status = total
    mov eax, 60
    syscall
```

```text
exit status: 55
```

And 5! with a countdown loop, which uses the flags set by `dec` directly:

```nasm
; file: fact.asm
section .text
global _start
_start:
    mov eax, 1          ; result = 1
    mov ecx, 5          ; n = 5
.loop:
    imul eax, ecx       ; result *= n
    dec ecx             ; n--, sets ZF when n reaches 0
    jnz .loop
    mov edi, eax
    mov eax, 60
    syscall
```

```text
exit status: 120
```

An exit status is a single byte (0–255), so 6! = 720 would show as 720 mod 256 = 208. That's fine for these first experiments; lesson 4.2 calls assembly from C so you can print any value.

## Tracing in gdb

Build with debug information and step through:

```bash
nasm -f elf64 -g -F dwarf sum.asm -o sum.o && ld sum.o -o sum
gdb ./sum
(gdb) break _start
(gdb) run
(gdb) layout asm          # optional: shows the instructions
(gdb) stepi               # execute one instruction (si)
(gdb) info registers eax ecx
(gdb) display/d $eax      # show eax after every step
(gdb) continue
```

Watching `eax` and `ecx` change on each `stepi` makes the loop concrete. A breakpoint at `.done` with `p $eax` shows the final total.

## Common mistakes

- **Wrong condition** (signed vs unsigned, or off by one: `jg` vs `jge`).
- **Infinite loops** when the counter isn't updated or the jump goes to the wrong label.
- **Changing flags** between `cmp` and the jump.
- **Exit statuses above 255** being truncated.

## Try it

1. Write a program that returns, as its exit status, the number of times you can halve 200 (integer division) before reaching 0. (Use `shr`.)
2. Translate this C into assembly: `if (a == b) r = 0; else if (a < b) r = 1; else r = 2;` with a in `rdi`, b in `rsi`, r in `rax`, signed.

Possible answers: 1. Start with `mov eax, 200`, `xor edi, edi`; loop: `test eax, eax` / `jz .done` / `shr eax, 1` / `inc edi` / `jmp .loop`; then exit. The status is 8 (200, 100, 50, 25, 12, 6, 3, 1, 0). 2. `cmp rdi, rsi` / `jne .notequal` / `xor eax, eax` / `jmp .end` / `.notequal: jg .greater` / `mov eax, 1` / `jmp .end` / `.greater: mov eax, 2` / `.end:`. One `cmp` is enough: the flags are still valid for the second jump because no instruction in between changes them.

## Summary

- `jmp` jumps always; conditional jumps read flags set by `cmp`, `test` or arithmetic.
- if/else: compare, jump on the opposite condition, skip the else with `jmp`.
- Loops: a label, a test and a backward jump; compilers often test at the bottom.
- gdb's `stepi`, `info registers` and `display` let you watch loops run.

## Key terms

- **Conditional jump:** A jump taken only when flags meet a condition.
- **Local label:** A NASM label beginning with a dot, scoped to the previous label.
- **Loop counter:** A register counting iterations.
- **Breakpoint:** A place where the debugger stops the program.
- **stepi:** Execute one machine instruction in gdb.
