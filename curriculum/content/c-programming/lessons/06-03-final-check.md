---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Show the course outcomes in a practical final quiz
skills: [c-compiling, c-types-control-flow, c-functions-modules, c-arrays-strings, c-pointers-memory, c-structs, c-file-io, debugging]
sources:
  - title: "GNU C Language Introduction and Reference Manual"
    url: https://www.gnu.org/software/c-intro-and-ref/manual/c-intro-and-ref.html
  - title: "cppreference.com: C reference"
    url: https://en.cppreference.com/w/c
  - title: "SEI CERT C Coding Standard"
    url: https://www.sei.cmu.edu/library/sei-cert-c-and-c-coding-standards/
---

## You've reached the end of the line

You started by compiling "Hello, C!" and now you can build multi-file programs that manage their own memory, read and write files and take command-line arguments, and you know how to prove they're free of memory bugs. This lesson reviews the whole course, then a final quiz checks that it has stuck. After that comes the capstone project.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Getting started | Explain why C is fast and close to the hardware; install GCC or Clang; compile with `-std=c17 -Wall -Wextra -pedantic -g`; tell preprocessing, compiling and linking apart; read errors, warnings and "undefined reference" |
| 2. Data, input and decisions | Choose types; print with matching `printf` specifiers; predict integer division and casts; keep money in whole kopecks; read input with `fgets` and `strtol` and reject bad input; write `if`, `else if` and `switch`; avoid `=` versus `==` |
| 3. Loops and functions | Write `while`, `for` and `do-while` loops without off-by-one errors; write functions with prototypes; explain pass by value; test with `assert`; split code into `.h` and `.c` files with include guards; build with a Makefile |
| 4. Arrays, strings and pointers | Work with arrays and pass their length; handle null-terminated strings with `strlen`, `strcmp` and `snprintf`; use `&` and `*`; change a caller's variables through pointers; check for `NULL` |
| 5. Structures and memory | Model records with `struct`, `typedef` and `enum`; use `.` and `->`; allocate with `malloc` and `realloc` and free exactly once; find bugs with AddressSanitizer, Valgrind and GDB |
| 6. Files and real programs | Open, read, write and close files with full error checks; use `stderr`, `perror` and exit codes; read `argc` and `argv`; build a Unix-style tool |

## Five ideas to remember

1. **Turn on warnings, and fix every one.** `-Wall -Wextra -pedantic` catches wrong `printf` formats, `=` in conditions, unused variables and undeclared functions before they become bugs.
2. **C doesn't check for you.** Array bounds, string terminators, `NULL` pointers and integer limits are your responsibility. Breaking the rules is undefined behaviour, which can look like success.
3. **Always pass sizes.** Functions that take arrays or buffers also take their length; `fgets`, `snprintf` and field widths like `%63s` are given the buffer size so they can't overflow.
4. **Every allocation has one owner.** Whoever allocates decides who frees, exactly once. Check every `malloc` and `fopen` for failure.
5. **Prove it with tools.** Develop with `-g -fsanitize=address,undefined`, check leaks with Valgrind, and use a debugger instead of guessing.

## The habits of a careful C programmer

| Habit | Why |
| --- | --- |
| Initialise every variable | Reading an uninitialised local is undefined behaviour |
| Check every return value that can signal failure | `scanf`, `strtol`, `malloc`, `fopen`, `fclose` can all fail |
| Use `const` for things you only read | The compiler stops accidental changes |
| Keep functions short with clear names | Small functions are easier to test with `assert` |
| Write error messages to `stderr` and return a failure status | Scripts and users can tell that something went wrong |
| Document who frees returned memory | Prevents leaks and double frees |

## Where to go next

C opens several paths in this Academy: embedded systems and firmware, IoT, robotics, operating systems, security research such as malware analysis and reverse engineering, and high-performance computing. Whichever you choose, keep the reference sites from this course close: cppreference.com for the language and library, the GCC manual for compiler options, and the SEI CERT C Coding Standard for secure coding rules.

## Summary

- You can compile, structure, test and debug real C programs.
- The core discipline is the same everywhere: warnings on, sizes passed, return values checked, memory owned, and tools to prove it.
- The final quiz below covers all six modules; then build the capstone.

## Key terms

- **Toolchain:** The compiler, linker, make and debugging tools used together to build programs.
- **Sanitizer:** A compiler feature that adds run-time checks for bugs such as invalid memory access.
- **Defensive programming:** Writing code that checks inputs and results instead of assuming they're valid.
