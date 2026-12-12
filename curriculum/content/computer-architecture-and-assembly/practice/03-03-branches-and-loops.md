---
title: Loops in pure assembly
kind: homework
submit: text
points: 15
minutes: 90
---

## Task

Write each as a stand-alone NASM program (with `_start` and the exit system call), returning its result as the exit status, and test it.

1. **Power:** compute 3⁵ with a loop (expected 243).
2. **Collatz steps:** starting from n = 27, count the steps until n reaches 1, where each step is n = n / 2 if n is even, else n = 3n + 1. Report the exit status (expected: 111 steps). Why would this approach fail for starting values that need more than 255 steps?
3. **GCD:** compute the greatest common divisor of 1071 and 462 with Euclid's algorithm using `div` (expected 21).
4. **Print a number:** extend one program to print its result in decimal with the `write` system call: convert the number to ASCII digits in a buffer in `.bss` (repeated division by 10), then write the buffer.
5. Step through one of the programs in gdb with `stepi` and `info registers`, and include a short excerpt showing a register changing on each loop iteration.

## What to hand in

The four programs, the commands you used to build and run them, their outputs or exit statuses, and the gdb excerpt.

## How it's graded

| Criterion | Points |
| --- | --- |
| Power and GCD correct | 4 |
| Collatz program correct with sound reasoning | 3 |
| Decimal printing works for any 64-bit unsigned value | 5 |
| gdb trace | 3 |
