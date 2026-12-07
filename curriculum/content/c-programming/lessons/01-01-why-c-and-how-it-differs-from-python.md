---
title: Why C, and how it differs from Python
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Explain where C is used and why it is still important
  - Compare compiled C with interpreted Python
  - Describe what "closer to the hardware" means in practice
skills: [c-compiling]
sources:
  - title: "GNU C Language Introduction and Reference Manual"
    url: https://www.gnu.org/software/c-intro-and-ref/manual/c-intro-and-ref.html
  - title: "ISO/IEC 9899:2024, Programming languages: C"
    url: https://www.iso.org/standard/82075.html
  - title: "The Python Tutorial: Using the Python Interpreter"
    url: https://docs.python.org/3/tutorial/interpreter.html
---

## Why this matters

When you run a Python program, a lot happens that you never see: something reads your code, decides what each line means, finds memory for your lists and gives it back when you're done. Much of that machinery, including the standard Python interpreter itself, is written in **C**.

C is the language underneath a huge amount of software: operating system kernels such as Linux, databases such as PostgreSQL and SQLite, the firmware inside routers and washing machines, and the interpreters of other languages. Learning C shows you what a computer really does with your program. That understanding makes you a better programmer in any language, and it opens doors to embedded systems, operating systems, security and high-performance computing.

## What C is

C is a **general-purpose, compiled programming language** created in the early 1970s at Bell Labs, where it was used to write the Unix operating system. It is standardised by ISO: the current version is **C23**, published in 2024 as ISO/IEC 9899:2024. Older versions you'll see mentioned are C89, C99, C11 and C17.

C is small. It has few keywords and a small standard library. That simplicity is its strength: C maps closely onto how a processor works, so a C program can be very fast and use very little memory.

## Compiled versus interpreted

The biggest practical difference from Python is **when your code is translated** into something the processor can run.

| | Python | C |
| --- | --- | --- |
| How it runs | An **interpreter** reads and runs your source code each time | A **compiler** translates the whole program into a machine-code file once; you then run that file |
| When errors appear | Many errors appear only when the faulty line runs | Many errors are caught by the compiler **before** the program runs |
| Speed | Slower, because translation happens while running | Usually much faster |
| What you share | The `.py` source file (the user needs Python installed) | A ready-to-run program for one type of computer and operating system |

Here is the same tiny program in both languages. In Python:

```python
print("Hello from Python")
```

You run it with `python3 hello.py`, and the interpreter runs it immediately.

In C:

```c
#include <stdio.h>

int main(void) {
    printf("Hello from C\n");
    return 0;
}
```

You first **compile** it, which creates a new file called an **executable**, and then you run that file:

```bash
gcc hello.c -o hello
./hello
```

```text
Hello from C
```

You'll set up a compiler in the next lesson. For now, notice how much more C asks you to write.

## What "closer to the hardware" means

Python looks after many details for you. C hands them to you.

### You declare types

In Python a variable can hold anything. In C you say what **type** each variable has, and it keeps that type:

```c
int count = 10;        /* a whole number */
double price = 49.90;  /* a number with a fractional part */
char grade = 'A';      /* a single character */
```

The type tells the compiler how many bytes of memory to reserve and how to interpret them.

### You manage memory

A Python list grows when you append to it. A C array has a fixed size that you choose. If you need memory whose size you only know while the program runs, you ask for it explicitly and must give it back when you're done. You'll learn this in module 5.

### Mistakes are not always caught

Python stops with a clear error if you read past the end of a list. C usually does **not** check: reading or writing outside an array can silently corrupt other data or crash the program later. The C standard calls this **undefined behaviour**. Much of being a good C programmer is avoiding these mistakes and using tools that find them, which this course covers.

> [!WARNING]
> Many serious security problems, such as buffer overflows, come from these unchecked mistakes in C code. That's why this course turns on compiler warnings from day one and teaches you to use bug-finding tools.

## Where C is used today

- **Operating systems:** the Linux kernel and large parts of Windows and macOS.
- **Embedded systems:** microcontrollers in cars, medical devices, routers and household appliances, where memory is small and speed matters.
- **Databases and servers:** PostgreSQL, SQLite and the nginx web server are written in C.
- **Language runtimes:** the standard Python interpreter is often called CPython because it's written in C.
- **Libraries other languages call:** fast maths, compression and cryptography libraries are often C code used from Python, Java and others.

## Example

Imagine you need to add up the numbers from 1 to 100 million. The logic is the same in both languages:

```python
total = 0
for i in range(1, 100_000_001):
    total += i
print(total)
```

```c
#include <stdio.h>

int main(void) {
    long long total = 0;
    for (long long i = 1; i <= 100000000; i++) {
        total += i;
    }
    printf("%lld\n", total);
    return 0;
}
```

Both print `5000000050000000`. The C version runs far faster, because by the time it runs it's already machine code, and the compiler may even optimise the loop. You also see the price: you had to choose a type, `long long`, big enough for the result. An `int` is usually 32 bits and can't hold a number this large.

## Try it

Answer these in a sentence or two each, then compare with the summary below.

1. A friend sends you a C program as an executable file. Why might it not run on your computer if you use a different operating system?
2. Why can C catch some mistakes that Python only finds when the program runs?
3. Name two kinds of software where C's speed and small memory use matter.

Answers: 1. An executable is machine code for one kind of processor and operating system; you'd need to compile the source code for your own system. 2. The compiler checks the whole program, including types, before it runs. 3. For example: operating systems, embedded devices, databases.

## Summary

- C is a small, fast, compiled language that underpins operating systems, devices, databases and other languages' runtimes.
- A compiler translates C source code into an executable before it runs; Python is interpreted while it runs.
- In C you declare a type for every variable and manage memory yourself.
- C doesn't check many mistakes for you; these cause undefined behaviour, so warnings and bug-finding tools matter.
- The current standard is C23 (ISO/IEC 9899:2024).

## Key terms

- **Compiler:** A program that translates source code into machine code before the program runs.
- **Interpreter:** A program that reads and runs source code directly, line by line.
- **Executable:** A file of machine code that the operating system can run.
- **Type:** The kind of value a variable holds, which decides its size in memory and the operations allowed on it.
- **Undefined behaviour:** What happens when a C program breaks the language's rules: the standard promises nothing, so it may crash, misbehave or seem to work.
- **C23:** The current C standard, published as ISO/IEC 9899:2024.
