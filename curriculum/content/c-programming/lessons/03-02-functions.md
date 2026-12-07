---
title: Functions
module: 3
position: 2
minutes: 30
objectives:
  - Define functions with parameters and return values, including void functions
  - Declare functions with prototypes before they are used
  - Explain pass by value and why a function can't change its caller's variables directly
  - Test functions with assert
skills: [c-functions-modules, testing-basics]
sources:
  - title: "cppreference.com: Function definitions"
    url: https://en.cppreference.com/w/c/language/function_definition
  - title: "cppreference.com: Function declarations"
    url: https://en.cppreference.com/w/c/language/function_declaration
  - title: "cppreference.com: assert"
    url: https://en.cppreference.com/w/c/error/assert
  - title: "Porting to GCC 14"
    url: https://gcc.gnu.org/gcc-14/porting_to.html
---

## Why this matters

You learned in Python that functions give a piece of code a name, so you can reuse it, test it and think about one small problem at a time. C works the same way, with two differences you must get right: every parameter and return value has a **type**, and the compiler must know about a function **before** you call it.

## Defining a function

```c
#include <stdio.h>

double celsius_to_fahrenheit(double c) {
    return c * 9.0 / 5.0 + 32.0;
}

int main(void) {
    printf("%.1f\n", celsius_to_fahrenheit(25.0));
    printf("%.1f\n", celsius_to_fahrenheit(-40.0));
    return 0;
}
```

```text
77.0
-40.0
```

The first line of the function is its **signature**:

- `double` before the name is the **return type**: the type of the value it gives back.
- `celsius_to_fahrenheit` is the name.
- `(double c)` is the parameter list: each parameter has a type and a name. Separate several with commas: `(int width, int height)`.

`return` ends the function and gives back the value.

### Functions that return nothing

Use the return type `void` when a function only does something, such as printing. Write `(void)` for a function with no parameters:

```c
#include <stdio.h>

void print_line(int length) {
    for (int i = 0; i < length; i++) {
        printf("-");
    }
    printf("\n");
}

void print_header(void) {
    print_line(20);
    printf("  Monthly report\n");
    print_line(20);
}

int main(void) {
    print_header();
    return 0;
}
```

```text
--------------------
  Monthly report
--------------------
```

> [!NOTE]
> In C17 and earlier, an empty list like `int f()` meant "unknown parameters", not "no parameters". C23 changed this to mean no parameters. Writing `(void)` means the same thing in every version, so this course uses it.

## Declare before you use: prototypes

The compiler reads your file from top to bottom. If `main` calls a function that's defined lower down, the compiler hasn't seen it yet:

```c
#include <stdio.h>

int main(void) {
    printf("%d\n", square(4));
    return 0;
}

int square(int n) {
    return n * n;
}
```

GCC 13 warns:

```text
impl.c:4:20: warning: implicit declaration of function 'square' [-Wimplicit-function-declaration]
```

GCC 14 and later, and Clang, refuse to compile it at all. The fix is a **prototype**: a declaration of the signature, ending with a semicolon, placed before the first call. The full definition can then come anywhere:

```c
#include <stdio.h>

int square(int n);          /* prototype */

int main(void) {
    printf("%d\n", square(4));
    return 0;
}

int square(int n) {         /* definition */
    return n * n;
}
```

```text
16
```

Prototypes also let the compiler check every call: the right number of arguments, of the right types.

## Pass by value

When you call a function, C **copies** each argument's value into the parameter. The function works on its copies, so changing a parameter never changes the caller's variable:

```c
#include <stdio.h>

void swap(int a, int b) {
    int temp = a;
    a = b;
    b = temp;
}

int main(void) {
    int x = 1, y = 2;
    swap(x, y);
    printf("x = %d, y = %d\n", x, y);
    return 0;
}
```

```text
x = 1, y = 2
```

`swap` exchanged its own copies, `a` and `b`, and then they disappeared when it returned. To let a function change the caller's variables, you pass their **addresses** instead: that's what pointers are for, and you'll write a working `swap` in the pointers lesson. For now, the usual design is to **return** the new value.

## Local variables

Variables declared inside a function are **local**: they exist only while the function runs, and other functions can't see them. Two functions can both have a variable called `i` without any conflict. Each call gets fresh local variables.

## Testing functions with assert

`assert`, from `<assert.h>`, checks that a condition is true. If it's false, the program stops and prints the file, line and condition that failed. That makes it a simple way to test functions:

```c
#include <assert.h>
#include <stdio.h>

int max_of_three(int a, int b, int c) {
    int biggest = a;
    if (b > biggest) {
        biggest = b;
    }
    if (c > biggest) {
        biggest = c;
    }
    return biggest;
}

int main(void) {
    assert(max_of_three(1, 2, 3) == 3);
    assert(max_of_three(3, 2, 1) == 3);
    assert(max_of_three(-5, -9, -7) == -5);
    assert(max_of_three(4, 4, 4) == 4);
    printf("All tests passed.\n");
    return 0;
}
```

```text
All tests passed.
```

If a test fails, the program stops with a message naming the file, the line, the function and the failed condition. On Linux it looks like `tests.c:19: main: Assertion … failed.`, with the condition in place of the dots. Good tests include **edge cases**: negative numbers, equal values, zero.

> [!WARNING]
> Asserts are removed when a program is compiled with `-DNDEBUG`, which some release builds use. Use them to catch programming mistakes, never to check user input.

## Example: a small library of functions

```c
#include <stdbool.h>
#include <stdio.h>

bool is_leap_year(int year);
int days_in_month(int month, int year);

int main(void) {
    int year = 2028;
    int total = 0;
    for (int m = 1; m <= 12; m++) {
        total += days_in_month(m, year);
    }
    printf("%d has %d days\n", year, total);
    printf("February 2026 has %d days\n", days_in_month(2, 2026));
    return 0;
}

bool is_leap_year(int year) {
    return (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;
}

int days_in_month(int month, int year) {
    switch (month) {
    case 2:
        return is_leap_year(year) ? 29 : 28;
    case 4: case 6: case 9: case 11:
        return 30;
    default:
        return 31;
    }
}
```

```text
2028 has 366 days
February 2026 has 28 days
```

Each function does one job and has a name that says what. `is_leap_year` returns a `bool` directly from its condition, with no need for an `if`.

## Try it

1. Write `int sum_to(int n)` that returns 1 + 2 + … + n, and test it with three asserts, including `sum_to(0) == 0`.
2. Write `double average(int a, int b, int c)` and check that `average(1, 2, 2)` returns about 1.67. Why must you avoid integer division inside it?
3. Write `void print_box(int width, int height)` that draws a rectangle of `#` characters.

## Summary

- A function has a return type, a name and typed parameters; `void` means no return value or no parameters.
- The compiler must see a function (its definition or a prototype) before the first call; GCC 14+ and Clang reject undeclared calls.
- C passes arguments **by value**: functions get copies, so they can't change the caller's variables directly.
- Local variables live only during the call.
- `assert` from `<assert.h>` is a simple way to test functions, including edge cases.

## Key terms

- **Function signature:** The return type, name and parameter types of a function.
- **Prototype:** A declaration of a function's signature, ending in `;`, written before the function is used.
- **Return type:** The type of value a function gives back; `void` if none.
- **Pass by value:** Calling a function with copies of the arguments' values.
- **Local variable:** A variable that exists only inside the function or block where it's declared.
- **assert:** A macro that stops the program with a message if a condition is false.
