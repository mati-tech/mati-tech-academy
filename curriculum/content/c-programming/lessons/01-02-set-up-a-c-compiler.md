---
title: Set up a C compiler
module: 1
position: 2
minutes: 30
objectives:
  - Install GCC or Clang on Linux, Windows (WSL) or macOS
  - Compile and run a first C program from the terminal
  - Turn on compiler warnings and explain what each option does
skills: [c-compiling]
sources:
  - title: "Microsoft Learn: How to install Linux on Windows with WSL"
    url: https://learn.microsoft.com/en-us/windows/wsl/install
  - title: "Apple Developer: Installing the command-line tools"
    url: https://developer.apple.com/documentation/xcode/installing-the-command-line-tools
  - title: "GCC manual: Options to Request or Suppress Warnings"
    url: https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html
  - title: "GCC manual: Language Standards Supported by GCC"
    url: https://gcc.gnu.org/onlinedocs/gcc/Standards.html
  - title: "Visual Studio Code: C/C++ for Visual Studio Code"
    url: https://code.visualstudio.com/docs/languages/cpp
---

## Why this matters

C programs have to be compiled before they run, so the first tool you need is a **compiler**. The two most widely used free C compilers are **GCC** (the GNU Compiler Collection) and **Clang**. Both are excellent, and everything in this course works with either. In this lesson you'll install one, compile your first program and switch on the warnings that will save you hours of debugging.

## Install a compiler

Choose your operating system. Each set of steps installs a compiler and the `make` tool, which you'll use in module 3.

### Linux (Ubuntu or Debian)

Open a terminal and run:

```bash
sudo apt update
sudo apt install build-essential
```

`build-essential` is a package that installs GCC, `make` and the standard C library headers. On Fedora, run `sudo dnf install gcc make` instead.

### Windows: use WSL

The simplest way to get the same tools as Linux on Windows 10 or 11 is **WSL** (Windows Subsystem for Linux), which runs a real Linux system inside Windows.

1. Open **PowerShell as Administrator** (right-click the Start button and choose Terminal (Admin) or Windows PowerShell (Admin)).
2. Run `wsl --install` and restart the computer when asked. This installs Ubuntu by default.
3. Open **Ubuntu** from the Start menu, create a Linux username and password, and then run the two Linux commands above.

From now on, do this course's work inside the Ubuntu terminal.

### macOS

Open Terminal and run:

```bash
xcode-select --install
```

A window asks you to install the **command-line tools**; accept it. This installs Clang and `make`. On a Mac, the `gcc` command is actually Clang under another name, so the commands in this course work as written.

### Check that it worked

```bash
gcc --version
```

You should see a version line, for example `gcc (Ubuntu 13.3.0-6ubuntu2~24.04) 13.3.0` on Ubuntu 24.04, or `Apple clang version …` on a Mac. Any recent version is fine.

## An editor

You can write C in any text editor. This course uses **VS Code** with Microsoft's **C/C++ extension**, which adds colouring, error highlighting and debugging. Install VS Code, open the Extensions view and install "C/C++" by Microsoft. If you use WSL, also install the "WSL" extension and open your project from the Ubuntu terminal with `code .`.

## Your first program

Create a folder for the course and a file called `hello.c`:

```bash
mkdir -p ~/c-course
cd ~/c-course
code hello.c
```

Type this program exactly:

```c
#include <stdio.h>

int main(void) {
    printf("Hello, C!\n");
    return 0;
}
```

What each part means:

- `#include <stdio.h>` brings in the declarations for standard input and output, including `printf`.
- `int main(void)` is where every C program starts. `int` means it gives back a whole number when it finishes; `void` means it takes no arguments here.
- The curly braces `{ }` hold the function's **body**. Every statement ends with a semicolon `;`.
- `printf("Hello, C!\n");` prints text. `\n` is a **newline**: C doesn't add one for you.
- `return 0;` ends `main` and reports **success** to the operating system. A non-zero value means something went wrong.

## Compile and run

Back in the terminal, in the same folder:

```bash
gcc -std=c17 -Wall -Wextra -pedantic -g hello.c -o hello
./hello
```

```text
Hello, C!
```

The first line compiles `hello.c` into an executable called `hello`. The second runs it: `./` means "the file in this folder".

The options you'll use all course:

| Option | What it does |
| --- | --- |
| `-std=c17` | Compile as standard C17, so your code follows the standard instead of compiler extensions |
| `-Wall` | Turn on a large set of warnings about questionable code |
| `-Wextra` | Turn on extra warnings that `-Wall` doesn't include |
| `-pedantic` | Warn about anything the standard doesn't allow |
| `-g` | Include debugging information, used by debuggers in module 5 |
| `-o hello` | Name the output file `hello` (without it, GCC uses `a.out`) |

> [!NOTE]
> Why C17 and not the newer C23? Newer compilers support C23 (GCC 15 uses it by default), but many systems still have compilers where C23 support is incomplete. Everything in this course is valid C17, and it also compiles as C23.

> [!TIP]
> Treat every warning as a bug until you've understood it. Professional teams often add `-Werror`, which turns warnings into errors so code with warnings can't be built.

## Example: warnings catch real bugs

This program has two mistakes. Save it as `warn.c`:

```c
#include <stdio.h>

int main(void) {
    int apples = 5;
    int unused;
    printf("I have %d apples\n", apples);
    printf("Total: %d\n");
    return 0;
}
```

Compile it with warnings on:

```bash
gcc -std=c17 -Wall -Wextra -pedantic -g warn.c -o warn
```

GCC compiles it, but reports:

```text
warn.c:7:21: warning: format '%d' expects a matching 'int' argument [-Wformat=]
warn.c:5:9: warning: unused variable 'unused' [-Wunused-variable]
```

Each message gives the **file**, **line** and **column** (`warn.c:7:21` is line 7, column 21), a description and, in square brackets, the warning's name. The first warning is a real bug: `printf` was told to print a number but was given none, so it would print whatever happens to be in memory. Compile the same file with just `gcc warn.c -o warn` and the unused-variable warning disappears, because `-Wall` is what turns it on. That's why you always compile with warnings.

Fix both lines (delete `int unused;` and change the last `printf` to `printf("Total: %d\n", apples);`), compile again, and the warnings are gone.

## Try it

1. Change `hello.c` to print your name on a second line, then compile and run it.
2. Remove the semicolon after `printf(...)` and compile. Read the error: which line does it point to?
3. After running `./hello`, type `echo $?`. It prints the value `main` returned. Change `return 0;` to `return 3;`, recompile, run, and check again.

Expected: 2. GCC reports `error: expected ';' before 'return'` and points at the end of the `printf` line, even showing where the `;` belongs. With older compilers or other mistakes, the line reported can be the one **after** the real problem, so always check the line above too. 3. `echo $?` prints `0` first, then `3`.

## Summary

- Install GCC with `build-essential` on Ubuntu, through WSL on Windows, or Clang with `xcode-select --install` on macOS.
- Every C program starts in `main`; `return 0;` means success.
- Compile with `gcc -std=c17 -Wall -Wextra -pedantic -g file.c -o name`, then run with `./name`.
- Warnings point to real bugs; read the file, line and column, and fix every one.

## Key terms

- **GCC:** The GNU Compiler Collection, a free compiler for C and other languages.
- **Clang:** A free C compiler from the LLVM project, used by default on macOS.
- **WSL:** Windows Subsystem for Linux, which runs a Linux system inside Windows.
- **main:** The function where every C program starts running.
- **Exit status:** The number a program returns to the operating system when it ends; 0 means success.
- **Compiler warning:** A message about code that compiles but is probably wrong.
