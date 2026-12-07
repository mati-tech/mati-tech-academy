---
title: Programs in several files
module: 3
position: 3
minutes: 35
objectives:
  - Split a program into a header file and source files
  - Use include guards and keep helper functions private with static
  - Compile and link several files together
  - Build a project with a Makefile that recompiles only what changed
skills: [c-functions-modules, c-compiling]
sources:
  - title: "GNU make manual"
    url: https://www.gnu.org/software/make/manual/make.html
  - title: "cppreference.com: Source file inclusion (#include)"
    url: https://en.cppreference.com/w/c/preprocessor/include
  - title: "cppreference.com: Storage-class specifiers (static)"
    url: https://en.cppreference.com/w/c/language/storage_duration
  - title: "GCC manual: Options Controlling the Kind of Output"
    url: https://gcc.gnu.org/onlinedocs/gcc/Overall-Options.html
---

## Why this matters

Real C programs aren't one file. The Linux kernel has tens of thousands of them. Splitting code into files keeps each one short and focused, lets several people work at once, and lets you reuse a group of functions in other projects. It also speeds up building: when you change one file, only that file needs recompiling. This lesson shows the standard way C projects are organised.

## The idea: interface and implementation

A C **module** is usually a pair of files:

- a **header file** (`.h`) with the **declarations**: prototypes, constants and types other files need. It's the module's public **interface**.
- a **source file** (`.c`) with the **definitions**: the actual code.

Other files `#include` the header to learn what the module offers, without seeing how it works.

## Example: a temperature module

Three files, in one folder. First, the header:

```c
// file: convert.h
#ifndef CONVERT_H
#define CONVERT_H

double celsius_to_fahrenheit(double c);
double fahrenheit_to_celsius(double f);
const char *describe(double celsius);

#endif
```

Then the implementation:

```c
// file: convert.c
#include "convert.h"

static int is_below_freezing(double celsius) {
    return celsius < 0.0;
}

double celsius_to_fahrenheit(double c) {
    return c * 9.0 / 5.0 + 32.0;
}

double fahrenheit_to_celsius(double f) {
    return (f - 32.0) * 5.0 / 9.0;
}

const char *describe(double celsius) {
    if (is_below_freezing(celsius)) {
        return "freezing";
    }
    if (celsius < 20.0) {
        return "cool";
    }
    return "warm";
}
```

And the program that uses it:

```c
// file: main.c
#include <stdio.h>

#include "convert.h"

int main(void) {
    double temps[] = {-5.0, 12.5, 28.0};
    for (int i = 0; i < 3; i++) {
        double c = temps[i];
        printf("%6.1f C = %6.1f F (%s)\n", c, celsius_to_fahrenheit(c), describe(c));
    }
    printf("98.6 F = %.1f C\n", fahrenheit_to_celsius(98.6));
    return 0;
}
```

What's new here:

- `#include "convert.h"` uses **quotes**, not angle brackets. Quotes mean "look in my project folder first"; angle brackets are for system headers like `<stdio.h>`.
- `const char *` is the type of a piece of text that the function returns. You'll understand it fully after the strings and pointers lessons; for now, read it as "a string you're not allowed to change".
- `static` in front of `is_below_freezing` makes it **private to convert.c**: other files can't call it. Use `static` for helper functions that aren't part of the interface.

### Include guards

The `#ifndef CONVERT_H` / `#define CONVERT_H` / `#endif` lines are an **include guard**. If a header gets included twice in one file (which happens easily when headers include other headers), the second copy is skipped instead of causing "redefinition" errors. Every header you write should have one, with a name based on the file name. Many compilers also accept the shorter `#pragma once`, but it isn't part of the C standard.

## Building several files

The simplest way is to give GCC all the `.c` files at once (never the `.h` files: they're pulled in by `#include`):

```bash
gcc -std=c17 -Wall -Wextra -pedantic -g main.c convert.c -o temps
./temps
```

```text
  -5.0 C =   23.0 F (freezing)
  12.5 C =   54.5 F (cool)
  28.0 C =   82.4 F (warm)
98.6 F = 37.0 C
```

Behind the scenes, GCC compiles each `.c` file into an object file and links them. You can do the steps yourself:

```bash
gcc -std=c17 -Wall -Wextra -pedantic -g -c convert.c     # makes convert.o
gcc -std=c17 -Wall -Wextra -pedantic -g -c main.c        # makes main.o
gcc convert.o main.o -o temps                            # links them
```

Now if you change only `main.c`, you only need to recompile `main.c` and link again. In a big project, that saves minutes on every build. Keeping track of what needs rebuilding is exactly what **make** does.

## Makefiles

`make` reads a file called `Makefile` that lists **targets** (files to build), what each depends on, and the command that builds it:

```make
CC = gcc
CFLAGS = -std=c17 -Wall -Wextra -pedantic -g

temps: main.o convert.o
	$(CC) main.o convert.o -o temps

main.o: main.c convert.h
	$(CC) $(CFLAGS) -c main.c

convert.o: convert.c convert.h
	$(CC) $(CFLAGS) -c convert.c

clean:
	rm -f temps *.o
```

How to read it:

- `CC` and `CFLAGS` are **variables**; `$(CFLAGS)` inserts their value, so the warning options are written once.
- `temps: main.o convert.o` means "`temps` depends on these two object files". The indented line under it is the **recipe** that builds it.
- `main.o` depends on `main.c` **and** `convert.h`, because `main.c` includes the header. If the header changes, `main.o` is rebuilt.
- `clean` isn't a file: it's a handy command to delete everything that was built.

> [!WARNING]
> Each recipe line must start with a **tab character**, not spaces. If you see `Makefile:5: *** missing separator.  Stop.`, your editor put spaces there. In VS Code, the status bar shows "Spaces" or "Tab Size"; Makefiles need real tabs.

Run it:

```bash
make
```

```text
gcc -std=c17 -Wall -Wextra -pedantic -g -c main.c
gcc -std=c17 -Wall -Wextra -pedantic -g -c convert.c
gcc main.o convert.o -o temps
```

Run `make` again straight away and nothing is compiled; it prints `make: 'temps' is up to date.` Now edit only `main.c` (add a `printf`, say) and run `make`:

```text
gcc -std=c17 -Wall -Wextra -pedantic -g -c main.c
gcc main.o convert.o -o temps
```

Only `main.c` was recompiled. `make clean` deletes `temps` and the `.o` files. make decides what to rebuild by comparing file modification times: a target is rebuilt when any file it depends on is newer.

## Try it

1. Add a function `double celsius_to_kelvin(double c)` (add 273.15) to the module: its prototype goes in `convert.h`, its code in `convert.c`. Use it in `main.c` and rebuild with `make`.
2. Try to call `is_below_freezing` from `main.c` (add a prototype for it in `main.c`). What error do you get, and at which stage? (A linker error, `undefined reference to 'is_below_freezing'`, because `static` hides it from other files.)
3. Replace the recipe tabs with spaces in your Makefile and run `make` to see the "missing separator" error, then put the tabs back.

## Summary

- Put declarations in a `.h` header and definitions in a `.c` file; include project headers with quotes.
- Protect every header with an include guard (`#ifndef` / `#define` / `#endif`).
- `static` makes a function private to its file.
- Build by passing all `.c` files to GCC, or compile each with `-c` and link the `.o` files.
- A Makefile lists targets, their dependencies and recipes (indented with tabs); `make` rebuilds only what changed, and `make clean` removes build output.

## Key terms

- **Header file:** A `.h` file with declarations that other files include.
- **Interface:** The functions and types a module makes available to other code.
- **Include guard:** Preprocessor lines that stop a header's contents from being included twice.
- **static function:** A function visible only inside its own source file.
- **Makefile:** A file of build rules read by `make`.
- **Target:** A file (or named action, like `clean`) that a Makefile rule builds.
- **Dependency:** A file a target needs; when it changes, the target is rebuilt.
