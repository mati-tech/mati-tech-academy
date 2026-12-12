---
title: Numbers in the machine
kind: homework
submit: text
points: 15
minutes: 60
---

## Task

1. Convert by hand (show your working): 173 and 1000 to binary and hex; 0xBEEF and 0b10110110 to decimal.
2. Give the 8-bit two's complement patterns of 100, −100, −1 and −128. For each, also give the value of the same bits read as unsigned.
3. For each 8-bit addition, give the result bits and say whether the carry flag and overflow flag are set: 0x7F + 0x01, 0xFF + 0xFF, 0x80 + 0x80, 0x40 + 0x30.
4. Write a C program that prints the bytes of a `uint64_t` value 0x0102030405060708 in memory order and explains the endianness you see.
5. Write a C function `int add_would_overflow(int a, int b)` that returns 1 if `a + b` would overflow a 32-bit `int`, without causing the overflow (use comparisons with `INT_MAX` and `INT_MIN`, or `__builtin_add_overflow`). Test it on at least five cases including the limits.

## What to hand in

Your hand working, the code for steps 4 and 5, and their output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct conversions with working | 3 |
| Correct two's complement patterns and unsigned readings | 3 |
| Correct results and flags for the four additions | 4 |
| Endianness program and explanation | 2 |
| Overflow check correct on all test cases | 3 |
