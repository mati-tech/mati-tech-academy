---
title: "Lab: fix a buggy program with the tools"
kind: lab
submit: [file, text]
points: 20
minutes: 60
---

## Task

The program below is meant to keep the top three scores from a list of results. It compiles without errors and most of its output looks plausible, but it contains **four** bugs: an out-of-bounds write, a use after free, a memory leak and a logic error. Find and fix each one **using the tools**, not by guessing.

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char *name;
    int score;
} Result;

char *copy_name(const char *s) {
    char *c = malloc(strlen(s));
    if (c != NULL) {
        strcpy(c, s);
    }
    return c;
}

int main(void) {
    const char *names[] = {"Aziz", "Bella", "Chen", "Dina", "Emil"};
    int scores[] = {71, 94, 88, 65, 90};
    Result top[3];
    int count = 0;

    for (int i = 0; i < 5; i++) {
        if (scores[i] > 70) {
            if (count < 3) {
                top[count].name = copy_name(names[i]);
                top[count].score = scores[i];
                count++;
            }
        }
    }

    for (int i = 0; i < count; i++) {
        printf("%d. %s %d\n", i + 1, top[i].name, top[i].score);
    }
    free(top[0].name);
    printf("Winner: %s\n", top[0].name);
    return 0;
}
```

1. Save it as `top3.c`. Build it with `-std=c17 -Wall -Wextra -pedantic -g` and note any warnings.
2. Build it with `-fsanitize=address,undefined` and run it. For each report, write down the error type, the line, and your fix. Fix one bug at a time and run again.
3. On Linux or WSL, check a plain `-g` build with `valgrind --leak-check=full`.
4. The logic error: the program should list the three **highest** scores, highest first (Bella 94, Emil 90, Chen 88). It doesn't. Use GDB or careful reasoning to see why, then fix it. You may sort the results.

## What to hand in

- Your fixed `top3.c`.
- A short bug report: for each of the four bugs, the tool or method that found it, the line, what was wrong, and your fix.
- The final clean output of the ASan build, and the Valgrind summary if you're on Linux.

## How it's graded

| Criterion | Points |
| --- | --- |
| Out-of-bounds write found with ASan and fixed correctly | 4 |
| Use after free found and fixed | 4 |
| Leak found and every allocation freed | 4 |
| Logic fixed: the three highest scores, highest first | 5 |
| Clear bug report naming tool, line, cause and fix for each | 3 |

## Hints

The out-of-bounds bug is in a function, not in `main`. Count the bytes a string really needs.
