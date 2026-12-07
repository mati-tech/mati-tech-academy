---
title: Arrays
module: 4
position: 1
minutes: 25
objectives:
  - Declare, initialise and index arrays
  - Loop over an array and compute its length with sizeof
  - Pass an array to a function together with its length
  - Explain why reading or writing outside an array is dangerous
skills: [c-arrays-strings]
sources:
  - title: "cppreference.com: Array declaration"
    url: https://en.cppreference.com/w/c/language/array
  - title: "cppreference.com: Array initialization"
    url: https://en.cppreference.com/w/c/language/array_initialization
  - title: "cppreference.com: Undefined behavior"
    url: https://en.cppreference.com/w/c/language/behavior
  - title: "SEI CERT C Coding Standard"
    url: https://www.sei.cmu.edu/library/sei-cert-c-and-c-coding-standards/
---

## Why this matters

Most programs work with many values of the same kind: a week of temperatures, the scores of a class, the pixels of an image. C's basic tool for this is the **array**: a fixed number of values of one type, stored side by side in memory. Arrays are fast and simple, but C trusts you completely with them, so you need to know their rules.

## Declaring an array

```c
int scores[5];
```

This reserves space for five `int` values, numbered **0 to 4**. The number in brackets is the array's **length**, and it can't change later.

You can give values when you declare it:

```c
int scores[5] = {78, 92, 65, 88, 71};
double prices[] = {9.99, 24.50, 3.75};   /* length 3, counted by the compiler */
int counts[100] = {0};                    /* all 100 elements set to 0 */
```

If you give fewer values than the length, the rest are set to zero. That's why `= {0}` is a common way to clear an array.

## Reading and writing elements

Each value is an **element**, reached by its **index** in square brackets. The first index is `0` and the last is `length - 1`:

```c
#include <stdio.h>

int main(void) {
    int scores[5] = {78, 92, 65, 88, 71};

    printf("First: %d\n", scores[0]);
    printf("Last:  %d\n", scores[4]);

    scores[2] = 70;                 /* change the third element */
    scores[0] += 5;

    for (int i = 0; i < 5; i++) {
        printf("scores[%d] = %d\n", i, scores[i]);
    }
    return 0;
}
```

```text
First: 78
Last:  71
scores[0] = 83
scores[1] = 92
scores[2] = 70
scores[3] = 88
scores[4] = 71
```

## How long is an array?

`sizeof` gives the size of the whole array in bytes. Divide by the size of one element to get the number of elements:

```c
int scores[] = {78, 92, 65, 88, 71};
size_t count = sizeof scores / sizeof scores[0];   /* 20 / 4 = 5 */
```

`size_t` is an unsigned integer type meant for sizes and counts; print it with `%zu`. Using this expression instead of typing `5` means your loops stay correct if you add elements later.

> [!WARNING]
> This trick only works where the array itself was declared. Inside a function that receives the array as a parameter, `sizeof` gives the size of an **address** instead (see below).

## Out of bounds: C doesn't check

Python stops with `IndexError` if you use an index that doesn't exist. C doesn't check. Writing `scores[5]` or `scores[-1]` on a five-element array reads or writes whatever memory happens to be next to it. That's **undefined behaviour**: the program might print a strange number, silently change another variable, crash much later, or appear to work until the day it doesn't.

This is the classic **buffer overflow**, and it has been behind many real security vulnerabilities: an attacker who can write past the end of an array may be able to overwrite other data or even take control of the program.

Rules that keep you safe:

- Loop with `i < length`, never `i <= length`.
- Check an index that comes from input before you use it.
- Compile with warnings, and in module 5 you'll learn AddressSanitizer, which catches out-of-bounds accesses while the program runs.

## Passing arrays to functions

When you pass an array to a function, C doesn't copy the elements. The function receives the **address of the first element**, so it works on the caller's actual array. That's efficient, but the function has no idea how long the array is, so **always pass the length as well**:

```c
#include <stdio.h>

double average(const int values[], size_t count) {
    long long total = 0;
    for (size_t i = 0; i < count; i++) {
        total += values[i];
    }
    return count > 0 ? (double)total / count : 0.0;
}

void add_bonus(int values[], size_t count, int bonus) {
    for (size_t i = 0; i < count; i++) {
        values[i] += bonus;
    }
}

int main(void) {
    int scores[] = {78, 92, 65, 88, 71};
    size_t n = sizeof scores / sizeof scores[0];

    printf("Average: %.1f\n", average(scores, n));
    add_bonus(scores, n, 5);
    printf("After bonus: %.1f, first score %d\n", average(scores, n), scores[0]);
    return 0;
}
```

```text
Average: 78.8
After bonus: 83.8, first score 83
```

- `add_bonus` changed the caller's array, because it received the array's address, not a copy. Compare that with plain `int` parameters in the functions lesson, which are copied.
- `const int values[]` promises that `average` won't change the elements. If it tried, the compiler would report an error. Use `const` for array parameters a function only reads.
- `average` checks `count > 0` so it never divides by zero.

Here's what happens if you try `sizeof` on the parameter:

```c
#include <stdio.h>

void show_size(int values[]) {
    printf("Inside the function: %zu bytes\n", sizeof values);
}

int main(void) {
    int values[10] = {0};
    printf("In main: %zu bytes\n", sizeof values);
    show_size(values);
    return 0;
}
```

```text
sz.c:4:55: warning: 'sizeof' on array function parameter 'values' will return size of 'int *' [-Wsizeof-array-argument]
```

When it runs, `main` prints 40 bytes (10 × 4), but the function prints 8 on a 64-bit system: the size of an address. The compiler's warning tells you exactly that.

## Two-dimensional arrays

An array of arrays works like a table with rows and columns:

```c
#include <stdio.h>

int main(void) {
    int seats[3][4] = {
        {1, 1, 0, 1},
        {0, 1, 1, 1},
        {0, 0, 0, 1},
    };
    int free_seats = 0;
    for (int row = 0; row < 3; row++) {
        for (int col = 0; col < 4; col++) {
            if (seats[row][col] == 0) {
                free_seats++;
            }
        }
    }
    printf("Free seats: %d\n", free_seats);
    return 0;
}
```

```text
Free seats: 5
```

`seats[row][col]` reaches one element; the first index picks the row.

## Example: daily temperatures

```c
#include <stdio.h>

int index_of_max(const double values[], size_t count) {
    int best = 0;
    for (size_t i = 1; i < count; i++) {
        if (values[i] > values[best]) {
            best = (int)i;
        }
    }
    return best;
}

int main(void) {
    const char *days[] = {"Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"};
    double temps[] = {-3.5, -1.0, 2.5, 4.0, 1.5, -2.0, 0.5};
    size_t n = sizeof temps / sizeof temps[0];

    int warmest = index_of_max(temps, n);
    int below_zero = 0;
    for (size_t i = 0; i < n; i++) {
        if (temps[i] < 0) {
            below_zero++;
        }
    }
    printf("Warmest day: %s (%.1f C)\n", days[warmest], temps[warmest]);
    printf("Days below zero: %d of %zu\n", below_zero, n);
    return 0;
}
```

```text
Warmest day: Thu (4.0 C)
Days below zero: 3 of 7
```

`days` is an array of strings, which you'll study in the next lesson. Notice how `index_of_max` returns the **position** of the warmest day, which lets `main` look up both the name and the temperature.

## Try it

1. Write `int count_above(const int values[], size_t count, int limit)` and use it to count scores above 80.
2. Write `void reverse(int values[], size_t count)` that reverses an array in place by swapping the first and last elements, then the second and second-to-last, and so on. Test it on arrays with an odd and an even number of elements.
3. What's wrong with this loop? `for (int i = 0; i <= 5; i++) scores[i] = 0;` for `int scores[5]`. (It writes `scores[5]`, one past the end.)

## Summary

- An array holds a fixed number of elements of one type; indexes run from 0 to length − 1.
- `= {0}` sets every element to zero; unlisted elements are zero too.
- `sizeof array / sizeof array[0]` gives the length, but only where the array was declared.
- C doesn't check indexes: going out of bounds is undefined behaviour and a common security bug.
- Functions receive the array's address, so they can change it; pass the length too, and use `const` for read-only parameters.

## Key terms

- **Array:** A fixed-size sequence of elements of the same type, stored next to each other in memory.
- **Element:** One value in an array.
- **Index:** The position of an element, starting at 0.
- **size_t:** An unsigned integer type for sizes and counts, printed with `%zu`.
- **Out of bounds:** Using an index outside 0 to length − 1; undefined behaviour in C.
- **Buffer overflow:** Writing past the end of an array, a common cause of crashes and security vulnerabilities.
