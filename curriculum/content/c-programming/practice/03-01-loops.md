---
title: Number explorer
kind: homework
submit: [text, file]
points: 15
minutes: 45
---

## Task

Write `explore.c`. It reads one whole number `n` from 1 to 100,000 (reuse your safe input code from module 2) and prints:

1. The **sum of the digits** of `n`. For 4096: 4 + 0 + 9 + 6 = 19. (Hint: `n % 10` is the last digit and `n / 10` removes it.)
2. Whether `n` is **prime**.
3. All **divisors** of `n` on one line, smallest first.
4. The **Collatz sequence** starting at `n`: if the number is even, halve it; if it's odd, multiply by 3 and add 1; stop at 1. Print the steps and how many there were. For 6: `6 3 10 5 16 8 4 2 1` (8 steps).
5. A **multiplication table** of size 5 × 5 starting at `n`, with aligned columns.

After printing, ask "Another number? (y/n)" and repeat with a `do-while` loop until the user types `n`.

## What to hand in

- `explore.c`, which compiles with `-Wall -Wextra -pedantic` and no warnings.
- The output for `n` = 1, 6, 97 and 4096.

## How it's graded

| Criterion | Points |
| --- | --- |
| Digit sum and prime test correct | 4 |
| Divisors listed correctly | 3 |
| Collatz sequence and step count correct | 3 |
| Aligned 5 × 5 table | 2 |
| Repeats with do-while; input validated; no warnings | 3 |

## Hints

For the Collatz sequence use `long long`: the values can grow much larger than `n` before coming down. 1 is not a prime number.
