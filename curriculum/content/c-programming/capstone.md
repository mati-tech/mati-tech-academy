---
title: "Capstone: a command-line task manager in C"
kind: capstone
submit: [link, text]
points: 100
minutes: 720
---

## The brief

Build `todo`, a command-line task manager that saves its tasks in a text file. It's a small but complete C program: several source files, a Makefile, structs, dynamic memory, strings, files, command-line arguments, careful error handling and tests. It's also a strong first C project for your portfolio.

It must support these commands:

```text
./todo add "Buy milk"          adds a task and prints its number
./todo add "Call Dina" -p high adds a task with priority low, normal (default) or high
./todo list                    lists all tasks: number, [x] or [ ], priority, text
./todo list --open             lists only tasks that aren't done
./todo done 2                  marks task 2 as done
./todo remove 3                removes task 3 (later tasks move up)
./todo help                    prints a usage message
```

Tasks are stored in `todo.txt` in the current folder, one per line, in a format you design and document (for example `0|high|Call Dina`). The file is loaded at start and saved after any change.

## Requirements

1. **Structure:** at least two modules besides `main.c`, each with a header and include guard. For example, `task.c` / `task.h` for the task list in memory and `storage.c` / `storage.h` for reading and writing the file. Use `static` for internal helpers.
2. **Data:** a `typedef struct` for a task with an `enum` for priority and a flag for done. The task text is **allocated** to exactly the right size. The list is a growable array managed with `realloc` through a temporary pointer.
3. **Memory:** every allocation is checked and freed exactly once. A `task_list_free` function (or similar) releases everything.
4. **Input safety:** task numbers are parsed with `strtol` and fully validated (not a number, extra characters, out of range). Unknown commands, missing arguments and an empty task text produce a clear message on `stderr`, the usage text, and exit status `EXIT_FAILURE`. Task texts longer than 200 characters are refused. Text containing your separator character (such as `|`) must be refused or handled, so the file can't be corrupted.
5. **Files:** a missing `todo.txt` simply means "no tasks yet". Other `fopen` failures, read errors and `fclose` failures are reported with `perror`. Lines in the file that don't match your format are reported with their line number and skipped.
6. **Tests:** a `test_tasks.c` with at least **ten** `assert` tests for your task-list functions: adding, growing past the initial capacity, marking done, removing the first, middle and last task, invalid numbers.
7. **Build:** a Makefile with targets `todo`, `test` and `clean`, compiling with `-std=c17 -Wall -Wextra -pedantic -g`, plus a way to build with `-fsanitize=address,undefined` (for example a `debug` target). No warnings.
8. **Proof:** the program and the tests run clean under AddressSanitizer, and (on Linux or WSL) under `valgrind --leak-check=full` with "All heap blocks were freed".
9. **Repository:** published on GitHub with a `README.md` (what it does, how to build, every command with an example, the file format), a `.gitignore` that excludes `todo`, `*.o` and `todo.txt`, and at least five commits with clear messages.

## What to hand in

- The link to your public GitHub repository.
- A short note (8–12 sentences): how your code is organised, how you made sure every allocation is freed, the hardest bug you met and which tool found it, and one feature you'd add next (due dates, search, editing a task).
- A pasted terminal session showing: adding three tasks, listing, marking one done, removing one, `list --open`, two invalid commands with their error messages, and `make test`.

## How it's graded

| Criterion | Points |
| --- | --- |
| All commands work as specified and tasks survive between runs | 20 |
| Structs, enum and allocated task text; growable array with safe realloc | 15 |
| Input validation: numbers, commands, text length and separator; usage message and exit codes | 15 |
| File handling: missing file, bad lines reported with line numbers, perror, fclose checked | 10 |
| At least ten meaningful assert tests covering the listed cases | 10 |
| Multi-file structure with headers, include guards and static helpers | 10 |
| Clean under AddressSanitizer and Valgrind, no compiler warnings (evidence shown) | 10 |
| Makefile with todo, test, clean and a sanitizer build | 5 |
| README, .gitignore and at least five clear commits | 5 |

## Hints

- Build it in stages and commit after each one: the task list and its tests first, then `list` and `add` with saving, then `done` and `remove`, then validation.
- Write `int parse_task_number(const char *text, size_t count, size_t *out)` once and use it for both `done` and `remove`.
- Save to a temporary file such as `todo.txt.tmp` and then `rename` it over `todo.txt`. On Linux and macOS (including WSL), `rename` replaces the old file in one step, so if the program fails halfway through saving, the old file is still intact.
- Run your tests under AddressSanitizer every time: `make debug && ./test_tasks`.
