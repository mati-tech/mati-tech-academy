---
title: A calculator that can't be broken
kind: homework
submit: [text, file]
points: 15
minutes: 45
---

## Task

Write `calc.c`, a calculator for two whole numbers that never crashes or uses a garbage value, whatever the user types.

1. Ask for the first number. Read the whole line with `fgets` and convert it with `strtol`. If the input is empty, has extra text or is out of range, explain the problem and ask again.
2. Ask for an operation: one of `+`, `-`, `*`, `/` or `%`. Ask again for anything else.
3. Ask for the second number, with the same checks as step 1.
4. Print the result, for example `12 / 5 = 2 remainder 2` for division, or `7 * 6 = 42`.
5. Division or remainder by zero must print a clear message instead of being calculated.
6. If input ends (Ctrl+D), print a goodbye message and exit with status 1.

Compile with `gcc -std=c17 -Wall -Wextra -pedantic -g calc.c -o calc`. There must be no warnings.

## What to hand in

- `calc.c`.
- A copy of a terminal session where you test at least these inputs: a word, `5x`, an empty line, a 25-digit number, an unknown operation, division by zero, and two correct calculations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Numbers read with fgets and strtol, with all three checks (no digits, extra text, range) | 5 |
| Operation validated and all five operations correct | 4 |
| Division and remainder by zero handled | 2 |
| End of input handled; compiles with no warnings | 2 |
| Test session covers all the listed inputs | 2 |

## Hints

Read the operation with `fgets` too, then look at `line[0]` and check that `line[1]` is `'\n'`. Store numbers in `long` and print them with `%ld`. A multiplication of two large `long` values can overflow: a good extra is limiting the inputs to, say, ±1,000,000.
