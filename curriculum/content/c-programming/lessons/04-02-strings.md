---
title: Strings
module: 4
position: 2
minutes: 35
objectives:
  - Explain how C stores text as null-terminated character arrays
  - Find a string's length with strlen and compare strings with strcmp
  - Copy and join strings safely with snprintf
  - Process strings character by character with ctype.h functions
skills: [c-arrays-strings]
sources:
  - title: "cppreference.com: Null-terminated byte strings"
    url: https://en.cppreference.com/w/c/string/byte
  - title: "cppreference.com: String literals"
    url: https://en.cppreference.com/w/c/language/string_literal
  - title: "cppreference.com: printf, fprintf, sprintf, snprintf"
    url: https://en.cppreference.com/w/c/io/fprintf
  - title: "cppreference.com: strcspn"
    url: https://en.cppreference.com/w/c/string/byte/strcspn
  - title: "SEI CERT C Coding Standard"
    url: https://www.sei.cmu.edu/library/sei-cert-c-and-c-coding-standards/
---

## Why this matters

Names, messages, file paths, commands: programs are full of text. Python has a real string type that knows its own length and grows as needed. C doesn't. In C, a string is just an array of characters with a special marker at the end, and every string operation is your responsibility. Get it right and string code is fast and simple; get it wrong and you have the buffer overflows that attackers look for.

## A string is a char array with a zero at the end

```c
char name[] = "Anna";
```

The compiler creates an array of **five** `char` values, not four:

| Index | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| Value | `'A'` | `'n'` | `'n'` | `'a'` | `'\0'` |

`'\0'` is the **null character**, a byte with the value 0. It marks where the text ends, so C strings are called **null-terminated**. Every string function in C walks along the characters until it finds that zero. If the zero is missing, functions keep reading into memory that isn't part of the string.

`"Anna"` in double quotes is a **string literal**; `'A'` in single quotes is a single `char`. They're different things.

### Length versus size

```c
#include <stdio.h>
#include <string.h>

int main(void) {
    char name[] = "Anna";
    char buffer[20] = "Hi";
    printf("strlen(name) = %zu, sizeof name = %zu\n", strlen(name), sizeof name);
    printf("strlen(buffer) = %zu, sizeof buffer = %zu\n", strlen(buffer), sizeof buffer);
    return 0;
}
```

```text
strlen(name) = 4, sizeof name = 5
strlen(buffer) = 2, sizeof buffer = 20
```

- `strlen` (from `<string.h>`) counts the characters **before** the `'\0'`.
- `sizeof` is the size of the whole array, including the terminator and any unused space.

A buffer of size N holds a string of at most **N − 1** characters, because one byte is needed for the `'\0'`.

## Strings you mustn't change

```c
const char *greeting = "Hello";
```

This makes `greeting` refer to a string literal stored somewhere the program shouldn't modify. Changing a string literal is undefined behaviour, so declare such variables with `const char *`. If you need text you can change, use an array: `char greeting[] = "Hello";` makes your own copy. (The `*` means "address of"; the pointers lesson explains it.)

## Comparing strings: use strcmp, never ==

`==` on two strings compares their **addresses**, not their text:

```c
#include <stdio.h>

int main(void) {
    char answer[] = "yes";
    if (answer == "yes") {
        printf("Same\n");
    } else {
        printf("Different\n");
    }
    return 0;
}
```

```text
streq.c:5:16: warning: comparison with string literal results in unspecified behavior [-Waddress]
```

It prints `Different` even though the text is the same. Use `strcmp`, which returns **0 when the strings are equal**, a negative number if the first comes earlier in dictionary order, and a positive number if it comes later:

```c
#include <stdio.h>
#include <string.h>

int main(void) {
    char answer[] = "yes";
    if (strcmp(answer, "yes") == 0) {
        printf("Same\n");
    }
    printf("%d\n", strcmp("apple", "banana") < 0);
    return 0;
}
```

```text
Same
1
```

> [!TIP]
> Read `strcmp(a, b) == 0` as "a equals b". Forgetting the `== 0` is a common bug: `if (strcmp(a, b))` is true when the strings are **different**.

## Copying and joining safely

You can't assign one array to another (`name = "Bob";` is a compile error). The old functions `strcpy` and `strcat` copy without checking the destination's size, so a long input overflows the buffer. The safest standard tool is `snprintf`, which works like `printf` but writes into a buffer and **never writes more than the size you give it**, always ending with `'\0'`:

```c
#include <stdio.h>
#include <string.h>

int main(void) {
    char first[] = "Muhammad";
    char last[] = "Karimov";
    char full[12];

    int needed = snprintf(full, sizeof full, "%s %s", first, last);
    printf("Stored: \"%s\" (%zu chars)\n", full, strlen(full));
    if (needed >= (int)sizeof full) {
        printf("Cut short: needed %d chars, buffer holds %zu\n", needed, sizeof full - 1);
    }
    return 0;
}
```

```text
Stored: "Muhammad Ka" (11 chars)
Cut short: needed 16 chars, buffer holds 11
```

`snprintf` returns how many characters it **would** have written with enough space. If that's greater than or equal to the buffer size, the text was cut short and you can react, for example by refusing the input. That's far better than silently overflowing.

`\"` inside a string literal is an escaped double-quote character.

## Working character by character

Because a string is an array, you can loop over it until you reach `'\0'`. The functions in `<ctype.h>` test and convert single characters: `isdigit`, `isalpha`, `isspace`, `isupper`, `toupper`, `tolower` and others.

```c
#include <ctype.h>
#include <stdio.h>

int main(void) {
    char text[] = "C was created in 1972 at Bell Labs.";
    int letters = 0, digits = 0, spaces = 0;

    for (size_t i = 0; text[i] != '\0'; i++) {
        unsigned char c = (unsigned char)text[i];
        if (isalpha(c)) {
            letters++;
        } else if (isdigit(c)) {
            digits++;
        } else if (isspace(c)) {
            spaces++;
        }
        text[i] = (char)toupper(c);
    }
    printf("%s\n", text);
    printf("letters %d, digits %d, spaces %d\n", letters, digits, spaces);
    return 0;
}
```

```text
C WAS CREATED IN 1972 AT BELL LABS.
letters 23, digits 4, spaces 7
```

> [!NOTE]
> The `ctype.h` functions expect a value that fits in `unsigned char` (or `EOF`). On many systems `char` is signed, and bytes outside basic ASCII, such as those in Cyrillic text encoded as UTF-8, become negative numbers. Converting to `unsigned char` first, as above, avoids undefined behaviour.

## Removing the newline from fgets

`fgets` keeps the `'\n'` at the end of a line. `strcspn(s, "\n")` returns the position of the first newline (or the length, if there isn't one), so this one line removes it:

```c
line[strcspn(line, "\n")] = '\0';
```

## Example: a username checker

```c
#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

bool valid_username(const char *name) {
    size_t len = strlen(name);
    if (len < 3 || len > 16) {
        return false;
    }
    if (!isalpha((unsigned char)name[0])) {
        return false;
    }
    for (size_t i = 0; i < len; i++) {
        unsigned char c = (unsigned char)name[i];
        if (!isalnum(c) && c != '_') {
            return false;
        }
    }
    return true;
}

int main(void) {
    const char *tests[] = {"anna_k", "7up", "ok", "mati_tech_2026", "bad name", "x_123456789012345"};
    size_t n = sizeof tests / sizeof tests[0];
    for (size_t i = 0; i < n; i++) {
        printf("%-20s %s\n", tests[i], valid_username(tests[i]) ? "valid" : "invalid");
    }
    return 0;
}
```

```text
anna_k               valid
7up                  invalid
ok                   invalid
mati_tech_2026       valid
bad name             invalid
x_123456789012345    invalid
```

A username here must be 3 to 16 characters, start with a letter, and contain only letters, digits and underscores. `%-20s` prints a string left-aligned in a 20-character column. The function takes `const char *` because it only reads the string.

## Try it

1. Write `size_t count_vowels(const char *s)` that counts a, e, i, o and u, in either case. Use `tolower`.
2. Write a program that reads a line with `fgets`, removes the newline, and prints it backwards.
3. Write `bool is_palindrome(const char *s)` that ignores case: "Level" and "Racecar" are palindromes, "Hello" isn't.
4. Why is `char code[4] = "2026";` a problem? (The literal needs 5 bytes including `'\0'`. C allows this declaration, but the array has no terminator, so string functions would read past its end.)

## Summary

- A C string is a `char` array ending with the null character `'\0'`; a buffer of size N holds at most N − 1 characters.
- `strlen` counts characters before `'\0'`; `sizeof` is the array's full size.
- Don't modify string literals; use `const char *` for them and a `char` array for text you change.
- Compare with `strcmp(a, b) == 0`, never `==`.
- Copy and join with `snprintf(buffer, sizeof buffer, …)`, and check its return value for truncation.
- Use `<ctype.h>` for character tests, converting to `unsigned char` first.

## Key terms

- **String:** In C, a sequence of characters ending with the null character.
- **Null character:** The character `'\0'`, with value 0, that marks the end of a string.
- **String literal:** Text in double quotes in source code, such as `"Hello"`.
- **strcmp:** A function that compares two strings and returns 0 when they're equal.
- **snprintf:** A function that formats text into a buffer without writing past its size.
- **Truncation:** Cutting text short because it doesn't fit in the buffer.
