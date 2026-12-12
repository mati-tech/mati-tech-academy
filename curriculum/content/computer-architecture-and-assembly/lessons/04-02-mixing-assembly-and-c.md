---
title: Mixing assembly and C
module: 4
position: 2
minutes: 35
objectives:
  - Call an assembly function from a C program
  - Call C library functions such as printf from assembly
  - Build position-independent code for modern Linux
  - Debug mixed programs with gdb
skills: [assembly-programming]
sources:
  - title: "NASM manual: Writing 64-bit code (default rel, wrt ..plt)"
    url: https://www.nasm.us/xdoc/2.16.03/html/nasmdoc11.html
  - title: "System V AMD64 ABI"
    url: https://gitlab.com/x86-psABIs/x86-64-ABI
  - title: "GDB documentation: Machine code and registers"
    url: https://sourceware.org/gdb/current/onlinedocs/gdb/Machine-Code.html
---

## Why this matters

Almost nobody writes whole programs in assembly today. Real use looks like this: a C or C++ program with a few hand-written assembly functions (cryptography, codecs, start-up code, operating system kernels), or assembly that calls existing C libraries. The calling convention from lesson 4.1 is what makes the two fit together.

## Calling assembly from C

Put the factorial function in its own file, export it with `global`, and declare it in C:

```nasm
; file: fact.asm
default rel                 ; use RIP-relative addresses by default
section .text
global fact                 ; make the symbol visible to the linker

; long fact(long n): n in rdi, result in rax
fact:
    cmp rdi, 1
    jg .recurse
    mov eax, 1
    ret
.recurse:
    push rbx
    mov rbx, rdi
    lea rdi, [rdi - 1]
    call fact
    imul rax, rbx
    pop rbx
    ret

section .note.GNU-stack noalloc noexec nowrite progbits   ; mark the stack non-executable
```

```c
// file: main.c
#include <stdio.h>

long fact(long n);          /* implemented in fact.asm */

int main(void) {
    for (long n = 0; n <= 20; n += 5)
        printf("fact(%ld) = %ld\n", n, fact(n));
    return 0;
}
```

```bash
nasm -f elf64 fact.asm -o fact.o
gcc -Wall main.c fact.o -o fact
./fact
```

```text
fact(0) = 1
fact(5) = 120
fact(10) = 3628800
fact(15) = 1307674368000
fact(20) = 2432902008176640000
```

gcc compiles `main.c` and links it with your object file and the C library. 20! is the largest factorial that fits in a signed 64-bit `long`. The last line in the `.asm` file tells the linker this code doesn't need an executable stack; without it, newer linkers print a warning (and may mark the stack executable, which weakens security, lesson 6.2).

## Calling C from assembly

Now the other way: an assembly `main` that calls `printf`. Three details matter on modern Linux, where programs are built as **position-independent executables (PIE)** by default:

```nasm
; file: hello_printf.asm
default rel
extern printf               ; defined in the C library
section .rodata
fmt:    db "%s has %d letters", 10, 0
lang:   db "assembly", 0

section .text
global main
main:
    push rbx                ; align the stack to 16 bytes (and save rbx)
    lea rdi, [fmt]          ; 1st argument: format string
    lea rsi, [lang]         ; 2nd argument
    mov edx, 8              ; 3rd argument
    xor eax, eax            ; varargs functions: al = number of vector registers used (0)
    call printf wrt ..plt   ; call through the procedure linkage table (PIE)
    xor eax, eax            ; return 0 from main
    pop rbx
    ret

section .note.GNU-stack noalloc noexec nowrite progbits
```

```text
assembly has 8 letters
```

- **`default rel`** and `lea reg, [label]` keep data references relative to `rip`, which PIE requires.
- **`wrt ..plt`** calls `printf` through the PLT, the table the dynamic linker fills in at run time.
- **`xor eax, eax`** before calling a variadic function like `printf` tells it how many vector registers hold arguments (none).
- **Alignment:** on entry `rsp` is 16n + 8; one `push` makes it 16-aligned for the call.
- Strings for C end with a **0 byte**.
- When linking with gcc, the entry point is the C runtime's start-up code, which calls your `main`; that's why there's no `_start` here.

## Debugging mixed code

```bash
nasm -f elf64 -g -F dwarf fact.asm -o fact.o
gcc -g main.c fact.o -o fact
gdb ./fact
(gdb) break fact
(gdb) run
(gdb) info registers rdi        # the argument
(gdb) bt                        # back-trace: the chain of calls
(gdb) finish                    # run until fact returns; shows the value
(gdb) x/4gx $rsp                # examine 4 quadwords at the top of the stack
```

`bt` shows the recursive calls stacked up, and `x/4gx $rsp` shows the saved `rbx` values and return addresses from lesson 4.1.

## Inline assembly

C compilers also allow assembly inside C (`asm` statements in gcc and clang). It's powerful but tricky: you must tell the compiler exactly which registers and memory you read and change. Prefer separate `.asm` files, or compiler **intrinsics** (C functions that map to specific instructions, lesson 5.3).

## Common mistakes

- **Forgetting `global`** (linker error: undefined reference to `fact`).
- **Absolute addresses in PIE** (`mov rdi, fmt` instead of `lea rdi, [fmt]`): linker error about relocations.
- **Calling `printf` with a misaligned stack** or without clearing `al`.
- **C strings without a terminating 0.**
- **Using NASM keywords as labels**, such as `word`, `byte` or `rel`: "label or instruction expected".

## Try it

1. Write an assembly function `long add3(long a, long b, long c)` and call it from C with three values.
2. Write an assembly `main` that calls `puts` (one argument: a string) to print a message, and returns 0.

Possible answers: 1. `add3: lea rax, [rdi + rsi]` / `add rax, rdx` / `ret`, with `global add3`; declare `long add3(long, long, long);` in C. 2. With `extern puts`: `push rbx`, `lea rdi, [msg]`, `call puts wrt ..plt`, `xor eax, eax`, `pop rbx`, `ret`, where `msg: db "Hi", 0` (puts adds the newline). Clearing `eax` before the call isn't needed because `puts` isn't variadic.

## Summary

- Export assembly functions with `global`, declare them in C, link the object files together.
- Call C from assembly with `extern`, the System V registers, a 16-byte-aligned stack and, for PIE, `default rel` plus `wrt ..plt`.
- Clear `al` before variadic calls; terminate C strings with 0; mark the stack non-executable.
- Debug with gdb: breakpoints, `info registers`, `bt`, `finish`, `x`.

## Key terms

- **Symbol:** A named address (function or variable) used by the linker.
- **extern / global:** Declare a symbol defined elsewhere / export a symbol.
- **PIE:** Position-independent executable, loadable at any address.
- **PLT:** Procedure linkage table used to call shared-library functions.
- **Variadic function:** A function with a variable number of arguments, such as `printf`.
