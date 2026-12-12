---
title: Read the compiler's mind
kind: homework
submit: text
points: 15
minutes: 75
---

## Task

Write these three C functions in one file:

```c
int clamp(int x, int lo, int hi);          /* return lo if x < lo, hi if x > hi, else x */
long count_positive(const int *a, long n); /* number of elements > 0 */
unsigned long fib(unsigned n);             /* iterative Fibonacci */
```

1. Compile with `gcc -O0 -S -masm=intel` and with `gcc -O2 -S -masm=intel`. For each function, count the instructions at both levels.
2. For the `-O2` versions, annotate every instruction with a comment explaining what it does and which C variable each register holds.
3. Identify one place where the compiler avoided a branch (for example with `cmov`), and one loop. Explain the loop's structure (where is the test?).
4. Compile with `-O3` (and optionally `-march=native`) and look at `count_positive`. Did it vectorise? How can you tell (instructions using `xmm`/`ymm` registers, `-fopt-info-vec`)?
5. Disassemble the object file with `objdump -d -M intel` and find the machine-code bytes of one `ret` and one `add`. How many bytes is each?

## What to hand in

Your C code, the annotated `-O2` assembly, the instruction counts, and your answers.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct functions and instruction counts at both levels | 3 |
| Accurate annotations of the -O2 assembly | 5 |
| Branch-free code and loop structure identified correctly | 3 |
| Vectorisation analysis | 2 |
| Correct machine-code bytes | 2 |
