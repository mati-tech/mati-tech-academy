---
title: Number conversion toolkit
kind: homework
submit: [link, text]
points: 15
minutes: 90
---

## Task

Write a small program (Python or another language) that converts numbers between decimal, binary and hexadecimal **without** using built-in conversion functions such as `bin`, `hex` or `int(x, 2)`. It must also:

1. Show an n-bit two's complement pattern for a signed value, and decode a pattern back.
2. Add two n-bit values and report the carry and signed overflow flags.
3. Convert a decimal number to BCD and a binary number to Gray code and back.

Test it with at least ten values, including 0, the largest and smallest n-bit values and some overflow cases, and compare a few results with built-in functions.

## What to hand in

A link to the code and a text answer with your test table and an explanation of one overflow case.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct base conversions without built-ins | 4 |
| Two's complement and flags | 5 |
| BCD and Gray code | 3 |
| Thorough tests | 3 |
