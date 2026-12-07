---
title: Loops
module: 3
position: 1
minutes: 25
objectives:
  - Write while, for and do-while loops
  - Use break and continue to control a loop
  - Nest loops to work with rows and columns
  - Avoid off-by-one errors and accidental infinite loops
skills: [c-types-control-flow]
sources:
  - title: "cppreference.com: for loop"
    url: https://en.cppreference.com/w/c/language/for
  - title: "cppreference.com: while loop"
    url: https://en.cppreference.com/w/c/language/while
  - title: "cppreference.com: do-while loop"
    url: https://en.cppreference.com/w/c/language/do
  - title: "cppreference.com: break statement"
    url: https://en.cppreference.com/w/c/language/break
---

## Why this matters

Computers are good at doing the same thing many times. Summing a million readings, checking every number for a property, asking again until the input is valid: these are all loops. C has three kinds. You already know the ideas from Python; the syntax is what's new.

## while: repeat while a condition is true

```c
#include <stdio.h>

int main(void) {
    int countdown = 3;
    while (countdown > 0) {
        printf("%d...\n", countdown);
        countdown--;
    }
    printf("Lift-off!\n");
    return 0;
}
```

```text
3...
2...
1...
Lift-off!
```

The condition is checked **before** each repetition. `countdown--` subtracts 1; it's short for `countdown = countdown - 1`. Likewise `x++` adds 1, and `total += x` means `total = total + x`.

> [!WARNING]
> If nothing in the body ever makes the condition false, the loop never ends. If your program seems frozen, press **Ctrl+C** to stop it, then check what should change each time round.

## for: the counting loop

Most loops count. C's `for` puts the three parts of counting on one line:

```c
for (start; condition; step) {
    body
}
```

```c
#include <stdio.h>

int main(void) {
    int total = 0;
    for (int i = 1; i <= 5; i++) {
        total += i;
        printf("i = %d, total = %d\n", i, total);
    }
    return 0;
}
```

```text
i = 1, total = 1
i = 2, total = 3
i = 3, total = 6
i = 4, total = 10
i = 5, total = 15
```

1. `int i = 1` runs once, before the loop.
2. `i <= 5` is checked before each repetition.
3. `i++` runs after each repetition.

A variable declared in the `for` line, like `i`, exists only inside the loop. Python's `for i in range(5)` is `for (int i = 0; i < 5; i++)` in C.

### Off-by-one errors

The most common loop bug is running one time too many or too few. Ask: what's the first value, what's the last value, and is the condition `<` or `<=`?

| Loop | Values of i | Runs |
| --- | --- | --- |
| `for (int i = 0; i < 5; i++)` | 0, 1, 2, 3, 4 | 5 times |
| `for (int i = 1; i <= 5; i++)` | 1, 2, 3, 4, 5 | 5 times |
| `for (int i = 0; i <= 5; i++)` | 0 to 5 | 6 times |

## do-while: run at least once

A `do-while` loop checks its condition **after** the body, so the body always runs at least once. That suits menus and "ask until valid" input:

```c
#include <stdio.h>

int main(void) {
    int attempts = 0;
    int guess = 0;
    int secret = 7;
    int guesses[] = {3, 9, 7};   /* pretend the user typed these */

    do {
        guess = guesses[attempts];
        attempts++;
        printf("Guess %d: %d\n", attempts, guess);
    } while (guess != secret);

    printf("Found it in %d attempts.\n", attempts);
    return 0;
}
```

```text
Guess 1: 3
Guess 2: 9
Guess 3: 7
Found it in 3 attempts.
```

Note the semicolon after `while (…)` at the end. (The `guesses` array stands in for real input so the example always prints the same thing; arrays are covered in module 4.)

## break and continue

- `break` leaves the loop immediately.
- `continue` skips the rest of this repetition and goes on to the next one.

```c
#include <stdio.h>

int main(void) {
    for (int n = 1; n <= 20; n++) {
        if (n % 3 == 0) {
            continue;          /* skip multiples of 3 */
        }
        if (n > 10) {
            break;             /* stop after 10 */
        }
        printf("%d ", n);
    }
    printf("\n");
    return 0;
}
```

```text
1 2 4 5 7 8 10 
```

## Nested loops

A loop inside a loop handles rows and columns. The inner loop runs completely for every repetition of the outer one:

```c
#include <stdio.h>

int main(void) {
    for (int row = 1; row <= 4; row++) {
        for (int col = 1; col <= 4; col++) {
            printf("%4d", row * col);
        }
        printf("\n");
    }
    return 0;
}
```

```text
   1   2   3   4
   2   4   6   8
   3   6   9  12
   4   8  12  16
```

`%4d` pads each number to 4 characters so the columns line up.

## Example: prime numbers

A prime number has exactly two divisors: 1 and itself. To test `n`, try dividing by every number from 2 while `d * d <= n`; if none divides it evenly, it's prime. (If `n` had a divisor bigger than its square root, it would also have one smaller, so checking further is pointless.)

```c
#include <stdbool.h>
#include <stdio.h>

int main(void) {
    int count = 0;
    for (int n = 2; n <= 50; n++) {
        bool prime = true;
        for (int d = 2; d * d <= n; d++) {
            if (n % d == 0) {
                prime = false;
                break;         /* found a divisor; no need to keep looking */
            }
        }
        if (prime) {
            printf("%d ", n);
            count++;
        }
    }
    printf("\n%d primes up to 50\n", count);
    return 0;
}
```

```text
2 3 5 7 11 13 17 19 23 29 31 37 41 43 47 
15 primes up to 50
```

## Try it

1. Print the even numbers from 2 to 20 using a `for` loop that adds 2 each time.
2. Using a `while` loop, find the smallest power of 2 that is greater than 1000. (Answer: 1024.)
3. Print this triangle with nested loops:

```text
*
**
***
****
```

One way to do 3:

```c
#include <stdio.h>

int main(void) {
    for (int row = 1; row <= 4; row++) {
        for (int i = 0; i < row; i++) {
            printf("*");
        }
        printf("\n");
    }
    return 0;
}
```

## Summary

- `while (condition)` repeats while the condition is true, checking first.
- `for (start; condition; step)` is the counting loop; `for (int i = 0; i < n; i++)` runs n times.
- `do { … } while (condition);` always runs at least once.
- `break` leaves a loop; `continue` skips to the next repetition.
- Check the first and last values to avoid off-by-one errors; press Ctrl+C to stop a runaway loop.

## Key terms

- **Loop:** A statement that repeats a block of code.
- **Iteration:** One repetition of a loop's body.
- **Loop variable:** The variable that counts iterations, such as `i`.
- **Off-by-one error:** A loop that runs one time too many or too few.
- **Infinite loop:** A loop whose condition never becomes false.
- **Nested loop:** A loop inside another loop.
