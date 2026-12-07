---
title: Your own string functions
kind: homework
submit: [file, text]
points: 20
minutes: 60
---

## Task

Write `strtools.h`, `strtools.c` and `test_strtools.c`. Implement these functions yourself, without calling the `<string.h>` functions that already do the same job:

1. `size_t my_strlen(const char *s)`: the number of characters before `'\0'`.
2. `void to_title_case(char *s)`: makes the first letter of each word upper case and the rest lower case. "hELLO wORLD" becomes "Hello World".
3. `size_t count_words(const char *s)`: words are separated by one or more spaces; "  two   words " has 2.
4. `bool safe_copy(char *dest, size_t dest_size, const char *src)`: copies `src` into `dest`, never writing more than `dest_size` bytes and always ending with `'\0'`. Return `true` if everything fit and `false` if it had to cut the text short.
5. `void trim(char *s)`: removes spaces at the start and end, in place. "  hi there  " becomes "hi there".

In `test_strtools.c`, write at least three `assert` tests for each function, including an empty string and, for `safe_copy`, a destination that's too small.

Build with a Makefile and compile with `-std=c17 -Wall -Wextra -pedantic -g -fsanitize=address`. AddressSanitizer stops the program if any function reads or writes outside an array. Module 5 explains it fully; for now, if your tests run and print a success message, your memory accesses were in bounds.

## What to hand in

- All source files and the Makefile.
- The output of running the tests.

## How it's graded

| Criterion | Points |
| --- | --- |
| my_strlen and count_words correct, including edge cases | 4 |
| to_title_case and trim correct, working in place | 6 |
| safe_copy never overflows, always terminates, and reports truncation | 5 |
| At least 15 meaningful asserts; tests pass under AddressSanitizer | 3 |
| Header, Makefile, no warnings | 2 |

## Hints

For `trim`, find the first non-space character and the last one, then move the characters between them to the start of the string with a loop, and end it with `'\0'`. Draw the array on paper first: index by index.
