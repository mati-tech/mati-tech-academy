---
title: Reading and writing files
module: 6
position: 1
minutes: 30
objectives:
  - Open, read, write and close text files with fopen, fgets, fprintf and fclose
  - Choose the right file mode and check every file operation for errors
  - Report errors with perror and stderr, and end with a meaningful exit status
skills: [c-file-io]
sources:
  - title: "cppreference.com: fopen"
    url: https://en.cppreference.com/w/c/io/fopen
  - title: "cppreference.com: fgets"
    url: https://en.cppreference.com/w/c/io/fgets
  - title: "cppreference.com: fclose"
    url: https://en.cppreference.com/w/c/io/fclose
  - title: "cppreference.com: perror"
    url: https://en.cppreference.com/w/c/io/perror
  - title: "cppreference.com: EXIT_SUCCESS, EXIT_FAILURE"
    url: https://en.cppreference.com/w/c/program/EXIT_status
---

## Why this matters

Data that lives only in variables disappears when the program ends. Files let a program keep data, read input that's too big to type, and produce output other programs can use: logs, reports, configuration. In C, file input and output use the same functions you already know for the keyboard and screen, plus three new ones to open and close files. The main new skill is handling errors, because files go missing, folders are read-only and disks fill up.

## Opening a file

`fopen`, from `<stdio.h>`, opens a file and returns a `FILE *`: a pointer to an object that tracks the open file. You pass it to every other file function.

```c
FILE *f = fopen("notes.txt", "r");
```

The second argument is the **mode**:

| Mode | Meaning | If the file doesn't exist | If it exists |
| --- | --- | --- | --- |
| `"r"` | read | fails, returns `NULL` | read from the start |
| `"w"` | write | creates it | **erases** its contents first |
| `"a"` | append | creates it | writes are added at the end |

Add `b` for binary files, such as `"rb"` or `"wb"`, when the data isn't text (images, raw numbers). On Linux and macOS it makes no difference; on Windows it stops line endings from being converted.

> [!WARNING]
> `"w"` destroys the existing contents the moment the file opens. Use `"a"` when you want to add to a file, such as a log.

## Always check fopen

`fopen` returns `NULL` when it fails: the file doesn't exist, you don't have permission, or the folder doesn't exist. `perror` prints your message followed by the system's description of the last error:

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    FILE *f = fopen("missing.txt", "r");
    if (f == NULL) {
        perror("missing.txt");
        return EXIT_FAILURE;
    }
    fclose(f);
    return EXIT_SUCCESS;
}
```

If the file isn't there, this prints (to standard error):

```text
missing.txt: No such file or directory
```

and the program ends with a non-zero exit status. `EXIT_SUCCESS` and `EXIT_FAILURE`, from `<stdlib.h>`, are the standard names for "it worked" (0) and "it failed".

`perror` uses the global `errno`, which the failing function set. If you need the error code itself, copy `errno` into your own variable straight away: other calls, including `perror` itself, may change it.

## Writing a file

`fprintf` works exactly like `printf`, with the `FILE *` as its first argument. `fputs` writes a string.

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    FILE *out = fopen("scores.txt", "w");
    if (out == NULL) {
        perror("scores.txt");
        return EXIT_FAILURE;
    }

    const char *names[] = {"Aziz", "Bella", "Chen"};
    int scores[] = {71, 94, 88};
    for (int i = 0; i < 3; i++) {
        fprintf(out, "%s %d\n", names[i], scores[i]);
    }

    if (fclose(out) != 0) {
        perror("scores.txt");
        return EXIT_FAILURE;
    }
    printf("Saved 3 scores.\n");
    return EXIT_SUCCESS;
}
```

```text
Saved 3 scores.
```

After it runs, `scores.txt` contains:

```text
Aziz 71
Bella 94
Chen 88
```

Why check `fclose`? Output is **buffered**: data you write is collected in memory and written to the disk in larger pieces. Some of it may only reach the disk during `fclose`, and that's when an error such as a full disk shows up. A program that ignores the result can lose data silently.

## Reading a file line by line

The pattern you used for keyboard input works for files: read lines with `fgets` until it returns `NULL`, then process each line. `sscanf` is like `scanf`, but reads from a string, so it's handy for splitting a line into fields:

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    FILE *in = fopen("scores.txt", "r");
    if (in == NULL) {
        perror("scores.txt");
        return EXIT_FAILURE;
    }

    char line[128];
    char name[64];
    int score;
    int count = 0, total = 0, line_no = 0;

    while (fgets(line, sizeof line, in) != NULL) {
        line_no++;
        if (sscanf(line, "%63s %d", name, &score) != 2) {
            fprintf(stderr, "Line %d: expected a name and a score\n", line_no);
            continue;
        }
        printf("%-8s %3d\n", name, score);
        total += score;
        count++;
    }

    if (ferror(in)) {
        perror("reading scores.txt");
        fclose(in);
        return EXIT_FAILURE;
    }
    fclose(in);

    if (count > 0) {
        printf("Average: %.1f\n", (double)total / count);
    }
    return EXIT_SUCCESS;
}
```

With the file created above:

```text
Aziz      71
Bella     94
Chen      88
Average: 84.3
```

Details that make this robust:

- `%63s` reads at most 63 characters into the 64-byte `name` buffer, leaving room for `'\0'`. Without a width, `%s` could overflow it.
- Each line is checked: `sscanf` must return 2. Bad lines are reported to **stderr** with their line number and skipped, instead of crashing or producing nonsense.
- When `fgets` returns `NULL`, it's either the end of the file or a read error. `ferror(in)` tells you which.
- Every path out of the function closes the file.

## Standard streams are files too

Three `FILE *` streams are already open when your program starts:

| Stream | Meaning | Usually connected to |
| --- | --- | --- |
| `stdin` | standard input | the keyboard |
| `stdout` | standard output | the screen |
| `stderr` | standard error | the screen |

So `printf(...)` is `fprintf(stdout, ...)`. Keeping errors on `stderr` matters when output is **redirected**. In `./report > out.txt`, normal output goes into the file, but error messages still appear on the screen where you'll see them. (You met redirection in the Linux course: `<` sends a file to standard input, `>` sends standard output to a file.)

## Example: a simple log

Appending is ideal for logs: each run adds lines without losing the old ones.

```c
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int log_message(const char *path, const char *message) {
    FILE *log = fopen(path, "a");
    if (log == NULL) {
        return 0;
    }
    time_t now = time(NULL);
    char stamp[32];
    strftime(stamp, sizeof stamp, "%Y-%m-%d %H:%M:%S", localtime(&now));
    fprintf(log, "[%s] %s\n", stamp, message);
    return fclose(log) == 0;
}

int main(void) {
    if (!log_message("app.log", "Program started") ||
        !log_message("app.log", "Report generated")) {
        perror("app.log");
        return EXIT_FAILURE;
    }
    printf("Logged 2 messages to app.log\n");
    return EXIT_SUCCESS;
}
```

```text
Logged 2 messages to app.log
```

`app.log` then contains lines like `[2026-12-07 10:15:42] Program started`, with the current date and time. `time`, `localtime` and `strftime` come from `<time.h>`; `strftime` formats a date the way `printf` formats numbers.

## Try it

1. Run the writing example, then change its mode to `"a"` and run it twice. How many lines does `scores.txt` have now?
2. Add a line `Dina abc` to `scores.txt` by hand and run the reading example. What appears on the screen, and what's the average?
3. Write a program that copies one text file to another, line by line, and prints how many lines it copied.
4. Run the reading example as `./read_scores 2> errors.txt`. Where do the error messages go? (Into `errors.txt`: `2>` redirects standard error.)

## Summary

- `fopen(path, mode)` opens a file and returns `NULL` on failure; check it and report with `perror`.
- `"r"` reads, `"w"` creates or erases, `"a"` appends; add `b` for binary data.
- Write with `fprintf` or `fputs`; read line by line with `fgets` until `NULL`, then use `ferror` to tell an error from the end of the file.
- Use field widths like `%63s` with `sscanf`, and check its return value for every line.
- Always `fclose`, and check its result after writing; send error messages to `stderr` and return `EXIT_FAILURE` when something went wrong.

## Key terms

- **FILE \*:** A pointer to the object that represents an open file.
- **File mode:** The second argument of `fopen`, saying whether to read, write or append.
- **perror:** A function that prints a message followed by the description of the last system error.
- **Buffering:** Collecting output in memory and writing it in larger pieces.
- **Standard error (stderr):** The stream for error messages, separate from normal output.
- **Exit status:** The value a program returns to the system; `EXIT_SUCCESS` or `EXIT_FAILURE`.
