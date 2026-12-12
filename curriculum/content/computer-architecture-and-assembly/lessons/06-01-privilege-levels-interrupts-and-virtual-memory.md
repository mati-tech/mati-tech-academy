---
title: "Privilege levels, interrupts and virtual memory"
module: 6
position: 1
minutes: 30
objectives:
  - Explain user mode and kernel mode and why they exist
  - Describe how system calls, interrupts and exceptions enter the kernel
  - Explain virtual memory, pages and page tables
  - Interpret segmentation faults and page faults
skills: [cpu-architecture]
sources:
  - title: "Intel SDM Volume 3: System programming guide"
    url: https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html
  - title: "Arpaci-Dusseau: Operating Systems: Three Easy Pieces (free online)"
    url: https://pages.cs.wisc.edu/~remzi/OSTEP/
  - title: "Linux man-pages: proc(5) (/proc/pid/maps)"
    url: https://man7.org/linux/man-pages/man5/proc.5.html
---

## Why this matters

Your assembly programs ran next to dozens of other programs, couldn't touch the hardware directly, and crashed cleanly with "segmentation fault" instead of taking down the whole computer. That's not luck: the CPU has hardware features that let an operating system isolate programs from each other and from itself. Understanding them is essential for systems programming, debugging and security.

## User mode and kernel mode

x86-64 processors have **privilege levels** (rings). Operating systems use two:

- **Ring 3, user mode:** ordinary programs. Privileged instructions (changing page tables, disabling interrupts, talking directly to devices) are forbidden; trying them causes an exception.
- **Ring 0, kernel mode:** the operating system kernel, with full control.

Programs ask the kernel for services with **system calls** (lesson 3.1): `syscall` switches to ring 0 at an entry point the kernel chose, the kernel checks the request, does the work, and returns with `sysret`. A program can't jump into the kernel anywhere else.

## Interrupts and exceptions

The kernel also takes control when:

- **Hardware interrupts** arrive: a timer tick, a network packet, a key press. The timer interrupt lets the kernel switch between programs (**preemptive multitasking**) even if a program never makes a system call.
- **Exceptions** occur in the running program: division by zero, an invalid instruction, a page fault, a breakpoint (`int3`, used by debuggers).

The CPU looks up a handler in a table set up by the kernel (the **interrupt descriptor table**), saves the program's state, and runs the handler in kernel mode. On Linux, many exceptions become **signals** for the program: SIGSEGV (bad memory access), SIGFPE (arithmetic error), SIGILL (illegal instruction), SIGTRAP (breakpoint).

## Virtual memory

Every process sees its own private **virtual address space**: addresses like 0x7ffd… in one program and the same numbers in another refer to different physical memory. The CPU's **memory management unit (MMU)** translates each virtual address to a physical one using **page tables** maintained by the kernel:

- Memory is divided into **pages**, usually **4 KB** (larger "huge pages" exist).
- Each page table entry records the physical frame and **permissions**: present, writable, executable, user or kernel only.
- A **TLB** (translation lookaside buffer) caches recent translations, because walking page tables on every access would be slow.

This gives:

- **Isolation:** a process can't even name another process's memory.
- **Protection:** code pages are read-only and executable; data and stack pages are writable but not executable (lesson 6.2).
- **Flexibility:** memory can be loaded lazily from disk, shared (libraries), or swapped out.

You can see a process's memory map:

```bash
cat /proc/self/maps | head -8
```

```text
5575bfb22000-5575bfb24000 r--p 00000000 fe:00 310336                     /usr/bin/cat
5575bfb24000-5575bfb29000 r-xp 00002000 fe:00 310336                     /usr/bin/cat
5575bfb29000-5575bfb2b000 r--p 00007000 fe:00 310336                     /usr/bin/cat
5575bfb2b000-5575bfb2c000 r--p 00008000 fe:00 310336                     /usr/bin/cat
5575bfb2c000-5575bfb2d000 rw-p 00009000 fe:00 310336                     /usr/bin/cat
5575d895d000-5575d89a1000 rw-p 00000000 00:00 0                          [heap]
7fc851a00000-7fc851a28000 r--p 00000000 fe:00 310974                     /usr/lib/x86_64-linux-gnu/libc.so.6
7fc851a28000-7fc851bb1000 r-xp 00028000 fe:00 310974                     /usr/lib/x86_64-linux-gnu/libc.so.6
```

Each line is a region: address range, permissions (`r`ead, `w`rite, e`x`ecute, `p`rivate), offset, device, inode and file. The executable's code is `r-xp`; data is `rw-p`; the heap is marked `[heap]`, and the stack appears near the end of the full listing as `[stack]`. Shared libraries such as `libc.so.6` have their own regions. Addresses change from run to run because of ASLR (lesson 6.2).

## Page faults and segmentation faults

When a program touches a page that isn't currently mapped in the page table, the MMU raises a **page fault**:

- If the address is valid but the page isn't loaded yet (first use of the heap, a file not yet read, swapped-out memory), the kernel loads or allocates it and resumes the program. This is normal and invisible.
- If the address is invalid (a null pointer, freed memory, past the stack) or the access breaks the permissions (writing to code), the kernel sends **SIGSEGV**: "Segmentation fault".

A program that writes through a null pointer:

```c
// file: segv.c
#include <stdio.h>
int main(void) {
    int *p = NULL;
    printf("about to write to address %p\n", (void *)p);
    fflush(stdout);
    *p = 42;                       /* page 0 is never mapped */
    printf("never printed\n");
    return 0;
}
```

```text
about to write to address (nil)
Segmentation fault
exit status: 139
```

The shell reports the crash as exit status 139 (128 + signal 11, SIGSEGV). Running it in gdb shows exactly which instruction faulted.

## Common mistakes

- **Thinking a segmentation fault is a hardware error**: it's the kernel stopping an invalid access.
- **Believing pointers are physical addresses**: they're virtual.
- **Assuming system calls are cheap**: switching to the kernel costs far more than a function call, which is why the C library buffers output.

## Try it

1. Why can't a user program simply execute an instruction that disables interrupts?
2. A program crashes with exit status 136. What signal was it? (Hint: subtract 128 and look at `kill -l`.)

Possible answers: 1. It's a privileged instruction: in ring 3 the CPU raises an exception and the kernel stops the program, so one program can't freeze the whole system. 2. 136 − 128 = 8, SIGFPE, an arithmetic exception such as integer division by zero.

## Summary

- User mode (ring 3) and kernel mode (ring 0) separate programs from the operating system.
- System calls, hardware interrupts and exceptions enter the kernel through controlled entry points.
- Virtual memory gives each process its own address space; page tables translate addresses and set permissions; the TLB caches translations.
- Page faults are often normal; invalid accesses become SIGSEGV.

## Key terms

- **Kernel mode / user mode:** Privileged and unprivileged CPU modes.
- **Interrupt:** A hardware signal that transfers control to the kernel.
- **Exception:** A CPU-detected error or event in the running program.
- **Virtual memory:** Per-process address spaces mapped to physical memory.
- **Page / page table:** A fixed-size memory block / the structure mapping virtual pages to physical frames.
- **TLB:** A cache of address translations.
- **Segmentation fault:** The signal sent for an invalid memory access.
