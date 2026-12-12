---
title: Your first assembly program
module: 3
position: 1
minutes: 30
objectives:
  - Write, assemble, link and run a NASM program on Linux x86-64
  - Use sections for code and data
  - Make the write and exit system calls
  - Inspect a program's exit status
skills: [assembly-programming]
sources:
  - title: "NASM manual"
    url: https://www.nasm.us/docs.php
  - title: "Linux man-pages: syscall(2) and syscalls(2)"
    url: https://man7.org/linux/man-pages/man2/syscall.2.html
  - title: "Linux man-pages: write(2)"
    url: https://man7.org/linux/man-pages/man2/write.2.html
---

## Why this matters

Writing a program with no C library, no `printf` and no compiler shows exactly what a program is: instructions, data, and requests to the operating system. After this lesson, nothing between your source code and the running process is a black box.

## Setting up

On Ubuntu or Debian (natively, in WSL 2 or a VM on an x86-64 computer):

```bash
sudo apt install nasm build-essential gdb
```

Apple Silicon Macs and Arm devices can't run x86-64 Linux programs natively; use a cloud VM or an x86-64 computer, or an emulator.

## Hello, world

```nasm
; file: hello.asm
; Print a message and exit, using Linux system calls only.

section .data
msg:    db  "Hello from assembly!", 10    ; the text and a newline (10)
len:    equ $ - msg                       ; length computed by the assembler

section .text
global _start                             ; the entry point the linker looks for

_start:
    mov rax, 1          ; system call number 1 = write
    mov rdi, 1          ; argument 1: file descriptor 1 = standard output
    lea rsi, [rel msg]  ; argument 2: address of the bytes
    mov rdx, len        ; argument 3: number of bytes
    syscall             ; ask the kernel to do it

    mov rax, 60         ; system call number 60 = exit
    xor edi, edi        ; argument 1: exit status 0
    syscall
```

Build and run:

```bash
nasm -f elf64 hello.asm -o hello.o
ld hello.o -o hello
./hello
```

```text
Hello from assembly!
```

## What each part means

- **Sections:** `.data` holds initialised data; `.text` holds code. (`.bss` holds zero-initialised space, `.rodata` read-only constants.)
- **`db`** ("define bytes") places bytes in memory; strings are just bytes. **`equ`** defines a constant; `$` means "the current address", so `$ - msg` is the length.
- **Labels** like `msg:` and `_start:` name addresses.
- **`global _start`** exports the entry point. Without the C library there's no `main`: the kernel starts the program at `_start`.
- **`lea rsi, [rel msg]`** loads the address of `msg` relative to the instruction pointer (position-independent).
- **`xor edi, edi`** is the usual idiom for setting a register to zero (short and fast).

## System calls

A program can't write to the screen or a file by itself: only the **kernel** can access devices. The `syscall` instruction switches to kernel mode (lesson 6.1) and asks for a service. On Linux x86-64:

- the **system call number** goes in `rax` (1 = write, 60 = exit, 0 = read, 2 = open…);
- arguments go in `rdi`, `rsi`, `rdx`, `r10`, `r8`, `r9`;
- the result comes back in `rax` (a negative value means an error, such as −9 for a bad file descriptor);
- `syscall` itself overwrites `rcx` and `r11`.

`write(1, msg, len)` in C is exactly these four registers. The numbers are specific to Linux on x86-64; other systems and architectures differ. `man 2 write` documents the arguments.

## Exit status

The value passed to `exit` becomes the program's **exit status**, which the shell shows with `$?`:

```nasm
; file: status.asm
section .text
global _start
_start:
    mov rax, 60
    mov rdi, 42         ; exit status 42
    syscall
```

```text
exit status: 42
```

Scripts and CI systems use exit statuses: 0 means success, anything else failure. Without the final `exit` call, the CPU would continue executing whatever bytes follow your code and crash.

## Common mistakes

- **`-f elf64` forgotten** (NASM then produces a different format and `ld` fails).
- **No exit system call**, leading to a segmentation fault after the last instruction.
- **Wrong length** for `write`.
- **Using 32-bit `int 0x80`** system calls from old tutorials in 64-bit programs: different numbers and registers.

## Try it

1. Change the program to print two lines with two `write` calls.
2. Make the program exit with status 3 if it can't write (hint: `write` returns a negative number on error; try writing to file descriptor 9, which isn't open).

Possible answers: 1. Define `msg2` and `len2` in `.data` and repeat the four `mov`/`lea` instructions and `syscall` with them before the exit. 2. After the first `syscall`, add `test rax, rax` and `js error` (jump if negative), with `error: mov rax, 60` / `mov rdi, 3` / `syscall`. With `mov rdi, 9`, the write fails with −9 (EBADF) and the exit status is 3 (conditional jumps come in lesson 3.3).

## Summary

- A NASM program has sections (`.data`, `.text`), labels and a global `_start` entry point.
- Build with `nasm -f elf64` and `ld`; run as any program.
- System calls: number in `rax`, arguments in `rdi`, `rsi`, `rdx`, `r10`, `r8`, `r9`, then `syscall`; result in `rax`.
- Always end with the exit system call; the status is visible as `$?`.

## Key terms

- **Assembler:** Translates assembly into machine code (here NASM).
- **Section:** A part of a program for code or a kind of data.
- **Label:** A name for an address.
- **System call:** A request to the operating system kernel.
- **Exit status:** The number a program returns to its parent process.
