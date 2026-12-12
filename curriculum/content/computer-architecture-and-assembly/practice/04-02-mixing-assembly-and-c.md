---
title: An assembly library for C
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Write these functions in NASM following the System V AMD64 convention, and test them from C:

```c
long  asm_sum(const long *a, long n);              /* sum of n elements; 0 if n <= 0 */
long  asm_find(const int *a, long n, int key);     /* index of first key, or -1 */
void  asm_reverse(char *s);                        /* reverse a C string in place */
long  asm_gcd(long a, long b);                     /* recursive Euclid, a, b >= 0 */
```

1. Implement them in one `.asm` file with `default rel`, `global` declarations and a non-executable stack note.
2. `asm_gcd` must be **recursive** and save any callee-saved registers it uses.
3. Write a C test program with at least four `assert` checks per function, including edge cases (empty arrays, key not found, empty string, one character, gcd with 0).
4. Add a C function that calls `asm_sum` on an array of one million random values and compares the result and run time with a C loop compiled at `-O2`. Report what you find and suggest why.
5. Show a gdb session where you break in `asm_gcd`, display `rdi` and `rsi`, and use `bt` to show the recursion depth.

## What to hand in

A link to a repository with the `.asm` file, the C tests and a Makefile or build script, plus a text answer with the test output, timing comparison and gdb excerpt.

## How it's graded

| Criterion | Points |
| --- | --- |
| Four correct functions following the calling convention | 8 |
| Recursive gcd preserves callee-saved registers and stack alignment | 3 |
| Thorough tests including edge cases | 4 |
| Timing comparison with a sensible explanation | 3 |
| gdb session | 2 |
