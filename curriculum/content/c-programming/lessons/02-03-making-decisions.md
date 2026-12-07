---
title: Making decisions
module: 2
position: 3
minutes: 25
objectives:
  - Write if, else if and else statements with comparison operators
  - Combine conditions with &&, || and !
  - Choose between many fixed values with switch
  - Avoid the = versus == mistake
skills: [c-types-control-flow]
sources:
  - title: "cppreference.com: if statement"
    url: https://en.cppreference.com/w/c/language/if
  - title: "cppreference.com: switch statement"
    url: https://en.cppreference.com/w/c/language/switch
  - title: "cppreference.com: Logical operators"
    url: https://en.cppreference.com/w/c/language/operator_logical
  - title: "cppreference.com: Boolean type support library (stdbool.h)"
    url: https://en.cppreference.com/w/c/types/boolean
---

## Why this matters

Programs become useful when they react: accept the password or refuse it, give a discount or not, print a different message for each menu choice. You did this in Python with `if`, `elif` and `else`. C's version looks a little different and has one famous trap that has caused real bugs in real software.

## if, else if, else

```c
#include <stdio.h>

int main(void) {
    int score = 73;

    if (score >= 85) {
        printf("Grade: 5 (excellent)\n");
    } else if (score >= 70) {
        printf("Grade: 4 (good)\n");
    } else if (score >= 50) {
        printf("Grade: 3 (satisfactory)\n");
    } else {
        printf("Grade: 2 (fail)\n");
    }
    return 0;
}
```

```text
Grade: 4 (good)
```

Compared with Python:

- The condition goes in **round brackets**: `if (score >= 85)`.
- The body goes in **curly braces**. Indentation is only for people; C ignores it.
- Python's `elif` is written `else if`.
- Conditions are checked from the top, and only the first true branch runs.

> [!TIP]
> C lets you leave out the braces when a branch has a single statement, but then adding a second line later silently puts it outside the `if`. Always use braces.

### Comparison operators

| Operator | Meaning |
| --- | --- |
| `==` | equal to |
| `!=` | not equal to |
| `<`, `<=` | less than, less than or equal to |
| `>`, `>=` | greater than, greater than or equal to |

## Truth in C

C didn't have a separate true/false type at first. A condition is **false if it equals 0, and true for any other value**. Comparisons produce `1` for true and `0` for false:

```c
#include <stdio.h>

int main(void) {
    printf("%d %d\n", 5 > 3, 5 < 3);
    return 0;
}
```

```text
1 0
```

For readable code, include `<stdbool.h>`, which gives you the type `bool` and the values `true` and `false`. In C23, `bool`, `true` and `false` are built-in keywords, and including the header is harmless.

```c
#include <stdbool.h>

bool is_member = true;
```

## Combining conditions

| Operator | Meaning | Python equivalent |
| --- | --- | --- |
| `&&` | and | `and` |
| `\|\|` | or | `or` |
| `!` | not | `not` |

```c
#include <stdbool.h>
#include <stdio.h>

int main(void) {
    int age = 17;
    bool has_ticket = true;

    if (age >= 18 && has_ticket) {
        printf("Welcome in.\n");
    } else if (age < 18 && has_ticket) {
        printf("You need an adult with you.\n");
    } else {
        printf("Please buy a ticket first.\n");
    }

    if (!has_ticket || age < 6) {
        printf("No entry on your own.\n");
    }
    return 0;
}
```

```text
You need an adult with you.
```

`&&` and `||` are **short-circuit** operators: C stops evaluating as soon as the answer is known. In `count > 0 && total / count > 10`, the division only happens if `count > 0`, so it can never divide by zero.

## The = versus == trap

`=` **assigns**; `==` **compares**. Using `=` in a condition compiles, but does something completely different:

```c
#include <stdio.h>

int main(void) {
    int lives = 3;
    if (lives = 0) {
        printf("Game over\n");
    } else {
        printf("Lives left: %d\n", lives);
    }
    return 0;
}
```

`lives = 0` sets `lives` to 0, and the value of that assignment, 0, is false. So this prints `Lives left: 0`: wrong message **and** the data destroyed. With `-Wall` the compiler warns you:

```text
eq.c:5:9: warning: suggest parentheses around assignment used as truth value [-Wparentheses]
```

This is one more reason to always compile with warnings and fix every one.

## switch: choosing among fixed values

When you compare one integer (or character) against several fixed values, `switch` is clearer than a long `else if` chain:

```c
#include <stdio.h>

int main(void) {
    char choice = 'b';

    switch (choice) {
    case 'a':
        printf("New game\n");
        break;
    case 'b':
        printf("Load game\n");
        break;
    case 'q':
    case 'Q':
        printf("Quit\n");
        break;
    default:
        printf("Unknown option\n");
        break;
    }
    return 0;
}
```

```text
Load game
```

- Each `case` must be a **constant** value: you can't write `case score > 50:`.
- `break` ends the `switch`. **Without it, execution "falls through" into the next case.** Here, `'q'` falls through to the `'Q'` case on purpose, so both quit.
- `default` runs when no case matches, like a final `else`.

## Example: shipping cost

```c
#include <stdbool.h>
#include <stdio.h>

int main(void) {
    int weight_g = 2400;
    bool express = false;
    int zone = 2;              /* 1 = city, 2 = region, 3 = country */
    int cost = 0;              /* rubles */

    switch (zone) {
    case 1: cost = 250; break;
    case 2: cost = 400; break;
    case 3: cost = 650; break;
    default:
        printf("Unknown zone %d\n", zone);
        return 1;
    }

    if (weight_g > 2000) {
        cost += (weight_g - 2000 + 999) / 1000 * 100;   /* 100 rubles per started kg over 2 kg */
    }
    if (express) {
        cost = cost * 3 / 2;
    }

    printf("Shipping: %d rubles\n", cost);
    return 0;
}
```

```text
Shipping: 500 rubles
```

The parcel weighs 400 g over 2 kg, which counts as one started kilogram: 400 + 100 = 500. The expression `(x + 999) / 1000` is a common integer trick for **rounding up** a division.

## Try it

1. In the shipping example, set `express = true`. What does it print? (750: 500 × 3 / 2.)
2. Write a program that stores a year in a variable and prints whether it's a leap year: divisible by 4, except years divisible by 100, unless they're also divisible by 400. Test with 2024 (leap), 1900 (not), 2000 (leap) and 2026 (not).
3. Remove the `break` after `case 'b':` in the menu example and predict what prints. (Both `Load game` and `Quit`: it falls through into the next case.)

One possible answer for 2:

```c
#include <stdio.h>

int main(void) {
    int year = 1900;
    if ((year % 4 == 0 && year % 100 != 0) || year % 400 == 0) {
        printf("%d is a leap year\n", year);
    } else {
        printf("%d is not a leap year\n", year);
    }
    return 0;
}
```

```text
1900 is not a leap year
```

## Summary

- `if (condition) { … } else if (…) { … } else { … }`: conditions in brackets, bodies in braces.
- In C, 0 is false and every other value is true; `<stdbool.h>` gives `bool`, `true` and `false` (keywords in C23).
- `&&`, `||` and `!` combine conditions and short-circuit.
- `=` assigns, `==` compares; `-Wall` warns about an assignment used as a condition.
- `switch` compares one value against constant `case` labels; use `break` to stop fall-through, and `default` for everything else.

## Key terms

- **Condition:** An expression that is checked for true (non-zero) or false (zero).
- **Comparison operator:** An operator such as `==` or `<` that compares two values and gives 1 or 0.
- **Logical operator:** `&&`, `||` or `!`, used to combine or invert conditions.
- **Short-circuit evaluation:** Stopping evaluation of `&&` or `||` once the result is known.
- **switch:** A statement that jumps to the `case` matching a value.
- **Fall-through:** Running on into the next `case` because there was no `break`.
