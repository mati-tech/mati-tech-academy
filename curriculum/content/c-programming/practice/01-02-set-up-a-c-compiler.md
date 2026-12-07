---
title: Your compiler, working
kind: homework
submit: text
points: 10
minutes: 25
---

## Task

1. Install a C compiler using the steps for your operating system.
2. Run `gcc --version` and copy the first line of the output.
3. Write `about.c`, a program that prints three lines: your name, the operating system you use, and one thing you want to build with C.
4. Compile it with `gcc -std=c17 -Wall -Wextra -pedantic -g about.c -o about` and run it.
5. Deliberately add one mistake that causes a **warning** (not an error), for example an unused variable. Compile again and copy the warning. Then fix it.

## What to hand in

Paste, as text:

- the first line of `gcc --version`;
- your final `about.c`;
- the output of `./about`;
- the warning you caused, and one sentence explaining what it means.

## How it's graded

| Criterion | Points |
| --- | --- |
| Compiler installed and version shown | 2 |
| Program compiles with the warning options and no warnings | 3 |
| Output shows the three required lines | 2 |
| A real warning is shown and explained correctly | 3 |

## Hints

If `gcc` isn't found on Ubuntu or WSL, run `sudo apt install build-essential` again and check for errors. On a Mac, `gcc --version` prints Apple clang: that's expected.
