---
title: Reading input safely
module: 2
position: 2
minutes: 30
objectives:
  - Read numbers with scanf and check its return value
  - Read a whole line with fgets
  - Convert text to a number with strtol and detect invalid input
  - Repeat a prompt until the user types something valid
skills: [c-types-control-flow]
sources:
  - title: "cppreference.com: scanf, fscanf, sscanf"
    url: https://en.cppreference.com/w/c/io/fscanf
  - title: "cppreference.com: fgets"
    url: https://en.cppreference.com/w/c/io/fgets
  - title: "cppreference.com: strtol, strtoll"
    url: https://en.cppreference.com/w/c/string/byte/strtol
  - title: "SEI CERT C Coding Standard"
    url: https://www.sei.cmu.edu/library/sei-cert-c-and-c-coding-standards/
---

## Why this matters

Real users type unexpected things: letters where you want a number, an empty line, or far too much text. In Python, `int(input())` raises a clear error. In C, careless input code silently uses garbage values or, worse, writes past the end of memory. Reading input safely is one of the first professional habits to build in C.

## scanf and its return value

`scanf` reads formatted input. It uses the same kind of specifiers as `printf`, but needs the **address** of each variable, written with `&`, so it can store the value there. (You'll learn exactly what `&` means in the pointers lesson.)

The important part: `scanf` **returns how many values it successfully read**. Always check it:

```c
#include <stdio.h>

int main(void) {
    int age = 0;
    printf("How old are you? ");
    if (scanf("%d", &age) != 1) {
        printf("That's not a whole number.\n");
        return 1;
    }
    printf("Next year you'll be %d.\n", age + 1);
    return 0;
}
```

If the user types `19`:

```text
How old are you? 19
Next year you'll be 20.
```

If they type `nineteen`, `scanf` returns `0` and the program says so instead of using a garbage value. (`if` checks a condition; the next lesson covers it in detail.)

`scanf` has other traps. It leaves the rest of the line, including the newline, waiting in the input, which confuses the next read. And `%s` with no size limit will happily write more characters than your buffer holds. For anything beyond quick experiments, use the approach below.

## A safer pattern: fgets, then convert

Read the **whole line** as text first, then convert it.

### fgets reads a line

```c
char line[64];
fgets(line, sizeof line, stdin);
```

- `char line[64]` is a **buffer**: space for up to 64 characters. (Arrays and strings get their own lessons in module 4.)
- `fgets` reads from `stdin` (standard input, usually the keyboard) until the end of the line, but never more than `sizeof line - 1` characters, so it **can't overflow** the buffer.
- It keeps the newline character at the end, if there was room.
- It returns `NULL` if there's nothing more to read, for example when input is closed with Ctrl+D (Linux, macOS) or Ctrl+Z then Enter (Windows).

### strtol converts text to a number

`strtol` (string to long), declared in `stdlib.h`, converts the start of a string to a `long`. Its second argument tells you **where it stopped** reading, which lets you check that the user typed a number and nothing else:

```c
char *end;
long value = strtol(line, &end, 10);
```

- `10` means base 10, ordinary decimal numbers.
- If no digits were found at all, `end` points to the start of `line`.
- If the text continues after the number (like `12abc`), `end` points to the `a`.

## Example: ask until the answer is valid

This program keeps asking until it gets a whole number from 1 to 10:

```c
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    char line[64];
    long rating = 0;

    while (1) {
        printf("Rate the course from 1 to 10: ");
        if (fgets(line, sizeof line, stdin) == NULL) {
            printf("\nNo input. Goodbye.\n");
            return 1;
        }

        char *end;
        errno = 0;
        rating = strtol(line, &end, 10);

        if (end == line) {
            printf("Please type a number.\n");
        } else if (*end != '\n' && *end != '\0') {
            printf("Please type only a number.\n");
        } else if (errno == ERANGE || rating < 1 || rating > 10) {
            printf("The number must be from 1 to 10.\n");
        } else {
            break;
        }
    }

    printf("Thanks! You rated it %ld.\n", rating);
    return 0;
}
```

A run where the user makes three mistakes first:

```text
Rate the course from 1 to 10: great
Please type a number.
Rate the course from 1 to 10: 9 out of 10
Please type only a number.
Rate the course from 1 to 10: 42
The number must be from 1 to 10.
Rate the course from 1 to 10: 9
Thanks! You rated it 9.
```

How it works:

- `while (1)` repeats forever until `break` jumps out. Loops are covered properly in module 3.
- `end == line` means no digits were read.
- `*end` is the character where conversion stopped. If it isn't the newline `'\n'` or the end of the text `'\0'`, there was extra text after the number.
- `strtol` sets `errno` to `ERANGE` if the number is too big for a `long`. `errno` is a global error variable from `errno.h`, so we reset it to `0` before calling.
- `%ld` prints a `long`.

> [!TIP]
> For decimal numbers, `strtod` (string to double) works the same way as `strtol` and returns a `double`.

## Try it

1. Change the example to accept a temperature from -50 to 50.
2. Run it and type `   7` (with spaces in front). Does it work? Why? (`strtol` skips leading spaces.)
3. Run it and type a 30-digit number. Which message do you get? (The range message, because `strtol` sets `ERANGE`.)
4. Remove the `if (... != 1)` check from the `scanf` example, type a word, and see what age it prints.

Expected for 4: the program prints `Next year you'll be 1.`, because `age` keeps its starting value `0` when `scanf` fails. Without the initialisation, it could print any number.

## Summary

- `scanf` returns the number of values it read; always check it.
- Prefer `fgets(buffer, sizeof buffer, stdin)` to read a whole line without overflowing the buffer; it returns `NULL` at the end of input.
- Convert with `strtol` (or `strtod`), and use its end pointer to reject empty or partly numeric input.
- Check `errno == ERANGE` for numbers too large for the type, then check your own range.
- Loop until the input is valid instead of trusting the user.

## Key terms

- **Standard input (stdin):** The input stream a program reads from, usually the keyboard.
- **Buffer:** A block of memory set aside to hold data, such as a line of text.
- **fgets:** A function that reads one line into a buffer, never writing more than its size.
- **strtol:** A function that converts the start of a string to a long and reports where it stopped.
- **errno:** A global variable that library functions set to an error code, such as ERANGE.
- **EOF (end of file):** The point where there is no more input to read.
