---
title: Pointers
module: 4
position: 3
minutes: 35
objectives:
  - Explain what a memory address and a pointer are
  - Use the & (address-of) and * (dereference) operators
  - Write functions that change their caller's variables through pointers
  - Relate pointers to arrays and use NULL safely
skills: [c-pointers-memory]
sources:
  - title: "cppreference.com: Pointer declaration"
    url: https://en.cppreference.com/w/c/language/pointer
  - title: "cppreference.com: Member access operators (address-of, dereference)"
    url: https://en.cppreference.com/w/c/language/operator_member_access
  - title: "cppreference.com: Pointer arithmetic (additive operators)"
    url: https://en.cppreference.com/w/c/language/operator_arithmetic
  - title: "GNU C Language Introduction and Reference Manual"
    url: https://www.gnu.org/software/c-intro-and-ref/manual/c-intro-and-ref.html
---

## Why this matters

Pointers are the feature that makes C feel like C. They let a function change your variables, let you work with arrays and strings efficiently, and make dynamic memory (next module) possible. They're also where many beginners get stuck, so this lesson goes slowly and draws pictures. Once pointers click, everything from `scanf("%d", &n)` to `const char *` will make sense.

## Memory and addresses

Your computer's memory is a long row of bytes, and each byte has a number called its **address**. When you declare `int x = 5;`, the compiler sets aside 4 bytes somewhere and remembers which address they start at.

```text
 address:   ...  1000  1001  1002  1003  ...
 contents:       [      x = 5         ]
```

(Real addresses are much bigger numbers, usually printed in hexadecimal like `0x7ffe7248bdac`.)

A **pointer** is a variable that stores an address. It "points to" the thing at that address.

## The two operators: & and *

- `&x` means **the address of x**.
- If `p` holds an address, `*p` means **the value at that address**. This is called **dereferencing** `p`.

```c
#include <stdio.h>

int main(void) {
    int x = 5;
    int *p = &x;          /* p is a pointer to int, holding x's address */

    printf("x  = %d\n", x);
    printf("*p = %d\n", *p);

    *p = 42;              /* change the value at the address p holds: that's x */
    printf("x  = %d\n", x);
    printf("p points to x: %s\n", p == &x ? "yes" : "no");
    return 0;
}
```

```text
x  = 5
*p = 5
x  = 42
p points to x: yes
```

Reading the declaration `int *p`: "`*p` is an `int`", so `p` is a pointer to an `int`. The type matters: an `int *` points to an `int`, a `double *` to a `double`, a `char *` to a `char`.

```text
   p                      x
 [ address of x ] ---->  [ 42 ]
```

> [!NOTE]
> The `*` has two jobs. In a **declaration** (`int *p`) it means "p is a pointer". In an **expression** (`*p = 42`) it means "the thing p points to". This double meaning is the main source of confusion; read each one in context.

To print an address, use `%p` and convert the pointer to `void *`, a "pointer to anything": `printf("%p\n", (void *)p);`. The value changes from run to run, so don't rely on it.

## Functions that change their caller's variables

In the functions lesson, `swap(int a, int b)` couldn't work because C passes **copies**. The fix: pass the **addresses** of the variables, and let the function change what those addresses point to.

```c
#include <stdio.h>

void swap(int *a, int *b) {
    int temp = *a;
    *a = *b;
    *b = temp;
}

int main(void) {
    int x = 1, y = 2;
    swap(&x, &y);
    printf("x = %d, y = %d\n", x, y);
    return 0;
}
```

```text
x = 2, y = 1
```

The function still receives copies, but they're copies of the **addresses**. Through them it reaches the original `x` and `y`. Now `scanf("%d", &age)` makes sense: `scanf` needs `age`'s address so it can store the number there.

### Returning more than one result

A function can return only one value, but it can fill in several through pointer parameters, often called **output parameters**:

```c
#include <stdio.h>

void min_max(const int values[], size_t count, int *min, int *max) {
    *min = values[0];
    *max = values[0];
    for (size_t i = 1; i < count; i++) {
        if (values[i] < *min) {
            *min = values[i];
        }
        if (values[i] > *max) {
            *max = values[i];
        }
    }
}

int main(void) {
    int readings[] = {14, 9, 23, 17, 5, 20};
    int lowest, highest;
    min_max(readings, 6, &lowest, &highest);
    printf("Lowest %d, highest %d\n", lowest, highest);
    return 0;
}
```

```text
Lowest 5, highest 23
```

(This version assumes `count` is at least 1; a robust one would check that.)

## NULL: a pointer to nothing

`NULL` is a special pointer value meaning "points to nothing". It's used to say "no result" or "not set yet". **Dereferencing a NULL pointer is undefined behaviour**; on most systems it crashes the program with a "segmentation fault". Check before you use a pointer that might be `NULL`:

```c
#include <stdio.h>
#include <string.h>

int main(void) {
    const char *text = "name=Anna";
    const char *eq = strchr(text, '=');     /* find '=', or NULL if it isn't there */
    if (eq != NULL) {
        printf("Value: %s\n", eq + 1);
    } else {
        printf("No '=' found\n");
    }
    return 0;
}
```

```text
Value: Anna
```

`strchr` returns a pointer to the first matching character, or `NULL`. `eq + 1` points to the character after `'='`, so printing from there shows the rest of the string.

## Pointers and arrays

An array's name, used in an expression, turns into a pointer to its **first element**. So these are equivalent:

| Array notation | Pointer notation |
| --- | --- |
| `&values[0]` | `values` |
| `values[i]` | `*(values + i)` |
| `&values[i]` | `values + i` |

Adding 1 to a pointer moves it to the **next element**, not the next byte: for an `int *`, that's 4 bytes further. This is **pointer arithmetic**:

```c
#include <stdio.h>

int main(void) {
    int values[] = {10, 20, 30, 40};
    int *p = values;              /* same as &values[0] */

    printf("%d %d %d\n", *p, *(p + 2), p[3]);

    int total = 0;
    for (int *q = values; q < values + 4; q++) {
        total += *q;
    }
    printf("Total: %d\n", total);
    return 0;
}
```

```text
10 30 40
Total: 100
```

This is why a function parameter written `int values[]` is really an `int *values`: the function gets a pointer to the first element. It's also why `const char *` describes a string: a pointer to its first character, with the text continuing until `'\0'`.

Walking through a string with a pointer is a common C idiom:

```c
#include <stdio.h>

size_t length(const char *s) {
    const char *start = s;
    while (*s != '\0') {
        s++;
    }
    return (size_t)(s - start);
}

int main(void) {
    printf("%zu\n", length("pointer"));
    return 0;
}
```

```text
7
```

Subtracting two pointers into the same array gives the number of elements between them.

## Common pointer mistakes

1. **Using an uninitialised pointer.** `int *p; *p = 5;` writes to a random address. Always initialise pointers, to a real address or to `NULL`.
2. **Dereferencing NULL.** Check pointers that might be `NULL` before using them.
3. **Returning the address of a local variable.** Local variables disappear when the function returns, so the address is no longer valid. This is called a **dangling pointer**:

```c
#include <stdio.h>

int *make_number(void) {
    int n = 42;
    return &n;
}

int main(void) {
    int *p = make_number();
    printf("%d\n", *p);
    return 0;
}
```

```text
ret.c:5:12: warning: function returns address of local variable [-Wreturn-local-addr]
```

With GCC 13 this program crashed with a segmentation fault; with other compilers it might print 42 or nonsense. Undefined behaviour means you can't predict it, which is exactly why the warning matters. Module 5 shows the right way to create data that outlives a function.

## Try it

1. Write `void double_it(int *n)` that doubles the integer it points to. Call it on a variable and print the result.
2. Write `void divide(int a, int b, int *quotient, int *remainder)`. What should it do if `b` is 0? (One option: return a `bool` saying whether it succeeded.)
3. Predict the output, then check:

```c
#include <stdio.h>

int main(void) {
    int a = 3, b = 7;
    int *p = &a;
    int *q = &b;
    *p = *q + 1;
    p = q;
    *p = 10;
    printf("%d %d\n", a, b);
    return 0;
}
```

```text
8 10
```

`*p = *q + 1` sets `a` to 8. Then `p = q` makes `p` point to `b` (it changes the pointer, not `a`), so `*p = 10` sets `b`.

## Summary

- Every variable lives at an address; a pointer is a variable that holds an address.
- `&x` gives x's address; `*p` gives (or changes) the value p points to.
- Pass addresses to let a function change its caller's variables or return several results.
- `NULL` means "points to nothing"; never dereference it, and check pointers that might be NULL.
- An array name becomes a pointer to its first element; `p[i]` is `*(p + i)`, and pointer arithmetic moves by whole elements.
- Never use uninitialised pointers or return the address of a local variable.

## Key terms

- **Address:** The number that identifies a location in memory.
- **Pointer:** A variable that stores an address.
- **Dereference:** Access the value at the address a pointer holds, with `*`.
- **NULL:** A pointer value that points to nothing.
- **Output parameter:** A pointer parameter a function uses to give back a result.
- **Pointer arithmetic:** Adding to or subtracting from a pointer, which moves it by whole elements.
- **Dangling pointer:** A pointer to memory that is no longer valid, such as a local variable after its function has returned.
