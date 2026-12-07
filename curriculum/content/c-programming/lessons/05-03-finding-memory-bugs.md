---
title: Finding memory bugs
module: 5
position: 3
minutes: 35
objectives:
  - Explain undefined behaviour and why a buggy C program can seem to work
  - Find out-of-bounds accesses, use after free and leaks with AddressSanitizer
  - Check a program for leaks and memory errors with Valgrind
  - Step through a program and inspect variables with GDB
skills: [debugging, c-pointers-memory]
sources:
  - title: "Clang documentation: AddressSanitizer"
    url: https://clang.llvm.org/docs/AddressSanitizer.html
  - title: "GCC manual: Program Instrumentation Options"
    url: https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html
  - title: "The Valgrind Quick Start Guide"
    url: https://valgrind.org/docs/manual/quick-start.html
  - title: "Debugging with GDB"
    url: https://sourceware.org/gdb/current/onlinedocs/gdb.html/
  - title: "cppreference.com: Undefined behavior"
    url: https://en.cppreference.com/w/c/language/behavior
---

## Why this matters

In Python, a bug usually stops the program with a traceback that points at the problem. In C, many memory bugs produce **no error at all**. The program prints the right answer on your computer and crashes on someone else's, or works for months until a long input arrives. Professional C programmers don't rely on luck: they use tools that make these hidden bugs loud. This lesson teaches the three most important ones.

## Undefined behaviour: why bugs hide

The C standard lists things a program must never do: read outside an array, use freed memory, overflow a signed integer, dereference `NULL`, read an uninitialised variable. If a program does one of them, the standard says its behaviour is **undefined**: anything may happen, including exactly what you hoped.

Here's a bug that hides. The loop writes six values into space for five:

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int *scores = malloc(5 * sizeof *scores);
    if (scores == NULL) {
        return 1;
    }
    for (int i = 0; i <= 5; i++) {
        scores[i] = i * 10;
    }
    printf("Last score: %d\n", scores[4]);
    free(scores);
    return 0;
}
```

Compiled normally, it runs and prints:

```text
Last score: 40
```

No warning, no crash, correct output. But it wrote 4 bytes past the end of the block, into memory that belongs to something else. In a bigger program that could silently corrupt data. Testing can't prove this program is correct. A tool can prove it's wrong.

## AddressSanitizer

**AddressSanitizer** (ASan) is built into GCC and Clang. Compiling with `-fsanitize=address` adds checks around every memory access. When the program does something invalid, ASan stops it immediately and prints a report. Programs run roughly twice as slowly, which is fine while developing and testing.

```bash
gcc -std=c17 -Wall -Wextra -pedantic -g -fsanitize=address bug.c -o bug
./bug
```

The important lines of the report (paths shortened):

```text
==2865==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x503000000054 ...
WRITE of size 4 at 0x503000000054 thread T0
    #0 0x55d24bf362d7 in main bug.c:10

0x503000000054 is located 0 bytes after 20-byte region [0x503000000040,0x503000000054)
allocated by thread T0 here:
    #0 0x7f67aa2fd9c7 in malloc
    #1 0x55d24bf3625e in main bug.c:5

SUMMARY: AddressSanitizer: heap-buffer-overflow bug.c:10 in main
```

How to read it:

1. **What:** `heap-buffer-overflow`: an access outside a block from `malloc`.
2. **Which access:** `WRITE of size 4` (one `int`) at **bug.c line 10**, the line `scores[i] = i * 10;`.
3. **Where it was relative to the block:** "0 bytes after 20-byte region": just past the end of the 20 bytes (5 × 4) allocated at **line 5**.

That's everything you need: change `i <= 5` to `i < 5`. The `-g` option is what lets ASan show file names and line numbers, so always use it with sanitizers.

### Use after free

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int *data = malloc(3 * sizeof *data);
    if (data == NULL) {
        return 1;
    }
    data[0] = 7;
    free(data);
    printf("%d\n", data[0]);
    return 0;
}
```

Here GCC 12 and later can spot the mistake while compiling:

```text
uaf.c:11:5: warning: pointer 'data' used after 'free' [-Wuse-after-free]
```

Compilers can only see simple cases like this. ASan catches it at run time in any situation, and tells you all three places involved:

```text
==2894==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010 ...
READ of size 4 at 0x502000000010 thread T0
    #0 ... in main uaf.c:11
freed by thread T0 here:
    #1 ... in main uaf.c:10
previously allocated by thread T0 here:
    #1 ... in main uaf.c:5
```

### Leaks

On Linux, ASan includes **LeakSanitizer**, which checks for unfreed memory when the program ends:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *copy_text(const char *s) {
    char *copy = malloc(strlen(s) + 1);
    if (copy != NULL) {
        strcpy(copy, s);
    }
    return copy;
}

int main(void) {
    for (int i = 0; i < 3; i++) {
        char *msg = copy_text("hello");
        if (msg != NULL) {
            printf("%s %d\n", msg, i);
        }
    }
    return 0;
}
```

```text
hello 0
hello 1
hello 2
```

The output looks fine, but with `-fsanitize=address` the program ends with:

```text
==2874==ERROR: LeakSanitizer: detected memory leaks

Direct leak of 18 byte(s) in 3 object(s) allocated from:
    #0 ... in malloc
    #1 ... in copy_text leak.c:6
    #2 ... in main leak.c:15

SUMMARY: AddressSanitizer: 18 byte(s) leaked in 3 allocation(s).
```

Three blocks of 6 bytes ("hello" plus `'\0'`) were allocated by `copy_text` at line 6, called from line 15, and never freed. The fix is a `free(msg);` at the end of each loop iteration. (Here `strcpy` is safe, because the block was allocated with exactly enough room for the string.)

> [!TIP]
> Add `-fsanitize=undefined` as well (`-fsanitize=address,undefined`) to catch other undefined behaviour, such as signed integer overflow and invalid shifts. Make sanitizer builds your default while developing.

## Valgrind

**Valgrind** is a separate tool for Linux (including WSL) that runs your program inside a checker without recompiling it with special options; just use `-g`. It's slower than ASan (often many times slower) but needs no rebuild and gives a clear leak summary:

```bash
gcc -std=c17 -g leak.c -o leak
valgrind --leak-check=full ./leak
```

The key part of its report:

```text
==1== HEAP SUMMARY:
==1==     in use at exit: 18 bytes in 3 blocks
==1== 18 bytes in 3 blocks are definitely lost in loss record 1 of 1
==1==    at 0x4846828: malloc (in /usr/libexec/valgrind/vgpreload_memcheck-amd64-linux.so)
==1==    by 0x1091D0: copy_text (leak.c:6)
==1==    by 0x109218: main (leak.c:15)
==1== ERROR SUMMARY: 1 errors from 1 contexts (suppressed: 0 from 0)
```

When your program is clean, Valgrind ends with `All heap blocks were freed -- no leaks are possible` and `ERROR SUMMARY: 0 errors`. Install it on Ubuntu with `sudo apt install valgrind`.

> [!WARNING]
> Don't combine the two: a program built with `-fsanitize=address` won't run under Valgrind. Make one build for each tool.

## GDB: watching a program run

Sanitizers find memory errors. For **logic** errors, where the program runs cleanly but gives the wrong answer, a **debugger** lets you pause the program and look inside. **GDB** is the GNU debugger (on macOS, the equivalent is `lldb`; VS Code's debugger works with either).

This program prints a wrong average:

```c
#include <stdio.h>

double average(const int values[], int count) {
    int total = 0;
    for (int i = 0; i < count; i++) {
        total += values[i];
    }
    return total / count;
}

int main(void) {
    int marks[] = {4, 5, 5, 3};
    printf("Average: %.2f\n", average(marks, 4));
    return 0;
}
```

```text
Average: 4.00
```

The real average is 17 / 4 = 4.25. Compile with `-g`, then start GDB:

```bash
gcc -std=c17 -Wall -Wextra -pedantic -g avg.c -o avg
gdb ./avg
```

Inside GDB, set a **breakpoint** on line 8 (the `return`), run, and inspect:

```text
(gdb) break 8
Breakpoint 1 at 0x11ad: file avg.c, line 8.
(gdb) run
Breakpoint 1, average (values=0x7fffffff5ce0, count=4) at avg.c:8
8	    return total / count;
(gdb) print total
$1 = 17
(gdb) print count
$2 = 4
(gdb) print total / count
$3 = 4
(gdb) print (double)total / count
$4 = 4.25
(gdb) backtrace
#0  average (values=0x7fffffff5ce0, count=4) at avg.c:8
#1  0x0000555555555206 in main () at avg.c:13
```

The sum is right; the division isn't. `total / count` is integer division. The fix is `return (double)total / count;`.

The GDB commands you'll use most:

| Command | What it does |
| --- | --- |
| `break 8` or `break average` | Pause at a line or when a function starts |
| `run` | Start the program |
| `next` | Run the current line and stop at the next one |
| `step` | Like `next`, but go **into** function calls |
| `print expr` | Show the value of a variable or expression |
| `backtrace` (`bt`) | Show the chain of function calls that led here |
| `continue` | Run until the next breakpoint |
| `quit` | Leave GDB |

When a program crashes with a segmentation fault, run it in GDB: it stops at the crash, and `backtrace` shows the exact line and how you got there.

## Example: a debugging routine

When a C program misbehaves, work through these steps in order:

1. **Warnings:** compile with `-Wall -Wextra -pedantic` and fix every warning.
2. **Sanitizers:** build with `-g -fsanitize=address,undefined` and run your tests. Fix the first report first.
3. **Leaks:** on Linux, LeakSanitizer reports at exit; double-check with Valgrind on a plain `-g` build.
4. **Logic:** if the output is still wrong, use GDB, or careful `printf` calls, to compare what the variables hold with what you expected.

## Try it

1. Compile the six-scores program with and without `-fsanitize=address` and compare what happens.
2. Fix the leak in `copy_text`'s caller, rebuild with ASan, and confirm no leak report appears.
3. In GDB, put a breakpoint on `average`, then use `next` repeatedly and `print total` to watch the sum grow until it reaches 17.
4. Write a program that reads `arr[10]` from a 10-element **local** array. What kind of error does ASan report? (A `stack-buffer-overflow`: the array is a local variable, so it lives on the stack.)

## Summary

- Undefined behaviour means a buggy C program may appear to work; don't trust output alone.
- `-fsanitize=address` (with `-g`) stops the program at out-of-bounds accesses and use after free, names the line, and on Linux reports leaks at exit. Add `undefined` to catch other undefined behaviour.
- Valgrind checks a plain `-g` build on Linux and summarises leaks; use separate builds for ASan and Valgrind.
- GDB pauses a program at breakpoints so you can print variables, step line by line and see the call chain.

## Key terms

- **AddressSanitizer (ASan):** A compiler feature that detects invalid memory accesses while the program runs.
- **LeakSanitizer:** The part of ASan that reports memory never freed.
- **Valgrind:** A Linux tool that runs a program under a checker to find memory errors and leaks.
- **Debugger:** A tool that pauses a running program so you can inspect it.
- **Breakpoint:** A place where the debugger pauses the program.
- **Backtrace:** The list of function calls that led to the current point.
- **Segmentation fault:** A crash caused by accessing memory the program isn't allowed to use.
