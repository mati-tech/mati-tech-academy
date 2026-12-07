---
title: Command-line arguments
module: 6
position: 2
minutes: 30
objectives:
  - Read command-line arguments with argc and argv
  - Validate arguments and print a usage message when they're wrong
  - Build a small command-line tool that reads files named on the command line or standard input
skills: [c-file-io]
sources:
  - title: "cppreference.com: Main function"
    url: https://en.cppreference.com/w/c/language/main_function
  - title: "cppreference.com: strtol, strtoll"
    url: https://en.cppreference.com/w/c/string/byte/strtol
  - title: "cppreference.com: fgetc, getc"
    url: https://en.cppreference.com/w/c/io/fgetc
  - title: "cppreference.com: EXIT_SUCCESS, EXIT_FAILURE"
    url: https://en.cppreference.com/w/c/program/EXIT_status
---

## Why this matters

`gcc hello.c -o hello`, `ls -l`, `grep error app.log`: the tools you've used all course take their instructions as **command-line arguments**. Writing your programs the same way makes them easy to use in scripts, to combine with other tools through pipes, and to run on servers with no graphical interface. Many real C programs are exactly this: small, reliable command-line tools.

## argc and argv

To receive arguments, declare `main` like this:

```c
int main(int argc, char *argv[])
```

- `argc` (argument count) is how many arguments there are, **including the program's name**.
- `argv` (argument vector) is an array of strings: `argv[0]` is the program name, `argv[1]` the first real argument, and so on. `argv[argc]` is always `NULL`.

```c
#include <stdio.h>

int main(int argc, char *argv[]) {
    printf("argc = %d\n", argc);
    for (int i = 0; i < argc; i++) {
        printf("argv[%d] = \"%s\"\n", i, argv[i]);
    }
    return 0;
}
```

Running `./args hello "two words" 42` prints:

```text
argc = 4
argv[0] = "./args"
argv[1] = "hello"
argv[2] = "two words"
argv[3] = "42"
```

The **shell** splits the command line into arguments at spaces; quotes keep `"two words"` together. Every argument arrives as a **string**, even `42`. Convert numbers yourself, with `strtol` as in module 2.

## Validating arguments and printing usage

A good tool checks its arguments and, when they're wrong, prints a short **usage message** to `stderr` and exits with a failure status:

```c
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[]) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s WORD COUNT\n", argv[0]);
        return EXIT_FAILURE;
    }

    char *end;
    errno = 0;
    long count = strtol(argv[2], &end, 10);
    if (end == argv[2] || *end != '\0' || errno == ERANGE || count < 1 || count > 100) {
        fprintf(stderr, "%s: COUNT must be a whole number from 1 to 100\n", argv[0]);
        return EXIT_FAILURE;
    }

    for (long i = 0; i < count; i++) {
        printf("%s%s", argv[1], i + 1 < count ? " " : "\n");
    }
    return EXIT_SUCCESS;
}
```

```text
$ ./repeat hi 3
hi hi hi
$ ./repeat hi
Usage: ./repeat WORD COUNT
$ ./repeat hi lots
./repeat: COUNT must be a whole number from 1 to 100
```

(`$` is the shell's prompt; you type what follows it.) Using `argv[0]` in messages means they show the name the program was actually run with. Because an argument has no newline at the end, the check here is `*end != '\0'`.

## Example: a word-count tool

The `wc` command counts lines, words and characters. Here's a small version that works the way Unix tools do: it reads each file named on the command line, or standard input if no files are given, prints one line per file, and keeps going if one file can't be opened.

```c
#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    long lines;
    long words;
    long chars;
} Counts;

Counts count_stream(FILE *in) {
    Counts c = {0, 0, 0};
    bool in_word = false;
    int ch;
    while ((ch = fgetc(in)) != EOF) {
        c.chars++;
        if (ch == '\n') {
            c.lines++;
        }
        if (isspace(ch)) {
            in_word = false;
        } else if (!in_word) {
            in_word = true;
            c.words++;
        }
    }
    return c;
}

void print_counts(Counts c, const char *label) {
    printf("%7ld %7ld %7ld %s\n", c.lines, c.words, c.chars, label);
}

int main(int argc, char *argv[]) {
    if (argc == 1) {
        print_counts(count_stream(stdin), "");
        return EXIT_SUCCESS;
    }

    int status = EXIT_SUCCESS;
    Counts total = {0, 0, 0};
    for (int i = 1; i < argc; i++) {
        FILE *f = fopen(argv[i], "r");
        if (f == NULL) {
            perror(argv[i]);
            status = EXIT_FAILURE;
            continue;
        }
        Counts c = count_stream(f);
        fclose(f);
        print_counts(c, argv[i]);
        total.lines += c.lines;
        total.words += c.words;
        total.chars += c.chars;
    }
    if (argc > 2) {
        print_counts(total, "total");
    }
    return status;
}
```

Suppose `poem.txt` contains:

```text
Roses are red, violets are blue,
I write in C and so can you.
```

and `notes.txt` contains:

```text
buy milk
call Dina
send the report
```

Running `./mywc poem.txt notes.txt` prints the same numbers as the real `wc`:

```text
      2      14      62 poem.txt
      3       7      35 notes.txt
      5      21      97 total
```

How it works:

- `fgetc` reads **one character** at a time and returns it as an `int`, or `EOF` at the end. The result must be stored in an `int`, not a `char`, so that `EOF` can be told apart from every real character. Because the value is a character code (or `EOF`), it can go straight to `isspace`.
- A word starts whenever a non-space character follows a space (or the start of the file). The `in_word` flag tracks that.
- If a file can't be opened, the tool reports it, remembers to return `EXIT_FAILURE` at the end, and carries on with the other files, just like the real `wc`.
- With no arguments it reads standard input, so it works in pipes: `ls | ./mywc` counts the lines `ls` prints, and `./mywc < poem.txt` reads a file through redirection.

> [!TIP]
> Real tools also accept **options** that start with `-`, like `-l` for "lines only". For a few simple options, compare each argument with `strcmp(argv[i], "-l") == 0`. On Linux and macOS, the POSIX function `getopt` handles more complex option syntax.

## Try it

1. Run the argc/argv example with no arguments, then with `*.c` as the argument. What does the shell do with `*.c` before your program sees it? (It expands it into the list of matching file names.)
2. Add a `-l` option to `mywc` that prints only the line counts.
3. Write `sum`, which adds up all its arguments as numbers (`./sum 4 8 15` prints `27`) and rejects anything that isn't a number with a usage message.
4. Run `./mywc missing.txt poem.txt` and then `echo $?`. Why is the exit status 1 even though one file was counted?

## Summary

- `int main(int argc, char *argv[])` receives the command line: `argc` counts the arguments, including `argv[0]`, the program name.
- Every argument is a string; convert numbers with `strtol` and check them fully.
- On bad arguments, print a usage message to `stderr` and return `EXIT_FAILURE`.
- Unix-style tools read files named as arguments, or standard input if there are none, and report each failure while carrying on.
- `fgetc` returns an `int`: compare it with `EOF` before treating it as a character.

## Key terms

- **Command-line argument:** A word typed after the program's name when running it.
- **argc:** The number of command-line arguments, including the program name.
- **argv:** The array of command-line argument strings.
- **Usage message:** A short description of how to run a program, shown when its arguments are wrong.
- **Option:** An argument starting with `-` that changes how a program behaves.
- **EOF:** The value returned by input functions at the end of input.
