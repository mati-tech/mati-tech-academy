---
title: Counting in binary
module: 2
position: 2
minutes: 20
objectives:
  - Explain place value in decimal and binary
  - Convert small numbers from binary to decimal
  - Convert small numbers from decimal to binary
skills: [data-representation]
sources:
  - title: "CS50x 2026, Lecture 0 notes"
    url: https://cs50.harvard.edu/x/notes/0/
  - title: "Wikipedia: Binary number"
    url: https://en.wikipedia.org/wiki/Binary_number
---

## Why this matters

Every number, letter, photo and song in a computer is stored as 0s and 1s. You won't convert numbers by hand at work very often, but understanding binary explains why a byte stops at 255, why memory comes in sizes like 8 or 16 GB, and how colours and characters are stored.

## Place value: you already know it

In the normal **decimal** system we use ten digits, 0 to 9. The position of a digit tells you what it's worth. In **352**:

| Hundreds | Tens | Ones |
| --- | --- | --- |
| 3 | 5 | 2 |

So 352 = 3 × 100 + 5 × 10 + 2 × 1. Each place is worth **10 times** the place to its right.

## Binary uses the same idea with two digits

**Binary** has only two digits, 0 and 1, so each place is worth **2 times** the place to its right:

| 128 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |
| --- | --- | --- | --- | --- | --- | --- | --- |

A 1 means "include this value", a 0 means "skip it".

## Binary to decimal

To read a binary number, add up the place values that have a 1.

**Example: 1011**

| 8 | 4 | 2 | 1 |
| --- | --- | --- | --- |
| 1 | 0 | 1 | 1 |

8 + 2 + 1 = **11**

**Example: 11111111** (eight ones, a full byte)

128 + 64 + 32 + 16 + 8 + 4 + 2 + 1 = **255**. That's the largest number one byte can hold.

## Decimal to binary

Start from the biggest place value that fits, and work down:

**Example: 13**

1. Does 8 fit into 13? Yes. Write **1**, and 13 − 8 = 5 is left.
2. Does 4 fit into 5? Yes. Write **1**, and 5 − 4 = 1 is left.
3. Does 2 fit into 1? No. Write **0**.
4. Does 1 fit into 1? Yes. Write **1**, nothing left.

So 13 = **1101** in binary. Check: 8 + 4 + 1 = 13.

**Example: 100**

64 fits (36 left), 32 fits (4 left), 16 no, 8 no, 4 fits (0 left), 2 no, 1 no.
So 100 = **1100100**. Check: 64 + 32 + 4 = 100.

> [!TIP]
> Every extra bit doubles how many values you can store: 1 bit gives 2 values, 2 bits give 4, 3 bits give 8, and 8 bits give 256. That doubling is why computer sizes are so often powers of two: 8, 16, 32, 64, 128, 256.

## Try it

Convert to decimal: **110**, **10010**, **1111**.
Convert to binary: **6**, **20**, **37**.

Answers: 6, 18, 15; 110, 10100, 100101.

## Summary

- Decimal places are worth 1, 10, 100…; binary places are worth 1, 2, 4, 8, 16…
- To read binary, add the place values that have a 1.
- To write binary, subtract the largest place value that fits, again and again.
- n bits can store 2ⁿ different values; 8 bits store 0 to 255.

## Key terms

- **Decimal:** The base-10 number system, with digits 0 to 9.
- **Binary:** The base-2 number system, with digits 0 and 1.
- **Place value:** What a digit is worth because of its position.
- **Power of two:** A number made by multiplying 2 by itself, like 8, 16 or 256.
