---
title: From source code to program
module: 1
position: 3
minutes: 25
objectives:
  - "Explain the three stages of building a C program: preprocessing, compiling and linking"
  - Tell compiler errors, compiler warnings and linker errors apart
  - Read and fix the first error in a list of compiler messages
skills: [c-compiling]
sources:
  - title: "GCC manual: Options Controlling the Kind of Output"
    url: https://gcc.gnu.org/onlinedocs/gcc/Overall-Options.html
  - title: "cppreference.com: Preprocessor"
    url: https://en.cppreference.com/w/c/preprocessor
  - title: "GNU C Language Introduction and Reference Manual"
    url: https://www.gnu.org/software/c-intro-and-ref/manual/c-intro-and-ref.html
---

## Why this matters

When you type `gcc hello.c -o hello`, it looks like one step, but GCC actually runs several tools one after another. Knowing what each stage does tells you **where** an error came from, and that tells you how to fix it. A missing semicolon, a misspelled variable and a missing library each break a different stage, with very different messages.

## The three stages

```text
hello.c  --preprocess-->  expanded source  --compile-->  hello.o  --link-->  hello
(your code)              (#include pasted in)           (object file)        (executable)
```

### 1. Preprocessing

The **preprocessor** handles lines that start with `#`. It works on text, before any real C is understood:

- `#include <stdio.h>` is replaced by the whole contents of the file `stdio.h`, which declares `printf` and friends.
- `#define NAME value` creates a **macro**: every later `NAME` in the code is replaced by `value`.

Here's a program with a macro:

```c
#include <stdio.h>

#define GREETING "Good morning"

int main(void) {
    printf("%s!\n", GREETING);
    return 0;
}
```

You can stop GCC after preprocessing with `-E` and look at the result:

```bash
gcc -std=c17 -E greet.c | tail -5
```

```text
# 5 "greet.c"
int main(void) {
    printf("%s!\n", "Good morning");
    return 0;
}
```

`GREETING` has been replaced by the text `"Good morning"`. Run `gcc -std=c17 -E greet.c | wc -l` and you'll see the expanded file is hundreds of lines long: that's `stdio.h` pasted in. (`%s` in `printf` prints a string; you'll meet the other format codes in the next module.)

### 2. Compiling

The **compiler** turns the expanded C into machine code for your processor. This is where your C is checked: syntax, types, unknown names. The result is an **object file** (`.o`). It contains your machine code, but not yet the code for `printf`, which lives in the C standard library. You can stop here with `-c`:

```bash
gcc -std=c17 -Wall -Wextra -pedantic -c greet.c
```

This creates `greet.o`. You can't run it yet.

### 3. Linking

The **linker** joins your object files with the libraries they use, such as the C standard library, and produces the executable:

```bash
gcc greet.o -o greet
./greet
```

```text
Good morning!
```

When a program is split into several `.c` files (module 3), each is compiled to its own `.o` file and the linker combines them all.

## Three kinds of messages

| Kind | Stage | Does it build? | Typical cause |
| --- | --- | --- | --- |
| **Compiler error** | Compiling | No | Missing `;`, misspelled name, wrong syntax |
| **Compiler warning** | Compiling | Yes, but probably wrong | Unused variable, wrong `printf` format |
| **Linker error** | Linking | No | A function was declared but its code was never provided |

### A compiler error

```c
#include <stdio.h>

int main(void) {
    int total = 10;
    printf("%d\n", totl);
    return 0;
}
```

```text
typo.c:5:20: error: 'totl' undeclared (first use in this function); did you mean 'total'?
```

`totl` is a typo. The compiler even suggests the fix. Notice it **also** warns that `total` is unused: one mistake can cause several messages.

> [!TIP]
> Always fix the **first** error first, then compile again. Later messages are often side effects of the first one and disappear once it's fixed.

### A linker error

```c
#include <stdio.h>

double circle_area(double radius);

int main(void) {
    printf("%.2f\n", circle_area(2.0));
    return 0;
}
```

The line `double circle_area(double radius);` promises the compiler that a function called `circle_area` exists, so compiling succeeds. But its code is never written, so linking fails:

```text
area.c:(.text+0x15): undefined reference to `circle_area'
collect2: error: ld returned 1 exit status
```

`ld` is the linker. **"Undefined reference"** always means the linker couldn't find the code for a name: you forgot to write the function, forgot to compile one of your files, or forgot to link a library.

## Example: linking a library

The square-root function `sqrt` is declared in `math.h`, but on Linux its code is in a separate maths library that isn't linked automatically:

```c
#include <math.h>
#include <stdio.h>

int main(void) {
    double x = 2.0;
    printf("%f\n", sqrt(x));
    return 0;
}
```

```bash
gcc -std=c17 -Wall sq.c -o sq
```

```text
sq.c:(.text+0x23): undefined reference to `sqrt'
```

Add `-lm` (link the library called `m`) at the **end** of the command:

```bash
gcc -std=c17 -Wall sq.c -o sq -lm
./sq
```

```text
1.414214
```

On macOS the maths functions are part of the main system library, so `-lm` isn't needed, but adding it does no harm.

## Try it

For each message, say which stage produced it and what you'd do:

1. `error: expected ';' before 'return'`
2. `undefined reference to 'print_report'`
3. `warning: unused variable 'count' [-Wunused-variable]`
4. You wrote `#define MAX 100` and then used `MAX` in your code. What does the compiler actually see?

Answers: 1. Compiler error: add the missing semicolon. 2. Linker error: write `print_report`, or compile and link the file that contains it. 3. Compiler warning: remove the variable or use it. 4. The number `100`; the preprocessor replaced `MAX` before compiling.

## Summary

- Building a C program has three stages: preprocessing (`#include`, `#define`), compiling (C to object code) and linking (object files plus libraries to an executable).
- `gcc -E` stops after preprocessing; `gcc -c` stops after compiling and produces a `.o` file.
- Compiler errors stop the build; warnings let it build but usually point to bugs; linker errors mean code for a name is missing.
- Fix the first error first. "Undefined reference" is a linker problem.
- Some libraries must be linked explicitly, such as the maths library with `-lm` on Linux.

## Key terms

- **Preprocessor:** The first stage, which handles `#include` and `#define` by editing the source text.
- **Macro:** A name defined with `#define` that the preprocessor replaces with its value.
- **Header file:** A `.h` file of declarations, such as `stdio.h`, pulled in with `#include`.
- **Object file:** The compiled machine code of one source file (`.o`), not yet linked.
- **Linker:** The tool that combines object files and libraries into an executable.
- **Undefined reference:** A linker error meaning the code for a function or variable could not be found.
