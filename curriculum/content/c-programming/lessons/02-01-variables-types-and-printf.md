---
title: Variables, types and printf
module: 2
position: 1
minutes: 30
objectives:
  - Declare and initialise variables of C's basic types
  - Print values with printf format specifiers
  - Predict the results of integer division, the remainder operator and type conversion
  - Explain why integer overflow and floating-point rounding cause bugs
skills: [c-types-control-flow]
sources:
  - title: "cppreference.com: Arithmetic types"
    url: https://en.cppreference.com/w/c/language/arithmetic_types
  - title: "cppreference.com: printf, fprintf, sprintf, snprintf"
    url: https://en.cppreference.com/w/c/io/fprintf
  - title: "cppreference.com: Arithmetic operators"
    url: https://en.cppreference.com/w/c/language/operator_arithmetic
  - title: "cppreference.com: sizeof operator"
    url: https://en.cppreference.com/w/c/language/sizeof
---

## Why this matters

In Python, `x = 5` and later `x = "five"` is fine. In C, every variable has a **type** fixed when you declare it, and the type decides how much memory it uses, what values fit in it and what happens in arithmetic. Most beginner bugs in C come from types: a division that loses its fractional part, a number too big for its type, or `printf` told the wrong type.

## Declaring variables

A **declaration** gives a variable a type and a name. You can give it a starting value in the same line, which is called **initialising** it:

```c
int age = 19;
double height = 1.78;
char initial = 'M';
```

> [!WARNING]
> A local variable that you declare without a value, like `int count;`, contains whatever happened to be in that memory. Reading it before you assign a value is undefined behaviour. Always initialise your variables.

### The basic types

| Type | Holds | Typical size | Example |
| --- | --- | --- | --- |
| `char` | One character (really a small integer) | 1 byte | `'A'` |
| `int` | Whole numbers | 4 bytes, about ±2.1 billion | `42` |
| `long` | Whole numbers | 8 bytes on 64-bit Linux and macOS, 4 on Windows | `42L` |
| `long long` | Large whole numbers | 8 bytes, about ±9.2 × 10^18 | `42LL` |
| `double` | Numbers with a fractional part | 8 bytes, about 15–16 significant digits | `3.14` |
| `float` | Fractional numbers, less precise | 4 bytes, about 6–7 digits | `3.14f` |

Adding `unsigned` in front of an integer type, as in `unsigned int`, means no negative values: the same space holds 0 up to about twice the maximum.

The standard only sets **minimum** sizes, so the exact sizes depend on your compiler and system. The `sizeof` operator tells you the size in bytes:

```c
#include <stdio.h>

int main(void) {
    printf("char:      %zu\n", sizeof(char));
    printf("int:       %zu\n", sizeof(int));
    printf("long long: %zu\n", sizeof(long long));
    printf("double:    %zu\n", sizeof(double));
    return 0;
}
```

On a typical 64-bit Linux or macOS computer this prints:

```text
char:      1
int:       4
long long: 8
double:    8
```

### Constants

Add `const` to stop a variable from being changed after it's initialised. The compiler reports an error if you try:

```c
const double VAT_RATE = 0.20;
```

## Printing with printf

`printf` takes a **format string** with placeholders called **format specifiers**, followed by the values to put in them, in order:

| Specifier | Type | Example output |
| --- | --- | --- |
| `%d` | `int` | `42` |
| `%ld`, `%lld` | `long`, `long long` | `5000000000` |
| `%u` | `unsigned int` | `42` |
| `%f` | `double` (6 decimal places) | `3.140000` |
| `%.2f` | `double` with 2 decimal places | `3.14` |
| `%c` | `char` | `M` |
| `%s` | string | `Hello` |
| `%zu` | the result of `sizeof` | `8` |
| `%%` | a literal percent sign | `%` |

You can set a minimum width: `%5d` pads the number with spaces to 5 characters, which lines up columns.

> [!WARNING]
> The specifier must match the type. `printf("%d", 3.5)` doesn't convert anything: it reads the bytes of a `double` as if they were an `int` and prints nonsense. With `-Wall`, the compiler warns you about this.

## Arithmetic and its traps

### Integer division

When **both** operands are integers, `/` gives an integer result: the fractional part is thrown away (rounded towards zero). `%` gives the **remainder**:

```c
#include <stdio.h>

int main(void) {
    int minutes = 135;
    printf("%d h %d min\n", minutes / 60, minutes % 60);
    printf("7 / 2   = %d\n", 7 / 2);
    printf("7.0 / 2 = %.1f\n", 7.0 / 2);
    printf("-7 / 2  = %d\n", -7 / 2);
    return 0;
}
```

```text
2 h 15 min
7 / 2   = 3
7.0 / 2 = 3.5
-7 / 2  = -3
```

If one operand is a `double`, the other is converted and the result is a `double`.

### Converting types with a cast

A **cast** converts a value to another type: write the type in brackets before it. It's how you get a real average from whole numbers:

```c
int total = 17;
int count = 4;
double average = (double)total / count;   /* 4.25, not 4 */
```

Without the cast, `total / count` is integer division giving `4`, and *then* it's converted to `4.0`. Converting a `double` to an `int` drops the fractional part: `(int)9.99` is `9`.

### Overflow

Each type has a limit. Going past the limit of a **signed** type such as `int` is undefined behaviour: the program may give a wrong, often negative, result. For **unsigned** types the result wraps around to 0, which is defined but rarely what you want. Choose a type big enough for your values, as the course's first lesson did with `long long`.

### Floating-point rounding

`double` stores numbers in binary, and many decimal fractions such as 0.1 can't be stored exactly:

```c
#include <stdio.h>

int main(void) {
    double a = 0.1 + 0.2;
    printf("%.17f\n", a);
    printf("%s\n", a == 0.3 ? "equal" : "not equal");
    return 0;
}
```

```text
0.30000000000000004
not equal
```

(The `? :` operator picks the first value if the condition is true, otherwise the second.) Never compare `double` values with `==`. For money, store whole **kopecks** or **cents** in an integer type instead of rubles in a `double`.

## Example: a till receipt

Prices in kopecks avoid rounding errors entirely:

```c
#include <stdio.h>

int main(void) {
    const int VAT_PERCENT = 20;
    long long price = 12990;      /* 129.90 rubles, in kopecks */
    int quantity = 3;

    long long net = price * quantity;
    long long vat = net * VAT_PERCENT / 100;
    long long total = net + vat;

    printf("Net:   %lld.%02lld\n", net / 100, net % 100);
    printf("VAT:   %lld.%02lld\n", vat / 100, vat % 100);
    printf("Total: %lld.%02lld\n", total / 100, total % 100);
    return 0;
}
```

```text
Net:   389.70
VAT:   77.94
Total: 467.64
```

`%02lld` prints at least two digits, padding with a leading zero, so 5 kopecks appear as `05`.

## Try it

Predict the output, then compile and check:

```c
#include <stdio.h>

int main(void) {
    int a = 17, b = 5;
    printf("%d %d\n", a / b, a % b);
    printf("%.2f\n", (double)a / b);
    printf("%d\n", (int)7.9);
    printf("%c%c\n", 'O', 'K');
    printf("100%%\n");
    return 0;
}
```

```text
3 2
3.40
7
OK
100%
```

## Summary

- Every C variable has a fixed type: `char`, `int`, `long long`, `double` and others. Always initialise variables.
- `sizeof` gives a type's size in bytes; sizes can differ between systems.
- `printf` specifiers must match the value's type: `%d`, `%lld`, `%f`, `%c`, `%s`, `%zu`.
- Integer `/` drops the fractional part and `%` gives the remainder; cast to `double` for a real division.
- Signed overflow is undefined behaviour; `double` can't store most decimals exactly, so never compare with `==` and keep money in whole kopecks or cents.

## Key terms

- **Declaration:** A statement that introduces a variable's type and name.
- **Initialise:** Give a variable its first value when you declare it.
- **Format specifier:** A placeholder such as `%d` in a printf format string.
- **Integer division:** Division of two integers, which discards the fractional part.
- **Cast:** An explicit conversion to another type, written as `(type)value`.
- **Overflow:** A result too large for its type; undefined behaviour for signed integers.
